from pydantic import BaseModel, ConfigDict, Field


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