from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing import Any, Literal

class EnderecoSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    logradouro: str | None = None
    complemento: str | None = None
    bairro: str | None = None
    cep: str | None = None
    municipio: str | None = None
    uf: str | None = Field(
        default=None,
        pattern=r"^[A-Za-z]{2}$"
    )
    municipio_ibge: str | None = None


class InstituicaoCriacao(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cnpj8: str = Field(pattern=r"^\d{8}$")
    nome_instituicao: str = Field(min_length=2, max_length=200)
    segmento: str = Field(min_length=2, max_length=120)
    endereco: EnderecoSchema
    ddd: str | None = None
    telefone: str | None = None
    carteira_comercial: str | None = None
    e_mail: str | None = None
    sitio_na_internet: str | None = None


class InstituicoesLoteCriacao(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quantidade: int = Field(ge=2)
    instituicoes: list[InstituicaoCriacao] = Field(min_length=2)

    @model_validator(mode="after")
    def validar_quantidade(self):
        if self.quantidade != len(self.instituicoes):
            raise ValueError("A quantidade deve corresponder ao número de instituições")
        return self


class InstituicaoAtualizacao(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nome_instituicao: str | None = Field(
        default=None, min_length=2, max_length=200
    )
    segmento: str | None = Field(
        default=None, min_length=2, max_length=120
    )
    endereco: EnderecoSchema | None = None
    telefone: str | None = None
    carteira_comercial: str | None = None
    e_mail: str | None = None
    sitio_na_internet: str | None = None


def serializar_documento(documento: dict) -> dict:
    return {
        "id": str(documento["_id"]),
        **{
            chave: valor
            for chave, valor in documento.items()
            if chave != "_id"
        },
    }


class InstituicaoLeitura(BaseModel):
    id: str
    cnpj8: str
    nome_instituicao: str
    segmento: str | None = None
    endereco: EnderecoSchema | dict[str, Any] | None = None
    ddd: str | None = None
    telefone: str | None = None
    carteira_comercial: str | None = None
    e_mail: str | None = None
    sitio_na_internet: str | None = None
    origem: Literal["bcb", "manual"] = "bcb"


class PaginaResposta(BaseModel):
    total: int = Field(ge=0)
    pagina: int = Field(ge=1)
    limite: int = Field(gt=0)
    total_paginas: int = Field(ge=0)
    dados: list[dict[str, Any]]
