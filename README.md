# CestaCheck — Protótipo

Validação da integração entre API REST Java (Spring Boot) e microserviço Python (FastAPI) para análise de preços da cesta básica com base nos PDFs do Procon Natal.

## Pré-requisitos

- Docker + Docker Compose

## Como subir o ambiente

```bash
cd cestacheck
docker compose up --build
```

O primeiro build baixa as imagens e compila o projeto Java — pode levar alguns minutos.

## Roteiro de validação

### Passo 1 — Ambiente em pé

Aguarde até ver nos logs:
- `ml-service` respondendo na porta 8001
- `api` respondendo na porta 8080

### Passo 2 — Carregar PDF do Procon

Copie o PDF para `ml-service/data/pdfs/procon_fev2026_semana1.pdf`, depois:

```bash
curl -X POST http://localhost:8001/extract-pdf \
  -H "Content-Type: application/json" \
  -d '{"filename":"procon_fev2026_semana1.pdf","survey_week":1,"survey_month":2,"survey_year":2026}'
```

Esperado: `{"records_inserted": 312, "duplicates_skipped": 0}`

Para carregar as 4 semanas (se o PDF tiver as 4 páginas):

```bash
for week in 1 2 3 4; do
  curl -X POST http://localhost:8001/extract-pdf \
    -H "Content-Type: application/json" \
    -d "{\"filename\":\"procon_fev2026_semana${week}.pdf\",\"survey_week\":${week},\"survey_month\":2,\"survey_year\":2026}"
done
```

### Passo 3 — Verificar produtos disponíveis

```bash
curl http://localhost:8080/api/v1/prices/products
```

### Passo 4 — Verificar preço de um item

```bash
curl -X POST http://localhost:8080/api/v1/prices/check \
  -H "Content-Type: application/json" \
  -d '{
    "productKey": "arroz_agulhinha_1kg",
    "priceInformed": 5.79,
    "supermarket": "Supermercado Teste",
    "userId": "user_001"
  }'
```

Esperado: resposta com `verdict`, `historicalMean`, etc.

### Passo 5 — Registrar uma compra

```bash
curl -X POST http://localhost:8080/api/v1/purchases \
  -H "Content-Type: application/json" \
  -d '{
    "userId": "user_001",
    "productKey": "arroz_agulhinha_1kg",
    "productName": "Arroz Agulhinha 1kg",
    "supermarket": "Nordestão Potengi",
    "pricePaid": 4.29
  }'
```

Esperado: compra salva com `verdict: "BARATO"`.

### Passo 6 — Histórico do usuário

```bash
curl http://localhost:8080/api/v1/purchases/user_001
```

## Endpoints

### ml-service (porta 8001)

| Método | Path | Descrição |
|--------|------|-----------|
| POST | `/extract-pdf` | Extrai PDF do Procon e insere no banco |
| POST | `/analyze-price` | Retorna veredito para um produto + preço |
| GET | `/products` | Lista produtos com histórico |
| GET | `/health` | Health check |

### api Java (porta 8080)

| Método | Path | Descrição |
|--------|------|-----------|
| POST | `/api/v1/prices/check` | Verifica preço (chama Python) |
| GET | `/api/v1/prices/products` | Lista produtos disponíveis |
| POST | `/api/v1/purchases` | Registra compra de usuário |
| GET | `/api/v1/purchases/{userId}` | Histórico de compras do usuário |
