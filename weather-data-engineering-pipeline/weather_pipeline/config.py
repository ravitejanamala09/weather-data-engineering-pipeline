import json
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

def load_cities(path=None):
    config_path = Path(path) if path else PROJECT_ROOT / "config" / "cities.json"
    with config_path.open(encoding="utf-8") as handle:
        cities = json.load(handle)
    if not isinstance(cities, list) or not cities:
        raise ValueError("City configuration must be a non-empty JSON list")
    for city in cities:
        for key in ("city", "latitude", "longitude"):
            if key not in city:
                raise ValueError(f"City entry missing required field: {key}")
        if not (-90 <= float(city["latitude"]) <= 90):
            raise ValueError(f"Invalid latitude for {city['city']}")
        if not (-180 <= float(city["longitude"]) <= 180):
            raise ValueError(f"Invalid longitude for {city['city']}")
    return cities

def database_url():
    return (
        f"postgresql+psycopg2://{os.getenv('POSTGRES_USER', 'postgres')}:"
        f"{os.getenv('POSTGRES_PASSWORD', '')}@"
        f"{os.getenv('POSTGRES_HOST', 'localhost')}:"
        f"{os.getenv('POSTGRES_PORT', '5432')}/"
        f"{os.getenv('POSTGRES_DB', 'weather_db')}"
    )
