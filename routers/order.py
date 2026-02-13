from fastapi import APIRouter

order_router = APIRouter(prefix='/order', tags=['order'])

@order_router.get('/')
async def order():
    """
    Rota padrão de pedidos do site.\n
    Somente usuários autenticados podem ter acesso aos pedidos.
    """
    return {'message': "Área de Pedidos do site"}

