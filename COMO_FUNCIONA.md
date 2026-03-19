# Como funciona o processamento de dados Python — CestaCheck

## Visão geral

O microserviço Python (`ml-service`) tem duas responsabilidades:
1. **Extrair** preços de PDFs do Procon Natal e persistir no banco
2. **Analisar** se um preço informado pelo usuário é barato, normal ou caro

```
PDF do Procon
    │
    ▼
pdf_extractor.py ──► PostgreSQL (product_prices)
                                  │
usuário informa preço             │ consulta histórico
    │                             │
    ▼                             ▼
price_analyzer.py ◄──────────────┘
    │
    ▼
veredito: BARATO / NORMAL / CARO
```

---

## 1. Extração do PDF (`extractor/pdf_extractor.py`)

### Estrutura do PDF Procon Natal

O PDF contém uma planilha com 43 colunas por linha de produto:

| Índice | Conteúdo |
|--------|----------|
| 0 | Nome do produto (ex: "Arroz Agulhinha") |
| 1 | Especificação (ex: "Tipo 2 (pct l kg)") |
| 2 | Marca predominante |
| 3 | Categoria |
| 4 | Quantidade |
| 5 | Unidade |
| **6 a 32** | **Preço em cada um dos 27 supermercados pesquisados** |
| 33 a 36 | Médias calculadas pelo Procon (ignoradas) |
| 37 a 42 | Maior preço, menor preço, diferença, variação, VAR, DP (ignorados) |

O PDF tem 4 páginas — uma por semana do mês pesquisado.

### Como a semana é detectada automaticamente

Cada página contém no rodapé um texto como:

> *"Pesquisa direta referente a 1º (primeira) semana de fevereiro de 2026"*

O extrator lê esse texto com `pdfplumber` e busca padrões como `1º (primeira)`, `segunda semana`, etc., para identificar qual semana corresponde a cada página:

```python
def detect_week_from_page(page) -> int | None:
    text = page.extract_text() or ""
    patterns = [
        (r"1[ºª°]?\s*\(primeira\)", 1),
        (r"2[ºª°]?\s*\(segunda\)",  2),
        ...
    ]
    for pattern, week in patterns:
        if re.search(pattern, text.lower()):
            return week
```

Com isso, uma única chamada ao endpoint `/extract-pdf` (sem informar `survey_week`) processa as 4 páginas do PDF de uma só vez:

```json
POST /extract-pdf
{
  "filename": "procon_fev2026.pdf",
  "survey_month": 2,
  "survey_year": 2026
}
```

Resposta:
```json
{
  "records_inserted": 3594,
  "duplicates_skipped": 0,
  "weeks_processed": [1, 2, 3, 4]
}
```

### Normalização do nome para `product_key`

Os nomes no PDF variam (marcas, acentos, formatação). O extrator normaliza para uma chave padronizada:

```
"Arroz Agulhinha Tipo 2 (pct l kg)"  →  arroz_agulhinha_1kg
"Feijão Carioquinha Tipo 1 (pct l kg)" → feijao_carioquinha_1kg
"Pão Francês kg"                      → pao_frances_kg
```

O mapeamento usa correspondência por substring após normalização Unicode:

```python
PRODUCT_KEY_MAP = [
    ("arroz agulhinha", "arroz_agulhinha_1kg"),
    ("feijao carioquinha", "feijao_carioquinha_1kg"),
    ...
]

def get_product_key(name: str) -> str | None:
    n = normalize(name)  # remove acentos, lowercase
    for pattern, key in PRODUCT_KEY_MAP:
        if normalize(pattern) in n:
            return key
```

### Tratamento de ausência ("F")

Quando uma célula contém `"F"`, significa que o produto estava em falta naquele supermercado. Esse registro é ignorado e **não** é inserido no banco:

```python
def parse_price(val) -> float | None:
    s = str(val).strip()
    if s.upper() == "F" or s in ("", "-"):
        return None   # produto em falta — ignora
    ...
```

### Idempotência

Antes de cada inserção, o código verifica se já existe um registro com a mesma combinação `product_key + supermarket + survey_week + survey_month + survey_year`. Se existir, o registro é pulado:

```python
exists = conn.execute(
    "SELECT 1 FROM product_prices WHERE product_key = :pk AND supermarket = :sm
     AND survey_week = :sw AND survey_month = :smo AND survey_year = :sy LIMIT 1"
)
if exists:
    skipped += 1
    continue
```

---

## 2. Análise de preços (`analyzer/price_analyzer.py`)

### Dupla abordagem de comparação

O CestaCheck compara o preço informado com o histórico de **duas formas**:

#### Abordagem específica
Considera apenas registros do produto exato pesquisado.

```
arroz_agulhinha_1kg → histórico: 108 registros (4 semanas × 27 supermercados)
```

Útil quando o usuário sabe exatamente qual produto está comprando.

#### Abordagem genérica (por categoria)
Agrupa produtos similares sob uma categoria comum e compara com todos:

```
arroz_agulhinha_1kg
        │
        ▼ generic_key = "arroz"
        │
        ├── arroz_agulhinha_1kg  (108 registros)
        └── (outros tipos de arroz, se existirem no futuro)
```

O mapeamento produto → categoria está em `GENERIC_KEY_MAP`:

```python
GENERIC_KEY_MAP = {
    "arroz_agulhinha_1kg":   "arroz",
    "carne_alcatra_kg":      "carne_bovina",
    "carne_musculo_kg":      "carne_bovina",  # alcatra e músculo na mesma categoria
    "batata_comum_kg":       "batata",
    "batata_doce_kg":        "batata",
    "sabao_po_500g":         "sabao",
    "sabao_barra_kg":        "sabao",
    ...
}
```

Isso permite que, ao comprar "alcatra", o usuário veja também como o preço se compara com o músculo (outra carne bovina do Procon), tornando a análise mais robusta.

### Algoritmo de veredito

Para cada abordagem (específica e genérica), o cálculo é o mesmo:

```
1. Busca preços dos últimos 90 dias no banco
   (tabela product_prices + user_purchases)

2. Calcula:
   média   = mean(preços)
   desvio  = std(preços)

3. Define faixas:
   BARATO  → price_informed < (média - 0.5 × desvio)
   NORMAL  → (média - 0.5 × desvio) ≤ price ≤ (média + 0.5 × desvio)
   CARO    → price_informed > (média + 0.5 × desvio)

4. Se menos de 5 registros → retorna "SEM_DADOS"
```

Exemplo com arroz a R$ 5,79:
```
média = R$ 4,67   desvio = R$ 0,59

limite barato   = 4,67 - (0,5 × 0,59) = R$ 4,37
limite caro     = 4,67 + (0,5 × 0,59) = R$ 4,96

5,79 > 4,96  →  CARO ✓
```

### Resposta completa do `/analyze-price`

```json
{
  "product_key":    "arroz_agulhinha_1kg",
  "generic_key":    "arroz",
  "price_informed": 5.79,

  // Abordagem específica (produto exato)
  "verdict":        "CARO",
  "historical_mean": 4.67,
  "historical_std":  0.59,
  "sample_size":    108,
  "price_range": {
    "cheap_below":      4.37,
    "expensive_above":  4.96
  },

  // Abordagem genérica (categoria completa)
  "generic_analysis": {
    "keys_included":  ["arroz_agulhinha_1kg"],
    "verdict":        "CARO",
    "historical_mean": 4.67,
    "historical_std":  0.59,
    "sample_size":    108,
    "price_range": {
      "cheap_below":     4.37,
      "expensive_above": 4.96
    }
  }
}
```

### Aprendizado contínuo

Cada compra registrada pelo usuário via `POST /api/v1/purchases` (Java) é salva na tabela `user_purchases`. O Python **sempre relê o banco** antes de calcular — sem retreinamento explícito:

```
Usuário compra arroz a R$ 3,89
    │
    ▼ Java salva em user_purchases
    │
    ▼ Próxima análise de arroz busca:
      product_prices  (Procon)  → 108 registros
      user_purchases  (usuários) → 1 novo registro
      ─────────────────────────
      total: 109 registros para o cálculo
```

---

## 3. Fluxo completo de uma requisição

```
Usuário → POST /api/v1/prices/check (Java :8080)
               │
               │ body: { productKey, priceInformed, supermarket, userId }
               │
               ▼
         PriceAnalysisService.java
               │
               │ POST /analyze-price (Python :8001)
               │
               ▼
         price_analyzer.py
               │
               ├─ query product_prices (últimos 90 dias)
               ├─ query user_purchases (últimos 90 dias)
               ├─ calcula abordagem específica
               └─ calcula abordagem genérica
               │
               ▼
         retorna JSON com verdict
               │
               ▼
         Java salva consulta em user_purchases
               │
               ▼
         Usuário recebe PriceCheckResponse
```
