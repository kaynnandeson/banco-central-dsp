"""Conexão ao MongoDB e criação de índices nas 5 coleções do BCB."""

from functools import lru_cache

from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.database import Database

from app.config import mongo_db_name, mongo_uri


@lru_cache(maxsize=1)
def get_client() -> MongoClient:
    return MongoClient(mongo_uri(), serverSelectionTimeoutMS=4000)


def get_db() -> Database:
    return get_client()[mongo_db_name()]


def criar_indices(db: Database) -> None:
    """Cria índices para otimizar filtros, datas e junções $lookup por cnpj8."""
    indices = {
        "instituicoes": [
            [("cnpj8", ASCENDING)],
            [("endereco.uf", ASCENDING), ("endereco.municipio", ASCENDING)],
            [("segmento", ASCENDING)],
        ],
        "agencias": [
            [("cnpj8", ASCENDING)],
            [("endereco.uf", ASCENDING), ("endereco.municipio", ASCENDING)],
            [("data_inicio", ASCENDING)],
        ],
        "dominios_verificados": [
            [("cnpj8", ASCENDING)],
            [("dominio", ASCENDING)],
            [("codigo_conglomerado", ASCENDING)],
        ],
        "taxas_juros": [
            [("cnpj8", ASCENDING)],
            [("inicio_periodo", DESCENDING), ("fim_periodo", DESCENDING)],
            [("modalidade", ASCENDING)],
        ],
        "ranking_reclamacoes": [
            [("cnpj8", ASCENDING)],
            [("ano", DESCENDING), ("trimestre", DESCENDING)],
        ],
    }
    for colecao, lista in indices.items():
        for campos in lista:
            db[colecao].create_index(campos)
