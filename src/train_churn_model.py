from pathlib import Path
import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    log_loss,
    confusion_matrix,
)

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "processed" / "customer_features.csv"
MODEL_DIR = ROOT / "models"
OUTPUT_DIR = ROOT / "data" / "processed"
DASHBOARD_EXPORT_DIR = OUTPUT_DIR / "dashboard_exports"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
DASHBOARD_EXPORT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_FILE = MODEL_DIR / "churn_risk_model.pkl"
SCORES_FILE = OUTPUT_DIR / "customer_churn_scores.csv"
DASHBOARD_SCORES_FILE = DASHBOARD_EXPORT_DIR / "customer_churn_scores.csv"
METRICS_FILE = OUTPUT_DIR / "model_metrics.csv"
IMPORTANCE_FILE = OUTPUT_DIR / "feature_importance.csv"

print("Loading customer features...")
df = pd.read_csv(INPUT_FILE)

print("Shape:", df.shape)
print("Columns:", df.columns.tolist())

target = "Churned90D"

numeric_features = [
    "TotalOrders",
    "TotalRevenue",
    "AvgOrderValue",
    "MaxOrderValue",
    "TotalItemsPurchased",
    "AvgItemsPerOrder",
    "AvgUniqueProductsPerOrder",
    "RecencyDays",
    "TenureDays",
    "CustomerAgeDays",
    "PurchaseCadenceDays",
    "OrdersPerMonth",
    "RevenuePerMonth",
]

categorical_features = [
    "Country",
    "ValueSegment",
    "RecencySegment",
]

features = numeric_features + categorical_features

X = df[features].copy()
y = df[target].copy()

print("\nTarget distribution:")
print(y.value_counts())
print("\nChurn rate:", round(y.mean(), 4))

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y,
)

try:
    one_hot_encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
except TypeError:
    one_hot_encoder = OneHotEncoder(handle_unknown="ignore", sparse=False)

numeric_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]
)

categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", one_hot_encoder),
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", numeric_transformer, numeric_features),
        ("categorical", categorical_transformer, categorical_features),
    ]
)

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42,
    ),
    "Random Forest": RandomForestClassifier(
        n_estimators=500,
        max_depth=10,
        min_samples_leaf=8,
        class_weight="balanced",
        random_state=42,
    ),
}

results = []
trained_pipelines = {}

print("\nTraining models...")

for model_name, model in models.items():
    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", model),
        ]
    )

    pipeline.fit(X_train, y_train)

    preds = pipeline.predict(X_test)
    probs = pipeline.predict_proba(X_test)[:, 1]

    metrics = {
        "Model": model_name,
        "Accuracy": accuracy_score(y_test, preds),
        "Precision": precision_score(y_test, preds),
        "Recall": recall_score(y_test, preds),
        "F1": f1_score(y_test, preds),
        "ROC_AUC": roc_auc_score(y_test, probs),
        "Log_Loss": log_loss(y_test, probs),
    }

    results.append(metrics)
    trained_pipelines[model_name] = pipeline

    print(f"\n{model_name}")
    for metric_name, metric_value in metrics.items():
        if metric_name != "Model":
            print(f"{metric_name}: {metric_value:.4f}")

    print("Confusion matrix:")
    print(confusion_matrix(y_test, preds))

metrics_df = pd.DataFrame(results)

# Choose best model by ROC-AUC, using log loss as a secondary check
best_model_name = (
    metrics_df
    .sort_values(["ROC_AUC", "Log_Loss"], ascending=[False, True])
    .iloc[0]["Model"]
)

best_pipeline = trained_pipelines[best_model_name]

print("\nBest model:", best_model_name)

# Score every customer
df_scores = df.copy()
df_scores["ChurnProbability"] = best_pipeline.predict_proba(X)[:, 1]
df_scores["PredictedChurn"] = (df_scores["ChurnProbability"] >= 0.50).astype(int)

# Expected revenue at risk combines likelihood of churn with estimated 90-day value
df_scores["ExpectedRevenueAtRisk90D"] = (
    df_scores["ChurnProbability"] * df_scores["RevenueAtRisk90D"]
)

# Probability tier
def probability_tier(prob):
    if prob >= 0.75:
        return "Very High"
    elif prob >= 0.60:
        return "High"
    elif prob >= 0.40:
        return "Medium"
    else:
        return "Low"

df_scores["ChurnRiskTier"] = df_scores["ChurnProbability"].apply(probability_tier)

# Revenue risk tier based on expected revenue at risk
df_scores["RevenueRiskTier"] = pd.qcut(
    df_scores["ExpectedRevenueAtRisk90D"],
    q=4,
    labels=["Low", "Medium", "High", "Critical"],
    duplicates="drop",
)

# Create one clean action label for business recommendations
def recommended_action(row):
    if row["ChurnRiskTier"] in ["Very High", "High"] and row["RevenueRiskTier"] in ["Critical", "High"]:
        return "Priority retention outreach"
    elif row["ChurnRiskTier"] in ["Very High", "High"]:
        return "Reactivation campaign"
    elif row["RevenueRiskTier"] in ["Critical", "High"]:
        return "Monitor high-value account"
    else:
        return "Standard lifecycle marketing"

df_scores["RecommendedAction"] = df_scores.apply(recommended_action, axis=1)

# Save customer scores
df_scores.to_csv(SCORES_FILE, index=False)
df_scores.to_csv(DASHBOARD_SCORES_FILE, index=False)

# Save metrics
metrics_df.to_csv(METRICS_FILE, index=False)

# Save model bundle
joblib.dump(
    {
        "model": best_pipeline,
        "best_model_name": best_model_name,
        "features": features,
        "numeric_features": numeric_features,
        "categorical_features": categorical_features,
        "metrics": metrics_df,
    },
    MODEL_FILE,
)

# Feature importance / coefficients
preprocessor_fitted = best_pipeline.named_steps["preprocessor"]
model_fitted = best_pipeline.named_steps["model"]

feature_names = preprocessor_fitted.get_feature_names_out()

if best_model_name == "Random Forest":
    importance_values = model_fitted.feature_importances_
    importance_type = "feature_importance"
else:
    importance_values = np.abs(model_fitted.coef_[0])
    importance_type = "absolute_coefficient"

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importance_values,
    "ImportanceType": importance_type,
}).sort_values("Importance", ascending=False)

importance_df.to_csv(IMPORTANCE_FILE, index=False)

print("\nSaved model to:", MODEL_FILE)
print("Saved customer scores to:", SCORES_FILE)
print("Saved dashboard scores to:", DASHBOARD_SCORES_FILE)
print("Saved metrics to:", METRICS_FILE)
print("Saved feature importance to:", IMPORTANCE_FILE)

print("\nTop 10 highest expected revenue at risk customers:")
print(
    df_scores[
        [
            "CustomerID",
            "Country",
            "TotalRevenue",
            "RevenueAtRisk90D",
            "ChurnProbability",
            "ExpectedRevenueAtRisk90D",
            "ChurnRiskTier",
            "RevenueRiskTier",
            "RecommendedAction",
        ]
    ]
    .sort_values("ExpectedRevenueAtRisk90D", ascending=False)
    .head(10)
)

print("\nTop 10 model drivers:")
print(importance_df.head(10))