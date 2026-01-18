from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ProductCreate(BaseModel):
    name: str
    sku: str
    stock_quantity: int = 0
    reorder_point: int = 10
    unit_price: float
    category: Optional[str] = None
    supplier_id: Optional[str] = None

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    stock_quantity: Optional[int] = None
    reorder_point: Optional[int] = None
    unit_price: Optional[float] = None
    category: Optional[str] = None

class ProductResponse(BaseModel):
    id: str
    name: str
    sku: str
    stock_quantity: int
    reorder_point: int
    unit_price: float
    category: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True