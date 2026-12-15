# Amazon Product Listings (Bangladesh) - Python Data Analysis

Analysis of 89,082 Amazon product listings that ship to Bangladesh (2019-2022), across 8 categories
(Men Shoes, Men Clothes, Camera, Toys, Car Accessories, Mobile & Accessories, Audio Video, Laptop).

**Live dashboard:** _paste your public dashboard link here_
**Dataset:** `data/Amazon_Combined_Data.xlsx` (source: _add original source link_)

## Business questions

1. **Which product categories should get inventory and marketing priority?**
2. **Which price bands and which months matter most for demand?**

## Method
- Cleaning: stripped category whitespace, removed 135 duplicate rows and 33 zero-price rows (scrape errors),
  collapsed the messy `Shipment` column, created year / month / quarter and six price bands.
- Metric: `demand_value = price x number of reviews`. Reviews are cumulative per product, so this is a
  popularity **proxy** for sales, not actual revenue.
- Tools: pandas, matplotlib, Chart.js (HTML dashboard), Streamlit + Plotly (`app.py`).

## Key findings
**Q1 - categories**
- Men Shoes (28.7%) and Camera (24.7%) lead demand value.
- Mobile & Accessories is under-supplied: 7.8% of listings, but 1,420 reviews per listing (highest) and 16.8% of all reviews.
- Laptops: 1.2% of listings but 9.1% of demand value.
- Car Accessories has the weakest engagement (281 reviews per listing).

**Q2 - price and timing**
- Under $25 earns 1,045 reviews per listing, nearly double any band above $50.
- $100-250 and $500+ together hold 46% of demand value from 17% of listings.
- Q4 holds 36.8% of listings (even split = 25%); Sep, Nov, Dec run about 2x a typical month; Jan-Feb are slowest.
- Listings grew 50% from 2019 (18.4k) to 2022 (27.7k).

**Recommendation:** stock deeper in Mobile & Accessories and Laptops, keep Men Shoes and Camera as core,
run price-led promotions under $25, and build inventory before September and November.

## Run it
```bash
pip install -r requirements.txt
python analysis.py        # prints results, writes charts/ and dashboard_data.json
streamlit run app.py      # interactive dashboard
```

## Files
| File | Purpose |
|---|---|
| `analysis.py` | cleaning, both business questions, charts |
| `app.py` | Streamlit dashboard |
| `dashboard.html` + `dashboard_data.json` | static dashboard |
| `charts/` | 6 PNG charts |
| `category_summary.csv`, `price_band_summary.csv` | result tables |
