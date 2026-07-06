import os
from dotenv import load_dotenv

load_dotenv()

# --- Weather API credentials ---
OPENWEATHERMAP_API_KEY = os.getenv("OPENWEATHERMAP_API_KEY")
WEATHERAPI_KEY = os.getenv("WEATHERAPI_KEY")

# --- Locations to collect weather for ---
LOCATIONS = [
    {"name": "Auckland", "lat": -36.8485, "lon": 174.7633},
    {"name": "Sydney",   "lat": -33.8688, "lon": 151.2093},
    {"name": "London",   "lat":  51.5074, "lon":  -0.1278},
]

# --- AWS Redshift ---
REDSHIFT_HOST     = os.getenv("REDSHIFT_HOST")
REDSHIFT_PORT     = int(os.getenv("REDSHIFT_PORT", "5439"))
REDSHIFT_DBNAME   = os.getenv("REDSHIFT_DBNAME")
REDSHIFT_USER     = os.getenv("REDSHIFT_USER")
REDSHIFT_PASSWORD = os.getenv("REDSHIFT_PASSWORD")

# --- AWS S3 ---
S3_BUCKET            = os.getenv("S3_BUCKET")
S3_PREFIX            = os.getenv("S3_PREFIX", "weather/")
AWS_ACCESS_KEY_ID    = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION           = os.getenv("AWS_REGION", "us-east-1")

# --- dbt ---
DBT_PROJECT_DIR  = os.path.join(os.path.dirname(__file__), "dbt_project")
DBT_PROFILES_DIR = os.path.join(os.path.dirname(__file__), "dbt_project")
