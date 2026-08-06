import streamlit as st


def apply_theme() -> None:
    """Apply the shared visual language used across every Streamlit page."""
    st.markdown(
        """
        <style>
        :root { --ink:#172033; --muted:#65708a; --surface:#fff; --canvas:#f5f7fb; --brand:#5546e8; --brand-dark:#4032bd; --line:#e6eaf2; }
        .stApp { background:var(--canvas); color:var(--ink); }
        [data-testid="stHeader"] { background:rgba(245,247,251,.88); }
        [data-testid="stSidebar"] { background:#172033; }
        [data-testid="stSidebar"] * { color:#f7f8fc !important; }
        [data-testid="stSidebar"] [data-baseweb="select"] * { color:var(--ink) !important; }
        [data-testid="stSidebar"] .stDateInput input { color:var(--ink) !important; }
        .block-container { max-width:1280px; padding-top:5rem; padding-bottom:3rem; }
        h1,h2,h3 { color:var(--ink); letter-spacing:-.035em; }
        h1 { font-size:2.35rem !important; margin-bottom:.2rem !important; }
        h2 { margin-top:1.75rem !important; }
        .eyebrow { color:var(--brand); font-size:.78rem; font-weight:700; letter-spacing:.08em; line-height:1.45; text-transform:uppercase; margin:0 0 .45rem; }
        .page-lead { color:var(--muted); font-size:1.02rem; margin:0 0 1.4rem; }
        [data-testid="stMetric"] { background:var(--surface); border:1px solid var(--line); border-radius:16px; padding:1rem 1.2rem; box-shadow:0 7px 24px rgba(31,43,78,.045); }
        [data-testid="stMetricLabel"] { color:var(--muted); font-size:.82rem; font-weight:650; }
        [data-testid="stMetricValue"] { color:var(--ink); font-weight:750; }
        .stButton > button,.stDownloadButton > button { border-radius:10px; font-weight:650; padding:.5rem 1rem; }
        .stButton > button[kind="primary"],.stFormSubmitButton > button[kind="primary"] { background:var(--brand); border-color:var(--brand); }
        .stButton > button[kind="primary"]:hover,.stFormSubmitButton > button[kind="primary"]:hover { background:var(--brand-dark); border-color:var(--brand-dark); }
        [data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
        [data-testid="stExpander"] { border:1px solid var(--line); border-radius:12px; background:var(--surface); }
        .stTextInput input,.stTextArea textarea,.stNumberInput input,[data-baseweb="select"] > div { border-radius:10px !important; }
        .stTabs [data-baseweb="tab-list"] { gap:1.2rem; border-bottom:1px solid var(--line); }
        .stTabs [data-baseweb="tab"] { padding:.5rem .15rem; font-weight:650; }
        .stTabs [aria-selected="true"] { color:var(--brand); }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(eyebrow: str, title: str, description: str) -> None:
    st.markdown(f'<div class="eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<p class="page-lead">{description}</p>', unsafe_allow_html=True)
