CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS products (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    canonical_key   VARCHAR(120) NOT NULL UNIQUE,
    name            VARCHAR(255) NOT NULL,
    category        VARCHAR(120),
    brand           VARCHAR(120),
    unit_label      VARCHAR(50),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS supermarkets (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    canonical_key   VARCHAR(120) NOT NULL UNIQUE,
    name            VARCHAR(255) NOT NULL,
    city            VARCHAR(120),
    state           CHAR(2),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS price_history (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id      UUID NOT NULL REFERENCES products(id),
    supermarket_id  UUID REFERENCES supermarkets(id),
    source_kind     VARCHAR(40) NOT NULL,
    source_reference VARCHAR(255),
    origin          VARCHAR(40) NOT NULL,
    status          VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    price           NUMERIC(10, 2) NOT NULL,
    observed_at     TIMESTAMPTZ NOT NULL,
    collected_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    is_promotional  BOOLEAN NOT NULL DEFAULT FALSE,
    notes           TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_price_history_product_observed
    ON price_history (product_id, observed_at DESC);

CREATE INDEX IF NOT EXISTS idx_price_history_status
    ON price_history (status);

CREATE TABLE IF NOT EXISTS price_snapshots (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id      UUID NOT NULL REFERENCES products(id),
    snapshot_date   DATE NOT NULL,
    window_days     INTEGER NOT NULL,
    sample_size     INTEGER NOT NULL,
    min_price       NUMERIC(10, 2) NOT NULL,
    max_price       NUMERIC(10, 2) NOT NULL,
    avg_price       NUMERIC(10, 2) NOT NULL,
    median_price    NUMERIC(10, 2) NOT NULL,
    std_dev_price   NUMERIC(10, 2),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_price_snapshots_product_date_window
        UNIQUE (product_id, snapshot_date, window_days)
);

CREATE TABLE IF NOT EXISTS ai_training_runs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_name      VARCHAR(120) NOT NULL,
    model_version   VARCHAR(120) NOT NULL,
    status          VARCHAR(30) NOT NULL,
    trained_from    DATE,
    trained_to      DATE,
    sample_size     INTEGER NOT NULL DEFAULT 0,
    mae             NUMERIC(10, 4),
    rmse            NUMERIC(10, 4),
    mape            NUMERIC(10, 4),
    metrics_json    JSONB NOT NULL DEFAULT '{}'::jsonb,
    artifact_path   VARCHAR(255),
    started_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at     TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ai_price_predictions (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id          UUID NOT NULL REFERENCES products(id),
    training_run_id     UUID REFERENCES ai_training_runs(id),
    prediction_date     DATE NOT NULL,
    horizon_days        INTEGER NOT NULL,
    predicted_price     NUMERIC(10, 2) NOT NULL,
    lower_bound_price   NUMERIC(10, 2),
    upper_bound_price   NUMERIC(10, 2),
    prediction_source   VARCHAR(40) NOT NULL DEFAULT 'MODEL',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_ai_price_predictions_product_date_horizon
        UNIQUE (product_id, prediction_date, horizon_days)
);

CREATE TABLE IF NOT EXISTS product_prices (
    id              BIGSERIAL PRIMARY KEY,
    product_name    VARCHAR(255) NOT NULL,
    product_key     VARCHAR(100) NOT NULL,
    supermarket     VARCHAR(255) NOT NULL,
    price           NUMERIC(10, 2) NOT NULL,
    is_promotional  BOOLEAN DEFAULT FALSE,
    survey_week     INTEGER NOT NULL,
    survey_month    INTEGER NOT NULL,
    survey_year     INTEGER NOT NULL,
    source          VARCHAR(50) DEFAULT 'PROCON_PDF',
    created_at      TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_product_prices_key_period
    ON product_prices (product_key, survey_year, survey_month);

CREATE TABLE IF NOT EXISTS user_purchases (
    id              BIGSERIAL PRIMARY KEY,
    user_id         VARCHAR(100) NOT NULL,
    product_key     VARCHAR(100) NOT NULL,
    product_name    VARCHAR(255) NOT NULL,
    supermarket     VARCHAR(255) NOT NULL,
    price_paid      NUMERIC(10, 2) NOT NULL,
    purchased_at    TIMESTAMP DEFAULT NOW(),
    verdict         VARCHAR(20),
    created_at      TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_user_purchases_product
    ON user_purchases (product_key);

CREATE INDEX IF NOT EXISTS idx_user_purchases_user
    ON user_purchases (user_id);
