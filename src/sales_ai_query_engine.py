
import json
import re

from src.llm import get_llm
from src.sales_analysis import SALES_COLUMNS, get_category_totals


def understand_sales_question(question):
    """
    Uses OpenRouter to understand the user's question.
    Returns a structured intent, not calculated sales figures.
    """

    categories = ", ".join(SALES_COLUMNS)

    prompt = f"""
You are a question-understanding assistant for a pharmaceutical
sales analytics application.

Available ATC categories: {categories}

Understand the user's question and return ONLY valid JSON.

Use one of these intents:
- highest
- lowest
- total
- ranking
- category_total
- compare
- year_total
- unknown

JSON format:
{{
    "intent": "category_total",
    "category": "N02BE",
    "compare_category": null,
    "year": null
}}

Rules:
1. Never calculate or invent sales values.
2. For category questions, identify the correct ATC category.
3. For comparison questions, identify both categories.
4. For yearly questions, identify the year.
5. If the question is unclear, use intent "unknown".
6. Use null for fields that are not needed.
7. Return JSON only.

User question: {question}
"""

    llm = get_llm()
    response = llm.invoke(prompt)

    content = response.content

    if not isinstance(content, str):
        content = str(content)

    # Extract JSON if the model includes extra text.
    match = re.search(r"\{.*\}", content, re.DOTALL)

    if not match:
        raise ValueError("The AI did not return valid JSON.")

    return json.loads(match.group())


def calculate_sales_answer(intent_data, df):
    """
    Uses Pandas to calculate exact answers from the dataset.
    """

    intent = intent_data.get("intent")
    category = intent_data.get("category")
    compare_category = intent_data.get("compare_category")
    year = intent_data.get("year")

    totals = get_category_totals(df)

    if intent == "highest":
        category = totals.idxmax()
        return (
            f"The highest-selling ATC category is {category} "
            f"with recorded sales of {totals[category]:,.2f}."
        )

    elif intent == "lowest":
        category = totals.idxmin()
        return (
            f"The lowest-selling ATC category is {category} "
            f"with recorded sales of {totals[category]:,.2f}."
        )

    elif intent == "total":
        return (
            f"Total recorded sales across the dataset: "
            f"{totals.sum():,.2f}"
        )

    elif intent == "ranking":
        ranking = totals.sort_values(ascending=False)
        lines = ["ATC category sales ranking:"]

        for position, (name, value) in enumerate(
            ranking.items(), start=1
        ):
            lines.append(
                f"{position}. {name}: {value:,.2f}"
            )

        return "\n".join(lines)

    elif intent == "category_total":
        if category not in SALES_COLUMNS:
            return "I could not identify a valid ATC category."

        return (
            f"Total recorded sales for {category}: "
            f"{totals[category]:,.2f}"
        )

    elif intent == "compare":
        if (
            category not in SALES_COLUMNS
            or compare_category not in SALES_COLUMNS
            or category == compare_category
        ):
            return "Please specify two different valid ATC categories."

        return (
            "Sales comparison:\n"
            f"{category}: {totals[category]:,.2f}\n"
            f"{compare_category}: {totals[compare_category]:,.2f}"
        )

    elif intent == "year_total":
        try:
            year = int(year)
        except (TypeError, ValueError):
            return "Please specify a valid year."

        if year not in df["datum"].dt.year.unique():
            return f"No sales records were found for {year}."

        yearly_df = df[df["datum"].dt.year == year]
        yearly_total = yearly_df[SALES_COLUMNS].sum().sum()

        return (
            f"Total recorded sales in {year}: "
            f"{yearly_total:,.2f}"
        )

    return (
        "Sorry, I could not understand that sales question. "
        "Try asking about total sales, category rankings, "
        "comparisons, or yearly sales."
    )


def answer_sales_question_ai(question, df):
    """
    Complete AI-assisted sales question-answering pipeline.
    """

    try:
        intent_data = understand_sales_question(question)
        return calculate_sales_answer(intent_data, df)

    except Exception as error:
        print("Sales AI error:", error)

        return (
            "I could not process your question right now. "
            "Please try again."
        )
