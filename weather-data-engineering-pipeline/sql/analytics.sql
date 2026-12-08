-- Latest observation per city
SELECT DISTINCT ON (city)
       city, temperature_c, relative_humidity_pct, precipitation_mm,
       wind_speed_kmh, observed_at
FROM weather_observations
ORDER BY city, observed_at DESC;

-- Average temperature by city
SELECT city, ROUND(AVG(temperature_c)::numeric, 2) AS avg_temperature_c
FROM weather_observations
GROUP BY city
ORDER BY avg_temperature_c DESC;

-- Humidity and wind overview
SELECT city,
       ROUND(AVG(relative_humidity_pct)::numeric, 1) AS avg_humidity_pct,
       ROUND(AVG(wind_speed_kmh)::numeric, 1) AS avg_wind_speed_kmh
FROM weather_observations
GROUP BY city
ORDER BY city;

-- Daily temperature trend
SELECT city, DATE(observed_at) AS observation_date,
       ROUND(AVG(temperature_c)::numeric, 2) AS avg_temperature_c
FROM weather_observations
GROUP BY city, DATE(observed_at)
ORDER BY observation_date, city;
