from fastapi import HTTPException
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.common.response_filter import success_response
from src.models.user import User

from src.modules.auth.schemas.user_schemas import UserSignupBody
from src.utils.jwt.jwt_service import create_access_token

password_hash = PasswordHash.recommended()

def UserSignupService(body:UserSignupBody,db:Session):
    try:
        stmt = select(User).where(User.email == body.email)

        user = db.scalar(stmt)

        hashed_user_pass = password_hash.hash(body.password)
        if user:
            raise HTTPException(status_code=400, detail="User With Email already exists")


        new_user = User(
            email = body.email,
            name = body.name,
            password = hashed_user_pass,
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        token = create_access_token(user)

        return success_response(message="Success",statusCode=201, data={"token": token,user:new_user})
    except Exception as e:
        print("Signup Error",e)
        raise HTTPException(status_code=500,detail=e.__str__())