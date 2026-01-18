"""
Synchronous database operations for Celery tasks
Celery doesn't work well with async, so we need sync MongoDB operations
"""
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
import asyncio
import os
from app.models.workflow import Workflow, WorkflowExecution
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "ecommerce_db")

# Synchronous MongoDB client for Celery
def get_sync_db():
    """Get synchronous MongoDB database"""
    client = MongoClient(DATABASE_URL)
    return client[DATABASE_NAME]

# Async MongoDB client (for use in async context)
async def get_async_db():
    """Get async MongoDB database with Beanie initialized"""
    from app.models.product import Product
    from app.models.order import Order
    
    client = AsyncIOMotorClient(DATABASE_URL)
    database = client[DATABASE_NAME]
    
    await init_beanie(
        database=database,
        document_models=[Product, Order, Workflow, WorkflowExecution]
    )
    
    return database

def run_async(coro):
    """Helper to run async functions in sync context"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()