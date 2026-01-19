from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from app.models.product import Product
from app.models.order import Order
from app.models.workflow import Workflow, WorkflowExecution
import os

DATABASE_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = "ecommerce_db"

async def init_db():
    """Initialize database connection"""
    client = AsyncIOMotorClient(DATABASE_URL)
    database = client[DATABASE_NAME]
    
    # We'll add models here in next step
    await init_beanie(
        database=database,
        document_models=[Product, Order, Workflow, WorkflowExecution]
    )
    
    print(f"✅ Connected to MongoDB: {DATABASE_NAME}")

    return database
