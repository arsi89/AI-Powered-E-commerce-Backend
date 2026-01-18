"""
Setup MongoDB indexes for better performance
Run once: python -m app.utils.setup_indexes
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.database import DATABASE_URL, DATABASE_NAME

async def create_indexes():
    """Create database indexes for optimized queries"""
    client = AsyncIOMotorClient(DATABASE_URL)
    db = client[DATABASE_NAME]
    
    print("Creating indexes...")
    
    # Product indexes
    await db.products.create_index("sku", unique=True)
    await db.products.create_index("category")
    await db.products.create_index([("stock_quantity", 1), ("reorder_point", 1)])
    print("✅ Product indexes created")
    
    # Order indexes
    await db.orders.create_index("order_number", unique=True)
    await db.orders.create_index("customer_email")
    await db.orders.create_index("status")
    await db.orders.create_index("created_at")
    await db.orders.create_index([("status", 1), ("created_at", -1)])
    print("✅ Order indexes created")
    
    # Workflow indexes
    await db.workflows.create_index("trigger_type")
    await db.workflows.create_index("status")
    await db.workflows.create_index([("trigger_type", 1), ("status", 1)])
    print("✅ Workflow indexes created")
    
    # Workflow execution indexes
    await db.workflow_executions.create_index("workflow_id")
    await db.workflow_executions.create_index("started_at")
    await db.workflow_executions.create_index([("workflow_id", 1), ("started_at", -1)])
    print("✅ Workflow execution indexes created")
    
    print("\n🎉 All indexes created successfully!")
    client.close()

if __name__ == "__main__":
    asyncio.run(create_indexes())