"""
Analisador de preços.

Mantém duas abordagens de comparação:
  - Específica: compara com preços do mesmo produto exato (ex: arroz_agulhinha_1kg)
  - Genérica:   compara com todos os produtos da mesma categoria (ex: todo tipo de arroz)

A abordagem genérica captura melhor o mercado real, pois o Procon pesquisa
múltiplas marcas de cada item da cesta básica.
"""

from datetime import datetime, timedelta

import numpy as np
from sqlalchemy import create_engine, text
import os

from extractor.pdf_extractor import GENERIC_KEY_MAP


def get_engine():
    db_url = os.getenv("DATABASE_URL", "postgresql://cestacheck:cestacheck123@db:5432/cestacheck")
    return create_engine(db_url)


def _verdict_from_prices(prices: list[float], price_informed: float) -> dict:
    """Calcula veredito (BARATO / NORMAL / CARO) a partir de uma lista de preços."""
    if len(prices) < 5:
        return {
            "verdict": "SEM_DADOS",
            "historical_mean": None,
            "historical_std": None,
            "sample_size": len(prices),
            "price_range": None,
            "message": f"Histórico insuficiente ({len(prices)} registros). Mínimo necessário: 5.",
        }

    mean = float(np.mean(prices))
    std  = float(np.std(prices))
    cheap_below      = mean - 0.5 * std
    expensive_above  = mean + 0.5 * std

    if price_informed < cheap_below:
        verdict = "BARATO"
        msg = f"Ótimo preço! A média histórica é R$ {mean:.2f}."
    elif price_informed > expensive_above:
        verdict = "CARO"
        msg = f"Este produto está mais caro que o habitual. A média histórica foi R$ {mean:.2f}."
    else:
        verdict = "NORMAL"
        msg = f"Preço dentro da faixa normal. A média histórica é R$ {mean:.2f}."

    return {
        "verdict": verdict,
        "historical_mean": round(mean, 2),
        "historical_std":  round(std, 2),
        "sample_size": len(prices),
        "price_range": {
            "cheap_below":       round(cheap_below, 2),
            "expensive_above":   round(expensive_above, 2),
        },
        "message": msg,
    }


def _fetch_prices(conn, product_keys: list[str], cutoff_year: int, cutoff_month: int) -> list[float]:
    """Busca preços históricos (Procon + compras de usuários) para uma lista de product_keys."""
    placeholders = ", ".join(f":k{i}" for i in range(len(product_keys)))
    params = {f"k{i}": k for i, k in enumerate(product_keys)}
    params.update({"cy": cutoff_year, "cm": cutoff_month})

    procon = conn.execute(
        text(f"""
            SELECT price FROM product_prices
            WHERE product_key IN ({placeholders})
              AND is_promotional = false
              AND (survey_year > :cy OR (survey_year = :cy AND survey_month >= :cm))
        """),
        params,
    )

    user = conn.execute(
        text(f"""
            SELECT price_paid FROM user_purchases
            WHERE product_key IN ({placeholders})
              AND purchased_at >= make_date(:cy, :cm, 1)
        """),
        params,
    )

    return [float(r[0]) for r in procon] + [float(r[0]) for r in user]


def analyze_price(product_key: str, price_informed: float, supermarket: str = "") -> dict:
    """
    Analisa um preço informado em relação ao histórico, com dupla abordagem:

    - analysis_specific: comparação só com registros desse produto exato
    - analysis_generic:  comparação com toda a categoria (ex: todos os tipos de arroz)

    O campo 'verdict' e 'message' refletem a abordagem específica como padrão.
    """
    engine = get_engine()

    cutoff = datetime.now() - timedelta(days=90)
    cutoff_year, cutoff_month = cutoff.year, cutoff.month

    # Chave genérica da categoria
    generic_key = GENERIC_KEY_MAP.get(product_key)

    # Todos os product_keys que pertencem à mesma categoria genérica
    generic_siblings: list[str] = []
    if generic_key:
        generic_siblings = [k for k, g in GENERIC_KEY_MAP.items() if g == generic_key]

    with engine.connect() as conn:
        prices_specific = _fetch_prices(conn, [product_key], cutoff_year, cutoff_month)
        prices_generic  = _fetch_prices(conn, generic_siblings or [product_key], cutoff_year, cutoff_month) if generic_siblings else []

    analysis_specific = _verdict_from_prices(prices_specific, price_informed)
    analysis_generic  = _verdict_from_prices(prices_generic,  price_informed) if prices_generic else None

    return {
        "product_key":     product_key,
        "generic_key":     generic_key,
        "price_informed":  price_informed,

        # Abordagem específica (produto exato)
        "verdict":          analysis_specific["verdict"],
        "message":          analysis_specific["message"],
        "historical_mean":  analysis_specific["historical_mean"],
        "historical_std":   analysis_specific["historical_std"],
        "sample_size":      analysis_specific["sample_size"],
        "price_range":      analysis_specific["price_range"],

        # Abordagem genérica (categoria — ex: todos os tipos de arroz)
        "generic_analysis": {
            "keys_included": generic_siblings,
            **({} if analysis_generic is None else {
                "verdict":         analysis_generic["verdict"],
                "message":         analysis_generic["message"],
                "historical_mean": analysis_generic["historical_mean"],
                "historical_std":  analysis_generic["historical_std"],
                "sample_size":     analysis_generic["sample_size"],
                "price_range":     analysis_generic["price_range"],
            }),
        } if generic_siblings else None,
    }
