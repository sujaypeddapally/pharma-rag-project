
def retrieve_relevant_chunks(vector_store, question, k=4):

    results = vector_store.similarity_search(
        question,
        k=k
    )

    return results
