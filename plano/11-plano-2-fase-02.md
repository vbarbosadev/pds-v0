# 11 - Plano 2 - Fase 02

## Objetivo

Evoluir a base criada na `fase-01` para entregar catalogo funcional, mapeamento deterministico e ingestao inicial no schema novo, sem quebrar a arquitetura modular ja estabelecida em `fase-01-ml-service`.

## Ponto de partida real

A `fase-01` ja deixou pronto:

- bootstrap do servico em `fase-01-ml-service/main.py`
- app FastAPI com rotas base em `fase-01-ml-service/cestacheck_ml/app.py`
- montagem de dependencias em `fase-01-ml-service/cestacheck_ml/bootstrap.py`
- configuracao de ambiente em `fase-01-ml-service/cestacheck_ml/config.py`
- acesso basico ao banco em `fase-01-ml-service/cestacheck_ml/db.py`
- modulo `catalog` com leitura de `products`
- modulo `ingestion` apenas como esqueleto
- modulo `history` apenas como esqueleto
- observabilidade minima, testes base e compose principal em `5432` e `8001`

Isso significa que a `fase-02` nao comeca do zero. Ela deve preencher os modulos que hoje estao vazios e conectar as primeiras rotas de trabalho real.

## Resultado esperado da fase

Ao final da `fase-02`, o servico deve conseguir:

- carregar supermercados oficiais no banco
- normalizar nomes vindos da pesquisa
- resolver itens de entrada para `products.id` e `supermarkets.id`
- rejeitar ou auditar itens nao mapeados sem derrubar o lote
- ingerir dados estruturados em `price_history`
- expor relatorio inicial de carga

O serving real, snapshots, treino e predicoes continuam fora desta fase.

## Escopo funcional

### 1. Catalogo

- bootstrap de `supermarkets`
- estrategia inicial de aliases de produto
- normalizacao textual reutilizavel
- resolucao deterministica para `products.id`
- resolucao deterministica para `supermarkets.id`

### 2. Ingestao

- contrato canonico de entrada de item pesquisado
- persistencia em `price_history`
- idempotencia de carga
- contabilizacao de inseridos, duplicados, ignorados e nao mapeados
- registro de erros de linha sem abortar o lote inteiro

### 3. Exposicao operacional minima

- endpoint ou job de bootstrap de supermercados
- endpoint ou job de ingestao estruturada
- endpoint ou consulta de auditoria resumida
- ampliacao de logs e metricas para catalogo e ingestao

## Fora de escopo

- parser robusto de PDF completo
- snapshots por produto ou categoria
- treino em `ai_training_runs`
- geracao de `ai_price_predictions`
- resposta inteligente de `POST /analyze-price`
- migracao da API Java para `product_id`

## Como a fase 02 se encaixa no codigo atual

### `cestacheck_ml/catalog`

Hoje o modulo ja lista produtos, mas ainda nao resolve entradas externas. A fase 02 deve transformar esse modulo em uma trilha completa de catalogacao:

- manter `CatalogService.list_products()`
- adicionar servicos de normalizacao e match
- adicionar consulta e bootstrap de supermercados
- adicionar tipos de retorno para itens resolvidos e itens pendentes

### `cestacheck_ml/ingestion`

Hoje o modulo so tem `NotImplementedError`. A fase 02 deve torná-lo o orquestrador da carga:

- receber item canonico ou lote
- chamar resolucao de catalogo
- delegar persistencia para `history`
- consolidar resultado do lote

### `cestacheck_ml/history`

Hoje o modulo e apenas um esqueleto de escrita. A fase 02 deve assumir a persistencia real em `price_history`:

- salvar item aprovado de pesquisa
- salvar item pendente quando aplicavel
- consultar duplicidade funcional
- devolver resultado de persistencia

### `cestacheck_ml/db.py`

Hoje centraliza verificacoes basicas e leitura de `products`. A fase 02 deve crescer esse arquivo com queries de apoio e, quando fizer sentido, mover parte delas para repositorios por modulo.

### `cestacheck_ml/bootstrap.py`

Hoje monta `catalog_service`, `observability_service` e `serving_service`. A fase 02 deve registrar:

- `history_service`
- `ingestion_service`
- componentes de resolucao de catalogo

### `cestacheck_ml/app.py`

Hoje expõe apenas a base do servico. A fase 02 deve adicionar rotas de trabalho real sem misturar regra de negocio nas rotas.

## Entregas tecnicas detalhadas

## 1. Expandir o schema de apoio

O schema oficial principal ja existe, mas a `fase-02` precisa decidir como guardar estrutura auxiliar de mapeamento e auditoria.

O minimo recomendado e adicionar tabelas auxiliares novas em `db/init.sql`:

- `product_aliases`
- `ingestion_runs`
- `ingestion_run_items`

### `product_aliases`

Objetivo:

- guardar alias aprovado
- ligar alias a um `products.id`
- permitir match deterministico

Campos recomendados:

- `id`
- `product_id`
- `alias_text`
- `normalized_alias_text`
- `source`
- `is_active`
- `created_at`

### `ingestion_runs`

Objetivo:

- registrar uma execucao de carga
- guardar totais do lote

Campos recomendados:

- `id`
- `source_kind`
- `source_reference`
- `status`
- `total_read`
- `total_inserted`
- `total_duplicate`
- `total_invalid`
- `total_unmapped`
- `started_at`
- `finished_at`

### `ingestion_run_items`

Objetivo:

- auditar item rejeitado, duplicado ou nao mapeado

Campos recomendados:

- `id`
- `ingestion_run_id`
- `line_reference`
- `raw_payload`
- `normalized_product_text`
- `normalized_supermarket_text`
- `outcome`
- `reason`
- `resolved_product_id`
- `resolved_supermarket_id`
- `created_at`

## 2. Implementar bootstrap de supermercados

Criar carga inicial dos supermercados oficiais usados na pesquisa.

### Arquivos alvo

- `fase-01-ml-service/cestacheck_ml/catalog/domain.py`
- `fase-01-ml-service/cestacheck_ml/catalog/contracts.py`
- `fase-01-ml-service/cestacheck_ml/catalog/repository.py`
- `fase-01-ml-service/cestacheck_ml/catalog/service.py`
- possivelmente `fase-01-ml-service/cestacheck_ml/db.py`

### Regras

- usar `canonical_key`
- nome padronizado
- cidade e estado preenchidos se ja houver fonte confiavel
- operacao idempotente
- nao depender de criacao manual para rodar ingestao

### Saida esperada

- metodo de bootstrap reaproveitavel
- contagem de inseridos e ja existentes

## 3. Implementar normalizacao textual

Criar um fluxo deterministico para normalizar:

- nome do produto vindo de pesquisa
- nome do supermercado
- campos auxiliares como marca, unidade e categoria

### Regras minimas

- lowercase
- remocao de acentos
- colapso de espacos
- remocao de ruido fixo
- padronizacao de unidade e peso quando possivel

### Recomendacao de design

Criar utilitarios pequenos, sem embutir a normalizacao dentro do endpoint.

Arquivos sugeridos:

- `fase-01-ml-service/cestacheck_ml/catalog/normalization.py`
- testes dedicados do normalizador

## 4. Implementar resolucao de produtos

O primeiro match deve ser seguro e explicavel, nao inteligente demais.

### Ordem sugerida

1. alias exato normalizado
2. alias deterministico por regra clara
3. sem match confiavel => item pendente

### Politica

- nao criar produto automaticamente
- nao aceitar fuzzy match agressivo nesta fase
- registrar o motivo quando falhar

### Estrutura recomendada

- `ProductResolutionResult`
- `ProductResolverService`
- repositorio de aliases

## 5. Implementar resolucao de supermercados

Mesma ideia do produto, mas com menor ambiguidade.

### Ordem sugerida

1. `canonical_key` exato
2. nome normalizado exato
3. alias oficial, se existir
4. sem match => item rejeitado ou pendente

## 6. Definir o contrato canonico de ingestao

Antes de ler PDF de verdade, a `fase-02` deve fechar o objeto interno que representa uma linha pronta para carga.

### Estrutura minima

- texto bruto do produto
- texto bruto do supermercado
- preco
- data observada
- origem
- referencia externa da carga
- metadados auxiliares

### Arquivos alvo

- `fase-01-ml-service/cestacheck_ml/ingestion/domain.py`
- `fase-01-ml-service/cestacheck_ml/ingestion/contracts.py`

## 7. Implementar gravacao em `price_history`

Essa e a entrega central da fase 02.

### Regras de persistencia

Para pesquisa institucional:

- `origin = research`
- `status = APPROVED` ou equivalente padronizado
- `source_kind = PROCON_PDF` ou valor fechado

Para entradas futuras de usuario:

- manter o modelo preparado para `origin = user`
- mas a gravacao real do usuario pode ficar como extensao posterior se faltar tempo

### Idempotencia minima

Nao repetir item equivalente para:

- `product_id`
- `supermarket_id`
- `observed_at`
- `price`
- `origin`
- `source_reference`

### Observacao importante

Se a idempotencia exigir uma chave mais clara, vale adicionar indice unico funcional ao schema auxiliar da fase 02.

## 8. Implementar o orquestrador de lote

O `IngestionService` deve:

1. abrir `ingestion_run`
2. percorrer cada item
3. normalizar e resolver produto e supermercado
4. tentar persistir em `price_history`
5. registrar outcome por item
6. fechar totais do lote

### Outcomes minimos

- `inserted`
- `duplicate`
- `invalid`
- `unmapped`

## 9. Expor rotas da fase 02

Rotas recomendadas:

- `POST /catalog/bootstrap/supermarkets`
- `POST /ingestion/research-records`
- `GET /ingestion/runs/{id}`

Se quiser reduzir superficie nesta fase, o terceiro item pode ser substituido por retorno detalhado direto na resposta do `POST`.

### Regras de camada

- rota chama service
- service coordena regra
- repository fala com banco

## 10. Expandir observabilidade

O que hoje existe em `metrics` e `health` precisa refletir trabalho real da fase 02.

Adicionar no minimo:

- contador de bootstrap de supermercados
- contador de itens ingeridos
- contador de duplicados
- contador de nao mapeados
- logs por lote com `source_reference`

## 11. Testes obrigatorios

### Unitarios

- normalizacao de produto
- normalizacao de supermercado
- match por alias
- caso sem match
- classificacao de duplicado

### Integracao

- bootstrap de supermercados no banco
- ingestao de lote pequeno em `price_history`
- item nao mapeado nao aborta o lote
- `GET /products` continua funcionando

### HTTP

- endpoint de bootstrap
- endpoint de ingestao
- resposta de auditoria do lote

## Ordem de implementacao recomendada

### Etapa 1 - Catalogo base

- adicionar tabelas auxiliares
- criar bootstrap de supermercados
- criar repositorio de aliases

### Etapa 2 - Normalizacao e resolucao

- implementar normalizador
- implementar resolucao de produto
- implementar resolucao de supermercado

### Etapa 3 - Persistencia

- implementar repositorio de `price_history`
- implementar idempotencia
- implementar registro de `ingestion_runs`

### Etapa 4 - Orquestracao e API

- ligar `IngestionService`
- registrar dependencias no bootstrap
- adicionar rotas

### Etapa 5 - Testes e endurecimento

- validar com massa pequena
- revisar outcomes de lote
- revisar logs e metricas

## Critero de pronto

A `fase-02` estara pronta quando:

- houver carga idempotente de supermercados
- houver resolucao deterministica para entradas conhecidas
- houver ingestao real em `price_history`
- itens nao mapeados forem auditaveis
- o lote retornar totais confiaveis
- os testes cobrirem catalogo, mapeamento e ingestao inicial

## Riscos principais

### Risco 1 - Match fraco de produto

Impacto:

- falso positivo em `product_id`

Mitigacao:

- usar apenas alias aprovado e match exato normalizado nesta fase

### Risco 2 - Schema auxiliar improvisado

Impacto:

- retrabalho na fase 03

Mitigacao:

- separar bem tabelas oficiais de tabelas auxiliares de catalogo e auditoria

### Risco 3 - Parser acoplado demais a ingestao

Impacto:

- dificultar evolucao de outras fontes

Mitigacao:

- fechar primeiro o contrato canonico do item ingerivel
- deixar parser como adaptador, nao como dono da regra

## Branch sugerida

- `fase-02`

## Arquivos que mais provavelmente serao tocados

- `db/init.sql`
- `docker-compose.yml` apenas se surgir nova dependencia operacional
- `fase-01-ml-service/cestacheck_ml/bootstrap.py`
- `fase-01-ml-service/cestacheck_ml/app.py`
- `fase-01-ml-service/cestacheck_ml/db.py`
- `fase-01-ml-service/cestacheck_ml/catalog/*`
- `fase-01-ml-service/cestacheck_ml/ingestion/*`
- `fase-01-ml-service/cestacheck_ml/history/*`
- `fase-01-ml-service/tests/*`

## Resumo executivo

Se a `fase-01` entregou a infraestrutura do servico, a `fase-02` deve entregar a primeira trilha de negocio real:

- entender entrada textual
- resolver entidades canonicas
- persistir historico bruto corretamente
- deixar o sistema pronto para snapshots na fase seguinte
