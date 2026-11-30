
import streamlit as st
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Pharma Intelligence",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        background-color: #f7f9fc;
    }

    .block-container {
        padding-top: 2rem;
    }

    .main-title {
        font-size: 32px;
        font-weight: 700;
        color: #16324f;
    }

    .subtitle {
        color: #64748b;
        font-size: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e5eaf1;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("💊 Pharma Intelligence")
    st.caption("Sales Decision Support System")
    st.divider()

    st.markdown("### Navigation")
    st.page_link("app.py", label="Dashboard",
                 icon="🏠")
    st.page_link("pages/2_Document_Chat.py",
                 label="Document Chat", icon="📄")
    st.page_link("pages/3_Sales_Analysis.py",
                 label="Sales Analysis", icon="📊")

    st.divider()
    st.caption("Version 1.0 | Development")

# Main heading
st.markdown(
    '<div class="main-title">Pharmaceutical Sales Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Monitor pharmaceutical sales '
    'and access document intelligence in one place.</div>',
    unsafe_allow_html=True
)

st.write("")

# Status
st.info(
    "Development mode: Connect your sales dataset "
    "and pharmaceutical knowledge base to activate analytics."
)

# KPI cards
st.subheader("Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Quantity", "Not loaded")
col2.metric("Medicines", "Not loaded")
col3.metric("ATC Categories", "Not loaded")
col4.metric("Date Range", "Not loaded")

st.write("")

# Main content
left, right = st.columns([1.5, 1])

with left:
    st.subheader("Sales Performance")
    st.markdown(
        "Sales visualizations will appear here "
        "after connecting the CSV dataset."
    )

    st.empty()

with right:
    st.subheader("Knowledge Base")
    st.markdown(
        "Upload pharmaceutical documents to build "
        "your searchable knowledge base."
    )

    st.page_link(
        "pages/2_Document_Chat.py",
        label="Open Document Chat",
        icon="📄"
    )

st.divider()

st.subheader("System Modules")

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("### 📊 Sales Analytics")
    st.write("Analyse medicine-wise and category-wise sales.")

with c2:
    st.markdown("### 📚 Document Intelligence")
    st.write("Retrieve pharmaceutical information from PDFs.")

with c3:
    st.markdown("### 🤖 AI Assistant")
    st.write("Combine sales analysis and document knowledge.")

st.caption(
    "Pharma Intelligence | AI-powered decision support"
)
