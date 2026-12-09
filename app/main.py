import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError

from app.config import log_level
from app.database import get_client
from app.routers import consultas, estatisticas, instituicoes, recursos, relacionamentos

logging.basicConfig(
    level=getattr(logging, log_level(), logging.INFO),
    format="%(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("api_bcb")

app = FastAPI(
    title="API Banco Central — Dados Abertos",
    version="0.2.0",
    description="API RESTful com FastAPI e MongoDB usando dados abertos do Banco Central do Brasil.",
)


@app.exception_handler(PyMongoError)
async def lidar_erro_banco(request: Request, exc: PyMongoError) -> JSONResponse:
    logger.exception("Falha no MongoDB: %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=503,
        content={"detail": "Banco de dados indisponível. Confira o serviço MongoDB e o .env."},
    )


@app.get("/", tags=["Sistema"])
def inicio() -> dict:
    return {
        "mensagem": "API Banco Central — Dados Abertos",
        "versao": app.version,
        "documentacao": "/docs",
        "fonte": "https://dadosabertos.bcb.gov.br/",
        "colecoes": [
            "instituicoes",
            "agencias",
            "dominios_verificados",
            "taxas_juros",
            "ranking_reclamacoes",
        ],
    }


@app.get("/health", tags=["Sistema"])
def health() -> dict:
    try:
        get_client().admin.command("ping")
    except PyMongoError:
        raise HTTPException(status_code=503, detail="MongoDB indisponível")
    return {"status": "ok", "mongodb": "conectado"}


app.include_router(instituicoes.router)
app.include_router(recursos.router)
app.include_router(relacionamentos.router)
app.include_router(estatisticas.router)
app.include_router(consultas.router)
