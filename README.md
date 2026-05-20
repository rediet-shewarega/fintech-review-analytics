# Fintech Review Analytics

Customer Experience Analytics for Ethiopian fintech apps (CBE, BOA, Dashen) using Google Play reviews.

## Project Objective

Build an end-to-end analytics pipeline that:
- Scrapes and cleans Google Play reviews.
- Classifies sentiment and identifies recurring themes.
- Stores processed records in PostgreSQL.
- Produces actionable product insights and visualizations.

## Repository Structure

```text
fintech-review-analytics/
├── .github/workflows/unittests.yml
├── .vscode/settings.json
├── requirements.txt
├── schema.sql
├── scripts/
├── src/
├── tests/
└── notebooks/
```

## Task 1: Data Collection and Preprocessing

### Methodology
- Data source: Google Play Store via `google-play-scraper`.
- Apps targeted:
  - Commercial Bank of Ethiopia Mobile
  - Bank of Abyssinia Mobile
  - Dashen Super App
- Fields collected:
  - `review` (review text)
  - `rating` (1 to 5)
  - `date` (`YYYY-MM-DD`)
  - `bank`
  - `source` (`Google Play`)

### Cleaning logic
- Drop rows with missing review text or rating.
- Remove empty review strings.
- Remove duplicate review text within each bank.
- Normalize review dates to `YYYY-MM-DD`.

### Run Task 1

```bash
python scripts/task1_scrape_preprocess.py --target-per-bank 400
```

Output files (ignored from Git):
- `data/raw/reviews_clean.csv`
- `data/raw/scrape_log.csv`

If you collect fewer than 400 per bank, document the limitation in your report (availability/rate-limit/date-window).

## Task 2: Sentiment and Thematic Analysis

### Sentiment approach
- Model: `distilbert-base-uncased-finetuned-sst-2-english`.
- Raw labels from model are POSITIVE/NEGATIVE.
- Business-facing neutral class is derived with confidence threshold (`score < 0.60` => `NEUTRAL`).

### Theme extraction approach
- TF-IDF is used to extract keywords and n-grams.
- Rule-based mapping groups reviews into business themes:
  - Account Access Issues
  - Transaction Performance
  - Reliability & Bugs
  - Feature Requests
  - Customer Support & OTP
  - General Feedback (fallback)

### Run Task 2

```bash
python scripts/task2_sentiment_theme.py
```

Output files:
- `data/raw/reviews_scored.csv`
- `data/raw/complaint_clusters.csv`

## Task 3: PostgreSQL Storage

### Database
- Database name: `bank_reviews`
- Tables:
  - `banks`
  - `reviews`

Schema is committed in `schema.sql`.

### Environment variables

```bash
export PGHOST=localhost
export PGPORT=5432
export PGUSER=postgres
export PGPASSWORD=postgres
export PGDATABASE=bank_reviews
```

### Run Task 3

```bash
python scripts/task3_load_postgres.py
```

Verification output:
- `data/raw/db_verification.txt`

## Task 4: Insights and Visualizations

### Produced plots
- Sentiment distribution by bank.
- Rating distribution by bank.
- Theme frequency by bank.
- Sentiment trend over time.

### Run Task 4

```bash
python scripts/task4_visualize_insights.py
```

Output artifacts:
- `data/raw/plots/*.png`
- `data/raw/bank_recommendations.md`

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_pipeline.py
```

## Tests

```bash
pytest -q
```

## CI/CD

GitHub Actions workflow in `.github/workflows/unittests.yml` installs dependencies and runs tests on pushes to `main` and on pull requests.

## Git Workflow (recommended)

Use one branch per task:
- `task-1`
- `task-2`
- `task-3`
- `task-4`

Use Conventional Commits, for example:
- `feat(scraping): add google play extraction for three banks`
- `feat(nlp): add distilbert sentiment pipeline`
- `feat(db): add postgres schema and loader script`
- `feat(viz): add sentiment and theme charts`

## Known Limitations

- Google Play review availability may vary by app and region.
- Transformer inference can be slower on CPU-only machines.
- Theme tagging currently combines keyword extraction with rule-based assignment; iterative tuning is expected.
