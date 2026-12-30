"""Modelos de entrada e saída da API (validação feita pelo Pydantic)."""
from pydantic import BaseModel, Field

TELEFONE_PADRAO = r"^\d{10,11}$"


class ClienteBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100, examples=["Maria Silva"])
    telefone: str = Field(
        ...,
        pattern=TELEFONE_PADRAO,
        description="Somente dígitos, com DDD (10 ou 11 dígitos).",
        examples=["44999998888"],
    )
    email: str | None = Field(
        default=None, max_length=120, examples=["maria@exemplo.com"]
    )


class ClienteCreate(ClienteBase):
    """Corpo do POST: todos os campos obrigatórios de ClienteBase."""


class ClienteUpdate(BaseModel):
    """Corpo do PATCH: todos os campos são opcionais."""

    nome: str | None = Field(default=None, min_length=2, max_length=100)
    telefone: str | None = Field(default=None, pattern=TELEFONE_PADRAO)
    email: str | None = Field(default=None, max_length=120)


class Cliente(ClienteBase):
    id: int = Field(..., examples=[1])


class Erro(BaseModel):
    detail: str = Field(..., examples=["Cliente não encontrado"])
