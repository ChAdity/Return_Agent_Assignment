from enum import Enum

class TaskState(str, Enum):
    PENDING = "Pending"
    READING_EXCEL = "Reading Excel"
    LAUNCHING_BROWSER = "Launching Browser"
    WAITING_LOGIN = "Waiting Login"
    FINDING_ORDER = "Finding Order"
    FINDING_PRODUCT = "Finding Product"
    CHECKING_ELIGIBILITY = "Checking Eligibility"
    PROCESSING_RETURN = "Processing Return"
    WRITING_EXCEL = "Writing Excel"
    COMPLETED = "Completed"
    HUMAN_REVIEW = "Needs Human Review"
    FAILED = "Failed"

class TaskStatus(str, Enum):
    # Overall task statuses (for the Excel 'Task Status' column)
    PENDING = "Pending"
    TO_DO = "To Do"
    DONE = "Done"
    COMPLETED = "Completed"
    HUMAN_REVIEW = "Needs Human Review"
    FAILED = "Failed"
