

from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = (
    BASE_DIR
    / "data"
    / "csv-files"
    / "csv-files2"
    / "salesweekly.csv"
)

print("Reading weekly sales dataset...")
print("File location:", CSV_PATH)

df = pd.read_csv(CSV_PATH)

print("\nDataset shape:")
print(df.shape)

print("\nColumn names:")
print(df.columns.tolist())

print("\nFirst 10 rows:")
print(df.head(10).to_string())

print("\nData types:")
print(df.dtypes)

print("\nMissing values:")
print(df.isnull().sum())

print("\nTotal missing values:")
print(df.isnull().sum().sum())
