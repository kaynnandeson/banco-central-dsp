import argparse
import csv
import io
import logging
import zipfile
from pathlib import Path

import httpx

from app.database import criar_indices, get_db
from scripts.bcb_transformacao import (
    transformar_agencia,
    transformar_dominio,
    transformar_instituicao,
    transformar_ranking,
    transformar_taxa_juros,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("importar_bcb")
PASTA_DADOS = Path(__file__).resolve().parents[1] / "dados"

URL_SEDES = (
    "https://olinda.bcb.gov.br/olinda/servico/Instituicoes_em_funcionamento/"
    "versao/v1/odata/SedesBancoComMultCE"
)
URL_AGENCIAS = (
    "https://olinda.bcb.gov.br/olinda/servico/Informes_Agencias/"
    "versao/v1/odata/Agencias"
)
URL_DOMINIOS = (
    "https://olinda.bcb.gov.br/olinda/servico/Instituicoes_em_funcionamento/"
    "versao/v1/odata/DominiosVerificados"
)
URL_TAXAS = (
    "https://olinda.bcb.gov.br/olinda/servico/taxaJuros/"
    "versao/v2/odata/TaxasJurosDiariaPorInicioPeriodo"
)
URL_RANKING = "https://www3.bcb.gov.br/rdrweb/rest/ext/ranking/arquivo"


def buscar_odata(url: str, limite: int = 200) -> list[dict]:
    quantidade = limite if limite > 0 else 1000
    dados = []
    with httpx.Client(timeout=60.0) as client:
        while len(dados) < quantidade:
            tamanho = min(200, quantidade - len(dados))
            params = {"$format": "json", "$top": tamanho}
            if dados:
                    params["$skip"] = len(dados)
            resp = client.get(url, params=params)
            resp.raise_for_status()
            lote = resp.json().get("value", [])
            if not isinstance(lote, list):
                raise ValueError("Resposta OData inválida")
            if not lote:
                break
            dados.extend(lote)
            if len(lote) < tamanho:
                break
    return dados


def ler_csv_ranking(conteudo: bytes) -> list[dict]:
    try:
        texto = conteudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = conteudo.decode("cp1252")

    for inicio, linha in enumerate(texto.splitlines()):
        delimitador = ";" if linha.count(";") >= linha.count(",") else ","
        campos = next(csv.reader([linha], delimiter=delimitador))
        nomes = [campo.lower().strip().replace("_", " ") for campo in campos]
        if not any("cnpj" in nome for nome in nomes):
            continue
        if not any("ndice" in nome for nome in nomes):
            continue
        registros = list(csv.DictReader(
            io.StringIO("\n".join(texto.splitlines()[inicio:])), delimiter=delimitador
        ))
        if registros:
            return registros
    raise ValueError("Cabeçalho do CSV de ranking não encontrado")


def buscar_ranking(ano: int, trimestre: int, arquivo: Path | None = None) -> list[dict]:
    if arquivo:
        conteudo = arquivo.read_bytes()
    else:
        params = {
            "ano": ano,
            "periodicidade": "TRIMESTRAL",
            "periodo": trimestre,
            "tipo": "Bancos e financeiras",
        }
        with httpx.Client(timeout=60.0, follow_redirects=True) as client:
            resp = client.get(URL_RANKING, params=params)
            resp.raise_for_status()
            conteudo = resp.content

    if conteudo.startswith(b"PK"):
        with zipfile.ZipFile(io.BytesIO(conteudo)) as z:
            arquivos = [nome for nome in z.namelist() if nome.lower().endswith(".csv")]
            if not arquivos:
                raise ValueError("ZIP do ranking sem arquivo CSV")
            registros = None
            for nome in arquivos:
                try:
                    registros = ler_csv_ranking(z.read(nome))
                    break
                except ValueError:
                    continue
            if registros is None:
                raise ValueError("ZIP do ranking sem CSV com CNPJ e índice")
    else:
        registros = ler_csv_ranking(conteudo)

    for registro in registros:
        if not registro.get("Ano"):
            registro["Ano"] = str(ano)
        if not registro.get("Trimestre"):
            registro["Trimestre"] = str(trimestre)
    return registros


def transformar_lote(nome: str, linhas: list[dict], transformar, limite: int) -> list[dict]:
    documentos = {}
    ignorados = 0
    for item in linhas:
        try:
            documento = transformar(item)
            documentos[documento["_id"]] = documento
            if limite > 0 and len(documentos) >= limite:
                break
        except (ValueError, TypeError) as erro:
            ignorados += 1
            logger.debug("%s: registro ignorado: %s", nome, erro)
    if not documentos:
        raise ValueError(f"Nenhum documento válido encontrado em {nome}")
    logger.info("%s: %d documentos preparados, %d ignorados", nome, len(documentos), ignorados)
    return list(documentos.values())


def salvar_colecao(db, nome: str, documentos: list[dict]) -> int:
    if not documentos:
        return 0
    colecao = db[nome]
    ids = [documento["_id"] for documento in documentos]
    existentes = {
        registro["_id"]: registro.get("origem")
        for registro in colecao.find({"_id": {"$in": ids}}, {"_id": 1, "origem": 1})
    }

    novos = [documento for documento in documentos if documento["_id"] not in existentes]
    if novos:
        colecao.insert_many(novos, ordered=False)

    atualizados = 0
    for documento in documentos:
        identificador = documento["_id"]
        if identificador in existentes and existentes[identificador] != "manual":
            colecao.replace_one({"_id": identificador}, documento)
            atualizados += 1

    logger.info("%s: %d documentos atualizados", nome, atualizados)
    return len(novos)


def main() -> None:
    parser = argparse.ArgumentParser(description="Importar dados abertos do BCB para MongoDB")
    parser.add_argument("--limite", type=int, default=200, help="Quantidade por conjunto (0 = até 1000)")
    parser.add_argument("--ano-ranking", type=int, default=2026)
    parser.add_argument("--trimestre-ranking", type=int, default=3, choices=(1, 2, 3, 4))
    parser.add_argument("--arquivo-ranking", type=Path, help="CSV oficial do ranking salvo na pasta dados/")
    args = parser.parse_args()
    if args.limite < 0:
        parser.error("--limite não pode ser negativo")



    fontes = [
        ("instituicoes", URL_SEDES, transformar_instituicao),
        ("agencias", URL_AGENCIAS, transformar_agencia),
        ("dominios_verificados", URL_DOMINIOS, transformar_dominio),
        ("taxas_juros", URL_TAXAS, transformar_taxa_juros),
    ]
    preparados = {}
    for nome, url, transformar in fontes:
        brutos = buscar_odata(url, args.limite)
        preparados[nome] = transformar_lote(nome, brutos, transformar, args.limite or 1000)

    brutos_ranking = buscar_ranking(args.ano_ranking, args.trimestre_ranking, args.arquivo_ranking)
    preparados["ranking_reclamacoes"] = transformar_lote(
        "ranking_reclamacoes", brutos_ranking, transformar_ranking, args.limite or 1000
    )

    db = get_db()
    db.client.admin.command("ping")
    for nome, documentos in preparados.items():
        inseridos = salvar_colecao(db, nome, documentos)
        logger.info("%s: %d documentos novos inseridos", nome, inseridos)
    criar_indices(db)
    logger.info("Importação concluída e índices criados.")


if __name__ == "__main__":
    main()
