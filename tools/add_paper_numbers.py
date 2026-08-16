#!/usr/bin/env python3
"""
add_paper_numbers.py — Force-canonicalise the '**Paper X.Y**' tagline
at the top of each paper.

Many papers have inconsistent or duplicated numbers (e.g. two papers
labelled III.5). This tool overwrites any existing '**Paper X.Y** ...'
line near the top of a file with the canonical number defined in
PAPER_NUMBERS. If no such line exists, it inserts one after the H1
heading block.

Canonical tagline format:
    **Paper X.Y** — Part Name

Run from project root:
    python3 tools/add_paper_numbers.py            # dry run
    python3 tools/add_paper_numbers.py --apply    # write
"""

import argparse
import re
from pathlib import Path


PART_NAMES = {
    "0":    "Foundations",
    "I":    "Core Theory",
    "II":   "Physics & Processes",
    "III":  "Topology & Computation",
    "IV":   "New Domains",
    "V":    "Financial Applications",
    "VI":   "Accessible Markets",
    "VII":  "Political Economy",
    "VIII": "Empirical",
}


PAPER_NUMBERS = [
    # Part 0 — Foundations (Information Geometry)
    ("0.1",    "CONVEX_INFORMATION"),
    ("0.2",    "CONVEXIFICATION"),
    ("0.3",    "DUAL_TOWER"),
    ("0.4",    "INCOMPLETENESS"),
    ("0.5",    "HOPF_FIBRATION_MIXING"),
    ("0.6",    "INFORMATION_INTELLIGENCE_KNOWING"),
    ("0.7",    "UNITS"),
    ("0.8",    "LIGHTCONE_OF_PRICE"),
    ("0.9",    "MANIFOLD_IS_THE_CHANNEL"),
    # Part I — Core Theory
    ("I.1",    "LAPLACE"),
    ("I.2",    "FK_SIMPLEX"),
    ("I.3",    "MINIMAL_SURFACE"),
    ("I.4",    "CLASSIFICATION"),
    ("I.5",    "CONVERGENCE"),
    # Part II — Physics & Processes
    ("II.1",   "INFORMATION_THEORY"),
    ("II.2",   "HAMILTONIAN_TAILS_COMPLETENESS"),
    ("II.3",   "MARKET_PROCESSES"),
    ("II.4",   "DERIVATIVES_CONVEXITY"),
    ("II.5",   "RENORMALIZATION"),
    ("II.6",   "FOKKER_PLANCK_CFD"),
    ("II.7",   "WHY_MARKETS_DO_EVOLVE_TO_EFFICIENCY_DESPITE_THE_ODD_CRISIS"),
    ("II.8",   "PALINDROMIC_SDE"),
    ("II.9",   "PALINDROMIC_SDE_CONSTRUCTION"),
    ("II.10",  "PALINDROMIC_OPTIONS"),
    ("II.11",  "CFD_METHODS"),
    # Part III — Topology & Computation
    ("III.1",  "FIBER_BUNDLES"),
    ("III.2",  "KNOT_THEORY"),
    ("III.3",  "BRAIDS"),
    ("III.4",  "COMPLEXITY"),
    ("III.5",  "FILTRATIONS"),
    ("III.6",  "MARKET_STRUCTURE_THEOREM"),
    ("III.7",  "PALINDROMIC_BAYES"),
    # Part IV — New Domains
    ("IV.1",   "LLM_MANIFOLD"),
    ("IV.2",   "RANDOM_MATRIX"),
    ("IV.3",   "PATH_INTEGRAL"),
    ("IV.4",   "CHAOS_TAKENS"),
    ("IV.5",   "HYPERCUBE_SHAPLEY"),
    ("IV.6",   "GRASSBERGER_PERCOLATION_GENERATING"),
    ("IV.7",   "SVD_MANIFOLD"),
    ("IV.8",   "STOCHASTIC_CONTROL_KALMAN"),
    ("IV.9",   "CREDIT_RISK"),
    ("IV.10",  "NETWORK_INFORMATION_THEORY"),
    ("IV.11",  "OBSERVERS_AND_CHANNELS"),
    ("IV.12",  "FOREIGN_EXCHANGE"),
    ("IV.13",  "PALINDROMIC_ATTRACTORS"),
    ("IV.14",  "PALINDROMIC_SIMPLICIAL_COMPLEXES"),
    ("IV.15",  "GEOSPATIAL_CONTAGION"),
    # Part V — Financial Applications
    ("V.1",    "PORTFOLIO_GEOMETRY"),
    ("V.2",    "SOBOLEV_OPTIONS_GREEKS"),
    ("V.3",    "MARTINGALE_GEOMETRY"),
    ("V.4",    "PAIRS_TRADING"),
    ("V.5",    "BETTER_INDEX_FUND"),
    ("V.6",    "INTERMARKET_GEOMETRY"),
    ("V.7",    "FIXED_INCOME_YIELD_CURVES"),
    ("V.8",    "VOLATILITY_SURFACE"),
    # Part VI — Accessible Markets
    ("VI.1",   "HORSE_RACING_SPORTS_BETTING_GAMBLING"),
    ("VI.2",   "PREDICTION_MARKETS"),
    ("VI.3",   "ART_MARKET"),
    ("VI.4",   "INFLATION_CAPITAL_FLOWS"),
    ("VI.5",   "CONFIDENCE"),
    ("VI.6",   "BLOODSTOCK_MARKETS"),
    ("VI.7",   "FISHERIES_MARKETS"),
    ("VI.8",   "PALINDROMIC_SEQUENCES"),
    # Part VII — Political Economy
    ("VII.1",  "TOPOLOGY_OF_PRICE"),
    ("VII.2",  "EMU_CASE_STUDY"),
    ("VII.3",  "SECURITIES_LAW_REFORM"),
    ("VII.4",  "IMPOSSIBILITY_OF_CENTRAL_ALLOCATION"),
    ("VII.5",  "MICROECONOMIC_GEOMETRY"),
    ("VII.6",  "WHY_MARKETS_ARE_PALINDROMIC"),
    # Part VIII — Empirical
    ("VIII.1", "REAL_DATA_EXPERIMENTS"),
    ("VIII.2", "MARKET_MICROSTRUCTURE"),
    ("VIII.3", "PALINDROMIC_PARTITION_EFFICIENCY"),
    ("VIII.4", "PEI_EMPIRICAL_RESULTS"),
    ("VIII.5", "FPS_VS_GBM_EMPIRICAL"),
]


EXISTING_TAG_RE = re.compile(r'^\s*\*\*Paper\s+[0IVX]+\.\d+\*\*.*$', re.IGNORECASE)


def canonical_tagline(num: str) -> str:
    part = num.split(".")[0]
    return f"**Paper {num}** — {PART_NAMES[part]}"


def process(content: str, num: str) -> tuple:
    """Return (new_content, action)."""
    lines = content.split("\n")
    tagline = canonical_tagline(num)

    # Locate H1 heading block (first line starting with '# ')
    h1_start = None
    for idx, line in enumerate(lines):
        if line.startswith("# ") and not line.startswith("## "):
            h1_start = idx
            break
    if h1_start is None:
        return content, "NO_H1"

    # End of heading block: next blank line or next heading
    h1_end = h1_start + 1
    while h1_end < len(lines) and lines[h1_end].strip() and not lines[h1_end].startswith("#"):
        h1_end += 1

    # Scan next 12 lines after heading for an existing Paper tag
    replaced = False
    for k in range(h1_end, min(h1_end + 12, len(lines))):
        if EXISTING_TAG_RE.match(lines[k]):
            if lines[k].strip() == tagline:
                return content, "ALREADY_OK"
            lines[k] = tagline
            replaced = True
            break

    if not replaced:
        # Insert blank + tagline + blank after heading block
        insert_at = h1_end
        # Skip a single blank line that may follow the heading
        insertion = []
        if h1_end < len(lines) and lines[h1_end].strip() == "":
            insert_at = h1_end + 1
        insertion = [tagline, ""]
        # Ensure preceding blank line exists
        if insert_at > 0 and lines[insert_at - 1].strip() != "":
            insertion = [""] + insertion
        lines[insert_at:insert_at] = insertion
        return "\n".join(lines), "INSERTED"

    return "\n".join(lines), "REPLACED"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    root = Path(args.root)
    papers_dir = root / "papers"
    counts = {"ALREADY_OK": 0, "REPLACED": 0, "INSERTED": 0, "NO_H1": 0, "MISSING": 0}

    for num, stem in PAPER_NUMBERS:
        fp = papers_dir / f"{stem}.md"
        if not fp.exists():
            counts["MISSING"] += 1
            print(f"  MISSING: {stem}.md")
            continue
        content = fp.read_text(encoding="utf-8")
        new_content, action = process(content, num)
        counts[action] = counts.get(action, 0) + 1
        if new_content != content:
            if args.apply:
                fp.write_text(new_content, encoding="utf-8")
                print(f"  [{action}] {fp.name} → Paper {num}")
            else:
                print(f"  WOULD [{action}] {fp.name} → Paper {num}")

    print("\nSummary:")
    for k, v in counts.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
