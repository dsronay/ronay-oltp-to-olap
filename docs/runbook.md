# Runbook

## Prerequisites

- Python 3.11+ (`.venv`)
- Docker Desktop (for PostgreSQL `source_oltp`)
- `.env` copied from `.env.example` (and `warehouse/profiles.yml` copied from `warehouse/profiles.example.yml`)

## Local Execution (Full Pipeline with PostgreSQL)

1. Start PostgreSQL:
   ```powershell
   docker compose up -d --wait
   ```
2. Run the end-to-end pipeline (using synthetic samples):
   ```powershell
   .\.venv\Scripts\python.exe scripts\run_pipeline.py --use-samples --source postgres
   ```
   Or with full Kaggle Olist CSVs placed in `data/raw/`:
   ```powershell
   .\.venv\Scripts\python.exe scripts\run_pipeline.py --source postgres
   ```

## Local / CI Execution (CSV-to-Bronze Mode without Docker)

```powershell
.\.venv\Scripts\python.exe scripts\run_pipeline.py --use-samples --source csv
```

## Previewing the Static BI Dashboard

```powershell
.\.venv\Scripts\python.exe -m http.server 8080 --directory dashboard
```
Then open `http://localhost:8080` in your browser. To publish on **Cloudflare Pages (Free)**, deploy the `dashboard/` directory as the build output directory.

## Troubleshooting

- **Port 5432 collision on Windows:** If a local PostgreSQL service already occupies `5432`, set `POSTGRES_PORT=5433` in `.env` and recreate the container (`docker compose up -d --wait`).
- **DuckDB lock error:** Close any open DuckDB CLI or notebook connections before running `run_pipeline.py`.
