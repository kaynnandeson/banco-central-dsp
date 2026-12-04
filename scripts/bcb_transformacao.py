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
    return datetime.strptime(texto[:10], formato)


def converter_float(valor: str | int | float | None) -> float | None:
    if valor is None or str(valor).strip() == "":
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    return float(str(valor).strip().replace(".", "").replace(",", "."))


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