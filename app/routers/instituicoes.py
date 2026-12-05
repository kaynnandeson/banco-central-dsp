"""Endpoints CRUD de instituições financeiras."""

from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo.database import Database

from app.database import get_db
from app.schemas import (
    InstituicaoAtualizacao,
    InstituicaoCriacao,
    InstituicaoLeitura,
    PaginaResposta,
    serializar_documento,
)

router = APIRouter(prefix="/instituicoes", tags=["Instituições"])


@router.get("", response_model=PaginaResposta)
def listar_instituicoes(
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=10, ge=1, le=100),
    db: Database = Depends(get_db),
):
    total = db.instituicoes.count_documents({})
    docs = (
        db.instituicoes.find({})
        .sort([("nome_instituicao", 1), ("_id", 1)])
        .skip((pagina - 1) * limite)
        .limit(limite)
    )
    return {
        "total": total,
        "pagina": pagina,
        "limite": limite,
        "total_paginas": (total + limite - 1) // limite,
        "dados": [serializar_documento(d) for d in docs],
    }


@router.get("/{id_instituicao}", response_model=InstituicaoLeitura)
def consultar_instituicao(id_instituicao: str, db: Database = Depends(get_db)):
    doc = db.instituicoes.find_one({"_id": id_instituicao})
    if not doc:
        raise HTTPException(status_code=404, detail="Instituição não encontrada")
    return serializar_documento(doc)


@router.post("", response_model=InstituicaoLeitura, status_code=status.HTTP_201_CREATED)
def criar_instituicao(payload: InstituicaoCriacao, db: Database = Depends(get_db)):
    doc = payload.model_dump()
    doc.update({"_id": f"manual_{uuid4().hex}", "origem": "manual"})
    db.instituicoes.insert_one(doc)
    return serializar_documento(doc)

@router.patch("/{id_instituicao}", response_model=InstituicaoLeitura)
def atualizar_instituicao(
    id_instituicao: str,
    payload: InstituicaoAtualizacao,
    db: Database = Depends(get_db),
):
    doc = db.instituicoes.find_one({"_id": id_instituicao})
    if not doc:
        raise HTTPException(status_code=404, detail="Instituição não encontrada")
    update_data = {k: v for k, v in payload.model_dump().items() if v is not None}
    if update_data:
        db.instituicoes.update_one({"_id": id_instituicao}, {"$set": update_data})
        doc.update(update_data)
    return serializar_documento(doc)

@router.delete("/{id_instituicao}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_instituicao(id_instituicao: str, db: Database = Depends(get_db)):
    result = db.instituicoes.delete_one({"_id": id_instituicao})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Instituição não encontrada")
    return None