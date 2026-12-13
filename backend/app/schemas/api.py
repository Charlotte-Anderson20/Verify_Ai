from pydantic import BaseModel, EmailStr, Field, HttpUrl, ConfigDict
from typing import Literal
Verdict=Literal['supported','partially_supported','unsupported','contradicted']
class RegisterIn(BaseModel): full_name:str=Field(min_length=2,max_length=120); email:EmailStr; password:str=Field(min_length=10,max_length=128)
class LoginIn(BaseModel): email:EmailStr; password:str=Field(min_length=1,max_length=128)
class UserOut(BaseModel): id:str; email:str; full_name:str; role:str
class TokenOut(BaseModel): access_token:str; token_type:str='bearer'; user:UserOut
class URLSourceIn(BaseModel): url:HttpUrl
class VerifyIn(BaseModel): title:str=Field(min_length=2,max_length=255); answer_text:str=Field(min_length=20,max_length=30000)
class EditReportIn(BaseModel): title:str|None=Field(default=None,min_length=2,max_length=255); is_saved:bool|None=None
class CommentIn(BaseModel): body:str=Field(min_length=1,max_length=2000)
class ReviewIn(BaseModel): verdict:Verdict; note:str|None=Field(default=None,max_length=2000)
