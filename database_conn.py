import psycopg2
from psycopg2.extensions import connection

from app_config import get_setting


def get_database_connection() -> connection:
    """Create and return a connection to the configured PostgreSQL database."""
    database_url = get_setting("DATABASE_URL", required=True)

    try:
        return psycopg2.connect(database_url, connect_timeout=10)
    except psycopg2.Error as exc:
        raise ConnectionError(
            "Unable to connect to the PostgreSQL database."
        ) from exc


def test_database_connection() -> bool:
    """Verify that PostgreSQL accepts a connection and a simple query."""
    with get_database_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
            return cursor.fetchone() == (1,)


if __name__ == "__main__":
    if test_database_connection():
        print("PostgreSQL connection successful.")
