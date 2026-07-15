from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.modules.auth.auth_service import UserSigninService
from src.modules.auth.schemas.user_schemas import UserSigninBody
from src.common.schemas.common_schema import ApiResponse
from src.modules.auth.schemas.user_schemas import AuthSchema
from src.modules.auth.auth_service import UserSignupService
from src.modules.auth.schemas.user_schemas import UserSignupBody
from src.utils.db.get_db import get_db

auth_router = APIRouter()

@auth_router.get("/auth/login")
def login():
    return {"message":"Success"}

@auth_router.post("/auth/signup",response_model=ApiResponse[AuthSchema])
def signup(body:UserSignupBody,db:Session = Depends(get_db)):
    return UserSignupService(body,db)

@auth_router.post("/auth/login",response_model=ApiResponse[AuthSchema])
def login(body:UserSigninBody,db:Session = Depends(get_db)):
    return UserSigninService(body,db)