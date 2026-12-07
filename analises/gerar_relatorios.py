
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from app.database import get_db


PASTA_SAIDA = Path(__file__).resolve().parent / "saida"


def consultar_taxas_por_modalidade(db):
    pipeline = [
        {
            "$match": {
                "modalidade": {"$type": "string", "$ne": ""},
                "taxa_juros_ao_ano": {"$type": "number"},
                "taxa_juros_ao_mes": {"$type": "number"}
            }
        },
        {
            "$group": {
                "_id": "$modalidade",
                "media_anual": {
                    "$avg": "$taxa_juros_ao_ano"
                },
                "media_mensal": {
                    "$avg": "$taxa_juros_ao_mes"
                },
                "total_registros": {
                    "$sum": 1
                }
            }
        },
        {
            "$sort": {
                "media_anual": -1
            }
        },
        {
            "$limit": 10
        },
        {
            "$project": {
                "_id": 0,
                "modalidade": "$_id",
                "media_anual": 1,
                "media_mensal": 1,
                "total_registros": 1
            }
        }
    ]

    return list(db["taxas_juros"].aggregate(pipeline))


def consultar_agencias_por_uf(db):
    pipeline = [
        {
            "$match": {
                "endereco.uf": {
                    "$type": "string",
                    "$ne": ""
                }
            }
        },
        {
            "$group": {
                "_id": "$endereco.uf",
                "total_agencias": {
                    "$sum": 1
                }
            }
        },
        {
            "$sort": {
                "total_agencias": -1
            }
        },
        {
            "$project": {
                "_id": 0,
                "uf": "$_id",
                "total_agencias": 1
            }
        }
    ]

    return list(db["agencias"].aggregate(pipeline))


def consultar_reclamacoes_por_instituicao(db):
    pipeline = [
        {
            "$match": {
                "cnpj8": {"$type": "string"},
                "instituicao_financeira": {
                    "$type": "string",
                    "$ne": ""
                },
                "indice": {"$type": "number"}
            }
        },
        {
            "$group": {
                "_id": {
                    "cnpj8": "$cnpj8",
                    "instituicao": "$instituicao_financeira"
                },
                "indice_medio": {
                    "$avg": "$indice"
                },
                "total_periodos": {
                    "$sum": 1
                }
            }
        },
        {
            "$sort": {
                "indice_medio": -1
            }
        },
        {
            "$limit": 10
        },
        {
            "$project": {
                "_id": 0,
                "cnpj8": "$_id.cnpj8",
                "instituicao": "$_id.instituicao",
                "indice_medio": 1,
                "total_periodos": 1
            }
        }
    ]

    return list(db["ranking_reclamacoes"].aggregate(pipeline))


def gerar_grafico(
    dados,
    campo_rotulo,
    campo_valor,
    titulo,
    nome_arquivo,
    legenda_x
):
    altura = max(6, len(dados) * 0.55)

    figura, eixo = plt.subplots(figsize=(12, altura))

    if dados:
        rotulos = [
            str(item[campo_rotulo])
            for item in dados
        ]

        valores = [
            float(item[campo_valor])
            for item in dados
        ]

        eixo.barh(rotulos, valores)
        eixo.invert_yaxis()
        eixo.set_xlabel(legenda_x)
        eixo.grid(axis="x", alpha=0.3)
    else:
        eixo.text(
            0.5,
            0.5,
            "Nenhum dado encontrado",
            horizontalalignment="center",
            verticalalignment="center",
            transform=eixo.transAxes
        )
        eixo.set_axis_off()

    eixo.set_title(titulo)

    figura.tight_layout()

    caminho = PASTA_SAIDA / nome_arquivo

    figura.savefig(
        caminho,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(figura)

    return caminho


def main():
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

    db = get_db()

    taxas = consultar_taxas_por_modalidade(db)
    agencias = consultar_agencias_por_uf(db)
    reclamacoes = consultar_reclamacoes_por_instituicao(db)

    arquivos = [
        gerar_grafico(
            taxas,
            "modalidade",
            "media_anual",
            "Top 10 modalidades por taxa media anual",
            "top_modalidades_taxa_media_anual.png",
            "Taxa media anual (%)"
        ),
        gerar_grafico(
            agencias,
            "uf",
            "total_agencias",
            "Distribuicao de agencias bancarias por UF",
            "agencias_por_uf.png",
            "Quantidade de agencias"
        ),
        gerar_grafico(
            reclamacoes,
            "instituicao",
            "indice_medio",
            "Top 10 instituicoes por indice medio de reclamacoes",
            "indice_reclamacoes_por_instituicao.png",
            "Indice medio de reclamacoes"
        )
    ]

    for arquivo in arquivos:
        print(f"Grafico gerado: {arquivo}")

    print("Relatorios gerados com sucesso!")


if __name__ == "__main__":
    main()
