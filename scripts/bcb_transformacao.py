from datetime import datetime


def limpar_texto(valor: str | None) -> str | None:
    if valor is None:
        return None
    texto = " ".join(str(valor).strip().split())
    return texto or None


def normalizar_cnpj8(valor: str | None) -> str | None:
    digitos = "".join(ch for ch in str(valor or "") if ch.isdigit())
    if not digitos:
        return None
    return digitos[:8].zfill(8)


def converter_data(valor: str | None, formato: str) -> datetime | None:
    texto = limpar_texto(valor)
    if not texto:
        return None
    try:
        return datetime.strptime(texto[:10], formato)
    except ValueError:
        outro_formato = "%Y-%m-%d" if formato == "%d/%m/%Y" else "%d/%m/%Y"
        return datetime.strptime(texto[:10], outro_formato)


def converter_float(valor: str | int | float | None) -> float | None:
    if valor is None or str(valor).strip() == "":
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    texto = str(valor).strip().replace(" ", "")
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    return float(texto)


def converter_int(valor: str | int | None) -> int | None:
    if valor is None or str(valor).strip() == "":
        return None
    return int(str(valor).strip().replace(".", ""))


def transformar_instituicao(item: dict) -> dict:
    cnpj8 = normalizar_cnpj8(item.get("CNPJ"))
    if not cnpj8:
        raise ValueError("Instituição sem CNPJ")
    return {
        "_id": f"inst_{cnpj8}",
        "cnpj8": cnpj8,
        "nome_instituicao": limpar_texto(item.get("NOME_INSTITUICAO")),
        "segmento": limpar_texto(item.get("SEGMENTO")),
        "endereco": {
            "logradouro": limpar_texto(item.get("ENDERECO")),
            "complemento": limpar_texto(item.get("COMPLEMENTO")),
            "bairro": limpar_texto(item.get("BAIRRO")),
            "cep": limpar_texto(item.get("CEP")),
            "municipio": limpar_texto(item.get("MUNICIPIO")),
            "uf": (limpar_texto(item.get("UF")) or "").upper() or None,
            "municipio_ibge": limpar_texto(item.get("MUNICIPIO_IBGE")),
        },
        "ddd": limpar_texto(item.get("DDD")),
        "telefone": limpar_texto(item.get("TELEFONE")),
        "carteira_comercial": limpar_texto(item.get("CARTEIRA_COMERCIAL")),
        "e_mail": limpar_texto(item.get("E_MAIL")),
        "sitio_na_internet": limpar_texto(item.get("SITIO_NA_INTERNET")),
        "origem": "bcb",
    }

def _endereco_agencia(item: dict) -> dict:
    return {
        "logradouro": limpar_texto(item.get("Endereco")),
        "complemento": limpar_texto(item.get("Complemento")),
        "bairro": limpar_texto(item.get("Bairro")),
        "cep": limpar_texto(item.get("CEP")),
        "municipio": limpar_texto(item.get("Municipio")),
        "uf": (limpar_texto(item.get("UF")) or "").upper() or None,
        "municipio_ibge": limpar_texto(item.get("MunicipioIBGE")),
    }


def transformar_agencia(item: dict) -> dict:
    cnpj8 = normalizar_cnpj8(item.get("CnpjBase"))
    if not cnpj8:
        raise ValueError("Agência sem CNPJ base")
    sequencial = limpar_texto(item.get("CnpjSequencial"))
    dv = limpar_texto(item.get("CnpjDv"))
    if not sequencial or not dv:
        raise ValueError("Agência sem CNPJ completo")
    data_inicio = item.get("DataInicio")
    return {
        "_id": f"age_{cnpj8}_{sequencial}_{dv}",
        "cnpj8": cnpj8,
        "cnpj_sequencial": sequencial,
        "cnpj_dv": dv,
        "nome_if": limpar_texto(item.get("NomeIF")),
        "segmento": limpar_texto(item.get("Segmento")),
        "codigo_compe": limpar_texto(item.get("CodigoCompe")),
        "nome_agencia": limpar_texto(item.get("NomeAgencia")),
        "endereco": _endereco_agencia(item),
        "data_inicio": converter_data(data_inicio, "%d/%m/%Y") if data_inicio else None,
        "posicao": limpar_texto(item.get("Posicao")),
        "origem": "bcb",
    }



def transformar_dominio(item: dict) -> dict:
    cnpj8 = normalizar_cnpj8(item.get("CNPJ"))
    dominio = limpar_texto(item.get("DOMINIO"))

    if not cnpj8 or not dominio:
        raise ValueError("Domínio sem CNPJ ou nome")

    tipo = limpar_texto(item.get("TIPO_DE_DOMINIO"))

    return {
        "_id": f"dom_{cnpj8}_{dominio}_{tipo or ''}",
        "cnpj8": cnpj8,
        "instituicao_financeira": limpar_texto(
            item.get("INSTITUICAO_FINANCEIRA")
        ),
        "dominio": dominio,
        "tipo_de_dominio": tipo,
        "codigo_conglomerado": limpar_texto(
            item.get("CODIGO_DO_CONGLOMERADO")
        ),
        "conglomerado": limpar_texto(item.get("CONGLOMERADO")),
        "proprietario_dominio": limpar_texto(
            item.get("PROPRIETARIO_DO_DOMINIO")
        ),
        "cnpj_registro_dominio": limpar_texto(
            item.get("CNPJ_NO_REGISTRO_DO_DOMINIO")
        ),
        "origem": "bcb",
    }



def transformar_taxa_juros(item: dict) -> dict:
    cnpj8 = normalizar_cnpj8(item.get("cnpj8"))
    inicio = item.get("InicioPeriodo")
    fim = item.get("FimPeriodo")
    if not cnpj8 or not inicio or not fim:
        raise ValueError("Taxa de juros sem CNPJ ou período")
    inicio = converter_data(inicio, "%Y-%m-%d")
    fim = converter_data(fim, "%Y-%m-%d")
    codigo_modalidade = limpar_texto(item.get("codigoModalidade"))
    codigo_segmento = limpar_texto(item.get("codigoSegmento"))
    return {   
        "_id": (
            f"tax_{cnpj8}_{inicio:%Y%m%d}_{fim:%Y%m%d}_"
            f"{codigo_segmento or limpar_texto(item.get('Segmento'))}_"
            f"{codigo_modalidade or limpar_texto(item.get('Modalidade'))}_"
            f"{converter_int(item.get('Posicao'))}"
        ),
        "cnpj8": cnpj8,
        "instituicao_financeira": limpar_texto(item.get("InstituicaoFinanceira")),
        "inicio_periodo": inicio,
        "fim_periodo": fim,
        "segmento": limpar_texto(item.get("Segmento")),
        "codigo_modalidade": codigo_modalidade,
        "modalidade": limpar_texto(item.get("Modalidade")),
        "posicao": converter_int(item.get("Posicao")),
        "taxa_juros_ao_mes": converter_float(item.get("TaxaJurosAoMes")),
        "taxa_juros_ao_ano": converter_float(item.get("TaxaJurosAoAno")),
        "origem": "bcb",
    }


def _coluna_csv(item: dict, *nomes: str):
    from unicodedata import normalize

    def normalizar(nome: str) -> str:
        return "".join(
            c for c in normalize("NFKD", nome).casefold()
            if c.isalnum()
        )

    campos = {normalizar(chave): valor for chave, valor in item.items() if chave}
    for nome in nomes:
        valor = campos.get(normalizar(nome))
        if valor is not None and str(valor).strip():
            return valor
    return None



def transformar_ranking(item: dict) -> dict:
    cnpj8 = normalizar_cnpj8(_coluna_csv(item, "CNPJ IF", "CNPJ_IF"))
    ano = converter_int(_coluna_csv(item, "Ano"))
    trimestre_texto = limpar_texto(_coluna_csv(item, "Trimestre"))
    trimestre = converter_int(trimestre_texto[:1]) if trimestre_texto else None

    instituicao = limpar_texto(_coluna_csv(
        item, "Instituição financeira", "Instituicao financeira"
    ))

    if not instituicao or not ano or trimestre not in (1, 2, 3, 4):
        raise ValueError("Ranking sem instituição, ano ou trimestre válido")

    categoria = limpar_texto(_coluna_csv(item, "Categoria"))
    tipo = limpar_texto(_coluna_csv(item, "Tipo"))

    return {
        "_id": f"rec_{ano}_{trimestre}_{cnpj8 or instituicao}_{categoria}_{tipo}",
        "cnpj8": cnpj8,
        "ano": ano,
        "trimestre": trimestre,
        "categoria": categoria,
        "tipo": tipo,
        "instituicao_financeira": instituicao,
        "indice": converter_float(_coluna_csv(
            item, "Índice", "Indice", "Índice de reclamações"
        )),
        "reclamacoes_respondidas": converter_int(_coluna_csv(
            item,
            "Reclamações respondidas",
            "Quantidade de reclamações respondidas",
            "Quantidade total de reclamações respondidas"
        )),
        "reclamacoes_procedentes": converter_int(_coluna_csv(
            item,
            "Reclamações procedentes",
            "Quantidade de reclamações reguladas procedentes",
            "Quantidade de reclamações procedentes"
        )),
        "reclamacoes_analisadas": converter_int(_coluna_csv(
            item,
            "Reclamações analisadas",
            "Quantidade de reclamações analisadas",
            "Quantidade total de reclamações analisadas"
        )),
        "total_clientes_ccs_scr": converter_int(_coluna_csv(
            item,
            "Total de clientes CCS SCR",
            "Quantidade total de clientes - CCS e SCR",
            "Quantidade total de clientes – CCS e SCR"
        )),
        "origem": "bcb",
    }
