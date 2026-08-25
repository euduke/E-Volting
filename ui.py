import streamlit as st

def inject_css(dark=False):
    bg = "#0b1020" if dark else "#f6f8fc"
    card = "#121a2b" if dark else "#ffffff"
    text = "#eef2ff" if dark else "#172033"
    muted = "#a8b0c2" if dark else "#667085"
    border = "#26324a" if dark else "#e5e7eb"
    accent = "#7c5cff"
    st.markdown(f"""
    <style>
    :root {{ color-scheme: {"dark" if dark else "light"}; }}
    .stApp {{ background: {bg}; color: {text}; }}
    [data-testid="stSidebar"] {{ background: {card}; border-right: 1px solid {border}; }}
    [data-testid="stSidebar"] * {{ color: {text}; }}
    .block-container {{ max-width: 1400px; padding-top: 2rem; }}
    .hero {{ padding: 28px 32px; border:1px solid {border}; border-radius:24px;
             background: linear-gradient(135deg, {card}, {"#1a1534" if dark else "#f2efff"}); margin-bottom:22px; }}
    .hero h1 {{ margin:0; font-size:42px; letter-spacing:-1px; }}
    .eyebrow {{ color:{accent}; font-weight:800; letter-spacing:1.5px; font-size:12px; }}
    .metric-card {{ padding:20px; border:1px solid {border}; border-radius:18px; background:{card}; }}
    .metric-number {{ font-size:30px; font-weight:800; margin-top:5px; }}
    .metric-label {{ color:{muted}; font-size:13px; }}
    .status {{ display:inline-block; padding:5px 10px; border-radius:999px; font-size:12px; font-weight:700; }}
    .login-hero {{ text-align:center; padding:20px 0 10px; }}
    .login-hero h1 {{ font-size:52px; margin:4px 0; }}
    .login-hero p {{ color:{muted}; font-size:17px; }}
    .nav-title {{ font-size:12px; font-weight:800; color:{muted}; letter-spacing:1.2px; margin:16px 0 8px; }}
    div[data-testid="stButton"] > button {{ border-radius:12px; }}
    div[data-testid="stMetric"] {{ background:{card}; border:1px solid {border}; padding:15px; border-radius:16px; }}
    </style>
    """, unsafe_allow_html=True)

def metric(label, value, icon=""):
    st.markdown(
        f"<div class='metric-card'><div class='metric-label'>{icon} {label}</div>"
        f"<div class='metric-number'>{value}</div></div>",
        unsafe_allow_html=True,
    )

def status_badge(status):
    colors = {"DRAFT":"#64748b","ACTIVE":"#16a34a","ENDED":"#f59e0b","TALLIED":"#7c5cff"}
    color = colors.get(status, "#64748b")
    st.markdown(
        f"<span class='status' style='background:{color}22;color:{color}'>{status}</span>",
        unsafe_allow_html=True,
    )

def page_header(title, subtitle="", icon=""):
    st.markdown(
        f"<div class='hero'><div class='eyebrow'>{icon} E-VOTING PLATFORM</div>"
        f"<h1>{title}</h1><p>{subtitle}</p></div>",
        unsafe_allow_html=True,
    )
