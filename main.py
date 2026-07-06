import logging
import subprocess
import sys
from typing import List

import config
from extractors.base import WeatherRecord
from extractors.open_meteo import OpenMeteoExtractor
from extractors.openweathermap import OpenWeatherMapExtractor
from extractors.weatherapi import WeatherAPIExtractor
from loaders.redshift import load_records
from exporters.s3 import export_to_s3

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)


def _build_extractors():
    extractors = [OpenMeteoExtractor()]
    if config.OPENWEATHERMAP_API_KEY:
        extractors.append(OpenWeatherMapExtractor(config.OPENWEATHERMAP_API_KEY))
    else:
        log.warning("OPENWEATHERMAP_API_KEY not set — skipping OpenWeatherMap")
    if config.WEATHERAPI_KEY:
        extractors.append(WeatherAPIExtractor(config.WEATHERAPI_KEY))
    else:
        log.warning("WEATHERAPI_KEY not set — skipping WeatherAPI")
    return extractors


def extract_all() -> List[WeatherRecord]:
    extractors = _build_extractors()
    records: List[WeatherRecord] = []
    for location in config.LOCATIONS:
        for extractor in extractors:
            name = type(extractor).__name__
            try:
                batch = extractor.extract(
                    lat=location["lat"],
                    lon=location["lon"],
                    location_name=location["name"],
                )
                log.info("%s → %s: %d record(s)", name, location["name"], len(batch))
                records.extend(batch)
            except Exception as exc:
                log.error("%s failed for %s: %s", name, location["name"], exc)
    return records


def run_dbt() -> None:
    result = subprocess.run(
        [
            "dbt", "run",
            "--project-dir", config.DBT_PROJECT_DIR,
            "--profiles-dir", config.DBT_PROFILES_DIR,
        ],
        capture_output=True,
        text=True,
    )
    if result.stdout:
        log.info("dbt stdout:\n%s", result.stdout.strip())
    if result.returncode != 0:
        log.error("dbt stderr:\n%s", result.stderr.strip())
        raise RuntimeError("dbt transformation failed")
    log.info("dbt run completed")


def main() -> None:
    log.info("=== Weather ETL — Start ===")

    # 1. Extract from all API sources
    records = extract_all()
    if not records:
        log.error("No records extracted — aborting")
        sys.exit(1)
    log.info("Total records extracted: %d", len(records))

    # 2. Load raw data into Redshift
    load_records(records)

    # 3. Transform inside Redshift via dbt
    run_dbt()

    # 4. Export transformed Parquet file to S3
    export_to_s3()

    log.info("=== Weather ETL — Complete ===")


if __name__ == "__main__":
    main()
