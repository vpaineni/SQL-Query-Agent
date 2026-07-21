import streamlit as st
from html import escape


def render_page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="page-heading"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def render_badge(label: str, status: str = "") -> None:
    class_name = f"status-badge {status}".strip()
    st.markdown(
        f'<span class="{class_name}">{label}</span>', unsafe_allow_html=True
    )


def render_reference_card(
    title: str,
    body: str,
    href: str | None = None,
    borderless: bool = False,
) -> None:
    title_markup = escape(title)
    link_markup = ""
    if href:
        title_markup = (
            f'<a href="{escape(href, quote=True)}" target="_blank" '
            f'rel="noopener noreferrer">{title_markup}</a>'
        )
        link_markup = (
            f'<a class="reference-link" href="{escape(href, quote=True)}" '
            f'target="_blank" rel="noopener noreferrer">Read tutorial →</a>'
        )
    card_class = "reference-card borderless" if borderless else "reference-card"
    st.markdown(
        f'<div class="{card_class}"><h3>{title_markup}</h3>'
        f'<p>{escape(body)}</p>{link_markup}</div>',
        unsafe_allow_html=True,
    )
