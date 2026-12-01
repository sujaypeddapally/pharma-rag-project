from src.vector_store import load_vector_store
from src.rag_pipeline import answer_question

print("Loading pharmaceutical knowledge base...")

vector_store = load_vector_store()

print("Knowledge base loaded successfully!")

while True:
    question = input("\nAsk a pharmaceutical question (or type exit): ")

    if question.lower() == "exit":
        print("Goodbye!")
        break

    result = answer_question(question, vector_store)

    print("\nAI ANSWER:")
    print(result["answer"])

    print("\nSOURCES:")
    for source in result["sources"]:
        print(f"File: {source['file']} | Page: {source['page']}")

    print("-" * 60)