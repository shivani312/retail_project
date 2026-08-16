"""
06_ml_models.py
----------------
Three ML use cases relevant to the business:
  A) Regression — predict Profit from order attributes
  B) Classification — predict whether an order will be a Loss
  C) Clustering — RFM-based customer segmentation (K-Means)

Run:
    python 06_ml_models.py
"""

import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC
from sklearn.cluster import KMeans
from sklearn.metrics import (
    mean_squared_error, mean_absolute_error, r2_score,
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)

DATA_PATH = "../data/superstore_sales_features.csv"
RFM_PATH = "../data/customer_rfm.csv"


# ---------------------------------------------------------------------------
# A) REGRESSION: Predict Profit
# ---------------------------------------------------------------------------
def regression_task(df: pd.DataFrame):
    print("\n" + "=" * 70)
    print("A) REGRESSION — Predicting Profit")
    print("=" * 70)

    features = ["Sales", "Quantity", "Discount", "Category", "Sub-Category",
                "Segment", "Region", "Ship Mode"]
    target = "Profit"

    X = df[features]
    y = df[target]

    num_cols = ["Sales", "Quantity", "Discount"]
    cat_cols = ["Category", "Sub-Category", "Segment", "Region", "Ship Mode"]

    preprocess = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
    ])

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    models = {
        "Linear Regression": LinearRegression(),
        "Decision Tree": DecisionTreeRegressor(max_depth=8, random_state=42),
        "Random Forest": RandomForestRegressor(n_estimators=200, max_depth=10, random_state=42, n_jobs=-1),
    }

    results = []
    for name, model in models.items():
        pipe = Pipeline([("prep", preprocess), ("model", model)])
        pipe.fit(X_train, y_train)
        preds = pipe.predict(X_test)

        rmse = mean_squared_error(y_test, preds) ** 0.5
        mae = mean_absolute_error(y_test, preds)
        r2 = r2_score(y_test, preds)
        cv_scores = cross_val_score(pipe, X, y, cv=5, scoring="r2")

        results.append({"Model": name, "RMSE": rmse, "MAE": mae, "R2": r2,
                         "CV_R2_mean": cv_scores.mean()})
        print(f"{name:20s} RMSE={rmse:8.2f}  MAE={mae:7.2f}  R2={r2:.4f}  "
              f"CV_R2={cv_scores.mean():.4f}")

    results_df = pd.DataFrame(results).sort_values("R2", ascending=False)
    best = results_df.iloc[0]["Model"]
    print(f"\nBest regression model: {best}")

    # Feature importance from Random Forest
    rf_pipe = Pipeline([("prep", preprocess),
                         ("model", RandomForestRegressor(n_estimators=200, max_depth=10, random_state=42, n_jobs=-1))])
    rf_pipe.fit(X_train, y_train)
    feature_names = rf_pipe.named_steps["prep"].get_feature_names_out()
    importances = rf_pipe.named_steps["model"].feature_importances_
    top_features = pd.Series(importances, index=feature_names).sort_values(ascending=False).head(10)
    print("\nTop 10 features driving Profit (Random Forest importance):")
    print(top_features)

    return results_df


# ---------------------------------------------------------------------------
# B) CLASSIFICATION: Predict whether an order is a Loss
# ---------------------------------------------------------------------------
def classification_task(df: pd.DataFrame):
    print("\n" + "=" * 70)
    print("B) CLASSIFICATION — Predicting Loss-Making Orders")
    print("=" * 70)

    df = df.copy()
    df["Is_Loss"] = (df["Profit"] < 0).astype(int)

    features = ["Sales", "Quantity", "Discount", "Category", "Segment", "Region", "Ship Mode"]
    X = df[features]
    y = df["Is_Loss"]

    num_cols = ["Sales", "Quantity", "Discount"]
    cat_cols = ["Category", "Segment", "Region", "Ship Mode"]

    preprocess = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
    ])

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000),
        "Decision Tree": DecisionTreeClassifier(max_depth=8, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42, n_jobs=-1),
        "KNN": KNeighborsClassifier(n_neighbors=15),
        "Naive Bayes": GaussianNB(),
        "SVM": SVC(probability=True, random_state=42),
        "Gradient Boosting": GradientBoostingClassifier(random_state=42),
    }

    results = []
    for name, model in models.items():
        pipe = Pipeline([("prep", preprocess), ("model", model)])
        pipe.fit(X_train, y_train)
        preds = pipe.predict(X_test)
        probs = pipe.predict_proba(X_test)[:, 1] if hasattr(pipe, "predict_proba") else None

        acc = accuracy_score(y_test, preds)
        prec = precision_score(y_test, preds)
        rec = recall_score(y_test, preds)
        f1 = f1_score(y_test, preds)
        auc = roc_auc_score(y_test, probs) if probs is not None else np.nan

        results.append({"Model": name, "Accuracy": acc, "Precision": prec,
                         "Recall": rec, "F1": f1, "ROC_AUC": auc})
        print(f"{name:20s} Acc={acc:.4f}  Prec={prec:.4f}  Rec={rec:.4f}  "
              f"F1={f1:.4f}  AUC={auc:.4f}")

    results_df = pd.DataFrame(results).sort_values("F1", ascending=False)
    best_name = results_df.iloc[0]["Model"]
    print(f"\nBest classification model: {best_name}")

    # Confusion matrix + report for the best model
    best_model = models[best_name]
    pipe = Pipeline([("prep", preprocess), ("model", best_model)])
    pipe.fit(X_train, y_train)
    preds = pipe.predict(X_test)
    print(f"\nConfusion Matrix ({best_name}):")
    print(confusion_matrix(y_test, preds))
    print(f"\nClassification Report ({best_name}):")
    print(classification_report(y_test, preds, target_names=["Profitable", "Loss"]))

    return results_df


# ---------------------------------------------------------------------------
# C) CLUSTERING: Customer segmentation via K-Means on RFM
# ---------------------------------------------------------------------------
def clustering_task(rfm: pd.DataFrame):
    print("\n" + "=" * 70)
    print("C) CLUSTERING — Customer Segmentation (K-Means on RFM)")
    print("=" * 70)

    features = ["Recency_Days", "Frequency", "Monetary_Sales"]
    X = rfm[features]
    X_scaled = StandardScaler().fit_transform(X)

    # Elbow method
    inertias = []
    k_range = range(2, 9)
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        km.fit(X_scaled)
        inertias.append(km.inertia_)
    print("Elbow method inertia by k:")
    for k, inertia in zip(k_range, inertias):
        print(f"  k={k}: inertia={inertia:.1f}")

    # Fit final model with k=4 (Champions / Loyal / At-Risk / Lost - style segments)
    k_final = 4
    km = KMeans(n_clusters=k_final, random_state=42, n_init=10)
    rfm = rfm.copy()
    rfm["Cluster"] = km.fit_predict(X_scaled)

    cluster_profile = rfm.groupby("Cluster")[features].mean().round(1)
    cluster_profile["Customer_Count"] = rfm["Cluster"].value_counts().sort_index()
    print(f"\nCluster profiles (k={k_final}):")
    print(cluster_profile)

    rfm.to_csv("../data/customer_clusters.csv", index=False)
    print("\n[save] cluster assignments -> ../data/customer_clusters.csv")
    return rfm


def main():
    df = pd.read_csv(DATA_PATH)
    rfm = pd.read_csv(RFM_PATH)

    reg_results = regression_task(df)
    clf_results = classification_task(df)
    cluster_results = clustering_task(rfm)

    print("\n" + "=" * 70)
    print("MODEL COMPARISON SUMMARY")
    print("=" * 70)
    print("\nRegression models:\n", reg_results.to_string(index=False))
    print("\nClassification models:\n", clf_results.to_string(index=False))


if __name__ == "__main__":
    main()
