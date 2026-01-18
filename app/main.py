from fastapi import FastAPI
from contextlib import asynccontextmanager
from dotenv import load_dotenv  # Add this
from app.database import init_db
from app.routes import products, orders, ai, tasks, workflows  # Add ai

# Load environment variables
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(
    title="AI-Powered E-commerce API",
    description="E-commerce backend with OpenAI integration",
    version="2.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(ai.router)
app.include_router(tasks.router)
app.include_router(workflows.router)

@app.get("/")
async def root():
    return {
        "message": "AI-Powered E-commerce API",
        "version": "2.0.0",
        "features": ["Products", "Orders", "AI Analysis"],
        "endpoints": {
            "products": "/api/products",
            "orders": "/api/orders",
            "ai": "/api/ai",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": "connected",
        "ai": "enabled"
    }