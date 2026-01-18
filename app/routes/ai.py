from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta
from app.services.ai_service import AIAssistant
from app.models.product import Product
from app.models.order import Order, OrderStatusEnum
from app.schemas.ai_schemas import (
    InventoryAnalysisResponse,
    OrderAnalysisRequest,
    OrderAnalysisResponse,
    FraudCheckRequest,
    FraudCheckResponse,
    DemandPredictionRequest,
    DemandPredictionResponse
)

router = APIRouter(prefix="/api/ai", tags=["AI Services"])

# Initialize AI Assistant
ai_assistant = AIAssistant()

@router.post("/inventory/analyze", response_model=InventoryAnalysisResponse)
async def analyze_inventory():
    """
    AI-powered inventory analysis and recommendations
    """
    # Get all products
    products = await Product.find_all().to_list()
    
    # Get low stock items
    low_stock_items = [
        p for p in products 
        if p.stock_quantity <= p.reorder_point
    ]
    
    # Prepare data for AI analysis
    inventory_data = {
        "total_products": len(products),
        "low_stock_count": len(low_stock_items),
        "low_stock_items": [
            {
                "name": p.name,
                "sku": p.sku,
                "current_stock": p.stock_quantity,
                "reorder_point": p.reorder_point,
                "category": p.category,
                "unit_price": p.unit_price
            }
            for p in low_stock_items[:10]  # Limit to 10 for API efficiency
        ],
        "categories": list(set(p.category for p in products if p.category))
    }

    # return inventory_data
    
    # Get AI insights
    insights = await ai_assistant.analyze_inventory(inventory_data)
    
    return InventoryAnalysisResponse(
        timestamp=datetime.utcnow(),
        total_items=len(products),
        low_stock_items=len(low_stock_items),
        insights=insights.get("insights", []),
        recommendations=insights.get("recommendations", []),
        predicted_actions=insights.get("predicted_actions", [])
    )

@router.post("/orders/analyze", response_model=OrderAnalysisResponse)
async def analyze_orders(request: OrderAnalysisRequest):
    """
    AI-powered order pattern analysis and optimization
    """
    # Get orders from last N days
    cutoff_date = datetime.utcnow() - timedelta(days=request.days)
    orders = await Order.find(
        Order.created_at >= cutoff_date
    ).to_list()
    
    # Prepare order statistics
    order_data = {
        "total_orders": len(orders),
        "status_breakdown": {},
        "total_revenue": sum(o.total_amount for o in orders),
        "avg_order_value": (
            sum(o.total_amount for o in orders) / len(orders) 
            if orders else 0
        ),
        "analysis_period_days": request.days
    }
    
    # Count by status
    for status in OrderStatusEnum:
        count = len([o for o in orders if o.status == status])
        if count > 0:
            order_data["status_breakdown"][status.value] = count
    
    # Get AI insights
    analysis = await ai_assistant.analyze_orders(order_data)
    
    return OrderAnalysisResponse(
        timestamp=datetime.utcnow(),
        analysis_period_days=request.days,
        total_orders=len(orders),
        insights=analysis.get("insights", []),
        optimizations=analysis.get("optimizations", [])
    )

@router.post("/fraud/check", response_model=FraudCheckResponse)
async def check_fraud(request: FraudCheckRequest):
    """
    AI-powered fraud detection for an order
    """
    # Get the order
    order = await Order.get(request.order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Prepare order info for fraud analysis
    order_info = {
        "customer_name": order.customer_name,
        "customer_email": order.customer_email,
        "total_amount": order.total_amount,
        "quantity": order.quantity,
        "shipping_address": order.shipping_address,
        "shipping_method": order.shipping_method,
        "product_name": order.product_name,
        "unit_price": order.unit_price
    }
    
    # Get AI fraud assessment
    fraud_analysis = await ai_assistant.detect_fraud(order_info)
    
    # Update order with fraud score
    order.fraud_score = fraud_analysis.get("fraud_score", 0.5)
    await order.save()
    
    return FraudCheckResponse(
        order_id=str(order.id),
        fraud_score=fraud_analysis.get("fraud_score", 0.5),
        risk_factors=fraud_analysis.get("risk_factors", []),
        recommendation=fraud_analysis.get("recommendation", "review"),
        explanation=fraud_analysis.get("explanation", ""),
        timestamp=datetime.utcnow()
    )

@router.post("/demand/predict", response_model=DemandPredictionResponse)
async def predict_demand(request: DemandPredictionRequest):
    """
    AI-powered demand prediction for a product
    """
    # Get the product
    product = await Product.get(request.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Get historical orders for this product
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    orders = await Order.find(
        Order.product_id == request.product_id,
        Order.created_at >= thirty_days_ago
    ).to_list()
    
    # Prepare product data
    product_data = {
        "product_name": product.name,
        "category": product.category,
        "unit_price": product.unit_price,
        "current_stock": product.stock_quantity,
        "reorder_point": product.reorder_point,
        "recent_orders_count": len(orders),
        "total_quantity_sold": sum(o.quantity for o in orders),
        "average_order_quantity": (
            sum(o.quantity for o in orders) / len(orders) 
            if orders else 0
        )
    }
    
    # Get AI prediction
    prediction = await ai_assistant.predict_demand(product_data)
    
    # Update product with predicted demand
    product.predicted_demand = prediction.get("predicted_monthly_demand", 0)
    await product.save()
    
    return DemandPredictionResponse(
        product_id=str(product.id),
        product_name=product.name,
        predicted_monthly_demand=prediction.get("predicted_monthly_demand", 0),
        confidence=prediction.get("confidence", "low"),
        seasonal_factors=prediction.get("seasonal_factors", []),
        recommended_stock_level=prediction.get("recommended_stock_level", 0),
        timestamp=datetime.utcnow()
    )