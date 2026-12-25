import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[3] / ".env")


def save_report(question, content):
    with psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"), port=5432, dbname="querypilot",
        user="postgres", password=os.environ["POSTGRES_PASSWORD"],
    ) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS reports "
            "(id SERIAL PRIMARY KEY, question TEXT, content TEXT)"
        )
        row = conn.execute(
            "INSERT INTO reports (question, content) VALUES (%s, %s) RETURNING id",
            (question, content),
        ).fetchone()
        return row[0]