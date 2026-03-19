# Casos de Uso — CestaCheck
> App de compras em supermercado com análise inteligente de preços

---

## Nível 1 — Baixa Complexidade
> Funcionalidades básicas de CRUD e navegação. Implementáveis rapidamente, geralmente um endpoint simples ou uma tela direta.

---

### UC01 — Cadastro de Usuário
**Descrição:** O usuário cria uma conta informando nome, e-mail e senha.
**Entrada:** nome, e-mail, senha
**Saída:** usuário criado, token de sessão
**Regras:** e-mail deve ser único; senha mínimo 6 caracteres

---

### UC02 — Login de Usuário
**Descrição:** O usuário acessa sua conta com e-mail e senha.
**Entrada:** e-mail, senha
**Saída:** token JWT de sessão
**Regras:** bloquear após 5 tentativas erradas

---

### UC03 — Criar Lista de Compras
**Descrição:** O usuário cria uma nova lista nomeada para uma ida ao supermercado.
**Entrada:** nome da lista (ex: "Compras da semana"), supermercado destino (opcional)
**Saída:** lista criada com ID único
**Regras:** usuário pode ter múltiplas listas ativas

---

### UC04 — Adicionar Item à Lista
**Descrição:** O usuário adiciona um produto à lista de compras com quantidade desejada.
**Entrada:** product_key ou nome livre, quantidade
**Saída:** item adicionado à lista
**Regras:** permitir produtos fora do catálogo do Procon (nome livre)

---

### UC05 — Remover Item da Lista
**Descrição:** O usuário remove um produto da lista.
**Entrada:** ID do item na lista
**Saída:** item removido
**Regras:** confirmação antes de remover

---

### UC06 — Marcar Item como Pego
**Descrição:** Durante a compra, o usuário marca um item da lista como já colocado no carrinho.
**Entrada:** ID do item
**Saída:** item marcado com status "PEGO", preço registrado
**Regras:** ao marcar, solicitar confirmação ou entrada do preço visto na prateleira

---

### UC07 — Reusar Lista de Compras
**Descrição:** O usuário duplica uma lista anterior para reaproveitar os itens.
**Entrada:** ID da lista existente, novo nome
**Saída:** nova lista criada com os mesmos itens, todos com status "PENDENTE"
**Regras:** não copiar preços anteriores, apenas os produtos e quantidades

---

### UC08 — Visualizar Histórico de Listas
**Descrição:** O usuário visualiza todas as listas criadas anteriormente com data e valor total gasto.
**Entrada:** userId
**Saída:** lista paginada com nome, data, supermercado e total gasto
**Regras:** ordenar da mais recente para a mais antiga

---

### UC09 — Listar Produtos com Histórico de Preço
**Descrição:** O usuário consulta quais produtos da cesta básica têm dados históricos disponíveis no sistema.
**Entrada:** nenhuma (ou filtro por categoria)
**Saída:** lista de produtos com product_key, nome e última média registrada
**Regras:** exibir apenas produtos com ao menos 5 registros históricos

---

## Nível 2 — Média Complexidade
> Funcionalidades que envolvem lógica de negócio, integração entre serviços (Java ↔ Python) ou processamento de dados.

---

### UC10 — Verificar Preço de um Item (Core da IA)
**Descrição:** Durante a compra, o usuário informa o preço de um produto visto na prateleira e recebe um veredito se está barato, na média ou caro.
**Entrada:** product_key, preço informado, supermercado
**Saída:** veredito (BARATO / NORMAL / CARO), média histórica, faixa de referência
**Regras:**
- Chamar o microserviço Python com os dados
- Se histórico insuficiente (< 5 registros): retornar "SEM_DADOS"
- Registrar a consulta no banco para enriquecer o histórico
**Inovação:** análise em tempo real no ponto de venda, baseada em dados públicos reais do Procon

---

### UC11 — Registrar Compra Realizada
**Descrição:** Ao finalizar as compras, o usuário confirma os itens pegos com os preços pagos. O sistema registra e analisa cada item.
**Entrada:** lista de itens com product_key, preço pago, supermercado
**Saída:** resumo da compra com veredito por item e total gasto
**Regras:**
- Para cada item, chamar o algoritmo Python e salvar o veredito
- Calcular total gasto
- Marcar a lista como "FINALIZADA"

---

### UC12 — Escanear Código de Barras
**Descrição:** O usuário escaneia o código de barras de um produto para identificá-lo automaticamente no catálogo.
**Entrada:** código de barras (EAN-13)
**Saída:** produto identificado com product_key e nome
**Regras:**
- Consultar base local primeiro
- Se não encontrado: retornar produto desconhecido e permitir cadastro manual
- Associar código de barras ao product_key para futuras buscas

---

### UC13 — Carregar Dados de PDF do Procon
**Descrição:** O administrador envia um novo PDF do Procon para o sistema extrair e persistir os preços históricos.
**Entrada:** arquivo PDF, semana, mês, ano
**Saída:** quantidade de registros inseridos e ignorados
**Regras:**
- Chamar o extrator Python (pdfplumber)
- Ignorar células "F" (produto em falta)
- Verificar duplicatas antes de inserir (idempotente)
- Registrar log da importação

---

### UC14 — Buscar Produto por Nome
**Descrição:** O usuário digita parte do nome de um produto e recebe sugestões do catálogo.
**Entrada:** texto de busca (mínimo 3 caracteres)
**Saída:** lista de produtos correspondentes com product_key e categoria
**Regras:** busca case-insensitive, sem acentos, correspondência parcial

---

### UC15 — Visualizar Histórico de Preços de um Produto
**Descrição:** O usuário consulta a evolução do preço de um produto ao longo dos meses, com base nos dados do Procon e compras de outros usuários.
**Entrada:** product_key
**Saída:** série histórica de preços por semana/mês, média por período, mínimo e máximo
**Regras:** exibir dados dos últimos 6 meses; separar dados Procon de dados de usuários

---

---

## Nível 3 — Alta Complexidade
> Funcionalidades que envolvem algoritmos mais sofisticados, cruzamento de múltiplas fontes de dados ou lógica de recomendação.

---

### UC16 — Comparar Supermercados por Lista (Recomendação)
**Descrição:** Antes de ir às compras, o usuário recebe uma recomendação de qual supermercado ficaria mais barato para comprar todos os itens da sua lista, com base nos preços históricos.
**Entrada:** ID da lista de compras
**Saída:** ranking de supermercados com preço estimado total da lista em cada um
**Regras:**
- Para cada item da lista, buscar o preço médio recente em cada supermercado
- Somar os preços médios por supermercado
- Exibir diferença em reais e percentual entre o mais barato e o mais caro
- Se algum item não tiver histórico em determinado supermercado, usar a média geral do produto
**Inovação:** guia de decisão de onde comprar antes mesmo de sair de casa, baseado em dados reais

---

### UC17 — Alerta de Variação Anormal de Preço
**Descrição:** O sistema detecta automaticamente quando o preço de um produto em determinado supermercado variou de forma atípica em relação à semana anterior e notifica o usuário.
**Entrada:** automático (job agendado após cada importação de PDF)
**Saída:** lista de alertas com produto, supermercado, preço anterior, preço atual e variação percentual
**Regras:**
- Disparar alerta quando variação > 15% em relação à semana anterior
- Classificar como ALTA (> 30%) ou MODERADA (15–30%)
- Usuário pode configurar quais produtos quer ser alertado
**Inovação:** monitoramento passivo de inflação local com base em dados públicos do Procon

---

### UC18 — Sugestão de Melhor Momento para Comprar
**Descrição:** Com base na tendência histórica de preços, o sistema sugere se o usuário deve comprar um produto agora ou esperar, indicando a tendência de queda ou alta.
**Entrada:** product_key
**Saída:** tendência (SUBINDO / ESTÁVEL / CAINDO), sugestão (COMPRE AGORA / AGUARDE), previsão de preço para as próximas 2 semanas
**Regras:**
- Usar regressão linear simples sobre os últimos 8 registros históricos do produto
- Se inclinação positiva (preço subindo): "COMPRE AGORA"
- Se inclinação negativa (preço caindo): "AGUARDE"
- Se inclinação próxima de zero: "ESTÁVEL"
- Exibir confiança da previsão baseada no R² da regressão
**Tecnologia:** scikit-learn (LinearRegression) no microserviço Python

---

### UC19 — Perfil de Gastos do Usuário
**Descrição:** O usuário visualiza um painel com análise dos seus próprios gastos em compras anteriores: quanto gastou por categoria, em quais supermercados compra mais e quanto economizou (ou pagou a mais) em relação à média do mercado.
**Entrada:** userId, período (último mês, últimos 3 meses, último ano)
**Saída:**
- Total gasto por período
- Gasto por categoria (Mercearia, Açougue, Hortifrúti, Higiene)
- Supermercados mais frequentados
- Índice de economia: soma das diferenças entre o preço pago e a média histórica por item
**Regras:**
- Calcular apenas sobre compras com veredito registrado
- Índice positivo = usuário economizou; negativo = pagou a mais

---

## Resumo por Sprint (sugestão)

| Sprint | Casos de Uso | Foco |
|---|---|---|
| **Sprint 1** (sem 1–2) | UC01, UC02, UC03, UC04, UC05, UC06, UC13 | Base do app + ingestão de dados |
| **Sprint 2** (sem 3–4) | UC07, UC08, UC10, UC11, UC12, UC14 | Fluxo completo de compra + IA core |
| **Sprint 3** (sem 5–6) | UC15, UC16, UC17, UC18, UC19 | Inteligência, recomendações e análise |

---

## Mapeamento de Inovação (requisito da apresentação)

| Caso de Uso | Inovação de Negócio |
|---|---|
| **UC10** | Veredito de preço em tempo real no ponto de venda com dados públicos do Procon |
| **UC16** | Recomendação de supermercado mais barato para a lista antes de sair de casa |
| **UC17** | Monitoramento passivo de inflação local por produto e supermercado |
| **UC18** | Previsão de tendência de preço com regressão linear (scikit-learn) |

> Para a apresentação, destacar **UC10** e **UC16** como as duas inovações principais — são as mais diretas, compreensíveis em 5 minutos e diretamente ligadas ao diferencial do sistema.
