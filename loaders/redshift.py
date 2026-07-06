import json
import logging
from typing import List

import psycopg2

import config
from extractors.base import WeatherRecord

log = logging.getLogger(__name__)

_DDL = """
CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.weather_raw (
    id                BIGINT IDENTITY(1,1),
    source            VARCHAR(50)    NOT NULL,
    location_name     VARCHAR(100)   NOT NULL,
    latitude          DECIMAL(9,6),
    longitude         DECIMAL(9,6),
    observed_at       TIMESTAMP      NOT NULL,
    temperature_c     DECIMAL(6,2),
    humidity_pct      INTEGER,
    wind_speed_kmh    DECIMAL(8,2),
    precipitation_mm  DECIMAL(8,2),
    weather_condition VARCHAR(200),
    raw_payload       SUPER,
    loaded_at         TIMESTAMP DEFAULT GETDATE()
);
"""

_INSERT = """
INSERT INTO raw.weather_raw (
    source, location_name, latitude, longitude,
    observed_at, temperature_c, humidity_pct,
    wind_speed_kmh, precipitation_mm, weather_condition, raw_payload
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, JSON_PARSE(%s))
"""


def _connect():
    return psycopg2.connect(
        host=config.REDSHIFT_HOST,
        port=config.REDSHIFT_PORT,
        dbname=config.REDSHIFT_DBNAME,
        user=config.REDSHIFT_USER,
        password=config.REDSHIFT_PASSWORD,
    )


def load_records(records: List[WeatherRecord]) -> None:
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(_DDL)
            for r in records:
                cur.execute(_INSERT, (
                    r.source,
                    r.location_name,
                    r.latitude,
                    r.longitude,
                    r.observed_at,
                    r.temperature_c,
                    r.humidity_pct,
                    r.wind_speed_kmh,
                    r.precipitation_mm,
                    r.weather_condition,
                    json.dumps(r.raw_payload),
                ))
        conn.commit()
        log.info("Loaded %d records into raw.weather_raw", len(records))
    finally:
        conn.close()
