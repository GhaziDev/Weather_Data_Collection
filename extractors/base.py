from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import List


@dataclass
class WeatherRecord:
    source: str
    location_name: str
    latitude: float
    longitude: float
    observed_at: datetime
    temperature_c: float
    humidity_pct: int
    wind_speed_kmh: float
    precipitation_mm: float
    weather_condition: str
    raw_payload: dict = field(default_factory=dict)


class BaseExtractor(ABC):
    @abstractmethod
    def extract(self, lat: float, lon: float, location_name: str) -> List[WeatherRecord]:
        pass
