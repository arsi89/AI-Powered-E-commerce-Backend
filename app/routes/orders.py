from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Optional
from datetime import datetime
from app.models.order import Order, OrderStatusEnum
from app.models.product import Product
from app.schemas.order import OrderCreate, OrderUpdate, OrderResponse
from app.services.workflow_engine import WorkflowEngine 
from app.models.workflow import TriggerTypeEnum 
from app.tasks.order_tasks import process_order_task

router = APIRouter(prefix="/api/orders", tags=["Orders"])

@router.post("/", response_model=OrderResponse)
async def create_order(order: OrderCreate):
    """Create a new order"""
    
    # 1. Check if product exists
    product = await Product.get(order.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # 2. Check if enough stock is available
    if product.stock_quantity < order.quantity:
        raise HTTPException(
            status_code=400, 
            detail=f"Insufficient stock. Available: {product.stock_quantity}, Requested: {order.quantity}"
        )
    
    # 3. Calculate total amount
    total_amount = product.unit_price * order.quantity
    
    # 4. Create order
    order_doc = Order(
        customer_name=order.customer_name,
        customer_email=order.customer_email,
        customer_phone=order.customer_phone,
        product_id=order.product_id,
        product_name=product.name,  # Denormalize for performance
        quantity=order.quantity,
        unit_price=product.unit_price,
        total_amount=total_amount,
        shipping_address=order.shipping_address,
        shipping_method=order.shipping_method,
        status=OrderStatusEnum.PENDING
    )
    
    await order_doc.insert()
    
    # 5. Generate order number
    order_doc.order_number = f"ORD-{str(order_doc.id)[-6:].upper()}-{datetime.utcnow().strftime('%Y%m%d')}"
    await order_doc.save()
    
    # 6. Update product stock (reduce inventory)
    product.stock_quantity -= order.quantity
    await product.save()
    
    # 7. Add background task for order processing
    # Queue order for background processing with Celery
    process_order_task.delay(str(order_doc.id))
    
    # Trigger workflows for order_created event
    trigger_data = {
        "order_id": str(order_doc.id),
        "customer_email": order_doc.customer_email,
        "total_amount": order_doc.total_amount,
        "quantity": order_doc.quantity
    }
    
    # Execute workflows asynchronously
    await WorkflowEngine.trigger_workflows_by_type(
        TriggerTypeEnum.ORDER_CREATED,
        trigger_data
    )
    
    # Check for high value orders
    if order_doc.total_amount > 1000:
        await WorkflowEngine.trigger_workflows_by_type(
            TriggerTypeEnum.HIGH_VALUE_ORDER,
            trigger_data
        )

    return OrderResponse(
        id=str(order_doc.id),
        **order_doc.model_dump(exclude={'id'})
    )

@router.get("/", response_model=List[OrderResponse])
async def get_orders(
    skip: int = 0,
    limit: int = 100,
    status: Optional[OrderStatusEnum] = None,
    customer_email: Optional[str] = None
):
    """Get all orders with optional filters"""
    query = {}
    
    if status:
        query["status"] = status
    
    if customer_email:
        query["customer_email"] = customer_email
    
    orders = await Order.find(query).skip(skip).limit(limit).to_list()
    
    return [
        OrderResponse(
            id=str(o.id),
            **o.model_dump(exclude={'id'})
        )
        for o in orders
    ]

@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str):
    """Get specific order by ID"""
    order = await Order.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return OrderResponse(
        id=str(order.id),
        **order.model_dump(exclude={'id'})
    )

@router.put("/{order_id}", response_model=OrderResponse)
async def update_order(order_id: str, order_update: OrderUpdate):
    """Update order status or details"""
    order = await Order.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Update fields
    update_data = order_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(order, key, value)
    
    order.updated_at = datetime.utcnow()
    
    # If status changed to processing, set processed_at
    if order_update.status == OrderStatusEnum.PROCESSING:
        order.processed_at = datetime.utcnow()
    
    await order.save()
    
    return OrderResponse(
        id=str(order.id),
        **order.model_dump(exclude={'id'})
    )

@router.delete("/{order_id}")
async def cancel_order(order_id: str):
    """Cancel an order and restore inventory"""
    order = await Order.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Only allow cancellation if not shipped or delivered
    if order.status in [OrderStatusEnum.SHIPPED, OrderStatusEnum.DELIVERED]:
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel order that has been shipped or delivered"
        )
    
    # Restore inventory
    product = await Product.get(order.product_id)
    if product:
        product.stock_quantity += order.quantity
        await product.save()
    
    # Update order status
    order.status = OrderStatusEnum.CANCELLED
    order.updated_at = datetime.utcnow()
    await order.save()
    
    return {"message": "Order cancelled successfully", "order_id": order_id}

@router.get("/customer/{email}", response_model=List[OrderResponse])
async def get_customer_orders(email: str):
    """Get all orders for a specific customer"""
    orders = await Order.find(Order.customer_email == email).to_list()
    
    return [
        OrderResponse(
            id=str(o.id),
            **o.model_dump(exclude={'id'})
        )
        for o in orders
    ]