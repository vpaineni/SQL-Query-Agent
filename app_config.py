import os

import streamlit as st
from dotenv import load_dotenv


load_dotenv()


def get_setting(
    name: str,
    default: str | None = None,
    *,
    required: bool = False,
) -> str | None:
    """Read a setting from Streamlit secrets, then the environment."""
    try:
        value = st.secrets[name]
    except (FileNotFoundError, KeyError):
        value = None

    if value is None or (isinstance(value, str) and not value.strip()):
        value = os.getenv(name, default)

    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            raise RuntimeError(
                f"{name} is not set in Streamlit secrets or environment variables."
            )
        return default

    return str(value)
