#!/usr/bin/env python3
"""
PepClassFlow | Step 7: Explainability
SHAP summary and feature importance for best model.
"""

import argparse
import pickle
import shap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def explain(model_pkl, model_name_file, test_csv):
    with open(model_pkl, "rb") as f:  model = pickle.load(f)
    with open(model_name_file) as f:  model_name = f.read().strip()

    test          = pd.read_csv(test_csv)
    X_test        = test.drop("label", axis=1)
    feature_names = X_test.columns.tolist()

    clf = model.named_steps["clf"] if hasattr(model, "named_steps") else model

    if hasattr(model, "named_steps") and "scaler" in model.named_steps:
        X_transformed = model.named_steps["scaler"].transform(X_test)
        X_explain     = pd.DataFrame(X_transformed, columns=feature_names)
    else:
        X_explain = X_test

    X_sample = X_explain.sample(n=min(300, len(X_explain)), random_state=42)
    model_type = type(clf).__name__

    if "XGB" in model_type or "Forest" in model_type:
        explainer = shap.TreeExplainer(clf)
        shap_vals = explainer.shap_values(X_sample)
        if isinstance(shap_vals, list): shap_vals = shap_vals[1]
    else:
        explainer = shap.LinearExplainer(clf, X_sample)
        shap_vals = explainer.shap_values(X_sample)
        if isinstance(shap_vals, list): shap_vals = shap_vals[1]

    plt.figure(figsize=(10, 8))
    shap.summary_plot(shap_vals, X_sample, feature_names=feature_names,
                      max_display=20, show=False)
    plt.title(f"SHAP Summary — {model_name}", fontsize=13, pad=12)
    plt.tight_layout()
    plt.savefig("shap_summary.png", dpi=150, bbox_inches="tight")
    plt.close()

    mean_shap   = np.abs(shap_vals).mean(axis=0)
    feat_imp_df = pd.DataFrame({"Feature": feature_names, "Mean_SHAP": mean_shap})\
                    .sort_values("Mean_SHAP", ascending=False)
    feat_imp_df.head(20).to_csv("top_features.csv", index=False)

    top20 = feat_imp_df.head(20)
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(top20["Feature"][::-1], top20["Mean_SHAP"][::-1],
            color="#2196F3", edgecolor="white")
    ax.set_xlabel("Mean |SHAP Value|")
    ax.set_title(f"Top 20 Features — {model_name}")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig("feature_importance.png", dpi=150)
    plt.close(fig)

    print(f"[EXPLAIN] Top feature: {feat_imp_df.iloc[0]['Feature']}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model",      required=True)
    parser.add_argument("--model_name", required=True)
    parser.add_argument("--test",       required=True)
    args = parser.parse_args()
    explain(args.model, args.model_name, args.test)
