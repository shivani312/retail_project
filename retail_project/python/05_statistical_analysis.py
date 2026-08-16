"""
05_statistical_analysis.py
---------------------------
Formal statistical tests answering specific business questions:
- Does discount level significantly affect profit? (correlation + t-test)
- Do the three segments differ in average profit? (ANOVA)
- Is category associated with profit category? (Chi-Square)
- Confidence interval for average profit margin.

Run:
    python 05_statistical_analysis.py
"""

import pandas as pd
import numpy as np
from scipy import stats

DATA_PATH = "../data/superstore_sales_features.csv"


def main():
    df = pd.read_csv(DATA_PATH)

    print("=" * 70)
    print("1. DESCRIPTIVE STATISTICS")
    print("=" * 70)
    for col in ["Sales", "Profit", "Discount", "Profit Margin"]:
        s = df[col]
        print(f"{col}: mean={s.mean():.3f} median={s.median():.3f} "
              f"mode={s.mode()[0]:.3f} std={s.std():.3f} var={s.var():.3f}")

    print("\n" + "=" * 70)
    print("2. CORRELATION: Discount vs Profit")
    print("=" * 70)
    corr, p_val = stats.pearsonr(df["Discount"], df["Profit"])
    print(f"Pearson r = {corr:.4f}, p-value = {p_val:.6f}")
    print("Interpretation: " + (
        "Statistically significant negative relationship — higher discounts "
        "are associated with lower profit." if p_val < 0.05 and corr < 0
        else "No significant negative relationship found."
    ))

    print("\n" + "=" * 70)
    print("3. CONFIDENCE INTERVAL: Mean Profit Margin (95%)")
    print("=" * 70)
    margin = df["Profit Margin"].dropna()
    mean = margin.mean()
    sem = stats.sem(margin)
    ci = stats.t.interval(0.95, len(margin) - 1, loc=mean, scale=sem)
    print(f"Mean = {mean:.4f}, 95% CI = ({ci[0]:.4f}, {ci[1]:.4f})")

    print("\n" + "=" * 70)
    print("4. T-TEST: Is average profit different for discounted vs "
          "non-discounted orders?")
    print("=" * 70)
    discounted = df[df["Discount"] > 0]["Profit"]
    no_discount = df[df["Discount"] == 0]["Profit"]
    t_stat, p_val = stats.ttest_ind(discounted, no_discount, equal_var=False)
    print(f"Discounted orders: mean profit = {discounted.mean():.2f} (n={len(discounted)})")
    print(f"Non-discounted orders: mean profit = {no_discount.mean():.2f} (n={len(no_discount)})")
    print(f"t-statistic = {t_stat:.4f}, p-value = {p_val:.6f}")
    print("Interpretation: " + (
        "Reject H0 — the difference is statistically significant."
        if p_val < 0.05 else "Fail to reject H0 — no significant difference."
    ))

    print("\n" + "=" * 70)
    print("5. ANOVA: Does mean profit differ across customer Segments?")
    print("=" * 70)
    groups = [g["Profit"].values for _, g in df.groupby("Segment")]
    f_stat, p_val = stats.f_oneway(*groups)
    print(f"F-statistic = {f_stat:.4f}, p-value = {p_val:.6f}")
    print("Interpretation: " + (
        "At least one segment's mean profit differs significantly."
        if p_val < 0.05 else "No significant difference across segments."
    ))

    print("\n" + "=" * 70)
    print("6. CHI-SQUARE: Is Category associated with Profit Category "
          "(Loss/Low/Medium/High)?")
    print("=" * 70)
    contingency = pd.crosstab(df["Category"], df["Profit Category"])
    chi2, p_val, dof, expected = stats.chi2_contingency(contingency)
    print(contingency)
    print(f"\nChi2 = {chi2:.4f}, dof = {dof}, p-value = {p_val:.6f}")
    print("Interpretation: " + (
        "Significant association between Category and profitability outcome."
        if p_val < 0.05 else "No significant association found."
    ))

    print("\n" + "=" * 70)
    print("7. NORMALITY CHECK: Is Sales normally distributed? (Shapiro on sample)")
    print("=" * 70)
    sample = df["Sales"].sample(min(500, len(df)), random_state=1)
    stat, p_val = stats.shapiro(sample)
    print(f"Shapiro-Wilk stat = {stat:.4f}, p-value = {p_val:.6f}")
    print("Interpretation: " + (
        "Sales is NOT normally distributed (expected — right-skewed, "
        "typical of retail transaction data; use log-transform for models "
        "that assume normality)." if p_val < 0.05 else "Sales appears normally distributed."
    ))


if __name__ == "__main__":
    main()
