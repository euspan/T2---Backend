import os
import pytest

# Configurar banco SQLite ANTES de importar qualquer módulo do app
os.environ["DATABASE_URL"] = "sqlite:///./test.db"

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function", autouse=False)
def db():
    from app.database import Base
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    from app.main import app
    from app.database import get_db

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app, raise_server_exceptions=True) as c:
        yield c
    app.dependency_overrides.clear()


# ─── Dados ───────────────────────────────────────────────────────────────────

PRODUTO_VALIDO = {
    "nome": "Notebook Dell",
    "descricao": "Notebook profissional 16GB RAM",
    "preco": 3500.00,
    "estoque": 10,
    "ativo": True,
}

PRODUTO_MINIMO = {
    "nome": "Mouse USB",
    "preco": 49.90,
}


def criar_produto_helper(client, dados=None):
    dados = dados or PRODUTO_VALIDO
    resp = client.post("/produtos/", json=dados)
    assert resp.status_code == 201
    return resp.json()


# ─── Health checks ───────────────────────────────────────────────────────────

class TestHealth:
    def test_root_retorna_ok(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    def test_health_retorna_healthy(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "healthy"


# ─── CREATE ──────────────────────────────────────────────────────────────────

class TestCriarProduto:
    def test_criar_produto_completo(self, client):
        resp = client.post("/produtos/", json=PRODUTO_VALIDO)
        assert resp.status_code == 201
        data = resp.json()
        assert data["nome"] == PRODUTO_VALIDO["nome"]
        assert data["preco"] == PRODUTO_VALIDO["preco"]
        assert data["estoque"] == PRODUTO_VALIDO["estoque"]
        assert data["ativo"] is True
        assert "id" in data
        assert data["id"] > 0

    def test_criar_produto_minimo(self, client):
        resp = client.post("/produtos/", json=PRODUTO_MINIMO)
        assert resp.status_code == 201
        data = resp.json()
        assert data["nome"] == "Mouse USB"
        assert data["preco"] == 49.90
        assert data["estoque"] == 0
        assert data["ativo"] is True

    def test_criar_produto_sem_nome_retorna_422(self, client):
        resp = client.post("/produtos/", json={"preco": 100.0})
        assert resp.status_code == 422

    def test_criar_produto_preco_zero_retorna_422(self, client):
        resp = client.post("/produtos/", json={"nome": "Teste", "preco": 0})
        assert resp.status_code == 422

    def test_criar_produto_preco_negativo_retorna_422(self, client):
        resp = client.post("/produtos/", json={"nome": "Teste", "preco": -10.0})
        assert resp.status_code == 422

    def test_criar_produto_estoque_negativo_retorna_422(self, client):
        resp = client.post("/produtos/", json={"nome": "Teste", "preco": 10.0, "estoque": -1})
        assert resp.status_code == 422

    def test_criar_multiplos_produtos(self, client):
        ids = set()
        for i in range(3):
            resp = client.post("/produtos/", json={"nome": f"Produto {i}", "preco": float(i + 1) * 10})
            assert resp.status_code == 201
            ids.add(resp.json()["id"])
        assert len(ids) == 3


# ─── READ ─────────────────────────────────────────────────────────────────────

class TestListarProdutos:
    def test_listar_retorna_lista_vazia(self, client):
        resp = client.get("/produtos/")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_listar_retorna_produtos_criados(self, client):
        criar_produto_helper(client)
        criar_produto_helper(client, {"nome": "Teclado", "preco": 199.90})
        resp = client.get("/produtos/")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    def test_listar_paginacao_skip(self, client):
        for i in range(5):
            criar_produto_helper(client, {"nome": f"Produto {i}", "preco": 10.0})
        resp = client.get("/produtos/?skip=3")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    def test_listar_paginacao_limit(self, client):
        for i in range(5):
            criar_produto_helper(client, {"nome": f"Produto {i}", "preco": 10.0})
        resp = client.get("/produtos/?limit=2")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    def test_listar_apenas_ativos(self, client):
        criar_produto_helper(client, {"nome": "Ativo", "preco": 10.0, "ativo": True})
        p = criar_produto_helper(client, {"nome": "Vai Inativar", "preco": 10.0, "ativo": True})
        client.put(f"/produtos/{p['id']}", json={"ativo": False})
        resp = client.get("/produtos/?apenas_ativos=true")
        assert resp.status_code == 200
        assert all(item["ativo"] for item in resp.json())
        assert len(resp.json()) == 1


class TestBuscarProduto:
    def test_buscar_produto_existente(self, client):
        criado = criar_produto_helper(client)
        resp = client.get(f"/produtos/{criado['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == criado["id"]
        assert resp.json()["nome"] == criado["nome"]

    def test_buscar_produto_inexistente_retorna_404(self, client):
        resp = client.get("/produtos/9999")
        assert resp.status_code == 404
        assert "não encontrado" in resp.json()["detail"]

    def test_buscar_produto_id_zero_retorna_404(self, client):
        resp = client.get("/produtos/0")
        assert resp.status_code == 404


# ─── UPDATE ───────────────────────────────────────────────────────────────────

class TestAtualizarProduto:
    def test_atualizar_nome(self, client):
        criado = criar_produto_helper(client)
        resp = client.put(f"/produtos/{criado['id']}", json={"nome": "Notebook Lenovo"})
        assert resp.status_code == 200
        assert resp.json()["nome"] == "Notebook Lenovo"

    def test_atualizar_preco(self, client):
        criado = criar_produto_helper(client)
        resp = client.put(f"/produtos/{criado['id']}", json={"preco": 4200.00})
        assert resp.status_code == 200
        assert resp.json()["preco"] == 4200.00

    def test_atualizar_estoque(self, client):
        criado = criar_produto_helper(client)
        resp = client.put(f"/produtos/{criado['id']}", json={"estoque": 25})
        assert resp.status_code == 200
        assert resp.json()["estoque"] == 25

    def test_desativar_produto(self, client):
        criado = criar_produto_helper(client)
        resp = client.put(f"/produtos/{criado['id']}", json={"ativo": False})
        assert resp.status_code == 200
        assert resp.json()["ativo"] is False

    def test_atualizar_multiplos_campos(self, client):
        criado = criar_produto_helper(client)
        resp = client.put(
            f"/produtos/{criado['id']}",
            json={"nome": "Novo Nome", "preco": 999.99, "estoque": 50},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["nome"] == "Novo Nome"
        assert data["preco"] == 999.99
        assert data["estoque"] == 50

    def test_atualizar_produto_inexistente_retorna_404(self, client):
        resp = client.put("/produtos/9999", json={"nome": "Teste"})
        assert resp.status_code == 404

    def test_atualizar_preco_invalido_retorna_422(self, client):
        criado = criar_produto_helper(client)
        resp = client.put(f"/produtos/{criado['id']}", json={"preco": -50.0})
        assert resp.status_code == 422

    def test_campos_nao_enviados_permanecem_iguais(self, client):
        criado = criar_produto_helper(client)
        resp = client.put(f"/produtos/{criado['id']}", json={"nome": "Só Nome"})
        data = resp.json()
        assert data["preco"] == criado["preco"]
        assert data["estoque"] == criado["estoque"]
        assert data["ativo"] == criado["ativo"]


# ─── DELETE ───────────────────────────────────────────────────────────────────

class TestDeletarProduto:
    def test_deletar_produto_existente(self, client):
        criado = criar_produto_helper(client)
        resp = client.delete(f"/produtos/{criado['id']}")
        assert resp.status_code == 200
        assert "deletado com sucesso" in resp.json()["mensagem"]

    def test_produto_deletado_nao_existe_mais(self, client):
        criado = criar_produto_helper(client)
        client.delete(f"/produtos/{criado['id']}")
        resp = client.get(f"/produtos/{criado['id']}")
        assert resp.status_code == 404

    def test_deletar_produto_inexistente_retorna_404(self, client):
        resp = client.delete("/produtos/9999")
        assert resp.status_code == 404

    def test_deletar_reduz_total(self, client):
        p1 = criar_produto_helper(client)
        p2 = criar_produto_helper(client, {"nome": "P2", "preco": 20.0})
        client.delete(f"/produtos/{p1['id']}")
        resp = client.get("/produtos/")
        assert len(resp.json()) == 1
        assert resp.json()[0]["id"] == p2["id"]


# ─── Stats ────────────────────────────────────────────────────────────────────

class TestStats:
    def test_total_zero_sem_produtos(self, client):
        resp = client.get("/produtos/stats/total")
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    def test_total_reflete_criacao_e_delecao(self, client):
        p = criar_produto_helper(client)
        assert client.get("/produtos/stats/total").json()["total"] == 1
        client.delete(f"/produtos/{p['id']}")
        assert client.get("/produtos/stats/total").json()["total"] == 0
