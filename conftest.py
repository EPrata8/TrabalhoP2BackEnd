import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

os.environ["DATABASE_URL"] = "postgresql://user:password@localhost:5433/ecommerce_test"

from main import api, Entidade, abrir_sessao

url_teste = "postgresql://user:password@localhost:5433/ecommerce_test"

motor_teste = create_engine(url_teste)
FabricaSessaoTeste = sessionmaker(autocommit=False, autoflush=False, bind=motor_teste)


@pytest.fixture
def cliente():
    Entidade.metadata.create_all(bind=motor_teste)

    def sessao_de_teste():
        sessao = FabricaSessaoTeste()
        try:
            yield sessao
        finally:
            sessao.close()

    api.dependency_overrides[abrir_sessao] = sessao_de_teste

    with TestClient(api) as c:
        yield c

    api.dependency_overrides.clear()
    Entidade.metadata.drop_all(bind=motor_teste)


@pytest.fixture
def produto_cadastrado(cliente):
    corpo = {"nome": "Cadeira Gamer", "preco": 899.90, "estoque": 3, "ativo": True}
    retorno = cliente.post("/produtos", json=corpo)
    return retorno.json()
