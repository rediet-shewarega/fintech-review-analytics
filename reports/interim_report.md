# Interim Report: Customer Experience Analytics for Fintech Apps

**Author:** Rediet Shewarega  
**Challenge:** 10 Academy Week 2 — Omega Consultancy  
**Date:** 17 May 2026

---

## 1. Executive summary

This interim submission documents progress on a Play Store review analytics pipeline for **Commercial Bank of Ethiopia (CBE)**, **Bank of Abyssinia (BOA)**, and **Dashen Bank**. Task 1 (scraping and preprocessing) is complete with **1,200+ reviews**. Task 2 sentiment and thematic analysis is underway with initial visualizations.

---

## 2. Scraping methodology & data quality

### Approach

- Used Python `google-play-scraper` with **newest-first** sorting and pagination until ≥400 reviews per bank.
- Apps: `com.combanketh.mobilebanking`, `com.boa.boaMobileBanking`, `com.dashen.dashensuperapp`.
- Locale: English (`en`), country `us` for broader review availability.

### Quality summary

| Metric | Result |
|--------|--------|
| Target per bank | ≥400 |
| Total reviews scraped | **1,200** (400 per bank) |
| Missing rate after cleaning | **0%** |
| Duplicate removal | By Play Store `reviewId` |
| Rows dropped (missing text/rating) | Documented in preprocess logs |
| Missing rate | Target <5% after cleaning |

Clean dataset columns: `review`, `rating`, `date`, `bank`, `source` — stored locally in `data/processed/reviews_clean.csv` (not committed).

---

## 3. Early sentiment findings

- **Tool:** VADER lexicon (fast, interpretable for interim); DistilBERT optional for final comparison.
- **Themes:** Keyword rules map reviews to business themes (Account Access, Transaction Performance, UI & Design, Customer Support, Feature Requests).

### Visualization

![Sentiment by bank](figures/sentiment_by_bank.png)

**Early insight:** CBE shows the highest share of positive sentiment in this sample; BOA has the largest negative share—aligned with its lower Play Store rating (3.4★ vs CBE 4.2★, Dashen 4.1★).

*Stacked bar chart of positive / neutral / negative counts per bank.*

---

## 4. Blockers & plan for final submission

| Blocker | Mitigation |
|---------|------------|
| Play Store rate limits | Paginate with delays; extend date range |
| PostgreSQL not on all machines | Document Docker/local setup; verify with SQL queries |
| Transformer model size | Run DistilBERT on subset; compare vs VADER in final report |

**Final plan (by 19 May):** Complete Task 3 DB load, Task 4 bank-specific recommendations (2 drivers + 2 pain points each), 3–5 polished plots, ethics section, 15-page PDF report.

---

## 5. Repository

GitHub: `https://github.com/rediet-shewarega/fintech-review-analytics` (branch `main`, `task-1` merged)
