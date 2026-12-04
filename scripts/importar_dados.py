import argparse
import logging
from pathlib import Path

import httpx

from app.database import criar_indices, get_db
from scripts.bcb_transformacao import transformar_instituicao

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("importar_bcb")
PASTA_DADOS = Path(__file__).resolve().parents[1] / "dados"

URL_SEDES = (
    "https://olinda.bcb.gov.br/olinda/servico/Instituicoes_em_funcionamento/"
    "versao/v1/odata/SedesBancoComMultCE"
)


def buscar_odata(url: str, limite: int = 200) -> list[dict]:
    params = {"$format": "json", "$top": limite if limite > 0 else 1000}
    with httpx.Client(timeout=30.0) as client:
        resp = client.get(url, params=params)
        resp.raise_for_status()
        return resp.json().get("value", [])


def salvar_colecao(db, nome: str, documentos: list[dict]) -> int:
    if not documentos:
        return 0
    db[nome].delete_many({"origem": {"$ne": "manual"}})
    resultado = db[nome].insert_many(documentos, ordered=False)
    return len(resultado.inserted_ids)


def main() -> None:
    parser = argparse.ArgumentParser(description="Importar dados abertos do BCB para MongoDB")
    parser.add_argument("--limite", type=int, default=200, help="Quantidade por conjunto (0 = padrão API)")
    args = parser.parse_args()

    db = get_db()
    db.client.admin.command("ping")

    brutos = buscar_odata(URL_SEDES, limite=args.limite)
    docs_inst = [transformar_instituicao(item) for item in brutos]
    inseridos = salvar_colecao(db, "instituicoes", docs_inst)
    logger.info("instituicoes: %d documentos inseridos", inseridos)
    criar_indices(db)
    logger.info("Importação concluída e índices criados.")


if __name__ == "__main__":
    main()
