import logging
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo.database import Database

from app.database import get_db
from app.schemas import (
    InstituicaoAtualizacao,
    InstituicaoCriacao,
    InstituicaoLeitura,
    InstituicoesLoteCriacao,
    PaginaResposta,
    serializar_documento,
)

router = APIRouter(prefix="/instituicoes", tags=["Instituições"])
logger = logging.getLogger(__name__)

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

@router.post(
    "/lote",
    response_model=list[InstituicaoLeitura],
    status_code=status.HTTP_201_CREATED,
)
def criar_instituicoes_lote(
    payload: InstituicoesLoteCriacao,
    db: Database = Depends(get_db),
):
    docs = []
    for instituicao in payload.instituicoes:
        doc = instituicao.model_dump()
        doc.update({"_id": f"manual_{uuid4().hex}", "origem": "manual"})
        docs.append(doc)
    resultado = db.instituicoes.insert_many(docs)
    logger.info(
        "Instituições inseridas em lote: %d documento(s)",
        len(resultado.inserted_ids),
    )
    return [serializar_documento(doc) for doc in docs]

@router.patch("/lote")
def atualizar_instituicoes_lote(
    payload: InstituicaoAtualizacao,
    uf: str | None = Query(default=None, pattern=r"^[A-Za-z]{2}$"),
    origem: Literal["manual"] | None = None,
    db: Database = Depends(get_db),
):
    if (uf is None) == (origem is None):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Informe exatamente um filtro: uf ou origem=manual",
        )

    update_data = {
        chave: valor
        for chave, valor in payload.model_dump().items()
        if valor is not None
    }
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Informe ao menos um campo para atualizar",
        )

    filtro = {"endereco.uf": uf.upper()} if uf is not None else {"origem": origem}
    resultado = db.instituicoes.update_many(filtro, {"$set": update_data})
    logger.info(
        "Instituições atualizadas em lote: %d documento(s)",
        resultado.modified_count,
    )
    return {
        "matched_count": resultado.matched_count,
        "modified_count": resultado.modified_count,
    }

@router.delete("/lote")
def deletar_instituicoes_lote(
    uf: str | None = Query(
        default=None,
        pattern=r"^[A-Za-z]{2}$",
        description="Remove instituições da UF informada",
    ),
    origem: Literal["manual"] | None = Query(
        default=None,
        description="Remove instituições de origem manual",
    ),
    db: Database = Depends(get_db),
):
    if (uf is None) == (origem is None):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Informe exatamente um filtro: uf ou origem=manual",
        )

    filtro = {"endereco.uf": uf.upper()} if uf is not None else {"origem": origem}
    resultado = db.instituicoes.delete_many(filtro)
    logger.info(
        "Instituições removidas em lote: %d documento(s)",
        resultado.deleted_count,
    )
    return {"deleted_count": resultado.deleted_count}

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
