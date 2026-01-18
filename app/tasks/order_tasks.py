from app.celery_app import celery_app
from app.database_sync import run_async
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@celery_app.task(name='app.tasks.order_tasks.process_order_task')
def process_order_task(order_id: str):
    """
    Background task to process a single order with AI
    
    Steps:
    1. Fraud detection
    2. Priority calculation
    3. Warehouse routing
    4. Status update
    """
    async def _process():
        from app.models.order import Order, OrderStatusEnum
        from app.services.ai_service import AIAssistant
        from app.database_sync import get_async_db
        
        await get_async_db()  # Initialize Beanie
        
        try:
            # Get order
            order = await Order.get(order_id)
            if not order:
                logger.error(f"Order {order_id} not found")
                return {"status": "error", "message": "Order not found"}
            
            # Skip if already processed
            if order.status != OrderStatusEnum.PENDING:
                return {"status": "skipped", "message": "Order already processed"}
            
            # Initialize AI
            ai = AIAssistant()
            
            # 1. Fraud Detection
            order_info = {
                "customer_name": order.customer_name,
                "customer_email": order.customer_email,
                "total_amount": order.total_amount,
                "quantity": order.quantity,
                "shipping_address": order.shipping_address,
            }
            
            fraud_result = await ai.detect_fraud(order_info)
            order.fraud_score = fraud_result.get("fraud_score", 0.5)
            
            # If high fraud risk, flag for review
            if order.fraud_score > 0.7:
                order.status = OrderStatusEnum.FRAUD_DETECTED
                await order.save()
                logger.warning(f"Order {order_id} flagged for fraud (score: {order.fraud_score})")
                return {
                    "status": "fraud_detected",
                    "order_id": order_id,
                    "fraud_score": order.fraud_score
                }
            
            # 2. Calculate Priority (1-10)
            priority = 5  # Default
            if order.total_amount > 1000:
                priority += 2
            elif order.total_amount > 500:
                priority += 1
            
            if order.fraud_score < 0.2:
                priority += 1
            
            if order.shipping_method == "express":
                priority += 2
            
            order.priority_score = max(1, min(10, priority))
            
            # 3. Smart Warehouse Routing (simplified)
            warehouses = ["Warehouse-North", "Warehouse-South", "Warehouse-Central"]
            # In production, this would consider location, stock, etc.
            order.recommended_warehouse = warehouses[hash(order_id) % len(warehouses)]
            
            # 4. Update status
            order.status = OrderStatusEnum.PROCESSING
            order.processed_at = datetime.utcnow()
            order.updated_at = datetime.utcnow()
            
            await order.save()
            
            logger.info(f"Order {order_id} processed successfully")
            return {
                "status": "success",
                "order_id": order_id,
                "fraud_score": order.fraud_score,
                "priority": order.priority_score
            }
            
        except Exception as e:
            logger.error(f"Error processing order {order_id}: {e}")
            return {"status": "error", "order_id": order_id, "error": str(e)}
    
    return run_async(_process())

@celery_app.task(name='app.tasks.order_tasks.process_pending_orders_task')
def process_pending_orders_task():
    """
    Process all pending orders in background
    """
    async def _process():
        from app.models.order import Order, OrderStatusEnum
        from app.database_sync import get_async_db
        
        await get_async_db()
        
        try:
            # Get all pending orders
            pending_orders = await Order.find(
                Order.status == OrderStatusEnum.PENDING
            ).limit(50).to_list()
            
            processed_count = 0
            for order in pending_orders:
                # Queue each order for processing
                process_order_task.delay(str(order.id))
                processed_count += 1
            
            logger.info(f"Queued {processed_count} orders for processing")
            return {"status": "success", "queued": processed_count}
            
        except Exception as e:
            logger.error(f"Error in process_pending_orders_task: {e}")
            return {"status": "error", "error": str(e)}
    
    return run_async(_process())