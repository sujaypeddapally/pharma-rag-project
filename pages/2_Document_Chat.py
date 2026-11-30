
import streamlit as st

st.set_page_config(
    page_title="Document Chat",
    page_icon="📄",
    layout="wide"
)

st.title("📚 Pharmaceutical Document Intelligence")

st.caption(
    "Upload pharmaceutical PDFs and ask questions "
    "about their contents."
)

st.info(
    "The RAG backend is not connected yet. "
    "This page currently provides the frontend."
)

# Document upload
st.subheader("Upload Pharmaceutical Documents")

uploaded_files = st.file_uploader(
    "Choose PDF files",
    type=["pdf"],
    accept_multiple_files=True
)

if uploaded_files:
    st.success(
        f"{len(uploaded_files)} PDF file(s) selected."
    )

    for file in uploaded_files:
        st.write(f"📄 {file.name}")

st.divider()

# Chat interface
st.subheader("Ask Your Pharmaceutical Question")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input(
    "Ask about medicine uses, precautions, storage..."
)

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        st.info(
            "Your question has been captured. "
            "The document retrieval and LLM backend "
            "will be connected in a later stage."
        )
