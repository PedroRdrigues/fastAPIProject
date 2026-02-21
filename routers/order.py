from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies import add_session, verify_token
from schemas.order import OrderSchema, ItemOrderSchema, ResponseOrderSchema
from models import Order, User, ItemOrder

order_router = APIRouter(
    prefix='/orders', tags=['orders'],
    dependencies=[Depends(verify_token)]
)

@order_router.get('/')
async def orders():
    """
    Rota padrão de pedidos do site.
    Somente usuários autenticados podem ter acesso aos pedidos.
    """
    return {'message': "Área de Pedidos do site"}

@order_router.post("/order")
async def create_order(order_schema: OrderSchema, session: Session=Depends(add_session), usuario: User=Depends(verify_token)):
    """Cria um pedido"""
    new_order = Order(usuario=order_schema.usuario)
    if not usuario.admin and usuario.id != new_order.usuario:
        raise HTTPException(status_code=401, detail="Você não pode criar pedidos para outros usuários")

    session.add(new_order)
    session.commit()

    return {
        "message": f"Pedido Criado com sucesso",
        "id": new_order.id
    }


@order_router.put("/order/cansel/{id_order}")
async def cancel_order(id_order: int, session: Session=Depends(add_session),usuario: User=Depends(verify_token)):
    """Cancela um pedido"""
    order = session.query(Order).filter(Order.id == id_order).first()
    if not order:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")

    if order.status == "FINALIZADO":
        raise HTTPException(status_code=401, detail="Você não pode cancelar esse pedido. Pedido já finalizado")

    if not usuario.admin and usuario.id != order.usuario:
        raise HTTPException(status_code=401, detail="Você não pode cancelar esse pedido")


    order.status = "CANCELADO"
    session.commit()

    return {
        "message": f"Pedido cancelado com sucesso:",
        "order": order,
        "itens": order.itens
    }


@order_router.get("/list")
async def list_all_orders(session: Session=Depends(add_session), usuario: User=Depends(verify_token)):
    """Lista todos os pedidos"""
    if not usuario.admin:
        raise HTTPException(status_code=401, detail="Você não tem permissão para realizar essa consulta")

    list_orders = session.query(Order).all()

    return {
        "message": "Pedidos listados com sucesso",
        "quantidade": len(list_orders),
        "pedidos": list_orders
    }

@order_router.post("/order/add-item/{id_order}")
async def add_item_order(id_order: int, item_schema: ItemOrderSchema, session: Session=Depends(add_session), usuario: User=Depends(verify_token)):
    """Adiciona um item em um pedido"""
    order = session.query(Order).filter(Order.id == id_order).first()
    if not order:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")

    if order.status == "FINALIZADO":
        raise HTTPException(status_code=401, detail="Você não pode adicionar um item nesse pedido. Pedido já finalizado")

    if not usuario.admin and usuario.id != order.usuario:
        raise HTTPException(status_code=401, detail="Você não tem permissão para adicionar um item nesse pedido.")

    new_item = ItemOrder(
        quantidade=item_schema.quantidade,
        sabor=item_schema.sabor,
        tamanho=item_schema.tamanho,
        preco_unitario=item_schema.preco_unitario,
        pedido=id_order
    )
    session.add(new_item)
    order.update_order_price()
    session.commit()

    return {
        "message": f"Item {new_item.id} adicionado com sucesso",
        "item": new_item
    }


@order_router.delete("/order/remove-item/{id_item}")
async def remove_item_order(id_item: int, session: Session=Depends(add_session), usuario: User=Depends(verify_token)):
    """Remove um item em um pedido"""
    item = session.query(ItemOrder).filter(ItemOrder.id == id_item).first()

    if not item:
        raise HTTPException(status_code=400, detail="Item do pedido não encontrado")

    order = session.query(Order).filter(Order.id == item.pedido).first()

    if order.status == "FINALIZADO":
        raise HTTPException(status_code=401, detail="Você não pode remover um item desse pedido. Pedido já finalizado")

    if not usuario.admin and usuario.id != order.usuario:
        raise HTTPException(status_code=401, detail="Você não tem permissão para adicionar um item nesse pedido.")

    session.delete(item)
    order.update_order_price()
    session.commit()

    return {
        "message": f"Item {item.id} removido com sucesso",
        "quantidade_pizzas": len(order.itens),
        "pedido": order
    }

@order_router.put("order/finish/{id_order}")
async def finish_order(id_order: int, session: Session = Depends(add_session),
                       usuario: User = Depends(verify_token)):
    """Finaliza um pedido"""
    order = session.query(Order).filter(Order.id == id_order).first()
    if not order:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")

    if order.status == "FINALIZADO":
        raise HTTPException(status_code=401, detail="Você não pode finalizar esse pedido. Pedido já finalizado")

    if not usuario.admin and usuario.id != order.usuario:
        raise HTTPException(status_code=401, detail="Você não possui permissão finalizar esse pedido")

    order.status = "FINALIZADO"
    session.commit()

    return {
        "message": f"Pedido {order.id} finalizado com sucesso:",
        "order": order
    }

@order_router.get("/order/{id_order}")
async def get_order(id_order: int, session: Session = Depends(add_session), usuario: User = Depends(verify_token)):
    """Retorna um pedido"""
    order = session.query(Order).filter(Order.id == id_order).first()
    if not order:
        HTTPException(status_code=400, detail="Pedido não encontrado")

    if not usuario.admin and usuario.id != order.usuario:
        raise HTTPException(status_code=401, detail="Você não pode visualizar esse pedido")

    return {
        "quantidade_itens": len(order.itens),
        "order": order
    }


@order_router.get("/list/my-orders", response_model=List[ResponseOrderSchema])
async def list_all_orders_from_user(session: Session=Depends(add_session), usuario: User=Depends(verify_token)):
    """Lista todos os pedidos do usuário logado"""
    list_orders = session.query(Order).filter(Order.usuario == usuario.id).all()

    return list_orders