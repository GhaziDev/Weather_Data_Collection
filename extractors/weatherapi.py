import requests
from datetime import datetime
from typing import List
from .base import BaseExtractor, WeatherRecord

BASE_URL = "https://api.weatherapi.com/v1/current.json"


class WeatherAPIExtractor(BaseExtractor):
    def __init__(self, api_key: str):
        self.api_key = api_key

    def extract(self, lat: float, lon: float, location_name: str) -> List[WeatherRecord]:
        params = {
            "key": self.api_key,
            "q": f"{lat},{lon}",
            "aqi": "no",
        }
        resp = requests.get(BASE_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        current = data.get("current", {})
        condition = current.get("condition", {}).get("text", "")
        raw_time = current.get("last_updated", datetime.now().isoformat())
        try:
            observed_at = datetime.strptime(raw_time, "%Y-%m-%d %H:%M")
        except ValueError:
            observed_at = datetime.now()

        return [WeatherRecord(
            source="weatherapi",
            location_name=location_name,
            latitude=lat,
            longitude=lon,
            observed_at=observed_at,
            temperature_c=float(current.get("temp_c", 0.0)),
            humidity_pct=int(current.get("humidity", 0)),
            wind_speed_kmh=float(current.get("wind_kph", 0.0)),
            precipitation_mm=float(current.get("precip_mm", 0.0)),
            weather_condition=condition,
            raw_payload=data,
        )]
