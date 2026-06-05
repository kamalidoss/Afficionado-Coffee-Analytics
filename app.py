import streamlit as st
import pandas as pd

# ---------------- SETUP ----------------
st.set_page_config(layout="wide")
st.title("☕ Afficionado Coffee Analytics Dashboard")
st.markdown("---")

# ---------------- LOAD DATA ----------------
df = pd.read_csv("final_data.csv")

# Revenue calculation
df["revenue"] = df["transaction_qty"] * df["unit_price"]

# Filters
filtered_df = df.copy()

# ---------------- SIDEBAR FILTERS ----------------
st.sidebar.header("🔍 Filters")

category = st.sidebar.multiselect(
    "Product Category",
    df["product_category"].unique(),
    df["product_category"].unique()
)

store = st.sidebar.multiselect(
    "Store Location",
    df["store_location"].unique(),
    df["store_location"].unique()
)

filtered_df = df[
    (df["product_category"].isin(category)) &
    (df["store_location"].isin(store))
]

# 🔥 TOP N SLIDER (ADD HERE)
top_n = st.sidebar.slider("Top N Products", 5, 20, 10)

# 🔥 RESET BUTTON GOES HERE
if st.sidebar.button("Reset Filters"):
    category = df["product_category"].unique()
    store = df["store_location"].unique()

# ---------------- KPI CARDS ----------------
st.subheader("📊 Key Metrics")

total_revenue = filtered_df["revenue"].sum()
total_qty = filtered_df["transaction_qty"].sum()
total_products = filtered_df["product_id"].nunique()

col1, col2, col3 = st.columns(3)

col1.metric("💰 Total Revenue", f"{total_revenue:,.0f}")
col2.metric("📦 Total Quantity", f"{total_qty:,.0f}")
col3.metric("🛍️ Products", f"{total_products}")

st.subheader("📊 Business Insights")

total_revenue = filtered_df["revenue"].sum()
total_qty = filtered_df["transaction_qty"].sum()

avg_price = filtered_df["unit_price"].mean()

top_product = (
    filtered_df.groupby("product_type")["revenue"]
    .sum()
    .idxmax()
)

col1, col2, col3 = st.columns(3)

col1.metric("💰 Total Revenue", f"{total_revenue:,.0f}")
col2.metric("📦 Total Units", f"{total_qty:,.0f}")
col3.metric("🏆 Top Product", top_product)

# ---------------- TOP PRODUCTS ----------------
st.subheader("🔥 Top Products by Revenue")

top_products = (
    filtered_df.groupby("product_type")["revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(top_n)
)

st.bar_chart(top_products)

# ⚠️ LOW PERFORMING PRODUCTS  👈 ADD HERE
st.subheader("⚠️ Low Performing Products")

low_products = (
    filtered_df.groupby("product_type")["revenue"]
    .sum()
    .sort_values(ascending=True)
    .head(10)
)

st.bar_chart(low_products)

# ----------------Pareto Analysis--------------------

st.subheader("🔥 Pareto Analysis (80/20 Rule)")

pareto_df = (
    filtered_df.groupby("product_type")["revenue"]
    .sum()
    .sort_values(ascending=False)
)

pareto_cumsum = pareto_df.cumsum() / pareto_df.sum() * 100

st.line_chart(pareto_cumsum)

#------------------- product Efficiency Score -------------

st.subheader("⚡ Product Efficiency Score")

eff_df = filtered_df.groupby("product_type").agg({
    "transaction_qty": "sum",
    "revenue": "sum"
}).reset_index()

eff_df["efficiency_score"] = eff_df["revenue"] / eff_df["transaction_qty"]

st.dataframe(
    eff_df.sort_values("efficiency_score", ascending=False).head(10)
)

# ---------------- CATEGORY ANALYSIS ----------------
# 🔍 CHECK DATA (DEBUG LINE)
st.write(filtered_df.shape)

import plotly.express as px

st.subheader("📊 Category Revenue Share")

category_rev = filtered_df.groupby("product_category")["revenue"].sum().reset_index()

fig = px.pie(category_rev, names="product_category", values="revenue")

st.plotly_chart(fig)

# Ranking table (REPLACE OLD TABLE HERE)
st.subheader("📊 Volume vs Revenue Ranking")
rank_df = filtered_df.groupby("product_type").agg({
    "transaction_qty": "sum",
    "revenue": "sum"
}).reset_index()

rank_df["volume_rank"] = rank_df["transaction_qty"].rank(ascending=False)
rank_df["revenue_rank"] = rank_df["revenue"].rank(ascending=False)

st.dataframe(rank_df)

#-------------------Scatter Plot---------------------------

import plotly.express as px

st.subheader("📈 Popularity vs Revenue (Scatter Plot)")

# 🔥 VERY IMPORTANT: reduce data size
df_small = filtered_df.sample(n=min(200, len(filtered_df)))

scatter_df = df_small.groupby("product_type").agg({
    "transaction_qty": "sum",
    "revenue": "sum"
}).reset_index()

fig = px.scatter(
    scatter_df,
    x="transaction_qty",
    y="revenue",
    hover_name="product_type",
    size="revenue"
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- LEVEL 3: STRONG VISUAL INSIGHTS ----------------

st.markdown("## 📈 Advanced Insights")

filtered_df["transaction_time"] = pd.to_datetime(filtered_df["transaction_time"])

hourly_sales = filtered_df.groupby(filtered_df["transaction_time"].dt.hour)["revenue"].sum()

st.subheader("⏰ Sales by Hour")
st.line_chart(hourly_sales)

# ------------------------Insights Text---------------------------

st.subheader("💡 Key Business Insights")

st.info("""
• Coffee and Tea contribute 66.7% of total revenue, indicating that beverage products are the core drivers of business success and should remain the primary focus of promotions and inventory planning.

• Premium products achieve the highest revenue efficiency (35.91), suggesting strong customer willingness to pay for premium offerings. Expanding specialty and premium beverages could increase profitability.

• Barista Espresso is the top-performing product, generating approximately ₹91,406 in revenue, making it a key product for marketing campaigns and customer retention strategies.

• Peak sales occur between 8 AM and 11 AM, highlighting an opportunity to optimize staffing, inventory availability, and targeted morning promotions during high-demand hours.

• Low-contributing categories such as Packaged Chocolate, Flavours, and Branded Products may require promotional bundling, repositioning, or inventory optimization to improve their business impact.
""")
# 📥 DOWNLOAD BUTTON (FINAL SECTION)

csv = filtered_df.to_csv(index=False)

st.download_button(
    "📥 Download Filtered Data",
    csv,
    "coffee_data.csv",
    "text/csv"
)

st.markdown("---")

st.markdown("### 👩‍💻 Built by Kamali K")
st.markdown("Aspiring Data Analyst | Passionate about Data Analytics & Visualization")