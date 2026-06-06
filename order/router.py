from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from database import get_db
from order.models import Order, OrderItem
from product.models import Product

router = APIRouter(prefix="/orders", tags=["Order"])

# Schema explicitly expects the parallel arrays
class OrderBatchSchema(BaseModel):
    product_id: List[int]
    quantity: List[int]

class OrderCreate(BaseModel):
    user_id: int
    items: List[OrderBatchSchema]

@router.post("/") 
def create_order(order_req: OrderCreate, db: Session = Depends(get_db)):
    successful_items = []
    failed_items = []

    # 1. Validation and Sorting Phase
    for batch in order_req.items:
        # Prevent parallel array mismatch errors (e.g. 3 IDs but only 2 quantities)
        if len(batch.product_id) != len(batch.quantity):
            raise HTTPException(
                status_code=400, 
                detail="The number of product IDs and quantities must match exactly."
            )

        # zip() pairs the arrays: (product_id[0], quantity[0]), (product_id[1], quantity[1])...
        for pid, qty in zip(batch.product_id, batch.quantity):
            product = db.query(Product).filter(Product.product_id == pid).first()
            
            if not product:
                failed_items.append({"product_id": pid, "reason": "Product does not exist"})
                continue
                
            if product.product_quantity < qty:
                failed_items.append({
                    "product_id": pid, 
                    "reason": f"Insufficient stock. Requested: {qty}, Available: {product.product_quantity}"
                })
                continue
                
            # If valid, hold in memory to process as a single transaction
            successful_items.append({"product": product, "qty": qty})

    # If literally nothing was available, fail the whole request
    if not successful_items:
        raise HTTPException(
            status_code=400, 
            detail={"message": "Order failed. No items were available.", "failed_items": failed_items}
        )

    # 2. Execution Phase (Only for successful items)
    new_order = Order(user_id=order_req.user_id)
    db.add(new_order)
    db.commit() 
    db.refresh(new_order)

    for item in successful_items:
        product = item["product"]
        qty = item["qty"]
        
        # Deduct stock
        product.product_quantity -= qty 
        
        # Log the item against the order
        order_item = OrderItem(
            order_id=new_order.id,
            product_id=product.product_id,
            quantity=qty
        )
        db.add(order_item)

    db.commit()

    # 3. Response Formatting
    response = {
        "message": "Order processed successfully." if not failed_items else "Order partially processed.",
        "order_id": new_order.id,
        "items_ordered": [{"product_id": item["product"].product_id, "quantity": item["qty"]} for item in successful_items]
    }
    
    # Append the warning about failed items if there are any
    if failed_items:
        response["failed_items"] = failed_items

    return response

@router.get("/{order_id}") 
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
    return {"order": order, "items": items}