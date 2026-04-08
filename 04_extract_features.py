#!/usr/bin/env python3
"""
PepClassFlow | Step 4: Feature Extraction
Extracts AAC, DPC, PCP using Pfeature for positive and negative sets.
"""

import argparse
import os
import subprocess
import pandas as pd

FEATURES = ["AAC", "DPC", "PCP"]

def extract_pfeature(fasta_file, label, out_csv):
    dfs = []
    for feat in FEATURES:
        out_tmp = f"{label}_{feat}.csv"
        subprocess.run([
            "pfeature_comp", "-i", fasta_file,
            "-j", feat, "-o", out_tmp
        ], check=True, capture_output=True)
        dfs.append(pd.read_csv(out_tmp))
        os.remove(out_tmp)
    combined = pd.concat(dfs, axis=1)
    combined.to_csv(out_csv, index=False)
    print(f"[FEATURES] {label}: {combined.shape[0]} seqs, "
          f"{combined.shape[1]} features")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--positive", required=True)
    parser.add_argument("--negative", required=True)
    parser.add_argument("--out_pos",  required=True)
    parser.add_argument("--out_neg",  required=True)
    args = parser.parse_args()
    extract_pfeature(args.positive, "positive", args.out_pos)
    extract_pfeature(args.negative, "negative", args.out_neg)
