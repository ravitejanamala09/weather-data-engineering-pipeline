import pytest
from weather_pipeline.transform import transform_records

@pytest.fixture
def sample_records():
    return [{
        "city": "Kakinada", "country": "India",
        "latitude": 16.9891, "longitude": 82.2475,
        "payload": {"current": {
            "time": "2026-12-08T04:00",
            "temperature_2m": 29.5,
            "relative_humidity_2m": 72,
            "apparent_temperature": 33.1,
            "is_day": 1,
            "precipitation": 0.0,
            "wind_speed_10m": 12.4,
            "wind_direction_10m": 180
        }}
    }]

def test_transform_maps_weather_fields(sample_records):
    frame = transform_records(sample_records)
    assert len(frame) == 1
    row = frame.iloc[0]
    assert row["city"] == "Kakinada"
    assert row["temperature_c"] == 29.5
    assert row["relative_humidity_pct"] == 72
    assert str(row["observed_at"].tz) == "UTC"

def test_transform_deduplicates_city_and_timestamp(sample_records):
    frame = transform_records(sample_records + sample_records)
    assert len(frame) == 1

def test_transform_rejects_invalid_humidity(sample_records):
    sample_records[0]["payload"]["current"]["relative_humidity_2m"] = 150
    with pytest.raises(ValueError, match="humidity"):
        transform_records(sample_records)

def test_transform_empty_input_raises():
    with pytest.raises(ValueError, match="No records"):
        transform_records([])
