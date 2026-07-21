import base64
from pathlib import Path

import streamlit as st


ASSETS_DIR = Path(__file__).resolve().parent / "assets"


def _image_data_uri(filename: str) -> str:
    encoded = base64.b64encode((ASSETS_DIR / filename).read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def apply_app_styling() -> None:
    navigation_logo_dark = _image_data_uri("navigation-logo-dark.png")
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@700&display=swap');

        /* Midnight Indigo is the only application theme. */
        :root,
        html {{
            color-scheme: dark;
            --background-color: #020617;
            --secondary-background-color: #0f172a;
            --text-color: #dae2fd;
            --primary-color: #22d3ee;
            --border-color: #1e293b;
            --code-background-color: #020617;
            --code-text-color: #8aebff;
            --sqa-background: #020617;
            --sqa-surface-lowest: #020617;
            --sqa-surface-low: #0f172a;
            --sqa-surface-high: #1e293b;
            --sqa-text: #dae2fd;
            --sqa-muted: #bbc9cd;
            --sqa-outline: #475569;
            --sqa-border: #1e293b;
            --sqa-divider: #1e293b;
            --sqa-primary: #22d3ee;
            --sqa-primary-container: #22d3ee;
            --sqa-secondary: #bdc2ff;
            --sqa-on-primary: #020617;
            --sqa-card-bg: #0f172a;
            --sqa-chip-bg: rgba(47, 58, 163, 0.28);
            --sqa-chip-text: #bdc2ff;
            --sqa-focus: #22d3ee;
            --sqa-body-size: 16px;
            --sqa-page-margin: 48px;
            --sqa-interactive-shadow: 0 0 16px rgba(34, 211, 238, 0.12);
            --sqa-raised-glow: inset 0 0 18px rgba(34, 211, 238, 0.10);
            --sqa-glass: rgba(15, 23, 42, 0.80);
            --sqa-code-bg: #020617;
            --sqa-code-text: #dae2fd;
            --sqa-success: #10b981;
            --sqa-success-soft: rgba(16, 185, 129, 0.16);
            --sqa-warning: #f59e0b;
            --sqa-warning-soft: rgba(245, 158, 11, 0.16);
            --sqa-error: #f43f5e;
            --sqa-error-soft: rgba(244, 63, 94, 0.16);
            --sqa-chip-radius: 999px;
            --sqa-logo: url("{navigation_logo_dark}");
        }}

        html, body, .stApp, [data-testid="stAppViewContainer"] {{
            background: var(--sqa-background) !important;
            color: var(--sqa-text) !important;
            font-family: "Geist", "Inter", system-ui, sans-serif;
            font-size: var(--sqa-body-size);
        }}

        .block-container {{
            max-width: 1280px;
            padding: 2.25rem var(--sqa-page-margin) 2.5rem;
        }}

        h1, h2, h3, h4, p, label, [data-testid="stCaptionContainer"] {{
            color: var(--sqa-text) !important;
        }}
        h1, h2, h3, h4 {{ letter-spacing: -0.02em; }}
        label,
        [data-testid="stCaptionContainer"],
        div[data-testid="stMetricLabel"],
        .status-badge,
        .history-page-count,
        .schema-column-name,
        .schema-column-type,
        .schema-column-count {{
            font-family: "JetBrains Mono", ui-monospace, monospace !important;
        }}

        /* Shared glass surface for the native application header. */
        header[data-testid="stHeader"],
        [data-testid="stAppViewContainer"] > header,
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stToolbar"] > div,
        [data-testid="stDecoration"] {{
            background: var(--sqa-glass) !important;
            background-color: var(--sqa-glass) !important;
            background-image: none !important;
            color: var(--sqa-text) !important;
            opacity: 1 !important;
            backdrop-filter: blur(12px) !important;
            -webkit-backdrop-filter: blur(12px) !important;
        }}
        header[data-testid="stHeader"] {{
            border-bottom: 1px solid var(--sqa-border) !important;
            box-shadow: none !important;
        }}
        [data-testid="stToolbar"] {{ width: 100% !important; min-height: 4rem; }}
        [data-testid="stToolbar"] > div {{ width: 100% !important; }}
        [data-testid="stToolbar"] > div > div:first-child {{
            display: flex !important;
            align-items: center !important;
            flex: 0 0 auto !important;
            min-width: max-content;
            margin-left: 1.5rem;
            margin-right: 2rem;
            gap: 0.75rem;
        }}
        [data-testid="stLogo"], [data-testid="stLogoLink"] {{ display: none !important; }}
        [data-testid="stToolbar"] > div > div:first-child::before {{
            content: "";
            width: 68px;
            height: 28px;
            flex: 0 0 68px;
            background: var(--sqa-logo) center / contain no-repeat;
        }}
        [data-testid="stToolbar"] > div > div:first-child::after {{
            content: "SQL Query Agent";
            color: var(--sqa-primary);
            font-family: "Space Grotesk", "Geist", "Inter", system-ui, sans-serif;
            font-size: 1.65rem;
            line-height: 1;
            font-weight: 800;
            letter-spacing: -0.025em;
            white-space: nowrap;
        }}
        [data-testid="stHeader"] button,
        [data-testid="stHeader"] a,
        [data-testid="stTopNavLink"] {{ color: var(--sqa-text) !important; }}
        [data-testid="stTopNavLink"] {{
            min-height: 4rem;
            border-radius: 0 !important;
            background: transparent !important;
            font-size: 0.95rem !important;
            font-weight: 500 !important;
        }}
        [data-testid="stTopNavLink"][aria-current="page"] {{
            color: var(--sqa-primary) !important;
            border-bottom: 2px solid var(--sqa-primary);
            font-weight: 700 !important;
        }}

        .page-heading {{ margin: 0 0 1.75rem; }}
        .page-heading h1 {{
            margin: 0;
            font-size: 1.35rem;
            line-height: 1.25;
            font-weight: 700;
        }}
        .page-heading p {{
            margin: 0.5rem 0 0;
            color: var(--sqa-muted) !important;
            font-size: 1rem;
        }}

        div[data-testid="stColumn"]:has(.workspace-companion) {{
            padding: 0.75rem 1.25rem 1.25rem;
            border-left: 1px solid var(--sqa-border);
            background: var(--sqa-surface-low);
            border-radius: 0 8px 8px 0;
        }}
        .workspace-companion {{ display: none; }}
        .schema-status {{
            display: flex;
            align-items: center;
            gap: 0.6rem;
            margin: 0.75rem 0 1rem;
            padding: 1rem;
            border: 1px solid var(--sqa-border);
            border-radius: 8px;
            background: var(--sqa-surface-low);
            color: var(--sqa-text);
            font-weight: 600;
            box-shadow: var(--sqa-raised-glow);
        }}
        .schema-status::before {{
            content: "";
            width: 0.65rem;
            height: 0.65rem;
            border-radius: 50%;
            background: var(--sqa-primary-container);
        }}
        .schema-tree-heading {{
            color: var(--sqa-primary);
            font-size: 0.9rem;
            font-weight: 750;
            letter-spacing: 0.01em;
        }}
        .schema-tree {{ margin-top: 0.5rem; }}
        .schema-table-row {{
            border: 0;
            background: transparent;
        }}
        .schema-table-row > summary {{
            display: grid;
            grid-template-columns: 1rem minmax(0, 1fr) auto;
            align-items: center;
            gap: 0.75rem;
            min-height: 2.75rem;
            padding: 0.25rem 0.5rem;
            color: var(--sqa-text);
            cursor: pointer;
            list-style: none;
        }}
        .schema-table-row > summary::-webkit-details-marker {{ display: none; }}
        .schema-table-row > summary::before {{
            content: "›";
            color: var(--sqa-muted);
            font-size: 1.4rem;
            line-height: 1;
            transform-origin: center;
            transition: transform 120ms ease;
        }}
        .schema-table-row[open] > summary::before {{ transform: rotate(90deg); }}
        .schema-table-row > summary:hover {{ background: rgba(34, 211, 238, 0.05); }}
        .schema-table-name {{
            position: relative;
            padding-left: 2rem;
            font-weight: 700;
        }}
        .schema-table-name::before {{
            content: "▦";
            position: absolute;
            left: 0;
            color: var(--sqa-primary);
            font-size: 1.25rem;
            line-height: 1;
        }}
        .schema-column-count {{
            padding: 0.2rem 0.4rem;
            border-radius: 3px;
            background: var(--sqa-chip-bg);
            color: var(--sqa-secondary);
            font-size: 0.72rem;
            white-space: nowrap;
        }}
        .schema-column-list {{
            margin: 0 0 0.5rem 2.75rem;
            padding: 0.15rem 0 0.15rem 1.5rem;
            border-left: 1px solid var(--sqa-border);
        }}
        .schema-column-row {{
            display: grid;
            grid-template-columns: minmax(0, 1fr) auto;
            align-items: center;
            gap: 1rem;
            min-height: 2.15rem;
        }}
        .schema-column-name {{
            position: relative;
            color: var(--sqa-text);
            font-size: 0.78rem;
            font-weight: 650;
        }}
        .schema-column-name.schema-column-key::before {{
            content: "⌘";
            position: absolute;
            right: calc(100% + 0.45rem);
            color: var(--sqa-primary);
        }}
        .schema-column-type {{
            max-width: 12rem;
            overflow: hidden;
            color: var(--sqa-muted);
            font-size: 0.7rem;
            text-align: right;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}
        .schema-tree-empty {{
            padding: 1rem 0;
            color: var(--sqa-muted);
            font-size: 0.85rem;
        }}
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: var(--sqa-card-bg);
            border-color: var(--sqa-border) !important;
            border-radius: 8px;
        }}
        div[data-testid="stMetric"] {{
            background: var(--sqa-card-bg);
            border: 1px solid var(--sqa-border);
            border-radius: 8px;
            padding: 1rem;
            box-shadow: none;
        }}
        div[data-testid="stMetricLabel"], div[data-testid="stMetricValue"] {{ color: var(--sqa-text); }}
        div[data-testid="stMetricLabel"] {{ text-transform: uppercase; letter-spacing: 0.05em; }}

        textarea, input, div[data-baseweb="select"] > div {{
            background: var(--sqa-surface-lowest) !important;
            color: var(--sqa-text) !important;
            border-color: var(--sqa-border) !important;
            border-radius: 4px !important;
        }}
        textarea:focus, input:focus {{
            border-color: var(--sqa-focus) !important;
            box-shadow: 0 0 0 2px color-mix(in srgb, var(--sqa-focus) 18%, transparent) !important;
        }}
        textarea::placeholder, input::placeholder {{
            color: var(--sqa-muted) !important;
            font-family: "JetBrains Mono", ui-monospace, monospace;
            opacity: 0.72;
        }}
        [data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] {{
            background: var(--sqa-glass) !important;
            color: var(--sqa-text) !important;
            border-color: var(--sqa-border) !important;
            backdrop-filter: blur(12px) !important;
            box-shadow: var(--sqa-raised-glow) !important;
        }}
        [data-testid="stFileUploaderDropzone"] {{
            background: var(--sqa-surface-lowest) !important;
            border: 1px dashed var(--sqa-outline) !important;
            border-radius: 8px !important;
        }}

        div[data-testid="stButton"] > button,
        div[data-testid="stDownloadButton"] > button {{
            min-height: 2.5rem;
            border: 1px solid var(--sqa-primary) !important;
            border-radius: 4px !important;
            background: var(--sqa-primary) !important;
            color: #000000 !important;
            font-weight: 550 !important;
            box-shadow: none !important;
        }}
        div[data-testid="stButton"] > button *,
        div[data-testid="stDownloadButton"] > button * {{
            color: #000000 !important;
            font-weight: 550 !important;
        }}
        button[data-testid^="stBaseButton-"] > div,
        button[data-testid^="stBaseButton-"] p,
        button[data-testid^="stBaseButton-"] span {{
            font-weight: 550 !important;
        }}
        div[data-testid="stButton"] > button:hover,
        div[data-testid="stDownloadButton"] > button:hover {{
            border-color: var(--sqa-primary) !important;
            color: #000000 !important;
            background: #2fd9f4 !important;
            box-shadow: 0 0 18px rgba(34, 211, 238, 0.2) !important;
        }}
        div[data-testid="stButton"] > button[kind="primary"],
        button[data-testid="stBaseButton-primary"] {{
            background: var(--sqa-primary-container) !important;
            color: #000000 !important;
            border-color: var(--sqa-primary-container) !important;
            padding: 0.5rem 1rem !important;
        }}
        div[data-testid="stButton"] > button[kind="primary"]:hover,
        button[data-testid="stBaseButton-primary"]:hover {{
            background: #2fd9f4 !important;
            color: #000000 !important;
            border-color: #2fd9f4 !important;
            box-shadow: 0 0 18px rgba(34, 211, 238, 0.2) !important;
        }}
        div[data-testid="stButton"] > button:disabled,
        div[data-testid="stDownloadButton"] > button:disabled {{
            opacity: 0.48;
            cursor: not-allowed;
        }}
        [data-testid="stSegmentedControl"] button[aria-pressed="true"],
        [data-testid="stPills"] button[aria-pressed="true"] {{
            background: var(--sqa-primary) !important;
            color: var(--sqa-on-primary) !important;
            border-color: var(--sqa-primary) !important;
            box-shadow: 0 0 14px rgba(34, 211, 238, 0.16) !important;
        }}

        div[data-testid="stCode"], div[data-testid="stCodeBlock"] {{
            background: var(--sqa-code-bg) !important;
            border: 1px solid var(--sqa-border) !important;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: none !important;
        }}
        div[data-testid="stCode"] pre, div[data-testid="stCodeBlock"] pre {{
            background: var(--sqa-code-bg) !important;
            color: var(--sqa-code-text) !important;
            padding: 1rem !important;
            margin: 0 !important;
            max-height: none !important;
            overflow: visible !important;
            white-space: pre-wrap !important;
            overflow-wrap: anywhere !important;
            word-break: break-word !important;
        }}
        div[data-testid="stCode"] code,
        div[data-testid="stCodeBlock"] code {{
            display: block !important;
            width: 100% !important;
            max-width: 100% !important;
            white-space: pre-wrap !important;
            overflow-wrap: anywhere !important;
            word-break: break-word !important;
        }}
        div[data-testid="stCode"] pre,
        div[data-testid="stCodeBlock"] pre,
        div[data-testid="stCode"] code,
        div[data-testid="stCodeBlock"] code,
        div[data-testid="stCode"] code span,
        div[data-testid="stCodeBlock"] code span {{
            white-space: pre-wrap !important;
        }}
        .stApp pre, .stApp code {{ font-family: "JetBrains Mono", ui-monospace, monospace !important; }}
        [data-testid="stElementContainer"]:has(.generated-sql-marker)
        + [data-testid="stElementContainer"] div[data-testid="stCode"],
        [data-testid="stElementContainer"]:has(.generated-sql-marker)
        + [data-testid="stElementContainer"] div[data-testid="stCodeBlock"],
        [data-testid="stElementContainer"]:has(.generated-sql-marker)
        + [data-testid="stElementContainer"] pre {{
            background: #020617 !important;
            color: #dae2fd !important;
            border-top-color: #22d3ee !important;
        }}
        [data-testid="stElementContainer"]:has(.generated-sql-marker)
        + [data-testid="stElementContainer"] div[data-testid="stCode"],
        [data-testid="stElementContainer"]:has(.generated-sql-marker)
        + [data-testid="stElementContainer"] div[data-testid="stCodeBlock"] {{
            border-top: 2px solid #22d3ee !important;
        }}

        [data-testid="stDataFrame"], [data-testid="stTable"] {{
            border: 1px solid var(--sqa-border);
            border-radius: 8px;
            overflow: hidden;
        }}
        [data-testid="stDivider"] {{ border-color: var(--sqa-divider) !important; }}
        [data-testid="stTable"] thead th {{
            background: var(--sqa-surface-high) !important;
            color: var(--sqa-secondary) !important;
            font-family: "JetBrains Mono", ui-monospace, monospace !important;
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        div[data-testid="stExpander"] {{
            background: var(--sqa-card-bg);
            border-color: var(--sqa-border) !important;
            border-radius: 8px !important;
            box-shadow: none !important;
            margin-bottom: 0.5rem;
        }}
        div[data-testid="stExpander"]:hover {{
            box-shadow: var(--sqa-interactive-shadow) !important;
        }}
        div[data-testid="stExpander"] details > summary {{
            min-height: 3.25rem;
            padding: 0.75rem 1rem;
            color: var(--sqa-text) !important;
            font-weight: 600;
        }}
        div[data-testid="stExpander"] details > summary:hover {{
            background: rgba(34, 211, 238, 0.05);
        }}
        div[data-testid="stExpander"] details[open] > summary {{
            border-bottom: 1px solid var(--sqa-divider);
        }}
        button[data-baseweb="tab"] {{ color: var(--sqa-muted) !important; }}
        button[data-baseweb="tab"][aria-selected="true"] {{ color: var(--sqa-primary) !important; font-weight: 700; }}
        [data-baseweb="tab-highlight"] {{ background: var(--sqa-primary) !important; }}

        [data-testid="stAlert"] {{
            border-radius: 8px;
            border-color: var(--sqa-border) !important;
        }}
        [data-testid="stDialog"] > div {{
            background: var(--sqa-glass) !important;
            color: var(--sqa-text) !important;
            border: 1px solid var(--sqa-border) !important;
            backdrop-filter: blur(12px) !important;
            box-shadow: var(--sqa-raised-glow) !important;
        }}

        .status-badge {{
            display: inline-block;
            padding: 0.25rem 0.5rem;
            border-radius: var(--sqa-chip-radius);
            background: var(--sqa-chip-bg);
            color: var(--sqa-chip-text);
            font-size: 0.72rem;
            font-weight: 750;
            letter-spacing: 0.02em;
            white-space: nowrap;
            font-family: "JetBrains Mono", ui-monospace, monospace !important;
            text-transform: uppercase;
        }}
        .status-badge.success {{ background: var(--sqa-success-soft); color: var(--sqa-success); }}
        .status-badge.warning {{ background: var(--sqa-warning-soft); color: var(--sqa-warning); }}
        .status-badge.error {{ background: var(--sqa-error-soft); color: var(--sqa-error); }}
        .empty-state {{
            min-height: 180px;
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
            color: var(--sqa-muted);
        }}

        .history-result {{
            margin: 0.75rem 0;
            padding: 0.75rem 1rem;
            border-left: 3px solid var(--sqa-success);
            background: var(--sqa-surface-low);
            color: var(--sqa-text);
        }}
        .history-page-count {{ color: var(--sqa-muted); font-size: 0.85rem; }}

        .reference-card {{
            min-height: 145px;
            padding: 1rem;
            border: 1px solid var(--sqa-border);
            border-radius: 8px;
            background: var(--sqa-card-bg);
        }}
        .reference-card h3 {{ margin: 0 0 0.5rem; font-size: 1rem; }}
        .reference-card p {{ margin: 0; color: var(--sqa-muted) !important; font-size: 0.9rem; }}
        .reference-card.borderless {{ min-height: 0; padding: 0; border: 0; background: transparent; }}
        .reference-card a {{ color: var(--sqa-primary) !important; text-decoration: none; }}
        .reference-card a:hover {{ text-decoration: underline; }}
        .reference-card .reference-link {{ display: inline-block; margin-top: 0.75rem; font-size: 0.82rem; font-weight: 650; }}
        [data-testid="stGraphVizChart"] {{
            padding: 1rem;
            border: 1px solid var(--sqa-border);
            border-radius: 8px;
            background: var(--sqa-card-bg);
        }}
        [data-testid="stGraphVizChart"] svg .graph > polygon {{ fill: transparent !important; }}
        [data-testid="stGraphVizChart"] svg .node polygon {{
            fill: #1e293b !important;
            stroke: #bdc2ff !important;
        }}
        [data-testid="stGraphVizChart"] svg .node text {{ fill: #dae2fd !important; }}
        [data-testid="stGraphVizChart"] svg .edge path,
        [data-testid="stGraphVizChart"] svg .edge polygon {{ stroke: #bdc2ff !important; }}
        [data-testid="stGraphVizChart"] svg .edge polygon {{ fill: #bdc2ff !important; }}
        [data-testid="stGraphVizChart"] svg .edge text {{ fill: #bdc2ff !important; }}
        ::-webkit-scrollbar {{ width: 8px; height: 8px; }}
        ::-webkit-scrollbar-track {{ background: var(--sqa-surface-low); }}
        ::-webkit-scrollbar-thumb {{ background: var(--sqa-outline); border-radius: 4px; }}

        @media (max-width: 1439px) {{
            .block-container {{ padding-left: 24px; padding-right: 24px; }}
        }}
        @media (max-width: 900px) {{
            div[data-testid="stColumn"]:has(.workspace-companion) {{
                padding: 1rem 0 0;
                border-left: 0;
                border-top: 1px solid var(--sqa-border);
                background: transparent;
            }}
            [data-testid="stToolbar"] > div > div:first-child {{ margin-left: 0.75rem; margin-right: 0.8rem; gap: 0.45rem; }}
            [data-testid="stToolbar"] > div > div:first-child::before {{ width: 54px; height: 24px; flex-basis: 54px; }}
            [data-testid="stToolbar"] > div > div:first-child::after {{ font-size: 1.25rem; }}
        }}
        @media (max-width: 768px) {{
            .block-container {{ padding: 2rem 16px 2rem; }}
        }}
        @media (max-width: 600px) {{
            .page-heading h1 {{ font-size: 1.2rem; }}
            [data-testid="stToolbar"] > div > div:first-child::after {{ display: none; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
