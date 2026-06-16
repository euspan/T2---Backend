from sqlalchemy.orm import Session
from typing import List, Optional
from app.models import Produto
from app.schemas import ProdutoCreate, ProdutoUpdate


def criar_produto(db: Session, produto: ProdutoCreate) -> Produto:
    db_produto = Produto(**produto.model_dump())
    db.add(db_produto)
    db.commit()
    db.refresh(db_produto)
    return db_produto


def listar_produtos(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    apenas_ativos: bool = False,
) -> List[Produto]:
    query = db.query(Produto)
    if apenas_ativos:
        query = query.filter(Produto.ativo == True)
    return query.offset(skip).limit(limit).all()


def buscar_produto(db: Session, produto_id: int) -> Optional[Produto]:
    return db.query(Produto).filter(Produto.id == produto_id).first()


def atualizar_produto(
    db: Session, produto_id: int, produto_data: ProdutoUpdate
) -> Optional[Produto]:
    db_produto = buscar_produto(db, produto_id)
    if not db_produto:
        return None
    dados = produto_data.model_dump(exclude_unset=True)
    for campo, valor in dados.items():
        setattr(db_produto, campo, valor)
    db.commit()
    db.refresh(db_produto)
    return db_produto


def deletar_produto(db: Session, produto_id: int) -> bool:
    db_produto = buscar_produto(db, produto_id)
    if not db_produto:
        return False
    db.delete(db_produto)
    db.commit()
    return True


def contar_produtos(db: Session) -> int:
    return db.query(Produto).count()
