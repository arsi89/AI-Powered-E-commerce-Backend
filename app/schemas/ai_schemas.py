from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime

class InventoryAnalysisRequest(BaseModel):
    """Request for inventory analysis"""
    pass  # No body needed, will use all products

class InventoryAnalysisResponse(BaseModel):
    timestamp: datetime
    total_items: int
    low_stock_items: int
    insights: List[str]
    recommendations: List[str]
    predicted_actions: List[str]

class OrderAnalysisRequest(BaseModel):
    """Request for order analysis"""
    days: int = 30  # Analyze last N days

class OrderAnalysisResponse(BaseModel):
    timestamp: datetime
    analysis_period_days: int
    total_orders: int
    insights: List[str]
    optimizations: List[str]

class FraudCheckRequest(BaseModel):
    order_id: str

class FraudCheckResponse(BaseModel):
    order_id: str
    fraud_score: float
    risk_factors: List[str]
    recommendation: str
    explanation: str
    timestamp: datetime

class DemandPredictionRequest(BaseModel):
    product_id: str

class DemandPredictionResponse(BaseModel):
    product_id: str
    product_name: str
    predicted_monthly_demand: int
    confidence: str
    seasonal_factors: List[str]
    recommended_stock_level: int
    timestamp: datetime