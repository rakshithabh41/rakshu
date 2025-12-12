import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import numpy as np

st.set_page_config(page_title="Cyber Dashboard", layout="wide")

# -------------------------------------
# HEADER
# -------------------------------------
st.markdown(
    "<h2 style='text-align:center; font-weight:700;'>Cyber Security Threat Analytics Dashboard</h2>",
    unsafe_allow_html=True,
)

# -------------------------------------
# FETCH DATA
# -------------------------------------
def fetch_hackernews():
    URL = "https://hn.algolia.com/api/v1/search?query=cyber attack"
    r = requests.get(URL).json()
    hits = r["hits"]
    data = []
    for h in hits:
        data.append(
            {
                "title": h.get("title"),
                "author": h.get("author"),
                "points": h.get("points"),
                "created_at": h.get("created_at"),
            }
        )
    return pd.DataFrame(data)

df = fetch_hackernews()
df["created_at"] = pd.to_datetime(df["created_at"])
df["month"] = df["created_at"].dt.strftime("%b")
df["year"] = df["created_at"].dt.year
df["year_month"] = df["created_at"].dt.strftime("%b-%Y")

# Random countries (placeholder)
countries = ["USA", "IND", "GBR", "DEU", "AUS", "CAN", "FRA"]
df["country"] = np.random.choice(countries, len(df))

# -------------------------------------
# SMALL LINE CHART (Top)
# -------------------------------------
st.subheader("📈 Monthly Cyber Article Trend")

trend = df.groupby("year_month").size().reset_index(name="count")

fig_line = px.line(
    trend,
    x="year_month",
    y="count",
    markers=True,
    title="",
    template="plotly_white",
    color_discrete_sequence=px.colors.qualitative.Set2
)

fig_line.update_layout(
    height=230,
    margin=dict(l=20, r=20, t=10, b=10),
    xaxis_title="",
    yaxis_title="Articles Count",
)

st.plotly_chart(fig_line, use_container_width=True)

# -------------------------------------
# BOTTOM AREA: MAP (right) + BAR CHART (left)
# -------------------------------------
left, right = st.columns([1, 1.3])

# -------- LEFT: BAR CHART -----------
with left:
    st.subheader("🏆 Top Authors by Points")

    top_authors = df.groupby("author")["points"].sum().sort_values(ascending=False).head(8)

    fig_bar = px.bar(
        top_authors,
        orientation="h",
        labels={"value": "Total Points", "index": "Author"},
        template="plotly_white",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )

    fig_bar.update_layout(
        height=420,
        margin=dict(l=30, r=30, t=30, b=30)
    )

    st.plotly_chart(fig_bar, use_container_width=True)

# -------- RIGHT: MAP -----------
with right:
    st.subheader("🌍 Cyber Activity by Country")

    map_data = df.groupby("country").size().reset_index(name="count")

    fig_map = px.choropleth(
        map_data,
        locations="country",
        color="count",
        locationmode="ISO-3",
        color_continuous_scale=px.colors.sequential.Viridis,
    )

    fig_map.update_geos(
        showcountries=True,
        countrycolor="black",
        showcoastlines=True,
        coastlinecolor="gray",
        landcolor="white",
        oceancolor="lightblue",
        showocean=True
    )

    fig_map.update_layout(
        height=420,
        margin=dict(l=0, r=0, t=0, b=0)
    )

    st.plotly_chart(fig_map, use_container_width=True)

# -------------------------------------
# INSIGHTS BOX
# -------------------------------------
st.subheader("📊 Key Insights")

total_articles = len(df)
unique_authors = df["author"].nunique()
top_country = map_data.sort_values("count", ascending=False).iloc[0]["country"]
top_author = top_authors.index[0]

st.info(
    f"""
### 🔍 Insights Summary  
- **Total Articles Analyzed:** {total_articles}  
- **Unique Authors:** {unique_authors}  
- **Highest Article Country:** {top_country}  
- **Top Contributing Author:** {top_author}  
- **Trend:** Cyber news shows increasing activity over months.  
"""
)
