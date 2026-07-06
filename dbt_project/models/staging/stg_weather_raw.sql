SELECT
    id,
    TRIM(source)                            AS source,
    TRIM(location_name)                     AS location_name,
    CAST(latitude        AS DECIMAL(9,6))   AS latitude,
    CAST(longitude       AS DECIMAL(9,6))   AS longitude,
    CONVERT_TIMEZONE('UTC', observed_at)    AS observed_at,
    CAST(temperature_c   AS DECIMAL(6,2))   AS temperature_c,
    CAST(humidity_pct    AS INTEGER)        AS humidity_pct,
    CAST(wind_speed_kmh  AS DECIMAL(8,2))   AS wind_speed_kmh,
    CAST(precipitation_mm AS DECIMAL(8,2))  AS precipitation_mm,
    TRIM(weather_condition)                 AS weather_condition,
    loaded_at
FROM {{ source('raw', 'weather_raw') }}
