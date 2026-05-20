CREATE TABLE IF NOT EXISTS banks (
    bank_id SERIAL PRIMARY KEY,
    bank_name VARCHAR(120) UNIQUE NOT NULL,
    app_name VARCHAR(180) NOT NULL
);

CREATE TABLE IF NOT EXISTS reviews (
    review_id BIGINT PRIMARY KEY,
    bank_id INTEGER NOT NULL REFERENCES banks(bank_id),
    review_text TEXT NOT NULL,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review_date DATE NOT NULL,
    sentiment_label VARCHAR(12) NOT NULL,
    sentiment_score NUMERIC(6,5) NOT NULL,
    identified_theme VARCHAR(120) NOT NULL,
    source VARCHAR(80) NOT NULL
);
