#!/usr/bin/env python3
"""
fix_math_tags.py — Strip \\tag{N} from fenced ```math``` blocks.

GitHub's KaTeX is inconsistent with \\tag{...} — it often causes the entire
equation to render character-by-character down the page instead of as a line.
The fix: remove \\tag{N} from the math body and emit the equation number as
plain text on the next line: "(Equation N)".

Applies to:
  - Fenced ```math``` blocks (multi-line display math)
  - Inline $...$  and display $$...$$ math  (\\tag stripped; no text appended)

Usage:
    python3 tools/fix_math_tags.py              # dry run
    python3 tools/fix_math_tags.py --apply      # apply
"""

import argparse
import re
from pathlib import Path


TAG_RE = re.compile(r'\\tag\s*\{([^}]*)\}')


def process(content: str) -> tuple:
    """Return (new_content, n_stripped)."""
    lines = content.split("\n")
    out = []
    in_math = False
    n_stripped = 0
    buf = []
    buf_tag = None

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not in_math and stripped == "```math":
            in_math = True
            buf = [line]
            buf_tag = None
            i += 1
            continue

        if in_math:
            if stripped == "```":
                in_math = False
                # Flush: emit buf with tags stripped, append (Equation N) if any
                out.extend(buf)
                out.append(line)
                if buf_tag is not None:
                    # Add blank line then equation label
                    out.append("")
                    out.append(f"(Equation {buf_tag})")
                    # Insert a following blank line if next line isn't blank
                    if i + 1 < len(lines) and lines[i + 1].strip() != "":
                        out.append("")
                i += 1
                continue
            # Strip any \tag{N} in this line
            m = TAG_RE.search(line)
            if m:
                buf_tag = m.group(1)
                new_line = TAG_RE.sub("", line).rstrip()
                n_stripped += 1
                buf.append(new_line)
            else:
                buf.append(line)
            i += 1
            continue

        # Outside math blocks: also strip \tag from inline/display $...$
        if "\\tag" in line:
            new_line = TAG_RE.sub("", line)
            if new_line != line:
                n_stripped += 1
            out.append(new_line)
        else:
            out.append(line)
        i += 1

    return "\n".join(out), n_stripped


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    root = Path(args.root)
    files = []
    for d in ("papers", "navigation", "book"):
        p = root / d
        if p.exists():
            files.extend(sorted(p.glob("*.md")))
    readme = root / "README.md"
    if readme.exists():
        files.append(readme)

    total = 0
    changed = 0
    for fp in files:
        content = fp.read_text(encoding="utf-8")
        new_content, n = process(content)
        if n > 0 and new_content != content:
            total += n
            changed += 1
            if args.apply:
                fp.write_text(new_content, encoding="utf-8")
                print(f"  FIXED {fp.name}: stripped {n} \\tag commands")
            else:
                print(f"  WOULD FIX {fp.name}: {n} \\tag commands")

    print(f"\nTotal: {total} tags stripped across {changed} files")


if __name__ == "__main__":
    main()
