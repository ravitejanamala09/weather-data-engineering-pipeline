from sqlalchemy import create_engine, text

CREATE_TABLE = '''
CREATE TABLE IF NOT EXISTS weather_observations (
    city TEXT NOT NULL,
    country TEXT,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    observed_at TIMESTAMPTZ NOT NULL,
    temperature_c DOUBLE PRECISION,
    apparent_temperature_c DOUBLE PRECISION,
    relative_humidity_pct INTEGER,
    precipitation_mm DOUBLE PRECISION,
    wind_speed_kmh DOUBLE PRECISION,
    wind_direction_deg DOUBLE PRECISION,
    is_day SMALLINT,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (city, observed_at)
)
'''

UPSERT = text('''
INSERT INTO weather_observations (
 city, country, latitude, longitude, observed_at, temperature_c,
 apparent_temperature_c, relative_humidity_pct, precipitation_mm,
 wind_speed_kmh, wind_direction_deg, is_day
) VALUES (
 :city, :country, :latitude, :longitude, :observed_at, :temperature_c,
 :apparent_temperature_c, :relative_humidity_pct, :precipitation_mm,
 :wind_speed_kmh, :wind_direction_deg, :is_day
)
ON CONFLICT (city, observed_at) DO UPDATE SET
 country = EXCLUDED.country,
 latitude = EXCLUDED.latitude,
 longitude = EXCLUDED.longitude,
 temperature_c = EXCLUDED.temperature_c,
 apparent_temperature_c = EXCLUDED.apparent_temperature_c,
 relative_humidity_pct = EXCLUDED.relative_humidity_pct,
 precipitation_mm = EXCLUDED.precipitation_mm,
 wind_speed_kmh = EXCLUDED.wind_speed_kmh,
 wind_direction_deg = EXCLUDED.wind_direction_deg,
 is_day = EXCLUDED.is_day,
 loaded_at = NOW()
''')

def load_to_postgres(frame, connection_url):
    engine = create_engine(connection_url, pool_pre_ping=True)
    try:
        with engine.begin() as connection:
            connection.execute(text(CREATE_TABLE))
            rows = frame.where(frame.notna(), None).to_dict(orient="records")
            if rows:
                connection.execute(UPSERT, rows)
        return len(frame)
    finally:
        engine.dispose()
