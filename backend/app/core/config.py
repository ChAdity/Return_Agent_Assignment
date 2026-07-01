import yaml
import os
from pydantic import BaseModel
from typing import Optional

class AppConfig(BaseModel):
    headless: bool = False
    timeout_ms: int = 30000
    retries: int = 3
    excel_file: str = "Faym Status Test Orders.xlsx"
    screenshot_folder: str = "screenshots"
    report_folder: str = "reports"
    human_delay_min_ms: int = 500
    human_delay_max_ms: int = 2000
    default_return_reason: str = "Defective product"
    max_consecutive_failures: int = 5
    session_folder: str = "sessions"

def load_config(path: str = "settings.yaml") -> AppConfig:
    if os.path.exists(path):
        with open(path, "r") as f:
            data = yaml.safe_load(f)
            return AppConfig(**(data or {}))
    return AppConfig()

settings = load_config()
