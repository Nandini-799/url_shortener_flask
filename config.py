import os
from dotenv import load_dotenv

# Load variables from .env into the environment
load_dotenv()

MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
MYSQL_USER = os.environ.get("MYSQL_USER", "root")
MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
MYSQL_DB = os.environ.get("MYSQL_DB", "url_shortener")

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

# Base URL used when building short links (works for both local + deployed)
BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:5000")
