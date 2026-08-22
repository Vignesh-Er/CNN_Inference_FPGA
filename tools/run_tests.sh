#!/bin/bash
set -e

# Phase 3: Reference model test suite entry point
# Python 3.12.10, numpy 1.26.4
# One command: bash tools/run_tests.sh

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_ROOT"

echo "[1/3] Installing dependencies..."
pip install --quiet -r requirements.txt

echo "[2/3] Generating test vectors (if not present)..."
python -c "import sys; sys.path.insert(0, '.'); from tools import gen_vectors; gen_vectors.generate()"

echo "[3/3] Running reference model tests..."
python -m pytest tests/ -v --tb=short

echo "All tests passed."
