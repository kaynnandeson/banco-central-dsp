import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from fastapi import HTTPException
from pydantic import ValidationError

from app.routers.instituicoes import (
    criar_instituicoes_lote,
    deletar_instituicoes_lote,
)
from app.schemas import InstituicaoCriacao, InstituicoesLoteCriacao


class TestOperacoesInstituicoesLote(unittest.TestCase):
    def setUp(self):
        self.db = Mock()

    def test_cria_todas_as_instituicoes_do_lote_com_origem_manual(self):
        self.db.instituicoes.insert_many.return_value = SimpleNamespace(
            inserted_ids=["manual_1", "manual_2"]
        )
        payload = InstituicoesLoteCriacao(
            quantidade=2,
            instituicoes=[
                InstituicaoCriacao(
                    cnpj8="12345678",
                    nome_instituicao="Banco de Teste",
                    segmento="Banco Comercial",
                    endereco={"municipio": "Quixadá", "uf": "CE"},
                ),
                InstituicaoCriacao(
                    cnpj8="87654321",
                    nome_instituicao="Financeira de Teste",
                    segmento="Sociedade de Crédito",
                    endereco={"municipio": "Fortaleza", "uf": "CE"},
                ),
            ],
        )

        resultado = criar_instituicoes_lote(payload, self.db)

        documentos = self.db.instituicoes.insert_many.call_args.args[0]
        self.assertEqual(len(documentos), 2)
        self.assertTrue(all(doc["origem"] == "manual" for doc in documentos))
        self.assertEqual([item["id"] for item in resultado], [doc["_id"] for doc in documentos])

    def test_rejeita_quantidade_diferente_do_numero_de_instituicoes(self):
        instituicoes = [
            {
                "cnpj8": cnpj8,
                "nome_instituicao": nome,
                "segmento": "Banco Comercial",
                "endereco": {"municipio": "Quixadá", "uf": "CE"},
            }
            for cnpj8, nome in (
                ("12345678", "Banco de Teste"),
                ("87654321", "Financeira de Teste"),
            )
        ]

        with self.assertRaises(ValidationError):
            InstituicoesLoteCriacao(quantidade=3, instituicoes=instituicoes)

    def test_deleta_instituicoes_da_uf_informada(self):
        self.db.instituicoes.delete_many.return_value = SimpleNamespace(deleted_count=1)

        resultado = deletar_instituicoes_lote(uf="ce", origem=None, db=self.db)

        self.db.instituicoes.delete_many.assert_called_once_with(
            {"endereco.uf": "CE"}
        )
        self.assertEqual(resultado, {"deleted_count": 1})

    def test_deleta_instituicoes_manualmente_cadastradas(self):
        self.db.instituicoes.delete_many.return_value = SimpleNamespace(deleted_count=2)

        resultado = deletar_instituicoes_lote(uf=None, origem="manual", db=self.db)

        self.db.instituicoes.delete_many.assert_called_once_with({"origem": "manual"})
        self.assertEqual(resultado, {"deleted_count": 2})

    def test_rejeita_delete_sem_filtro_ou_com_dois_filtros(self):
        for uf, origem in ((None, None), ("CE", "manual")):
            with self.subTest(uf=uf, origem=origem):
                with self.assertRaises(HTTPException) as erro:
                    deletar_instituicoes_lote(uf=uf, origem=origem, db=self.db)
                self.assertEqual(erro.exception.status_code, 422)


if __name__ == "__main__":
    unittest.main()