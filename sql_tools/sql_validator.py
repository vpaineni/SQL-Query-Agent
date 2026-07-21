from enum import Enum

from sqlglot import exp, parse
from sqlglot.errors import ParseError


class QueryKind(str, Enum):
    READ = "read"
    WRITE = "write"
    INVALID = "invalid"


WRITE_NODE_TYPES = (
    exp.Alter,
    exp.Command,
    exp.Create,
    exp.Delete,
    exp.Drop,
    exp.Insert,
    exp.Into,
    exp.Merge,
    exp.Update,
)


def classify_sql(query: str) -> QueryKind:
    """Classify one PostgreSQL statement by parsing its syntax tree."""
    if not query or not query.strip():
        return QueryKind.INVALID

    try:
        statements = parse(query, read="postgres")
    except (ParseError, ValueError):
        return QueryKind.INVALID

    if len(statements) != 1 or statements[0] is None:
        return QueryKind.INVALID

    statement = statements[0]
    if not isinstance(statement, exp.Query):
        return QueryKind.WRITE

    if any(statement.find(node_type) for node_type in WRITE_NODE_TYPES):
        return QueryKind.WRITE

    # SELECT ... FOR UPDATE/SHARE acquires row locks and is not read-only.
    if statement.args.get("locks"):
        return QueryKind.WRITE

    return QueryKind.READ


def is_read_only_sql(query: str) -> bool:
    """Return whether query is eligible for execution by this application."""
    return classify_sql(query) is QueryKind.READ
def format_sql(query: str) -> str:
    """Return readable PostgreSQL formatting without changing invalid SQL."""
    try:
        statements = parse(query, read="postgres")
        if len(statements) != 1 or statements[0] is None:
            return query.strip()
        formatted = statements[0].sql(
            dialect="postgres", pretty=True, max_text_width=20
        )
        return "\n".join(
            (" " * ((len(line) - len(line.lstrip(" "))) * 2)) + line.lstrip(" ")
            for line in formatted.splitlines()
        )
    except (ParseError, ValueError):
        return query.strip()
