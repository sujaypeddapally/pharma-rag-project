from src.sales_analysis import check_missing_weeks
from src.sales_analysis import (
    load_weekly_sales,
    get_category_ranking,
    get_weekly_totals,
    get_sales_summary,
    check_missing_weeks
)

# Load the dataset
df = load_weekly_sales()

print("\n--- DATASET INFORMATION ---")
print("Shape:", df.shape)
print("Date range:", df["datum"].min(), "to", df["datum"].max())

print("\n--- CATEGORY RANKING ---")
print(get_category_ranking(df))

print("\n--- FIRST 10 WEEKLY TOTALS ---")
print(get_weekly_totals(df).head(10))

print("\n--- OVERALL SUMMARY ---")
summary = get_sales_summary(df)

for key, value in summary.items():
    print(f"{key}: {value}")

print("\n--- CHECKING WEEKLY DATA CONTINUITY ---")
check_missing_weeks(df)    
