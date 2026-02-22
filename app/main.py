from fastapi import FastAPI
from app.api.v1 import auth_api
from app.api.v1 import expense_api


app = FastAPI()


PREFIX_URL="/api/v1"


app.include_router(auth_api.router, prefix=PREFIX_URL)
app.include_router(expense_api.router, prefix=PREFIX_URL)


@app.get("/")
def say_hello():
    return "Hello world"