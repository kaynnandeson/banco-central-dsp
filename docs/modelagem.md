
# Modelagem Documental — MongoDB (Dados Abertos BCB)

## 1. Objetivo

Este documento apresenta a modelagem documental das cinco coleções utilizadas no projeto API Banco Central — Dados Abertos.

A modelagem utiliza o MongoDB como banco de dados documental, considerando a organização dos documentos, seus atributos e os relacionamentos entre as coleções.

## 2. Coleções

### 2.1. instituicoes

Representa as instituições financeiras em funcionamento no Brasil, utilizando como referência o conjunto de dados SedesBancoComMultCE do Banco Central.

**Atributos:**

- `_id`: identificador único do documento no MongoDB.
- `cnpj8`: oito primeiros dígitos do CNPJ da instituição.
- `nome_instituicao`: nome da instituição financeira.
- `segmento`: segmento de atuação da instituição.
- `endereco`: objeto contendo os dados de localização.
  - `logradouro`
  - `complemento`
  - `bairro`
  - `cep`
  - `municipio`
  - `uf`
  - `municipio_ibge`
- `ddd`: código DDD do telefone.
- `telefone`: número de telefone da instituição.
- `carteira_comercial`: indicação de carteira comercial.
- `e_mail`: endereço eletrônico da instituição.
- `sitio_na_internet`: endereço do site oficial.
- `origem`: origem do registro (`bcb` ou `manual`).
- `data_atualizacao`: data da última atualização do documento.


### 2.2. agencias

Representa as agências bancárias vinculadas às instituições financeiras, utilizando como referência o conjunto de dados Agencias do Banco Central.

**Atributos:**

- `_id`: identificador único do documento no MongoDB.
- `cnpj8`: chave de referência da instituição financeira.
- `cnpj_sequencial`: parte sequencial do CNPJ.
- `cnpj_dv`: dígitos verificadores do CNPJ.
- `nome_if`: nome da instituição financeira.
- `segmento`: segmento da instituição.
- `codigo_compe`: código COMPE da instituição.
- `nome_agencia`: nome ou identificação da agência.
- `endereco`: objeto contendo os dados de localização.
  - `logradouro`
  - `complemento`
  - `bairro`
  - `cep`
  - `municipio`
  - `uf`
  - `municipio_ibge`
- `data_inicio`: data de início das atividades da agência.
- `ddd`: código DDD do telefone.
- `telefone`: número de telefone da agência.
- `posicao`: identificação da posição do registro.


### 2.3. dominios_verificados

Representa os domínios de internet oficiais verificados pelo Banco Central.

**Atributos:**

- `_id`: identificador único do documento no MongoDB.
- `cnpj8`: chave de referência da instituição financeira.
- `instituicao_financeira`: nome da instituição financeira.
- `dominio`: domínio de internet verificado.
- `tipo_de_dominio`: classificação do domínio.
- `codigo_conglomerado`: código do conglomerado financeiro.
- `conglomerado`: nome do conglomerado.
- `proprietario_dominio`: proprietário do domínio.
- `cnpj_registro_dominio`: CNPJ associado ao registro do domínio.

### 2.4. taxas_juros

Representa as taxas de juros de operações de crédito por instituição financeira e modalidade.

**Atributos:**

- `_id`: identificador único do documento no MongoDB.
- `cnpj8`: chave de referência da instituição financeira.
- `instituicao_financeira`: nome da instituição financeira.
- `inicio_periodo`: data inicial do período de referência.
- `fim_periodo`: data final do período de referência.
- `segmento`: segmento da operação de crédito.
- `codigo_modalidade`: código identificador da modalidade.
- `modalidade`: descrição da modalidade de crédito.
- `posicao`: identificação da posição do registro.
- `taxa_juros_ao_mes`: taxa de juros mensal.
- `taxa_juros_ao_ano`: taxa de juros anual.

### 2.5. ranking_reclamacoes

Representa o ranking trimestral das instituições financeiras por índice de reclamações do Banco Central.

**Atributos:**

- `_id`: identificador único do documento no MongoDB.
- `cnpj8`: chave de referência da instituição financeira.
- `ano`: ano de referência do ranking.
- `trimestre`: trimestre de referência.
- `categoria`: categoria do ranking.
- `tipo`: tipo de instituição financeira.
- `instituicao_financeira`: nome da instituição financeira.
- `indice`: índice de reclamações.
- `reclamacoes_respondidas`: quantidade de reclamações respondidas.
- `reclamacoes_procedentes`: quantidade de reclamações procedentes.
- `reclamacoes_analisadas`: quantidade de reclamações analisadas.
- `total_clientes_ccs_scr`: total de clientes considerados nas bases CCS e SCR.


## 3. Relacionamentos e Estratégia de Modelagem

A modelagem utiliza uma estratégia híbrida, combinando embedding e referencing, considerando a natureza dos dados e a necessidade de evitar duplicação desnecessária ou documentos excessivamente grandes.

### 3.1. Embedding

O embedding é utilizado para armazenar informações de endereço diretamente dentro dos documentos das coleções `instituicoes` e `agencias`.

O objeto `endereco` possui os seguintes atributos:

- `logradouro`
- `complemento`
- `bairro`
- `cep`
- `municipio`
- `uf`
- `municipio_ibge`

Essa estratégia permite acessar os dados de localização junto ao respectivo registro, sem precisar consultar outra coleção.

### 3.2. Referencing

O referencing utiliza o campo `cnpj8`, composto pelos oito primeiros dígitos do CNPJ, como chave de referência entre as instituições financeiras e as demais coleções.

Os relacionamentos são:

- **Instituições → Agências (1:N):** uma instituição pode possuir várias agências, identificadas pelo campo `cnpj8`.
- **Instituições → Domínios Verificados (1:N):** uma instituição pode possuir um ou mais domínios de internet verificados.
- **Instituições → Ranking de Reclamações (1:N):** uma instituição pode possuir vários registros de ranking, referentes a diferentes períodos e trimestres.
- **Instituições ↔ Modalidades de Crédito (N:N):** uma instituição pode oferecer diferentes modalidades de crédito, enquanto uma modalidade pode ser oferecida por diversas instituições. A coleção `taxas_juros` registra essa associação, incluindo os períodos e as respectivas taxas.

### 3.3. Justificativa da Estratégia

A combinação de embedding e referencing permite equilibrar desempenho e organização dos dados.

O embedding é adequado para os endereços, pois são informações diretamente relacionadas às instituições e agências.

O referencing é utilizado nas relações entre instituições e demais coleções, evitando documentos excessivamente grandes, principalmente no caso das agências, que podem apresentar múltiplos registros para uma mesma instituição.
