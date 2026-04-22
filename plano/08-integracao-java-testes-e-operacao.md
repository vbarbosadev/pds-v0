# 08 - Integracao Java, Testes e Operacao

## Objetivo

Fechar a entrega do `ml-service` final com integracao controlada na API Java, testes ponta a ponta e preparacao operacional.

## Escopo

- compatibilidade temporaria com a API Java atual
- plano de migracao para identificador canonico
- testes unitarios, integrados e ponta a ponta
- monitoramento e checklist operacional

## Integracao Java

A integracao deve ocorrer em duas fases.

### Fase de compatibilidade

- manter endpoint atual funcionando
- aceitar `productKey` na borda
- resolver internamente para `product_id`
- preservar comportamento esperado pelo app

### Fase final

- planejar mudanca da API Java para identificador canonico
- reduzir dependencia de adaptadores legados

## Testes obrigatorios

### Testes de base

- parser de PDF
- resolucao de produto
- resolucao de supermercado
- idempotencia de ingestao

### Testes de pipeline

- gravacao em `price_history`
- geracao de snapshots
- treino com registro em `ai_training_runs`
- geracao de predicoes em `ai_price_predictions`

### Testes de serving

- resposta com predicao persistida
- resposta com fallback estatistico
- resposta `SEM_DADOS`
- compatibilidade com contrato da API Java

### Testes ponta a ponta

- PDF ate `price_history`
- `price_history` ate `price_snapshots`
- `price_snapshots` ate treino
- treino ate predicao persistida
- API Java ate endpoint do `ml-service`

## Operacao

Deve haver visibilidade minima sobre:

- lotes processados
- taxa de nao mapeados
- volume de historico aprovado e pendente
- snapshots gerados
- treinos concluidos e falhos
- previsoes servidas com e sem fallback

## Ordem sugerida de rollout

1. validar ingestao
2. validar snapshots
3. validar treino
4. validar predicoes
5. conectar endpoint online
6. ativar integracao Java

## Partes iniciais

- montar massa de teste
- escrever testes por trilha
- validar integracao minima com Java

## Partes complexas

- garantir estabilidade ponta a ponta
- validar comportamento durante ausencia de predicoes
- medir qualidade real do baseline vs fallback estatistico

## Dono sugerido

- Pessoa 7: QA e operacao
