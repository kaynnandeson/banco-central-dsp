# API Banco Central — Dados Abertos

Trabalho Prático 3 da disciplina **QXD0099 — Desenvolvimento de Software para Persistência**, da Universidade Federal do Ceará (UFC), Campus Quixadá.

**Professor:** Francisco Victor da Silva Pinheiro  
**Integrantes:** Antonio Kaynnandeson Nascimento Paiva, Iarly Batista Mariano Maciel e André Cayare de Lima Sousa.

## 1. Objetivo

O projeto consiste em uma API REST desenvolvida com FastAPI e MongoDB para consultar e manipular informações públicas do Banco Central do Brasil (BCB). Os dados são coletados de fontes oficiais, tratados em Python e armazenados em cinco coleções do MongoDB.

A aplicação permite consultar instituições financeiras, agências, domínios verificados, taxas de juros e rankings de reclamações. Também oferece operações CRUD, filtros, paginação, relacionamentos entre coleções, consultas estatísticas e gráficos.

## 2. Fontes de dados

A fonte é o [Portal de Dados Abertos do Banco Central do Brasil](https://dadosabertos.bcb.gov.br/). Os dados são obtidos diretamente dos serviços oficiais do BCB, sem necessidade de baixar os arquivos manualmente.

| Coleção | Dados utilizados | Origem |
|---|---|---|
| `instituicoes` | Instituições financeiras em funcionamento | [SedesBancoComMultCE — OData](https://olinda.bcb.gov.br/olinda/servico/Instituicoes_em_funcionamento/versao/v1/odata/SedesBancoComMultCE) |
| `agencias` | Agências das instituições financeiras | [Agencias — OData](https://olinda.bcb.gov.br/olinda/servico/Informes_Agencias/versao/v1/odata/Agencias) |
| `dominios_verificados` | Domínios de internet verificados | [DominiosVerificados — OData](https://olinda.bcb.gov.br/olinda/servico/Instituicoes_em_funcionamento/versao/v1/odata/DominiosVerificados) |
| `taxas_juros` | Taxas de juros por instituição e modalidade | [TaxasJurosDiariaPorInicioPeriodo — OData](https://olinda.bcb.gov.br/olinda/servico/taxaJuros/versao/v2/odata/TaxasJurosDiariaPorInicioPeriodo) |
| `ranking_reclamacoes` | Ranking trimestral de reclamações | [Arquivo do ranking — BCB](https://www3.bcb.gov.br/rdrweb/rest/ext/ranking/arquivo) |

As quatro primeiras fontes retornam dados em JSON por meio do serviço OData. O ranking é disponibilizado em arquivo CSV, que também pode vir compactado em ZIP. Os links e as chaves de ligação estão detalhados em `docs/fonte_dados.md`.

## 3. Tecnologias utilizadas

- **Python:** coleta, transformação e regras da aplicação.
- **FastAPI:** criação dos endpoints REST e documentação interativa.
- **MongoDB e PyMongo:** armazenamento e consultas dos documentos.
- **Pydantic:** validação dos dados recebidos pela API.
- **HTTPX:** requisições às fontes oficiais do Banco Central.
- **Matplotlib:** geração dos gráficos.
- **Uvicorn:** execução da API.

As dependências estão no arquivo `requirements.txt`.

## 4. Coleções e modelagem

O banco utiliza cinco coleções. Cada documento possui pelo menos oito atributos, incluindo identificadores, informações específicas da fonte e campos de referência.

### `instituicoes`

Contém as instituições financeiras. Principais atributos: `_id`, `cnpj8`, `nome_instituicao`, `segmento`, `endereco`, `ddd`, `telefone`, `carteira_comercial`, `e_mail`, `sitio_na_internet` e `origem`.

### `agencias`

Contém as agências bancárias. Principais atributos: `_id`, `cnpj8`, `cnpj_sequencial`, `cnpj_dv`, `nome_if`, `segmento`, `codigo_compe`, `nome_agencia`, `endereco`, `data_inicio`, `posicao` e `origem`.

### `dominios_verificados`

Contém os domínios de internet verificados pelo BCB. Principais atributos: `_id`, `cnpj8`, `instituicao_financeira`, `dominio`, `tipo_de_dominio`, `codigo_conglomerado`, `conglomerado`, `proprietario_dominio`, `cnpj_registro_dominio` e `origem`.

### `taxas_juros`

Contém taxas de juros por período, instituição e modalidade. Principais atributos: `_id`, `cnpj8`, `instituicao_financeira`, `inicio_periodo`, `fim_periodo`, `segmento`, `codigo_modalidade`, `modalidade`, `posicao`, `taxa_juros_ao_mes`, `taxa_juros_ao_ano` e `origem`.

### `ranking_reclamacoes`

Contém os dados trimestrais do ranking de reclamações. Principais atributos: `_id`, `cnpj8`, `ano`, `trimestre`, `categoria`, `tipo`, `instituicao_financeira`, `indice`, `reclamacoes_respondidas`, `reclamacoes_procedentes`, `reclamacoes_analisadas`, `total_clientes_ccs_scr` e `origem`.

Alguns valores podem ser nulos, conforme a fonte original. Por exemplo, determinados conglomerados do ranking não possuem `cnpj8` informado pelo BCB.

### Relacionamentos e justificativa

A modelagem combina **documentos incorporados (embedding)** e **referências (referencing)**:

- **Embedding:** o objeto `endereco` fica dentro dos documentos de instituições e agências. Assim, os dados de localização são consultados junto com o próprio registro.
- **1:N — instituição e agências:** uma instituição pode possuir várias agências.
- **1:N — instituição e domínios:** uma instituição pode ter vários domínios verificados.
- **1:N — instituição e taxas de juros:** uma instituição pode apresentar taxas para diferentes operações e períodos.
- **1:N — instituição e rankings:** quando a fonte informa o CNPJ, uma instituição pode ter registros de reclamações de diferentes períodos.
- **N:N — instituições e modalidades de crédito:** uma instituição pode aparecer em várias modalidades, e uma modalidade pode estar associada a várias instituições. Essa associação é representada pelos registros da coleção `taxas_juros`, sem uma coleção separada para modalidades.

O campo `cnpj8`, correspondente aos oito primeiros dígitos do CNPJ, é utilizado para relacionar os dados entre as coleções. A consulta com `$lookup` permite reunir os documentos associados à mesma instituição. O uso de referências evita armazenar todas as agências ou taxas dentro de um único documento muito grande.

A descrição complementar da modelagem está em `docs/modelagem.md`.

## 5. Organização do projeto

```text
banco-central-dsp/
├── app/
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── schemas.py
│   └── routers/
│       ├── instituicoes.py
│       ├── recursos.py
│       ├── relacionamentos.py
│       ├── estatisticas.py
│       └── consultas.py
├── scripts/
│   ├── bcb_transformacao.py
│   └── importar_dados.py
├── analises/
│   └── gerar_relatorios.py
├── docs/
│   ├── fonte_dados.md
│   └── modelagem.md
├── dados/
├── tests/
├── .env.example
├── requirements.txt
└── README.md
```

- `app/`: conexão com o banco, modelos e endpoints da API.
- `scripts/`: coleta, limpeza, transformação e importação dos dados.
- `analises/`: consultas estatísticas e geração de gráficos.
- `docs/`: informações das fontes e justificativas da modelagem.
- `dados/`: pasta destinada a arquivos de dados utilizados na importação, quando necessário.

## 6. Instalação e configuração

É necessário ter **Python** e **MongoDB** instalados e o servidor MongoDB em execução.

Na pasta principal do projeto, execute os comandos abaixo no PowerShell:

**1. Criar e ativar o ambiente virtual:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**2. Instalar as dependências:**

```powershell
python -m pip install -r requirements.txt
```

**3. Criar o arquivo de configuração:**

```powershell
Copy-Item .env.example .env
```

O `.env` utiliza as seguintes configurações como padrão:

```env
MONGODB_URI=mongodb://127.0.0.1:27017
MONGODB_DB=banco_central_dsp
LOG_LEVEL=INFO
```

Se o MongoDB estiver em outro endereço ou utilizar outra configuração, altere o `MONGODB_URI` conforme o ambiente.

## 7. Importação dos dados

Com o MongoDB iniciado e acesso à internet, execute:

```powershell
python -m scripts.importar_dados --limite 10
```

O script consulta as cinco fontes, transforma os registros, grava os documentos no MongoDB e cria os índices definidos em `app/database.py`.

O parâmetro `--limite` controla a quantidade de documentos preparados por fonte. Para importar uma quantidade maior, por exemplo:

```powershell
python -m scripts.importar_dados --limite 200
```

O ranking utiliza, por padrão, o **3º trimestre de 2026**. É possível escolher outro período disponível na fonte:

```powershell
python -m scripts.importar_dados --limite 10 --ano-ranking 2026 --trimestre-ranking 3
```

Se algum registro não atender às condições de transformação, ele poderá ser ignorado. Por isso, a quantidade gravada pode ser menor que o limite solicitado.

## 8. Executar a API

Na pasta principal do projeto, execute:

```powershell
python -m uvicorn app.main:app --reload
```

Depois, acesse:

- **Swagger (documentação interativa):** http://127.0.0.1:8000/docs
- **Verificação de conexão:** http://127.0.0.1:8000/health

No Swagger é possível preencher os parâmetros e executar os endpoints diretamente.

## 9. Principais endpoints

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/instituicoes` | Listar instituições com paginação |
| GET | `/instituicoes/{id_instituicao}` | Consultar uma instituição |
| POST | `/instituicoes` | Cadastrar uma instituição |
| PATCH | `/instituicoes/{id_instituicao}` | Atualizar uma instituição |
| DELETE | `/instituicoes/{id_instituicao}` | Excluir uma instituição |
| POST | `/instituicoes/lote` | Inserir várias instituições |
| PATCH | `/instituicoes/lote` | Atualizar instituições em lote |
| DELETE | `/instituicoes/lote?uf=CE` ou `?origem=manual` | Excluir instituições em lote com filtro obrigatório |
| GET | `/agencias` e `/agencias/{id_documento}` | Listar e consultar agências |
| GET | `/dominios` e `/dominios/{id_documento}` | Listar e consultar domínios |
| GET | `/taxas-juros` e `/taxas-juros/{id_documento}` | Listar e consultar taxas |
| GET | `/ranking-reclamacoes` e `/ranking-reclamacoes/{id_documento}` | Listar e consultar reclamações |
| GET | `/instituicoes/{cnpj8}/detalhes` | Relacionamentos entre coleções com `$lookup` |
| GET | `/estatisticas/taxas-juros/modalidades` | Média de juros por modalidade |
| GET | `/estatisticas/agencias/por-uf` | Contagem de agências por estado |
| GET | `/estatisticas/reclamacoes/por-instituicao-trimestre` | Soma de reclamações por instituição e trimestre |
| GET | `/estatisticas/agencias/por-instituicao` | Contagem de agências por instituição |
| GET | `/estatisticas/taxas-juros/por-instituicao` | Compara taxas por instituição, modalidade e período |
| GET | `/estatisticas/reclamacoes/evolucao-trimestral` | Série trimestral das reclamações de uma instituição |

As operações CRUD de escrita são realizadas na coleção `instituicoes`. As demais coleções recebem dados pelo importador e disponibilizam endpoints de consulta.

### Exemplo de cadastro

**POST `/instituicoes`** — corpo de exemplo para um registro manual:

```json
{
  "cnpj8": "12345678",
  "nome_instituicao": "Banco de Teste",
  "segmento": "Banco Comercial",
  "endereco": {
    "municipio": "Quixadá",
    "uf": "CE"
  }
}
```

A API valida os campos com Pydantic. O ID do documento é gerado na inclusão. Para atualizar esse registro, pode-se utilizar `PATCH /instituicoes/{id_instituicao}` com um corpo como `{"telefone": "88999999999"}`.

Para cadastrar várias instituições, envie a quantidade e os dados de cada uma para `POST /instituicoes/lote`. A quantidade deve ser igual ao número de objetos no array e ser pelo menos 2:

```json
{
  "quantidade": 2,
  "instituicoes": [
    {
      "cnpj8": "12345678",
      "nome_instituicao": "Banco de Teste",
      "segmento": "Banco Comercial",
      "endereco": {
        "municipio": "Quixadá",
        "uf": "CE"
      }
    },
    {
      "cnpj8": "87654321",
      "nome_instituicao": "Financeira de Teste",
      "segmento": "Sociedade de Crédito",
      "endereco": {
        "municipio": "Fortaleza",
        "uf": "CE"
      }
    }
  ]
}
```

Para excluir em lote, informe exatamente um filtro na URL: `DELETE /instituicoes/lote?uf=CE` remove instituições da UF indicada; `DELETE /instituicoes/lote?origem=manual` remove instituições de origem manual. Sem filtro ou com ambos os filtros, a API retorna `422`. O filtro por UF pode incluir registros de qualquer origem.

## 10. Exemplos de consultas e filtros

As consultas utilizam recursos do MongoDB como `$gt`, `$gte`, `$lt`, `$lte`, `$ne`, `$in`, `$and`, `$or` e `$regex`, além de `sort()`, `skip()` e `limit()`.

| Consulta | Exemplo |
|---|---|
| Paginação de instituições | `GET /instituicoes?pagina=1&limite=10` |
| Agências de dois estados (`$in`) | `GET /agencias?ufs=SP&ufs=RS` |
| Busca textual de agência (`$regex` e `$or`) | `GET /agencias?termo=ESCR` |
| Agências por intervalo de datas | `GET /agencias?data_de=2018-01-01&data_ate=2018-12-31` |
| Pesquisa de domínio | `GET /dominios?termo=bb.com.br` |
| Excluir um tipo de domínio (`$ne`) | `GET /dominios?excluir_tipo=Dominio%20pr%C3%B3prio` |
| Taxas anuais entre dois valores | `GET /taxas-juros?taxa_anual_min=4&taxa_anual_max=10` |
| Taxas mensais maiores que um valor | `GET /taxas-juros?taxa_mensal_maior_que=0.3` |
| Taxas por período | `GET /taxas-juros?data_de=2026-11-17&data_ate=2026-11-24` |
| Ranking por ano e trimestre | `GET /ranking-reclamacoes?ano_de=2026&ano_ate=2026&trimestre=3` |
| Ordenação das taxas | `GET /taxas-juros?ordenar_por=taxa_juros_ao_ano&ordem=desc` |

Quando mais de um filtro é informado, a aplicação combina as condições em consultas MongoDB. Os resultados são paginados e trazem informações como `total`, `pagina`, `limite`, `total_paginas` e `dados`.

### Exemplo de relacionamento com `$lookup`

Consulta:

```text
GET /instituicoes/00000000/detalhes
```

Na execução com os dados do Banco do Brasil, a API retornou o documento da instituição junto com registros de agências, domínios verificados e taxas de juros associados ao mesmo `cnpj8`. O endpoint também apresenta a lista de reclamações relacionadas, quando existirem documentos com CNPJ correspondente.

### Exemplos de resultados estatísticos

Na importação de amostra utilizada nos testes, foram obtidos os seguintes resultados:

- **Agências por UF:** SP = 5, RS = 2, PA = 2 e SC = 1.
- **Taxas por modalidade:** média anual de aproximadamente **4,69%** e média mensal de **0,381%** para a modalidade ACC pós-fixada presente na amostra.
- **Reclamações por instituição e trimestre:** AGIBANK (conglomerado) apresentou **173 reclamações procedentes** no 3º trimestre de 2026.

Esses resultados dependem do período e da quantidade de dados importados. Ao importar outros registros, os valores poderão mudar.

### Consultas adicionais

As três consultas abaixo estão no grupo **Estatísticas** do Swagger e utilizam dados já armazenados nas cinco coleções.

**1. Agências por instituição**

```text
GET /estatisticas/agencias/por-instituicao?limite=10
```

Agrupa as agências pelo `cnpj8`, conta os registros e usa `$lookup` para buscar o nome na coleção `instituicoes`. Se a instituição não estiver na amostra importada, o nome pode ficar nulo. O resultado representa somente as agências existentes no MongoDB, não toda a rede bancária nacional.

**2. Comparação de taxas de juros entre instituições**

```text
GET /estatisticas/taxas-juros/por-instituicao
```

Preencha os parâmetros no Swagger:

| Parâmetro | Exemplo |
|---|---|
| `modalidade` | `Adiantamento sobre contratos de câmbio (ACC) - Pós-fixado referenciado em moeda estrangeira` |
| `inicio_periodo` | `2026-11-17` |
| `fim_periodo` | `2026-11-24` |
| `ordem` | `asc` (menores taxas primeiro) ou `desc` (maiores primeiro) |
| `limite` | `10` |

A consulta calcula a média anual e mensal das taxas por instituição, considerando **a mesma modalidade e o mesmo período**. Isso evita comparar linhas de crédito ou datas diferentes como se fossem equivalentes.

**3. Evolução trimestral de reclamações**

```text
GET /estatisticas/reclamacoes/evolucao-trimestral
```

Informe `instituicao_financeira` com o nome exato que aparece na coleção de reclamações, por exemplo `AGIBANK (conglomerado)`. A consulta soma as reclamações procedentes de cada trimestre e ordena os períodos cronologicamente.

**Importante:** a importação atual utiliza apenas um trimestre do ranking de cada vez. Com a amostra do 3º trimestre de 2026, a evolução pode mostrar apenas um período. Para comparar trimestres, é necessário ter registros de outros trimestres armazenados no banco. A consulta não inventa dados ausentes.

## 11. Agregações, índices e tratamento de erros

A API usa `aggregate()` com estágios como `$match`, `$group`, `$sort` e `$project` para calcular médias, contagens e somas. O endpoint de detalhes utiliza `$lookup` para unir coleções pelo campo `cnpj8`.

Foram definidos índices em campos utilizados nas consultas, como `cnpj8`, `endereco.uf`, datas, modalidades e períodos dos rankings.

O projeto registra operações e falhas por meio de logs. A API também utiliza códigos HTTP adequados, como `201` para criação, `204` para exclusão, `404` para registros inexistentes, `422` para entradas inválidas e `503` quando o MongoDB está indisponível.

## 12. Gráficos e relatórios

O módulo `analises/gerar_relatorios.py` consulta os dados do MongoDB e gera três gráficos usando Matplotlib:

1. Média anual das taxas de juros por modalidade.
2. Quantidade de agências por UF.
3. Índice médio de reclamações por instituição.

Para gerar os gráficos:

```powershell
python -m analises.gerar_relatorios
```

Os arquivos são salvos em `analises/saida/`:

```text
analises/saida/
├── top_modalidades_taxa_media_anual.png
├── agencias_por_uf.png
└── indice_reclamacoes_por_instituicao.png
```

Os três gráficos foram gerados e conferidos durante os testes do projeto. As consultas adicionais não alteram a geração desses gráficos.