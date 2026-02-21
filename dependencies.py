from fastapi import Depends, HTTPException
from models import db, User
from security import SECRET_KEY, ALGORITHM, oauth2_schema
from sqlalchemy.orm import sessionmaker, Session
from jose import jwt, JWTError


def add_session():
    try:
        Session = sessionmaker(bind=db)
        session = Session()
        yield session
    finally:
        session.close()

def verify_token(token:str = Depends(oauth2_schema) , session: Session=Depends(add_session)):
    try:
        dict_info=jwt.decode(token, SECRET_KEY, ALGORITHM)
        id_user = int(dict_info.get("sub"))
    except JWTError:
        raise HTTPException(status_code=401, detail="Acesso negado, verifique a validade do token")
    usuario = session.query(User).filter(User.id == id_user).first()
    if not usuario:
        raise HTTPException(status_code=401, detail="Acesso invalido")
    return usuario

