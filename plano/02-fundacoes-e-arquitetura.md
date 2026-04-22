# 02 - Fundacoes e Arquitetura

## Objetivo

Criar a base do novo `ml-service` com organizacao de codigo, contratos internos, configuracao, observabilidade e acesso ao banco oficial.

## Escopo

- estrutura do projeto
- conexao com banco
- configuracao
- organizacao modular
- contratos internos
- healthchecks
- logs e metricas basicas

## Estrutura recomendada

O servico deve ser organizado em modulos claros:

- `catalog`
- `ingestion`
- `history`
- `snapshots`
- `training`
- `predictions`
- `serving`
- `observability`

Cada modulo deve expor:

- camada de dominio
- camada de repositorio
- camada de servico
- contratos de entrada e saida

## Configuracao minima

- `DATABASE_URL`
- `MODEL_ARTIFACTS_DIR`
- `DEFAULT_TRAIN_WINDOW_DAYS`
- `DEFAULT_PREDICTION_HORIZON_DAYS`
- `ENABLE_STATISTICAL_FALLBACK`
- `ENABLE_PERSISTED_PREDICTIONS`

## Regras de arquitetura

- nenhuma query deve apontar para tabelas legadas
- nenhuma regra de negocio deve depender de `product_key` como identificador principal
- identificador principal no banco deve ser `UUID`
- compatibilidade por `productKey` deve existir apenas na borda de integracao

## API interna esperada

- servico de resolucao de produto
- servico de resolucao de supermercado
- servico de ingestao de pesquisa
- servico de ingestao de historico de usuario
- servico de consolidacao de snapshots
- servico de treino
- servico de geracao de predicoes
- servico de analise online

## Observabilidade minima

- healthcheck de banco
- healthcheck de capacidade de leitura do modelo
- logs estruturados por etapa do pipeline
- contadores de ingestao, snapshot, treino e predicao

## Partes iniciais

- criar o servico base
- configurar acesso ao banco
- criar estrutura modular
- definir DTOs internos
- criar healthchecks

## Partes complexas

- garantir separacao limpa entre modulos
- desenhar contratos internos sem acoplamento ao legado
- preparar instrumentacao que sirva tanto para batch quanto para endpoint online

## Dono sugerido

- Pessoa 1: plataforma e arquitetura
