from uuid import UUID

from pydantic import BaseModel, Field, EmailStr


class UserSchema(BaseModel):
    id:UUID = Field(...,description="User's id")
    name:str = Field(...,description="User's name")
    email:str = Field(...,description="User's email")

class AuthSchema(BaseModel):
    user:UserSchema = Field(...,description="User's data")
    token:str = Field(...,description="User's token")

class UserSignupBody(BaseModel):
    name:str = Field(...,description="User's name")
    email:str = Field(EmailStr,description="User's email")
    password:str = Field(...,description="User's password")

class UserSigninBody(BaseModel):
    email: str = Field(EmailStr, description="User's email")
    password: str = Field(..., description="User's password")