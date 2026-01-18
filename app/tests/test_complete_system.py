"""
Complete system integration tests
Run with: pytest tests/test_complete_system.py -v
"""
import pytest
from httpx import AsyncClient
from app.main import app
import asyncio

BASE_URL = "http://localhost:8000"

@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url=BASE_URL) as ac:
        yield ac

# ============================================================================
# HEALTH CHECKS
# ============================================================================

@pytest.mark.asyncio
async def test_health_check(client):
    """Test API health endpoint"""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    print("✅ Health check passed")

# ============================================================================
# PRODUCT TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_create_product(client):
    """Test product creation"""
    product_data = {
        "name": "Test Wireless Mouse",
        "sku": "TEST-WM-001",
        "stock_quantity": 100,
        "reorder_point": 20,
        "unit_price": 29.99,
        "category": "Electronics"
    }
    
    response = await client.post("/api/products/", json=product_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Wireless Mouse"
    assert data["sku"] == "TEST-WM-001"
    print(f"✅ Product created: {data['id']}")
    return data["id"]

@pytest.mark.asyncio
async def test_get_products(client):
    """Test getting all products"""
    response = await client.get("/api/products/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    print(f"✅ Retrieved {len(data)} products")

@pytest.mark.asyncio
async def test_low_stock_filter(client):
    """Test low stock filter"""
    response = await client.get("/api/products/?low_stock_only=true")
    assert response.status_code == 200
    print("✅ Low stock filter works")

# ============================================================================
# ORDER TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_create_order(client):
    """Test order creation with inventory update"""
    # First create a product
    product_data = {
        "name": "Order Test Product",
        "sku": "TEST-ORDER-001",
        "stock_quantity": 50,
        "reorder_point": 10,
        "unit_price": 19.99,
        "category": "Test"
    }
    product_response = await client.post("/api/products/", json=product_data)
    product = product_response.json()
    
    # Create order
    order_data = {
        "customer_name": "John Doe",
        "customer_email": "john@test.com",
        "product_id": product["id"],
        "quantity": 5,
        "shipping_address": "123 Test St, Test City, TS 12345"
    }
    
    response = await client.post("/api/orders/", json=order_data)
    assert response.status_code == 200
    order = response.json()
    assert order["customer_name"] == "John Doe"
    assert order["quantity"] == 5
    assert order["status"] == "pending"
    print(f"✅ Order created: {order['id']}")
    
    # Verify inventory was reduced
    product_check = await client.get(f"/api/products/{product['id']}")
    updated_product = product_check.json()
    assert updated_product["stock_quantity"] == 45  # 50 - 5
    print("✅ Inventory correctly reduced")

@pytest.mark.asyncio
async def test_insufficient_stock(client):
    """Test order fails with insufficient stock"""
    # Create product with low stock
    product_data = {
        "name": "Low Stock Product",
        "sku": "TEST-LOW-001",
        "stock_quantity": 2,
        "reorder_point": 10,
        "unit_price": 9.99,
        "category": "Test"
    }
    product_response = await client.post("/api/products/", json=product_data)
    product = product_response.json()
    
    # Try to order more than available
    order_data = {
        "customer_name": "Jane Doe",
        "customer_email": "jane@test.com",
        "product_id": product["id"],
        "quantity": 10,
        "shipping_address": "456 Test Ave"
    }
    
    response = await client.post("/api/orders/", json=order_data)
    assert response.status_code == 400
    assert "Insufficient stock" in response.json()["detail"]
    print("✅ Insufficient stock validation works")

# ============================================================================
# AI TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_inventory_analysis(client):
    """Test AI inventory analysis"""
    response = await client.post("/api/ai/inventory/analyze")
    assert response.status_code == 200
    data = response.json()
    assert "insights" in data
    assert "recommendations" in data
    print("✅ AI inventory analysis works")

@pytest.mark.asyncio
async def test_order_analysis(client):
    """Test AI order analysis"""
    request_data = {"days": 30}
    response = await client.post("/api/ai/orders/analyze", json=request_data)
    assert response.status_code == 200
    data = response.json()
    assert "insights" in data
    assert "optimizations" in data
    print("✅ AI order analysis works")

# ============================================================================
# WORKFLOW TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_create_workflow(client):
    """Test workflow creation"""
    workflow_data = {
        "name": "Test High Value Alert",
        "description": "Alert on high value orders",
        "trigger_type": "high_value_order",
        "trigger_conditions": {
            "field": "total_amount",
            "operator": "gte",
            "value": 100
        },
        "actions": [
            {
                "type": "notify_admin",
                "params": {"message": "High value order!"}
            }
        ]
    }
    
    response = await client.post("/api/workflows/", json=workflow_data)
    assert response.status_code == 200
    workflow = response.json()
    assert workflow["name"] == "Test High Value Alert"
    assert workflow["status"] == "active"
    print(f"✅ Workflow created: {workflow['id']}")
    return workflow["id"]

@pytest.mark.asyncio
async def test_execute_workflow(client):
    """Test manual workflow execution"""
    # Create workflow first
    workflow_id = await test_create_workflow(client)
    
    # Execute it
    trigger_data = {
        "trigger_data": {
            "order_id": "test123",
            "total_amount": 500
        }
    }
    
    response = await client.post(
        f"/api/workflows/{workflow_id}/execute",
        json=trigger_data
    )
    assert response.status_code == 200
    execution = response.json()
    assert execution["status"] in ["success", "running"]
    print("✅ Workflow execution works")

# ============================================================================
# BACKGROUND TASK TESTS
# ============================================================================

@pytest.mark.asyncio
async def test_task_endpoints(client):
    """Test background task trigger endpoints"""
    # Test inventory check
    response = await client.post("/api/tasks/inventory/check-stock")
    assert response.status_code == 200
    assert "task_id" in response.json()
    print("✅ Inventory check task queued")
    
    # Test pending orders processing
    response = await client.post("/api/tasks/orders/process-pending")
    assert response.status_code == 200
    assert "task_id" in response.json()
    print("✅ Pending orders task queued")

# ============================================================================
# RUN ALL TESTS
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🧪 RUNNING COMPLETE SYSTEM TESTS")
    print("="*60 + "\n")
    
    pytest.main([__file__, "-v", "--tb=short"])