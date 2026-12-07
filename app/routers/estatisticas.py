
from fastapi import APIRouter

from app.database import get_db


router = APIRouter(
    prefix="/estatisticas",
    tags=["Estatísticas"],
)


@router.get("/taxas-juros/modalidades")
def media_taxas_por_modalidade():
    db = get_db()

    pipeline = [
        {
            "$match": {
                "modalidade": {"$type": "string", "$ne": ""},
                "taxa_juros_ao_ano": {"$type": "number"},
                "taxa_juros_ao_mes": {"$type": "number"}
            }
        },
        {
            "$group": {
                "_id": "$modalidade",
                "media_taxa_juros_ao_ano": {
                    "$avg": "$taxa_juros_ao_ano"
                },
                "media_taxa_juros_ao_mes": {
                    "$avg": "$taxa_juros_ao_mes"
                },
                "total_registros": {
                    "$sum": 1
                }
            }
        },
        {
            "$sort": {
                "media_taxa_juros_ao_ano": -1
            }
        },
        {
            "$project": {
                "_id": 0,
                "modalidade": "$_id",
                "media_taxa_juros_ao_ano": 1,
                "media_taxa_juros_ao_mes": 1,
                "total_registros": 1
            }
        }
    ]

    return list(db["taxas_juros"].aggregate(pipeline))


@router.get("/agencias/por-uf")
def total_agencias_por_uf():
    db = get_db()

    pipeline = [
        {
            "$match": {
                "endereco.uf": {
                    "$type": "string",
                    "$ne": ""
                }
            }
        },
        {
            "$group": {
                "_id": "$endereco.uf",
                "total_agencias": {
                    "$sum": 1
                }
            }
        },
        {
            "$sort": {
                "total_agencias": -1
            }
        },
        {
            "$project": {
                "_id": 0,
                "uf": "$_id",
                "total_agencias": 1
            }
        }
    ]

    return list(db["agencias"].aggregate(pipeline))


@router.get("/reclamacoes/por-instituicao-trimestre")
def reclamacoes_procedentes_por_instituicao():
    db = get_db()

    pipeline = [
        {
            "$match": {
                "cnpj8": {"$type": "string"},
                "ano": {"$type": "number"},
                "trimestre": {"$type": "number"},
                "reclamacoes_procedentes": {"$type": "number"}
            }
        },
        {
            "$group": {
                "_id": {
                    "cnpj8": "$cnpj8",
                    "instituicao_financeira": "$instituicao_financeira",
                    "ano": "$ano",
                    "trimestre": "$trimestre"
                },
                "total_reclamacoes_procedentes": {
                    "$sum": "$reclamacoes_procedentes"
                }
            }
        },
        {
            "$sort": {
                "_id.ano": -1,
                "_id.trimestre": -1,
                "total_reclamacoes_procedentes": -1
            }
        },
        {
            "$project": {
                "_id": 0,
                "cnpj8": "$_id.cnpj8",
                "instituicao_financeira": "$_id.instituicao_financeira",
                "ano": "$_id.ano",
                "trimestre": "$_id.trimestre",
                "total_reclamacoes_procedentes": 1
            }
        }
    ]

    return list(db["ranking_reclamacoes"].aggregate(pipeline))
