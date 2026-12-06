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
@router.get("/agencias", tags=["Agências"], response_model=PaginaResposta)
def listar_agencias(
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=10, ge=1, le=100),
    db: Database = Depends(get_db),
):
    return _listar(db, "agencias", pagina, limite, [("nome_agencia", 1), ("_id", 1)])


@router.get("/agencias/{id_documento}", tags=["Agências"])
def buscar_agencia(id_documento: str, db: Database = Depends(get_db)):
    return _buscar(db, "agencias", id_documento)


@router.get("/dominios", tags=["Domínios verificados"], response_model=PaginaResposta)
def listar_dominios(
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=10, ge=1, le=100),
    db: Database = Depends(get_db),
):
    return _listar(db, "dominios_verificados", pagina, limite, [("dominio", 1), ("_id", 1)])


@router.get("/dominios/{id_documento}", tags=["Domínios verificados"])
def buscar_dominio(id_documento: str, db: Database = Depends(get_db)):
    return _buscar(db, "dominios_verificados", id_documento)


@router.get("/taxas-juros", tags=["Taxas de juros"], response_model=PaginaResposta)
def listar_taxas_juros(
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=10, ge=1, le=100),
    db: Database = Depends(get_db),
):
    return _listar(db, "taxas_juros", pagina, limite, [("inicio_periodo", -1), ("_id", 1)])


@router.get("/taxas-juros/{id_documento}", tags=["Taxas de juros"])
def buscar_taxa_juros(id_documento: str, db: Database = Depends(get_db)):
    return _buscar(db, "taxas_juros", id_documento)


@router.get("/ranking-reclamacoes", tags=["Ranking de reclamações"], response_model=PaginaResposta)
def listar_ranking_reclamacoes(
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=10, ge=1, le=100),
    db: Database = Depends(get_db),
):
    return _listar(db, "ranking_reclamacoes", pagina, limite, [("ano", -1), ("trimestre", -1), ("_id", 1)])


@router.get("/ranking-reclamacoes/{id_documento}", tags=["Ranking de reclamações"])
def buscar_ranking_reclamacao(id_documento: str, db: Database = Depends(get_db)):
    return _buscar(db, "ranking_reclamacoes", id_documento)