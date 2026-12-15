"""
Amazon Product Listings (Bangladesh market) - Business Analysis
----------------------------------------------------------------
Answers two business questions with pandas and exports charts + a compact
JSON "cube" used by the dashboard.

Run:  python analysis.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "Amazon_Combined_Data.xlsx"
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)

# ------------------------------------------------------------------ 1. LOAD + CLEAN
df = pd.read_excel(DATA)
df.columns = ["category", "description", "price", "reviews", "shipment", "date"]
raw_rows = len(df)

df["category"] = df["category"].str.strip()
df = df.drop_duplicates()                       # exact duplicate rows
dupes_removed = raw_rows - len(df)

# 'Shipment' is messy: most rows say "Ships to Bangladesh", the rest are
# delivery-window strings or "& Up" scraping artefacts -> collapse to 2 groups.
df["ships_to_bd"] = np.where(df["shipment"].eq("Ships to Bangladesh"),
                             "Ships to Bangladesh", "Other / unclear")

zero_price = int((df["price"] == 0).sum())      # scrape errors: price cannot be $0
df = df[df["price"] > 0].copy()

df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month
df["quarter"] = df["date"].dt.quarter
# Popularity-weighted value: price x review count.
# NOTE: reviews are cumulative per product, so this is a PROXY for demand
# (a stand-in for sales), not actual revenue.
df["demand_value"] = df["price"] * df["reviews"]

bins = [0, 25, 50, 100, 250, 500, np.inf]
labels = ["<$25", "$25-50", "$50-100", "$100-250", "$250-500", "$500+"]
df["price_band"] = pd.cut(df["price"], bins=bins, labels=labels, right=False)

print(f"Rows loaded: {raw_rows:,} | duplicates removed: {dupes_removed} | "
      f"zero-price removed: {zero_price} | clean rows: {len(df):,}")

# ------------------------------------------------------------------ 2. Q1: CATEGORIES
cat = (df.groupby("category")
         .agg(listings=("price", "size"),
              total_reviews=("reviews", "sum"),
              median_reviews=("reviews", "median"),
              avg_price=("price", "mean"),
              median_price=("price", "median"),
              demand_value=("demand_value", "sum"))
         .sort_values("demand_value", ascending=False))
cat["review_share_%"] = cat["total_reviews"] / cat["total_reviews"].sum() * 100
cat["value_share_%"] = cat["demand_value"] / cat["demand_value"].sum() * 100
cat["reviews_per_listing"] = cat["total_reviews"] / cat["listings"]
print("\nQ1 - category ranking\n", cat.round(1))

# ------------------------------------------------------------------ 3. Q2: PRICE + SEASON
band = (df.groupby("price_band", observed=True)
          .agg(listings=("price", "size"),
               total_reviews=("reviews", "sum"),
               median_reviews=("reviews", "median"),
               demand_value=("demand_value", "sum")))
band["reviews_per_listing"] = band["total_reviews"] / band["listings"]
band["value_share_%"] = band["demand_value"] / band["demand_value"].sum() * 100
print("\nQ2a - price bands\n", band.round(1))

monthly = df.groupby("month").size()
yearly = df.groupby("year").agg(listings=("price", "size"),
                                avg_price=("price", "mean"),
                                reviews=("reviews", "sum"))
q4_share = df[df["quarter"] == 4].shape[0] / len(df) * 100
print("\nQ2b - monthly listings\n", monthly.to_dict())
print(f"Q4 share of listings: {q4_share:.1f}%  (even split would be 25%)")
print(yearly.round(1))

# ------------------------------------------------------------------ 4. CHARTS (PNG)
plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 130})
C1, C2 = "#2a6fdb", "#e8833a"


def save(name):
    plt.tight_layout()
    plt.savefig(CHARTS / name)
    plt.close()


# 1 demand value by category
fig, ax = plt.subplots(figsize=(8, 4.5))
s = cat["value_share_%"].sort_values()
ax.barh(s.index, s.values, color=C1)
for i, v in enumerate(s.values):
    ax.text(v + .4, i, f"{v:.1f}%", va="center")
ax.set_title("Share of demand value by category (price x reviews)")
ax.set_xlabel("% of total")
save("01_category_value_share.png")

# 2 listings vs reviews per listing
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.scatter(cat["listings"], cat["reviews_per_listing"],
           s=cat["avg_price"].clip(upper=300) * 3 + 40, color=C2, alpha=.8)
for n, r in cat.iterrows():
    ax.annotate(n, (r["listings"], r["reviews_per_listing"]),
                xytext=(6, 6), textcoords="offset points", fontsize=9)
ax.set_xlabel("Number of listings (supply)")
ax.set_ylabel("Avg reviews per listing (demand)")
ax.set_title("Supply vs. demand by category (bubble = avg price)")
save("02_supply_vs_demand.png")

# 3 price band
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(band.index.astype(str), band["value_share_%"], color=C1)
ax.set_title("Share of demand value by price band")
ax.set_ylabel("% of total")
save("03_price_band_value.png")

# 4 reviews per listing by price band
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(band.index.astype(str), band["reviews_per_listing"], color=C2)
ax.set_title("Avg reviews per listing by price band")
ax.set_ylabel("reviews / listing")
save("04_reviews_by_price_band.png")

# 5 monthly seasonality
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(range(1, 13), monthly.reindex(range(1, 13)).values, color=C1)
ax.set_xticks(range(1, 13))
ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
ax.set_title("Listings by month (all years)")
save("05_monthly_seasonality.png")

# 6 yearly trend
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(yearly.index, yearly["listings"], marker="o", color=C1, lw=2.5)
ax.set_xticks(yearly.index)
ax.set_title("Listings per year")
save("06_yearly_trend.png")

# ------------------------------------------------------------------ 5. DASHBOARD CUBE
cube = (df.groupby(["category", "year", "month", "price_band"], observed=True)
          .agg(n=("price", "size"), reviews=("reviews", "sum"),
               value=("demand_value", "sum"), price_sum=("price", "sum"))
          .reset_index())
cube["price_band"] = cube["price_band"].astype(str)
payload = {"labels": labels, "cube": cube.to_dict("records"),
           "meta": {"rows_raw": raw_rows, "rows_clean": int(len(df)),
                    "dupes": dupes_removed, "zero_price": zero_price}}
(ROOT / "dashboard_data.json").write_text(json.dumps(payload, separators=(",", ":")))
cat.round(2).to_csv(ROOT / "category_summary.csv")
band.round(2).to_csv(ROOT / "price_band_summary.csv")
print("\nDone. Charts in ./charts, cube rows:", len(cube))
