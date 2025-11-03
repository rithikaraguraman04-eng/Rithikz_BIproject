import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Set page configuration
st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load data function
@st.cache_data
def load_data():
    """
    Load data from the specified file path
    """
    try:
        file_path = "C:\\Users\\admin\\Desktop\\train.csv"
        df = pd.read_csv(file_path)
        
        # Convert date columns
        df['Order Date'] = pd.to_datetime(df['Order Date'], format='%d/%m/%Y')
        df['Ship Date'] = pd.to_datetime(df['Ship Date'], format='%d/%m/%Y')
        df['Order Month'] = df['Order Date'].dt.to_period('M')
        df['Order Year'] = df['Order Date'].dt.year
        
        st.success(f"✅ Data loaded successfully from: {file_path}")
        return df
    except FileNotFoundError:
        st.error(f"❌ File not found at: {file_path}")
        st.info("Please check if the file exists at the specified path")
        return None
    except Exception as e:
        st.error(f"❌ Error loading data: {e}")
        return None

def main():
    st.title("📊 Sales Analytics Dashboard")
    st.markdown("---")
    
    # Load data
    df = load_data()
    
    if df is None:
        st.stop()
    
    # Display basic dataset info
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info(f"*Total Records:* {len(df):,}")
    with col2:
        st.info(f"*Date Range:* {df['Order Date'].min().strftime('%Y-%m-%d')} to {df['Order Date'].max().strftime('%Y-%m-%d')}")
    with col3:
        st.info(f"*Data Columns:* {len(df.columns)}")
    
    st.markdown("---")
    
    # Sidebar filters
    st.sidebar.header("🔍 Filters")
    
    # Date range filter
    min_date = df['Order Date'].min()
    max_date = df['Order Date'].max()
    
    start_date = st.sidebar.date_input("Start Date", min_date)
    end_date = st.sidebar.date_input("End Date", max_date)
    
    # Convert to datetime
    start_date = pd.to_datetime(start_date)
    end_date = pd.to_datetime(end_date)
    
    # Filter data based on date selection
    filtered_df = df[(df['Order Date'] >= start_date) & (df['Order Date'] <= end_date)]
    
    # Category filter
    categories = st.sidebar.multiselect(
        "Select Categories",
        options=df['Category'].unique(),
        default=df['Category'].unique()
    )
    filtered_df = filtered_df[filtered_df['Category'].isin(categories)]
    
    # Region filter
    regions = st.sidebar.multiselect(
        "Select Regions",
        options=df['Region'].unique(),
        default=df['Region'].unique()
    )
    filtered_df = filtered_df[filtered_df['Region'].isin(regions)]
    
    # Segment filter
    segments = st.sidebar.multiselect(
        "Select Customer Segments",
        options=df['Segment'].unique(),
        default=df['Segment'].unique()
    )
    filtered_df = filtered_df[filtered_df['Segment'].isin(segments)]
    
    # KPI Metrics
    st.subheader("📈 Key Performance Indicators")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_sales = filtered_df['Sales'].sum()
        st.metric(
            "Total Sales", 
            f"${total_sales:,.2f}",
            delta=f"${total_sales - df['Sales'].sum():,.2f}" if len(filtered_df) != len(df) else None
        )
    
    with col2:
        avg_sale = filtered_df['Sales'].mean()
        overall_avg = df['Sales'].mean()
        st.metric(
            "Average Sale", 
            f"${avg_sale:.2f}",
            delta=f"${avg_sale - overall_avg:.2f}" if len(filtered_df) != len(df) else None
        )
    
    with col3:
        total_orders = filtered_df['Order ID'].nunique()
        st.metric("Total Orders", f"{total_orders:,}")
    
    with col4:
        total_customers = filtered_df['Customer ID'].nunique()
        st.metric("Total Customers", f"{total_customers:,}")
    
    st.markdown("---")
    
    # Charts Row 1 - Sales Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("💰 Sales by Category")
        category_sales = filtered_df.groupby('Category')['Sales'].sum().reset_index()
        fig = px.pie(
            category_sales, 
            values='Sales', 
            names='Category', 
            hole=0.3,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🌎 Sales by Region")
        region_sales = filtered_df.groupby('Region')['Sales'].sum().reset_index()
        fig = px.bar(
            region_sales, 
            x='Region', 
            y='Sales',
            color='Region',
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    # Charts Row 2 - Trends and Segments
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Monthly Sales Trend")
        monthly_sales = filtered_df.groupby(filtered_df['Order Date'].dt.to_period('M'))['Sales'].sum()
        monthly_sales.index = monthly_sales.index.astype(str)
        fig = px.line(
            x=monthly_sales.index, 
            y=monthly_sales.values,
            labels={'x': 'Month', 'y': 'Sales ($)'},
            line_shape='spline'
        )
        fig.update_traces(line=dict(width=4), marker=dict(size=8))
        fig.update_layout(hovermode='x unified')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("👥 Sales by Customer Segment")
        segment_sales = filtered_df.groupby('Segment')['Sales'].sum().reset_index()
        fig = px.bar(
            segment_sales, 
            x='Segment', 
            y='Sales',
            color='Segment',
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Top Performers
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏆 Top 10 Products by Sales")
        top_products = filtered_df.groupby('Product Name')['Sales'].sum().nlargest(10).reset_index()
        fig = px.bar(
            top_products, 
            y='Product Name', 
            x='Sales', 
            orientation='h',
            color='Sales',
            color_continuous_scale='viridis'
        )
        fig.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("⭐ Top 10 Customers by Sales")
        top_customers = filtered_df.groupby('Customer Name')['Sales'].sum().nlargest(10).reset_index()
        fig = px.bar(
            top_customers, 
            y='Customer Name', 
            x='Sales', 
            orientation='h',
            color='Sales',
            color_continuous_scale='plasma'
        )
        fig.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Additional Insights
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🚚 Shipping Mode Distribution")
        ship_mode = filtered_df['Ship Mode'].value_counts().reset_index()
        ship_mode.columns = ['Ship Mode', 'Count']
        fig = px.pie(
            ship_mode, 
            values='Count', 
            names='Ship Mode',
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Sales Amount Distribution")
        fig = px.histogram(
            filtered_df, 
            x='Sales', 
            nbins=30,
            title='Distribution of Individual Sales Amounts'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Data Preview Section
    st.subheader("📋 Data Preview")
    
    # Show filtered data statistics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Filtered Records", f"{len(filtered_df):,}")
    
    with col2:
        st.metric("Records Shown", f"{min(100, len(filtered_df)):,}")
    
    with col3:
        st.metric("Filter Applied", "Yes" if len(filtered_df) != len(df) else "No")
    
    # Data table
    st.dataframe(
        filtered_df.head(100),
        use_container_width=True,
        height=400
    )
    
    # Additional Statistics
    st.subheader("📈 Detailed Statistics")
    
    stat_col1, stat_col2, stat_col3 = st.columns(3)
    
    with stat_col1:
        st.write("*Category Distribution:*")
        category_stats = filtered_df['Category'].value_counts()
        st.dataframe(category_stats)
    
    with stat_col2:
        st.write("*Region Distribution:*")
        region_stats = filtered_df['Region'].value_counts()
        st.dataframe(region_stats)
    
    with stat_col3:
        st.write("*Segment Distribution:*")
        segment_stats = filtered_df['Segment'].value_counts()
        st.dataframe(segment_stats)
    
    # Download button for filtered data
    st.markdown("---")
    st.subheader("💾 Export Data")
    
    csv = filtered_df.to_csv(index=False)
    st.download_button(
        label="📥 Download Filtered Data as CSV",
        data=csv,
        file_name=f"sales_dashboard_export_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
        mime="text/csv",
        help="Download the currently filtered data as a CSV file"
    )

if __name__ == "__main__":
    main()