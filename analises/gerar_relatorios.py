
from pathlib import Path

PASTA_SAIDA = Path(__file__).resolve().parent / "saida"


def preparar_diretorio_saida() -> Path:
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    return PASTA_SAIDA


def main() -> None:
    diretorio = preparar_diretorio_saida()
    print(f"Diretório de relatórios preparado: {diretorio}")


if __name__ == "__main__":
    main()
