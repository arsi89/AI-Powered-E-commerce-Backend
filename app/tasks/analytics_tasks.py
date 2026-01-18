from app.celery_app import celery_app
from app.database_sync import run_async
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

@celery_app.task(name='app.tasks.analytics_tasks.generate_daily_report_task')
def generate_daily_report_task():
    """
    Generate daily analytics report
    """
    async def _generate():
        from app.models.order import Order, OrderStatusEnum
        from app.models.product import Product
        from app.database_sync import get_async_db
        
        await get_async_db()
        
        try:
            # Calculate yesterday's metrics
            yesterday = datetime.utcnow().date() - timedelta(days=1)
            start_time = datetime.combine(yesterday, datetime.min.time())
            end_time = datetime.combine(yesterday, datetime.max.time())
            
            # Order metrics
            orders = await Order.find(
                Order.created_at >= start_time,
                Order.created_at <= end_time
            ).to_list()
            
            total_orders = len(orders)
            total_revenue = sum(o.total_amount for o in orders)
            completed = len([o for o in orders if o.status == OrderStatusEnum.DELIVERED])
            
            # Inventory metrics
            products = await Product.find_all().to_list()
            low_stock = len([p for p in products if p.stock_quantity <= p.reorder_point])
            
            report = {
                "date": yesterday.isoformat(),
                "orders": {
                    "total": total_orders,
                    "completed": completed,
                    "revenue": total_revenue,
                    "avg_order_value": total_revenue / total_orders if total_orders > 0 else 0
                },
                "inventory": {
                    "total_products": len(products),
                    "low_stock_count": low_stock
                }
            }
            
            logger.info(f"Daily report generated: {report}")
            
            # In production, you would:
            # - Save to database
            # - Send email notifications
            # - Update dashboard
            
            return {"status": "success", "report": report}
            
        except Exception as e:
            logger.error(f"Error generating daily report: {e}")
            return {"status": "error", "error": str(e)}
    
    return run_async(_generate())