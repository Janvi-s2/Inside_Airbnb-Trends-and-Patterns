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
