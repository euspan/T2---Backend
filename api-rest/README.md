# API REST de Gerenciamento de Produtos

API REST completa desenvolvida com **FastAPI**, banco de dados **PostgreSQL** em container **Docker**, com testes automatizados via **Pytest**.

---

## Tecnologias

| Camada | Tecnologia |
|--------|-----------|
| API | FastAPI + Uvicorn |
| ORM | SQLAlchemy 2.x |
| Banco de dados | PostgreSQL 16 (produção) / SQLite (testes) |
| Containerização | Docker + Docker Compose |
| Testes | Pytest + HTTPX |
| Validação | Pydantic v2 |

---

## Estrutura do Projeto

```
api-rest/
├── app/
│   ├── __init__.py
│   ├── main.py          # Entrypoint FastAPI
│   ├── database.py      # Configuração SQLAlchemy
│   ├── models.py        # Modelos ORM
│   ├── schemas.py       # Schemas Pydantic
│   ├── crud.py          # Operações de banco
│   └── routers/
│       ├── __init__.py
│       └── produtos.py  # Endpoints CRUD
├── tests/
│   ├── __init__.py
│   └── test_produtos.py # Testes automatizados (31 testes)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pytest.ini
├── .env.example
└── README.md
```

---

## Entidade: Produto

| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | int | Identificador único (auto) |
| nome | string | Nome do produto (obrigatório) |
| descricao | string | Descrição (opcional) |
| preco | float | Preço > 0 (obrigatório) |
| estoque | int | Quantidade em estoque (≥ 0) |
| ativo | bool | Status do produto |
| criado_em | datetime | Timestamp de criação |
| atualizado_em | datetime | Timestamp de atualização |

---

## Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/` | Health check |
| GET | `/health` | Status da API |
| POST | `/produtos/` | Criar produto |
| GET | `/produtos/` | Listar produtos (com paginação e filtro) |
| GET | `/produtos/{id}` | Buscar produto por ID |
| PUT | `/produtos/{id}` | Atualizar produto |
| DELETE | `/produtos/{id}` | Deletar produto |
| GET | `/produtos/stats/total` | Total de produtos |

### Query params disponíveis em `GET /produtos/`:
- `skip` — registros a pular (padrão: 0)
- `limit` — máximo de registros (padrão: 100, máximo: 200)
- `apenas_ativos` — filtrar somente produtos ativos (padrão: false)

---

## Como Executar

### Pré-requisitos

- [Docker](https://docs.docker.com/get-docker/) instalado
- [Docker Compose](https://docs.docker.com/compose/install/) instalado

### 1. Clonar e configurar variáveis de ambiente

```bash
cp .env.example .env
```

Edite o `.env` se quiser alterar usuário/senha do banco.

### 2. Subir os containers

```bash
docker compose up --build
```

A API estará disponível em: **http://localhost:8000**

Documentação interativa (Swagger): **http://localhost:8000/docs**

### 3. Parar os containers

```bash
docker compose down
```

Para remover também os volumes (dados do banco):

```bash
docker compose down -v
```

---

## Como Executar os Testes

Os testes usam **SQLite em memória** e **não precisam do Docker rodando**.

### 1. Criar e ativar ambiente virtual (recomendado)

```bash
python -m venv .venv
source .venv/bin/activate      # Linux/macOS
.venv\Scripts\activate         # Windows
```

### 2. Instalar dependências

```bash
pip install -r requirements.txt
```

### 3. Rodar os testes

```bash
pytest
```

Saída esperada:

```
31 passed in X.XXs
```

### 4. Rodar com cobertura detalhada

```bash
pytest -v
```

---

## Variáveis de Ambiente

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `DATABASE_URL` | `postgresql://postgres:postgres@db:5432/produtos_db` | URL de conexão com o banco |
| `POSTGRES_USER` | `postgres` | Usuário do PostgreSQL |
| `POSTGRES_PASSWORD` | `postgres` | Senha do PostgreSQL |
| `POSTGRES_DB` | `produtos_db` | Nome do banco de dados |

---

## Exemplos de Uso (cURL)

```bash
# Criar produto
curl -X POST http://localhost:8000/produtos/ \
  -H "Content-Type: application/json" \
  -d '{"nome": "Notebook Dell", "preco": 3500.00, "estoque": 10}'

# Listar todos
curl http://localhost:8000/produtos/

# Buscar por ID
curl http://localhost:8000/produtos/1

# Atualizar
curl -X PUT http://localhost:8000/produtos/1 \
  -H "Content-Type: application/json" \
  -d '{"preco": 3200.00}'

# Deletar
curl -X DELETE http://localhost:8000/produtos/1
```
