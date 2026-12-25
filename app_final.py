import io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Sales Analytics Dashboard", layout="wide")
st.title("Sales Analytics Dashboard")
NONE = "(none)"


def stop(message, kind="error"):
    getattr(st, kind)(message)
    st.stop()


def to_number(col):
    """Turn text like 'Rs 1,200' or '$45.50' into numbers."""
    if pd.api.types.is_numeric_dtype(col):
        return col
    text = col.astype(str).str.replace(r"(?i)rs\.?|inr|[₹$€£,%\s]", "", regex=True)
    return pd.to_numeric(text, errors="coerce")


# 1. Read any CSV (different separators and encodings)
file = st.sidebar.file_uploader("Upload a CSV file", type="csv")
if file is None:
    stop("Upload a CSV file that has at least one number column, such as Sales.", "info")

raw = file.getvalue()
df = None
for encoding in ["utf-8-sig", "utf-16", "cp1252", "latin-1"]:
    try:
        df = pd.read_csv(io.BytesIO(raw), sep=None, engine="python", encoding=encoding)
        break
    except Exception:
        continue
if df is None or df.empty:
    stop("This file could not be read, or it is empty.")
df.columns = df.columns.astype(str).str.strip()
df = df.drop_duplicates()

# 2. User chooses the columns (the app guesses first)
columns = list(df.columns)
numeric = [c for c in columns if to_number(df[c]).notna().mean() > 0.8]
if not numeric:
    stop("No number column was found in this file.")


def guess(words, choices):
    for word in words:
        for c in choices:
            if word in c.lower():
                return choices.index(c)
    return 0


st.sidebar.header("Choose columns")
sales_col = st.sidebar.selectbox("Sales / amount", numeric,
                                 index=guess(["sales", "revenue", "amount", "total"], numeric))
profit_choices = [NONE] + numeric
profit_col = st.sidebar.selectbox("Profit (optional)", profit_choices,
                                  index=guess(["profit"], profit_choices))
date_choices = [NONE] + columns
date_col = st.sidebar.selectbox("Date (optional)", date_choices,
                                index=guess(["order date", "date"], date_choices))
day_first = st.sidebar.checkbox("Dates are written day first (25/03/2025)", value=True)

# Columns with a few repeated values are useful for grouping
groups = [c for c in columns if c not in (sales_col, profit_col, date_col)
          and 1 < df[c].nunique() <= 50]
chosen = st.sidebar.multiselect("Group by (up to 4)", groups, default=groups[:3],
                                max_selections=4)

# 3. Clean
data = df[chosen].fillna("Unknown").astype(str)
data["Sales"] = to_number(df[sales_col])
if profit_col != NONE:
    data["Profit"] = to_number(df[profit_col])
if date_col != NONE:
    text = df[date_col].astype(str).str.strip()
    iso = text.str.match(r"\d{4}-\d{1,2}-\d{1,2}").mean() > 0.8
    data["Date"] = pd.to_datetime(text, format="mixed", errors="coerce",
                                  dayfirst=day_first and not iso)
before = len(data)
data = data.dropna()
if data.empty:
    stop("No usable rows. Please check the columns you selected.")
if before > len(data):
    st.warning(f"{before - len(data)} rows with blank or invalid values were skipped.")

# 4. Filters
st.sidebar.header("Filters")
for c in chosen:
    options = sorted(data[c].unique())
    picked = st.sidebar.multiselect(c, options, default=options)
    data = data[data[c].isin(picked)]
if data.empty:
    stop("No data for this selection. Please change the filters.", "warning")

# 5. Key numbers
total = data["Sales"].sum()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", f"{total:,.0f}")
c2.metric("Rows", f"{len(data):,}")
c3.metric("Average Sale", f"{data['Sales'].mean():,.0f}")
if "Profit" in data and total != 0:
    c4.metric("Profit Margin", f"{data['Profit'].sum() / total * 100:.1f}%")


def chart(series, title, kind="bar"):
    st.subheader(title)
    fig, ax = plt.subplots(figsize=(9, 4))
    series.plot(kind=kind, ax=ax)
    ax.set_xlabel("")
    st.pyplot(fig)
    plt.close(fig)


# 6. Charts
for c in chosen:
    result = data.groupby(c)["Sales"].sum().sort_values(ascending=False).head(10)
    chart(result, f"Sales by {c} (top 10)")

if "Date" in data:
    monthly = data.groupby(data["Date"].dt.to_period("M"))["Sales"].sum()
    monthly = monthly.reindex(pd.period_range(monthly.index.min(), monthly.index.max(),
                                              freq="M"), fill_value=0)
    chart(monthly, "Monthly Sales", "line")
    if len(monthly) >= 6:
        x, y = np.arange(len(monthly)), monthly.values
        future = np.polyval(np.polyfit(x, y, 1), np.arange(len(y), len(y) + 3)).clip(min=0)
        index = pd.period_range(monthly.index[-1] + 1, periods=3, freq="M")
        chart(pd.Series(future, index=index), "Trend estimate: next 3 months")
        st.caption("A simple straight-line estimate, not an accurate forecast.")

st.subheader("Data")
st.dataframe(data.head(1000))
st.download_button("Download cleaned data", data.to_csv(index=False), "cleaned_data.csv")