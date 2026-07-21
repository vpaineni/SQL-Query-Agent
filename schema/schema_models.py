from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha256

from sqlglot import exp, parse
from sqlglot.errors import ParseError


@dataclass
class ColumnMetadata:
    name: str
    data_type: str
    nullable: bool = True
    default: str | None = None
    constraints: list[str] = field(default_factory=list)


@dataclass
class RelationshipMetadata:
    source_table: str
    source_columns: list[str]
    target_table: str
    target_columns: list[str]
    name: str = ""


@dataclass
class TableMetadata:
    schema: str
    name: str
    kind: str = "TABLE"
    columns: list[ColumnMetadata] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)
    ddl: str = ""

    @property
    def qualified_name(self) -> str:
        return f"{self.schema}.{self.name}" if self.schema else self.name


@dataclass
class SchemaMetadata:
    tables: list[TableMetadata] = field(default_factory=list)
    relationships: list[RelationshipMetadata] = field(default_factory=list)
    raw_ddl: str = ""
    source: str = "sample"

    @property
    def fingerprint(self) -> str:
        return sha256(self.to_llm_text().encode("utf-8")).hexdigest()

    def get_table(self, qualified_name: str) -> TableMetadata | None:
        return next(
            (table for table in self.tables if table.qualified_name == qualified_name),
            None,
        )

    def to_llm_text(self) -> str:
        parts = []
        relationships_by_table: dict[str, list[RelationshipMetadata]] = {}
        for relationship in self.relationships:
            relationships_by_table.setdefault(relationship.source_table, []).append(
                relationship
            )

        for table in self.tables:
            definitions = []
            for column in table.columns:
                definition = f"{column.name} {column.data_type}"
                if column.constraints:
                    definition += " " + " ".join(column.constraints)
                if not column.nullable and "NOT NULL" not in column.constraints:
                    definition += " NOT NULL"
                if column.default:
                    definition += f" DEFAULT {column.default}"
                definitions.append(definition)
            definitions.extend(table.constraints)
            for relationship in relationships_by_table.get(table.qualified_name, []):
                definitions.append(
                    f"FOREIGN KEY ({', '.join(relationship.source_columns)}) "
                    f"REFERENCES {relationship.target_table}"
                    f"({', '.join(relationship.target_columns)})"
                )
            parts.append(
                f"{table.kind.title()} {table.qualified_name}: "
                + ", ".join(definitions)
            )
        return "\n".join(parts)

    def to_ddl(self) -> str:
        if self.raw_ddl:
            return self.raw_ddl
        return "\n\n".join(table.ddl for table in self.tables if table.ddl)


def _table_identity(table: exp.Table) -> tuple[str, str]:
    schema = table.db or "public"
    return str(schema), table.name


def parse_schema_ddl(schema_sql: str) -> SchemaMetadata:
    """Parse PostgreSQL CREATE TABLE/VIEW statements into shared metadata."""
    try:
        statements = [statement for statement in parse(schema_sql, read="postgres") if statement]
    except (ParseError, ValueError) as exc:
        raise ValueError("The schema is not valid PostgreSQL SQL.") from exc

    metadata = SchemaMetadata(raw_ddl=schema_sql.strip(), source="custom")
    for statement in statements:
        if not isinstance(statement, exp.Create):
            continue
        kind = str(statement.args.get("kind", "")).upper()
        if kind not in {"TABLE", "VIEW"}:
            continue

        schema_expression = statement.this
        table_expression = (
            schema_expression.this
            if isinstance(schema_expression, exp.Schema)
            else schema_expression
        )
        if not isinstance(table_expression, exp.Table):
            continue
        schema_name, table_name = _table_identity(table_expression)
        table = TableMetadata(
            schema=schema_name,
            name=table_name,
            kind=kind,
            ddl=statement.sql(dialect="postgres", pretty=True),
        )

        expressions = (
            schema_expression.expressions
            if isinstance(schema_expression, exp.Schema)
            else []
        )
        for expression in expressions:
            if isinstance(expression, exp.ColumnDef):
                constraints = []
                nullable = True
                default = None
                for constraint in expression.constraints:
                    constraint_kind = constraint.kind
                    if isinstance(constraint_kind, exp.PrimaryKeyColumnConstraint):
                        constraints.append("PRIMARY KEY")
                        nullable = False
                    elif isinstance(constraint_kind, exp.NotNullColumnConstraint):
                        constraints.append("NOT NULL")
                        nullable = False
                    elif isinstance(constraint_kind, exp.UniqueColumnConstraint):
                        constraints.append("UNIQUE")
                    elif isinstance(constraint_kind, exp.DefaultColumnConstraint):
                        default = constraint_kind.this.sql(dialect="postgres")
                    elif isinstance(constraint_kind, exp.CheckColumnConstraint):
                        constraints.append(
                            f"CHECK ({constraint_kind.this.sql(dialect='postgres')})"
                        )
                    elif isinstance(constraint_kind, exp.Reference):
                        ref_schema = constraint_kind.this
                        if isinstance(ref_schema, exp.Schema):
                            ref_table = ref_schema.this
                            target_schema, target_name = _table_identity(ref_table)
                            target_columns = [item.name for item in ref_schema.expressions]
                            metadata.relationships.append(
                                RelationshipMetadata(
                                    source_table=table.qualified_name,
                                    source_columns=[expression.name],
                                    target_table=f"{target_schema}.{target_name}",
                                    target_columns=target_columns,
                                )
                            )
                table.columns.append(
                    ColumnMetadata(
                        name=expression.name,
                        data_type=expression.kind.sql(dialect="postgres"),
                        nullable=nullable,
                        default=default,
                        constraints=constraints,
                    )
                )
            elif isinstance(expression, exp.ForeignKey):
                reference = expression.args.get("reference")
                if reference and isinstance(reference.this, exp.Schema):
                    ref_schema = reference.this
                    ref_table = ref_schema.this
                    target_schema, target_name = _table_identity(ref_table)
                    metadata.relationships.append(
                        RelationshipMetadata(
                            source_table=table.qualified_name,
                            source_columns=[item.name for item in expression.expressions],
                            target_table=f"{target_schema}.{target_name}",
                            target_columns=[item.name for item in ref_schema.expressions],
                        )
                    )
            else:
                table.constraints.append(expression.sql(dialect="postgres"))
        metadata.tables.append(table)

    if not metadata.tables:
        raise ValueError("The schema must define at least one table or view.")
    return metadata
