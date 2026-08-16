"""
02_data_cleaning.py
--------------------
Loads the raw Superstore CSV (real Kaggle "Sample Superstore" export),
profiles it, cleans it, and writes a clean version for all downstream
steps (EDA, feature engineering, ML, SQL load).

Run:
    python 02_data_cleaning.py
"""

import pandas as pd
import numpy as np

RAW_PATH = "../data/superstore_sales_kaggle_raw.csv"
CLEAN_PATH = "../data/superstore_sales_clean.csv"


def load_data(path: str) -> pd.DataFrame:
    # The Kaggle export uses latin-1 encoding (has non-UTF8 characters)
    df = pd.read_csv(path, encoding="latin1")
    print(f"[load] shape={df.shape}")
    return df


def profile(df: pd.DataFrame) -> None:
    """Quick data profile: dtypes, missing values, duplicates."""
    print("\n--- DTYPES ---")
    print(df.dtypes)
    print("\n--- MISSING VALUES ---")
    missing = df.isna().sum()
    print(missing[missing > 0] if missing.sum() > 0 else "None found")
    print("\n--- DUPLICATE ROWS ---")
    print(df.duplicated().sum())
    print("\n--- NUMERIC SUMMARY ---")
    print(df[["Sales", "Quantity", "Discount", "Profit"]].describe())


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1. Remove exact duplicate rows
    before = len(df)
    df = df.drop_duplicates()
    print(f"[clean] removed {before - len(df)} duplicate rows")

    # 2. Parse dates — this export mixes '11-08-2016' and '6/16/2016' style
    #    strings, but both are consistently MONTH-DAY-YEAR (US format).
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="mixed", dayfirst=False)
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="mixed", dayfirst=False)

    # 3. Handle missing Ship Mode -> impute with the mode (most common category)
    if df["Ship Mode"].isna().any():
        mode_ship = df["Ship Mode"].mode()[0]
        df["Ship Mode"] = df["Ship Mode"].fillna(mode_ship)

    # 4. This export has no "Customer Name" column, only Customer ID —
    #    downstream scripts are written to work off Customer ID alone.

    # 5. Data validation: Sales and Quantity must be positive, Discount in [0,1]
    invalid = df[(df["Sales"] <= 0) | (df["Quantity"] <= 0) | (df["Discount"] < 0) | (df["Discount"] > 1)]
    print(f"[clean] invalid rows found: {len(invalid)}")
    df = df[(df["Sales"] > 0) & (df["Quantity"] > 0) & (df["Discount"].between(0, 1))]

    # 6. Outlier detection on Sales using IQR — flag, don't silently drop
    q1, q3 = df["Sales"].quantile([0.25, 0.75])
    iqr = q3 - q1
    upper_bound = q3 + 1.5 * iqr
    df["Sales_Outlier_Flag"] = df["Sales"] > upper_bound
    print(f"[clean] Sales outliers flagged: {df['Sales_Outlier_Flag'].sum()}")

    # 7. Type conversions
    df["Row ID"] = df["Row ID"].astype(int)
    df["Quantity"] = df["Quantity"].astype(int)

    # 8. Consistent categorical casing / trimming
    cat_cols = ["Ship Mode", "Segment", "Country", "City", "State", "Region",
                "Category", "Sub-Category", "Product Name"]
    for c in cat_cols:
        df[c] = df[c].astype(str).str.strip()

    df = df.reset_index(drop=True)
    return df


def main():
    df = load_data(RAW_PATH)
    profile(df)
    clean_df = clean(df)
    clean_df.to_csv(CLEAN_PATH, index=False)
    print(f"\n[save] clean dataset -> {CLEAN_PATH}  shape={clean_df.shape}")


if __name__ == "__main__":
    main()
