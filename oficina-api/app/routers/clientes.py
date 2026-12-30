"""CRUD de clientes.

Atenção: os dados ficam em memória, dentro do processo. Reiniciar o pod apaga
tudo, e com mais de 1 réplica cada pod teria a sua própria lista. É uma etapa
de estudo; o próximo passo é trocar isto por PostgreSQL.
"""
from fastapi import APIRouter, HTTPException, Query, Response, status

from app.schemas import Cliente, ClienteCreate, ClienteUpdate, Erro

router = APIRouter(prefix="/clientes", tags=["Clientes"])

_clientes: dict[int, Cliente] = {}
_proximo_id = 1

NAO_ENCONTRADO = {404: {"model": Erro, "description": "Cliente não encontrado"}}
CONFLITO = {409: {"model": Erro, "description": "Telefone já cadastrado"}}


def resetar() -> None:
    """Limpa a memória. Usado pelos testes."""
    global _proximo_id
    _clientes.clear()
    _proximo_id = 1


def _telefone_em_uso(telefone: str, ignorar_id: int | None = None) -> bool:
    return any(
        c.telefone == telefone and c.id != ignorar_id for c in _clientes.values()
    )


@router.get("", response_model=list[Cliente], summary="Listar clientes")
def listar(
    skip: int = Query(0, ge=0, description="Quantos registros pular"),
    limit: int = Query(20, ge=1, le=100, description="Máximo de registros"),
):
    return list(_clientes.values())[skip : skip + limit]


@router.post(
    "",
    response_model=Cliente,
    status_code=status.HTTP_201_CREATED,
    responses=CONFLITO,
    summary="Cadastrar cliente",
)
def criar(dados: ClienteCreate, response: Response):
    global _proximo_id
    if _telefone_em_uso(dados.telefone):
        raise HTTPException(status.HTTP_409_CONFLICT, "Telefone já cadastrado")
    cliente = Cliente(id=_proximo_id, **dados.model_dump())
    _clientes[cliente.id] = cliente
    _proximo_id += 1
    response.headers["Location"] = f"/api/v1/clientes/{cliente.id}"
    return cliente


@router.get(
    "/{cliente_id}",
    response_model=Cliente,
    responses=NAO_ENCONTRADO,
    summary="Buscar cliente por id",
)
def buscar(cliente_id: int):
    cliente = _clientes.get(cliente_id)
    if cliente is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cliente não encontrado")
    return cliente


@router.patch(
    "/{cliente_id}",
    response_model=Cliente,
    responses={**NAO_ENCONTRADO, **CONFLITO},
    summary="Atualizar parte dos dados do cliente",
)
def atualizar(cliente_id: int, dados: ClienteUpdate):
    cliente = _clientes.get(cliente_id)
    if cliente is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cliente não encontrado")
    mudancas = dados.model_dump(exclude_unset=True)
    telefone = mudancas.get("telefone")
    if telefone and _telefone_em_uso(telefone, ignorar_id=cliente_id):
        raise HTTPException(status.HTTP_409_CONFLICT, "Telefone já cadastrado")
    atualizado = cliente.model_copy(update=mudancas)
    _clientes[cliente_id] = atualizado
    return atualizado


@router.delete(
    "/{cliente_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=NAO_ENCONTRADO,
    summary="Remover cliente",
)
def remover(cliente_id: int):
    if cliente_id not in _clientes:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cliente não encontrado")
    del _clientes[cliente_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
