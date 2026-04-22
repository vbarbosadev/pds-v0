# 09 - Cronograma para 3 Pessoas

## Objetivo

Distribuir a implementacao completa do `ml-service` final entre 3 pessoas, com fases progressivas, dependencias claras e paralelismo realista.

## Premissas

- Pessoa 1: plataforma, arquitetura e integracao
- Pessoa 2: catalogo, ingestao e consolidacao de dados
- Pessoa 3: treinamento, predicoes, serving e validacao tecnica

Esse cronograma assume execucao em 6 semanas. Se a equipe tiver menos disponibilidade, a mesma ordem pode ser mantida em mais semanas.

## Visao geral por pessoa

### Pessoa 1

- estrutura do servico
- configuracao
- acesso ao banco
- healthchecks e observabilidade
- compatibilidade com API Java
- integracao final

### Pessoa 2

- supermercados
- aliases de produto
- parser de PDF
- gravacao em `price_history`
- auditoria de carga
- snapshots

### Pessoa 3

- pipeline de treino
- metricas
- predicoes persistidas
- endpoint online
- fallback estatistico
- validacao da inteligencia entregue

## Cronograma por semana

### Semana 1 - Fundacao

#### Pessoa 1

- criar a base do novo `ml-service`
- organizar modulos internos
- configurar conexao com banco
- definir configuracoes de ambiente
- criar healthcheck de banco e estrutura de logs

#### Pessoa 2

- preparar carga inicial de `supermarkets`
- definir estrategia de alias e normalizacao de produtos
- mapear regras de resolucao de produto para `products.id`
- levantar exemplos reais de nomes do PDF para mapeamento

#### Pessoa 3

- desenhar pipeline de treino no nivel de dominio
- definir formato do dataset derivado de `price_snapshots`
- definir baseline inicial do modelo
- definir como versionar artefatos de modelo e metricas

#### Entregas da semana

- esqueleto do servico criado
- regras de mapeamento de produto e supermercado definidas
- contrato inicial do pipeline de treino fechado

### Semana 2 - Catalogo e ingestao inicial

#### Pessoa 1

- consolidar estrutura modular e contratos internos
- criar camada base para repositorios e servicos
- preparar metricas basicas de pipeline

#### Pessoa 2

- implementar normalizacao textual
- implementar resolucao deterministica de produtos
- implementar parser de PDF com saida canonica
- implementar gravacao inicial em `price_history`

#### Pessoa 3

- preparar rotina de leitura de `price_snapshots`
- definir features iniciais do modelo
- preparar codigo base de treino e avaliacao

#### Entregas da semana

- parser gera estrutura canonica
- gravacao inicial em `price_history` funcionando
- base do treino pronta para receber snapshots

### Semana 3 - Ingestao robusta e snapshots

#### Pessoa 1

- revisar observabilidade da ingestao
- preparar interfaces internas para jobs batch
- definir padrao de erro e retorno para trilhas internas

#### Pessoa 2

- finalizar idempotencia de ingestao
- implementar relatorio de carga
- tratar itens nao mapeados e invalidos sem quebrar lote
- implementar snapshots por produto
- implementar snapshots por categoria

#### Pessoa 3

- montar dataset usando snapshots gerados
- executar primeiros treinos locais
- validar metrica minima e comportamento em base pequena

#### Entregas da semana

- ingestao robusta em `price_history`
- snapshots gerados corretamente
- primeiro treino experimental executado sobre snapshots

### Semana 4 - Treinamento oficial e predicoes

#### Pessoa 1

- preparar suporte operacional para artefatos de modelo
- revisar configuracao para treino e serving
- apoiar integracao entre jobs e endpoint online

#### Pessoa 2

- revisar qualidade do catalogo e cobertura dos aliases
- ajustar consolidacao e reprocessamento seguro
- validar consistencia entre produto e categoria

#### Pessoa 3

- implementar pipeline oficial de treino
- persistir execucoes em `ai_training_runs`
- implementar geracao batch de `ai_price_predictions`
- validar leitura de previsoes persistidas

#### Entregas da semana

- treino oficial persistindo metricas
- predicoes persistidas geradas apos treino valido
- consolidacao estabilizada

### Semana 5 - Serving e compatibilidade

#### Pessoa 1

- implementar integracao com a API Java
- manter compatibilidade temporaria por `productKey`
- definir estrategia de migracao futura para `product_id`

#### Pessoa 2

- implementar entrada de historico do usuario em `price_history`
- validar regras `research/approved` e `user/pending`
- reforcar auditoria de dados e consultas operacionais

#### Pessoa 3

- implementar endpoint online final
- priorizar predicao persistida
- adicionar fallback estatistico
- ajustar resposta para manter compatibilidade durante a migracao

#### Entregas da semana

- endpoint online funcionando sobre a arquitetura nova
- integracao Java conectada
- fallback estatistico operacional

### Semana 6 - Testes, endurecimento e aceite

#### Pessoa 1

- validar observabilidade ponta a ponta
- revisar healthchecks e cenarios de falha
- ajustar integracao final com Java e contratos externos

#### Pessoa 2

- executar validacao com PDFs reais
- revisar cobertura de mapeamento
- corrigir falhas de ingestao, snapshot e consistencia de dados

#### Pessoa 3

- validar qualidade do baseline de modelo
- comparar predicao persistida vs fallback estatistico
- revisar cenarios `SEM_DADOS`, ausencia de predicoes e base insuficiente

#### Entregas da semana

- fluxo ponta a ponta validado
- comportamento degradado validado
- checklist de aceite tecnico fechado

## Dependencias criticas

- Pessoa 2 depende da base de servico criada pela Pessoa 1.
- Pessoa 3 depende de snapshots gerados pela Pessoa 2.
- Pessoa 1 depende do endpoint online da Pessoa 3 para fechar a integracao com Java.
- A Semana 5 depende de treinamento e predicao persistida minimamente funcionais na Semana 4.

## Paralelismo recomendado

- Semanas 1 e 2: alto paralelismo
- Semana 3: trabalho paralelo com alinhamento diario entre Pessoa 2 e Pessoa 3
- Semana 4: foco principal em ML, com apoio de plataforma e dados
- Semana 5: foco principal em serving e integracao
- Semana 6: foco principal em testes, correcao e endurecimento

## Riscos e mitigacao

### Risco 1 - Mapeamento fraco de produtos

- impacto: ingestao incompleta ou incorreta
- mitigacao: auditoria obrigatoria de nao mapeados e politica de nao criar produto automaticamente

### Risco 2 - Base pequena para treino

- impacto: predicao fraca ou instavel
- mitigacao: manter fallback estatistico e baseline simples no inicio

### Risco 3 - Atraso na integracao entre trilhas

- impacto: semanas finais congestionadas
- mitigacao: fechar contratos internos na Semana 1 e validar entregas parciais toda semana

## Critero de aceite final por pessoa

### Pessoa 1

- servico sobe corretamente
- banco, healthchecks e observabilidade funcionam
- API Java integrada ao endpoint final

### Pessoa 2

- ingestao em `price_history` funciona com idempotencia
- snapshots por produto e categoria estao corretos
- itens nao mapeados e invalidos ficam auditaveis

### Pessoa 3

- treino gera `ai_training_runs`
- predicoes persistidas sao criadas em `ai_price_predictions`
- endpoint online serve predicao e degrada corretamente para fallback
