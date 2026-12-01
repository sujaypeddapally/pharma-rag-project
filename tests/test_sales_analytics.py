
from src.sales_analysis import load_weekly_sales

from src.sales_analytics_engine import (
    get_yearly_sales,
    get_yearly_total,
    get_average_weekly_sales,
    get_percentage_growth,
    get_category_contribution,
    compare_yearly_categories,
    get_extreme_weeks
)


def main():

    df = load_weekly_sales()

    print("\n========== YEAR-WISE SALES ==========")

    print("2017:", get_yearly_sales(df, 2017))
    print("2018:", get_yearly_sales(df, 2018))

    print("\n========== YEARLY TOTAL ==========")

    print("2018 Total:", get_yearly_total(df, 2018))

    print("\n========== AVERAGE WEEKLY SALES ==========")

    print(
        "Average total weekly sales:",
        get_average_weekly_sales(df)
    )

    print(
        "Average N02BE weekly sales in 2018:",
        get_average_weekly_sales(df, "N02BE", 2018)
    )

    print("\n========== PERCENTAGE GROWTH ==========")

    print(
        "Overall growth from 2017 to 2018:",
        get_percentage_growth(df, 2017, 2018)
    )

    print(
        "N02BE growth from 2017 to 2018:",
        get_percentage_growth(df, 2017, 2018, "N02BE")
    )

    print("\n========== CATEGORY CONTRIBUTION ==========")

    print(get_category_contribution(df, 2018))

    print("\n========== YEARLY CATEGORY COMPARISON ==========")

    print(compare_yearly_categories(df, 2017, 2018))

    print("\n========== HIGHEST AND LOWEST WEEKS ==========")

    print("Overall:", get_extreme_weeks(df))

    print("N02BE:", get_extreme_weeks(df, "N02BE"))


if __name__ == "__main__":
    main()

