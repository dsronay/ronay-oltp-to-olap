# End-to-End Data Warehouse Engineering: From OLTP to OLAP

A reproducible portfolio data warehouse project demonstrating how operational-style e-commerce data is ingested from PostgreSQL, cleaned, modeled with dbt, and transformed into analytics-ready datasets in DuckDB, with a static BI dashboard ready for Cloudflare Pages.

> **Disclaimer:** This project uses the public [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (or synthetic test samples in `data/samples/`) to reconstruct an OLTP-style simulation in PostgreSQL. It does **not** represent Olist's internal production architecture.

---

## Architecture

```mermaid
flowchart LR
    CSV["Olist CSVs (data/raw or data/samples)"] --> VAL["Python Validator & Loader"]
    VAL --> PG["PostgreSQL (source_oltp)"]
    PG --> BR["DuckDB Bronze (raw + metadata)"]
    BR --> SV["DuckDB Silver (dbt stg_* / int_*)"]
    SV --> GD["DuckDB Gold (dim_* / fct_* / mart_*)"]
    GD --> SQL["OLAP SQL (10 Business Questions)"]
    GD --> BI["Static BI Dashboard (Cloudflare Pages Ready)"]
```

---

## Quick Start

### 1. Environment Setup
```powershell
Copy-Item .env.example .env
Copy-Item warehouse\profiles.example.yml warehouse\profiles.yml
.\.venv\Scripts\Activate.ps1
python scripts\check_env.py
```

### 2. Run Full Pipeline (PostgreSQL + DuckDB + dbt + BI + Quality Report)
```powershell
docker compose up -d --wait
python scripts\run_pipeline.py --use-samples --source postgres
```
> To run with the full Kaggle Olist dataset, place the 9 CSV files in `data/raw/` and omit `--use-samples`.
> To run offline/CI without Docker, pass `--source csv`.

### 3. Preview Static BI Dashboard (Cloudflare Pages Ready)
```powershell
python -m http.server 8080 --directory dashboard
```
Open `http://localhost:8080`. To host publicly for free, deploy the `dashboard/` directory to **Cloudflare Pages**.

### 4. Run Tests & Linter
```powershell
pytest
ruff check src scripts tests
```

---

## Documentation & Evidence

- [Architecture & Source ERD](docs/architecture.md)
- [Data Dictionary](docs/data-dictionary.md)
- [Source-to-Target Mapping](docs/source-to-target-mapping.md)
- [Dimensional Model & Star Schema](docs/dimensional-model.md)
- [Metrics Glossary](docs/metrics-glossary.md)
- [Data Quality & Testing](docs/data-quality.md)
- [Operations Runbook](docs/runbook.md)
- [Technical Case Study](docs/case-study.md)
- [Latest Quality & Performance Report](reports/pipeline_quality_report.md)
