from models import User
from security import bcrypt_context, ACCESS_TOKEN_EXPIRE_MINUTES, ALGORITHM, SECRET_KEY
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone


def get_token(id_user, token_duration=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)):
    expiration_date = datetime.now(timezone.utc) + token_duration
    dict_info = {"sub": str(id_user), "exp": expiration_date}
    encoded_jwt = jwt.encode(dict_info,SECRET_KEY, ALGORITHM)
    token = encoded_jwt

    return token

def authenticated_user(email, password, session):
    usuario = session.query(User).filter(User.email == email).first()
    if not usuario:
        return False
    elif not bcrypt_context.verify(password, usuario.senha):
        return False

    return usuario
