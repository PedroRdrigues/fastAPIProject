# Executar para rodar: uvicorn main:app --reload
from fastapi import FastAPI
from passlib.context import CryptContext
from dotenv import load_dotenv
from os import getenv

load_dotenv()
SECRET_KEY=getenv("SECRET_KEY")
app = FastAPI()
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

from routers.auth import auth_router
from routers.order import order_router




app.include_router(auth_router)
app.include_router(order_router)
