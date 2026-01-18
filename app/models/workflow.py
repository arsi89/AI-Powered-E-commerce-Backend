from beanie import Document
from pydantic import Field
from datetime import datetime
from typing import Dict, Any, Optional, List
from enum import Enum

class WorkflowStatusEnum(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PAUSED = "paused"

class TriggerTypeEnum(str, Enum):
    ORDER_CREATED = "order_created"
    LOW_STOCK = "low_stock"
    HIGH_VALUE_ORDER = "high_value_order"
    FRAUD_DETECTED = "fraud_detected"
    STOCK_OUT = "stock_out"
    DAILY_SCHEDULE = "daily_schedule"
    MANUAL = "manual"

class ActionTypeEnum(str, Enum):
    SEND_EMAIL = "send_email"
    UPDATE_STATUS = "update_status"
    CREATE_REORDER = "create_reorder"
    NOTIFY_ADMIN = "notify_admin"
    APPLY_DISCOUNT = "apply_discount"
    FLAG_FOR_REVIEW = "flag_for_review"
    UPDATE_PRIORITY = "update_priority"

class Workflow(Document):
    name: str
    description: Optional[str] = None
    
    # Trigger configuration
    trigger_type: TriggerTypeEnum
    trigger_conditions: Dict[str, Any] = Field(default_factory=dict)
    
    # Actions to execute
    actions: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Status and execution
    status: WorkflowStatusEnum = Field(default=WorkflowStatusEnum.ACTIVE)
    execution_count: int = Field(default=0)
    last_execution: Optional[datetime] = None
    last_execution_result: Optional[str] = None
    
    # Metadata
    created_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "workflows"
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Auto-reorder Low Stock",
                "description": "Automatically create reorder when stock is low",
                "trigger_type": "low_stock",
                "trigger_conditions": {
                    "threshold_percentage": 50
                },
                "actions": [
                    {
                        "type": "create_reorder",
                        "params": {"quantity_multiplier": 2}
                    },
                    {
                        "type": "send_email",
                        "params": {"recipient": "admin@company.com"}
                    }
                ]
            }
        }

class WorkflowExecution(Document):
    workflow_id: str
    workflow_name: str
    
    # Execution details
    trigger_data: Dict[str, Any] = Field(default_factory=dict)
    actions_executed: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Results
    status: str  # success, failed, partial
    error_message: Optional[str] = None
    
    # Timing
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    
    class Settings:
        name = "workflow_executions"