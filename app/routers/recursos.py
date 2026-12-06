from typing import Any

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo.database import Database

from app.database import get_db
from app.schemas import PaginaResposta, serializar_documento

router = APIRouter()


def _listar(db: Database, colecao: str, pagina: int, limite: int, ordenar: list) -> dict:
    total = db[colecao].count_documents({})
    documentos = (
        db[colecao]
        .find({})
        .sort(ordenar)
        .skip((pagina - 1) * limite)
        .limit(limite)
    )
    return {
        "total": total,
        "pagina": pagina,
        "limite": limite,
        "total_paginas": (total + limite - 1) // limite,
        "dados": [serializar_documento(doc) for doc in documentos],
    }


def _buscar(db: Database, colecao: str, id_documento: str) -> dict[str, Any]:
    documento = db[colecao].find_one({"_id": id_documento})
    if documento is None and ObjectId.is_valid(id_documento):
        documento = db[colecao].find_one({"_id": ObjectId(id_documento)})
    if documento is None:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    return serializar_documento(documento)
