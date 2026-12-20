
import mysql.connector
import os

from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from project root
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def get_db_connection():

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "portfolio_db"),
        port=int(os.getenv("DB_PORT", "3306"))
    )

    return connection
