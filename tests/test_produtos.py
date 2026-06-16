import pytest


def test_catalogo_vazio_ao_iniciar(cliente):
    retorno = cliente.get("/produtos")
    assert retorno.status_code == 200
    assert retorno.json() == []


def test_produto_criado_com_sucesso(cliente):
    corpo = {"nome": "Monitor 27 polegadas", "preco": 1299.90, "estoque": 8}
    retorno = cliente.post("/produtos", json=corpo)
    assert retorno.status_code == 201
    produto = retorno.json()
    assert produto["id"] is not None
    assert produto["nome"] == "Monitor 27 polegadas"
    assert produto["preco"] == 1299.90
    assert produto["estoque"] == 8
    assert produto["ativo"] is True


def test_produto_aparece_apos_cadastro(cliente):
    cliente.post("/produtos", json={"nome": "Teclado Mecânico", "preco": 320.00})
    retorno = cliente.get("/produtos")
    assert retorno.status_code == 200
    nomes = [p["nome"] for p in retorno.json()]
    assert "Teclado Mecânico" in nomes


def test_busca_produto_pelo_id(produto_cadastrado, cliente):
    cod = produto_cadastrado["id"]
    retorno = cliente.get(f"/produtos/{cod}")
    assert retorno.status_code == 200
    assert retorno.json()["id"] == cod


def test_busca_id_que_nao_existe(cliente):
    retorno = cliente.get("/produtos/88888")
    assert retorno.status_code == 404
    assert retorno.json()["detail"] == "Produto não encontrado"


def test_atualizar_nome_do_produto(produto_cadastrado, cliente):
    cod = produto_cadastrado["id"]
    retorno = cliente.patch(f"/produtos/{cod}", json={"nome": "Cadeira Ergonômica"})
    assert retorno.status_code == 200
    assert retorno.json()["nome"] == "Cadeira Ergonômica"


def test_atualizar_preco_do_produto(produto_cadastrado, cliente):
    cod = produto_cadastrado["id"]
    retorno = cliente.patch(f"/produtos/{cod}", json={"preco": 749.90})
    assert retorno.status_code == 200
    assert retorno.json()["preco"] == 749.90


def test_atualizar_multiplos_campos(produto_cadastrado, cliente):
    cod = produto_cadastrado["id"]
    retorno = cliente.patch(f"/produtos/{cod}", json={"estoque": 10, "ativo": False})
    assert retorno.status_code == 200
    produto = retorno.json()
    assert produto["estoque"] == 10
    assert produto["ativo"] is False


def test_atualizar_produto_inexistente(cliente):
    retorno = cliente.patch("/produtos/88888", json={"nome": "Qualquer"})
    assert retorno.status_code == 404
    assert retorno.json()["detail"] == "Produto não encontrado"


def test_atualizar_com_preco_invalido(produto_cadastrado, cliente):
    cod = produto_cadastrado["id"]
    retorno = cliente.patch(f"/produtos/{cod}", json={"preco": -10.0})
    assert retorno.status_code == 422


def test_remover_produto_existente(produto_cadastrado, cliente):
    cod = produto_cadastrado["id"]
    retorno = cliente.delete(f"/produtos/{cod}")
    assert retorno.status_code == 204


def test_produto_some_apos_remocao(produto_cadastrado, cliente):
    cod = produto_cadastrado["id"]
    cliente.delete(f"/produtos/{cod}")
    retorno = cliente.get(f"/produtos/{cod}")
    assert retorno.status_code == 404


def test_remover_id_que_nao_existe(cliente):
    retorno = cliente.delete("/produtos/88888")
    assert retorno.status_code == 404
    assert retorno.json()["detail"] == "Produto não encontrado"


@pytest.mark.parametrize("corpo", [
    {"nome": "",     "preco": 50.0},
    {"nome": "   ",  "preco": 50.0},
    {"nome": "X",    "preco": 0.0},
    {"nome": "X",    "preco": -1.0},
    {"preco": 50.0},
    {"nome": "X"},
])
def test_rejeita_dados_invalidos(cliente, corpo):
    retorno = cliente.post("/produtos", json=corpo)
    assert retorno.status_code == 422


def test_banco_reinicia_entre_testes(cliente):
    retorno = cliente.get("/produtos")
    assert retorno.status_code == 200
    assert len(retorno.json()) == 0


def test_listagem_com_varios_produtos(cliente):
    cliente.post("/produtos", json={"nome": "SSD 1TB", "preco": 350.0})
    cliente.post("/produtos", json={"nome": "Memória RAM", "preco": 210.0})
    cliente.post("/produtos", json={"nome": "Placa de Vídeo", "preco": 2100.0})
    retorno = cliente.get("/produtos")
    assert retorno.status_code == 200
    assert len(retorno.json()) == 3


def test_valores_padrao_aplicados(cliente):
    retorno = cliente.post("/produtos", json={"nome": "Mousepad XL", "preco": 79.90})
    produto = retorno.json()
    assert produto["estoque"] == 0
    assert produto["ativo"] is True
