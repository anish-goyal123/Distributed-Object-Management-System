from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from auth.models import User

router = APIRouter(prefix="/auth", tags=["Auth"])

class AuthRequest(BaseModel):
    username: str
    password: str

@router.post("/register") # API 1: Register User
def register_user(req: AuthRequest, db: Session = Depends(get_db)):
    # 1. PREVENT DOUBLE REGISTRATION
    # Check if a user with this exact username already exists
    existing_user = db.query(User).filter(User.username == req.username).first()
    if existing_user:
        raise HTTPException(
            status_code=400, 
            detail="This username is already registered. Please use a different username or login."
        )
    
    new_user = User(username=req.username, password_hash=req.password)
    db.add(new_user)
    db.commit()
    return {"message": "User registered successfully. You can now login."}

@router.post("/login") # API 2: Login User
def login_user(req: AuthRequest, db: Session = Depends(get_db)):
    # 2. ENFORCE REGISTRATION BEFORE LOGIN
    # First, check if the username even exists in the database
    user = db.query(User).filter(User.username == req.username).first()
    
    if not user:
        raise HTTPException(
            status_code=404, 
            detail="User not found. Please register first before trying to login."
        )
    
    # Next, verify if the password matches the database
    if user.password_hash != req.password:
        raise HTTPException(
            status_code=401, 
            detail="Incorrect password."
        )
        
    return {"message": "Login successful", "user_id": user.id}