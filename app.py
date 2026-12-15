"""Streamlit dashboard (same analysis as analysis.py).
Run locally:  streamlit run app.py
Deploy free:  https://share.streamlit.io  -> pick this repo -> main file: app.py
"""
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Amazon Bangladesh Listings", layout="wide")


@st.cache_data
def load():
    df = pd.read_excel("Amazon_Combined_Data.xlsx")
    df.columns = ["category", "description", "price", "reviews", "shipment", "date"]
    df["category"] = df["category"].str.strip()
    df = df.drop_duplicates()
    df = df[df["price"] > 0].copy()
    df["year"], df["month"] = df["date"].dt.year, df["date"].dt.month
    df["demand_value"] = df["price"] * df["reviews"]
    bins = [0, 25, 50, 100, 250, 500, np.inf]
    labels = ["<$25", "$25-50", "$50-100", "$100-250", "$250-500", "$500+"]
    df["price_band"] = pd.cut(df["price"], bins=bins, labels=labels, right=False)
    return df


df = load()
st.title("Amazon Listings Shipped to Bangladesh, 2019-2022")
st.caption("Demand value = price x reviews (a popularity proxy, not revenue).")

years = st.sidebar.multiselect("Year", sorted(df.year.unique()), default=sorted(df.year.unique()))
cats = st.sidebar.multiselect("Category", sorted(df.category.unique()), default=sorted(df.category.unique()))
f = df[df.year.isin(years) & df.category.isin(cats)]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Listings", f"{len(f):,}")
c2.metric("Total reviews", f"{f.reviews.sum()/1e6:.1f}M")
c3.metric("Avg price", f"${f.price.mean():.0f}")
c4.metric("Reviews / listing", f"{f.reviews.mean():,.0f}")

st.header("Q1. Which categories deserve priority?")
cat = f.groupby("category").agg(listings=("price", "size"), reviews=("reviews", "sum"),
                                value=("demand_value", "sum")).reset_index()
cat["value_share_%"] = cat.value / cat.value.sum() * 100
cat["listing_share_%"] = cat.listings / cat.listings.sum() * 100
cat["reviews_per_listing"] = cat.reviews / cat.listings
a, b = st.columns(2)
a.plotly_chart(
    px.bar(
        cat.melt(
            id_vars="category",
            value_vars=["value_share_%", "listing_share_%"],
            var_name="share_type",
            value_name="share_percent"
        ),
        y="category",
        x="share_percent",
        color="share_type",
        barmode="group",
        orientation="h",
        title="Demand value share vs listing share"
    ),
    use_container_width=True
)
b.plotly_chart(px.bar(cat.sort_values("reviews_per_listing"), y="category", x="reviews_per_listing",
                      orientation="h", title="Avg reviews per listing"), use_container_width=True)

st.header("Q2. Which price bands and months matter?")
band = f.groupby("price_band", observed=True).agg(listings=("price", "size"), reviews=("reviews", "sum"),
                                                  value=("demand_value", "sum")).reset_index()
band["value_share_%"] = band.value / band.value.sum() * 100
band["reviews_per_listing"] = band.reviews / band.listings
a, b = st.columns(2)
a.plotly_chart(px.bar(band, x="price_band", y="value_share_%", title="Demand value share by price band"),
               use_container_width=True)
b.plotly_chart(px.bar(band, x="price_band", y="reviews_per_listing", title="Reviews per listing by price band"),
               use_container_width=True)
a, b = st.columns(2)
a.plotly_chart(px.bar(f.groupby("month").size().reset_index(name="listings"), x="month", y="listings",
                      title="Listings by month"), use_container_width=True)
b.plotly_chart(px.line(f.groupby("year").size().reset_index(name="listings"), x="year", y="listings",
                       markers=True, title="Listings per year"), use_container_width=True)
