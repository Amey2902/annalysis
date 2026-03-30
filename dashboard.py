import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="Banking Dashboard 💰", layout="wide", page_icon="💰")

# Custom CSS for styling
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #1e3c72, #2a5298);
        border-radius: 12px;
        padding: 20px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    .metric-value { font-size: 2rem; font-weight: bold; }
    .metric-label { font-size: 0.9rem; opacity: 0.85; }
    .stMetric {
        background: linear-gradient(135deg, #1e3c72, #2a5298) !important;
        border-radius: 10px;
        padding: 10px;
    }
    [data-testid="stMetricLabel"] { color: #ffffff !important; font-size: 0.85rem; }
    [data-testid="stMetricValue"] { color: #FFD700 !important; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# -------------------------------
# TITLE
# -------------------------------
st.title("💰 Banking Analytics Dashboard")
st.markdown("---")

# -------------------------------
# LOAD & CLEAN DATA
# -------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("banking_dataset_large.csv")
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.dropna().drop_duplicates()
    df['Month'] = df['Date'].dt.to_period('M').astype(str)
    df['Year'] = df['Date'].dt.year
    return df

df = load_data()

# -------------------------------
# SIDEBAR FILTERS
# -------------------------------
st.sidebar.image("https://img.icons8.com/fluency/96/bank.png", width=80)
st.sidebar.title("🔎 Filters")

gender = st.sidebar.multiselect(
    "Gender",
    options=df['Gender'].unique(),
    default=df['Gender'].unique()
)

age_range = st.sidebar.slider(
    "Age Range",
    int(df['Age'].min()),
    int(df['Age'].max()),
    (25, 60)
)

transaction_type = st.sidebar.multiselect(
    "Transaction Type",
    df['Transaction_Type'].unique(),
    default=df['Transaction_Type'].unique()
)

balance_range = st.sidebar.slider(
    "Account Balance Range",
    float(df['Account_Balance'].min()),
    float(df['Account_Balance'].max()),
    (float(df['Account_Balance'].min()), float(df['Account_Balance'].max()))
)

# -------------------------------
# APPLY FILTERS
# -------------------------------
filtered_df = df[
    (df['Gender'].isin(gender)) &
    (df['Age'].between(age_range[0], age_range[1])) &
    (df['Transaction_Type'].isin(transaction_type)) &
    (df['Account_Balance'].between(balance_range[0], balance_range[1]))
]

st.sidebar.markdown(f"**{len(filtered_df):,}** records selected")
    
# -------------------------------
# KPI CARDS
# -------------------------------
st.subheader("📊 Key Metrics")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Balance 💰", f"${filtered_df['Account_Balance'].sum():,.0f}")
col2.metric("Avg Transaction 💳", f"${filtered_df['Transaction_Amount'].mean():,.2f}")
col3.metric("Max Transaction 🚨", f"${filtered_df['Transaction_Amount'].max():,.2f}")
col4.metric("Total Transactions", f"{len(filtered_df):,}")
col5.metric("Fraud Risk Cases ⚠️", f"{len(filtered_df[(filtered_df['Transaction_Amount'] > 8000) & (filtered_df['Account_Balance'] < 2000)]):,}")

st.markdown("---")

# -------------------------------
# ROW 1: Transaction Distribution + Type Breakdown
# -------------------------------
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("💸 Transaction Amount Distribution")
    fig1 = px.histogram(
        filtered_df, x='Transaction_Amount', nbins=50,
        color='Transaction_Type',
        color_discrete_sequence=px.colors.qualitative.Vivid,
        title="Transaction Distribution by Type",
        template="plotly_dark",
        opacity=0.85
    )
    fig1.update_layout(bargap=0.05, legend_title="Type")
    st.plotly_chart(fig1, use_container_width=True)

with col_b:
    st.subheader("🥧 Transaction Type Breakdown")
    type_counts = filtered_df['Transaction_Type'].value_counts().reset_index()
    type_counts.columns = ['Transaction_Type', 'Count']
    fig2 = px.pie(
        type_counts, names='Transaction_Type', values='Count',
        color_discrete_sequence=px.colors.qualitative.Bold,
        hole=0.45,
        title="Share of Each Transaction Type",
        template="plotly_dark"
    )
    fig2.update_traces(textposition='outside', textinfo='percent+label')
    st.plotly_chart(fig2, use_container_width=True)

# -------------------------------
# ROW 2: Balance vs Age + Gender Spending
# -------------------------------
col_c, col_d = st.columns(2)

with col_c:
    st.subheader("🎯 Balance vs Age")
    avg_by_age = filtered_df.groupby(['Age', 'Transaction_Type'])['Account_Balance'].mean().reset_index()
    fig3 = px.line(
        avg_by_age, x='Age', y='Account_Balance',
        color='Transaction_Type',
        color_discrete_sequence=px.colors.qualitative.Vivid,
        title="Avg Account Balance by Age & Transaction Type",
        template="plotly_dark",
        markers=True
    )
    fig3.update_traces(line_width=2, marker_size=5)
    fig3.update_xaxes(title="Age")
    fig3.update_yaxes(title="Avg Balance ($)")
    st.plotly_chart(fig3, use_container_width=True)

with col_d:
    st.subheader("👥 Avg Spending by Gender & Type")
    gender_type = filtered_df.groupby(['Gender', 'Transaction_Type'])['Transaction_Amount'].mean().reset_index()
    fig4 = px.bar(
        gender_type, x='Transaction_Type', y='Transaction_Amount',
        color='Gender',
        barmode='group',
        color_discrete_sequence=['#FF6B9D', '#4ECDC4'],
        title="Average Transaction Amount by Gender & Type",
        template="plotly_dark",
        text_auto='.2f'
    )
    fig4.update_traces(textposition='outside')
    st.plotly_chart(fig4, use_container_width=True)

# -------------------------------
# ROW 3: Time Series + Monthly Volume
# -------------------------------
st.subheader("📈 Balance & Transaction Trends Over Time")

col_e, col_f = st.columns(2)

with col_e:
    monthly_balance = filtered_df.groupby('Month')['Account_Balance'].mean().reset_index()
    fig5 = px.line(
        monthly_balance, x='Month', y='Account_Balance',
        title="Average Balance Over Time",
        template="plotly_dark",
        markers=True,
        color_discrete_sequence=['#00D4FF']
    )
    fig5.update_traces(line_width=3, marker_size=7)
    fig5.update_xaxes(tickangle=45, title="Month")
    fig5.update_yaxes(title="Avg Balance ($)")
    st.plotly_chart(fig5, use_container_width=True)

with col_f:
    monthly_vol = filtered_df.groupby('Month')['Transaction_Amount'].sum().reset_index()
    fig6 = px.bar(
        monthly_vol, x='Month', y='Transaction_Amount',
        title="Total Transaction Volume by Month",
        template="plotly_dark",
        color_discrete_sequence=['#7B61FF']
    )
    fig6.update_xaxes(tickangle=45, title="Month")
    fig6.update_yaxes(title="Total Amount ($)")
    st.plotly_chart(fig6, use_container_width=True)

# -------------------------------
# ROW 4: Age Distribution + Balance Boxplot
# -------------------------------
col_g, col_h = st.columns(2)

with col_g:
    st.subheader("🎂 Age Distribution by Gender")
    age_gender = filtered_df.groupby(['Age', 'Gender']).size().reset_index(name='Count')
    fig7 = px.bar(
        age_gender, x='Age', y='Count', color='Gender',
        barmode='group',
        color_discrete_sequence=['#FF6B9D', '#4ECDC4'],
        title="Customer Count by Age & Gender",
        template="plotly_dark"
    )
    fig7.update_xaxes(title="Age")
    fig7.update_yaxes(title="Number of Customers")
    st.plotly_chart(fig7, use_container_width=True)

with col_h:
    st.subheader("📦 Avg Balance by Transaction Type")
    avg_balance = filtered_df.groupby('Transaction_Type')['Account_Balance'].mean().reset_index()
    fig8 = px.bar(
        avg_balance, x='Transaction_Type', y='Account_Balance',
        color='Transaction_Type',
        color_discrete_sequence=px.colors.qualitative.Vivid,
        title="Average Account Balance per Transaction Type",
        template="plotly_dark",
        text_auto='.0f'
    )
    fig8.update_traces(textposition='outside')
    fig8.update_yaxes(title="Avg Balance ($)")
    fig8.update_xaxes(title="Transaction Type")
    st.plotly_chart(fig8, use_container_width=True)

# -------------------------------
# ROW 5: Heatmap - Avg Transaction by Age Group & Type
# -------------------------------
st.subheader("🔥 Heatmap: Avg Transaction by Age Group & Type")

filtered_df['Age_Group'] = pd.cut(
    filtered_df['Age'], bins=[0, 25, 35, 45, 55, 65, 100],
    labels=['<25', '25-35', '35-45', '45-55', '55-65', '65+']
)
heatmap_data = filtered_df.groupby(['Age_Group', 'Transaction_Type'])['Transaction_Amount'].mean().unstack(fill_value=0)

fig9 = px.imshow(
    heatmap_data,
    color_continuous_scale='RdYlGn',
    title="Average Transaction Amount — Age Group vs Transaction Type",
    template="plotly_dark",
    text_auto='.0f',
    aspect='auto'
)
st.plotly_chart(fig9, use_container_width=True)

# -------------------------------
# FRAUD DETECTION
# -------------------------------
st.markdown("---")
st.subheader("⚠️ Fraud Detection")

fraud = filtered_df[
    (filtered_df['Transaction_Amount'] > 8000) &
    (filtered_df['Account_Balance'] < 2000)
]

col_i, col_j = st.columns(2)

with col_i:
    if fraud.empty:
        st.success("✅ No suspicious transactions found")
    else:
        st.warning(f"⚠️ {len(fraud)} suspicious transactions detected")
        st.dataframe(fraud.style.highlight_max(axis=0, color='#ff4b4b'), use_container_width=True)

with col_j:
    fraud_by_type = filtered_df.copy()
    fraud_by_type['Is_Fraud'] = (
        (fraud_by_type['Transaction_Amount'] > 8000) &
        (fraud_by_type['Account_Balance'] < 2000)
    )
    fraud_summary = fraud_by_type.groupby('Transaction_Type')['Is_Fraud'].sum().reset_index()
    fraud_summary.columns = ['Transaction_Type', 'Fraud_Count']
    fig10 = px.bar(
        fraud_summary, x='Transaction_Type', y='Fraud_Count',
        color='Fraud_Count',
        color_continuous_scale='Reds',
        title="Fraud Cases by Transaction Type",
        template="plotly_dark",
        text_auto=True
    )
    st.plotly_chart(fig10, use_container_width=True)

# -------------------------------
# DOWNLOAD + DATA PREVIEW
# -------------------------------
st.markdown("---")
col_k, col_l = st.columns([1, 3])

with col_k:
    st.subheader("⬇️ Download")
    st.download_button(
        label="Download Filtered CSV",
        data=filtered_df.to_csv(index=False),
        file_name="filtered_banking_data.csv",
        mime="text/csv"
    )

with col_l:
    st.subheader("📄 Data Preview")
    st.dataframe(
        filtered_df.head(20).style.background_gradient(cmap='Blues', subset=['Account_Balance', 'Transaction_Amount']),
        use_container_width=True
    )
