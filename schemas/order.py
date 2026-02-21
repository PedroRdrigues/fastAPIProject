from pydantic import BaseModel
from typing import List


class OrderSchema(BaseModel):
    usuario: int

    class Config:
        from_attributes = True

class ItemOrderSchema(BaseModel):
    quantidade: int
    sabor: str
    tamanho: str
    preco_unitario: float

    class Config:
        from_attributes = True

class ResponseOrderSchema(BaseModel):
    id: int
    status: str
    preco: float
    itens: List[ItemOrderSchema]

    class Config:
        from_attributes = True

