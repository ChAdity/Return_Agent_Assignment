from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple
from app.models.schemas import ReturnTask
from playwright.async_api import Page, BrowserContext

class BasePlatform(ABC):
    def __init__(self, context: BrowserContext, page: Page, task: ReturnTask = None):
        self.context = context
        self.page = page
        self.task = task

    @abstractmethod
    async def login(self) -> bool:
        pass

    @abstractmethod
    async def ensure_logged_in(self) -> bool:
        pass

    @abstractmethod
    async def find_order(self, task: ReturnTask) -> bool:
        pass

    @abstractmethod
    async def find_product(self, task: ReturnTask) -> bool:
        pass

    @abstractmethod
    async def check_eligibility(self, task: ReturnTask) -> Tuple[bool, str]:
        """Returns (is_eligible, reason_if_not_eligible)."""
        pass

    @abstractmethod
    async def place_return(self, task: ReturnTask) -> bool:
        pass

    @abstractmethod
    async def capture_result(self, task: ReturnTask) -> None:
        pass

    @abstractmethod
    async def validate_result(self, task: ReturnTask) -> bool:
        pass

    @abstractmethod
    async def logout(self) -> bool:
        pass
