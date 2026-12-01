
from src.sales_analysis import load_weekly_sales
from src.sales_ai_query_engine import answer_sales_question_ai


def main():
    df = load_weekly_sales()

    print("Pharmaceutical Sales AI")
    print("Type 'exit' to stop.")

    while True:
        question = input("\nAsk a sales question: ")

        if question.lower().strip() == "exit":
            print("Goodbye!")
            break

        answer = answer_sales_question_ai(question, df)

        print("\nAI ANSWER:")
        print(answer)


if __name__ == "__main__":
    main()
