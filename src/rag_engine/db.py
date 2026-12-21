import os

import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection() -> psycopg.Connection:
    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname="rag_db",
        user="rag_user",
        password=os.environ["POSTGRES_PASSWORD"],
    )
