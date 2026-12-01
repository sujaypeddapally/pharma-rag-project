

import streamlit as st
import pandas as pd
import plotly.express as px

from src.sales_analysis import (
    load_weekly_sales,
    get_category_totals,
    get_category_ranking,
    get_weekly_totals,
    get_sales_summary
)

from src.sales_ai_query_engine import answer_sales_question_ai


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Pharmaceutical Sales Analysis",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Pharmaceutical Sales Intelligence")

st.caption(
    "Analyse weekly pharmaceutical sales "
    "and ATC category performance."
)


# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

@st.cache_data
def load_data():
    return load_weekly_sales()


try:
    df = load_data()
    summary = get_sales_summary(df)

except Exception as e:
    st.error(f"Unable to load sales dataset: {e}")
    st.stop()


# --------------------------------------------------
# KPI METRICS
# --------------------------------------------------

st.subheader("Sales Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Recorded Sales",
    f"{summary['total_recorded_sales']:,.2f}"
)

col2.metric(
    "Weekly Records",
    summary["total_weeks"]
)

col3.metric(
    "Highest Category",
    summary["highest_category"]
)

col4.metric(
    "Lowest Category",
    summary["lowest_category"]
)

st.caption(
    f"Dataset period: "
    f"{summary['start_date'].date()} to "
    f"{summary['end_date'].date()}"
)

st.divider()


# --------------------------------------------------
# CATEGORY-WISE SALES ANALYSIS
# --------------------------------------------------

st.subheader("ATC Category Performance")

category_totals = get_category_totals(df)
ranking = get_category_ranking(df)

col1, col2 = st.columns([3, 2])

with col1:

    fig = px.bar(
        category_totals.reset_index(),
        x="index",
        y=0,
        title="Total Recorded Sales by ATC Category",
        labels={
            "index": "ATC Category",
            "0": "Recorded Sales"
        },
        text_auto=".2s"
    )

    fig.update_layout(
        xaxis_title="ATC Category",
        yaxis_title="Recorded Sales"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with col2:

    st.markdown("**Category Ranking**")

    st.dataframe(
        ranking,
        use_container_width=True
    )


st.divider()


# --------------------------------------------------
# WEEKLY SALES TREND
# --------------------------------------------------

st.subheader("Weekly Sales Trend")

weekly_data = get_weekly_totals(df)

fig_weekly = px.line(
    weekly_data,
    x="datum",
    y="Total Sales",
    title="Total Recorded Sales Over Time",
    markers=True
)

fig_weekly.update_layout(
    xaxis_title="Week",
    yaxis_title="Recorded Sales"
)

st.plotly_chart(
    fig_weekly,
    use_container_width=True
)


st.divider()


# --------------------------------------------------
# CATEGORY-SPECIFIC WEEKLY TREND
# --------------------------------------------------

st.subheader("Explore Individual ATC Categories")

category = st.selectbox(
    "Select an ATC category",
    options=[
        "M01AB",
        "M01AE",
        "N02BA",
        "N02BE",
        "N05B",
        "N05C",
        "R03",
        "R06"
    ]
)

fig_category = px.line(
    df,
    x="datum",
    y=category,
    title=f"Weekly Sales Trend: {category}",
    markers=True
)

fig_category.update_layout(
    xaxis_title="Week",
    yaxis_title="Recorded Sales"
)

st.plotly_chart(
    fig_category,
    use_container_width=True
)


st.divider()


# --------------------------------------------------
# AI SALES ASSISTANT
# --------------------------------------------------

st.subheader("🤖 AI Sales Assistant")

st.write(
    "Ask questions about sales performance, "
    "ATC categories, rankings and yearly sales."
)

st.caption(
    "Examples: Which category performed best? "
    "Compare N02BE and N05B. What were sales in 2018?"
)


# Store conversation history
if "sales_chat_history" not in st.session_state:
    st.session_state.sales_chat_history = []


# Display previous questions and answers
for chat in st.session_state.sales_chat_history:

    with st.chat_message("user"):
        st.write(chat["question"])

    with st.chat_message("assistant"):
        st.write(chat["answer"])


# Question input
question = st.chat_input(
    "Ask your pharmaceutical sales question..."
)


if question:

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):

        with st.spinner("Understanding your question..."):

            answer = answer_sales_question_ai(
                question,
                df
            )

        st.write(answer)

    # Save conversation
    st.session_state.sales_chat_history.append(
        {
            "question": question,
            "answer": answer
        }
    )


# Clear conversation button
if st.session_state.sales_chat_history:

    if st.button("Clear Chat"):
        st.session_state.sales_chat_history = []
        st.rerun()


st.divider()


# --------------------------------------------------
# DATASET PREVIEW
# --------------------------------------------------

st.subheader("Weekly Dataset")

with st.expander("View dataset"):

    st.dataframe(
        df,
        use_container_width=True
    )

    st.write("Dataset shape:", df.shape)

    st.write("Missing values:")

    st.dataframe(
        df.isnull().sum().rename("Missing Values")
    )
