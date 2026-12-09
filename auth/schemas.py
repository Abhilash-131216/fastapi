from pydantic import BaseModel,EmailStr



##scheman for new user create
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
##schema for user login
class UserLogin(BaseModel):
    username: str
    password: str    

