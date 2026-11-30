
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Sales Analysis",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Pharmaceutical Sales Analysis")

st.caption(
    "Explore medicine sales and ATC category performance."
)

st.info(
    "Upload your pharmaceutical sales CSV to "
    "preview the dataset. Advanced analytics "
    "will be added after data validation."
)

# CSV upload
uploaded_file = st.file_uploader(
    "Upload sales CSV",
    type=["csv"]
)

if uploaded_file is not None:

    df = pd.read_csv(uploaded_file)

    st.success("Dataset uploaded successfully!")

    st.subheader("Dataset Preview")

    st.dataframe(
        df.head(20),
        use_container_width=True
    )

    st.subheader("Dataset Information")

    col1, col2 = st.columns(2)

    col1.metric("Rows", df.shape[0])
    col2.metric("Columns", df.shape[1])

    st.subheader("Column Names")

    st.write(list(df.columns))

    st.subheader("Missing Values")

    missing = df.isnull().sum()

    st.dataframe(
        missing.rename("Missing values"),
        use_container_width=True
    )

else:
    st.warning(
        "Please upload salesdaily.csv or "
        "saleshourly.csv to begin."
    )

st.divider()

st.subheader("Analytics Preview")

st.write(
    "The following analyses will be implemented "
    "after validating the dataset:"
)

st.markdown("""
- Top-selling ATC categories
- Medicine/category-wise sales
- Monthly and yearly sales
- Hourly sales distribution
- Sales comparison
""")
# Sales data loading and analysis functions

from pathlib import Path
import pandas as pd

# Get the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# CSV file paths
DAILY_CSV = BASE_DIR / "data" / "csv-flies" / "salesdaily.csv"
HOURLY_CSV = BASE_DIR / "data" / "csv-flies" / "saleshourly.csv"

# Load datasets
daily_data = pd.read_csv(DAILY_CSV)
hourly_data = pd.read_csv(HOURLY_CSV)