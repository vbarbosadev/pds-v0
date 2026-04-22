# 01 - Visao Geral e Decisoes

## Objetivo

Implementar o `ml-service` final do zero sobre o schema novo do banco, tratando o servico velho como inexistente para fins de arquitetura, contratos, persistencia e organizacao interna.

## Schema oficial

O schema oficial e:

- `products`
- `supermarkets`
- `price_history`
- `price_snapshots`
- `ai_training_runs`
- `ai_price_predictions`

O servico final nao deve depender de:

- `product_prices`
- `user_purchases`

## Fluxo oficial

O fluxo final sera:

`price_history -> price_snapshots -> ai_training_runs -> ai_price_predictions`

O endpoint online de analise continua existindo, mas ele deve operar com esta prioridade:

1. predicao persistida
2. snapshot recente para contextualizacao
3. fallback estatistico
4. `SEM_DADOS` quando a base for insuficiente

## Decisoes fechadas

- O servico velho nao sera reutilizado como base tecnica.
- O banco novo e a unica fonte de verdade.
- O treinamento sera parte obrigatoria da implementacao final.
- O fallback estatistico sera mantido.
- A compatibilidade com a API Java atual sera temporaria durante a migracao.
- O treino inicial sera batch e manual.

## Entregas obrigatorias do projeto

- ingestao funcional em `price_history`
- populacao de `supermarkets`
- resolucao de produtos para `products.id`
- geracao de `price_snapshots`
- execucao de treino com registro em `ai_training_runs`
- geracao de previsoes em `ai_price_predictions`
- endpoint online funcional sobre a arquitetura nova
- integracao com a API Java
- testes e observabilidade

## Dependencias entre trilhas

- `02` precisa ficar pronta antes das demais trilhas de implementacao.
- `03` e `04` destravam a base de dados real do pipeline.
- `05` depende de `04`.
- `06` depende de `05`.
- `07` depende de `05` e `06`.
- `08` depende de `07`, mas testes de base podem começar antes.
