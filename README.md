# CestaCheck

Estado atual do projeto com a base da `fase-01` do novo `ml-service`.

## Estrutura necessaria

- `api/`: API Java Spring Boot
- `db/`: schema inicial do banco
- `fase-01-ml-service/`: novo servico FastAPI
- `docker-compose.yml`: subida integrada do ambiente

## Como subir

```bash
docker compose up --build
```

Servicos expostos:

- API Java: `http://localhost:8080`
- ML service: `http://localhost:8001`
- Postgres: `localhost:5432`

## Estado funcional do ml-service

Nesta versao, o `ml-service` ja entrega:

- bootstrap da aplicacao
- healthchecks
- metricas basicas
- leitura do catalogo em `products`
- resposta controlada de indisponibilidade para `POST /analyze-price`

Ainda nao entrega:

- ingestao de PDF
- snapshots
- treino
- predicoes persistidas

## Endpoints atuais do ml-service

- `GET /`
- `GET /health/live`
- `GET /health`
- `GET /health/ready`
- `GET /metrics`
- `GET /products`
- `POST /analyze-price`

## Testes do ml-service

```bash
cd fase-01-ml-service
python -m pytest tests -p no:cacheprovider
```
