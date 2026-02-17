from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from dependencies import add_session
from schemas import OrderSchema
from models import Order

order_router = APIRouter(prefix='/orders', tags=['order'])

@order_router.get('/')
async def order():
    """
    Rota padrão de pedidos do site.\n
    Somente usuários autenticados podem ter acesso aos pedidos.
    """
    return {'message': "Área de Pedidos do site"}

@order_router.post("/order")
async def create_order(order_schema: OrderSchema, session: Session = Depends(add_session)):
    new_order = Order(usuario=order_schema.usuario)
    session.add(new_order)
    session.commit()
    return {"message": f"Pedido Criado com sucesso: ID Pedido: {new_order.id}"}