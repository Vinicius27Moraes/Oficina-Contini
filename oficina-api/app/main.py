"""Oficina API: ponto de entrada da aplicação."""
import os

from fastapi import FastAPI

from app.routers import clientes

DESCRICAO = """
API da **Oficina** para cadastro de clientes.

* Documentação interativa (Swagger UI): `/docs`
* Documentação alternativa (ReDoc): `/redoc`
* Especificação OpenAPI em JSON: `/openapi.json`
"""

TAGS = [
    {"name": "Saúde", "description": "Verificações usadas pelo Kubernetes."},
    {"name": "Clientes", "description": "Cadastro de clientes da oficina."},
]

# Em produção, defina DOCS_HABILITADO=false para esconder a documentação.
docs_habilitado = os.getenv("DOCS_HABILITADO", "true").lower() == "true"

app = FastAPI(
    title="Oficina API",
    version="0.1.0",
    description=DESCRICAO,
    openapi_tags=TAGS,
    docs_url="/docs" if docs_habilitado else None,
    redoc_url="/redoc" if docs_habilitado else None,
    openapi_url="/openapi.json" if docs_habilitado else None,
)


@app.get("/health", tags=["Saúde"], summary="Liveness: o processo está de pé?")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get(
    "/health/ready",
    tags=["Saúde"],
    summary="Readiness: pronta para receber tráfego?",
)
def ready() -> dict[str, str]:
    # Quando a API usar banco de dados, verifique a conexão aqui
    # e devolva 503 se ela falhar.
    return {"status": "ready"}


app.include_router(clientes.router, prefix="/api/v1")
