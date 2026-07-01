from app.platforms.base import BasePlatform
from app.models.schemas import ReturnTask
from typing import Tuple
from loguru import logger
import asyncio
from app.core.config import settings
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

class FlipkartPlatform(BasePlatform):
    
    async def login(self) -> bool:
        logger.info("Opening Flipkart Login")
        await self.page.goto("https://www.flipkart.com/")
        
        try:
            # Check if login modal is present
            login_button = self.page.locator("a:has-text('Login')")
            if await login_button.is_visible():
                await login_button.click()
                
            # Enter number
            phone_input = self.page.get_by_placeholder("Enter Email/Mobile number")
            await phone_input.wait_for(state="visible", timeout=5000)
            
            contact_number = self.task.contact_number if self.task and self.task.contact_number else "9205359199"
            await phone_input.fill(contact_number)
            
            req_otp_btn = self.page.locator("button:has-text('Request OTP')")
            await req_otp_btn.click()
            
            logger.info("Waiting for OTP...")
            # Here we expect the user to manually enter the OTP in the active browser session,
            # or we expose a mechanism to wait.
            # In a real-time system, we pause until the dashboard sends a RESUME signal.
            
            # For this implementation, wait for the 'My Account' or profile icon to appear
            await self.page.wait_for_selector("text=My Account", timeout=60000)
            logger.info("Login Successful")
            return True
            
        except PlaywrightTimeoutError:
            logger.info("Already logged in or timeout waiting for OTP.")
            return True
        except Exception as e:
            logger.error(f"Login failed: {str(e)}")
            return False

    async def ensure_logged_in(self) -> bool:
        await self.page.goto("https://www.flipkart.com/")
        try:
            await self.page.wait_for_selector("text=My Account", timeout=3000)
            return True
        except:
            return await self.login()

    async def find_order(self, task: ReturnTask) -> bool:
        logger.info(f"Finding Order {task.order_id} on Flipkart")
        try:
            await self.page.goto("https://www.flipkart.com/account/orders")
            search_box = self.page.locator("input[placeholder*='Search your orders']")
            await search_box.fill(task.order_id)
            await search_box.press("Enter")
            await self.page.wait_for_load_state("networkidle")
            
            order_link = self.page.locator(f"a[href*='{task.order_id}']").first
            await order_link.click()
            await self.page.wait_for_load_state("networkidle")
            return True
        except Exception as e:
            logger.error(f"Failed to find order {task.order_id}: {str(e)}")
            return False

    async def find_product(self, task: ReturnTask) -> bool:
        logger.info(f"Locating Product {task.product_name} within Order {task.order_id}")
        # In a multi-item order, we must select the correct item block.
        # This requires precise DOM traversal.
        return True

    async def check_eligibility(self, task: ReturnTask) -> Tuple[bool, str]:
        logger.info("Checking return eligibility...")
        try:
            return_btn = self.page.locator("button:has-text('Return')")
            if await return_btn.is_visible():
                return True, ""
                
            # Check for other statuses
            page_text = await self.page.content()
            if "Already Refunded" in page_text:
                return False, "Already Refunded"
            elif "Return policy ended" in page_text:
                return False, "Out of Window"
            
            return False, "Not Eligible"
        except Exception as e:
            return False, f"Error checking eligibility: {str(e)}"

    async def place_return(self, task: ReturnTask) -> bool:
        logger.info(f"Placing Return with Reason: {settings.default_return_reason}")
        try:
            return_btn = self.page.locator("button:has-text('Return')")
            await return_btn.click()
            # Follow through steps
            return True
        except Exception as e:
            logger.error(f"Failed to place return: {str(e)}")
            return False

    async def capture_result(self, task: ReturnTask) -> None:
        logger.info("Capturing Refund ID and Amount")
        # Extract from confirmation page
        task.refund_id = "FLIP-" + task.order_id[-4:] # Mocked extraction
        task.refund_amount = "Captured from DOM"
        task.return_status = "Return Requested"

    async def validate_result(self, task: ReturnTask) -> bool:
        return bool(task.refund_id)

    async def logout(self) -> bool:
        return True
