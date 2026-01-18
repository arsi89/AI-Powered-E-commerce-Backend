from celery import Celery
from celery.schedules import crontab
import os
from dotenv import load_dotenv
# from app import tasks

load_dotenv()

# Initialize Celery
celery_app = Celery(
    "ecommerce_tasks",
    broker=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    backend=os.getenv("REDIS_URL", "redis://localhost:6379/0")
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes max per task
    worker_prefetch_multiplier=1,
    broker_connection_retry_on_startup=True,
)

# celery_app.conf.imports = (
#     'app.tasks.order_tasks',
#     'app.tasks.inventory_tasks',
#     'app.tasks.analytics_tasks',
# )


# Periodic task schedule
celery_app.conf.beat_schedule = {
    # Check inventory every hour
    'check-inventory-hourly': {
        'task': 'app.tasks.inventory_tasks.check_low_stock_task',
        'schedule': crontab(minute=0),  # Every hour at :00
    },
    
    # Process pending orders every 15 minutes
    'process-pending-orders': {
        'task': 'app.tasks.order_tasks.process_pending_orders_task',
        'schedule': crontab(minute='*/15'),  # Every 15 minutes
    },
    
    # Update demand predictions daily
    'update-demand-predictions': {
        'task': 'app.tasks.inventory_tasks.update_all_predictions_task',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2 AM
    },
    
    # Generate analytics daily
    'generate-daily-analytics': {
        'task': 'app.tasks.analytics_tasks.generate_daily_report_task',
        'schedule': crontab(hour=0, minute=30),  # Daily at 12:30 AM
    },
}