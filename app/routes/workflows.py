from fastapi import APIRouter, HTTPException
from typing import List
from app.models.workflow import Workflow, WorkflowExecution, WorkflowStatusEnum, TriggerTypeEnum
from app.schemas.workflow_schemas import (
    WorkflowCreate,
    WorkflowUpdate,
    WorkflowResponse,
    WorkflowExecutionResponse,
    WorkflowTriggerRequest
)
from app.services.workflow_engine import WorkflowEngine

router = APIRouter(prefix="/api/workflows", tags=["Workflows"])

@router.post("/", response_model=WorkflowResponse)
async def create_workflow(workflow: WorkflowCreate):
    """Create a new automation workflow"""
    workflow_doc = Workflow(**workflow.model_dump())
    await workflow_doc.insert()
    
    return WorkflowResponse(
        id=str(workflow_doc.id),
        **workflow_doc.model_dump(exclude={'id'})
    )

@router.get("/", response_model=List[WorkflowResponse])
async def get_workflows(
    skip: int = 0,
    limit: int = 100,
    status: WorkflowStatusEnum = None,
    trigger_type: TriggerTypeEnum = None
):
    """Get all workflows with optional filters"""
    query = {}
    
    if status:
        query["status"] = status
    
    if trigger_type:
        query["trigger_type"] = trigger_type
    
    workflows = await Workflow.find(query).skip(skip).limit(limit).to_list()
    
    return [
        WorkflowResponse(
            id=str(w.id),
            **w.model_dump(exclude={'id'})
        )
        for w in workflows
    ]

@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(workflow_id: str):
    """Get specific workflow"""
    workflow = await Workflow.get(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return WorkflowResponse(
        id=str(workflow.id),
        **workflow.model_dump(exclude={'id'})
    )

@router.put("/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(workflow_id: str, workflow_update: WorkflowUpdate):
    """Update workflow"""
    workflow = await Workflow.get(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    update_data = workflow_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(workflow, key, value)
    
    workflow.updated_at = datetime.utcnow()
    await workflow.save()
    
    return WorkflowResponse(
        id=str(workflow.id),
        **workflow.model_dump(exclude={'id'})
    )

@router.delete("/{workflow_id}")
async def delete_workflow(workflow_id: str):
    """Delete workflow"""
    workflow = await Workflow.get(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    await workflow.delete()
    return {"message": "Workflow deleted successfully"}

@router.post("/{workflow_id}/execute", response_model=WorkflowExecutionResponse)
async def execute_workflow(workflow_id: str, request: WorkflowTriggerRequest):
    """Manually execute a workflow"""
    workflow = await Workflow.get(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    if workflow.status != WorkflowStatusEnum.ACTIVE:
        raise HTTPException(status_code=400, detail="Workflow is not active")
    
    execution = await WorkflowEngine.execute_workflow(workflow, request.trigger_data)
    
    return WorkflowExecutionResponse(
        id=str(execution.id),
        **execution.model_dump(exclude={'id'})
    )

@router.get("/{workflow_id}/executions", response_model=List[WorkflowExecutionResponse])
async def get_workflow_executions(workflow_id: str, limit: int = 50):
    """Get execution history for a workflow"""
    executions = await WorkflowExecution.find(
        WorkflowExecution.workflow_id == workflow_id
    ).sort(-WorkflowExecution.started_at).limit(limit).to_list()
    
    return [
        WorkflowExecutionResponse(
            id=str(e.id),
            **e.model_dump(exclude={'id'})
        )
        for e in executions
    ]

@router.post("/{workflow_id}/activate")
async def activate_workflow(workflow_id: str):
    """Activate a workflow"""
    workflow = await Workflow.get(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    workflow.status = WorkflowStatusEnum.ACTIVE
    await workflow.save()
    
    return {"message": "Workflow activated", "workflow_id": workflow_id}

@router.post("/{workflow_id}/pause")
async def pause_workflow(workflow_id: str):
    """Pause a workflow"""
    workflow = await Workflow.get(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    workflow.status = WorkflowStatusEnum.PAUSED
    await workflow.save()
    
    return {"message": "Workflow paused", "workflow_id": workflow_id}