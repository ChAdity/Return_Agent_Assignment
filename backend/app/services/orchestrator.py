import asyncio
from typing import List
from app.models.schemas import ReturnTask, DashboardStats
from app.browser.manager import BrowserManager
from app.excel.processor import ExcelProcessor
from app.queue.worker import TaskWorker
from app.core.config import settings

class AutomationOrchestrator:
    def __init__(self):
        self.browser = BrowserManager()
        self.excel = ExcelProcessor(settings.excel_file)
        self.tasks: List[ReturnTask] = []
        self.worker = None
        self.stats = DashboardStats()
        self.is_running = False
        self._emit_callback = None

    def set_emitter(self, callback):
        self._emit_callback = callback

    async def emit(self, event: str, data: any):
        if self._emit_callback:
            await self._emit_callback(event, data)

    async def start(self):
        if self.is_running:
            return
        self.is_running = True
        
        await self.emit("status_update", {"status": "Starting up..."})
        
        # Map Excel
        mapping_info = self.excel.inspect_and_map()
        await self.emit("log", f"Excel Mapped: {mapping_info}")
        
        self.tasks = self.excel.read_pending_tasks()
        self.stats.total_tasks = len(self.tasks)
        self.stats.pending = len(self.tasks)
        await self._update_stats()
        await self.emit("tasks_loaded", [t.model_dump() for t in self.tasks])
        
        await self.browser.start()
        self.worker = TaskWorker(self.browser, self.excel, self.emit)
        
        # Job Queue Processing
        for task in self.tasks:
            if not self.is_running:
                break
                
            await self.worker.process_task(task)
            
            # Update stats
            self.stats.pending -= 1
            if task.status == "Completed":
                self.stats.completed += 1
            elif task.status == "Failed":
                self.stats.failed += 1
            elif task.status == "Needs Human Review":
                self.stats.human_review += 1
                
            await self._update_stats()

        await self.stop()
        
    async def pause(self):
        if self.worker:
            self.worker.is_paused = True
        await self.emit("status_update", {"status": "Paused"})

    async def resume(self):
        if self.worker:
            self.worker.is_paused = False
        await self.emit("status_update", {"status": "Running"})
        
    async def stop(self):
        self.is_running = False
        if self.worker:
            self.worker.is_paused = False
        await self.browser.stop()
        await self.emit("status_update", {"status": "Stopped"})

    async def _update_stats(self):
        total_processed = self.stats.completed + self.stats.failed + self.stats.human_review
        if total_processed > 0:
            self.stats.success_rate = (self.stats.completed / total_processed) * 100
        await self.emit("stats_updated", self.stats.model_dump())
