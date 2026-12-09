#!/usr/bin/env bash
# Reproduce every experiment in the paper. Creates the conda env on first run.
set -euo pipefail
cd "$(dirname "$0")"
source "$(conda info --base)/etc/profile.d/conda.sh"
if ! conda env list | grep -q '^stokes-sphere '; then
  conda create -n stokes-sphere python=3.11 -y -q
  conda activate stokes-sphere
  pip install -q -r requirements.txt
else
  conda activate stokes-sphere
fi
STEPS="${STEPS:-2000}"
python stokes_sphere_checks.py
python exp_search_phase.py
for job in "base 1" "base 2" "base 3" "grown 1" "grown 2" "grown 3" "bigram 1" "bigram 2" "wd0 1"; do
  python exp_transformer.py $job "$STEPS" &
done
wait
# the fixed-point experiments (Section 10): transport cost, one block iterated, a task without a direction
for job in "kin0 1" "kin0 2" "kin0.01 1" "kin0.01 2" "kin0.1 1" "kin0.1 2" "kin1 1" "kin1 2" \
           "tied 1" "tied 2" "tiedjfb 1" "tiedjfb 2" "masked 1" "masked 2"; do
  python exp_transformer.py $job "$STEPS" &
done
THREADS=6 python exp_transformer.py long 1 $((4 * STEPS)) &
wait
python make_figures.py
