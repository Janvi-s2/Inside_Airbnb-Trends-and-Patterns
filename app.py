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
        if c in df.columns:
            df[c] = pd.to_numeric(df[c].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce")
    if "last_review" in df.columns:
        df["last_review"] = pd.to_datetime(df["last_review"], errors="coerce")
        df["last_review_month"] = df["last_review"].dt.month
        df["last_review_year"] = df["last_review"].dt.year
    if "id" in df.columns:
        df = df.drop_duplicates(subset=["id"])
    if "name" in df.columns:
        df = df.dropna(subset=["name"])
    for c in ["price", "number_of_reviews", "review_rate_number", "availability_365",
              "calculated_host_listings_count", "minimum_nights"]:
        if c in df.columns:
            df[c] = df[c].fillna(df[c].median() if df[c].notna().any() else 0)
    if "host_name" in df.columns:
        df["host_name"] = df["host_name"].fillna("Unknown")
    if "neighbourhood_group" in df.columns:
        df["neighbourhood_group"] = df["neighbourhood_group"].fillna("Not mentioned")
    if "neighbourhood" in df.columns:
        df["neighbourhood"] = df["neighbourhood"].fillna("Not mentioned")
    if "room_type" in df.columns:
        df["room_type"] = df["room_type"].fillna("Not mentioned")
    return df

def money(v):
    return "—" if pd.isna(v) else f"${v:,.0f}"

def kpi(label, value, sub=""):
    st.markdown(f"""<div class="kpi"><div class="kpi-label">{label}</div>
    <div class="kpi-value">{value}</div><div class="kpi-sub">{sub}</div></div>""", unsafe_allow_html=True)

def chart_layout(fig, height=360):
    fig.update_layout(**PLOT, height=height)
    return fig

def require_columns(df, cols):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        st.error("This chart needs these columns in the CSV: " + ", ".join(missing))
        return False
    return True

# ---------- Data source ----------
st.sidebar.markdown("## 🏡 Airbnb Insights")
st.sidebar.caption("Explore listing, pricing, host and guest-review trends.")
uploaded = st.sidebar.file_uploader("Upload your Airbnb CSV", type=["csv"])
df_raw = None
if uploaded is not None:
    try:
        df_raw = pd.read_csv(uploaded, low_memory=False)
    except Exception as e:
        st.sidebar.error(f"Could not read CSV: {e}")
else:
    for filename in ["Airbnb_New.csv", "Airbnb_Open_Data.csv", "airbnb.csv"]:
        if Path(filename).exists():
            df_raw = pd.read_csv(filename, low_memory=False)
            st.sidebar.success(f"Loaded {filename}")
            break

if df_raw is None:
    st.markdown("""<div class="hero"><h1>🏡 Airbnb Market Intelligence</h1>
    <p>Interactive dashboard for listing distribution, pricing, availability, hosts and guest engagement.</p></div>""", unsafe_allow_html=True)
    st.info("Upload the cleaned **Airbnb_New.csv** file (created at the end of your notebook), or the original Airbnb CSV, using the sidebar to open the dashboard.")
    st.markdown("**Tip for Streamlit deployment:** add `app.py` and `requirements.txt` to GitHub. You can upload the CSV in the deployed app, or keep `Airbnb_New.csv` in the same GitHub repository.")
    st.stop()

df = clean_data(df_raw)
if df.empty:
    st.error("No rows are available after cleaning. Please check your CSV file.")
    st.stop()

# Filters
st.sidebar.markdown("---")
st.sidebar.markdown("### 🔎 Dashboard Filters")
if "neighbourhood_group" in df.columns:
    groups = sorted(df["neighbourhood_group"].dropna().astype(str).unique().tolist())
    selected_groups = st.sidebar.multiselect("Neighbourhood group", groups, default=groups)
    if selected_groups:
        df = df[df["neighbourhood_group"].astype(str).isin(selected_groups)]
if "room_type" in df.columns:
    rooms = sorted(df["room_type"].dropna().astype(str).unique().tolist())
    selected_rooms = st.sidebar.multiselect("Room type", rooms, default=rooms)
    if selected_rooms:
        df = df[df["room_type"].astype(str).isin(selected_rooms)]
if "price" in df.columns and df["price"].notna().any():
    pmin, pmax = float(df.price.min()), float(df.price.max())
    if pmin < pmax:
        price_range = st.sidebar.slider("Price range ($)", pmin, pmax, (pmin, pmax))
        df = df[df.price.between(price_range[0], price_range[1])]
if "availability_365" in df.columns and df["availability_365"].notna().any():
    amin, amax = int(df.availability_365.min()), int(df.availability_365.max())
    if amin < amax:
        availability_range = st.sidebar.slider("Availability (days)", amin, amax, (amin, amax))
        df = df[df.availability_365.between(*availability_range)]
if df.empty:
    st.warning("No listings match the selected filters. Change or reset the filters.")
    st.stop()

# ---------- Header and KPIs ----------
st.markdown("""<div class="hero"><h1>🏡 Airbnb Market Intelligence</h1>
<p>Explore where listings are concentrated, how prices vary, and what drives guest engagement.</p></div>""", unsafe_allow_html=True)

total_listings = df["id"].nunique() if "id" in df.columns else len(df)
total_hosts = df["host_id"].nunique() if "host_id" in df.columns else (df["host_name"].nunique() if "host_name" in df.columns else 0)
avg_price = df["price"].mean() if "price" in df.columns else np.nan
avg_avail = df["availability_365"].mean() if "availability_365" in df.columns else np.nan
total_reviews = df["number_of_reviews"].sum() if "number_of_reviews" in df.columns else np.nan
avg_rating = df["review_rate_number"].mean() if "review_rate_number" in df.columns else np.nan

cols = st.columns(5)
with cols[0]: kpi("Total listings", f"{total_listings:,.0f}", "Listings in current selection")
with cols[1]: kpi("Total hosts", f"{total_hosts:,.0f}", "Unique hosts")
with cols[2]: kpi("Average price", money(avg_price), "Per listing")
with cols[3]: kpi("Avg. availability", f"{avg_avail:,.0f} days" if pd.notna(avg_avail) else "—", "Out of 365 days")
with cols[4]: kpi("Total reviews", f"{total_reviews:,.0f}" if pd.notna(total_reviews) else "—", f"Average rating: {avg_rating:.2f}" if pd.notna(avg_rating) else "Rating unavailable")

st.markdown("")
overview, pricing, availability, hosts, reviews, anomalies = st.tabs([
    "📊 Overview", "💰 Pricing", "📅 Availability", "👤 Host Analysis", "⭐ Reviews", "🚩 Outliers"
])

with overview:
    left, right = st.columns(2)
    with left:
        st.markdown('<div class="section-title">Listings by neighbourhood group</div><div class="section-note">Compare the volume of listings across areas.</div>', unsafe_allow_html=True)
        if require_columns(df, ["neighbourhood_group"]):
            s = df["neighbourhood_group"].value_counts().rename_axis("Area").reset_index(name="Listings")
            st.plotly_chart(chart_layout(px.bar(s, x="Area", y="Listings", color="Area", text_auto=".2s")), use_container_width=True)
    with right:
        st.markdown('<div class="section-title">Room type mix</div><div class="section-note">Share of listings by property/room category.</div>', unsafe_allow_html=True)
        if require_columns(df, ["room_type"]):
            s = df["room_type"].value_counts().rename_axis("Room type").reset_index(name="Listings")
            st.plotly_chart(chart_layout(px.pie(s, names="Room type", values="Listings", hole=.58)), use_container_width=True)
    left, right = st.columns(2)
    with left:
        st.markdown('<div class="section-title">Top 10 neighbourhoods by listings</div>', unsafe_allow_html=True)
        if require_columns(df, ["neighbourhood"]):
            s = df["neighbourhood"].value_counts().head(10).sort_values().rename_axis("Neighbourhood").reset_index(name="Listings")
            st.plotly_chart(chart_layout(px.bar(s, x="Listings", y="Neighbourhood", orientation="h", color="Listings", color_continuous_scale="Teal")), use_container_width=True)
    with right:
        st.markdown('<div class="section-title">Room types across neighbourhood groups</div>', unsafe_allow_html=True)
        if require_columns(df, ["neighbourhood_group", "room_type"]):
            ct = pd.crosstab(df["neighbourhood_group"], df["room_type"]).reset_index().melt(id_vars="neighbourhood_group", var_name="Room type", value_name="Listings")
            st.plotly_chart(chart_layout(px.bar(ct, x="neighbourhood_group", y="Listings", color="Room type", barmode="stack")), use_container_width=True)

with pricing:
    st.markdown('<div class="section-title">Pricing performance</div><div class="section-note">Compare average nightly prices and understand the price spread.</div>', unsafe_allow_html=True)
    if require_columns(df, ["price"]):
        a, b = st.columns(2)
        with a:
            if "neighbourhood" in df.columns:
                s = df.groupby("neighbourhood", observed=True)["price"].mean().sort_values(ascending=False).head(10).sort_values().reset_index()
                st.plotly_chart(chart_layout(px.bar(s, x="price", y="neighbourhood", orientation="h", color="price", color_continuous_scale="Teal", labels={"price":"Average price","neighbourhood":"Neighbourhood"})), use_container_width=True)
        with b:
            if "room_type" in df.columns:
                s = df.groupby("room_type", observed=True)["price"].mean().sort_values(ascending=False).reset_index()
                st.plotly_chart(chart_layout(px.bar(s, x="room_type", y="price", color="room_type", labels={"price":"Average price","room_type":"Room type"})), use_container_width=True)
        a, b = st.columns(2)
        with a:
            st.plotly_chart(chart_layout(px.histogram(df, x="price", nbins=35, marginal="box", labels={"price":"Price ($)"}, title="Price distribution")), use_container_width=True)
        with b:
            if "neighbourhood" in df.columns:
                low = df.groupby("neighbourhood", observed=True)["price"].mean().nsmallest(10).sort_values().reset_index()
                st.plotly_chart(chart_layout(px.bar(low, x="price", y="neighbourhood", orientation="h", color="price", color_continuous_scale="Blues", labels={"price":"Average price","neighbourhood":"Neighbourhood"}, title="10 lowest average-price neighbourhoods")), use_container_width=True)
        if "service_fee" in df.columns:
            st.caption(f"Average service fee in this selection: {money(df.service_fee.mean())}")

with availability:
    st.markdown('<div class="section-title">Availability trends</div><div class="section-note">Explore how many days listings are available and how availability is distributed.</div>', unsafe_allow_html=True)
    if require_columns(df, ["availability_365"]):
        a, b = st.columns(2)
        with a:
            st.plotly_chart(chart_layout(px.histogram(df, x="availability_365", nbins=30, title="Distribution of available days", labels={"availability_365":"Available days"})), use_container_width=True)
        with b:
            bins = [-1, 60, 180, 300, 365]
            labels = ["Low (0–60)", "Moderate (61–180)", "High (181–300)", "Very high (301–365)"]
            temp = df.copy()
            temp["Availability category"] = pd.cut(temp["availability_365"].clip(0,365), bins=bins, labels=labels)
            s = temp["Availability category"].value_counts().reindex(labels, fill_value=0).rename_axis("Category").reset_index(name="Listings")
            st.plotly_chart(chart_layout(px.pie(s, names="Category", values="Listings", hole=.55, title="Availability categories")), use_container_width=True)
        if "last_review_year" in df.columns and df["last_review_year"].notna().any():
            s = df.groupby("last_review_year", observed=True)["availability_365"].mean().reset_index()
            st.plotly_chart(chart_layout(px.line(s, x="last_review_year", y="availability_365", markers=True, title="Average availability by last-review year", labels={"last_review_year":"Last review year","availability_365":"Average available days"}), 380), use_container_width=True)
        if "name" in df.columns:
            a, b = st.columns(2)
            with a:
                st.markdown("**10 most available listings**")
                st.dataframe(df.nlargest(10, "availability_365")[["name","availability_365"]].rename(columns={"name":"Listing","availability_365":"Available days"}), use_container_width=True, hide_index=True)
            with b:
                st.markdown("**10 least available listings**")
                st.dataframe(df.nsmallest(10, "availability_365")[["name","availability_365"]].rename(columns={"name":"Listing","availability_365":"Available days"}), use_container_width=True, hide_index=True)

with hosts:
    st.markdown('<div class="section-title">Host performance</div><div class="section-note">Identify hosts with the largest portfolios and compare verified-host metrics.</div>', unsafe_allow_html=True)
    if "host_name" in df.columns:
        host_metric = "calculated_host_listings_count" if "calculated_host_listings_count" in df.columns else "name"
        if host_metric in df.columns:
            s = df.groupby("host_name", observed=True)[host_metric].max().nlargest(10).sort_values().rename_axis("Host").reset_index(name="Listings")
            st.plotly_chart(chart_layout(px.bar(s, x="Listings", y="Host", orientation="h", color="Listings", color_continuous_scale="Teal", title="Top 10 hosts by listing count")), use_container_width=True)
        if "number_of_reviews" in df.columns:
            s = df.groupby("host_name", observed=True)["number_of_reviews"].mean().nlargest(10).reset_index(name="Average reviews per listing")
            st.dataframe(s.rename(columns={"host_name":"Host"}), use_container_width=True, hide_index=True)
    if "host_identity_verified" in df.columns:
        metrics = [c for c in ["price","review_rate_number","number_of_reviews"] if c in df.columns]
        if metrics:
            st.markdown("**Verified vs. unverified hosts**")
            s = df.groupby("host_identity_verified", observed=True)[metrics].mean().reset_index()
            st.dataframe(s, use_container_width=True, hide_index=True)
            if "price" in metrics:
                st.plotly_chart(chart_layout(px.bar(s, x="host_identity_verified", y="price", color="host_identity_verified", title="Average listing price by host verification", labels={"host_identity_verified":"Host verification","price":"Average price"})), use_container_width=True)

with reviews:
    st.markdown('<div class="section-title">Guest reviews & ratings</div><div class="section-note">Explore review volume, average rating and relationships with price.</div>', unsafe_allow_html=True)
    a, b = st.columns(2)
    if "neighbourhood" in df.columns and "number_of_reviews" in df.columns:
        with a:
            s = df.groupby("neighbourhood", observed=True)["number_of_reviews"].sum().nlargest(10).sort_values().rename_axis("Neighbourhood").reset_index(name="Reviews")
            st.plotly_chart(chart_layout(px.bar(s, x="Reviews", y="Neighbourhood", orientation="h", color="Reviews", color_continuous_scale="Teal", title="Top neighbourhoods by review volume")), use_container_width=True)
    if "room_type" in df.columns and "review_rate_number" in df.columns:
        with b:
            s = df.groupby("room_type", observed=True)["review_rate_number"].mean().reset_index()
            st.plotly_chart(chart_layout(px.bar(s, x="room_type", y="review_rate_number", color="room_type", title="Average rating by room type", labels={"room_type":"Room type","review_rate_number":"Average rating"})), use_container_width=True)
    if all(c in df.columns for c in ["price","review_rate_number"]):
        st.plotly_chart(chart_layout(px.scatter(df, x="price", y="review_rate_number", color="room_type" if "room_type" in df.columns else None,
            opacity=.55, hover_data=[c for c in ["name","neighbourhood","host_name"] if c in df.columns],
            title="Price vs. review rating", labels={"price":"Price ($)","review_rate_number":"Review rating"}), 420), use_container_width=True)
    corr_cols = [c for c in ["price","number_of_reviews","review_rate_number","minimum_nights","availability_365","calculated_host_listings_count"] if c in df.columns]
    if len(corr_cols) >= 2:
        corr = df[corr_cols].corr(numeric_only=True)
        st.plotly_chart(chart_layout(px.imshow(corr, text_auto=".2f", color_continuous_scale="Teal", zmin=-1, zmax=1, title="Correlation between listing and engagement metrics"), 430), use_container_width=True)

with anomalies:
    st.markdown('<div class="section-title">Price & availability outliers</div><div class="section-note">Use box plots and an IQR rule to inspect unusually high or low values.</div>', unsafe_allow_html=True)
    if "price" in df.columns:
        a, b = st.columns(2)
        with a:
            st.plotly_chart(chart_layout(px.box(df, y="price", points="outliers", title="Price outlier box plot", labels={"price":"Price ($)"})), use_container_width=True)
        with b:
            q1, q3 = df.price.quantile([.25,.75])
            iqr = q3-q1
            upper = q3 + 1.5*iqr
            lower = max(0, q1 - 1.5*iqr)
            out = df[(df.price < lower) | (df.price > upper)]
            st.metric("Potential price outliers", f"{len(out):,}", f"{len(out)/len(df)*100:.1f}% of filtered listings")
            st.caption(f"IQR thresholds: below ${lower:,.0f} or above ${upper:,.0f}. These are statistical flags, not necessarily data errors.")
            show_cols = [c for c in ["name","host_name","neighbourhood","price","room_type"] if c in out.columns]
            if show_cols:
                st.dataframe(out.sort_values("price", ascending=False)[show_cols].head(25), use_container_width=True, hide_index=True)
    if "availability_365" in df.columns:
        st.plotly_chart(chart_layout(px.box(df, y="availability_365", points="outliers", title="Availability spread", labels={"availability_365":"Available days"})), use_container_width=True)

# Data explorer and download
st.markdown("---")
st.markdown('<div class="section-title">📁 Filtered data explorer</div><div class="section-note">Inspect the records after applying the sidebar filters and download this selection.</div>', unsafe_allow_html=True)
with st.expander("Show filtered Airbnb records", expanded=False):
    st.dataframe(df.head(1000), use_container_width=True, hide_index=True)
csv = df.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download filtered data (CSV)", data=csv, file_name="airbnb_filtered_data.csv", mime="text/csv")
st.caption(f"Showing {len(df):,} rows from the selected dataset. Charts and KPIs respond to the sidebar filters.")
