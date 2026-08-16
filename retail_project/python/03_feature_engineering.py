"""
03_feature_engineering.py
--------------------------
Adds business-relevant derived features to the cleaned dataset:
time features, profitability features, customer-level RFM metrics,
and categorical flags used throughout EDA / ML / Power BI.

Run:
    python 03_feature_engineering.py
"""

import pandas as pd
import numpy as np

IN_PATH = "../data/superstore_sales_clean.csv"
OUT_PATH = "../data/superstore_sales_features.csv"
CUSTOMER_OUT_PATH = "../data/customer_rfm.csv"


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])

    df["Order Year"] = df["Order Date"].dt.year
    df["Order Month"] = df["Order Date"].dt.month
    df["Order Quarter"] = df["Order Date"].dt.quarter
    df["Order Month Name"] = df["Order Date"].dt.month_name()
    df["Order Weekday"] = df["Order Date"].dt.day_name()
    df["Is Weekend"] = df["Order Date"].dt.dayofweek.isin([5, 6])
    df["Shipping Delay Days"] = (df["Ship Date"] - df["Order Date"]).dt.days

    season_map = {12: "Winter", 1: "Winter", 2: "Winter",
                  3: "Spring", 4: "Spring", 5: "Spring",
                  6: "Summer", 7: "Summer", 8: "Summer",
                  9: "Fall", 10: "Fall", 11: "Fall"}
    df["Season"] = df["Order Month"].map(season_map)

    # Simple US holiday-season indicator (Nov 20 - Dec 31)
    df["Is Holiday Season"] = (
        ((df["Order Month"] == 11) & (df["Order Date"].dt.day >= 20)) |
        (df["Order Month"] == 12)
    )
    return df


def add_profitability_features(df: pd.DataFrame) -> pd.DataFrame:
    df["Profit Margin"] = (df["Profit"] / df["Sales"]).round(4)

    df["Discount Category"] = pd.cut(
        df["Discount"],
        bins=[-0.01, 0, 0.2, 0.4, 1.0],
        labels=["No Discount", "Low (0-20%)", "Medium (20-40%)", "High (40%+)"]
    )

    df["Profit Category"] = pd.cut(
        df["Profit"],
        bins=[-np.inf, -0.01, 10, 50, np.inf],
        labels=["Loss", "Low Profit", "Medium Profit", "High Profit"]
    )

    # Order-level Average Order Value needs order-level aggregation first
    order_totals = df.groupby("Order ID")["Sales"].transform("sum")
    df["Order Total Sales"] = order_totals
    return df


def build_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """Customer-level RFM (Recency, Frequency, Monetary) + CLV.
    This export only has Customer ID (no Customer Name), so segments are
    keyed and reported by Customer ID."""
    snapshot_date = df["Order Date"].max() + pd.Timedelta(days=1)

    rfm = df.groupby("Customer ID").agg(
        Segment=("Segment", "first"),
        Last_Order_Date=("Order Date", "max"),
        Frequency=("Order ID", "nunique"),
        Monetary_Sales=("Sales", "sum"),
        Monetary_Profit=("Profit", "sum"),
    ).reset_index()

    rfm["Recency_Days"] = (snapshot_date - rfm["Last_Order_Date"]).dt.days
    rfm["CLV"] = rfm["Monetary_Profit"]  # simple historical CLV proxy
    rfm["Avg_Order_Value"] = (rfm["Monetary_Sales"] / rfm["Frequency"]).round(2)

    # High-value customer flag: top 20% by CLV
    threshold = rfm["CLV"].quantile(0.8)
    rfm["High_Value_Customer"] = rfm["CLV"] >= threshold

    # RFM scores 1-5 (5 = best) via quintiles
    rfm["R_Score"] = pd.qcut(rfm["Recency_Days"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["M_Score"] = pd.qcut(rfm["Monetary_Sales"], 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["RFM_Score"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]

    def segment_customer(row):
        if row["RFM_Score"] >= 13:
            return "Champions"
        elif row["RFM_Score"] >= 10:
            return "Loyal Customers"
        elif row["RFM_Score"] >= 7:
            return "Potential Loyalist"
        elif row["RFM_Score"] >= 5:
            return "At Risk"
        else:
            return "Lost / Hibernating"

    rfm["Customer_RFM_Segment"] = rfm.apply(segment_customer, axis=1)
    return rfm


def main():
    df = pd.read_csv(IN_PATH)
    df = add_time_features(df)
    df = add_profitability_features(df)
    df.to_csv(OUT_PATH, index=False)
    print(f"[save] feature-engineered dataset -> {OUT_PATH}  shape={df.shape}")

    rfm = build_rfm(df)
    rfm.to_csv(CUSTOMER_OUT_PATH, index=False)
    print(f"[save] customer RFM table -> {CUSTOMER_OUT_PATH}  shape={rfm.shape}")
    print("\nCustomer RFM segment distribution:")
    print(rfm["Customer_RFM_Segment"].value_counts())


if __name__ == "__main__":
    main()
