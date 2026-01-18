from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.models.workflow import (
    WorkflowStatusEnum, 
    TriggerTypeEnum,
    ActionTypeEnum
)

class WorkflowCreate(BaseModel):
    name: str
    description: Optional[str] = None
    trigger_type: TriggerTypeEnum
    trigger_conditions: Dict[str, Any] = {}
    actions: List[Dict[str, Any]] = []
    created_by: Optional[str] = None

class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    trigger_conditions: Optional[Dict[str, Any]] = None
    actions: Optional[List[Dict[str, Any]]] = None
    status: Optional[WorkflowStatusEnum] = None

class WorkflowResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    trigger_type: TriggerTypeEnum
    trigger_conditions: Dict[str, Any]
    actions: List[Dict[str, Any]]
    status: WorkflowStatusEnum
    execution_count: int
    last_execution: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

class WorkflowExecutionResponse(BaseModel):
    id: str
    workflow_id: str
    workflow_name: str
    trigger_data: Dict[str, Any]
    status: str
    error_message: Optional[str]
    started_at: datetime
    completed_at: Optional[datetime]
    duration_seconds: Optional[float]
    
    class Config:
        from_attributes = True

class WorkflowTriggerRequest(BaseModel):
    trigger_data: Dict[str, Any] = {}