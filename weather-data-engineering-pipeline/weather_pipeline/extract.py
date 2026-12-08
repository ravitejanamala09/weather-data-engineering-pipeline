from datetime import datetime, timezone
from pathlib import Path
import json
import requests

DEFAULT_URL = "https://api.open-meteo.com/v1/forecast"

def fetch_city_weather(city, session=None, base_url=None, timeout=20):
    client = session or requests.Session()
    url = base_url or DEFAULT_URL
    params = {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,wind_speed_10m,wind_direction_10m",
        "timezone": "UTC"
    }
    response = client.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    payload = response.json()
    if "current" not in payload or "time" not in payload["current"]:
        raise ValueError(f"API response missing current observation for {city['city']}")
    return {
        "city": city["city"],
        "country": city.get("country", ""),
        "latitude": float(city["latitude"]),
        "longitude": float(city["longitude"]),
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "source": "open-meteo",
        "payload": payload
    }

def extract_all(cities, session=None, base_url=None, timeout=20):
    results, errors = [], []
    for city in cities:
        try:
            results.append(fetch_city_weather(city, session, base_url, timeout))
        except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
            errors.append({"city": city.get("city", "unknown"), "error": str(exc)})
    if not results:
        raise RuntimeError(f"No weather records extracted. Errors: {errors}")
    return results, errors

def save_raw(records, directory="data/raw"):
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"weather_raw_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.json"
    path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    return path
