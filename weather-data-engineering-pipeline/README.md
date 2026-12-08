# Automated Weather Data Engineering Pipeline

A portfolio-ready ETL pipeline that extracts weather data from the free Open-Meteo API, validates and transforms it with Pandas, stores raw JSON locally (or optionally in Amazon S3), and loads clean records into PostgreSQL. An Apache Airflow DAG is included for scheduled orchestration.

## Architecture

```text
Open-Meteo API
     |
     v
Extract (Python requests)
     |--------------------> Raw JSON (data/raw/ or S3)
     v
Transform + validate (Pandas)
     |
     v
Load (PostgreSQL)
     |
     v
SQL analytics / reports
```

## Features

- No API key required (Open-Meteo).
- Multi-city extraction using latitude/longitude configuration.
- Retry and timeout handling for API requests.
- Data validation and UTC timestamps.
- Idempotent PostgreSQL upserts.
- Optional S3 raw-data archival.
- CLI entry point and Airflow DAG.
- Unit tests using mocked API responses; no live API or database required.

## Quick start

Requirements: Python 3.10+, PostgreSQL 13+ (for database loading).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set PostgreSQL credentials. The sample config includes Kakinada, Hyderabad, Bengaluru and Chennai; edit `config/cities.json` to change cities.

Run extraction + transformation and save a CSV locally (no database required):

```bash
python -m weather_pipeline.cli --output-csv data/processed/weather.csv
```

Load into PostgreSQL:

```bash
createdb weather_db
python -m weather_pipeline.cli --load-postgres
```

Run the complete pipeline (including PostgreSQL and optional S3 archival):

```bash
python -m weather_pipeline.cli --load-postgres --archive-s3
```

`--archive-s3` requires `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION`, and `S3_BUCKET` in `.env`, or an AWS IAM role.

## PostgreSQL schema and useful queries

The pipeline creates `weather_observations` automatically.

```sql
-- Latest reading by city (PostgreSQL)
```sql
SELECT DISTINCT ON (city)
       city, temperature_c, relative_humidity_pct, wind_speed_kmh, observed_at
FROM weather_observations
ORDER BY city, observed_at DESC;
```

More analytics are in `sql/analytics.sql`.

## Airflow

The DAG is in `dags/weather_etl_dag.py`. Install Airflow separately using the official constraints file for your Python version, then place this project in your Airflow environment / configure `PYTHONPATH`. Configure the same environment variables and install project requirements. The DAG runs daily by default.

## Configuration

- `config/cities.json`: city names and coordinates.
- `.env`: database, S3 and runtime settings.
- `.env.example`: safe template; never commit real secrets.

## Tests

```bash
pytest -q
```

Tests mock the external API and verify transformation, validation and output behavior.

## Suggested GitHub improvements

- Add a screenshot of a successful run.
- Add an Airflow UI screenshot.
- Add a small dashboard (Power BI / Streamlit) as a next iteration.
