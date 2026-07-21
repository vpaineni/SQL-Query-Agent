import streamlit as st

from .schema_input import decode_schema_file, validate_schema_text


def render_schema_input() -> str | None:
    """Accept, validate, and return an uploaded or pasted schema."""

    source = st.radio(
        "Provide your database schema",
        options=("Upload schema file", "Paste schema"),
        horizontal=True,
    )

    if source == "Upload schema file":
        uploaded_file = st.file_uploader(
            "Upload a PostgreSQL schema",
            type=["sql"],
            help="Only UTF-8 .sql schema files up to 2 MB are accepted.",
        )
        if uploaded_file is None:
            st.info("No schema uploaded. Using the sample database schema.")
            return None

        try:
            schema = decode_schema_file(uploaded_file.name, uploaded_file.getvalue())
        except ValueError as exc:
            st.error(str(exc))
            return None

        st.success(f"Using schema from {uploaded_file.name}.")
        return schema

    pasted_schema = st.text_area(
        "Paste your PostgreSQL schema",
        placeholder="CREATE TABLE customers (...);",
        height=220,
    )
    if not pasted_schema.strip():
        st.info("No schema pasted. Using the sample database schema.")
        return None

    try:
        validate_schema_text(pasted_schema)
    except ValueError as exc:
        st.error(str(exc))
        return None

    st.success("Using the pasted schema.")
    return pasted_schema.strip()
