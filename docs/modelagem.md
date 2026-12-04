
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
