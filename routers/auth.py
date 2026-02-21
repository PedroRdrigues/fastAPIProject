from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from models import User
from sqlalchemy.orm import Session
from dependencies import add_session, verify_token
from security import bcrypt_context
from schemas.auth import UserSchema, LoginSchema
from utils.auth import get_token, authenticated_user
from datetime import timedelta

auth_router = APIRouter(prefix='/auth', tags=['auth'])

@auth_router.get('/')
async def auth(session: Session = Depends(verify_token)):
    """
    Rota padrão de autenticação do site.
    """
    return {
        'message': 'Área de autenticação do site',
        'authenticated': False
    }

@auth_router.post('/singup')
async def singup(user_schema: UserSchema, session: Session=Depends(add_session), usuario_admin: User=Depends(verify_token)):
    """Cadastro de usuários"""
    usuario = session.query(User).filter(User.email == user_schema.email).first()
    if usuario:
        raise HTTPException(status_code=400, detail='Usuário ja cadastrado')
    elif not usuario_admin.admin:
        raise HTTPException(status_code=401, detail='Somente Administradores podem cadastrar novos usuários')
    else:
        encrypted_password = bcrypt_context.hash(user_schema.password)
        new_usuario = User(
            nome=user_schema.name, email=user_schema.email, senha=encrypted_password,
            ativo=user_schema.ativo, admin=user_schema.admin
        )
        session.add(new_usuario)
        session.commit()

        return {'message': f'Usuário Cadastrado com sucesso {user_schema.email}'}

@auth_router.post("/login")
async def login(login_schema: LoginSchema, session: Session=Depends(add_session)):
    """Login de usuário"""
    usuario = authenticated_user(login_schema.email, login_schema.password, session)
    if not usuario:
        raise HTTPException(status_code=400, detail="Usuário não cadastrado ou credenciais inválidas")
    else:
        access_token = get_token(usuario.id)
        refresh_token = get_token(usuario.id, token_duration=timedelta(days=7))
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

@auth_router.post("/login-form")
async def login_form(form_data: OAuth2PasswordRequestForm=Depends(), session: Session=Depends(add_session)):
    """login de usuario via form para autenticação no FastAPI docs"""
    usuario = authenticated_user(form_data.username, form_data.password, session)
    if not usuario:
        raise HTTPException(status_code=400, detail="Usuário não cadastrado ou credenciais inválidas")
    else:
        access_token = get_token(usuario.id)
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }

@auth_router.get('/refresh')
async def use_refresh_token(usuario:User=Depends(verify_token)):
    """Uso do refresh token"""
    access_token = get_token(usuario.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


