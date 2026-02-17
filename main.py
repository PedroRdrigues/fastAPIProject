# Executar para rodar: uvicorn main:app --reload
from fastapi import FastAPI
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from dotenv import load_dotenv
from os import getenv

load_dotenv()
SECRET_KEY=getenv("SECRET_KEY")
ALGORITHM=getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES=int(getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

app = FastAPI()
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_schema = OAuth2PasswordBearer(tokenUrl="auth/login-form")

from routers.auth import auth_router
from routers.order import order_router




app.include_router(auth_router)
app.include_router(order_router)
