# 10 - Plano 1 - Fase 01

## Objetivo

Implementar a fundacao do novo `ml-service` em uma branch dedicada, partindo do zero como se o repositorio ainda nao tivesse nenhum servico de ML pronto.

## Premissa principal

- o `ml-service` atual deve ser tratado como legado e nao como base tecnica
- a arquitetura nova comeca limpa, orientada ao schema oficial
- esta fase prepara estrutura, contratos e operacao minima para destravar as fases seguintes

## Escopo da fase

- criar a base do novo servico
- definir organizacao modular interna
- configurar ambiente e inicializacao
- conectar ao banco oficial
- criar healthchecks de aplicacao e banco
- padronizar logs estruturados e metricas basicas
- preparar contratos internos para ingestao, snapshots, treino e serving

## Fora de escopo nesta fase

- parser de PDF
- resolucao completa de produtos e supermercados
- gravacao em `price_history`
- geracao de `price_snapshots`
- treino de modelo
- geracao de `ai_price_predictions`
- endpoint final de predicao online
- integracao completa com a API Java

## Diretrizes de arquitetura

- nao reutilizar queries, DTOs ou regras do servico velho
- usar apenas o schema novo como fonte de verdade
- evitar dependencia interna de `productKey`
- manter compatibilidade legada apenas como adaptador futuro de borda
- separar modulos por responsabilidade de dominio

## Estrutura alvo

O novo `ml-service` deve nascer com estes modulos:

- `catalog`
- `ingestion`
- `history`
- `snapshots`
- `training`
- `predictions`
- `serving`
- `observability`

Cada modulo deve prever:

- dominio
- repositorio
- servico
- contratos de entrada e saida

## Ordem de implementacao

### Etapa 1 - Bootstrap do servico

- criar estrutura limpa do projeto
- definir dependencia principal do runtime
- criar ponto de entrada da aplicacao
- configurar layout de pastas e convencoes internas

### Etapa 2 - Configuracao e ambiente

- definir arquivo de configuracao base
- suportar `DATABASE_URL`
- suportar `MODEL_ARTIFACTS_DIR`
- suportar `DEFAULT_TRAIN_WINDOW_DAYS`
- suportar `DEFAULT_PREDICTION_HORIZON_DAYS`
- suportar `ENABLE_STATISTICAL_FALLBACK`
- suportar `ENABLE_PERSISTED_PREDICTIONS`

### Etapa 3 - Base de arquitetura interna

- criar contratos internos para cada modulo
- definir DTOs internos minimos
- criar interfaces de repositorio e servico
- preparar camada compartilhada para erros, validacao e utilitarios

### Etapa 4 - Infraestrutura de banco

- implementar conexao unica com o banco
- validar acesso ao schema oficial
- preparar camada base de repositorio
- impedir uso acidental de tabelas legadas

### Etapa 5 - Observabilidade minima

- criar healthcheck de aplicacao
- criar healthcheck de banco
- criar healthcheck de leitura de artefatos de modelo
- estruturar logs por etapa
- expor contadores basicos de ingestao, snapshot, treino e predicao

### Etapa 6 - Operacao local

- ajustar `Dockerfile` do novo servico
- integrar o servico ao `docker-compose` se necessario
- documentar como subir localmente
- validar inicializacao com configuracao minima

### Etapa 7 - Testes de base

- teste de boot da aplicacao
- teste de leitura de configuracao
- teste de healthcheck de banco
- teste de falha controlada quando configuracao essencial estiver ausente

## Entregas obrigatorias

- branch `fase-01` criada para esta trilha
- documento de arquitetura inicial definido
- esqueleto do novo `ml-service` pronto para evolucao
- conexao com banco funcionando
- healthchecks disponiveis
- logs estruturados e metricas basicas ativos
- instrucoes minimas de execucao local registradas

## Criterio de pronto

Esta fase estara concluida quando:

- o novo servico subir sem depender do codigo legado
- a conexao com o banco oficial estiver validada
- os modulos principais existirem com contratos internos claros
- os healthchecks responderem corretamente
- o projeto estiver preparado para receber as fases de catalogo, ingestao e treino

## Dependencias destravadas pela fase

Depois desta fase, as proximas trilhas poderao implementar com seguranca:

- catalogo e mapeamento
- ingestao em `price_history`
- snapshots
- pipeline de treino
- serving e integracao externa
