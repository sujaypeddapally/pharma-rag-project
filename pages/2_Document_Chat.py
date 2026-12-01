

import streamlit as st
import pymupdf
import hashlib

from langchain_core.documents import Document

from src.text_chunker import split_documents
from src.vector_store import ensure_vector_store
from src.rag_pipeline import answer_question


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


# Load the existing ChromaDB knowledge base
@st.cache_resource
def get_vector_store():
    return ensure_vector_store()


vector_store = get_vector_store()


# Keep track of documents processed during this session
if "processed_uploads" not in st.session_state:
    st.session_state.processed_uploads = set()

if "messages" not in st.session_state:
    st.session_state.messages = []


# -------------------------------
# PDF UPLOAD
# -------------------------------

st.subheader("Upload Pharmaceutical Documents")

uploaded_files = st.file_uploader(
    "Choose PDF files",
    type=["pdf"],
    accept_multiple_files=True
)

if uploaded_files:

    st.write("Selected documents:")

    for file in uploaded_files:
        st.write(f"📄 {file.name}")

    if st.button("Process and Add Documents"):

        for file in uploaded_files:

            pdf_bytes = file.getvalue()

            # Identify the document using its contents
            file_hash = hashlib.sha256(
                pdf_bytes
            ).hexdigest()

            if file_hash in st.session_state.processed_uploads:
                st.info(f"{file.name} is already processed.")
                continue

            try:
                documents = []

                # Read PDF directly from uploaded bytes
                pdf = pymupdf.open(
                    stream=pdf_bytes,
                    filetype="pdf"
                )

                for page_number, page in enumerate(pdf, start=1):

                    page_text = page.get_text("text").strip()

                    if page_text:
                        documents.append(
                            Document(
                                page_content=page_text,
                                metadata={
                                    "source": file.name,
                                    "page": page_number,
                                    "document_hash": file_hash
                                }
                            )
                        )

                pdf.close()

                if not documents:
                    st.warning(
                        f"No readable text found in {file.name}. "
                        "Scanned PDFs may require OCR."
                    )
                    continue

                # Split extracted text into chunks
                chunks = split_documents(documents)

                # Generate unique IDs for the chunks
                chunk_ids = []

                for chunk in chunks:

                    unique_text = (
                        f"{file_hash}-"
                        f"{chunk.metadata['page']}-"
                        f"{chunk.page_content}"
                    )

                    chunk_id = hashlib.sha256(
                        unique_text.encode("utf-8")
                    ).hexdigest()

                    chunk_ids.append(chunk_id)

                # Add new chunks to the existing ChromaDB
                vector_store.add_documents(
                    documents=chunks,
                    ids=chunk_ids
                )

                st.session_state.processed_uploads.add(file_hash)

                st.success(
                    f"{file.name} processed successfully! "
                    f"{len(chunks)} chunks added."
                )

            except Exception as e:
                st.error(f"Error processing {file.name}: {e}")


st.divider()


# -------------------------------
# CHAT INTERFACE
# -------------------------------

st.subheader("Ask Your Pharmaceutical Question")


# Display previous conversations
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if message.get("sources"):
            st.caption("Sources:")

            for source in message["sources"]:
                st.write(
                    f"📄 {source['file']} — Page {source['page']}"
                )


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

        with st.spinner("Searching documents and generating answer..."):

            try:

                result = answer_question(
                    question,
                    vector_store
                )

                answer = result["answer"]
                sources = result["sources"]

                st.write(answer)

                if sources:
                    st.caption("Retrieved document sources:")

                    for source in sources:
                        st.write(
                            f"📄 {source['file']} — Page {source['page']}"
                        )

                else:
                    st.warning(
                        "No supporting document sources were returned."
                    )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as e:

                st.error(
                    f"Unable to generate an answer: {e}"
                )
