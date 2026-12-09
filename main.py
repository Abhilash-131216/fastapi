from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

app = FastAPI()


@app.get("/")
def read_root():
    return {"message ":"hello world"}


@app.get("/greet")
def greet():
    return {"message": "Hello abhi"}


@app.get("/greet/{name}")
def greet_name(name: str,age: Optional[int] = None):
    return {"message": f"Hello {name}and your are {age} years old"}




 

    


