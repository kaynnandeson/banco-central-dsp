from datetime import date, datetime, time
from typing import Literal

from fastapi import APIRouter, Query

from app.database import get_db


router = APIRouter(
    prefix="/estatisticas",
    tags=["Estatísticas"],
)


@router.get("/agencias/por-instituicao")
def agencias_por_instituicao(limite: int = Query(10, ge=1, le=100)):
    db = get_db()
    pipeline = [
        {"$match": {"cnpj8": {"$type": "string", "$ne": ""}}},
        {
            "$group": {
                "_id": "$cnpj8",
                "total_agencias": {"$sum": 1},
                "nome_na_fonte": {"$first": "$nome_if"},
            }
        },
        {
            "$lookup": {
                "from": "instituicoes",
                "localField": "_id",
                "foreignField": "cnpj8",
                "as": "instituicao",
            }
        },
        {
            "$project": {
                "_id": 0,
                "cnpj8": "$_id",
                "nome_instituicao": {
                    "$ifNull": [
                        {"$arrayElemAt": ["$instituicao.nome_instituicao", 0]},
                        "$nome_na_fonte",
                    ]
                },
                "total_agencias": 1,
            }
        },
        {"$sort": {"total_agencias": -1, "cnpj8": 1}},
        {"$limit": limite},
    ]
    return list(db["agencias"].aggregate(pipeline))


@router.get("/taxas-juros/por-instituicao")

@router.get("/taxas-juros/por-instituicao")
def taxas_por_instituicao(
    modalidade: str = Query(min_length=2),
    inicio_periodo: date = Query(),
    fim_periodo: date = Query(),
    ordem: Literal["asc", "desc"] = "asc",
    limite: int = Query(10, ge=1, le=100),
):
    db = get_db()

    inicio = datetime.combine(inicio_periodo, time.min)
    fim = datetime.combine(fim_periodo, time.max)

    pipeline = [
        {
            "$match": {
                "modalidade": modalidade,
                "inicio_periodo": {"$gte": inicio, "$lte": fim},
                "fim_periodo": {"$gte": inicio, "$lte": fim},
                "cnpj8": {"$type": "string", "$ne": ""},
                "taxa_juros_ao_ano": {"$type": "number"},
                "taxa_juros_ao_mes": {"$type": "number"},
            }
        },
        {
            "$group": {
                "_id": "$cnpj8",
                "instituicao_financeira": {"$first": "$instituicao_financeira"},
                "media_taxa_juros_ao_ano": {"$avg": "$taxa_juros_ao_ano"},
                "media_taxa_juros_ao_mes": {"$avg": "$taxa_juros_ao_mes"},
                "total_registros": {"$sum": 1},
            }
        },
        {
            "$sort": {
                "media_taxa_juros_ao_ano": 1 if ordem == "asc" else -1,
                "_id": 1,
            }
        },
        {"$limit": limite},
        {
            "$project": {
                "_id": 0,
                "cnpj8": "$_id",
                "instituicao_financeira": 1,
                "media_taxa_juros_ao_ano": 1,
                "media_taxa_juros_ao_mes": 1,
                "total_registros": 1,
            }
        },
    ]

    return list(db["taxas_juros"].aggregate(pipeline))


@router.get("/reclamacoes/evolucao-trimestral")
def evolucao_trimestral_reclamacoes(
    instituicao_financeira: str = Query(min_length=2),
):
    db = get_db()
    pipeline = [
        {
            "$match": {
                "instituicao_financeira": instituicao_financeira,
                "ano": {"$type": "number"},
                "trimestre": {"$in": [1, 2, 3, 4]},
                "reclamacoes_procedentes": {"$type": "number"},
            }
        },
        {
            "$group": {
                "_id": {"ano": "$ano", "trimestre": "$trimestre"},
                "total_reclamacoes_procedentes": {"$sum": "$reclamacoes_procedentes"},
            }
        },
        {"$sort": {"_id.ano": 1, "_id.trimestre": 1}},
        {
            "$project": {
                "_id": 0,
                "ano": "$_id.ano",
                "trimestre": "$_id.trimestre",
                "total_reclamacoes_procedentes": 1,
            }
        },
    ]
    return list(db["ranking_reclamacoes"].aggregate(pipeline))
