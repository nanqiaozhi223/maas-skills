# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Find page-level spacing in maas-ui that still uses literal px instead of --maas-space-* vars.

Usage:
    uv run scripts/check_spacing.py /path/to/maas-ui [--path src/views/KeysView.vue ...]

Three kinds of candidates, all on page-level selectors only:
  margin   vertical margin of a page module (toolbar, filter bar, tabs, card, grid, section)
  grid     gap of a card grid / page column container
  card     padding of a page-level card or panel
plus inline style="margin..." on top-level template elements and a-row gutters other than 16.

Results are candidates for review, not verdicts. Exit code 1 when any candidate is found.
"""

import argparse
import re
import sys
from pathlib import Path

SCAN_DIRS = ("src/views", "src/components", "src/styles")
SKIP_PARTS = ("__tests__", "node_modules", "auth")
SKIP_FILES = {
    "tokens.css",
    "theme-presets.css",
    "transitions.css",
    "api-key-modal.css",
    # static / public pages are outside the console spacing spec
    "AboutView.vue",
    "LegalView.vue",
    "ErrorView.vue",
    "SetupView.vue",
}

# Judged on the last compound selector, i.e. the element the rule actually styles.
MODULE = re.compile(
    r"(page|toolbar|filter|tabs|switch|alert|notice|hint|summary|stats?\b|stat-row|"
    r"grid|cards?\b|-card|panel|section|hero|layout|header\b|-head\b|-bar\b)",
    re.I,
)
GRID = re.compile(
    r"(page\b|-page|grid|stats\b|-stats|summary|cards\b|-cards|layout|overview)",
    re.I,
)
GRID_EXCLUDE = re.compile(
    r"(toolbar|filter|actions|head|title|label|meta|tags|btn|button|item|switch|tabs|bar\b)",
    re.I,
)
CARD = re.compile(
    r"(-card\b|^\.?card\b|panel\b|-stat\b|^\.?stat-card|metric\b|tile\b)", re.I
)
IGNORE = re.compile(
    r"(ant-(form|table|btn|tag|input|select|picker|dropdown|modal|drawer|popover|tooltip|menu|pagination|"
    r"segmented|radio|checkbox|switch|tabs-tab|card-head)|"
    r"drawer|modal|popover|dropdown|tooltip|\bth\b|\btd\b|\btr\b|\bli\b|button|\bbtn\b|"
    r"::?(before|after|hover|focus)|mobile-card-table|empty-state|sider|app-header|skeleton)",
    re.I,
)
PROP = re.compile(
    r"(?<![-\w])(margin(?:-top|-bottom)?|gap|row-gap|column-gap|padding)\s*:\s*([^;}]+)"
)
PX = re.compile(r"(?<![\w.-])(\d+(?:\.\d+)?)px")
INLINE_MARGIN = re.compile(
    r"""style=["'][^"']*\bmargin(?:-top|-bottom)?\s*:\s*[1-9]\d*px[^"']*["']"""
)
GUTTER = re.compile(r""":gutter=["']\s*([^"']+)["']""")
MIN_PX = 6  # smaller values are hairlines / optical offsets
# Modals, drawers and popovers keep their own inner spacing; the spec does not cover them.
DIALOG_FILE = re.compile(r"(Modal|Dialog|Drawer|Popover|Popup)\.vue$")
TOP_LEVEL_INDENT = 6  # template lines indented this much or less are page modules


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


def literal_px(value: str) -> list[float]:
    value = re.sub(r"var\(--maas-space-[a-z]+\)", "", value)
    return [v for v in map(float, PX.findall(value)) if v >= MIN_PX]


def vertical_margin_px(prop: str, value: str) -> list[float]:
    if prop != "margin":
        return literal_px(value)
    parts = value.split()
    if not parts or "calc(" in value:
        return []
    top = parts[0]
    bottom = parts[2] if len(parts) >= 3 else top
    return literal_px(f"{top} {bottom}")


def scan_css(text: str, offset_line: int, rel: str, hits: list):
    for line, selector, body in css_blocks(text, offset_line):
        for part in selector.split(","):
            target = " ".join(part.split()).split(" ")[-1].split(">")[-1]
            if not target or IGNORE.search(part):
                continue
            for prop, value in PROP.findall(body):
                value = value.strip()
                if prop.startswith("margin") and MODULE.search(target):
                    if vertical_margin_px(prop, value):
                        hits.append(
                            (
                                rel,
                                line,
                                "margin",
                                f"{part.strip()} {{ {prop}: {value} }}",
                            )
                        )
                elif (
                    prop in ("gap", "row-gap", "column-gap")
                    and GRID.search(target)
                    and not GRID_EXCLUDE.search(target)
                ):
                    if literal_px(value):
                        hits.append(
                            (rel, line, "grid", f"{part.strip()} {{ {prop}: {value} }}")
                        )
                elif (
                    prop == "padding"
                    and CARD.search(target)
                    and not GRID_EXCLUDE.search(target)
                ):
                    if literal_px(value) and max(literal_px(value)) >= 12:
                        hits.append(
                            (rel, line, "card", f"{part.strip()} {{ {prop}: {value} }}")
                        )
            break  # one report per rule is enough


def scan_file(path: Path, root: Path, hits: list):
    rel = str(path.relative_to(root))
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".css":
        scan_css(text, 0, rel, hits)
        return
    for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, re.S):
        scan_css(m.group(1), text.count("\n", 0, m.start(1)), rel, hits)
    template = re.search(r"<template>(.*)</template>", text, re.S)
    if not template or "components/" in rel:
        return  # inline margins inside components are usually control-level
    base = text.count("\n", 0, template.start(1))
    for offset, raw in enumerate(template.group(1).split("\n")):
        indent = len(raw) - len(raw.lstrip(" "))
        m = INLINE_MARGIN.search(raw)
        if m and indent <= TOP_LEVEL_INDENT:
            hits.append((rel, base + offset + 1, "inline", m.group(0)))
        g = GUTTER.search(raw)
        if g and any(n != "16" for n in re.findall(r"\d+", g.group(1))):
            hits.append(
                (rel, base + offset + 1, "gutter", f':gutter="{g.group(1)}" (use 16)')
            )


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
            and not DIALOG_FILE.search(p.name)
        ]

    hits: list = []
    for path in files:
        scan_file(path, root, hits)

    if not hits:
        print(f"OK: no literal page-level spacing in {len(files)} files")
        return 0
    current = None
    for rel, line, kind, msg in sorted(hits):
        if rel != current:
            print(f"\n{rel}")
            current = rel
        print(f"  {line:>5}  [{kind}] {msg}")
    kinds = {
        k: sum(1 for h in hits if h[2] == k)
        for k in ("margin", "grid", "card", "inline", "gutter")
    }
    summary = ", ".join(f"{k} {v}" for k, v in kinds.items() if v)
    print(
        f"\n{len(hits)} candidates in {len({h[0] for h in hits})} files ({summary}). "
        "Review each one: spacing inside a card or control is out of scope."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
