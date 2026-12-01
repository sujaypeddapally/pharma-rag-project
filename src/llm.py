
import streamlit as st
from langchain_openai import ChatOpenAI


def get_llm():
    api_key = st.secrets["OPENROUTER_API_KEY"]
    model_name = st.secrets.get(
        "OPENROUTER_MODEL",
        "openrouter/free"
    )

    llm = ChatOpenAI(
        model=model_name,
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        temperature=0
    )

    return llm
