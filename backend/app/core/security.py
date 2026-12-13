from datetime import datetime,timedelta,timezone
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import Depends,HTTPException,status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.db import get_db
from app.models.tables import User
pwd=CryptContext(schemes=['argon2'],deprecated='auto')
oauth=OAuth2PasswordBearer(tokenUrl='/api/auth/login')
def hash_password(value:str)->str: return pwd.hash(value)
def verify_password(value:str,hashed:str)->bool: return pwd.verify(value,hashed)
def create_token(user:User)->str:
    exp=datetime.now(timezone.utc)+timedelta(minutes=settings.jwt_expire_minutes)
    return jwt.encode({'sub':str(user.id),'exp':exp},settings.jwt_secret,algorithm='HS256')
def current_user(token:str=Depends(oauth),db:Session=Depends(get_db))->User:
    try: uid=jwt.decode(token,settings.jwt_secret,algorithms=['HS256']).get('sub')
    except JWTError: raise HTTPException(401,'Invalid or expired access token')
    user=db.get(User,uid)
    if not user: raise HTTPException(401,'Account not found')
    return user
def reviewer(user:User=Depends(current_user))->User:
    if user.role!='reviewer': raise HTTPException(403,'Reviewer access required')
    return user
