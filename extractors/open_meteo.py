import requests
from datetime import datetime, timezone
from typing import List
from .base import BaseExtractor, WeatherRecord

BASE_URL = "https://api.open-meteo.com/v1/forecast"


class OpenMeteoExtractor(BaseExtractor):
    def extract(self, lat: float, lon: float, location_name: str) -> List[WeatherRecord]:
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
            "timezone": "auto",
        }
        resp = requests.get(BASE_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        current = data.get("current", {})
        raw_time = current.get("time", datetime.now(timezone.utc).isoformat())
        try:
            observed_at = datetime.fromisoformat(raw_time)
        except ValueError:
            observed_at = datetime.now(timezone.utc)

        return [WeatherRecord(
            source="open_meteo",
            location_name=location_name,
            latitude=lat,
            longitude=lon,
            observed_at=observed_at,
            temperature_c=float(current.get("temperature_2m", 0.0)),
            humidity_pct=int(current.get("relative_humidity_2m", 0)),
            wind_speed_kmh=float(current.get("wind_speed_10m", 0.0)),
            precipitation_mm=float(current.get("precipitation", 0.0)),
            weather_condition="",
            raw_payload=data,
        )]
