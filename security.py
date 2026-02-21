from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from dotenv import load_dotenv
from os import getenv

# Centralizamos a lógica de hash aqui
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_schema = OAuth2PasswordBearer(tokenUrl="auth/login-form")

load_dotenv()
SECRET_KEY=getenv("SECRET_KEY")
ALGORITHM=getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES=int(getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))
