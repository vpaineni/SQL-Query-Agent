import streamlit as st

from schema.schema_loader import get_schema_metadata
from schema.schema_models import SchemaMetadata, parse_schema_ddl


@st.cache_data(show_spinner=False)
def load_sample_metadata() -> SchemaMetadata:
    return get_schema_metadata()


@st.cache_data(show_spinner=False)
def parse_custom_metadata(schema_sql: str) -> SchemaMetadata:
    return parse_schema_ddl(schema_sql)


def initialize_session_state() -> None:
    defaults = {
        "sql_query": None,
        "query_kind": "invalid",
        "explanation": None,
        "result_df": None,
        "show_schema_input": False,
        "schema_source": "sample",
        "uploaded_schema": None,
        "active_schema_hash": None,
        "question_input": "",
        "history": [],
        "current_history_id": None,
        "schema_summaries": {},
        "suggested_questions": {},
        "history_page": 1,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    if "active_schema_choice" not in st.session_state:
        has_active_upload = bool(st.session_state.get("uploaded_schema")) and (
            st.session_state.get("schema_source") == "custom"
        )
        st.session_state["active_schema_choice"] = (
            "Uploaded Schema" if has_active_upload else "Sample Schema"
        )


def reset_query_state() -> None:
    st.session_state["sql_query"] = None
    st.session_state["query_kind"] = "invalid"
    st.session_state["explanation"] = None
    st.session_state["result_df"] = None
    st.session_state["current_history_id"] = None


def get_active_schema_metadata() -> SchemaMetadata:
    if (
        st.session_state.get("active_schema_choice") == "Uploaded Schema"
        and st.session_state.get("uploaded_schema")
    ):
        st.session_state["schema_source"] = "custom"
        return parse_custom_metadata(st.session_state["uploaded_schema"])
    st.session_state["schema_source"] = "sample"
    return load_sample_metadata()


def set_practice_question(question: str) -> None:
    st.session_state["question_input"] = question
    st.session_state["active_schema_choice"] = "Sample Schema"
    st.session_state["schema_source"] = "sample"
    reset_query_state()


def reuse_history_entry(entry: dict) -> None:
    st.session_state["question_input"] = entry["question"]
    if entry["schema_source"] == "custom" and entry.get("custom_schema"):
        st.session_state["uploaded_schema"] = entry["custom_schema"]
        st.session_state["active_schema_choice"] = "Uploaded Schema"
        st.session_state["schema_source"] = "custom"
    else:
        st.session_state["active_schema_choice"] = "Sample Schema"
        st.session_state["schema_source"] = "sample"
    reset_query_state()
