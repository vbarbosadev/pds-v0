# 04 - Ingestao e Price History

## Objetivo

Implementar a entrada de dados brutos no schema novo, com foco em PDFs do Procon e registros informados por usuarios.

## Escopo

- parser de PDF
- endpoint ou job de ingestao
- persistencia em `price_history`
- idempotencia
- auditoria de carga

## Entrada de pesquisa

Cada linha util do PDF deve gerar uma estrutura canonica com:

- alias textual do produto
- supermercado identificado
- preco
- data de referencia
- metadados da origem

## Gravacao em `price_history`

Para pesquisa institucional:

- `source = research`
- `status = approved`
- `recorded_at` deve representar a data real da pesquisa

Para historico do usuario:

- `source = user`
- `status = pending`

## Regras de idempotencia

Nao repetir carga equivalente para a mesma combinacao funcional de:

- produto
- supermercado
- data
- preco
- origem

## Comportamento para falhas

- item nao mapeado nao derruba o lote inteiro
- item invalido fica auditado
- duplicado e ignorado com contabilizacao

## Consultas de auditoria

Cada carga deve informar:

- total lido
- total inserido
- total duplicado
- total ignorado
- total nao mapeado

## Partes iniciais

- implementar parser com saida canonica
- gravar em `price_history`
- validar ingestao com arquivo real
- adicionar relatorio de carga

## Partes complexas

- robustez contra variacoes do PDF
- deduplicacao confiavel
- conciliacao entre datas da pesquisa e data de carga
- ingestao do historico do usuario no mesmo modelo de dominio

## Dono sugerido

- Pessoa 3: ingestao
