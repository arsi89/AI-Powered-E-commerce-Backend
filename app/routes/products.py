from fastapi import APIRouter, HTTPException
from typing import List
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse

router = APIRouter(prefix="/api/products", tags=["Products"])

@router.post("/", response_model=ProductResponse)
async def create_product(product: ProductCreate):
    """Create a new product"""
    # Check if SKU already exists
    existing = await Product.find_one(Product.sku == product.sku)
    if existing:
        raise HTTPException(status_code=400, detail="SKU already exists")
    
    product_doc = Product(**product.model_dump())
    await product_doc.insert()
    return ProductResponse(id=str(product_doc.id), **product_doc.model_dump(exclude={'id'}))

@router.get("/", response_model=List[ProductResponse])
async def get_products(skip: int = 0, limit: int = 100):
    """Get all products"""
    products = await Product.find_all().skip(skip).limit(limit).to_list()
    return [
        ProductResponse(id=str(p.id), **p.model_dump(exclude={'id'})) 
        for p in products
    ]

@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: str):
    """Get product by ID"""
    product = await Product.get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return ProductResponse(id=str(product.id), **product.model_dump(exclude={'id'}))

@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(product_id: str, product_update: ProductUpdate):
    """Update product"""
    product = await Product.get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)
    
    await product.save()
    return ProductResponse(id=str(product.id), **product.model_dump(exclude={'id'}))

@router.delete("/{product_id}")
async def delete_product(product_id: str):
    """Delete product"""
    product = await Product.get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    await product.delete()
    return {"message": "Product deleted successfully"}