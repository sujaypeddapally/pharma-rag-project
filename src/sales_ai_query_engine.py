
import re
import json
import pandas as pd

from src.sales_analysis import (
    SALES_COLUMNS,
    get_category_totals
)

from src.llm import get_llm


# --------------------------------------------------
# ATC CATEGORY DESCRIPTIONS
# --------------------------------------------------

CATEGORY_DESCRIPTIONS = {
    "M01AB": "Acetic acid derivatives and related substances",
    "M01AE": "Propionic acid derivatives",
    "N02BA": "Salicylic acid and derivatives",
    "N02BE": "Anilides",
    "N05B": "Anxiolytics",
    "N05C": "Hypnotics and sedatives",
    "R03": "Drugs for obstructive airway diseases",
    "R06": "Antihistamines for systemic use"
}


# --------------------------------------------------
# STEP 1: UNDERSTAND THE USER'S QUESTION
# --------------------------------------------------

def understand_sales_question(question):

    categories = ", ".join(SALES_COLUMNS)

    prompt = f"""
You are an assistant that understands pharmaceutical sales questions.

Available ATC categories:
{categories}

Identify the user's intent and return ONLY valid JSON.

Supported intents:
highest, lowest, total, ranking, bottom,
list_categories, explain_categories, category_description,
category_total, compare, year_total, average, unknown.

Return this JSON structure:
{{
    "intent": "intent_name",
    "category": null,
    "compare_category": null,
    "year": null,
    "start_year": null,
    "end_year": null,
    "limit": null
}}

Rules:
- "top 5 categories" means ranking with limit 5.
- "bottom 3 categories" means bottom with limit 3.
- "average sales" means average.
- "compare R06 and N05C" means compare.
- "description of R06" means category_description.
- "descriptions of all categories" means explain_categories.
- "sales in 2017" means year_total.
- "sales from 2014 to 2018" means total with a year range.
- "total sales" means total.
- Do not invent category codes.

User question: {question}
"""

    llm = get_llm()
    response = llm.invoke(prompt)

    content = response.content

    # Extract JSON from the AI response
    match = re.search(r"\{.*\}", content, re.DOTALL)

    if not match:
        raise ValueError("AI did not return valid JSON")

    intent_data = json.loads(match.group())

    # --------------------------------------------------
    # DETERMINISTIC EXTRACTION
    # Correct category codes and years from the question
    # --------------------------------------------------

    question_upper = question.upper()

    found_categories = [
        category
        for category in SALES_COLUMNS
        if re.search(
            r"\b" + re.escape(category) + r"\b",
            question_upper
        )
    ]

    if found_categories:
        intent_data["category"] = found_categories[0]

    if len(found_categories) >= 2:
        intent_data["compare_category"] = found_categories[1]

    # Extract top/bottom number
    number_match = re.search(
        r"\b(?:TOP|BOTTOM|LOWEST|HIGHEST)\s+(\d+)\b",
        question_upper
    )

    if number_match:
        intent_data["limit"] = int(number_match.group(1))

    # Extract years
    years = re.findall(r"\b20\d{2}\b", question)

    if len(years) >= 2:
        intent_data["start_year"] = int(years[0])
        intent_data["end_year"] = int(years[1])

    elif len(years) == 1:
        intent_data["year"] = int(years[0])

    # Override intent for clear question patterns
    if re.search(r"\bAVERAGE\b", question_upper):
        intent_data["intent"] = "average"

    elif re.search(r"\bDESCRIPTIONS?\b", question_upper):
        if found_categories:
            intent_data["intent"] = "category_description"
        else:
            intent_data["intent"] = "explain_categories"

    elif re.search(r"\bCOMPARE\b|\bCOMPARISON\b", question_upper):
        if len(found_categories) >= 2:
            intent_data["intent"] = "compare"

    elif re.search(r"\bBOTTOM\b", question_upper):
        intent_data["intent"] = "bottom"

    elif re.search(r"\bTOP\b|\bRANKING\b", question_upper):
        intent_data["intent"] = "ranking"

    elif re.search(r"\bLIST\b.*\bCATEGORIES\b", question_upper):
        intent_data["intent"] = "list_categories"

    elif found_categories and re.search(
        r"\b(?:SALES|TOTAL)\b",
        question_upper
    ):
        if intent_data.get("intent") not in [
            "average", "compare"
        ]:
            intent_data["intent"] = "category_total"

    return intent_data


# --------------------------------------------------
# STEP 2: CALCULATE THE ANSWER USING PYTHON
# --------------------------------------------------

def calculate_sales_answer(intent_data, df):

    intent = intent_data.get("intent")
    category = intent_data.get("category")
    compare_category = intent_data.get("compare_category")

    year = intent_data.get("year")
    start_year = intent_data.get("start_year")
    end_year = intent_data.get("end_year")

    limit = intent_data.get("limit")

    # Work on a copy so original data is not changed
    filtered_df = df.copy()

    # Convert date column
    filtered_df["datum"] = pd.to_datetime(
        filtered_df["datum"],
        errors="coerce"
    )

    # --------------------------------------------------
    # FILTER BY YEAR OR YEAR RANGE
    # --------------------------------------------------

    if start_year and end_year:

        filtered_df = filtered_df[
            (filtered_df["datum"].dt.year >= start_year)
            & (filtered_df["datum"].dt.year <= end_year)
        ]

    elif year:

        filtered_df = filtered_df[
            filtered_df["datum"].dt.year == year
        ]

    if filtered_df.empty:
        return "No sales records found for the requested period."

    # Calculate total sales for every category
    totals = get_category_totals(filtered_df)

    # --------------------------------------------------
    # LIST ALL CATEGORIES
    # --------------------------------------------------

    if intent == "list_categories":

        return (
            "Available ATC categories:\n"
            + "\n".join(SALES_COLUMNS)
        )

    # --------------------------------------------------
    # EXPLAIN ALL CATEGORIES
    # --------------------------------------------------

    if intent == "explain_categories":

        lines = []

        for code, description in CATEGORY_DESCRIPTIONS.items():
            lines.append(f"{code}: {description}")

        return "\n".join(lines)

    # --------------------------------------------------
    # EXPLAIN ONE CATEGORY
    # --------------------------------------------------

    if intent == "category_description":

        if category not in CATEGORY_DESCRIPTIONS:
            return "Please specify a valid ATC category."

        return (
            f"{category}: "
            f"{CATEGORY_DESCRIPTIONS[category]}"
        )

    # --------------------------------------------------
    # HIGHEST SALES CATEGORY
    # --------------------------------------------------

    if intent == "highest":

        highest = totals.idxmax()
        value = totals.max()

        return (
            f"Highest sales category: {highest}\n"
            f"Recorded value: {value:,.2f}"
        )

    # --------------------------------------------------
    # LOWEST SALES CATEGORY
    # --------------------------------------------------

    if intent == "lowest":

        lowest = totals.idxmin()
        value = totals.min()

        return (
            f"Lowest sales category: {lowest}\n"
            f"Recorded value: {value:,.2f}"
        )

    # --------------------------------------------------
    # TOTAL SALES
    # --------------------------------------------------

    if intent == "total":

        total = totals.sum()

        return (
            f"Total recorded sales value: {total:,.2f}"
        )

    # --------------------------------------------------
    # TOP N CATEGORIES
    # --------------------------------------------------

    if intent == "ranking":

        ranking = totals.sort_values(ascending=False)

        if limit:
            ranking = ranking.head(limit)

        lines = ["Sales ranking (highest to lowest):"]

        for position, (name, value) in enumerate(
            ranking.items(),
            start=1
        ):
            lines.append(
                f"{position}. {name}: {value:,.2f}"
            )

        return "\n".join(lines)

    # --------------------------------------------------
    # BOTTOM N CATEGORIES
    # --------------------------------------------------

    if intent == "bottom":

        ranking = totals.sort_values(ascending=True)

        if limit:
            ranking = ranking.head(limit)

        lines = ["Sales ranking (lowest to highest):"]

        for position, (name, value) in enumerate(
            ranking.items(),
            start=1
        ):
            lines.append(
                f"{position}. {name}: {value:,.2f}"
            )

        return "\n".join(lines)

    # --------------------------------------------------
    # SALES OF ONE CATEGORY
    # --------------------------------------------------

    if intent == "category_total":

        if category not in SALES_COLUMNS:
            return "Please specify a valid ATC category."

        value = totals[category]

        return (
            f"Total recorded value for {category}: "
            f"{value:,.2f}"
        )

    # --------------------------------------------------
    # COMPARE TWO CATEGORIES
    # --------------------------------------------------

    if intent == "compare":

        if (
            category not in SALES_COLUMNS
            or compare_category not in SALES_COLUMNS
        ):
            return "Please specify two valid ATC categories."

        value1 = totals[category]
        value2 = totals[compare_category]

        difference = abs(value1 - value2)

        if value1 > value2:
            higher = category
        elif value2 > value1:
            higher = compare_category
        else:
            higher = "Both categories have equal recorded values"

        return (
            f"Comparison:\n"
            f"{category}: {value1:,.2f}\n"
            f"{compare_category}: {value2:,.2f}\n"
            f"Difference: {difference:,.2f}\n"
            f"Higher category: {higher}"
        )

    # --------------------------------------------------
    # YEAR TOTAL
    # --------------------------------------------------

    if intent == "year_total":

        total = totals.sum()

        if start_year and end_year:
            period = f"{start_year} to {end_year}"
        elif year:
            period = str(year)
        else:
            period = "the selected period"

        return (
            f"Total recorded sales value for {period}: "
            f"{total:,.2f}"
        )

    # --------------------------------------------------
    # AVERAGE SALES
    # --------------------------------------------------

    if intent == "average":

        if category:

            if category not in SALES_COLUMNS:
                return "Please specify a valid ATC category."

            average = filtered_df[category].mean()

            return (
                f"Average weekly recorded value for {category}: "
                f"{average:,.2f}"
            )

        weekly_totals = filtered_df[SALES_COLUMNS].sum(axis=1)

        average = weekly_totals.mean()

        return (
            "Average weekly combined recorded value "
            f"across all categories: {average:,.2f}"
        )

    # --------------------------------------------------
    # UNKNOWN QUESTION
    # --------------------------------------------------

    return (
        "I could not understand that sales question. "
        "Try asking about total, average, ranking, "
        "comparison, or a specific ATC category."
    )


# --------------------------------------------------
# STEP 3: MAIN FUNCTION USED BY STREAMLIT AND TESTS
# --------------------------------------------------

def answer_sales_question_ai(question, df):

    try:

        intent_data = understand_sales_question(question)

        answer = calculate_sales_answer(
            intent_data,
            df
        )

        return answer

    except Exception as error:

        print("Sales AI error:", error)

        return (
            "I could not process your question right now. "
            "Please try again."
        )
