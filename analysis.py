import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------------
# Page Config
# -------------------------------
st.set_page_config(
    page_title="🛍️ E-Commerce Analytics Dashboard",
    page_icon="🛍️",
    layout="wide"
)

# -------------------------------
# Sidebar - Branding & Settings
# -------------------------------
st.sidebar.image("logo.png", use_container_width=True)  # Optional logo
st.sidebar.markdown("## 🛍️ E-Commerce Analytics")
st.sidebar.markdown("Track sales, customers & products")

st.sidebar.markdown("---")
st.sidebar.header("📂 Data Upload")
uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])

st.sidebar.markdown("---")
st.sidebar.header("🔎 Filters")
theme = st.sidebar.radio("🎨 Theme", ["Light", "Dark"])

# -------------------------------
# Load Data
# -------------------------------
if uploaded_file is not None:
    with st.spinner("Processing uploaded file..."):
        df = pd.read_csv(uploaded_file, encoding="ISO-8859-1")
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
        df['Sales'] = df['Quantity'] * df['UnitPrice']
    st.sidebar.success("✅ File uploaded successfully!")
else:
    df = pd.read_csv("data.csv", encoding="ISO-8859-1")
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df['Sales'] = df['Quantity'] * df['UnitPrice']

# Sidebar Filters
countries = sorted(df["Country"].unique())
country_filter = st.sidebar.multiselect("🌍 Select Countries", options=countries, default=["United Kingdom"])

min_date = df["InvoiceDate"].min().date()
max_date = df["InvoiceDate"].max().date()
date_range = st.sidebar.date_input(
    "📅 Select Date Range",
    value=[min_date, max_date],
    min_value=min_date,
    max_value=max_date
)

# -------------------------------
# Filtered Data
# -------------------------------
filtered_df = df.copy()
if country_filter:
    filtered_df = filtered_df[filtered_df["Country"].isin(country_filter)]
filtered_df = filtered_df[
    (filtered_df["InvoiceDate"].dt.date >= date_range[0]) &
    (filtered_df["InvoiceDate"].dt.date <= date_range[1])
]

# -------------------------------
# KPI Metrics
# -------------------------------
total_sales = filtered_df["Sales"].sum()
total_orders = filtered_df["InvoiceNo"].nunique()
unique_customers = filtered_df["CustomerID"].nunique()
avg_order_value = total_sales / total_orders if total_orders > 0 else 0

# Sidebar mini KPIs
st.sidebar.markdown("---")
st.sidebar.subheader("📊 Quick Metrics")
st.sidebar.metric("💰 Total Sales", f"${total_sales:,.0f}")
st.sidebar.metric("🛒 Orders", total_orders)
st.sidebar.metric("👥 Customers", unique_customers)
st.sidebar.metric("📦 Avg Order Value", f"${avg_order_value:,.2f}")

# -------------------------------
# Main Dashboard Title
# -------------------------------
st.markdown(f"<h1 style='text-align: center; color:#4B0082;'>🛍️ E-Commerce Analytics Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:gray;'>Explore sales performance, customers, and products interactively.</p>", unsafe_allow_html=True)
st.markdown("---")

# -------------------------------
# Top KPIs (Above the Fold)
# -------------------------------
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("💰 Total Sales", f"${total_sales:,.0f}")
kpi2.metric("🛒 Total Orders", total_orders)
kpi3.metric("👥 Customers", unique_customers)
kpi4.metric("📦 Avg Order Value", f"${avg_order_value:,.2f}")

st.markdown("---")

# -------------------------------
# Sales Trend Over Time
# -------------------------------
st.subheader("📈 Sales Trend Over Time")
sales_trend = filtered_df.groupby(filtered_df["InvoiceDate"].dt.date)["Sales"].sum().reset_index()
fig_sales = px.line(
    sales_trend,
    x="InvoiceDate",
    y="Sales",
    title="Daily Sales",
    markers=True,
    template="plotly_dark" if theme == "Dark" else "plotly"
)
st.plotly_chart(fig_sales, use_container_width=True)

# -------------------------------
# Top 10 Products
# -------------------------------
st.subheader("🏆 Top 10 Products by Sales")
top_products = filtered_df.groupby("Description")["Sales"].sum().nlargest(10).reset_index()
fig_top_products = px.bar(
    top_products,
    x="Description",
    y="Sales",
    text="Sales",
    color="Sales",
    color_continuous_scale="Viridis",
    title="Top Products",
    template="plotly_dark" if theme == "Dark" else "plotly"
)
fig_top_products.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig_top_products, use_container_width=True)

# -------------------------------
# Sales by Country
# -------------------------------
st.subheader("🌍 Sales by Country")
country_sales = filtered_df.groupby("Country")["Sales"].sum().reset_index()
col_map, col_bar = st.columns([2, 1])
with col_map:
    fig_map = px.choropleth(
        country_sales,
        locations="Country",
        locationmode="country names",
        color="Sales",
        hover_name="Country",
        color_continuous_scale="OrRd",
        title="Sales Distribution",
        template="plotly_dark" if theme == "Dark" else "plotly"
    )
    st.plotly_chart(fig_map, use_container_width=True)
with col_bar:
    top_countries = country_sales.nlargest(10, "Sales")
    fig_bar = px.bar(
        top_countries,
        x="Sales",
        y="Country",
        orientation="h",
        text="Sales",
        color="Sales",
        color_continuous_scale="Plasma",
        title="Top Countries",
        template="plotly_dark" if theme == "Dark" else "plotly"
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# -------------------------------
# Customer Segmentation
# -------------------------------
st.subheader("👥 Customer Segmentation")
customer_sales = filtered_df.groupby("CustomerID")["InvoiceDate"].nunique().reset_index()
customer_sales.rename(columns={"InvoiceDate": "PurchaseCount"}, inplace=True)
customer_sales["Segment"] = customer_sales["PurchaseCount"].apply(lambda x: "Returning" if x > 1 else "New")
segmentation = customer_sales["Segment"].value_counts().reset_index()
segmentation.columns = ["Segment", "Count"]
fig_segment = px.pie(
    segmentation,
    values="Count",
    names="Segment",
    title="Customer Segments",
    hole=0.5,
    template="plotly_dark" if theme == "Dark" else "plotly"
)
st.plotly_chart(fig_segment, use_container_width=True)

# -------------------------------
# Sales by Weekday
# -------------------------------
st.subheader("📊 Sales by Weekday")
filtered_df['Weekday'] = filtered_df['InvoiceDate'].dt.day_name()
weekday_sales = filtered_df.groupby('Weekday')['Sales'].sum().reindex(
    ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
).reset_index()
fig_weekday = px.bar(
    weekday_sales,
    x='Weekday',
    y='Sales',
    text='Sales',
    color='Sales',
    color_continuous_scale="Blues",
    title="Sales by Weekday",
    template="plotly_dark" if theme == "Dark" else "plotly"
)
st.plotly_chart(fig_weekday, use_container_width=True)

# -------------------------------
# Raw Data & Download
# -------------------------------
st.markdown("### 📂 Raw Data Preview")
st.dataframe(filtered_df.head(100).style.background_gradient(cmap='Blues'))

st.download_button(
    label="📥 Download Filtered Data",
    data=filtered_df.to_csv(index=False).encode('utf-8'),
    file_name="filtered_data.csv",
    mime="text/csv"
)

st.markdown("---")
st.markdown("<p style='text-align:center; color: gray;'>💡 Designed & Developed by Pranav Upasani</p>", unsafe_allow_html=True)
