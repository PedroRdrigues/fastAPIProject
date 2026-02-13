from fastapi import APIRouter, Depends, HTTPException
from models import Usuario
from dependencies import addSession
from main import bcrypt_context
from schemas import UserSchema

auth_router = APIRouter(prefix='/auth', tags=['auth'])

@auth_router.get('/')
async def auth():
    """
    Rota padrão de autenticação do site.
    """
    return {
        'message': 'Área de autenticação do site',
        'authenticated': False
    }


@auth_router.post('/singup')
async def singup(userschema: UserSchema, session=Depends(addSession)):
    usuario = session.query(Usuario).filter(Usuario.email == userschema.email).first()
    if usuario:
        raise HTTPException(status_code=400, detail='Usuário ja cadastrado')
    else:
        encryptedPassword = bcrypt_context.hash(userschema.password)
        newUsuario = Usuario(
            nome=userschema.name, email=userschema.email, senha=encryptedPassword,
            ativo=userschema.ativo, admin=userschema.admin
        )
        session.add(newUsuario)
        session.commit()

        return {'message': f'Usuário Cadastrado com sucesso {userschema.email}'}
