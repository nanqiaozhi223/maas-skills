# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Find font sizes / weights in maas-ui that are not --maas-type-* / --maas-weight-* tokens.

Usage:
    uv run scripts/check_typography.py /path/to/maas-ui [--path src/views/KeysView.vue ...]

Reports, per file:
  size     literal font-size (px / rem) or a font: shorthand with a literal size
  weight   literal font-weight (numbers, bold, normal)
  small    any literal size below 12px (always wrong for text)

Icon / svg / avatar / logo / emoji selectors are skipped: their font-size sizes a glyph.
Chart option objects in TypeScript are not scanned. Exit code 1 when anything is found.
"""

import argparse
import re
import sys
from pathlib import Path

SCAN_DIRS = ("src/views", "src/components", "src/layouts", "src/styles")
SKIP_PARTS = ("__tests__", "node_modules", "auth")
SKIP_FILES = {
    "tokens.css",
    "theme-presets.css",
    "transitions.css",
    "AboutView.vue",
    "LegalView.vue",
    "ErrorView.vue",
    "SetupView.vue",
}
# Selectors whose font-size sizes a glyph, not text: icons, avatars, close / chevron /
# check / sort / edit glyph buttons, collapse toggles, decorative dots.
ICON = re.compile(
    r"(icon|anticon|svg|avatar|logo|emoji|glyph|-mark\b|spinner|\bi\b(?![-\w])|close|-x\b|chevron|"
    r"caret|arrow|-check\b|checkbox|pencil|expand|collapse|-locked|-copy|help-button|warning\b|"
    r"::after|::before|pagination button|segmented-item-label|session-device)",
    re.I,
)
SIZE = re.compile(r"(?<![-\w])font-size\s*:\s*([^;}]+)")
WEIGHT = re.compile(r"(?<![-\w])font-weight\s*:\s*([^;}]+)")
SHORTHAND = re.compile(r"(?<![-\w])font\s*:\s*([^;}]+)")
LITERAL_SIZE = re.compile(r"(?<![\w.-])(\d+(?:\.\d+)?)(px|rem)\b")


def css_blocks(text: str, offset_line: int = 0):
    """Yield (line, selector, body) for leaf CSS rules, descending into @media."""
    stack, start, i = [], 0, 0
    while i < len(text):
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            i = len(text) if end < 0 else end + 2
            start = i
            continue
        ch = text[i]
        if ch == "{":
            stack.append((text[start:i].strip(), i + 1))
            start = i + 1
        elif ch == "}":
            if stack:
                selector, body_start = stack.pop()
                body = text[body_start:i]
                if "{" not in body and not selector.startswith("@"):
                    yield (
                        offset_line + text.count("\n", 0, body_start) + 1,
                        selector,
                        body,
                    )
            start = i + 1
        i += 1


def px_values(value: str) -> list[float]:
    out = []
    for num, unit in LITERAL_SIZE.findall(value):
        out.append(float(num) * (16 if unit == "rem" else 1))
    return out


def scan_css(text: str, offset_line: int, rel: str, hits: list):
    for line, selector, body in css_blocks(text, offset_line):
        flat = " ".join(selector.split())
        if all(ICON.search(part) for part in flat.split(",")):
            continue
        for value in SIZE.findall(body):
            value = value.strip()
            if "var(--maas-type" in value or value in ("inherit", "1em", "100%"):
                continue
            sizes = px_values(value)
            if sizes:
                kind = "small" if min(sizes) < 12 else "size"
                hits.append((rel, line, kind, f"{flat[-60:]} {{ font-size: {value} }}"))
        for value in WEIGHT.findall(body):
            value = value.strip()
            if "var(--maas-weight" in value or value == "inherit":
                continue
            hits.append(
                (rel, line, "weight", f"{flat[-60:]} {{ font-weight: {value} }}")
            )
        for value in SHORTHAND.findall(body):
            value = value.strip()
            if value == "inherit":
                continue
            # the size is the token right before an optional /line-height
            size_part = re.split(r"/", value)[0]
            sizes = px_values(size_part)
            weight_literal = re.match(r"(\d{3}|bold|normal)\b", value)
            if sizes:
                kind = "small" if min(sizes) < 12 else "size"
                hits.append((rel, line, kind, f"{flat[-60:]} {{ font: {value} }}"))
            elif weight_literal:
                hits.append((rel, line, "weight", f"{flat[-60:]} {{ font: {value} }}"))


def scan_file(path: Path, root: Path, hits: list):
    rel = str(path.relative_to(root))
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".css":
        scan_css(text, 0, rel, hits)
        return
    for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, re.S):
        scan_css(m.group(1), text.count("\n", 0, m.start(1)), rel, hits)
    template = re.search(r"<template>(.*)</template>", text, re.S)
    if not template:
        return
    base = text.count("\n", 0, template.start(1))
    for offset, raw in enumerate(template.group(1).split("\n")):
        # only literal values; inline styles that already use the tokens are fine
        m = re.search(r"""style=["'][^"']*font-(size|weight)\s*:\s*(\d|bold|normal)[^;"']*""", raw)
        if m and not ICON.search(raw) and not re.search(r"(Outlined|Filled|TwoTone)\b|>[↗→←↑↓×✓▾▸]<", raw):
            hits.append((rel, base + offset + 1, "inline", m.group(0)))


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("repo", help="maas-ui repository root")
    parser.add_argument(
        "--path",
        action="append",
        default=[],
        help="only scan these files (relative to repo)",
    )
    args = parser.parse_args()
    root = Path(args.repo).resolve()
    if not (root / "src/styles/tokens.css").exists():
        sys.exit(f"not a maas-ui repo (src/styles/tokens.css missing): {root}")

    if args.path:
        files = [root / p for p in args.path]
    else:
        files = [
            p
            for d in SCAN_DIRS
            for p in sorted((root / d).rglob("*"))
            if p.suffix in (".vue", ".css")
            and not any(s in p.parts for s in SKIP_PARTS)
            and p.name not in SKIP_FILES
        ]

    hits: list = []
    for path in files:
        scan_file(path, root, hits)

    if not hits:
        print(
            f"OK: every font size and weight in {len(files)} files uses the type tokens"
        )
        return 0
    current = None
    for rel, line, kind, msg in sorted(hits):
        if rel != current:
            print(f"\n{rel}")
            current = rel
        print(f"  {line:>5}  [{kind}] {msg}")
    kinds = {
        k: sum(1 for h in hits if h[2] == k)
        for k in ("small", "size", "weight", "inline")
    }
    summary = ", ".join(f"{k} {v}" for k, v in kinds.items() if v)
    print(
        f"\n{len(hits)} literals in {len({h[0] for h in hits})} files ({summary}). "
        "Map each one to a role in SKILL.md; icon sizing is already skipped."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
