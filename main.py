"""
Modular E-Commerce Backend
Author: Anish Goyal, IIPS
"""

from fastapi import FastAPI
from database import engine, Base

from auth.router import router as auth_router
from product.router import router as product_router
from order.router import router as order_router
from payment.router import router as payment_router

from auth.models import User
from product.models import Product
from order.models import Order, OrderItem
from payment.models import Payment

# Auto-generate all tables in the MySQL database
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Modular E-Commerce API")

# Register all modules
app.include_router(auth_router)
app.include_router(product_router)
app.include_router(order_router)
app.include_router(payment_router)

@app.get("/")
def read_root():
    return {"message": "E-Commerce API is running gracefully."}