import requests
from datetime import datetime, timezone
from typing import List
from .base import BaseExtractor, WeatherRecord

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


class OpenWeatherMapExtractor(BaseExtractor):
    def __init__(self, api_key: str):
        self.api_key = api_key

    def extract(self, lat: float, lon: float, location_name: str) -> List[WeatherRecord]:
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.api_key,
            "units": "metric",
        }
        resp = requests.get(BASE_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        main = data.get("main", {})
        wind = data.get("wind", {})
        rain = data.get("rain", {})
        condition = data.get("weather", [{}])[0].get("description", "")
        ts = data.get("dt")
        observed_at = datetime.fromtimestamp(ts, tz=timezone.utc) if ts else datetime.now(timezone.utc)

        return [WeatherRecord(
            source="openweathermap",
            location_name=location_name,
            latitude=lat,
            longitude=lon,
            observed_at=observed_at,
            temperature_c=float(main.get("temp", 0.0)),
            humidity_pct=int(main.get("humidity", 0)),
            wind_speed_kmh=float(wind.get("speed", 0.0)) * 3.6,  # m/s → km/h
            precipitation_mm=float(rain.get("1h", 0.0)),
            weather_condition=condition,
            raw_payload=data,
        )]
