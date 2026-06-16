from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List
from app import crud, schemas
from app.database import get_db

router = APIRouter()


@router.post(
    "/",
    response_model=schemas.ProdutoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Criar produto",
    description="Cria um novo produto no banco de dados.",
)
def criar_produto(produto: schemas.ProdutoCreate, db: Session = Depends(get_db)):
    return crud.criar_produto(db, produto)


@router.get(
    "/",
    response_model=List[schemas.ProdutoResponse],
    summary="Listar produtos",
    description="Retorna lista paginada de produtos.",
)
def listar_produtos(
    skip: int = Query(default=0, ge=0, description="Registros a pular"),
    limit: int = Query(default=100, ge=1, le=200, description="Máximo de registros"),
    apenas_ativos: bool = Query(default=False, description="Filtrar apenas ativos"),
    db: Session = Depends(get_db),
):
    return crud.listar_produtos(db, skip=skip, limit=limit, apenas_ativos=apenas_ativos)


@router.get(
    "/{produto_id}",
    response_model=schemas.ProdutoResponse,
    summary="Buscar produto por ID",
)
def buscar_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = crud.buscar_produto(db, produto_id)
    if not produto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produto com ID {produto_id} não encontrado.",
        )
    return produto


@router.put(
    "/{produto_id}",
    response_model=schemas.ProdutoResponse,
    summary="Atualizar produto",
    description="Atualiza campos de um produto existente (parcial ou total).",
)
def atualizar_produto(
    produto_id: int,
    produto_data: schemas.ProdutoUpdate,
    db: Session = Depends(get_db),
):
    produto = crud.atualizar_produto(db, produto_id, produto_data)
    if not produto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produto com ID {produto_id} não encontrado.",
        )
    return produto


@router.delete(
    "/{produto_id}",
    response_model=schemas.MensagemResponse,
    summary="Deletar produto",
)
def deletar_produto(produto_id: int, db: Session = Depends(get_db)):
    sucesso = crud.deletar_produto(db, produto_id)
    if not sucesso:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produto com ID {produto_id} não encontrado.",
        )
    return {"mensagem": f"Produto {produto_id} deletado com sucesso."}


@router.get(
    "/stats/total",
    response_model=dict,
    summary="Total de produtos",
)
def total_produtos(db: Session = Depends(get_db)):
    total = crud.contar_produtos(db)
    return {"total": total}
