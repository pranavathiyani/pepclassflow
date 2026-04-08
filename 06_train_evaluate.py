#!/usr/bin/env python3
"""
PepClassFlow | Step 6: Model Training and Evaluation
RF, SVM, XGBoost, LR with stratified k-fold CV.
"""

import argparse
import pickle
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.ensemble        import RandomForestClassifier
from sklearn.svm             import SVC
from sklearn.linear_model    import LogisticRegression
from sklearn.preprocessing   import StandardScaler
from sklearn.pipeline        import Pipeline
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.metrics         import (roc_auc_score, matthews_corrcoef,
                                     roc_curve, confusion_matrix,
                                     balanced_accuracy_score, recall_score)
from xgboost import XGBClassifier

def specificity(y_true, y_pred):
    tn, fp, _, _ = confusion_matrix(y_true, y_pred).ravel()
    return tn / (tn + fp)

def build_models(seed):
    return {
        "Random Forest":      Pipeline([("clf", RandomForestClassifier(n_estimators=200, random_state=seed, n_jobs=-1))]),
        "SVM":                Pipeline([("scaler", StandardScaler()), ("clf", SVC(kernel="rbf", probability=True, random_state=seed))]),
        "XGBoost":            Pipeline([("clf", XGBClassifier(n_estimators=200, random_state=seed, eval_metric="logloss", verbosity=0))]),
        "Logistic Regression":Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=1000, random_state=seed))])
    }

def train_evaluate(train_csv, test_csv, val_csv, cv_folds, seed):
    train = pd.read_csv(train_csv)
    test  = pd.read_csv(test_csv)

    X_train, y_train = train.drop("label", axis=1), train["label"]
    X_test,  y_test  = test.drop("label", axis=1),  test["label"]

    models  = build_models(seed)
    skf     = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=seed)
    results, cv_rows = [], []
    best_auc, best_name, best_model = -1, "", None

    fig_roc, ax_roc = plt.subplots(figsize=(8, 6))
    colors = ["#2196F3", "#F44336", "#4CAF50", "#FF9800"]

    for (name, model), color in zip(models.items(), colors):
        print(f"[TRAIN] {name}...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]
        auc    = roc_auc_score(y_test, y_prob)
        mcc    = matthews_corrcoef(y_test, y_pred)
        sens   = recall_score(y_test, y_pred)
        spec   = specificity(y_test, y_pred)
        bal    = balanced_accuracy_score(y_test, y_pred)

        cv_res     = cross_validate(model, X_train, y_train, cv=skf,
                                    scoring=["roc_auc", "matthews_corrcoef"],
                                    n_jobs=-1)
        cv_auc_m   = np.mean(cv_res["test_roc_auc"])
        cv_auc_s   = np.std(cv_res["test_roc_auc"])

        results.append({"Model": name, "AUC-ROC": round(auc, 4),
                         "MCC": round(mcc, 4), "Sensitivity": round(sens, 4),
                         "Specificity": round(spec, 4),
                         "Balanced Accuracy": round(bal, 4),
                         f"CV AUC ({cv_folds}-fold)": f"{cv_auc_m:.4f}±{cv_auc_s:.4f}"})

        for fold_auc in cv_res["test_roc_auc"]:
            cv_rows.append({"Model": name, "Fold AUC": round(fold_auc, 4)})

        fpr, tpr, _ = roc_curve(y_test, y_prob)
        ax_roc.plot(fpr, tpr, color=color, lw=2, label=f"{name} (AUC={auc:.3f})")

        if auc > best_auc:
            best_auc, best_name, best_model = auc, name, model

    ax_roc.plot([0, 1], [0, 1], "k--", lw=1)
    ax_roc.set_xlabel("False Positive Rate"); ax_roc.set_ylabel("True Positive Rate")
    ax_roc.set_title("ROC Curves — PepClassFlow"); ax_roc.legend(loc="lower right")
    ax_roc.grid(alpha=0.3); fig_roc.tight_layout()
    fig_roc.savefig("roc_curves.png", dpi=150); plt.close(fig_roc)

    fig_cm, axes = plt.subplots(1, 4, figsize=(18, 4))
    for ax, (name, model) in zip(axes, models.items()):
        cm = confusion_matrix(y_test, model.predict(X_test))
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax, cbar=False)
        ax.set_title(name, fontsize=10)
        ax.set_xlabel("Predicted"); ax.set_ylabel("Actual")
    fig_cm.tight_layout(); fig_cm.savefig("confusion_matrices.png", dpi=150); plt.close(fig_cm)

    pd.DataFrame(results).to_csv("metrics_summary.csv", index=False)
    pd.DataFrame(cv_rows).to_csv("cv_results.csv", index=False)

    with open("best_model.pkl", "wb") as f: pickle.dump(best_model, f)
    with open("best_model_name.txt", "w") as f: f.write(best_name)

    print(f"[TRAIN] Best: {best_name} (AUC={best_auc:.4f})")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--train",    required=True)
    parser.add_argument("--test",     required=True)
    parser.add_argument("--val",      required=True)
    parser.add_argument("--cv_folds", type=int, default=5)
    parser.add_argument("--seed",     type=int, default=42)
    args = parser.parse_args()
    train_evaluate(args.train, args.test, args.val, args.cv_folds, args.seed)
