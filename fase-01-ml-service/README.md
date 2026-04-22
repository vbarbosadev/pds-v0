# Fase 01 ML Service

Base inicial do novo `ml-service`, criada do zero para a `fase-01`.

## Objetivo

- subir um servico FastAPI novo
- validar conexao com o banco oficial
- expor healthchecks e metricas basicas
- preparar modulos internos para catalogo, ingestao, snapshots, treino, predicoes e serving

## Endpoints iniciais

- `GET /health/live`
- `GET /health`
- `GET /health/ready`
- `GET /metrics`
- `GET /products`
- `POST /analyze-price`

## Variaveis de ambiente

- `DATABASE_URL`
- `MODEL_ARTIFACTS_DIR`
- `DEFAULT_TRAIN_WINDOW_DAYS`
- `DEFAULT_PREDICTION_HORIZON_DAYS`
- `ENABLE_STATISTICAL_FALLBACK`
- `ENABLE_PERSISTED_PREDICTIONS`

## Observacao

Nesta fase, o endpoint `POST /analyze-price` responde com um retorno controlado de indisponibilidade funcional. O serving real fica para as fases seguintes.

## Execucao local

### Rodar com Python

```bash
cd fase-01-ml-service
python -m pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

### Rodar com Docker Compose

Na raiz do repositorio:

```bash
docker compose up --build db ml-service
```

## Validacao rapida

```bash
curl http://localhost:8001/
curl http://localhost:8001/health/live
curl http://localhost:8001/health/ready
curl http://localhost:8001/metrics
curl http://localhost:8001/products
```

## Testes

```bash
cd fase-01-ml-service
python -m pytest tests -p no:cacheprovider
```
