import io
import logging
from datetime import datetime, timezone

import boto3
import pandas as pd
import psycopg2
import pyarrow as pa
import pyarrow.parquet as pq

import config

log = logging.getLogger(__name__)

_QUERY = """
SELECT
    location_name,
    latitude,
    longitude,
    hour_bucket,
    avg_temperature_c,
    avg_humidity_pct,
    avg_wind_speed_kmh,
    total_precipitation_mm,
    source_count,
    sources,
    transformed_at
FROM analytics.weather_unified
ORDER BY hour_bucket DESC, location_name
"""


def export_to_s3() -> None:
    conn = psycopg2.connect(
        host=config.REDSHIFT_HOST,
        port=config.REDSHIFT_PORT,
        dbname=config.REDSHIFT_DBNAME,
        user=config.REDSHIFT_USER,
        password=config.REDSHIFT_PASSWORD,
    )
    try:
        df = pd.read_sql(_QUERY, conn)
    finally:
        conn.close()

    if df.empty:
        log.warning("No transformed data found — nothing exported to S3")
        return

    table = pa.Table.from_pandas(df, preserve_index=False)
    buf = io.BytesIO()
    pq.write_table(table, buf, compression="snappy")
    buf.seek(0)

    now = datetime.now(timezone.utc)
    s3_key = (
        f"{config.S3_PREFIX}"
        f"{now.strftime('%Y/%m/%d')}/"
        f"weather_unified_{now.strftime('%H%M%S')}.parquet"
    )

    s3 = boto3.client(
        "s3",
        region_name=config.AWS_REGION,
        aws_access_key_id=config.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY,
    )
    s3.put_object(Bucket=config.S3_BUCKET, Key=s3_key, Body=buf.getvalue())
    log.info("Exported %d rows → s3://%s/%s", len(df), config.S3_BUCKET, s3_key)
