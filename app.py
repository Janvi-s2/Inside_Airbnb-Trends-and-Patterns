import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Airbnb Insights | Analytics Dashboard",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: radial-gradient(circle at 15% 0%, #172b42 0%, #0b1220 38%, #080e18 100%); color: #edf3fb; }
.block-container { padding-top: 1.6rem; padding-bottom: 2.5rem; max-width: 1500px; }
section[data-testid="stSidebar"] { background: #101b2b; border-right: 1px solid #26364a; }
.hero { padding: 26px 30px; border: 1px solid #30445e; border-radius: 20px;
        background: linear-gradient(115deg, rgba(30,55,82,.95), rgba(18,31,49,.92));
        margin-bottom: 22px; }
.hero h1 { font-family: Manrope,sans-serif; font-size: 2.1rem; margin: 0; color: #f5f8ff; }
.hero p { color: #b5c6d9; margin: 7px 0 0 0; font-size: 1rem; }
.kpi { background: linear-gradient(145deg,#17283c,#111d2d); border: 1px solid #2b4058;
       border-radius: 16px; padding: 17px 18px; min-height: 112px; }
.kpi-label { color:#9fb3c9; font-size:.83rem; font-weight:600; letter-spacing:.04em; text-transform:uppercase; }
.kpi-value { color:#f4f8ff; font-family:Manrope,sans-serif; font-size:1.75rem; font-weight:800; margin-top:8px; }
.kpi-sub { color:#8da6bf; font-size:.78rem; margin-top:2px; }
.section-title { font-family:Manrope,sans-serif; font-size:1.25rem; font-weight:800; color:#edf5ff; margin: 12px 0 4px; }
.section-note { color:#93a9c0; font-size:.88rem; margin-bottom:12px; }
div[data-testid="stMetric"] { background:#142338; border:1px solid #2b4058; padding:14px 16px; border-radius:14px; }
div[data-testid="stMetricLabel"] { color:#a9bdd2; }
div[data-testid="stMetricValue"] { color:#f4f8ff; }
.stTabs [data-baseweb="tab-list"] { gap:8px; }
.stTabs [data-baseweb="tab"] { background:#142338; border-radius:10px 10px 0 0; padding:10px 18px; }
.stTabs [aria-selected="true"] { background:#284b6c !important; }
div[data-testid="stDataFrame"] { border:1px solid #2b4058; border-radius:12px; }
div[data-testid="stAlert"] { border-radius:12px; }
</style>
""", unsafe_allow_html=True)

PLOT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans", color="#dce8f5"),
    margin=dict(l=18, r=18, t=55, b=18),
    colorway=["#59c3c3", "#7c9cff", "#f6bd60", "#c792ea", "#f28482", "#84dcc6"]
)

def normalize_columns(df):
    df = df.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    aliases = {
        "host_id": ["host_id", "hostid"],
        "host_name": ["host_name", "hostname"],
        "neighbourhood_group": ["neighbourhood_group", "neighborhood_group", "neighbourhoodgroup", "neighborhoodgroup"],
        "neighbourhood": ["neighbourhood", "neighborhood"],
        "room_type": ["room_type", "roomtype"],
        "price": ["price"],
        "service_fee": ["service_fee"],
        "number_of_reviews": ["number_of_reviews", "numberofreviews"],
        "last_review": ["last_review", "lastreview"],
        "review_rate_number": ["review_rate_number", "review_rating", "reviewratenumber"],
        "calculated_host_listings_count": ["calculated_host_listings_count", "calculated_host_listings", "host_listings_count"],
        "availability_365": ["availability_365", "availability365"],
        "minimum_nights": ["minimum_nights", "minimum_nights"],
        "name": ["name", "listing_name"],
        "host_identity_verified": ["host_identity_verified", "host_verified"]
    }
    rename = {}
    for target, choices in aliases.items():
        for c in choices:
            if c in df.columns:
                rename[c] = target
                break
    return df.rename(columns=rename)

def clean_data(raw):
    df = normalize_columns(raw)
    # Standardise text values and common spelling variations used in the notebook.
    for c in ["neighbourhood_group", "neighbourhood", "room_type", "host_name", "host_identity_verified", "name"]:
        if c in df.columns:
            df[c] = df[c].astype("string").str.strip()
    if "neighbourhood_group" in df.columns:
        df["neighbourhood_group"] = df["neighbourhood_group"].replace({
            "brookln": "Brooklyn", "manhatan": "Manhattan",
            "brooklyn": "Brooklyn", "manhattan": "Manhattan"
        })
    for c in ["price", "service_fee", "number_of_reviews", "review_rate_number",
              "calculated_host_listings_count", "availability_365", "minimum_nights",
              "construction_year"]:
