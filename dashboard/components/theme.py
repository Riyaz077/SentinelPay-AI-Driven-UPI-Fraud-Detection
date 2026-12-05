import streamlit as st
def inject():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
    html,body,[class*="css"]{font-family:'Manrope',sans-serif}
    .stApp{background:#080e1b;color:#e7edf7}
    [data-testid="stSidebar"]{background:#0b1425;border-right:1px solid #1d2b42}
    [data-testid="stHeader"]{background:rgba(8,14,27,.92)}
    .sp-hero{padding:22px 24px;border:1px solid #1d2b42;border-radius:16px;background:linear-gradient(120deg,#101d32,#0c1628);margin-bottom:18px}
    .sp-eyebrow{font:11px 'DM Mono';letter-spacing:2px;color:#8ea6c8}
    .sp-title{font-size:28px;font-weight:800;letter-spacing:-1px;margin:5px 0;color:#f4f7fc}
    .sp-sub{color:#9fb0c8;font-size:13px}
    [data-testid="stMetric"]{background:#101b2e;border:1px solid #1e304b;padding:14px 16px;border-radius:13px}
    [data-testid="stMetricLabel"]{color:#9eb0c8}
    [data-testid="stMetricValue"]{color:#f4f7fc}
    .stButton>button{border-radius:9px;border:1px solid #314765;background:#14243a;color:#eaf1fb}
    .stButton>button:hover{border-color:#4c8ee8;color:white}
    div[data-baseweb="select"]>div, .stTextInput input,.stTextArea textarea{background:#101b2e;color:#eef4ff;border-color:#263b58}
    hr{border-color:#20304a}
    footer{visibility:hidden}
    </style>""", unsafe_allow_html=True)
def hero(title, subtitle):
    st.markdown(f'<div class="sp-hero"><div class="sp-eyebrow">SENTINELPAY / FINANCIAL CRIME INTELLIGENCE</div><div class="sp-title">{title}</div><div class="sp-sub">{subtitle}</div></div>',unsafe_allow_html=True)
