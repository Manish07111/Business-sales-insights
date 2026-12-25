import os
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

folder = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(folder, "sales_data.csv"), parse_dates=["Date"])
df = df.drop_duplicates().dropna()
df["Month"] = df["Date"].dt.month

sales, profit = df["Sales"].sum(), df["Profit"].sum()
monthly = df.groupby("Month")["Sales"].sum()
region = df.groupby("Region")["Sales"].sum().sort_values(ascending=False)
product = df.groupby("Product")[["Sales", "Profit"]].sum().sort_values("Sales", ascending=False)
product["Margin"] = product["Profit"] / product["Sales"] * 100
disc = df.groupby("Discount")[["Sales", "Profit"]].sum()
disc_margin = disc["Profit"] / disc["Sales"] * 100

st.title("Business Sales Insights")
c1, c2, c3 = st.columns(3)
c1.metric("Total Sales", f"Rs {sales/1e7:.2f} Cr")
c2.metric("Total Profit", f"Rs {profit/1e5:.1f} L")
c3.metric("Profit Margin", f"{profit/sales*100:.1f}%")


def chart(data, title, kind="bar"):
    st.subheader(title)
    fig, ax = plt.subplots(figsize=(9, 4))
    data.plot(kind=kind, ax=ax)
    ax.set_xlabel("")
    ax.tick_params(axis="x", rotation=0)
    st.pyplot(fig)
    plt.close(fig)


chart(monthly, "Monthly Sales (month number)", "line")
chart(region, "Sales by Region")
chart(product["Sales"], "Sales by Product")
chart(product["Margin"], "Profit Margin % by Product")
chart(disc_margin, "Profit Margin % by Discount")