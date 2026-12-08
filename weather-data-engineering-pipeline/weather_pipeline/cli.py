import argparse
import os
from pathlib import Path
from .config import load_cities, database_url
from .extract import extract_all, save_raw
from .transform import transform_records, save_processed

def run_pipeline(load_postgres=False, archive_s3=False, output_csv=None):
    cities = load_cities()
    timeout = int(os.getenv("API_TIMEOUT_SECONDS", "20"))
    records, errors = extract_all(cities, timeout=timeout)
    raw_path = save_raw(records)
    frame = transform_records(records)
    csv_path = save_processed(frame, output_csv or "data/processed/weather.csv")
    print(f"Extracted {len(records)} city records; transformed {len(frame)} rows.")
    print(f"Raw JSON: {raw_path}")
    print(f"Processed CSV: {csv_path}")
    if errors:
        print(f"Warnings: {errors}")
    if archive_s3:
        from .archive import upload_raw_to_s3
        print(f"Archived: {upload_raw_to_s3(raw_path)}")
    if load_postgres:
        from .load import load_to_postgres
        print(f"Loaded {load_to_postgres(frame, database_url())} rows into PostgreSQL.")
    return frame

def main():
    parser = argparse.ArgumentParser(description="Run the weather ETL pipeline")
    parser.add_argument("--load-postgres", action="store_true", help="Load transformed rows into PostgreSQL")
    parser.add_argument("--archive-s3", action="store_true", help="Upload raw JSON to S3")
    parser.add_argument("--output-csv", help="Processed CSV output path")
    args = parser.parse_args()
    run_pipeline(args.load_postgres, args.archive_s3, args.output_csv)

if __name__ == "__main__":
    main()
