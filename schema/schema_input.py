from sqlglot import exp, parse
from sqlglot.errors import ParseError


MAX_SCHEMA_FILE_SIZE = 2 * 1024 * 1024


def decode_schema_file(file_name: str, file_bytes: bytes) -> str:
    """Validate and decode an uploaded PostgreSQL schema file."""
    if not file_name.lower().endswith(".sql"):
        raise ValueError("Only .sql schema files are accepted.")
    if not file_bytes:
        raise ValueError("The uploaded schema file is empty.")
    if len(file_bytes) > MAX_SCHEMA_FILE_SIZE:
        raise ValueError("The schema file must be 2 MB or smaller.")

    try:
        schema = file_bytes.decode("utf-8-sig").strip()
    except UnicodeDecodeError as exc:
        raise ValueError("The schema file must use UTF-8 text encoding.") from exc

    validate_schema_text(schema)
    return schema


def validate_schema_text(schema: str) -> None:
    """Require PostgreSQL DDL containing at least one table or view definition."""
    if not schema or not schema.strip():
        raise ValueError("The database schema is empty.")

    try:
        statements = [statement for statement in parse(schema, read="postgres") if statement]
    except (ParseError, ValueError) as exc:
        raise ValueError("The schema is not valid PostgreSQL SQL.") from exc

    schema_objects = [
        statement
        for statement in statements
        if isinstance(statement, exp.Create)
        and str(statement.args.get("kind", "")).upper() in {"TABLE", "VIEW"}
    ]
    if not schema_objects:
        raise ValueError(
            "The schema must contain at least one CREATE TABLE or CREATE VIEW statement."
        )
