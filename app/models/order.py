from beanie import Document, Link
from pydantic import Field, EmailStr
from datetime import datetime
from typing import Optional
from enum import Enum

class OrderStatusEnum(str, Enum):
    PENDING = "pending"
    VALIDATED = "validated"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    FRAUD_DETECTED = "fraud_detected"

class Order(Document):
    # Customer Information
    customer_name: str
    customer_email: EmailStr
    customer_phone: Optional[str] = None
    
    # Order Details
    order_number: Optional[str] = None
    product_id: str  # Reference to Product
    product_name: str  # Denormalized for quick access
    quantity: int = Field(gt=0)
    unit_price: float
    total_amount: float
    
    # Shipping
    shipping_address: str
    shipping_method: str = Field(default="standard")
    
    # Status
    status: OrderStatusEnum = Field(default=OrderStatusEnum.PENDING)
    
    # AI-generated fields (we'll use later)
    fraud_score: float = Field(default=0.0, ge=0.0, le=1.0)
    priority_score: int = Field(default=5, ge=1, le=10)
    recommended_warehouse: Optional[str] = None
    estimated_delivery_date: Optional[datetime] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None
    
    class Settings:
        name = "orders"
        
    class Config:
        json_schema_extra = {
            "example": {
                "customer_name": "John Doe",
                "customer_email": "john@example.com",
                "product_id": "507f1f77bcf86cd799439011",
                "quantity": 2,
                "shipping_address": "123 Main St, City, State 12345"
            }
        }