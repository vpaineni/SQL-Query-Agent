import pandas as pd
import psycopg2

from database_conn import get_database_connection
from .sql_validator import is_read_only_sql


def execute_query(sql_query: str) -> pd.DataFrame:
    """Execute one query in a read-only PostgreSQL transaction."""
    if not is_read_only_sql(sql_query):
        raise ValueError("Only read-only SQL queries can be executed.")

    try:
        with get_database_connection() as conn:
            conn.set_session(readonly=True)
            with conn.cursor() as cursor:
                cursor.execute("SET LOCAL statement_timeout = '15s'")
                cursor.execute(sql_query)

                if cursor.description is None:
                    raise RuntimeError("The query did not return a result set.")

                columns = [description.name for description in cursor.description]
                return pd.DataFrame(cursor.fetchall(), columns=columns)
    except (psycopg2.Error, ConnectionError) as exc:
        raise RuntimeError("PostgreSQL query execution failed.") from exc
