#!/usr/bin/env python3
"""
PepClassFlow | Step 1: Sequence Preprocessing
Removes duplicates and sequences with non-canonical amino acids.
"""

import argparse
from Bio import SeqIO

VALID_AA = set("ACDEFGHIKLMNPQRSTVWY")

def preprocess(input_file, output_file, stats_file):
    seen, clean = set(), []
    n_total = n_duplicate = n_invalid = 0

    for record in SeqIO.parse(input_file, "fasta"):
        n_total += 1
        seq = str(record.seq).upper().strip()
        if not set(seq).issubset(VALID_AA):
            n_invalid += 1
            continue
        if seq in seen:
            n_duplicate += 1
            continue
        seen.add(seq)
        record.seq = record.seq.__class__(seq)
        clean.append(record)

    SeqIO.write(clean, output_file, "fasta")

    with open(stats_file, "w") as f:
        f.write(f"total_input\t{n_total}\n")
        f.write(f"removed_invalid\t{n_invalid}\n")
        f.write(f"removed_duplicate\t{n_duplicate}\n")
        f.write(f"clean_sequences\t{len(clean)}\n")

    print(f"[PREPROCESS] Input: {n_total} | Invalid: {n_invalid} | "
          f"Duplicates: {n_duplicate} | Clean: {len(clean)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input",  required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--stats",  required=True)
    args = parser.parse_args()
    preprocess(args.input, args.output, args.stats)
