from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class ProdutoBase(BaseModel):
    nome: str = Field(..., min_length=1, max_length=255, example="Notebook Dell")
    descricao: Optional[str] = Field(None, max_length=1000, example="Notebook para uso profissional")
    preco: float = Field(..., gt=0, example=3500.00)
    estoque: int = Field(default=0, ge=0, example=10)
    ativo: bool = Field(default=True, example=True)

    @field_validator("preco")
    @classmethod
    def preco_deve_ser_positivo(cls, v):
        if v <= 0:
            raise ValueError("O preço deve ser maior que zero")
        return round(v, 2)


class ProdutoCreate(ProdutoBase):
    pass


class ProdutoUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=1, max_length=255)
    descricao: Optional[str] = Field(None, max_length=1000)
    preco: Optional[float] = Field(None, gt=0)
    estoque: Optional[int] = Field(None, ge=0)
    ativo: Optional[bool] = None

    @field_validator("preco")
    @classmethod
    def preco_deve_ser_positivo(cls, v):
        if v is not None and v <= 0:
            raise ValueError("O preço deve ser maior que zero")
        return round(v, 2) if v else v


class ProdutoResponse(ProdutoBase):
    id: int
    criado_em: Optional[datetime] = None
    atualizado_em: Optional[datetime] = None

    model_config = {"from_attributes": True}


class MensagemResponse(BaseModel):
    mensagem: str
