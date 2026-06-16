import os
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean
from sqlalchemy.orm import declarative_base, Session, sessionmaker
from pydantic import BaseModel, field_validator
from typing import Optional

url_conexao = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/ecommerce")

motor_banco = create_engine(url_conexao)
FabricaSessao = sessionmaker(autocommit=False, autoflush=False, bind=motor_banco)
Entidade = declarative_base()


class Produto(Entidade):
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    preco = Column(Float, nullable=False)
    estoque = Column(Integer, default=0)
    ativo = Column(Boolean, default=True)


class EsquemaCriacao(BaseModel):
    nome: str
    preco: float
    estoque: int = 0
    ativo: bool = True

    @field_validator("nome")
    @classmethod
    def validar_nome(cls, valor):
        if not valor or not valor.strip():
            raise ValueError("O nome não pode ser vazio")
        return valor

    @field_validator("preco")
    @classmethod
    def validar_preco(cls, valor):
        if valor <= 0:
            raise ValueError("O preço deve ser maior que zero")
        return valor


class EsquemaAtualizacao(BaseModel):
    nome: Optional[str] = None
    preco: Optional[float] = None
    estoque: Optional[int] = None
    ativo: Optional[bool] = None

    @field_validator("nome")
    @classmethod
    def validar_nome(cls, valor):
        if valor is not None and not valor.strip():
            raise ValueError("O nome não pode ser vazio")
        return valor

    @field_validator("preco")
    @classmethod
    def validar_preco(cls, valor):
        if valor is not None and valor <= 0:
            raise ValueError("O preço deve ser maior que zero")
        return valor


class EsquemaResposta(BaseModel):
    id: int
    nome: str
    preco: float
    estoque: int
    ativo: bool

    model_config = {"from_attributes": True}


def abrir_sessao():
    sessao = FabricaSessao()
    try:
        yield sessao
    finally:
        sessao.close()


api = FastAPI(title="Catálogo de Produtos")


@api.get("/produtos", response_model=list[EsquemaResposta], status_code=200)
def listar_produtos(sessao: Session = Depends(abrir_sessao)):
    return sessao.query(Produto).all()


@api.post("/produtos", response_model=EsquemaResposta, status_code=201)
def criar_produto(dados: EsquemaCriacao, sessao: Session = Depends(abrir_sessao)):
    registro = Produto(**dados.model_dump())
    sessao.add(registro)
    sessao.commit()
    sessao.refresh(registro)
    return registro


@api.get("/produtos/{id}", response_model=EsquemaResposta, status_code=200)
def buscar_produto(id: int, sessao: Session = Depends(abrir_sessao)):
    registro = sessao.query(Produto).filter(Produto.id == id).first()
    if not registro:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return registro


@api.patch("/produtos/{id}", response_model=EsquemaResposta, status_code=200)
def atualizar_produto(id: int, dados: EsquemaAtualizacao, sessao: Session = Depends(abrir_sessao)):
    registro = sessao.query(Produto).filter(Produto.id == id).first()
    if not registro:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    alteracoes = dados.model_dump(exclude_unset=True)
    for campo, valor in alteracoes.items():
        setattr(registro, campo, valor)
    sessao.commit()
    sessao.refresh(registro)
    return registro


@api.delete("/produtos/{id}", status_code=204)
def remover_produto(id: int, sessao: Session = Depends(abrir_sessao)):
    registro = sessao.query(Produto).filter(Produto.id == id).first()
    if not registro:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    sessao.delete(registro)
    sessao.commit()
