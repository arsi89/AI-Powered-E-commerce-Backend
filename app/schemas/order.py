from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from app.models.order import OrderStatusEnum

class OrderCreate(BaseModel):
    customer_name: str
    customer_email: EmailStr
    customer_phone: Optional[str] = None
    product_id: str
    quantity: int = Field(gt=0)
    shipping_address: str
    shipping_method: str = "standard"

class OrderUpdate(BaseModel):
    status: Optional[OrderStatusEnum] = None
    shipping_address: Optional[str] = None
    shipping_method: Optional[str] = None

class OrderResponse(BaseModel):
    id: str
    order_number: Optional[str]
    customer_name: str
    customer_email: EmailStr
    product_id: str
    product_name: str
    quantity: int
    unit_price: float
    total_amount: float
    shipping_address: str
    status: OrderStatusEnum
    fraud_score: float
    priority_score: int
    created_at: datetime
    
    class Config:
        from_attributes = True