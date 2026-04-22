# 05 - Snapshots e Consolidacao

## Objetivo

Transformar historico bruto aprovado em agregados confiaveis para treino e consulta explicativa.

## Escopo

- job de consolidacao
- snapshots por produto
- snapshots por categoria
- reprocessamento seguro

## Regras de geracao

Os snapshots devem ser calculados apenas sobre `price_history` aprovado.

Cada snapshot precisa preencher:

- `avg_price`
- `min_price`
- `max_price`
- `sample_count`
- `period_start`
- `period_end`

## Tipos obrigatorios

- snapshot por produto
- snapshot por categoria

## Periodicidade

- padrao inicial: diario
- preparado para agregacao semanal sem alterar o contrato externo

## Reprocessamento

O job deve ser idempotente e permitir:

- recalculo por janela
- regeneracao segura de periodo
- correcao de inconsistencias sem duplicar linhas equivalentes

## Dependencias

- catalogo consistente
- ingestao em `price_history`
- regras claras para `approved` e `pending`

## Partes iniciais

- definir query de agregacao
- implementar snapshots por produto
- implementar snapshots por categoria
- validar numeros com massa pequena

## Partes complexas

- reprocessamento seguro
- consistencia entre produto e categoria
- eficiencia de execucao com crescimento da base

## Dono sugerido

- Pessoa 4: snapshots e consolidacao
