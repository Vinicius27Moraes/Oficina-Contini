import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers import clientes

client = TestClient(app)

CLIENTE_OK = {"nome": "Maria Silva", "telefone": "44999998888"}


@pytest.fixture(autouse=True)
def limpar_memoria():
    clientes.resetar()
    yield


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_ready():
    assert client.get("/health/ready").status_code == 200


def test_swagger_e_openapi_disponiveis():
    assert client.get("/docs").status_code == 200
    r = client.get("/openapi.json")
    assert r.status_code == 200
    assert r.json()["info"]["title"] == "Oficina API"
    assert "/api/v1/clientes" in r.json()["paths"]


def test_criar_e_buscar_cliente():
    r = client.post("/api/v1/clientes", json=CLIENTE_OK)
    assert r.status_code == 201
    assert r.headers["location"] == "/api/v1/clientes/1"
    assert r.json()["id"] == 1

    r = client.get("/api/v1/clientes/1")
    assert r.status_code == 200
    assert r.json()["nome"] == "Maria Silva"


def test_telefone_invalido_retorna_422():
    r = client.post("/api/v1/clientes", json={"nome": "Ana", "telefone": "123"})
    assert r.status_code == 422


def test_telefone_duplicado_retorna_409():
    client.post("/api/v1/clientes", json=CLIENTE_OK)
    r = client.post("/api/v1/clientes", json=CLIENTE_OK)
    assert r.status_code == 409


def test_cliente_inexistente_retorna_404():
    assert client.get("/api/v1/clientes/999").status_code == 404


def test_patch_altera_so_o_enviado():
    client.post("/api/v1/clientes", json=CLIENTE_OK)
    r = client.patch("/api/v1/clientes/1", json={"nome": "Maria Souza"})
    assert r.status_code == 200
    assert r.json()["nome"] == "Maria Souza"
    assert r.json()["telefone"] == "44999998888"


def test_delete_e_idempotente_no_estado_final():
    client.post("/api/v1/clientes", json=CLIENTE_OK)
    assert client.delete("/api/v1/clientes/1").status_code == 204
    assert client.get("/api/v1/clientes/1").status_code == 404
    assert client.delete("/api/v1/clientes/1").status_code == 404


def test_paginacao():
    for i in range(3):
        client.post(
            "/api/v1/clientes",
            json={"nome": f"Cliente {i}", "telefone": f"4499999000{i}"},
        )
    r = client.get("/api/v1/clientes", params={"skip": 1, "limit": 1})
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["nome"] == "Cliente 1"
