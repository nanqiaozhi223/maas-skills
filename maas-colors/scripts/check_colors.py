# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Find text colours in maas-ui that are not --maas-text-* tokens.

Usage:
    uv run scripts/check_colors.py /path/to/maas-ui [--path src/views/KeysView.vue ...]

Reports, per file:
  literal   `color:` set to a hex / rgb / hsl literal
  legacy    old variable names (--maas-ink*, --maas-muted, --maas-caption-text, --ui-text*)
  override  a page or component redefining a --maas-text-* token locally
  inline    literal colour in a template style="..." attribute
  dark      html.dark rule that re-sets a neutral grey literal (tokens are already dark-aware)

Skipped as out of scope: rules that also set a background (text on a coloured fill,
tag / chip palettes), white / near-black text on fills, code-syntax selectors,
auth and static pages. Exit code 1 when anything is found.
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
LEGACY = re.compile(
    r"--(maas-ink(-strong|-muted|-caption)?|maas-muted|maas-caption-text|ui-text(-strong|-muted)?)(?![-\w])"
)
LITERAL = re.compile(r"(#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\))")
TEXT_COLOR = re.compile(
    r"(?<![-\w])(color|-webkit-text-fill-color|caret-color)\s*:\s*([^;}]+)"
)
FILL = re.compile(
    r"(?<![-\w])background(-color|-image)?\s*:\s*(?!transparent|none|inherit)[^;}]+"
)
ON_FILL_TEXT = {"#fff", "#ffffff", "#10230a", "#000", "#000000", "white", "black"}
CODE = re.compile(r"(hljs|token\.|syntax|code-block|shiki|prism|\bpre\b|cm-)", re.I)
# Tag / chip palettes and dark tooltip surfaces pair text with their own fill,
# often set in a sibling rule, so the fill is not in the same block.
PALETTE = re.compile(r"(tag|badge|pill|chip|tone|discount|tooltip|-tip\b|-tip-|tip-head|-ok\b|-fail\b)", re.I)
# Put this comment inside a rule to exempt it on purpose, with a reason:
#   .code-scroll { color: #d4d4d4; /* color-exempt: always-dark code viewer */ }
EXEMPT = "color-exempt"
NEUTRAL = re.compile(
    r"#(f8fafc|f1f5f9|e2e8f0|cbd5e1|94a3b8|64748b|475569|334155|e5e7eb|d1d5db|9ca3af|6b7280)\b",
    re.I,
)


def css_blocks(text: str, offset_line: int = 0):
    """Yield (line, selector, body) for leaf CSS rules, descending into @media."""
    stack, start, i = [], 0, 0
    while i < len(text):
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            i = len(text) if end < 0 else end + 2
            if not stack:
                start = i  # comments inside a body stay in the body (for color-exempt)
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


def scan_css(text: str, offset_line: int, rel: str, hits: list):
    for line, selector, body in css_blocks(text, offset_line):
        flat = " ".join(selector.split())
        short = flat[-60:]
        for m in LEGACY.finditer(body):
            hits.append((rel, line, "legacy", f"{short} {{ ...var({m.group(0)})... }}"))
        # pages must not redefine the shared text tokens (breaks cross-page consistency)
        for m in re.finditer(r"(?<![-\w])(--maas-text(-[a-z]+)?)\s*:", body):
            hits.append((rel, line, "override", f"{short} {{ {m.group(1)}: ... }}"))
        if CODE.search(flat) or PALETTE.search(flat) or EXEMPT in body:
            continue
        on_fill = bool(FILL.search(body))
        for prop, value in TEXT_COLOR.findall(body):
            value = re.sub(r"\s*!important\s*$", "", value.strip())
            if "var(--maas-text" in value and not LITERAL.search(value):
                continue
            lit = LITERAL.search(value)
            if not lit:
                continue
            if value.lower() in ON_FILL_TEXT or on_fill:
                continue
            kind = (
                "dark"
                if flat.startswith("html.dark") and NEUTRAL.search(value)
                else "literal"
            )
            if flat.startswith("html.dark") and kind != "dark":
                continue  # dark palettes for tags / status are reviewed by hand
            if "var(" in value:  # var(--x, #fallback)
                kind = "literal"
            hits.append((rel, line, kind, f"{short} {{ {prop}: {value} }}"))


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
        line = base + offset + 1
        for m in LEGACY.finditer(raw):
            hits.append((rel, line, "legacy", raw.strip()[:90]))
        sm = re.search(r"""style=["']([^"']*)["']""", raw)
        if not sm:
            continue
        style = sm.group(1)
        if FILL.search(style):
            continue
        for prop, value in TEXT_COLOR.findall(style):
            value = value.strip()
            if LITERAL.search(value) and value.lower() not in ON_FILL_TEXT:
                hits.append((rel, line, "inline", f'style="{prop}: {value}"'))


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

    files = (
        [root / p for p in args.path]
        if args.path
        else [
            p
            for d in SCAN_DIRS
            for p in sorted((root / d).rglob("*"))
            if p.suffix in (".vue", ".css")
            and not any(s in p.parts for s in SKIP_PARTS)
            and p.name not in SKIP_FILES
        ]
    )
    hits: list = []
    for path in files:
        scan_file(path, root, hits)

    if not hits:
        print(
            f"OK: every text colour in {len(files)} files uses the --maas-text-* tokens"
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
        for k in ("literal", "inline", "dark", "legacy", "override")
    }
    summary = ", ".join(f"{k} {v}" for k, v in kinds.items() if v)
    print(
        f"\n{len(hits)} colours in {len({h[0] for h in hits})} files ({summary}). "
        "Map each to a role in SKILL.md; text on coloured fills is already skipped."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
