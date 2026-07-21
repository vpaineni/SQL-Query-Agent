from collections import defaultdict

from database_conn import get_database_connection
from .schema_models import (
    ColumnMetadata,
    RelationshipMetadata,
    SchemaMetadata,
    TableMetadata,
)


def _build_table_ddl(table: TableMetadata, relationships: list[RelationshipMetadata]) -> str:
    definitions = []
    for column in table.columns:
        definition = f'    "{column.name}" {column.data_type}'
        if column.default:
            definition += f" DEFAULT {column.default}"
        if not column.nullable:
            definition += " NOT NULL"
        if "PRIMARY KEY" in column.constraints:
            definition += " PRIMARY KEY"
        if "UNIQUE" in column.constraints:
            definition += " UNIQUE"
        definitions.append(definition)
    definitions.extend(f"    {constraint}" for constraint in table.constraints)
    for relationship in relationships:
        definitions.append(
            "    FOREIGN KEY ("
            + ", ".join(f'"{name}"' for name in relationship.source_columns)
            + f") REFERENCES {relationship.target_table} ("
            + ", ".join(f'"{name}"' for name in relationship.target_columns)
            + ")"
        )
    return (
        f"CREATE {table.kind} {table.qualified_name} (\n"
        + ",\n".join(definitions)
        + "\n);"
    )


def get_schema_metadata() -> SchemaMetadata:
    """Load structured metadata from the configured PostgreSQL database."""
    columns_query = """
        SELECT
            c.table_schema,
            c.table_name,
            t.table_type,
            c.column_name,
            c.data_type,
            c.udt_name,
            c.is_nullable,
            c.column_default
        FROM information_schema.columns AS c
        JOIN information_schema.tables AS t
          ON c.table_schema = t.table_schema
         AND c.table_name = t.table_name
        WHERE c.table_schema NOT IN ('pg_catalog', 'information_schema')
        ORDER BY c.table_schema, c.table_name, c.ordinal_position
    """
    constraints_query = """
        SELECT
            tc.table_schema,
            tc.table_name,
            tc.constraint_name,
            tc.constraint_type,
            kcu.column_name,
            kcu.ordinal_position,
            ccu.table_schema AS referenced_schema,
            ccu.table_name AS referenced_table,
            ccu.column_name AS referenced_column,
            cc.check_clause
        FROM information_schema.table_constraints AS tc
        LEFT JOIN information_schema.key_column_usage AS kcu
          ON tc.constraint_name = kcu.constraint_name
         AND tc.constraint_schema = kcu.constraint_schema
        LEFT JOIN information_schema.constraint_column_usage AS ccu
          ON tc.constraint_name = ccu.constraint_name
         AND tc.constraint_schema = ccu.constraint_schema
        LEFT JOIN information_schema.check_constraints AS cc
          ON tc.constraint_name = cc.constraint_name
         AND tc.constraint_schema = cc.constraint_schema
        WHERE tc.table_schema NOT IN ('pg_catalog', 'information_schema')
        ORDER BY tc.table_schema, tc.table_name, tc.constraint_name, kcu.ordinal_position
    """
    views_query = """
        SELECT table_schema, table_name, view_definition
        FROM information_schema.views
        WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
    """

    with get_database_connection() as conn:
        conn.set_session(readonly=True)
        with conn.cursor() as cursor:
            cursor.execute(columns_query)
            column_rows = cursor.fetchall()
            cursor.execute(constraints_query)
            constraint_rows = cursor.fetchall()
            cursor.execute(views_query)
            view_rows = cursor.fetchall()

    tables: dict[str, TableMetadata] = {}
    for schema, table, table_type, column, data_type, udt_name, nullable, default in column_rows:
        qualified_name = f"{schema}.{table}"
        table_metadata = tables.setdefault(
            qualified_name,
            TableMetadata(
                schema=schema,
                name=table,
                kind="VIEW" if table_type == "VIEW" else "TABLE",
            ),
        )
        display_type = udt_name if data_type == "USER-DEFINED" else data_type
        table_metadata.columns.append(
            ColumnMetadata(
                name=column,
                data_type=display_type,
                nullable=nullable == "YES",
                default=default,
            )
        )

    grouped_constraints = defaultdict(list)
    for row in constraint_rows:
        grouped_constraints[(row[0], row[1], row[2], row[3])].append(row)

    relationships = []
    for (schema, table_name, constraint_name, constraint_type), rows in grouped_constraints.items():
        table = tables.get(f"{schema}.{table_name}")
        if not table:
            continue
        columns = [row[4] for row in rows if row[4]]
        if constraint_type in {"PRIMARY KEY", "UNIQUE"}:
            if len(columns) == 1:
                column = next((item for item in table.columns if item.name == columns[0]), None)
                if column and constraint_type not in column.constraints:
                    column.constraints.append(constraint_type)
                    if constraint_type == "PRIMARY KEY":
                        column.nullable = False
            elif columns:
                table.constraints.append(
                    f"{constraint_type} ({', '.join(columns)})"
                )
        elif constraint_type == "CHECK":
            check_clause = next((row[9] for row in rows if row[9]), None)
            if check_clause:
                table.constraints.append(f"CHECK ({check_clause})")
        elif constraint_type == "FOREIGN KEY" and columns:
            target_schema = next((row[6] for row in rows if row[6]), "public")
            target_table = next((row[7] for row in rows if row[7]), "")
            target_columns = list(dict.fromkeys(row[8] for row in rows if row[8]))
            relationships.append(
                RelationshipMetadata(
                    source_table=table.qualified_name,
                    source_columns=list(dict.fromkeys(columns)),
                    target_table=f"{target_schema}.{target_table}",
                    target_columns=target_columns,
                    name=constraint_name,
                )
            )

    metadata = SchemaMetadata(
        tables=sorted(tables.values(), key=lambda item: item.qualified_name),
        relationships=relationships,
        source="sample",
    )
    view_definitions = {
        f"{schema}.{table}": definition
        for schema, table, definition in view_rows
        if definition
    }
    for table in metadata.tables:
        if table.kind == "VIEW" and table.qualified_name in view_definitions:
            table.ddl = (
                f"CREATE VIEW {table.qualified_name} AS\n"
                f"{view_definitions[table.qualified_name].rstrip(';')};"
            )
        else:
            table.ddl = _build_table_ddl(
                table,
                [item for item in relationships if item.source_table == table.qualified_name],
            )
    return metadata
