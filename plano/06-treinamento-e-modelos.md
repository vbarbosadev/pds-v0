# 06 - Treinamento e Modelos

## Objetivo

Implementar o pipeline de treino do `ml-service` final usando `price_snapshots` como base oficial.

## Escopo

- pipeline batch de treino
- features iniciais
- baseline de modelo
- metricas
- versao e artefatos
- registro em `ai_training_runs`

## Input oficial

O treino deve consumir `price_snapshots`, nao `price_history` bruto.

## Baseline inicial

O primeiro modelo deve ser simples e operavel:

- regressao simples ou modelo leve por produto e categoria
- uso de features temporais minimas
- uso dos agregados do snapshot

## Registro de execucao

Cada treino deve gerar um registro em `ai_training_runs` com:

- `model_version`
- `scope`
- `samples_used`
- `mae`
- `rmse`
- `status`
- `started_at`
- `finished_at`

## Artefatos

- modelo salvo fora do banco
- associacao logica entre artefato e `model_version`
- capacidade de carregar a ultima versao valida

## Politica inicial

- treino manual primeiro
- automatizacao posterior
- falha de treino nao deve quebrar ingestao nem consulta online

## Partes iniciais

- preparar dataset a partir de snapshots
- definir baseline de features
- treinar primeiro modelo
- registrar metricas no banco

## Partes complexas

- qualidade do modelo por categoria e produto
- versionamento confiavel de artefatos
- reproducibilidade de treino
- tratamento de base pequena ou desbalanceada

## Dono sugerido

- Pessoa 5: treinamento e modelos
