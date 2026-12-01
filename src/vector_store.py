

from pathlib import Path
import hashlib

from langchain_chroma import Chroma

from src.embedding import get_embedding_model
from src.document_loader import load_pdfs
from src.text_chunker import split_documents


BASE_DIR = Path(__file__).resolve().parent.parent
CHROMA_DIR = BASE_DIR / "data" / "chroma_db"


def create_vector_store(chunks):

    embedding_model = get_embedding_model()

    vector_store = Chroma(
        collection_name="pharma_documents",
        embedding_function=embedding_model,
        persist_directory=str(CHROMA_DIR)
    )

    chunk_ids = []

    for chunk in chunks:
        unique_text = (
            f"{chunk.metadata['source']}-"
            f"{chunk.metadata['page']}-"
            f"{chunk.page_content}"
        )

        chunk_id = hashlib.sha256(
            unique_text.encode("utf-8")
        ).hexdigest()

        chunk_ids.append(chunk_id)

    # Avoid inserting duplicate chunks
    vector_store.add_documents(
        documents=chunks,
        ids=chunk_ids
    )

    return vector_store


def load_vector_store():

    embedding_model = get_embedding_model()

    vector_store = Chroma(
        collection_name="pharma_documents",
        embedding_function=embedding_model,
        persist_directory=str(CHROMA_DIR)
    )

    return vector_store



def ensure_vector_store():

    vector_store = load_vector_store()

    document_count = vector_store._collection.count()

    if document_count == 0:

        pdf_folder = BASE_DIR / "data" / "rag_pdfs"
        pdf_files = list(pdf_folder.glob("*.pdf"))

        if not pdf_files:
            print("No bundled PDFs found. Waiting for user uploads.")
            return vector_store

        print("ChromaDB is empty. Preparing pharmaceutical PDFs...")

        documents = load_pdfs()
        chunks = split_documents(documents)

        if not chunks:
            raise ValueError("No readable text found in the PDF documents.")

        vector_store = create_vector_store(chunks)

        print(f"Successfully indexed {len(chunks)} document chunks.")

    else:

        print(f"ChromaDB already contains {document_count} chunks.")

    return vector_store
