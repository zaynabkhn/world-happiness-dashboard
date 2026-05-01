import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="World Happiness Dashboard", layout="wide")

# -----------------------------
# Load and clean data
# -----------------------------
@st.cache_data
def load_data():
    df2015 = pd.read_csv("2015.csv")
    df2016 = pd.read_csv("2016.csv")
    df2017 = pd.read_csv("2017.csv")
    df2018 = pd.read_csv("2018.csv")
    df2019 = pd.read_csv("2019.csv")

    df2015["year"] = 2015
    df2016["year"] = 2016
    df2017["year"] = 2017
    df2018["year"] = 2018
    df2019["year"] = 2019

    rename_maps = [
        {
            "Country": "country",
            "Region": "region",
            "Happiness Rank": "rank",
            "Happiness Score": "happiness_score",
            "Economy (GDP per Capita)": "gdp",
            "Family": "social_support",
            "Health (Life Expectancy)": "health",
            "Freedom": "freedom",
            "Trust (Government Corruption)": "corruption",
            "Generosity": "generosity",
        },
        {
            "Country": "country",
            "Region": "region",
            "Happiness Rank": "rank",
            "Happiness Score": "happiness_score",
            "Economy (GDP per Capita)": "gdp",
            "Family": "social_support",
            "Health (Life Expectancy)": "health",
            "Freedom": "freedom",
            "Trust (Government Corruption)": "corruption",
            "Generosity": "generosity",
        },
        {
            "Country": "country",
            "Happiness.Rank": "rank",
            "Happiness.Score": "happiness_score",
            "Economy..GDP.per.Capita.": "gdp",
            "Family": "social_support",
            "Health..Life.Expectancy.": "health",
            "Freedom": "freedom",
            "Trust..Government.Corruption.": "corruption",
            "Generosity": "generosity",
        },
        {
            "Overall rank": "rank",
            "Country or region": "country",
            "Score": "happiness_score",
            "GDP per capita": "gdp",
            "Social support": "social_support",
            "Healthy life expectancy": "health",
            "Freedom to make life choices": "freedom",
            "Perceptions of corruption": "corruption",
            "Generosity": "generosity",
        },
        {
            "Overall rank": "rank",
            "Country or region": "country",
            "Score": "happiness_score",
            "GDP per capita": "gdp",
            "Social support": "social_support",
            "Healthy life expectancy": "health",
            "Freedom to make life choices": "freedom",
            "Perceptions of corruption": "corruption",
            "Generosity": "generosity",
        },
    ]

    dfs = [df2015, df2016, df2017, df2018, df2019]
    cleaned = []

    for d, rename_map in zip(dfs, rename_maps):
        d = d.rename(columns=rename_map)

        needed_cols = [
            "country",
            "happiness_score",
            "year",
            "rank",
            "gdp",
            "social_support",
            "health",
            "freedom",
            "generosity",
            "corruption",
        ]

        if "region" in d.columns:
            needed_cols.append("region")

        available_cols = [col for col in needed_cols if col in d.columns]
        temp = d[available_cols].copy()
        cleaned.append(temp)

    df = pd.concat(cleaned, ignore_index=True)
    df = df.dropna(subset=["country", "happiness_score", "year"])

    # Fill missing region values for later years using available country-region mapping
    if "region" in df.columns:
        region_lookup = (
            df.dropna(subset=["region"])
            .drop_duplicates(subset=["country"])
            .set_index("country")["region"]
        )

        df["region"] = df["region"].fillna(df["country"].map(region_lookup))

    numeric_cols = [
        "happiness_score",
        "rank",
        "gdp",
        "social_support",
        "health",
        "freedom",
        "generosity",
        "corruption",
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


df = load_data()

# -----------------------------
# Title
# -----------------------------
st.title("🌍 World Happiness & Well-Being Dashboard")
st.write(
    "Explore global happiness patterns across countries, regions, and years using "
    "interactive visualizations from the World Happiness Report dataset."
)

# -----------------------------
# Sidebar filters
# -----------------------------
st.sidebar.header("Dashboard Filters")

selected_year = st.sidebar.slider(
    "Select Year",
    int(df["year"].min()),
    int(df["year"].max()),
    2015,
)

year_df = df[df["year"] == selected_year].copy()

if "region" in year_df.columns:
    available_regions = sorted(year_df["region"].dropna().unique())
else:
    available_regions = []

if not available_regions:
    st.sidebar.info("Region data unavailable for this year.")

selected_regions = st.sidebar.multiselect(
    "Select Region(s)",
    available_regions,
    default=[],
    help="Leave empty to show all regions.",
)

if selected_regions and "region" in year_df.columns:
    year_df = year_df[year_df["region"].isin(selected_regions)]

country_search = st.sidebar.text_input("Search Country")

if country_search:
    year_df = year_df[
        year_df["country"].str.contains(country_search, case=False, na=False)
    ]

ranking_view = st.sidebar.radio(
    "Country Ranking View",
    ["Top 10 Happiest", "Bottom 10 Least Happy", "Top vs Bottom Comparison"],
)

highlight_country = st.sidebar.selectbox(
    "Highlight Country in Scatter",
    ["None"] + sorted(df["country"].dropna().unique()),
)

# -----------------------------
# KPI cards
# -----------------------------
st.subheader(f"Overview for {selected_year}")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Countries Shown", len(year_df))

if len(year_df) > 0:
    col2.metric("Average Happiness", f"{year_df['happiness_score'].mean():.2f}")
    col3.metric("Highest Score", f"{year_df['happiness_score'].max():.2f}")
    col4.metric("Lowest Score", f"{year_df['happiness_score'].min():.2f}")
else:
    col2.metric("Average Happiness", "N/A")
    col3.metric("Highest Score", "N/A")
    col4.metric("Lowest Score", "N/A")

st.caption(
    "These summary metrics provide a quick snapshot of the selected year and filters."
)

st.divider()

# -----------------------------
# Layout row 1
# -----------------------------
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Regional Happiness Distribution")

    if "region" in year_df.columns and year_df["region"].notna().any():
        fig_region_box = px.box(
            year_df,
            x="region",
            y="happiness_score",
            color="region",
            title=f"Happiness Distribution by Region ({selected_year})",
            hover_data=["country"],
        )
        fig_region_box.update_layout(
            showlegend=False,
            xaxis_title="Region",
            yaxis_title="Happiness Score",
        )
        st.plotly_chart(fig_region_box, width="stretch")
        st.caption(
            "This boxplot shows how happiness scores vary across regions, including median scores and spread."
        )
    else:
        st.info("Region data is not available for this selection.")

with right_col:
    st.subheader("Country Ranking")

    if ranking_view == "Top 10 Happiest":
        rank_df = year_df.sort_values(by="happiness_score", ascending=False).head(10)
        title = f"Top 10 Happiest Countries ({selected_year})"
        caption = "This chart highlights the countries with the highest happiness scores for the selected year."

    elif ranking_view == "Bottom 10 Least Happy":
        rank_df = year_df.sort_values(by="happiness_score", ascending=True).head(10)
        title = f"Bottom 10 Countries by Happiness ({selected_year})"
        caption = "This chart highlights the countries with the lowest happiness scores for the selected year."

    else:
        top = year_df.sort_values(by="happiness_score", ascending=False).head(10).copy()
        bottom = year_df.sort_values(by="happiness_score", ascending=True).head(10).copy()

        top["group"] = "Top 10"
        bottom["group"] = "Bottom 10"

        rank_df = pd.concat([top, bottom], ignore_index=True)
        title = f"Top vs Bottom Happiness Comparison ({selected_year})"
        caption = "This comparison shows the gap between the highest- and lowest-scoring countries."

    if len(rank_df) > 0:
        fig_rank = px.bar(
            rank_df,
            x="happiness_score",
            y="country",
            orientation="h",
            color="group" if "group" in rank_df.columns else "happiness_score",
            title=title,
            hover_data=["rank", "gdp", "health", "freedom"],
        )
        fig_rank.update_layout(
            yaxis={"categoryorder": "total ascending"},
            xaxis_title="Happiness Score",
            yaxis_title="Country",
        )
        st.plotly_chart(fig_rank, width="stretch")
        st.caption(caption)
    else:
        st.info("No countries match the selected filters.")

st.divider()

# -----------------------------
# Scatter explorer
# -----------------------------
st.subheader("Factor Explorer: What Relates to Happiness?")

factor_options = {
    "GDP per Capita": "gdp",
    "Social Support": "social_support",
    "Health / Life Expectancy": "health",
    "Freedom": "freedom",
    "Generosity": "generosity",
    "Perceptions of Corruption": "corruption",
}

selected_factor_label = st.selectbox(
    "Choose a factor to compare with happiness:",
    list(factor_options.keys()),
)

selected_factor = factor_options[selected_factor_label]

scatter_df = year_df.dropna(subset=[selected_factor, "happiness_score"]).copy()

if highlight_country != "None":
    scatter_df["highlight"] = scatter_df["country"].apply(
        lambda x: highlight_country if x == highlight_country else "Other Countries"
    )
else:
    scatter_df["highlight"] = "All Countries"

if len(scatter_df) > 0:
    fig_scatter = px.scatter(
        scatter_df,
        x=selected_factor,
        y="happiness_score",
        color="highlight" if highlight_country != "None" else "region",
        hover_name="country",
        size="happiness_score",
        title=f"{selected_factor_label} vs Happiness Score ({selected_year})",
    )
    fig_scatter.update_layout(
        xaxis_title=selected_factor_label,
        yaxis_title="Happiness Score",
    )
    st.plotly_chart(fig_scatter, width="stretch")

    if selected_factor == "gdp":
        st.caption(
            "Higher GDP per capita generally corresponds to higher happiness scores, indicating that economic strength may play an important role in well-being."
        )
    elif selected_factor == "health":
        st.caption(
            "Countries with higher healthy life expectancy often report higher happiness scores, suggesting a link between health and well-being."
        )
    elif selected_factor == "social_support":
        st.caption(
            "Higher social support is often associated with higher happiness scores, showing the importance of community and support systems."
        )
    elif selected_factor == "freedom":
        st.caption(
            "Countries with greater freedom to make life choices tend to report stronger happiness outcomes."
        )
    else:
        st.caption(
            "This scatter plot allows users to explore how different well-being factors relate to happiness scores."
        )
else:
    st.info("No data available for this factor and selected filter.")

st.divider()

# -----------------------------
# Regional averages + trend
# -----------------------------
left_col2, right_col2 = st.columns(2)

with left_col2:
    st.subheader("Average Happiness by Region")

    if "region" in year_df.columns and year_df["region"].notna().any():
        region_avg = (
            year_df.groupby("region", as_index=False)["happiness_score"]
            .mean()
            .sort_values(by="happiness_score", ascending=False)
        )

        fig_region_avg = px.bar(
            region_avg,
            x="region",
            y="happiness_score",
            color="happiness_score",
            title=f"Average Happiness by Region ({selected_year})",
        )
        fig_region_avg.update_layout(
            xaxis_title="Region",
            yaxis_title="Average Happiness Score",
        )
        st.plotly_chart(fig_region_avg, width="stretch")
        st.caption(
            "Regional averages make it easier to compare broad geographic patterns in happiness."
        )
    else:
        st.info("Region data is not available for this selection.")

with right_col2:
    st.subheader("Global Trend Over Time")

    trend = df.groupby("year", as_index=False)["happiness_score"].mean()

    fig_trend = px.line(
        trend,
        x="year",
        y="happiness_score",
        markers=True,
        title="Average Global Happiness Over Time",
    )
    fig_trend.update_layout(
        xaxis_title="Year",
        yaxis_title="Average Happiness Score",
    )
    st.plotly_chart(fig_trend, width="stretch")
    st.caption(
        "The global trend shows that average happiness remains fairly stable, with small changes across years."
    )

st.divider()

# -----------------------------
# Country trend explorer
# -----------------------------
st.subheader("Country Trend Explorer")

country_list = sorted(df["country"].dropna().unique())

default_countries = [
    c for c in ["United States", "Denmark", "Finland", "Pakistan"] if c in country_list
]

selected_countries = st.multiselect(
    "Select countries to compare over time:",
    country_list,
    default=default_countries,
)

country_trend_df = df[df["country"].isin(selected_countries)]

if len(country_trend_df) > 0:
    fig_country_trend = px.line(
        country_trend_df,
        x="year",
        y="happiness_score",
        color="country",
        markers=True,
        title="Happiness Score Trend by Country",
    )
    fig_country_trend.update_layout(
        xaxis_title="Year",
        yaxis_title="Happiness Score",
    )
    st.plotly_chart(fig_country_trend, width="stretch")
    st.caption(
        "This chart allows users to compare how selected countries' happiness scores change over time."
    )
else:
    st.info("Select at least one country to view the trend.")

# -----------------------------
# Data preview
# -----------------------------
with st.expander("Show filtered data"):
    st.dataframe(year_df.reset_index(drop=True), width="stretch")