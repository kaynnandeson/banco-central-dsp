
from typing import Any

from bson import ObjectId
from fastapi import APIRouter, HTTPException

from app.database import get_db


router = APIRouter(
    prefix="/instituicoes",
    tags=["Relacionamentos"],
)


def serializar_mongo(valor: Any) -> Any:
    if isinstance(valor, ObjectId):
        return str(valor)

    if isinstance(valor, list):
        return [serializar_mongo(item) for item in valor]

    if isinstance(valor, dict):
        documento = {}

        for chave, conteudo in valor.items():
            if chave == "_id":
                documento["id"] = serializar_mongo(conteudo)
            else:
                documento[chave] = serializar_mongo(conteudo)

        return documento

    return valor


@router.get("/{cnpj8}/detalhes")
def obter_detalhes_instituicao(cnpj8: str):
    if len(cnpj8) != 8 or not cnpj8.isdigit():
        raise HTTPException(
            status_code=400,
            detail="O CNPJ base deve conter exatamente 8 dígitos.",
        )

    db = get_db()

    pipeline = [
        {
            "$match": {
                "cnpj8": cnpj8
            }
        },
        {
            "$limit": 1
        },
        {
            "$lookup": {
                "from": "agencias",
                "localField": "cnpj8",
                "foreignField": "cnpj8",
                "as": "agencias"
            }
        },
        {
            "$lookup": {
                "from": "dominios_verificados",
                "localField": "cnpj8",
                "foreignField": "cnpj8",
                "as": "dominios_verificados"
            }
        },
        {
            "$lookup": {
                "from": "taxas_juros",
                "localField": "cnpj8",
                "foreignField": "cnpj8",
                "as": "taxas_juros"
            }
        },
        {
            "$lookup": {
                "from": "ranking_reclamacoes",
                "localField": "cnpj8",
                "foreignField": "cnpj8",
                "as": "ranking_reclamacoes"
            }
        }
    ]

    resultado = list(
        db["instituicoes"].aggregate(pipeline)
    )

    if not resultado:
        raise HTTPException(
            status_code=404,
            detail="Instituição não encontrada.",
        )

    return serializar_mongo(resultado[0])
