import os
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from auth import model, schemas, utils
from auth. auth_database import get_db
from jose import jwt
from datetime import datetime, timedelta
from jose import JWTError

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is missing. Set it in the local .env file.")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# helper function taht takes user data 
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


app = FastAPI()

@app.post("/signup")
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Check if the user already exists
    existing_username = db.query(model.User).filter(model.User.username == user.username).first()
    existing_email = db.query(model.User).filter(model.User.email == user.email).first()
    if existing_username:
        raise HTTPException(status_code=400, detail="Username already registered")
    if existing_email:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Hash the password
    hashed_password = utils.hash_password(user.password)

    # Create a new user instance
    new_user = model.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        role="user"
    )

    # save user to database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Return the value(excluding password)
    return {'id': new_user.id, 'username': new_user.username, 'email': new_user.email, 'role': new_user.role}


@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(model.User).filter(model.User.username == form_data.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    if not utils.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    token_data = {"sub": user.username, "role": user.role}
    access_token = create_access_token(data=token_data)
    return {"access_token": access_token, "token_type": "bearer"}

OAuth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")
def get_current_user(token: str = Depends(OAuth2_scheme)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        if username is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    return {"username": username, "role": role}


@app.get("/protected")
def protected_route(current_user: dict = Depends(get_current_user)):
    return {"message": f"Hello, {current_user['username']}! You have access to this protected route."}


def require_role(allowed_role:list[str]):
    def role_checker(current_user: dict = Depends(get_current_user)):
        user_role = current_user.get("role")
        if user_role not in allowed_role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="not enough permissions.")

        return current_user
    return role_checker

@app.get("/profile")
def profile(current_user: dict = Depends(require_role(["user", "admin"]))):  
    return {"message": f"profile of {current_user['username']} ({current_user['role']})"}


@app.get("/users/dashboard")
def dashboard(current_user: dict = Depends(require_role(["admin"]))):
    return {"message": "Welcome admin"}

@app.get("/admin/dashboard")
def admin_dashboard(current_user: dict = Depends(require_role(["admin"]))):
    return {"message": "Welcome to the admin dashboard!"}


@app.get("/admin")
def admin_route(current_user: dict = Depends(require_role(["admin"]))):
    return {"message": f"Hello, {current_user['username']}! You have access to this admin route."}

@app.get("/user")
def user_route(current_user: dict = Depends(require_role(["user", "admin"]))):
    return {"message": f"Hello, {current_user['username']}! You have access to this user route."}


@app.get("/open")
def open_route():
    return {"message": "This route is open to everyone."}

