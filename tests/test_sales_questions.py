
from src.sales_analysis import load_weekly_sales
from src.sales_query_engine import answer_sales_question

df = load_weekly_sales()

questions = [
    "Which ATC category has the highest sales?",
    "Which category has the lowest sales?",
    "What is the total sales?",
    "Compare N02BE and N05B",
    "What are the sales of N02BE?",
    "What were the total sales in 2018?"
]

for question in questions:

    print("\nQuestion:", question)

    answer = answer_sales_question(question, df)

    print("Answer:", answer)
