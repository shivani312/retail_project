"""
04_eda.py
---------
Exploratory Data Analysis on the feature-engineered Superstore dataset.
Saves ~15 charts (matplotlib + one interactive plotly) into ../images/
and prints business-insight commentary to console.

Run:
    python 04_eda.py
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")  # headless-safe backend
import matplotlib.pyplot as plt
import seaborn as sns
try:
    import plotly.express as px
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    print("[warn] plotly not installed — skipping interactive treemap. "
          "Run `pip install plotly` (see requirements.txt) to enable it.")

sns.set_theme(style="whitegrid")

DATA_PATH = "../data/superstore_sales_features.csv"
IMG_DIR = "../images"


def savefig(name):
    plt.tight_layout()
    plt.savefig(f"{IMG_DIR}/{name}.png", dpi=120)
    plt.close()
    print(f"[chart] {name}.png")


def main():
    df = pd.read_csv(DATA_PATH, parse_dates=["Order Date", "Ship Date"])

    # 1. Summary statistics
    print("\n--- SUMMARY STATISTICS ---")
    print(df[["Sales", "Profit", "Discount", "Quantity", "Profit Margin"]].describe())

    # 2. Sales & Profit trend over time (monthly)
    monthly = df.groupby(df["Order Date"].dt.to_period("M")).agg(
        Sales=("Sales", "sum"), Profit=("Profit", "sum")
    )
    monthly.index = monthly.index.to_timestamp()
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(monthly.index, monthly["Sales"], label="Sales", linewidth=2)
    ax.plot(monthly.index, monthly["Profit"], label="Profit", linewidth=2)
    ax.set_title("Monthly Sales & Profit Trend")
    ax.legend()
    savefig("01_monthly_sales_profit_trend")
    # Insight: look for holiday-season spikes and any months where profit
    # diverges from sales (a sign of discount-driven revenue with no margin).

    # 3. Sales by Category
    cat_sales = df.groupby("Category")[["Sales", "Profit"]].sum().sort_values("Sales", ascending=False)
    fig, ax = plt.subplots(figsize=(7, 5))
    cat_sales["Sales"].plot(kind="bar", ax=ax, color="#4C72B0")
    ax.set_title("Total Sales by Category")
    savefig("02_sales_by_category")

    # 4. Profit by Sub-Category (highlights loss-makers)
    sub_profit = df.groupby("Sub-Category")["Profit"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(8, 6))
    colors = ["#C44E52" if v < 0 else "#55A868" for v in sub_profit.values]
    sub_profit.plot(kind="barh", ax=ax, color=colors)
    ax.set_title("Total Profit by Sub-Category (red = loss-making)")
    savefig("03_profit_by_subcategory")
    # Insight: sub-categories with negative bars are strong discontinue /
    # re-price candidates.

    # 5. Discount vs Profit scatter (core pricing insight)
    fig, ax = plt.subplots(figsize=(8, 6))
    sample = df.sample(min(3000, len(df)), random_state=1)
    ax.scatter(sample["Discount"], sample["Profit"], alpha=0.3, s=15)
    ax.axhline(0, color="red", linestyle="--")
    ax.set_xlabel("Discount")
    ax.set_ylabel("Profit")
    ax.set_title("Discount vs Profit")
    savefig("04_discount_vs_profit")
    # Insight: profit turns negative past a discount threshold — quantified
    # further in the statistical analysis step.

    # 6. Sales by Region
    region_sales = df.groupby("Region")[["Sales", "Profit"]].sum().sort_values("Sales", ascending=False)
    fig, ax = plt.subplots(figsize=(7, 5))
    region_sales[["Sales", "Profit"]].plot(kind="bar", ax=ax)
    ax.set_title("Sales & Profit by Region")
    savefig("05_sales_profit_by_region")

    # 7. Sales by Segment
    seg_sales = df.groupby("Segment")[["Sales", "Profit"]].sum()
    fig, ax = plt.subplots(figsize=(6, 5))
    seg_sales.plot(kind="bar", ax=ax)
    ax.set_title("Sales & Profit by Customer Segment")
    savefig("06_sales_profit_by_segment")

    # 8. Correlation heatmap
    num_cols = ["Sales", "Quantity", "Discount", "Profit", "Profit Margin", "Shipping Delay Days"]
    fig, ax = plt.subplots(figsize=(7, 6))
    sns.heatmap(df[num_cols].corr(), annot=True, cmap="coolwarm", ax=ax, fmt=".2f")
    ax.set_title("Correlation Matrix")
    savefig("07_correlation_heatmap")

    # 9. Sales distribution
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(df["Sales"], bins=60, kde=True, ax=ax)
    ax.set_title("Sales Distribution")
    savefig("08_sales_distribution")

    # 10. Profit distribution
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(df["Profit"], bins=60, kde=True, ax=ax, color="orange")
    ax.axvline(0, color="red", linestyle="--")
    ax.set_title("Profit Distribution")
    savefig("09_profit_distribution")

    # 11. Top 10 states by sales
    top_states = df.groupby("State")["Sales"].sum().sort_values(ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(8, 5))
    top_states.plot(kind="bar", ax=ax, color="#8172B2")
    ax.set_title("Top 10 States by Sales")
    savefig("10_top_states_sales")

    # 12. Ship mode distribution
    fig, ax = plt.subplots(figsize=(7, 5))
    df["Ship Mode"].value_counts().plot(kind="pie", autopct="%1.1f%%", ax=ax)
    ax.set_ylabel("")
    ax.set_title("Orders by Ship Mode")
    savefig("11_ship_mode_share")

    # 13. Discount category vs average profit margin
    dcat = df.groupby("Discount Category", observed=True)["Profit Margin"].mean()
    fig, ax = plt.subplots(figsize=(7, 5))
    dcat.plot(kind="bar", ax=ax, color="#CCB974")
    ax.set_title("Avg Profit Margin by Discount Category")
    savefig("12_margin_by_discount_category")

    # 14. Monthly seasonality (average sales by month across years)
    seasonal = df.groupby("Order Month")["Sales"].mean()
    fig, ax = plt.subplots(figsize=(8, 5))
    seasonal.plot(kind="line", marker="o", ax=ax)
    ax.set_title("Average Sales by Month (Seasonality)")
    ax.set_xticks(range(1, 13))
    savefig("13_seasonality_by_month")

    # 15. Weekday order volume
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    wd = df["Order Weekday"].value_counts().reindex(weekday_order)
    fig, ax = plt.subplots(figsize=(8, 5))
    wd.plot(kind="bar", ax=ax, color="#64B5CD")
    ax.set_title("Order Volume by Weekday")
    savefig("14_orders_by_weekday")

    # 16. Interactive Plotly: Sales treemap by Category > Sub-Category
    if PLOTLY_AVAILABLE:
        tree_data = df.groupby(["Category", "Sub-Category"])["Sales"].sum().reset_index()
        fig = px.treemap(tree_data, path=["Category", "Sub-Category"], values="Sales",
                          title="Sales Treemap: Category > Sub-Category")
        fig.write_html(f"{IMG_DIR}/15_sales_treemap.html")
        print("[chart] 15_sales_treemap.html (interactive)")

    print("\nEDA complete. 15 static charts + 1 interactive chart saved to ../images/")


if __name__ == "__main__":
    main()
