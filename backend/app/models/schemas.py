from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.core.state import TaskState, TaskStatus

class ExcelRow(BaseModel):
    row_index: int
    data: Dict[str, Any]

class ReturnTask(BaseModel):
    id: str
    order_id: str
    product_name: str
    platform: str
    row_index: int
    state: TaskState = TaskState.PENDING
    status: TaskStatus = TaskStatus.PENDING
    contact_number: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    logs: List[str] = []
    
    # Platform specific
    product_link: Optional[str] = None
    return_window: Optional[str] = None
    refund_id: Optional[str] = None
    refund_amount: Optional[str] = None
    return_status: Optional[str] = None

class DashboardStats(BaseModel):
    total_tasks: int = 0
    pending: int = 0
    completed: int = 0
    failed: int = 0
    human_review: int = 0
    success_rate: float = 0.0
    execution_time: str = "00:00:00"
    refund_total: float = 0.0
