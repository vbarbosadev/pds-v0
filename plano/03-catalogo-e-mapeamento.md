# 03 - Catalogo e Mapeamento

## Objetivo

Resolver texto de entrada da pesquisa para entidades reais do banco, garantindo integridade entre PDFs, `products` e `supermarkets`.

## Escopo

- bootstrap de `supermarkets`
- camada de aliases de produto
- normalizacao textual
- estrategia de match
- auditoria de erros de mapeamento

## Supermercados

Deve existir uma carga inicial com os supermercados oficiais usados pelo Procon.

Regras:

- nome padronizado
- cidade e estado preenchidos
- ativos por padrao
- sem dependencia de cadastro manual durante ingestao

## Produtos

O parser nao deve gravar texto livre diretamente como produto final. Ele deve:

1. normalizar o nome lido
2. tentar match com alias conhecido
3. resolver para `products.id`
4. registrar pendencia se nao houver match confiavel

## Estrategia de resolucao

- normalizacao Unicode
- remocao de ruido textual
- consideracao de nome, marca, categoria e unidade
- prioridade para aliases aprovados
- rejeicao de match fraco

## Politica de criacao

- nao criar novos produtos automaticamente a partir do PDF
- itens nao mapeados entram em trilha de revisao
- somente catalogo validado alimenta `price_history`

## Artefatos necessarios

- tabela ou estrutura de aliases
- servico de normalizacao
- servico de match
- log de itens pendentes

## Partes iniciais

- cadastrar supermercados
- definir lista inicial de aliases
- implementar normalizacao textual
- criar resolucao simples e deterministica

## Partes complexas

- lidar com nomes ambiguos
- distinguir variacoes por peso, unidade e categoria
- evitar falso positivo de match
- produzir auditoria confiavel de nao mapeados

## Dono sugerido

- Pessoa 2: catalogo e mapeamento
