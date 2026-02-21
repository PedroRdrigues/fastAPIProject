from sqlalchemy import create_engine, Column, String, Integer, Boolean, Float, ForeignKey, event
from sqlalchemy.orm import declarative_base, relationship
from security import bcrypt_context
from os import getenv

# Criar Base de dados
db_url = getenv("URL_DB")
if not db_url:
    raise ValueError("A variável de ambiente URL_DB não foi configurada!")
db = create_engine(db_url)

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


@event.listens_for(User.__table__, 'after_create')
def insert_initial_admin(target, connection, **kw):
    # Dica: Em um projeto real, use hash para a senha (ex: passlib ou bcrypt)
    # E nunca deixe senhas expostas no código; use Variáveis de Ambiente.
    encrypted_password = bcrypt_context.hash(getenv("ADMIN_DB_PASS"))
    connection.execute(
        target.insert().values(
            nome=getenv("ADMIN_DB_USER"),
            email=getenv("ADMIN_DB_EMAIL"),
            senha=encrypted_password,
            ativo=True,
            admin=True
        )
    )


# Criar as tabelas (o evento será disparado aqui se a tabela não existir)
Base.metadata.create_all(db)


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
    itens = relationship("ItemOrder", cascade="all, delete-orphan")

    def __init__(self, usuario, status='PENDENTE', preco=0):
        self.usuario = usuario
        self.status = status
        self.preco = preco

    def update_order_price(self) -> None:
        self.preco = sum(i.preco_unitario * i.quantidade for i in self.itens)
        self.preco = float(f"{self.preco:.2f}")


# Tabela ItensPedido
class ItemOrder(Base):
    __tablename__ = "items_order"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    quantidade = Column("quantidade", Integer)
    sabor = Column("sabor", String, nullable=False)
    tamanho = Column("tamanho", String)
    preco_unitario = Column("preco_unitario", Float, nullable=False)
    pedido = Column("pedido", Integer, ForeignKey('orders.id'), nullable=False)

    def __init__(self, quantidade, sabor, tamanho, preco_unitario, pedido):
        self.quantidade = quantidade
        self.sabor = sabor
        self.tamanho = tamanho
        self.preco_unitario = preco_unitario
        self.pedido = pedido
