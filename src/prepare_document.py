
from document_loader import load_pdfs
from text_chunker import split_documents
from vector_store import create_vector_store


# STEP 1: Load PDFs
documents = load_pdfs()

print("\nTotal pages extracted:", len(documents))


# STEP 2: Split into chunks
chunks = split_documents(documents)

print("Total chunks created:", len(chunks))


# STEP 3: Create vector database
vector_store = create_vector_store(chunks)

print("\nVector database created successfully!")


# STEP 4: Test similarity search
question = "What are the side effects of ibuprofen?"

results = vector_store.similarity_search(
    question,
    k=3
)

print("\nRetrieved document sections:")

for result in results:

    print("\nSource:", result.metadata["source"])
    print("Page:", result.metadata["page"])
    print("Content:", result.page_content[:300])
    print("-" * 50)
