# Catálogo de Produtos — API REST

Uma API para gerenciar produtos de um e-commerce, desenvolvida com FastAPI e PostgreSQL. Dá pra criar, consultar, editar e remover produtos, tudo persistido num banco de dados real rodando via Docker.

---

## Tecnologias usadas

- **FastAPI** — framework web
- **SQLAlchemy** — ORM para o banco de dados
- **PostgreSQL** — banco de dados relacional
- **Docker** — para containerizar o banco e a aplicação
- **Pytest** — para os testes automatizados

---

## Antes de começar

Você vai precisar ter instalado na sua máquina:

- Docker Desktop (com o serviço rodando)
- Python 3.12 ou superior

---

## Como rodar a aplicação

Sobe o banco e a API de uma vez com:

```bash
docker-compose up -d db app
```

Depois de alguns segundos a API já vai estar disponível. Acesse:

- API: http://localhost:8000
- Documentação interativa: http://localhost:8000/docs

---

## Como rodar os testes

Primeiro instale as dependências:

```bash
pip install -r requirements.txt
```

Depois sobe o banco de teste e roda o pytest:

```bash
docker-compose up -d db_test && pytest --cov=main -v
```

Se tudo estiver certo, todos os testes vão passar com cobertura acima de 90%.

---

## Rotas da API

| Método | Endpoint | O que faz |
|--------|----------|-----------|
| GET | /produtos | Retorna todos os produtos cadastrados |
| POST | /produtos | Cadastra um novo produto |
| GET | /produtos/{id} | Retorna um produto específico pelo id |
| PATCH | /produtos/{id} | Atualiza os dados de um produto |
| DELETE | /produtos/{id} | Remove um produto do catálogo |

---

## Exemplo de uso

Criando um produto:

```json
POST /produtos
{
  "nome": "Teclado Mecânico",
  "preco": 320.00,
  "estoque": 15
}
```

Atualizando só o preço:

```json
PATCH /produtos/1
{
  "preco": 289.90
}
```

---

## Sobre os testes

Os testes rodam contra um banco PostgreSQL real (porta 5433), não contra um banco em memória. Isso garante que o comportamento nos testes é o mesmo que em produção.

Cada teste começa com o banco zerado e termina com ele limpo de novo, isso é feito automaticamente pela fixture `cliente` no `conftest.py`, que cria as tabelas antes do teste e as destrói no final. Nenhum teste depende do resultado de outro.
