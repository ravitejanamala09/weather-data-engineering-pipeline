import pandas as pd

REQUIRED_COLUMNS = [
    "city", "country", "latitude", "longitude", "observed_at",
    "temperature_c", "apparent_temperature_c", "relative_humidity_pct",
    "precipitation_mm", "wind_speed_kmh", "wind_direction_deg", "is_day"
]

def transform_records(records):
    rows = []
    for record in records:
        current = record["payload"]["current"]
        rows.append({
            "city": record["city"],
            "country": record.get("country", ""),
            "latitude": record["latitude"],
            "longitude": record["longitude"],
            "observed_at": current["time"],
            "temperature_c": current.get("temperature_2m"),
            "apparent_temperature_c": current.get("apparent_temperature"),
            "relative_humidity_pct": current.get("relative_humidity_2m"),
            "precipitation_mm": current.get("precipitation"),
            "wind_speed_kmh": current.get("wind_speed_10m"),
            "wind_direction_deg": current.get("wind_direction_10m"),
            "is_day": current.get("is_day")
        })
    frame = pd.DataFrame(rows, columns=REQUIRED_COLUMNS)
    if frame.empty:
        raise ValueError("No records to transform")
    frame["observed_at"] = pd.to_datetime(frame["observed_at"], utc=True, errors="coerce")
    numeric = [
        "latitude", "longitude", "temperature_c", "apparent_temperature_c",
        "relative_humidity_pct", "precipitation_mm", "wind_speed_kmh",
        "wind_direction_deg"
    ]
    for column in numeric:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame["is_day"] = pd.to_numeric(frame["is_day"], errors="coerce").astype("Int64")
    frame = frame.dropna(subset=["city", "observed_at", "temperature_c"])
    frame = frame.drop_duplicates(subset=["city", "observed_at"])
    if frame["relative_humidity_pct"].dropna().between(0, 100).eq(False).any():
        raise ValueError("Relative humidity must be between 0 and 100")
    if frame["wind_speed_kmh"].dropna().lt(0).any():
        raise ValueError("Wind speed cannot be negative")
    return frame.reset_index(drop=True)

def save_processed(frame, path="data/processed/weather.csv"):
    from pathlib import Path
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    return output
