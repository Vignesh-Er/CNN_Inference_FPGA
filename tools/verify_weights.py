#!/usr/bin/env python3
"""
Weight tensor verification against EVIDENCE_MANIFEST.md SHA-256 hashes.

Loads the 10 deployed weight tensors and confirms integrity, shape, dtype, range.
"""
import os, hashlib
import numpy as np

def sha256_file(path):
    """Compute SHA-256 hash of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    weights_dir = "evidence/orphan/weights"
    manifest_file = "docs/EVIDENCE_MANIFEST.md"

    if not os.path.isdir(weights_dir):
        print(f"ERROR: {weights_dir} not found")
        return 1

    # Parse manifest (format: | path | build | hash | tier | description |)
    manifest_hashes = {}
    if os.path.exists(manifest_file):
        with open(manifest_file) as f:
            for line in f:
                if "evidence/orphan/weights/" in line and ".npy" in line:
                    parts = [p.strip() for p in line.split("|")]
                    if len(parts) >= 4:
                        path = parts[1]  # evidence/orphan/weights/...
                        hash_val = parts[3]  # SHA-256 hash
                        manifest_hashes[path] = hash_val

    # Expected tensors
    tensors = [
        "Conv1_w.npy", "Conv1_b.npy",
        "Conv2_w.npy", "Conv2_b.npy",
        "Conv3_w.npy", "Conv3_b.npy",
        "Conv4_w.npy", "Conv4_b.npy",
        "DetHead_w.npy", "DetHead_b.npy"
    ]

    print("Weight Tensor Verification")
    print("=" * 80)

    mismatches = 0
    for tensor_name in tensors:
        path = os.path.join(weights_dir, tensor_name)
        if not os.path.exists(path):
            print(f"MISSING: {path}")
            mismatches += 1
            continue

        # Load
        arr = np.load(path)

        # Hash
        actual_hash = sha256_file(path)
        manifest_key = f"evidence/orphan/weights/{tensor_name}"
        expected_hash = manifest_hashes.get(manifest_key, "NOT IN MANIFEST")

        # Report
        status = "OK" if actual_hash == expected_hash else "FAIL"
        print(f"[{status}] {tensor_name:20s} shape={str(arr.shape):20s} "
              f"dtype={arr.dtype} min={arr.min():9.6f} max={arr.max():9.6f}")

        if actual_hash != expected_hash:
            print(f"   Expected hash: {expected_hash}")
            print(f"   Actual hash:   {actual_hash}")
            mismatches += 1

    print("=" * 80)
    if mismatches == 0:
        print(f"PASS: All {len(tensors)} tensors verified OK")
        return 0
    else:
        print(f"FAIL: {mismatches} tensor(s) failed verification")
        return 1

if __name__ == "__main__":
    exit(main())
