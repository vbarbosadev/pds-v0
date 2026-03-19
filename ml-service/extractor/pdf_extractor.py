"""
Extrator de PDFs do Procon Natal.

Estrutura das colunas em cada linha da tabela:
  col[0]  = PRODUTO
  col[1]  = ESPECIFICAÇÃO
  col[2]  = MARCAS PREDOMINANTES
  col[3]  = Categ.
  col[4]  = Quant.
  col[5]  = Unid.
  col[6..32] = 27 preços individuais por supermercado
  col[33..36] = médias (Preço Médio, Média Hipermercados, Média Supermercados, Média Atacarejo)
  col[37..42] = Maior, Menor, Diferença, Variação, VAR, DP  ← ignorados
"""

import unicodedata
import pdfplumber

# ── Supermercados na ordem exata das colunas 6..32 ───────────────────────────

SUPERMARKETS = [
    "Nordestão Potengi",
    "Nordestão Capim Macio",
    "Nordestão Petrópolis",
    "Pão de Açúcar",
    "Tirol",
    "Favorito Capim Macio",
    "Favorito Neópolis",
    "Carrefour Potengi",
    "Carrefour Candelária",
    "Rede Mais N. Descoberta",
    "Rede Mais Dix-Sept Rosado",
    "Rede Mais Alecrim",
    "Miramar Pirangi II",
    "Super Show Neópolis",
    "Super Show Quintas",
    "Super Show Nazaré",
    "Super Show Alvorada",
    "Merc. da Casa Cidade Alta",
    "Bom Dia Sta. Catarina",
    "Bom Dia Alecrim",
    "Assai Pitimbu",
    "Assai Roberto Freire",
    "Atacadão Pitimbu",
    "Atacadão Potengi",
    "Atacadão Lagoa Nova",
    "Mineirão Neópolis",
    "Mar Vermelho Candelária",
]

PRICE_START = 6   # primeira coluna de preço
PRICE_END   = 33  # exclusive — colunas 33+ são médias e estatísticas

# ── Mapeamento nome → product_key específico ─────────────────────────────────
# Ordem importa: padrões mais longos devem vir antes dos mais curtos.

PRODUCT_KEY_MAP = [
    ("arroz agulhinha",        "arroz_agulhinha_1kg"),
    ("feijao carioquinha",     "feijao_carioquinha_1kg"),
    ("feijão carioquinha",     "feijao_carioquinha_1kg"),
    ("acucar cristal",         "acucar_cristal_1kg"),
    ("açúcar cristal",         "acucar_cristal_1kg"),
    ("sal refinado",           "sal_refinado_1kg"),
    ("flacao de milho",        "flacao_milho_500g"),
    ("flocao de milho",        "flacao_milho_500g"),
    ("flocão de milho",        "flacao_milho_500g"),
    ("farinha de mandioca",    "farinha_mandioca_1kg"),
    ("macarrao semola",        "macarrao_semola_500g"),
    ("macarrão sêmola",        "macarrao_semola_500g"),
    ("pao frances",            "pao_frances_kg"),
    ("pão francês",            "pao_frances_kg"),
    ("biscoito doce maizena",  "biscoito_doce_500g"),
    ("bolacha salgada",        "biscoito_salgado_400g"),
    ("cream cracker",          "biscoito_salgado_400g"),
    ("cafe",                   "cafe_250g"),
    ("café",                   "cafe_250g"),
    ("leite cx",               "leite_longa_vida_1l"),
    ("oleo de soja",           "oleo_soja_900ml"),
    ("óleo de soja",           "oleo_soja_900ml"),
    ("margarina",              "margarina_250g"),
    ("carne bovina prim",      "carne_alcatra_kg"),
    ("alcatra",                "carne_alcatra_kg"),
    ("carne bovina seg",       "carne_musculo_kg"),
    ("musculo",                "carne_musculo_kg"),
    ("músculo",                "carne_musculo_kg"),
    ("frango congelado",       "frango_congelado_kg"),
    ("carne de sol",           "carne_sol_kg"),
    ("pescado",                "pescado_kg"),
    ("ovos",                   "ovos_dz"),
    ("queijo coalho",          "queijo_coalho_kg"),
    ("sabonete",               "sabonete_90g"),
    ("creme dental",           "creme_dental_90g"),
    ("agua sanitaria",         "agua_sanitaria_1l"),
    ("água sanitária",         "agua_sanitaria_1l"),
    ("detergente",             "detergente_500ml"),
    ("sabao em po",            "sabao_po_500g"),
    ("sabão em pó",            "sabao_po_500g"),
    ("sabao em barra",         "sabao_barra_kg"),
    ("sabão em barra",         "sabao_barra_kg"),
    ("tomate",                 "tomate_kg"),
    ("cebola",                 "cebola_kg"),
    ("cheiro verde",           "coentro_maco"),
    ("coentro",                "coentro_maco"),
    ("cebolinha",              "cebolinha_maco"),
    ("alface",                 "alface_pe"),
    ("repolho",                "repolho_kg"),
    ("jerimum",                "jerimum_kg"),
    ("macaxeira",              "macaxeira_kg"),
    ("chuchu",                 "chuchu_kg"),
    ("batata comum",           "batata_comum_kg"),
    ("batata doce",            "batata_doce_kg"),
    ("laranja",                "laranja_pera_kg"),
    ("banana",                 "banana_pacova_kg"),
]

# ── Mapeamento product_key → generic_key ────────────────────────────────────
# Permite análise por categoria (todos os tipos de arroz, todos os feijões, etc.)

GENERIC_KEY_MAP: dict[str, str] = {
    "arroz_agulhinha_1kg":   "arroz",
    "feijao_carioquinha_1kg":"feijao",
    "acucar_cristal_1kg":    "acucar",
    "sal_refinado_1kg":      "sal",
    "flacao_milho_500g":     "milho",
    "farinha_mandioca_1kg":  "farinha",
    "macarrao_semola_500g":  "macarrao",
    "pao_frances_kg":        "pao",
    "cafe_250g":             "cafe",
    "leite_longa_vida_1l":   "leite",
    "oleo_soja_900ml":       "oleo",
    "margarina_250g":        "margarina",
    "biscoito_doce_500g":    "biscoito",
    "biscoito_salgado_400g": "biscoito",
    "carne_alcatra_kg":      "carne_bovina",
    "carne_musculo_kg":      "carne_bovina",
    "frango_congelado_kg":   "frango",
    "carne_sol_kg":          "carne_sol",
    "pescado_kg":            "pescado",
    "ovos_dz":               "ovos",
    "queijo_coalho_kg":      "queijo",
    "sabonete_90g":          "sabonete",
    "creme_dental_90g":      "creme_dental",
    "agua_sanitaria_1l":     "agua_sanitaria",
    "detergente_500ml":      "detergente",
    "sabao_po_500g":         "sabao",
    "sabao_barra_kg":        "sabao",
    "tomate_kg":             "tomate",
    "cebola_kg":             "cebola",
    "coentro_maco":          "tempero_verde",
    "cebolinha_maco":        "tempero_verde",
    "alface_pe":             "alface",
    "repolho_kg":            "repolho",
    "jerimum_kg":            "jerimum",
    "macaxeira_kg":          "macaxeira",
    "chuchu_kg":             "chuchu",
    "batata_comum_kg":       "batata",
    "batata_doce_kg":        "batata",
    "laranja_pera_kg":       "laranja",
    "banana_pacova_kg":      "banana",
}

SKIP_PATTERNS = [
    "subtotal", "total", "produto em falta", "observa",
    "marcas", "hipermercados", "supermercados", "atacarejos",
    "medias", "médias", "produto", "especifica",
]


# ── Helpers ───────────────────────────────────────────────────────────────────

def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.lower().strip()


def get_product_key(name: str) -> str | None:
    n = normalize(name)
    for pattern, key in PRODUCT_KEY_MAP:
        if normalize(pattern) in n:
            return key
    return None


def parse_price(val) -> float | None:
    if val is None:
        return None
    s = str(val).strip()
    if s.upper() == "F" or s in ("", "-"):
        return None
    s = s.replace(".", "").replace(",", ".")
    try:
        v = float(s)
        return v if 0.01 <= v <= 1000 else None
    except ValueError:
        return None


def should_skip(row) -> bool:
    name = str(row[0]).strip() if row[0] else ""
    n = normalize(name)
    return any(pat in n for pat in SKIP_PATTERNS)


def detect_week_from_page(page, fallback_index: int = 0) -> int:
    """
    Retorna o número da semana (1–4) correspondente a esta página.

    O PDF do Procon Natal tem layout multi-coluna. O pdfplumber mistura os
    caracteres das colunas ao extrair texto livre, tornando inviável
    detectar "primeira"/"segunda" por regex — especialmente porque o produto
    "Carne de Sol primeira (kg)" existe em todas as páginas e polui a busca.

    A estrutura dos PDFs do Procon é sempre determinística:
        página 0 → semana 1
        página 1 → semana 2
        página 2 → semana 3
        página 3 → semana 4

    Por isso, usamos diretamente o índice da página como número da semana.
    """
    return fallback_index + 1


# ── Função principal de extração ─────────────────────────────────────────────

def extract_pdf(
    pdf_path: str,
    survey_month: int,
    survey_year: int,
    survey_week: int | None = None,
) -> list[dict]:
    """
    Extrai registros de preços do PDF.

    Se survey_week for None ou 0, processa todas as páginas e detecta
    automaticamente a semana de cada uma.
    Se survey_week for 1-4, processa apenas a página correspondente.
    """
    records = []

    with pdfplumber.open(pdf_path) as pdf:
        if survey_week and 1 <= survey_week <= len(pdf.pages):
            # Modo manual: processa só a página da semana informada
            pages_to_process = [(pdf.pages[survey_week - 1], survey_week)]
        else:
            # Modo automático: processa todas as páginas
            # A detecção tenta ler a semana do texto; usa índice como fallback.
            pages_to_process = [
                (page, detect_week_from_page(page, fallback_index=i))
                for i, page in enumerate(pdf.pages)
            ]

        for page, week in pages_to_process:
            tables = page.extract_tables()
            if not tables:
                continue

            for table in tables:
                # Pula as 2 primeiras linhas (cabeçalhos)
                for row in table[2:]:
                    if not row or len(row) < PRICE_END:
                        continue

                    name = str(row[0]).strip() if row[0] else ""
                    if not name or should_skip(row):
                        continue

                    product_key = get_product_key(name)
                    if not product_key:
                        continue

                    spec = str(row[1]).strip() if row[1] else ""
                    full_name = f"{name} {spec}".strip()

                    for i, supermarket in enumerate(SUPERMARKETS):
                        col_idx = PRICE_START + i
                        if col_idx >= PRICE_END:
                            break

                        price = parse_price(row[col_idx])
                        if price is None:
                            continue

                        records.append({
                            "product_name": full_name,
                            "product_key": product_key,
                            "supermarket": supermarket,
                            "price": price,
                            "is_promotional": False,
                            "survey_week": week,
                            "survey_month": survey_month,
                            "survey_year": survey_year,
                        })

    return records
