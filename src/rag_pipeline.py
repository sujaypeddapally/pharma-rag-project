
from langchain_core.prompts import ChatPromptTemplate
from src.retriever import retrieve_relevant_chunks
from src.llm import get_llm


def answer_question(question, vector_store):

    # Step 1: Retrieve relevant chunks
    retrieved_chunks = retrieve_relevant_chunks(
        vector_store,
        question,
        k=4
    )

    if not retrieved_chunks:
        return {
            "answer": "No relevant information was found.",
            "sources": []
        }

    # Step 2: Prepare context
    context_parts = []

    for chunk in retrieved_chunks:
        source = chunk.metadata.get("source", "Unknown")
        page = chunk.metadata.get("page", "Unknown")

        context_parts.append(
            f"Source: {source}, Page: {page}\n"
            f"{chunk.page_content}"
        )

    context = "\n\n".join(context_parts)

    # Step 3: Define the prompt
    prompt = ChatPromptTemplate.from_template("""
    You are a pharmaceutical document assistant.

    Answer the user's question using ONLY the
    provided document context.

    Rules:
    1. Do not invent medical information.
    2. If information is missing, say so.
    3. Clearly distinguish information from the documents
       from any uncertainty.
    4. Mention the PDF filename and page number
       supporting your answer.
    5. Do not provide personalized medical advice.

    DOCUMENT CONTEXT:
    {context}

    USER QUESTION:
    {question}

    ANSWER:
    """)

    # Step 4: Generate answer
    llm = get_llm()

    chain = prompt | llm

    response = chain.invoke({
        "context": context,
        "question": question
    })

    # Step 5: Return answer and sources
    sources = [
        {
            "file": chunk.metadata.get("source"),
            "page": chunk.metadata.get("page")
        }
        for chunk in retrieved_chunks
    ]

    return {
        "answer": response.content,
        "sources": sources
    }
