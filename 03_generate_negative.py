#!/usr/bin/env python3
"""
PepClassFlow | Step 3: Negative Dataset Generation
Length-matched negatives from Swiss-Prot + MMseqs2 redundancy removal.
"""

import argparse
import os
import random
import subprocess
import tempfile
from Bio import SeqIO

VALID_AA = set("ACDEFGHIKLMNPQRSTVWY")

def generate_negatives(positive_fasta, swissprot_fasta, output_fasta,
                       stats_file, threshold, seed):
    random.seed(seed)
    pos_lengths = [len(r.seq) for r in SeqIO.parse(positive_fasta, "fasta")]
    proteins    = list(SeqIO.parse(swissprot_fasta, "fasta"))
    print(f"[NEG_GEN] Need {len(pos_lengths)} negatives | "
          f"Swiss-Prot proteins: {len(proteins)}")

    candidates = []
    for length in pos_lengths:
        for _ in range(200):
            protein = random.choice(proteins)
            seq     = str(protein.seq).upper()
            if len(seq) > length and set(seq).issubset(VALID_AA):
                start = random.randint(0, len(seq) - length)
                candidates.append(seq[start:start + length])
                break

    print(f"[NEG_GEN] Generated {len(candidates)} candidates")

    with tempfile.NamedTemporaryFile(mode='w', suffix='.fasta', delete=False) as tmp:
        for i, seq in enumerate(candidates):
            tmp.write(f">neg_{i}\n{seq}\n")
        tmp_fasta = tmp.name

    cluster_prefix = "mmseqs_cluster"
    tmp_dir        = "mmseqs_tmp"
    os.makedirs(tmp_dir, exist_ok=True)

    subprocess.run([
        "mmseqs", "easy-cluster",
        tmp_fasta, cluster_prefix, tmp_dir,
        "--min-seq-id", str(threshold),
        "--cov-mode", "1", "-c", "0.8",
        "--threads", "4"
    ], check=True, capture_output=True)

    clean_neg = [r for r in SeqIO.parse(f"{cluster_prefix}_rep_seq.fasta", "fasta")
                 if set(str(r.seq).upper()).issubset(VALID_AA)]
    SeqIO.write(clean_neg, output_fasta, "fasta")
    os.remove(tmp_fasta)

    with open(stats_file, "w") as f:
        f.write(f"candidates_generated\t{len(candidates)}\n")
        f.write(f"after_mmseqs_cluster\t{len(clean_neg)}\n")
        f.write(f"similarity_threshold\t{threshold}\n")

    print(f"[NEG_GEN] Final after clustering: {len(clean_neg)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--positive",  required=True)
    parser.add_argument("--swissprot", required=True)
    parser.add_argument("--output",    required=True)
    parser.add_argument("--stats",     required=True)
    parser.add_argument("--threshold", type=float, default=0.40)
    parser.add_argument("--seed",      type=int,   default=42)
    args = parser.parse_args()
    generate_negatives(args.positive, args.swissprot, args.output,
                       args.stats, args.threshold, args.seed)
