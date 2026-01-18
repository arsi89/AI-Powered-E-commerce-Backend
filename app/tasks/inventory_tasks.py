from app.celery_app import celery_app
from app.database_sync import run_async
import logging

logger = logging.getLogger(__name__)

@celery_app.task(name='app.tasks.inventory_tasks.check_low_stock_task')
def check_low_stock_task():
    """
    Check for low stock items and create alerts
    """
    async def _check():
        from app.models.product import Product
        from app.database_sync import get_async_db
        
        await get_async_db()
        
        try:
            # Get all products
            products = await Product.find_all().to_list()
            
            low_stock_items = []
            critical_items = []
            
            for product in products:
                if product.stock_quantity <= product.reorder_point:
                    low_stock_items.append({
                        "name": product.name,
                        "sku": product.sku,
                        "stock": product.stock_quantity,
                        "reorder_point": product.reorder_point
                    })
                    
                    # Critical if stock is 50% below reorder point
                    if product.stock_quantity <= (product.reorder_point * 0.5):
                        critical_items.append(product.name)
                        
                        # Update reorder suggestion
                        product.reorder_suggestion = f"URGENT: Order {product.reorder_point * 2} units immediately"
                        await product.save()
            
            logger.info(f"Inventory check: {len(low_stock_items)} low stock, {len(critical_items)} critical")
            
            return {
                "status": "success",
                "low_stock_count": len(low_stock_items),
                "critical_count": len(critical_items),
                "critical_items": critical_items
            }
            
        except Exception as e:
            logger.error(f"Error in check_low_stock_task: {e}")
            return {"status": "error", "error": str(e)}
    
    return run_async(_check())

@celery_app.task(name='app.tasks.inventory_tasks.predict_demand_task')
def predict_demand_task(product_id: str):
    """
    Predict demand for a specific product using AI
    """
    async def _predict():
        from app.models.product import Product
        from app.models.order import Order
        from app.services.ai_service import AIAssistant
        from app.database_sync import get_async_db
        from datetime import datetime, timedelta
        
        await get_async_db()
        
        try:
            product = await Product.get(product_id)
            if not product:
                return {"status": "error", "message": "Product not found"}
            
            # Get historical orders (last 30 days)
            thirty_days_ago = datetime.utcnow() - timedelta(days=30)
            orders = await Order.find(
                Order.product_id == product_id,
                Order.created_at >= thirty_days_ago
            ).to_list()
            
            # Prepare data
            product_data = {
                "product_name": product.name,
                "category": product.category,
                "current_stock": product.stock_quantity,
                "recent_orders_count": len(orders),
                "total_quantity_sold": sum(o.quantity for o in orders),
            }
            
            # Get AI prediction
            ai = AIAssistant()
            prediction = await ai.predict_demand(product_data)
            
            # Update product
            product.predicted_demand = prediction.get("predicted_monthly_demand", 0)
            await product.save()
            
            logger.info(f"Demand prediction for {product.name}: {product.predicted_demand}")
            
            return {
                "status": "success",
                "product_id": product_id,
                "predicted_demand": product.predicted_demand
            }
            
        except Exception as e:
            logger.error(f"Error in predict_demand_task: {e}")
            return {"status": "error", "error": str(e)}
    
    return run_async(_predict())

@celery_app.task(name='app.tasks.inventory_tasks.update_all_predictions_task')
def update_all_predictions_task():
    """
    Update demand predictions for all products
    """
    async def _update():
        from app.models.product import Product
        from app.database_sync import get_async_db
        
        await get_async_db()
        
        try:
            products = await Product.find_all().to_list()
            
            # Queue prediction tasks for each product
            for product in products:
                predict_demand_task.delay(str(product.id))
            
            logger.info(f"Queued demand predictions for {len(products)} products")
            return {"status": "success", "products_queued": len(products)}
            
        except Exception as e:
            logger.error(f"Error in update_all_predictions_task: {e}")
            return {"status": "error", "error": str(e)}
    
    return run_async(_update())