# Business Sales Insights

A Streamlit dashboard that analyses sales data from an uploaded CSV file.

## Features
- Upload a sales CSV and choose the Sales, Profit and Date columns
- Skips duplicate, blank and invalid rows
- Filters and charts by the columns you choose
- Total sales, average sale and profit margin
- Monthly sales and a simple 3-month trend estimate
- Download the cleaned data

## Tools
Python, Pandas, NumPy, Matplotlib, Streamlit

## How to run
```
python -m pip install -r requirements.txt
python -m streamlit run app_any.py
```
Then upload `sales_data.csv`, or your own sales file.

## Input file
- CSV format with at least one number column (sales or amount)
- Profit and Date columns are optional
- The trend estimate needs at least 6 months of dates

## Sample data
`sales_data.csv` contains 2,000 **simulated** orders for 2025.

## Limitations
- CSV files only
- The trend estimate is a straight line and does not learn seasonal patterns

## AI use
This project was developed with help from an AI assistant.
```