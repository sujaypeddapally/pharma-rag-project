import re

from src.sales_analysis import (
    SALES_COLUMNS,
    get_category_totals
)


def answer_sales_question(question, df):

    question = question.upper().strip()

    # Extract ATC category codes from the question
    categories = re.findall(
        r"\b(?:M01AB|M01AE|N02BA|N02BE|N05B|N05C|R03|R06)\b",
        question
    )

    # Extract year, if mentioned
    year_match = re.search(r"\b(2014|2015|2016|2017|2018|2019)\b", question)

    filtered_df = df.copy()

    if year_match:
        year = int(year_match.group(1))
        filtered_df = filtered_df[
            filtered_df["datum"].dt.year == year
        ]

        if filtered_df.empty:
            return f"No sales records found for {year}."

    # 1. Compare two categories
    if "COMPARE" in question and len(categories) >= 2:

        first = categories[0]
        second = categories[1]

        first_total = filtered_df[first].sum()
        second_total = filtered_df[second].sum()

        return (
            f"Sales comparison"
            f"{' for ' + str(year) if year_match else ''}:\n\n"
            f"{first}: {first_total:,.2f}\n"
            f"{second}: {second_total:,.2f}"
        )

    # 2. Highest-selling category
    if any(word in question for word in ["HIGHEST", "TOP", "MOST"]):

        totals = get_category_totals(filtered_df)

        category = totals.idxmax()
        value = totals.max()

        return (
            f"The highest-selling ATC category is {category} "
            f"with recorded sales of {value:,.2f}"
            f"{' in ' + str(year) if year_match else ''}."
        )

    # 3. Lowest-selling category
    if any(word in question for word in ["LOWEST", "LEAST", "BOTTOM"]):

        totals = get_category_totals(filtered_df)

        category = totals.idxmin()
        value = totals.min()

        return (
            f"The lowest-selling ATC category is {category} "
            f"with recorded sales of {value:,.2f}"
            f"{' in ' + str(year) if year_match else ''}."
        )

    # 4. Total sales for a particular category
    if categories:

        category = categories[0]
        total = filtered_df[category].sum()

        return (
            f"Total recorded sales for {category} "
            f"{'in ' + str(year) if year_match else 'across the dataset'}: "
            f"{total:,.2f}"
        )

    # 5. Overall recorded sales
    if any(word in question for word in ["TOTAL", "OVERALL", "SUM"]):

        total = filtered_df[SALES_COLUMNS].sum().sum()

        return (
            f"Total recorded sales"
            f"{' in ' + str(year) if year_match else ' across the dataset'}: "
            f"{total:,.2f}"
        )

    return (
        "Sorry, I cannot understand this sales question yet. "
        "Try asking about total sales, highest or lowest category, "
        "or comparison between two ATC categories."
    )
