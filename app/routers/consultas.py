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
