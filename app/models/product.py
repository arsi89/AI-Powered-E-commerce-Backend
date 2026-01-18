from beanie import Document
from pydantic import Field
from datetime import datetime
from typing import Optional

class Product(Document):
    name: str
    sku: str = Field(..., unique=True)
    stock_quantity: int = Field(default=0)
    reorder_point: int = Field(default=10)
    unit_price: float
    category: Optional[str] = None
    supplier_id: Optional[str] = None
    
    # AI fields (we'll use these later)
    predicted_demand: int = Field(default=0)
    reorder_suggestion: Optional[str] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "products"  # MongoDB collection name
        
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Wireless Mouse",
                "sku": "WM-001",
                "stock_quantity": 100,
                "reorder_point": 20,
                "unit_price": 29.99,
                "category": "Electronics"
            }
        }