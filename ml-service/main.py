import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, text

from extractor.pdf_extractor import extract_pdf, GENERIC_KEY_MAP
from analyzer.price_analyzer import analyze_price

app = FastAPI(title="CestaCheck ML Service")

DATA_DIR = "/app/data/pdfs"


def get_engine():
    db_url = os.getenv("DATABASE_URL", "postgresql://cestacheck:cestacheck123@db:5432/cestacheck")
    return create_engine(db_url)


# ── Request / Response models ────────────────────────────────────────────────

class ExtractRequest(BaseModel):
    filename: str
    survey_month: int
    survey_year: int
    survey_week: Optional[int] = None  # None = auto-detect todas as páginas


class AnalyzeRequest(BaseModel):
    product_key: str
    price_informed: float
    supermarket: str = ""


# ── Endpoints ────────────────────────────────────────────────────────────────

@app.post("/extract-pdf")
def extract_pdf_endpoint(req: ExtractRequest):
    """
    Extrai e persiste preços de um PDF do Procon.

    - Se survey_week for omitido (ou null): processa todas as páginas do PDF,
      detectando automaticamente a semana de cada uma a partir do rodapé.
    - Se survey_week for 1-4: processa apenas a página correspondente.

    A inserção é idempotente: registros já existentes são ignorados.
    """
    pdf_path = os.path.join(DATA_DIR, req.filename)
    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail=f"PDF não encontrado: {req.filename}")

    records = extract_pdf(
        pdf_path=pdf_path,
        survey_month=req.survey_month,
        survey_year=req.survey_year,
        survey_week=req.survey_week,
    )

    engine = get_engine()
    inserted = 0
    skipped = 0
    weeks_found: set[int] = set()

    with engine.begin() as conn:
        for r in records:
            weeks_found.add(r["survey_week"])

            exists = conn.execute(
                text("""
                    SELECT 1 FROM product_prices
                    WHERE product_key = :pk
                      AND supermarket  = :sm
                      AND survey_week  = :sw
                      AND survey_month = :smo
                      AND survey_year  = :sy
                    LIMIT 1
                """),
                {
                    "pk":  r["product_key"],
                    "sm":  r["supermarket"],
                    "sw":  r["survey_week"],
                    "smo": r["survey_month"],
                    "sy":  r["survey_year"],
                },
            ).fetchone()

            if exists:
                skipped += 1
                continue

            conn.execute(
                text("""
                    INSERT INTO product_prices
                        (product_name, product_key, supermarket, price, is_promotional,
                         survey_week, survey_month, survey_year, source)
                    VALUES
                        (:pn, :pk, :sm, :price, :promo,
                         :sw, :smo, :sy, 'PROCON_PDF')
                """),
                {
                    "pn":    r["product_name"],
                    "pk":    r["product_key"],
                    "sm":    r["supermarket"],
                    "price": r["price"],
                    "promo": r["is_promotional"],
                    "sw":    r["survey_week"],
                    "smo":   r["survey_month"],
                    "sy":    r["survey_year"],
                },
            )
            inserted += 1

    return {
        "records_inserted":   inserted,
        "duplicates_skipped": skipped,
        "weeks_processed":    sorted(weeks_found),
    }


@app.post("/analyze-price")
def analyze_price_endpoint(req: AnalyzeRequest):
    """
    Retorna o veredito de preço com dupla abordagem:
    - análise específica do produto (ex: arroz_agulhinha_1kg)
    - análise genérica da categoria (ex: todos os tipos de arroz)
    """
    return analyze_price(req.product_key, req.price_informed, req.supermarket)


@app.get("/products")
def list_products():
    """Lista todos os produtos com histórico de preços, incluindo sua categoria genérica."""
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT product_key,
                       MAX(product_name) AS product_name,
                       COUNT(*)          AS record_count
                FROM product_prices
                GROUP BY product_key
                ORDER BY product_key
            """)
        )
        products = [
            {
                "product_key":   row[0],
                "generic_key":   GENERIC_KEY_MAP.get(row[0]),
                "product_name":  row[1],
                "record_count":  row[2],
            }
            for row in result
        ]
    return {"products": products}


@app.get("/health")
def health():
    return {"status": "ok"}
