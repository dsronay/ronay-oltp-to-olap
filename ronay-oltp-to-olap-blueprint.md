# End-to-End Data Warehouse Engineering

## Google Antigravity Build Blueprint

**Project:** From OLTP to OLAP --- Public E-Commerce Analytics Platform\
**Owner:** Ronay\
**Version:** 1.0

------------------------------------------------------------------------

## 1. Instructions for Google Antigravity

Read this document completely before creating or changing files. Treat
it as the primary product and technical specification.

Work incrementally. Do not generate the whole application in one step.

1.  Inspect the repository, runtime, package manager, database tools,
    Docker availability, and Git state.
2.  Report the current state and propose an implementation plan before
    coding.
3.  Preserve existing work; never overwrite a non-empty repository
    blindly.
4.  Implement one milestone at a time and run relevant tests after each
    milestone.
5.  Keep documentation synchronized with implementation.
6.  Never fabricate metrics, test results, benchmark numbers, or
    production claims.
7.  Use only public or synthetic data. Never use confidential Telkom,
    OSS, government, client, or employer data.

### First task: Task 0 --- Repository Inspection

Do not code yet. Report: - Existing files and repository structure. -
Runtime versions and package manager. - Available PostgreSQL, Python,
Docker, and BI tooling. - Git branch and working-tree status. - Proposed
architecture and milestones. - Risks, assumptions, and decisions
requiring clarification.

If the repository is empty, propose a clean structure. If it contains
work, adapt the plan and preserve it.

------------------------------------------------------------------------

## 2. Product Overview

### Product name

**End-to-End Data Warehouse Engineering**

### Tagline

*From OLTP to OLAP: Building an Analytics-Ready Data Platform.*

### Vision

Build a reproducible end-to-end data warehouse that demonstrates how
operational-style e-commerce data is ingested, cleaned, modeled, tested,
and transformed into analytics-ready datasets for BI and future AI
applications.

This is a portfolio simulation, not a claim about Olist's real internal
production architecture.

### Objectives

-   Demonstrate relational OLTP and source-system analysis.
-   Build a repeatable ETL/ELT pipeline from PostgreSQL to an analytical
    warehouse.
-   Implement Bronze, Silver, and Gold layers.
-   Design facts and dimensions with documented grain.
-   Use dbt for transformations, tests, and documentation.
-   Use DuckDB as a lightweight analytical warehouse.
-   Deliver OLAP queries, dashboard-ready models, and a BI dashboard.
-   Publish engineering evidence: architecture, lineage, tests,
    reproducibility, and trade-offs.
-   Create a technical case study for international recruiters.

### How it complements Ronay AI Data Analyst Copilot

-   The warehouse prepares trusted, structured analytical data.
-   The Copilot lets users explore data using natural language and
    validated SQL.
-   Keep both projects independently demonstrable. Integrate them only
    after each works reliably.

------------------------------------------------------------------------

## 3. Scope

### MVP --- P0

1.  Public dataset acquisition and validation.
2.  Local development environment.
3.  PostgreSQL source database representing an OLTP-style schema.
4.  Extraction and loading into Bronze.
5.  Silver transformations: type normalization, null handling,
    deduplication, standardization, and quality checks.
6.  Gold dimensional model.
7.  dbt models, tests, documentation, and lineage.
8.  Representative OLAP queries.
9.  BI dashboard or dashboard-ready exports.
10. Automated tests and a runbook.
11. Architecture and technical case study documentation.

### P1 --- Optional after MVP

-   Incremental ingestion with documented watermark semantics.
-   SCD Type 2 for dimensions only when historical changes can be
    justified.
-   Pipeline run metadata and freshness checks.
-   Prefect orchestration.
-   GitHub Actions CI.
-   Data observability report.

### P2 --- Future

-   BigQuery or another managed warehouse target.
-   CDC with Debezium.
-   Streaming ingestion.
-   Production-grade access control and multi-tenancy.
-   Integration with Ronay AI Data Analyst Copilot.
-   Warehouse performance/cost comparison.

### Non-goals

-   Recreating Olist's real internal architecture.
-   Claiming the public dataset is a live transactional database.
-   Building an enterprise-scale platform.
-   Adding Kafka, Kubernetes, or complex infrastructure without a clear
    need.
-   Publishing confidential data or unsupported performance claims.

------------------------------------------------------------------------

## 4. Dataset and Source-System Strategy

### Recommended dataset

**Brazilian E-Commerce Public Dataset by Olist**\
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

It contains related CSV data for orders, order items, customers,
sellers, products, payments, reviews, geolocation, and product category
translation.

### Important caveat

The files are public analytical extracts, not a verified copy of Olist's
original OLTP database. Reconstruct an **OLTP-style source schema** in
PostgreSQL from the CSV files. Clearly describe it as a reconstructed
simulation, not Olist's production database.

### Data acquisition rules

-   Download manually from Kaggle or use a permitted Kaggle API
    workflow.
-   Do not commit the complete dataset unless license, size, and
    repository policy permit it.
-   Ignore `data/raw/` and generated database files in Git.
-   Include a tiny synthetic sample only if useful for testing.
-   Record dataset source, retrieval date, file names, row counts, and
    license/terms review.
-   Never commit Kaggle tokens or credentials.

### Suggested source entities

`customers`, `orders`, `order_items`, `products`, `sellers`, `payments`,
`order_reviews`, `geolocation`, `product_category_translation`.

Document each entity's grain, primary-key candidates, foreign-key
relationships, nullability, and known source-quality limitations.

------------------------------------------------------------------------

## 5. Recommended Technology Stack

  -----------------------------------------------------------------------
  Layer                   Technology              Purpose
  ----------------------- ----------------------- -----------------------
  OLTP-style source       PostgreSQL              Relational
                                                  operational-style
                                                  source

  Ingestion               Python 3.11+            CSV validation and
                                                  loading

  Transformation          dbt Core + dbt-duckdb   SQL transformations and
                                                  tests

  Analytical warehouse    DuckDB                  Local analytical
                                                  storage and OLAP

  Orchestration           Python CLI initially;   Repeatable execution
                          Prefect P1              

  Data quality            dbt tests + Python      Validate assumptions
                          checks                  

  BI                      Metabase or Looker      Dashboard
                          Studio-compatible       
                          exports                 

  Version control         Git + GitHub            Source history

  CI                      GitHub Actions, P1      Automated checks
  -----------------------------------------------------------------------

### Stack rationale

PostgreSQL demonstrates relational source-system skills. Python makes
ingestion explicit and testable. DuckDB is lightweight and local-first.
dbt provides modular transformations, dependencies, tests, and
documentation.

Avoid introducing BigQuery, Snowflake, Airflow, Dagster, Kafka, or
Kubernetes unless a concrete requirement justifies them. Docker Compose
may be used to run PostgreSQL locally.

------------------------------------------------------------------------

## 6. High-Level Architecture

``` text
              Public Olist CSV Dataset
                         |
                         v
              Python validation / loader
                         |
                         v
          PostgreSQL source (OLTP-style)
                         |
                    Extract / Load
                         |
                         v
                 Bronze layer (raw)
                         |
                   dbt transformations
                         |
                         v
              Silver layer (clean / conform)
                         |
                  dimensional modeling
                         |
                         v
                 Gold layer (analytics)
                         |
                +--------+---------+
                |                  |
                v                  v
            OLAP SQL          BI dashboard
                |
                v
       Optional AI Copilot integration
```

### Bronze

-   Preserve source-level values as faithfully as practical.
-   Add `ingested_at`, `source_file`, and `batch_id`.
-   Avoid business transformations beyond safe parsing and ingestion.

### Silver

-   Standardize types, formats, and timestamps.
-   Handle duplicates using deterministic documented rules.
-   Preserve meaningful missing values.
-   Validate relationships and business constraints.
-   Never silently discard records.

### Gold

-   Build business-friendly facts and dimensions.
-   Declare fact grain.
-   Use conformed dimensions where appropriate.
-   Document business metrics and known limitations.

------------------------------------------------------------------------

## 7. Data Modeling

### Source model

Create a PostgreSQL schema such as `source_oltp`. Define keys and
constraints only when supported by source data. Document imperfect
source keys rather than inventing constraints that reject valid records.

### Bronze

Use a DuckDB schema named `bronze`. Retain source columns and add
ingestion metadata. A row hash may be added for change detection.

### Silver

Use a schema named `silver`. Suggested staging models: -
`stg_customers` - `stg_orders` - `stg_order_items` - `stg_products` -
`stg_sellers` - `stg_payments` - `stg_order_reviews` -
`stg_geolocation` - `stg_product_category_translation`

Use `stg_` for staging, `int_` for intermediate logic, `dim_` for
dimensions, and `fct_` for facts.

### Gold dimensional model

**Dimensions** - `dim_customer` - `dim_product` - `dim_seller` -
`dim_date` - `dim_geography` only if geography mapping is reliable -
`dim_payment_type` optional

**Facts** - `fct_order_items` --- one row per order item. - `fct_orders`
--- one row per order. - `fct_payments` --- one row per payment
record. - `fct_reviews` --- one row per review record, if suitable.

Never mix order-level and item-level measures in one fact table without
explicit aggregation rules.

### Keys and history

-   Use surrogate keys where appropriate; retain source natural keys.
-   Define unknown-member behavior deliberately.
-   Generate keys deterministically.
-   SCD Type 2 is optional. The public snapshot does not provide
    complete change history. Any simulated SCD example must be labeled
    as a demonstration.

------------------------------------------------------------------------

## 8. Business Questions and Metrics

Build Gold models to answer: 1. What is GMV by month? 2. How many orders
are placed, delivered, and cancelled? 3. What is average order value? 4.
Which categories contribute most to sales? 5. Which states or regions
generate the most orders? 6. What is the payment-type distribution? 7.
How long does delivery take compared with the estimate? 8. What is the
review-score distribution? 9. Which sellers have the highest order-item
volume? 10. How do cancellations and delivery delays change over time?

### Metrics glossary

Define at minimum: - `order_count` - `delivered_order_count` -
`cancelled_order_count` - `gmv` - `aov` - `items_sold` -
`average_delivery_days` - `late_delivery_rate` - `average_review_score`

For each metric document business definition, SQL calculation, grain,
included/excluded statuses, null handling, and limitations.

Do not call item price "revenue" unless shipping, discounts, refunds,
and business rules are explicitly handled. Prefer precise names such as
`item_gmv` or `order_payment_value`.

------------------------------------------------------------------------

## 9. Pipeline Design

### MVP steps

1.  Validate required dataset files and columns.
2.  Load source CSVs into PostgreSQL.
3.  Profile source tables and capture row counts.
4.  Extract source tables into Bronze.
5.  Run dbt staging models.
6.  Build Silver transformations.
7.  Build Gold dimensions and facts.
8.  Execute dbt tests and custom validation.
9.  Generate a pipeline and data-quality summary.
10. Refresh BI-facing tables or views.

### Idempotency

-   Define replace, append, or merge behavior per table.
-   Ensure reruns do not create duplicates.
-   Use deterministic batch identifiers.
-   Document full-refresh versus incremental behavior.
-   Start with full refresh if that is simplest and safest.

### Incremental loading --- P1

If implemented, document watermark column, late-arriving data,
deduplication key, reprocessing window, backfill, and failure recovery.
Do not claim CDC unless actual change-data-capture is implemented.

### Orchestration

For MVP, provide one documented command or Python entry point. Add
Prefect only after the pipeline is stable.

------------------------------------------------------------------------

## 10. Data Quality and Testing

### dbt tests

Use suitable `not_null`, `unique`, `relationships`, and
`accepted_values` tests plus custom SQL tests.

### Example business validations

-   Order items reference existing orders.
-   Product and seller references are valid where source data supports
    it.
-   Payment values are non-negative unless source semantics explain
    otherwise.
-   Review scores are within the documented range.
-   Delivered orders have delivery timestamps where expected.
-   Delivery timestamps are not earlier than purchase timestamps, except
    documented anomalies.
-   Fact table grain is unique.
-   Gold metrics reconcile to Silver data under documented rules.

### Data quality report

Include: - Input/output row counts by layer. - Null rates for important
columns. - Duplicate counts. - Referential-integrity failures. - Invalid
date/value counts. - Reconciliation results. - Pipeline status and
duration.

Do not hide failed checks. Fail or mark a run degraded according to
documented severity.

### Test layers

-   Python unit tests for ingestion and parsing.
-   dbt tests for transformation rules.
-   Integration tests for source-to-warehouse flow.
-   Reconciliation tests for core metrics.
-   Smoke tests for BI-facing outputs.

------------------------------------------------------------------------

## 11. Repository Structure

``` text
ronay-oltp-to-olap/
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
├── docker-compose.yml
├── pyproject.toml
├── Makefile
├── config/
│   └── dataset.yml
├── data/
│   ├── raw/                 # ignored by Git
│   ├── samples/             # tiny synthetic sample only
│   └── processed/           # ignored by Git
├── scripts/
│   ├── validate_dataset.py
│   ├── load_postgres.py
│   ├── extract_to_bronze.py
│   └── run_pipeline.py
├── src/
│   └── ingestion/
│       ├── config.py
│       ├── loaders.py
│       ├── validators.py
│       └── logging_config.py
├── sql/
│   └── source_oltp/
│       ├── schema.sql
│       └── indexes.sql
├── warehouse/
│   ├── dbt_project.yml
│   ├── profiles.example.yml
│   ├── packages.yml
│   └── models/
│       ├── sources.yml
│       ├── staging/
│       ├── intermediate/
│       └── marts/
│           ├── dimensions/
│           ├── facts/
│           └── metrics/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── reconciliation/
├── reports/
│   └── .gitkeep
├── docs/
│   ├── product-requirements.md
│   ├── architecture.md
│   ├── data-dictionary.md
│   ├── source-to-target-mapping.md
│   ├── dimensional-model.md
│   ├── metrics-glossary.md
│   ├── data-quality.md
│   ├── runbook.md
│   ├── decisions/
│   └── images/
└── .github/
    └── workflows/
        └── ci.yml
```

Antigravity may adapt this structure to the repository, but must
document deviations.

------------------------------------------------------------------------

## 12. Configuration and Secrets

-   Use environment variables for credentials and connection strings.
-   Commit `.env.example`, never `.env`.
-   Never commit database passwords, Kaggle tokens, cloud keys, or
    personal credentials.
-   Use least-privilege database users.
-   Keep raw data and generated warehouse files out of Git.
-   Do not log secrets or sensitive connection strings.

Example `.env.example`:

``` dotenv
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=olist_source
POSTGRES_USER=warehouse_user
POSTGRES_PASSWORD=change_me
DUCKDB_PATH=./data/warehouse/olist_analytics.duckdb
DATA_DIR=./data/raw
```

------------------------------------------------------------------------

## 13. BI Dashboard Requirements

Create an executive dashboard with drill-down pages.

### Page 1 --- Executive Overview

-   GMV / payment value with exact definition.
-   Total orders.
-   Delivered orders.
-   AOV.
-   Monthly trend.
-   Order-status distribution.

### Page 2 --- Product and Seller Performance

-   Sales by category.
-   Top products with limitations noted.
-   Seller order-item volume.
-   Category trends.

### Page 3 --- Customer and Geography

-   Customer distribution by state.
-   Order frequency.
-   New vs repeat customer analysis only if identity and order history
    support the definition.

### Page 4 --- Delivery and Reviews

-   Average delivery duration.
-   Late delivery rate.
-   Review score distribution.
-   Delivery performance by region.

Each chart needs a title, unit, date range, and metric definition. Show
refresh date and note that the source is a public historical dataset,
not live data. Avoid misleading axes and filters that do not support a
real question.

------------------------------------------------------------------------

## 14. Public Technical Case Study

Create a public-facing case study on `ronay.web.id`.

**Title:** End-to-End Data Warehouse: From OLTP to OLAP\
**Subtitle:** Designing a reproducible analytics platform using
PostgreSQL, Python, dbt, and DuckDB.

Suggested sections: 1. Overview and business problem. 2. Challenge:
fragmented operational data and trusted analytics needs. 3. Architecture
and technology choices. 4. Pipeline: ingestion, Bronze, Silver, Gold. 5.
Data modeling: ERD, star schema, fact grain. 6. Data quality: tests,
reconciliation, anomalies. 7. Analytics: business questions, OLAP SQL,
dashboard. 8. Engineering decisions and trade-offs. 9. Results: only
measured, reproducible outcomes. 10. Limitations and next steps.

Publish architecture diagram, source ERD, star schema, pipeline flow,
dashboard screenshots, example SQL, quality report, README, and optional
demo recording.

Never include confidential Telkom, OSS, government, client, or employer
artifacts.

------------------------------------------------------------------------

## 15. Future Integration with AI Copilot

Only after both projects work independently, consider connecting curated
Gold tables or views to Ronay AI Data Analyst Copilot.

Required controls: - Read-only database role. - Schema/table
allowlist. - SQL parser or robust validation; do not rely on regex
alone. - Query timeout and row limits. - No credentials or secrets in
prompts. - No unrestricted access to OLTP source tables. - Audit logs
without sensitive payloads. - Explicit user consent before sending query
results to an LLM.

The Copilot should receive schema metadata and bounded approved results,
not unrestricted raw source data.

------------------------------------------------------------------------

## 16. Performance and Reliability

Establish baselines; do not invent targets. Measure: - Source loading
duration. - Extraction duration. - Transformation duration by model. -
Total pipeline duration. - Row counts by layer. - Warehouse file size. -
Duration of representative OLAP queries. - Test pass/fail counts.

Expect clear errors, structured logs, rerunnable pipelines,
deterministic transformations, no silent data loss, and documented
recovery steps. Optimize only after measuring.

------------------------------------------------------------------------

## 17. Six-Week Roadmap

Assumption: 10--12 hours per week, approximately 60--72 hours total.

### Week 1 --- Foundation and Source OLTP

-   Inspect environment and repository.
-   Set up Python and PostgreSQL.
-   Review dataset structure and terms.
-   Build validation script.
-   Design source ERD and schema.
-   Load selected entities.
-   Document assumptions.

**Deliverables:** source database, ERD, data inventory, loading
instructions.

### Week 2 --- Ingestion and Bronze

-   Implement extraction and loading.
-   Add batch metadata and logs.
-   Create DuckDB warehouse and Bronze schema.
-   Implement idempotent full refresh.
-   Add row-count and schema validation.

**Deliverables:** source-to-Bronze pipeline and tests.

### Week 3 --- Silver and Quality

-   Configure dbt-duckdb.
-   Build staging and Silver models.
-   Normalize types and timestamps.
-   Implement documented deduplication/null handling.
-   Add dbt and custom tests.
-   Generate quality report.

**Deliverables:** Silver layer, tests, quality report.

### Week 4 --- Gold and Dimensional Modeling

-   Define business processes and fact grain.
-   Build dimensions and facts.
-   Add metrics glossary.
-   Implement reconciliation tests.
-   Write OLAP SQL queries.

**Deliverables:** Gold layer, star schema, metrics, SQL examples.

### Week 5 --- BI and Hardening

-   Build dashboard pages.
-   Validate KPI definitions against SQL.
-   Add logging and failure handling.
-   Add integration and smoke tests.
-   Capture actual performance measurements.
-   Improve README and setup.

**Deliverables:** dashboard, test evidence, performance baseline.

### Week 6 --- Portfolio Release

-   Finalize architecture, ERD, star schema, and lineage.
-   Write technical case study.
-   Capture screenshots and optional demo.
-   Review licenses and attribution.
-   Clean repository and `.gitignore`.
-   Add CI if feasible.
-   Publish GitHub repository and portfolio case study.

**Deliverables:** public repository, reproducible demo, case study,
portfolio assets.

------------------------------------------------------------------------

## 18. Definition of Done

### Pipeline

-   [ ] Dataset source and limitations documented.
-   [ ] PostgreSQL source schema reproducible.
-   [ ] Source loading reruns safely.
-   [ ] Bronze, Silver, and Gold implemented.
-   [ ] Pipeline runnable using documented commands.
-   [ ] No secrets or raw private data committed.

### Modeling

-   [ ] Fact grain documented.
-   [ ] Dimensions and facts documented.
-   [ ] Key relationships tested.
-   [ ] Metric definitions documented.
-   [ ] OLAP queries answer business questions.

### Quality

-   [ ] Python unit tests pass.
-   [ ] dbt tests pass or exceptions documented.
-   [ ] Reconciliation checks implemented.
-   [ ] Quality report generated.
-   [ ] Failures are visible and actionable.

### Portfolio

-   [ ] README explains architecture and setup.
-   [ ] Architecture diagram included.
-   [ ] ERD and star schema included.
-   [ ] Dashboard or screenshots included.
-   [ ] Technical case study published.
-   [ ] Performance claims supported by actual measurements.
-   [ ] Dataset source and attribution clear.

------------------------------------------------------------------------

## 19. Official Documentation

Verify current versions and compatibility before installing
dependencies.

-   PostgreSQL: https://www.postgresql.org/docs/
-   Python: https://docs.python.org/3/
-   DuckDB: https://duckdb.org/docs/
-   dbt Core: https://docs.getdbt.com/docs/core/installation
-   dbt-duckdb: https://github.com/duckdb/dbt-duckdb
-   Prefect: https://docs.prefect.io/
-   Docker Compose: https://docs.docker.com/compose/
-   Metabase: https://www.metabase.com/docs/
-   GitHub Actions: https://docs.github.com/actions
-   Olist dataset:
    https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Do not blindly copy old tutorial versions. Resolve compatible
dependencies and lock them.

------------------------------------------------------------------------

## 20. Antigravity Task Sequence

Implement in this order:

**Task 0 --- Repository Inspection and Setup Plan**\
Inspect repository and environment; report findings and plan. Do not
code yet.

**Task 1 --- Project Foundation**\
Create structure, configuration, `.gitignore`, dependency files,
documentation skeleton, and a minimal check command.

**Task 2 --- Dataset Validation and Source OLTP**\
Implement dataset validation, PostgreSQL schema, source loading, tests,
and ERD.

**Task 3 --- Bronze Ingestion**\
Implement extraction and Bronze loading, metadata, logs, idempotency,
and rerun tests.

**Task 4 --- dbt Silver**\
Configure dbt-duckdb, build staging/Silver models, and add tests.

**Task 5 --- Gold Dimensional Model**\
Define grain and keys, build dimensions/facts, metrics, and
reconciliation tests.

**Task 6 --- OLAP Queries and BI**\
Create documented analyses, dashboard-facing views, dashboard, and KPI
validation.

**Task 7 --- Reliability and CI**\
Add integration tests, structured logs, error handling, optional GitHub
Actions, and measured baselines.

**Task 8 --- Portfolio Release**\
Finalize README, architecture docs, diagrams, screenshots, and case
study. Review security and licensing.

At the end of every task report: - Files created or changed. -
Implementation summary. - Commands executed. - Test/build results. -
Known issues and next task. - Assumptions made.

Never mark a task complete if tests were not run or results are unknown.

------------------------------------------------------------------------

## 21. Initial Prompt to Start in Google Antigravity

Copy this after placing the file in the repository root:

> Read `ronay-oltp-to-olap-blueprint.md` completely and treat it as the
> primary product and technical specification.
>
> Do not implement the whole project immediately. Start with **Task 0
> --- Repository Inspection and Setup Plan** only.
>
> Inspect the repository, runtime versions, available
> PostgreSQL/Python/Docker tooling, Git status, and existing files.
> Preserve existing work.
>
> Report the current environment, proposed architecture and repository
> structure, dependency compatibility considerations, implementation
> milestones with acceptance criteria, and risks or assumptions.
>
> Do not create application code until you have reported the plan.
> Follow all security, privacy, testing, and documentation requirements.
> Never fabricate metrics or use confidential employer/client data.

------------------------------------------------------------------------

## 22. Engineering Principles

1.  Correctness before complexity.
2.  Reproducibility before visual polish.
3.  Document data grain and metric definitions.
4.  Make data-quality failures visible.
5.  Measure before optimizing.
6.  Describe simulated architecture honestly.
7.  Keep secrets and raw data out of Git.
8.  Use only public or synthetic data.
9.  Keep the MVP small enough to finish.
10. Publish evidence, not unsupported claims.
