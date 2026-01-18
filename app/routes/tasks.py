from fastapi import APIRouter
from app.tasks.order_tasks import process_order_task, process_pending_orders_task
from app.tasks.inventory_tasks import check_low_stock_task, predict_demand_task
from app.tasks.analytics_tasks import generate_daily_report_task

router = APIRouter(prefix="/api/tasks", tags=["Background Tasks"])

@router.post("/orders/process/{order_id}")
async def trigger_order_processing(order_id: str):
    """Manually trigger order processing"""
    task = process_order_task.delay(order_id)
    return {
        "message": "Order processing task queued",
        "task_id": task.id,
        "order_id": order_id
    }

@router.post("/orders/process-pending")
async def trigger_pending_orders():
    """Process all pending orders"""
    task = process_pending_orders_task.delay()
    return {
        "message": "Pending orders processing queued",
        "task_id": task.id
    }

@router.post("/inventory/check-stock")
async def trigger_stock_check():
    """Check inventory levels"""
    task = check_low_stock_task.delay()
    return {
        "message": "Inventory check task queued",
        "task_id": task.id
    }

@router.post("/inventory/predict-demand/{product_id}")
async def trigger_demand_prediction(product_id: str):
    """Predict demand for a product"""
    task = predict_demand_task.delay(product_id)
    return {
        "message": "Demand prediction task queued",
        "task_id": task.id,
        "product_id": product_id
    }

@router.post("/analytics/daily-report")
async def trigger_daily_report():
    """Generate daily analytics report"""
    task = generate_daily_report_task.delay()
    return {
        "message": "Daily report generation queued",
        "task_id": task.id
    }

@router.get("/status/{task_id}")
async def get_task_status(task_id: str):
    """Get status of a background task"""
    from celery.result import AsyncResult
    
    task_result = AsyncResult(task_id)
    
    return {
        "task_id": task_id,
        "status": task_result.status,
        "result": task_result.result if task_result.ready() else None
    }