# Fontes de Dados Abertos — Banco Central do Brasil

Portal oficial: https://dadosabertos.bcb.gov.br/

| Coleção | Conjunto no Portal BCB | URL Base da API / Arquivo | Formato | Chave de Ligação |
|---|---|---|---|---|
| `instituicoes` | Relação de Instituições em Funcionamento (`SedesBancoComMultCE`) | `https://olinda.bcb.gov.br/olinda/servico/Instituicoes_em_funcionamento/versao/v1/odata/SedesBancoComMultCE?$format=json` | OData / JSON | `CNPJ` -> `cnpj8` |
| `agencias` | Relação de Agências (`Agencias`) | `https://olinda.bcb.gov.br/olinda/servico/Informes_Agencias/versao/v1/odata/Agencias?$format=json` | OData / JSON | `CnpjBase` -> `cnpj8` |
| `dominios_verificados` | Domínios de Internet Verificados (`DominiosVerificados`) | `https://olinda.bcb.gov.br/olinda/servico/Instituicoes_em_funcionamento/versao/v1/odata/DominiosVerificados?$format=json` | OData / JSON | `CNPJ` -> `cnpj8` |
| `taxas_juros` | Taxas de Juros de Operações de Crédito (`TaxasJurosDiariaPorInicioPeriodo`) | `https://olinda.bcb.gov.br/olinda/servico/taxaJuros/versao/v2/odata/TaxasJurosDiariaPorInicioPeriodo?$format=json` | OData / JSON | `cnpj8` |
| `ranking_reclamacoes` | Ranking de Instituições por Índice de Reclamações | `https://www3.bcb.gov.br/rdrweb/rest/ext/ranking/arquivo?ano=2024&periodicidade=TRIMESTRAL&periodo=4&tipo=Bancos+e+financeiras` | CSV (`;` e Latin-1/UTF-8) | `CNPJ IF` -> `cnpj8` |
