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
