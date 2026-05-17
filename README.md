# fintech-review-analytics

**10 Academy Week 2** — Customer Experience Analytics for Ethiopian fintech apps (CBE, Bank of Abyssinia, Dashen Bank). Scrapes Google Play reviews, analyzes sentiment & themes, stores data in PostgreSQL, and produces stakeholder insights.

## Banks & Play Store apps

| Bank | Package ID |
|------|------------|
| Commercial Bank of Ethiopia | `com.combanketh.mobilebanking` |
| Bank of Abyssinia (BoA Mobile) | `com.boa.boaMobileBanking` |
| Dashen Bank | `com.dashen.dashensuperapp` |

## Setup

```bash
git clone https://github.com/rediet-shewarega/fintech-review-analytics.git
cd fintech-review-analytics
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m nltk.downloader vader_lexicon
```

## Pipeline

```bash
# 1. Scrape (≥400 reviews per bank)
python scripts/scrape_reviews.py --min-per-bank 400

# 2. Clean
python scripts/preprocess_reviews.py

# 3. Sentiment + themes (VADER default)
python scripts/analyze_sentiment.py

# Optional: DistilBERT (requires transformers + torch)
pip install transformers torch
python scripts/analyze_sentiment.py --use-transformer

# 4. PostgreSQL (create DB first: createdb bank_reviews)
python scripts/load_postgres.py

# 5. Visualizations
python scripts/generate_insights.py
```

## Scraping methodology

- **Library:** [google-play-scraper](https://github.com/JoMingyu/google-play-scraper)
- **Sort:** Newest first, paginated with continuation tokens
- **Locale:** `lang=en`, `country=us` (broader pool; document if switching to `et`)
- **Fields:** review text, star rating, date, bank name, source
- **Raw output:** `data/raw/play_reviews_raw.csv` (gitignored)
- **Clean output:** `data/processed/reviews_clean.csv` (gitignored)

### Preprocessing

- Drop duplicates (Play Store `reviewId`)
- Drop rows missing text or rating
- Normalize dates to `YYYY-MM-DD`
- Output columns: `review`, `rating`, `date`, `bank`, `source`

## PostgreSQL

```bash
createdb bank_reviews
export PGHOST=localhost PGUSER=postgres PGPASSWORD=your_password PGDATABASE=bank_reviews
psql -d bank_reviews -f schema.sql
python scripts/load_postgres.py
```

## Project structure

```
fintech-review-analytics/
├── .github/workflows/unittests.yml
├── data/raw/          # gitignored
├── data/processed/    # gitignored
├── notebooks/
├── scripts/
├── schema.sql
├── src/config.py
└── tests/
```

## CI

GitHub Actions runs `pytest` and `pip install -r requirements.txt` on push/PR to `main`.

## Reports (separate folder)

Interim/final reports and figures are **not** in this repo. They live at:

`../fintech-week2-reports/` (sibling to this project)

Regenerate figures after analysis:

```bash
python scripts/generate_insights.py
```

## Ethics note

Play Store reviews skew negative (users often post after failures). Scraping date windows and app versions can introduce sampling bias—document limitations in reports.

## Team

10 Academy — Slack `#all-week2`
