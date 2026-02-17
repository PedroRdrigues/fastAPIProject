from sqlalchemy import create_engine, Column, String, Integer, Boolean, Float, ForeignKey
from sqlalchemy.orm import declarative_base

# Criar Base de dados
db = create_engine('postgresql://postgres:123123@localhost:5432/postgres')

# Criar Banco de dados
Base = declarative_base()

# Criar Classes/Tabelas do banco

# Tabela Usuario
class User(Base):
    __tablename__ = "users"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String, nullable=False)
    email = Column("email", String, nullable=False)
    senha = Column("senha", String, nullable=False)
    ativo = Column("ativo", Boolean, default=True)
    admin = Column("admin", Boolean, default=False)

    def __init__(self, nome, email, senha, ativo=True, admin=False):
        self.nome = nome
        self.email = email
        self.senha = senha
        self.ativo = ativo
        self.admin = admin


# Tabela Pedido
class Order(Base):
    __tablename__ = "orders"

    # STATUS_PEDIDOS = (
    #     ("PENDENTE", "PENDENTE"),
    #     ("CANCELADO", "CANCELADO"),
    #     ("FINALIZADO", "FINALIZADO")
    # )

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    status = Column("status", String, nullable=False, default="PENDENTE")
    usuario = Column("usuario", Integer, ForeignKey('users.id'), nullable=False)
    preco = Column("preco", Float, nullable=False)
    itens = ...

    def __init__(self, usuario, status='PENDENTE', preco=0):
        self.usuario = usuario
        self.status = status
        self.preco = preco


# Tabela ItensPedido
class ItemOrder(Base):
    __tablename__ = "items_order"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    quantidade = Column("quantidade", Integer)
    sabor = Column("sabor", String, nullable=False)
    tamanho = Column("tamanho", String)
    preco_unitario = Column("preco_unitario", Float, nullable=False)
    pedido = Column("pedido", Integer, ForeignKey('orders.id'), nullable=False)

    def __init__(self, quantidade, sabor, tamanho, pedido):
        self.quantidade = quantidade
        self.sabor = sabor
        self.tamanho = tamanho
        self.pedido = pedido
