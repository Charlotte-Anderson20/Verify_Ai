from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.core.security import hash_password,verify_password,create_token,current_user
from app.core.config import settings
from app.models.tables import User
from app.schemas.api import RegisterIn,LoginIn,TokenOut,UserOut
router=APIRouter(prefix='/api/auth',tags=['authentication'])
def pack(user): return {'id':str(user.id),'email':user.email,'full_name':user.full_name,'role':user.role}
@router.post('/register',response_model=TokenOut)
def register(data:RegisterIn,db:Session=Depends(get_db)):
    email=data.email.lower()
    if db.query(User).filter_by(email=email).first(): raise HTTPException(409,'An account with this email already exists')
    role='reviewer' if settings.bootstrap_reviewer_email and email==settings.bootstrap_reviewer_email.lower() else 'user'
    user=User(email=email,full_name=data.full_name.strip(),password_hash=hash_password(data.password),role=role)
    db.add(user); db.commit(); db.refresh(user)
    return {'access_token':create_token(user),'user':pack(user)}
@router.post('/login',response_model=TokenOut)
def login(data:LoginIn,db:Session=Depends(get_db)):
    user=db.query(User).filter_by(email=data.email.lower()).first()
    if not user or not verify_password(data.password,user.password_hash): raise HTTPException(401,'Email or password is incorrect')
    return {'access_token':create_token(user),'user':pack(user)}
@router.get('/me',response_model=UserOut)
def me(user:User=Depends(current_user)): return pack(user)
