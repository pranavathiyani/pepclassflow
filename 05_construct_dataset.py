#!/usr/bin/env python3
"""
PepClassFlow | Step 5: Dataset Construction
Merges, balances via downsampling, stratified 70/20/10 split.
"""

import argparse
import pandas as pd
from sklearn.model_selection import train_test_split

def construct(pos_csv, neg_csv, test_size, val_size, seed, stats_file):
    pos = pd.read_csv(pos_csv); pos["label"] = 1
    neg = pd.read_csv(neg_csv); neg["label"] = 0

    min_count = min(len(pos), len(neg))
    pos = pos.sample(n=min_count, random_state=seed)
    neg = neg.sample(n=min_count, random_state=seed)

    dataset = pd.concat([pos, neg]).sample(frac=1, random_state=seed).reset_index(drop=True)
    X, y    = dataset.drop("label", axis=1), dataset["label"]

    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=(test_size + val_size), stratify=y, random_state=seed)

    X_test, X_val, y_test, y_val = train_test_split(
        X_temp, y_temp,
        test_size=val_size / (test_size + val_size),
        stratify=y_temp, random_state=seed)

    for df, y_, name in [(X_train, y_train, "train"),
                         (X_test,  y_test,  "test"),
                         (X_val,   y_val,   "val")]:
        out = df.copy(); out["label"] = y_.values
        out.to_csv(f"{name}.csv", index=False)

    with open(stats_file, "w") as f:
        f.write(f"total_balanced\t{len(dataset)}\n")
        f.write(f"train_size\t{len(X_train)}\n")
        f.write(f"test_size\t{len(X_test)}\n")
        f.write(f"val_size\t{len(X_val)}\n")
        f.write(f"n_features\t{X.shape[1]}\n")
        f.write(f"positive_count\t{min_count}\n")
        f.write(f"negative_count\t{min_count}\n")

    print(f"[DATASET] Train: {len(X_train)} | Test: {len(X_test)} | "
          f"Val: {len(X_val)} | Features: {X.shape[1]}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--positive",  required=True)
    parser.add_argument("--negative",  required=True)
    parser.add_argument("--test_size", type=float, default=0.20)
    parser.add_argument("--val_size",  type=float, default=0.10)
    parser.add_argument("--seed",      type=int,   default=42)
    parser.add_argument("--stats",     required=True)
    args = parser.parse_args()
    construct(args.positive, args.negative, args.test_size,
              args.val_size, args.seed, args.stats)
