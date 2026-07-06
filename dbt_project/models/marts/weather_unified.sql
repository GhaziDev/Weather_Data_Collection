WITH base AS (
    SELECT * FROM {{ ref('stg_weather_raw') }}
),

-- Keep only the most recent load per source/location/hour to avoid duplicates
deduped AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY source, location_name, DATE_TRUNC('hour', observed_at)
            ORDER BY loaded_at DESC
        ) AS rn
    FROM base
),

latest AS (
    SELECT * FROM deduped WHERE rn = 1
)

SELECT
    location_name,
    latitude,
    longitude,
    DATE_TRUNC('hour', observed_at)                         AS hour_bucket,
    ROUND(AVG(temperature_c), 2)                            AS avg_temperature_c,
    ROUND(AVG(humidity_pct), 0)::INTEGER                    AS avg_humidity_pct,
    ROUND(AVG(wind_speed_kmh), 2)                           AS avg_wind_speed_kmh,
    ROUND(SUM(precipitation_mm), 2)                         AS total_precipitation_mm,
    COUNT(DISTINCT source)                                   AS source_count,
    LISTAGG(source, ', ') WITHIN GROUP (ORDER BY source)    AS sources,
    CURRENT_TIMESTAMP                                        AS transformed_at
FROM latest
GROUP BY 1, 2, 3, 4
