from pathlib import Path
import pandas as pd

# Find the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Weekly dataset location
CSV_PATH = (
    BASE_DIR
    / "data"
    / "csv-files"
    / "csv-files2"
    / "salesweekly.csv"
)

# ATC sales categories in the dataset
SALES_COLUMNS = [
    "M01AB",
    "M01AE",
    "N02BA",
    "N02BE",
    "N05B",
    "N05C",
    "R03",
    "R06"
]


def load_weekly_sales():
    """Load and prepare the weekly sales dataset."""

    df = pd.read_csv(CSV_PATH)

    # Convert date text into actual date values
    df["datum"] = pd.to_datetime(
        df["datum"],
        format="%m/%d/%Y",
        errors="coerce"
    )

    # Convert sales columns into numeric values
    for column in SALES_COLUMNS:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    return df


def get_category_totals(df):
    """Calculate total recorded sales for each ATC category."""

    totals = df[SALES_COLUMNS].sum().sort_values(
        ascending=False
    )

    return totals


def get_category_ranking(df):
    """Rank ATC categories from highest to lowest recorded sales."""

    ranking = get_category_totals(df)

    result = ranking.reset_index()
    result.columns = ["ATC Category", "Total Sales"]

    result.index = result.index + 1
    result.index.name = "Rank"

    return result


def get_weekly_totals(df):
    """Calculate the combined recorded sales value for each week."""

    weekly = df[["datum"]].copy()

    weekly["Total Sales"] = df[SALES_COLUMNS].sum(axis=1)

    return weekly


def get_sales_summary(df):
    """Generate an overall summary of the dataset."""

    category_totals = get_category_totals(df)

    return {
        "total_weeks": len(df),
        "start_date": df["datum"].min(),
        "end_date": df["datum"].max(),
        "total_recorded_sales": category_totals.sum(),
        "highest_category": category_totals.idxmax(),
        "highest_category_sales": category_totals.max(),
        "lowest_category": category_totals.idxmin(),
        "lowest_category_sales": category_totals.min()
    }

def check_missing_weeks(df):
    """Identify missing weekly dates in the dataset."""

    expected_dates = pd.date_range(
        start=df["datum"].min(),
        end=df["datum"].max(),
        freq="W-SUN"
    )

    actual_dates = pd.DatetimeIndex(df["datum"])

    missing_dates = expected_dates.difference(actual_dates)

    print("Expected weekly records:", len(expected_dates))
    print("Actual records:", len(actual_dates))
    print("Missing weekly records:", len(missing_dates))

    if len(missing_dates) > 0:
        print("\nMissing dates:")
        print(missing_dates)
    else:
        print("\nNo missing weekly dates.")
