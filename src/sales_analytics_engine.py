
import pandas as pd

from src.sales_analysis import SALES_COLUMNS


# --------------------------------------------------
# 1. YEAR-WISE SALES
# --------------------------------------------------

def get_yearly_sales(df, year):
    yearly_df = df[df["datum"].dt.year == year]

    if yearly_df.empty:
        return None

    return yearly_df[SALES_COLUMNS].sum()


# --------------------------------------------------
# 2. TOTAL SALES FOR A YEAR
# --------------------------------------------------

def get_yearly_total(df, year):
    yearly_sales = get_yearly_sales(df, year)

    if yearly_sales is None:
        return None

    return yearly_sales.sum()


# --------------------------------------------------
# 3. AVERAGE WEEKLY SALES
# --------------------------------------------------

def get_average_weekly_sales(df, category=None, year=None):

    filtered_df = df.copy()

    if year is not None:
        filtered_df = filtered_df[
            filtered_df["datum"].dt.year == year
        ]

    if filtered_df.empty:
        return None

    if category is not None:
        if category not in SALES_COLUMNS:
            raise ValueError("Invalid ATC category")

        return filtered_df[category].mean()

    weekly_totals = filtered_df[SALES_COLUMNS].sum(axis=1)

    return weekly_totals.mean()


# --------------------------------------------------
# 4. PERCENTAGE GROWTH
# --------------------------------------------------

def get_percentage_growth(df, old_year, new_year, category=None):

    old_sales = get_yearly_total(df, old_year)
    new_sales = get_yearly_total(df, new_year)

    if old_sales is None or new_sales is None:
        return None

    if category is not None:

        if category not in SALES_COLUMNS:
            raise ValueError("Invalid ATC category")

        old_sales = get_yearly_sales(df, old_year)[category]
        new_sales = get_yearly_sales(df, new_year)[category]

    if old_sales == 0:
        return None

    growth = ((new_sales - old_sales) / old_sales) * 100

    return growth


# --------------------------------------------------
# 5. CATEGORY CONTRIBUTION
# --------------------------------------------------

def get_category_contribution(df, year=None):

    filtered_df = df.copy()

    if year is not None:
        filtered_df = filtered_df[
            filtered_df["datum"].dt.year == year
        ]

    if filtered_df.empty:
        return None

    category_totals = filtered_df[SALES_COLUMNS].sum()

    total_sales = category_totals.sum()

    if total_sales == 0:
        return None

    contribution = (
        category_totals / total_sales
    ) * 100

    result = pd.DataFrame({
        "ATC Category": contribution.index,
        "Recorded Sales": category_totals.values,
        "Contribution (%)": contribution.values
    })

    return result.sort_values(
        by="Contribution (%)",
        ascending=False
    ).reset_index(drop=True)


# --------------------------------------------------
# 6. YEAR-WISE CATEGORY COMPARISON
# --------------------------------------------------

def compare_yearly_categories(df, old_year, new_year):

    old_sales = get_yearly_sales(df, old_year)
    new_sales = get_yearly_sales(df, new_year)

    if old_sales is None or new_sales is None:
        return None

    result = pd.DataFrame({
        "ATC Category": SALES_COLUMNS,
        f"Sales {old_year}": old_sales.values,
        f"Sales {new_year}": new_sales.values
    })

    result["Difference"] = (
        result[f"Sales {new_year}"]
        - result[f"Sales {old_year}"]
    )

    result["Growth (%)"] = (
        result["Difference"]
        / result[f"Sales {old_year}"].replace(0, float("nan"))
    ) * 100

    return result.sort_values(
        by="Growth (%)",
        ascending=False,
        na_position="last"
    ).reset_index(drop=True)


# --------------------------------------------------
# 7. HIGHEST AND LOWEST PERFORMING WEEKS
# --------------------------------------------------

def get_extreme_weeks(df, category=None):

    if category is not None:

        if category not in SALES_COLUMNS:
            raise ValueError("Invalid ATC category")

        sales = df[category]

    else:
        sales = df[SALES_COLUMNS].sum(axis=1)

    highest_index = sales.idxmax()
    lowest_index = sales.idxmin()

    return {
        "highest_week": df.loc[highest_index, "datum"],
        "highest_sales": sales.loc[highest_index],
        "lowest_week": df.loc[lowest_index, "datum"],
        "lowest_sales": sales.loc[lowest_index]
    }
