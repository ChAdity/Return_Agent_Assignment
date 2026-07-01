import pandas as pd
import openpyxl
import os
from loguru import logger
from typing import List, Dict, Any, Tuple
from app.models.schemas import ReturnTask
from app.core.state import TaskStatus

class ExcelProcessor:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.sheet_name = None
        self.headers = []
        self.column_mapping = {} # Header name to column index (1-based for openpyxl)
        
    def inspect_and_map(self) -> Dict[str, Any]:
        """Inspects workbook, lists sheets, headers, and builds column mapping."""
        if not os.path.exists(self.file_path):
            logger.warning(f"Excel file {self.file_path} not found. Schema inspection skipped.")
            return {}
            
        wb = openpyxl.load_workbook(self.file_path, data_only=True)
        self.sheet_name = wb.sheetnames[0] # Assume first sheet
        ws = wb[self.sheet_name]
        
        # Read headers from the first row and map to lowercase
        for cell in ws[1]:
            if cell.value:
                val = str(cell.value).strip()
                self.headers.append(val)
                norm_val = val.lower()
                self.column_mapping[norm_val] = cell.column
                self.column_mapping[val] = cell.column
                
        # Resolve common aliases dynamically
        self.column_mapping["order id"] = self.column_mapping.get("order id", self.column_mapping.get("order_id"))
        self.column_mapping["platform"] = self.column_mapping.get("platform")
        self.column_mapping["product name"] = self.column_mapping.get("product name", self.column_mapping.get("name"))
        self.column_mapping["task status"] = self.column_mapping.get("task status", self.column_mapping.get("status"))
        
        # For writing back results
        self.column_mapping["refund id"] = self.column_mapping.get("refund id")
        self.column_mapping["return status"] = self.column_mapping.get("return status")
        self.column_mapping["refund amount"] = self.column_mapping.get("refund amount")
        self.column_mapping["log"] = self.column_mapping.get("log")
        
        # Validate required columns
        if not self.column_mapping.get("order id") or not self.column_mapping.get("platform"):
            raise ValueError(f"Missing required columns (Order ID or Platform) in Excel. Found headers: {self.headers}")
            
        total_rows = ws.max_row - 1
        wb.close()
        
        logger.info(f"Mapped {len(self.headers)} columns from {self.sheet_name}. Total rows: {total_rows}")
        return {
            "workbook": self.file_path,
            "sheet_name": self.sheet_name,
            "headers": self.headers,
            "total_rows": total_rows
        }

    def read_pending_tasks(self) -> List[ReturnTask]:
        """Reads tasks that are Pending or To Do."""
        if not os.path.exists(self.file_path):
            return []
            
        wb = openpyxl.load_workbook(self.file_path, data_only=True)
        ws = wb[self.sheet_name]
        tasks = []
        
        status_col = self.column_mapping.get("task status")
            
        for row_idx in range(2, ws.max_row + 1):
            status_val = ws.cell(row=row_idx, column=status_col).value if status_col else "Pending"
            status_str = str(status_val).strip().title() if status_val else "Pending"
            
            if status_str in ["Pending", "To Do"]:
                
                order_id_col = self.column_mapping.get("order id")
                order_id = str(ws.cell(row=row_idx, column=order_id_col).value) if order_id_col else ""
                
                if not order_id or order_id == 'None':
                    continue # Skip empty rows
                
                product_name_col = self.column_mapping.get("product name")
                product_name = str(ws.cell(row=row_idx, column=product_name_col).value) if product_name_col else ""
                
                platform_col = self.column_mapping.get("platform")
                platform_raw = str(ws.cell(row=row_idx, column=platform_col).value).lower() if platform_col else ""
                
                # Auto-detect platform if missing or 'none'
                platform = platform_raw
                if platform in ["", "none", "nan", "null"]:
                    if order_id.startswith("OD"):
                        platform = "flipkart"
                    elif "-" in order_id:
                        platform = "amazon"
                    else:
                        platform = "unknown"
                
                prod_link_col = self.column_mapping.get("product link")
                product_link = str(ws.cell(row=row_idx, column=prod_link_col).value) if prod_link_col else ""
                
                ret_win_col = self.column_mapping.get("return window")
                return_window = str(ws.cell(row=row_idx, column=ret_win_col).value) if ret_win_col else ""
                
                contact_col = self.column_mapping.get("contact number")
                if not contact_col: contact_col = self.column_mapping.get("phone number")
                contact_number = str(ws.cell(row=row_idx, column=contact_col).value).strip() if contact_col else ""
                if contact_number.endswith(".0"): contact_number = contact_number[:-2]
                    
                task = ReturnTask(
                    id=f"{order_id}-{row_idx}",
                    order_id=order_id,
                    product_name=product_name,
                    platform=platform,
                    row_index=row_idx,
                    product_link=product_link,
                    return_window=return_window,
                    contact_number=contact_number,
                )
                tasks.append(task)
        wb.close()
        return tasks

    def update_task_result(self, task: ReturnTask):
        """Writes back results to the specific row immediately."""
        wb = openpyxl.load_workbook(self.file_path)
        ws = wb[self.sheet_name]
        
        updates = {
            "refund id": task.refund_id,
            "return status": task.return_status,
            "refund amount": task.refund_amount,
            "task status": task.status.value,
            "log": " | ".join(task.logs) if task.logs else ""
        }
        
        for header, value in updates.items():
            if value is not None and header in self.column_mapping and self.column_mapping[header]:
                col_idx = self.column_mapping[header]
                ws.cell(row=task.row_index, column=col_idx).value = value
                
        wb.save(self.file_path)
        wb.close()
        logger.info(f"Updated row {task.row_index} for Order {task.order_id}")
