import os
import calendar
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Sales Analytics Dashboard", layout="wide")

# 1. Load and clean
folder = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(folder, "sales_data.csv"), parse_dates=["Date"])
df = df.drop_duplicates().dropna()
df["Month"] = df["Date"].dt.month

# 2. Filters
st.sidebar.header("Filters")
for column in ["Region", "Category", "Product"]:
    options = sorted(df[column].unique())
    picked = st.sidebar.multiselect(column, options, default=options)
    df = df[df[column].isin(picked)]
if df.empty:
    st.warning("No data for this selection. Please change the filters.")
    st.stop()

# 3. Key numbers
sales, profit = df["Sales"].sum(), df["Profit"].sum()
st.title("Sales Analytics and Forecasting Dashboard")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", f"Rs {sales/1e5:,.1f} L")
c2.metric("Total Profit", f"Rs {profit/1e5:,.1f} L")
c3.metric("Profit Margin", f"{profit/sales*100:.1f}%")
c4.metric("Orders", f"{len(df):,}")


def chart(data, title, ylabel, kind="bar"):
    st.subheader(title)
    fig, ax = plt.subplots(figsize=(8, 4))
    data.plot(kind=kind, ax=ax)
    ax.set_xlabel("")
    ax.set_ylabel(ylabel)
    ax.tick_params(axis="x", rotation=0)
    st.pyplot(fig)
    plt.close(fig)


monthly = df.groupby("Month")["Sales"].sum().reindex(range(1, 13), fill_value=0) / 1e5
names = [calendar.month_abbr[m] for m in monthly.index]
tab1, tab2, tab3 = st.tabs(["Overview", "Products and Discounts", "Forecast"])

with tab1:
    left, right = st.columns(2)
    with left:
        chart(pd.Series(monthly.values, index=names), "Monthly Sales", "Rs lakh", "line")
    with right:
        chart(df.groupby("Region")["Sales"].sum().sort_values(ascending=False) / 1e5,
              "Sales by Region", "Rs lakh")

with tab2:
    product = df.groupby("Product")[["Sales", "Profit"]].sum()
    product["Margin %"] = product["Profit"] / product["Sales"] * 100
    disc = df.groupby("Discount")[["Sales", "Profit"]].sum()
    disc_margin = disc["Profit"] / disc["Sales"] * 100
    disc_margin.index = [f"{d:.0%}" for d in disc_margin.index]
    left, right = st.columns(2)
    with left:
        chart(product["Margin %"].sort_values(ascending=False), "Margin by Product", "%")
    with right:
        chart(disc_margin, "Margin by Discount", "%")
    st.dataframe(product.sort_values("Sales", ascending=False).round(1))
    st.download_button("Download filtered data", df.to_csv(index=False), "filtered_sales.csv")

# 4. Forecast: test two simple methods on Oct-Dec, using Jan-Sep to learn
with tab3:
    x, y = np.arange(1, 13), monthly.values
    train_x, train_y, test_x, test_y = x[:9], y[:9], x[9:], y[9:]
    trend = np.polyfit(train_x, train_y, 1)
    errors = {
        "Average": np.mean(np.abs(test_y - train_y.mean())),
        "Linear trend": np.mean(np.abs(test_y - np.polyval(trend, test_x))),
    }
    best = min(errors, key=errors.get)
    future_x = np.arange(13, 16)
    if best == "Average":
        future = np.repeat(y.mean(), 3)
    else:
        future = np.polyval(np.polyfit(x, y, 1), future_x)

    st.subheader("Model comparison (average error on Oct to Dec)")
    st.table(pd.DataFrame({"Error (Rs lakh)": errors}).round(1))
    st.write(f"Lower error: **{best}**")
    chart(pd.Series(future, index=["Jan (next)", "Feb (next)", "Mar (next)"]),
          "Forecast for next 3 months", "Rs lakh")
    st.info("This is a basic forecast from one year of simulated data, so it cannot learn "
            "yearly seasons. Real data of 2-3 years would be needed.")