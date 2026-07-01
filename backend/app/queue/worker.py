import asyncio
from loguru import logger
from typing import Callable, Any, Dict
from app.models.schemas import ReturnTask
from app.core.state import TaskState, TaskStatus
from app.browser.manager import BrowserManager
from app.platforms.flipkart import FlipkartPlatform
from app.platforms.amazon import AmazonPlatform
from app.excel.processor import ExcelProcessor
from tenacity import retry, wait_exponential, stop_after_attempt

class TaskWorker:
    def __init__(self, browser_manager: BrowserManager, excel_processor: ExcelProcessor, emit_callback: Callable):
        self.browser = browser_manager
        self.excel = excel_processor
        self.emit = emit_callback # WebSocket emit function
        self.is_paused = False
        self.current_task = None
        
    async def process_task(self, task: ReturnTask):
        self.current_task = task
        try:
            await self._run_state_machine(task)
        except Exception as e:
            logger.error(f"Task {task.id} failed: {str(e)}")
            await self.browser.take_screenshot("error", task.order_id)
            task.state = TaskState.FAILED
            task.status = TaskStatus.FAILED
            task.logs.append(f"Error: {str(e)}")
            self.excel.update_task_result(task)
            await self.emit("task_updated", task.model_dump())
        finally:
            self.current_task = None
            
    async def _wait_if_paused(self):
        while self.is_paused:
            await asyncio.sleep(1)
            
    async def _transition(self, task: ReturnTask, state: TaskState):
        task.state = state
        await self.emit("task_updated", task.model_dump())
        await self._wait_if_paused()
        await self.browser.human_delay()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _run_state_machine(self, task: ReturnTask):
        # Platform Selection
        if task.platform == "flipkart":
            platform_impl = FlipkartPlatform(self.browser.context, self.browser.page, task)
        elif task.platform == "amazon":
            platform_impl = AmazonPlatform(self.browser.context, self.browser.page, task)
        else:
            raise ValueError(f"Unsupported platform: {task.platform}")

        # LAUNCHING BROWSER
        await self._transition(task, TaskState.LAUNCHING_BROWSER)
        await self.browser.take_screenshot("before_login", task.order_id)
        
        # WAITING LOGIN
        await self._transition(task, TaskState.WAITING_LOGIN)
        logged_in = await platform_impl.ensure_logged_in()
        if not logged_in:
            raise Exception("Login failed or timed out.")
        await self.browser.take_screenshot("after_login", task.order_id)
            
        # FINDING ORDER
        await self._transition(task, TaskState.FINDING_ORDER)
        found = await platform_impl.find_order(task)
        if not found:
            task.status = TaskStatus.HUMAN_REVIEW
            task.logs.append("Order not found")
            await self._transition(task, TaskState.HUMAN_REVIEW)
            return
            
        # FINDING PRODUCT
        await self._transition(task, TaskState.FINDING_PRODUCT)
        await platform_impl.find_product(task)
        
        # CHECKING ELIGIBILITY
        await self._transition(task, TaskState.CHECKING_ELIGIBILITY)
        eligible, reason = await platform_impl.check_eligibility(task)
        if not eligible:
            task.status = TaskStatus.HUMAN_REVIEW
            task.return_status = reason
            task.logs.append(f"Ineligible: {reason}")
            await self._transition(task, TaskState.HUMAN_REVIEW)
            self.excel.update_task_result(task)
            return

        # PROCESSING RETURN
        await self._transition(task, TaskState.PROCESSING_RETURN)
        await self.browser.take_screenshot("before_return", task.order_id)
        placed = await platform_impl.place_return(task)
        if not placed:
            raise Exception("Failed to place return")
            
        await platform_impl.capture_result(task)
        await self.browser.take_screenshot("confirmation", task.order_id)

        # WRITING EXCEL
        await self._transition(task, TaskState.WRITING_EXCEL)
        task.status = TaskStatus.COMPLETED
        task.logs.append("Successfully processed")
        self.excel.update_task_result(task)
        
        # COMPLETED
        await self._transition(task, TaskState.COMPLETED)
