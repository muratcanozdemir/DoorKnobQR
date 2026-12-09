"""Where check-ins are recorded: a CSV file, or PostgreSQL."""

import csv
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol
from urllib.parse import unquote, urlsplit

import pg8000.native

SCHEMA = """
CREATE TABLE IF NOT EXISTS checkins (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    scanned_at timestamptz NOT NULL DEFAULT now(),
    data       text NOT NULL
)
"""


class Store(Protocol):
    def save(self, data: str) -> None: ...


class CsvStore:
    def __init__(self, path: Path):
        self.path = path

    def save(self, data: str) -> None:
        with self.path.open("a", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow([datetime.now(UTC).isoformat(), data])


class PostgresStore:
    def __init__(self, url: str):
        parts = urlsplit(url)
        if parts.scheme not in ("postgresql", "postgres") or not parts.username:
            raise ValueError("DATABASE_URL must look like postgresql://user:password@host:port/db")
        self.options = {
            "user": unquote(parts.username),
            "password": unquote(parts.password or ""),
            "host": parts.hostname or "localhost",
            "port": parts.port or 5432,
            "database": unquote(parts.path.lstrip("/")) or None,
            "timeout": 3,
        }
        self._run(SCHEMA)

    def _run(self, sql: str, **params: str) -> None:
        # pg8000.native commits each statement on its own.
        connection = pg8000.native.Connection(**self.options)
        try:
            connection.run(sql, **params)
        finally:
            connection.close()

    def save(self, data: str) -> None:
        self._run("INSERT INTO checkins (data) VALUES (:data)", data=data)
