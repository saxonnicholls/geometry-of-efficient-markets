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
# do the savings stack?
for sd in 1 2 3; do for m in "grown+bigram" "grown+kin0.01" "grown+bigram+kin0.01"; do
  python exp_transformer.py "$m" $sd "$STEPS" &
done; done
wait
# the renormalisation step with the rescaling (Section 10): steps are set so that arithmetic matches
r() { python exp_transformer.py "$1" "$2" "$3" && { [ "$3" = "$STEPS" ] || mv "run_$1_$2.json" "run_$1@$3_$2.json"; }; }
for sd in 1 2; do
  r "rg+K8" $sd $STEPS & r "rg+K8+jfb" $sd $STEPS & r "masked+rg+K8" $sd $STEPS & r "masked+rg+K8+jfb" $sd $STEPS &
  r "masked+rg+K8+jfb+jr1" $sd $STEPS &
done
r "masked+rg+K8+jfb+jr0.1" 1 $STEPS & r "masked+rg+K8+jr1" 1 $STEPS &
wait
for sd in 1 2; do
  r "rg+K8+jfb" $sd $((STEPS * 24 / 10)) & r "rg+K2+jfb" $sd $((STEPS * 3)) & r "rg+K3+jfb" $sd $((STEPS * 12 / 5)) &
  r "rg+K4+jfb" $sd $((STEPS * 2)) & r "rg+K6+jfb" $sd $((STEPS * 3 / 2)) &
  r "masked+rg+K8" $sd $((STEPS * 5 / 2)) & r "masked+rg+K8+jfb" $sd $((STEPS * 5 / 2)) &
done
wait
for sd in 1 2; do   # equal block parameters: width 256
  ( export WIDTH=256; python exp_transformer.py "rg+K2+jfb" $sd $((STEPS * 3 / 4)) && mv "run_rg+K2+jfb_$sd.json" "run_w256+rg+K2+jfb@$((STEPS * 3 / 4))_$sd.json"
    python exp_transformer.py "rg+K3+jfb" $sd $((STEPS * 3 / 5)) && mv "run_rg+K3+jfb_$sd.json" "run_w256+rg+K3+jfb@$((STEPS * 3 / 5))_$sd.json" ) &
done
wait
python make_figures.py
