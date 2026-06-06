from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from product.models import Product

router = APIRouter(prefix="/products", tags=["Product"])

class ProductCreate(BaseModel):
    product_id: int
    product_name: str
    product_quantity: int

class AddStockRequest(BaseModel):
    quantity_to_add: int

@router.post("/") # API 3: Create a new product
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    existing = db.query(Product).filter(Product.product_id == product.product_id).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Product ID {product.product_id} already exists.")
    
    new_product = Product(**product.dict())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@router.get("/") # API 4: Get all products
def get_all_products(db: Session = Depends(get_db)):
    return db.query(Product).all()

@router.patch("/{product_id}/add-stock") # API 5: Add stock to existing product
def add_product_stock(product_id: int, req: AddStockRequest, db: Session = Depends(get_db)):
    if req.quantity_to_add <= 0:
        raise HTTPException(status_code=400, detail="Quantity to add must be greater than zero.")

    product = db.query(Product).filter(Product.product_id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail=f"Product with ID {product_id} does not exist.")
    
    product.product_quantity += req.quantity_to_add
    db.commit()
    db.refresh(product)
    return {"message": "Stock updated successfully", "updated_product": product}