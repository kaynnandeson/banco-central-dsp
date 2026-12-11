import re
from datetime import date, datetime, time
from typing import Any, Literal
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo.database import Database
from app.database import get_db
from app.schemas import PaginaResposta, serializar_documento

router = APIRouter()


def _filtro_combinado(condicoes: list[dict]) -> dict:
    if not condicoes:
        return {}
    return condicoes[0] if len(condicoes) == 1 else {"$and": condicoes}


def _intervalo_datas(campo: str, data_de: date | None, data_ate: date | None) -> dict | None:
    if data_de and data_ate and data_de > data_ate:
        raise HTTPException(status_code=422, detail="data_de não pode ser posterior a data_ate")
    condicoes = {}
    if data_de:
        condicoes["$gte"] = datetime.combine(data_de, time.min)
    if data_ate:
        condicoes["$lte"] = datetime.combine(data_ate, time.max)
    return {campo: condicoes} if condicoes else None


def _regex(valor: str) -> dict:
    return {"$regex": re.escape(valor.strip()), "$options": "i"}


def _listar(
    db: Database, colecao: str, pagina: int, limite: int,
    filtro: dict, ordenar_por: str, ordem: Literal["asc", "desc"],
) -> dict:
    sentido = 1 if ordem == "asc" else -1
    total = db[colecao].count_documents(filtro)
    documentos = (
        db[colecao]
        .find(filtro)
        .sort([(ordenar_por, sentido), ("_id", 1)])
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
    cnpj8: str | None = Query(default=None, pattern=r"^\d{8}$"),
    termo: str | None = None,
    ufs: list[str] | None = Query(default=None),
    data_de: date | None = None,
    data_ate: date | None = None,
    ordenar_por: Literal["nome_agencia", "data_inicio", "cnpj8"] = "nome_agencia",
    ordem: Literal["asc", "desc"] = "asc",
    db: Database = Depends(get_db),
):
    condicoes = []
    if cnpj8:
        condicoes.append({"cnpj8": cnpj8})
    if termo and termo.strip():
        busca = _regex(termo)
        condicoes.append({"$or": [{"nome_agencia": busca}, {"nome_if": busca}]})
    if ufs:
        estados = [uf.strip().upper() for uf in ufs]
        if any(len(uf) != 2 or not uf.isalpha() for uf in estados):
            raise HTTPException(status_code=422, detail="Cada UF deve ter duas letras")
        condicoes.append({"endereco.uf": {"$in": estados}})
    intervalo = _intervalo_datas("data_inicio", data_de, data_ate)
    if intervalo:
        condicoes.append(intervalo)
    return _listar(db, "agencias", pagina, limite, _filtro_combinado(condicoes), ordenar_por, ordem)


@router.get("/agencias/{id_documento}", tags=["Agências"])
def buscar_agencia(id_documento: str, db: Database = Depends(get_db)):
    return _buscar(db, "agencias", id_documento)


@router.get("/dominios", tags=["Domínios verificados"], response_model=PaginaResposta)
def listar_dominios(
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=10, ge=1, le=100),
    cnpj8: str | None = Query(default=None, pattern=r"^\d{8}$"),
    termo: str | None = None,
    excluir_tipo: str | None = None,
    ordenar_por: Literal["dominio", "instituicao_financeira"] = "dominio",
    ordem: Literal["asc", "desc"] = "asc",
    db: Database = Depends(get_db),
):
    condicoes = []
    if cnpj8:
        condicoes.append({"cnpj8": cnpj8})
    if termo and termo.strip():
        busca = _regex(termo)
        condicoes.append({"$or": [{"dominio": busca}, {"instituicao_financeira": busca}]})
    if excluir_tipo:
        condicoes.append({"tipo_de_dominio": {"$ne": excluir_tipo}})
    return _listar(db, "dominios_verificados", pagina, limite, _filtro_combinado(condicoes), ordenar_por, ordem)


@router.get("/dominios/{id_documento}", tags=["Domínios verificados"])
def buscar_dominio(id_documento: str, db: Database = Depends(get_db)):
    return _buscar(db, "dominios_verificados", id_documento)


@router.get("/taxas-juros", tags=["Taxas de juros"], response_model=PaginaResposta)
def listar_taxas_juros(
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=10, ge=1, le=100),
    cnpj8: str | None = Query(default=None, pattern=r"^\d{8}$"),
    termo: str | None = None,
    data_de: date | None = None,
    data_ate: date | None = None,
    taxa_anual_min: float | None = None,
    taxa_anual_max: float | None = None,
    taxa_mensal_maior_que: float | None = None,
    taxa_mensal_menor_que: float | None = None,
    excluir_segmento: str | None = None,
    ordenar_por: Literal["inicio_periodo", "taxa_juros_ao_ano", "instituicao_financeira"] = "inicio_periodo",
    ordem: Literal["asc", "desc"] = "desc",
    db: Database = Depends(get_db),
):
    condicoes = []
    if cnpj8:
        condicoes.append({"cnpj8": cnpj8})
    if termo and termo.strip():
        busca = _regex(termo)
        condicoes.append({"$or": [{"modalidade": busca}, {"instituicao_financeira": busca}]})
    intervalo = _intervalo_datas("inicio_periodo", data_de, data_ate)
    if intervalo:
        condicoes.append(intervalo)
    if taxa_anual_min is not None and taxa_anual_max is not None and taxa_anual_min > taxa_anual_max:
        raise HTTPException(status_code=422, detail="taxa_anual_min não pode superar taxa_anual_max")
    taxas_anuais = {}
    if taxa_anual_min is not None:
        taxas_anuais["$gte"] = taxa_anual_min
    if taxa_anual_max is not None:
        taxas_anuais["$lte"] = taxa_anual_max
    if taxas_anuais:
        condicoes.append({"taxa_juros_ao_ano": taxas_anuais})
    taxas_mensais = {}
    if taxa_mensal_maior_que is not None:
        taxas_mensais["$gt"] = taxa_mensal_maior_que
    if taxa_mensal_menor_que is not None:
        taxas_mensais["$lt"] = taxa_mensal_menor_que
    if taxas_mensais:
        condicoes.append({"taxa_juros_ao_mes": taxas_mensais})
    if excluir_segmento:
        condicoes.append({"segmento": {"$ne": excluir_segmento}})
    return _listar(db, "taxas_juros", pagina, limite, _filtro_combinado(condicoes), ordenar_por, ordem)


@router.get("/taxas-juros/{id_documento}", tags=["Taxas de juros"])
def buscar_taxa_juros(id_documento: str, db: Database = Depends(get_db)):
    return _buscar(db, "taxas_juros", id_documento)


@router.get("/ranking-reclamacoes", tags=["Ranking de reclamações"], response_model=PaginaResposta)
def listar_ranking_reclamacoes(
    pagina: int = Query(default=1, ge=1),
    limite: int = Query(default=10, ge=1, le=100),
    cnpj8: str | None = Query(default=None, pattern=r"^\d{8}$"),
    ano_de: int | None = Query(default=None, ge=2000),
    ano_ate: int | None = Query(default=None, ge=2000),
    trimestre: int | None = Query(default=None, ge=1, le=4),
    indice_min: float | None = None,
    indice_max: float | None = None,
    ordenar_por: Literal["ano", "trimestre", "indice", "reclamacoes_procedentes"] = "ano",
    ordem: Literal["asc", "desc"] = "desc",
    db: Database = Depends(get_db),
):
    condicoes = []
    if cnpj8:
        condicoes.append({"cnpj8": cnpj8})
    if ano_de is not None and ano_ate is not None and ano_de > ano_ate:
        raise HTTPException(status_code=422, detail="ano_de não pode superar ano_ate")
    anos = {}
    if ano_de is not None:
        anos["$gte"] = ano_de
    if ano_ate is not None:
        anos["$lte"] = ano_ate
    if anos:
        condicoes.append({"ano": anos})
    if trimestre is not None:
        condicoes.append({"trimestre": trimestre})
    if indice_min is not None and indice_max is not None and indice_min > indice_max:
        raise HTTPException(status_code=422, detail="indice_min não pode superar indice_max")
    indices = {}
    if indice_min is not None:
        indices["$gte"] = indice_min
    if indice_max is not None:
        indices["$lte"] = indice_max
    if indices:
        condicoes.append({"indice": indices})
    return _listar(db, "ranking_reclamacoes", pagina, limite, _filtro_combinado(condicoes), ordenar_por, ordem)


@router.get("/ranking-reclamacoes/{id_documento:path}", tags=["Ranking de reclamações"])
def buscar_ranking_reclamacao(id_documento: str, db: Database = Depends(get_db)):
    return _buscar(db, "ranking_reclamacoes", id_documento)
