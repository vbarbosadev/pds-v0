CREATE TABLE product_prices (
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

CREATE INDEX idx_product_prices_key_period
    ON product_prices (product_key, survey_year, survey_month);

CREATE TABLE user_purchases (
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

CREATE INDEX idx_user_purchases_product ON user_purchases (product_key);
CREATE INDEX idx_user_purchases_user ON user_purchases (user_id);
