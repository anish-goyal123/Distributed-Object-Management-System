from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from payment.models import Payment
from order.models import Order

router = APIRouter(prefix="/payments", tags=["Payment"])

class PaymentCreate(BaseModel):
    order_id: int
    amount: float

@router.post("/") 
def process_payment(payment: PaymentCreate, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == payment.order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.status == "PAID":
        raise HTTPException(status_code=400, detail="Order is already paid")
    
    new_payment = Payment(order_id=payment.order_id, amount=payment.amount)
    db.add(new_payment)
    
    order.status = "PAID"
    db.commit()
    
    return {"message": "Payment successful", "order_id": order.id, "status": order.status}