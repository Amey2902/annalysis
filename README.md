# 💰 Banking Analytics Dashboard

An interactive banking data analytics dashboard built with Python and Streamlit.

## Features

- Sidebar filters for Gender, Age, Transaction Type, and Account Balance
- KPI cards — Total Balance, Avg Transaction, Max Transaction, Total Records, Fraud Risk Count
- 10 interactive Plotly charts including trends, distributions, heatmap, and fraud analysis
- Fraud detection section flagging suspicious transactions
- Download filtered data as CSV

## Charts Included

- Transaction Amount Distribution (by type)
- Transaction Type Breakdown (donut chart)
- Avg Balance by Age (line chart)
- Avg Spending by Gender & Type (grouped bar)
- Balance & Transaction Trends Over Time
- Age Distribution by Gender
- Avg Balance by Transaction Type
- Heatmap — Avg Transaction by Age Group & Type
- Fraud Cases by Transaction Type

## Tech Stack

- Python
- Pandas
- Streamlit
- Plotly

## Dataset

CSV file with columns: `Customer_ID`, `Age`, `Gender`, `Account_Balance`, `Transaction_Amount`, `Transaction_Type`, `Date`
