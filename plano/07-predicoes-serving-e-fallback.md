# 07 - Predicoes, Serving e Fallback

## Objetivo

Servir a inteligencia final ao app usando predicoes persistidas como fonte principal e analise estatistica como degradacao graciosa.

## Escopo

- geracao batch de `ai_price_predictions`
- consulta de previsoes validas
- endpoint online
- fallback estatistico
- compatibilidade de contrato na transicao

## Geracao de predicoes

Apos um treino concluido, o sistema deve gerar previsoes para:

- produto
- categoria

Cada linha em `ai_price_predictions` deve conter:

- `training_run_id`
- `product_id` ou `category`
- `predicted_price`
- `confidence`
- `predicted_for`

## Ordem da resposta online

1. buscar predicao persistida mais recente e valida
2. buscar snapshot recente para explicar contexto
3. usar fallback estatistico se nao houver predicao suficiente
4. retornar `SEM_DADOS` se a base for insuficiente

## Fallback estatistico

O fallback deve:

- usar base do schema novo
- operar sobre `price_history` aprovado e ou `price_snapshots`
- existir como mecanismo de resiliencia e comparacao de qualidade

## Compatibilidade temporaria

Enquanto a API Java ainda usar `productKey`, o endpoint do `ml-service` deve:

- aceitar o identificador legado na borda
- resolver para `product_id`
- responder no formato esperado pela integracao atual

## Partes iniciais

- gerar predicoes persistidas
- criar consulta de leitura de predicao valida
- expor endpoint online funcional
- manter fallback estatistico

## Partes complexas

- combinacao consistente entre predicao, snapshot e fallback
- definicao de validade temporal da predicao
- degradacao sem inconsistencias de mensagem ou veredito

## Dono sugerido

- Pessoa 6: serving e integracao
