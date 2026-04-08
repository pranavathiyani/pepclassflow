#!/usr/bin/env python3
"""
PepClassFlow | Step 2: Swiss-Prot Fetch
Checks for local Swiss-Prot FASTA, downloads if not found.
"""

import argparse
import gzip
import os
import shutil
import urllib.request

def fetch_swissprot(local_path, url, output):
    if os.path.exists(local_path):
        print(f"[SWISSPROT] Found local file: {local_path}")
        shutil.copy(local_path, output)
        return

    gz_local = local_path + ".gz"
    if os.path.exists(gz_local):
        print(f"[SWISSPROT] Found local gz, decompressing...")
        with gzip.open(gz_local, 'rb') as f_in, open(output, 'wb') as f_out:
            shutil.copyfileobj(f_in, f_out)
        return

    print(f"[SWISSPROT] Downloading from {url} ...")
    gz_tmp = "uniprot_sprot.fasta.gz"
    urllib.request.urlretrieve(url, gz_tmp)
    print("[SWISSPROT] Decompressing...")
    with gzip.open(gz_tmp, 'rb') as f_in, open(output, 'wb') as f_out:
        shutil.copyfileobj(f_in, f_out)
    os.remove(gz_tmp)
    print(f"[SWISSPROT] Ready: {output}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--local",  required=True)
    parser.add_argument("--url",    required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    fetch_swissprot(args.local, args.url, args.output)
