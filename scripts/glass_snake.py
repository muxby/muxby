#!/usr/bin/env python3
"""Embed the animated valley behind Platane/snk without changing its timing."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALLEY = ROOT / "assets" / "atelier" / "dragon-valley.svg"

# 640 by 230 art at four physical pixels per tile. The grid uses snk units.
CANVAS_W, CANVAS_H = 1024, 368
GREEN_ROOT = (
    ":root{--cb:#8f9688;--cs:#fff5b0;--ce:#36334c;--c0:#36334c;"
    "--c1:#286558;--c2:#409f76;--c3:#79db95;--c4:#cef699}"
)


def restyle(svg: str) -> str:
    svg = re.sub(r":root\{[^}]*\}", GREEN_ROOT, svg, count=1)
    # Preserve the generated animation duration on every refresh.
    css = """
    .c{shape-rendering:geometricPrecision;stroke:#edcba638;stroke-width:.7px;fill-opacity:.98}
    .s{filter:drop-shadow(0 0 3px #ff8527)}
    .u{display:none}
    @media(prefers-reduced-motion:reduce){.c,.s{animation:none!important}}
    """
    return svg.replace("</style>", css + "</style>", 1)


def scenery(svg: str) -> str:
    scene = VALLEY.read_text(encoding="utf-8")
    scene = scene[scene.index('<g id="valley"') : scene.rindex("</svg>")]
    # Grid width can differ by one week between years.
    columns = re.findall(r'<rect class="c[^"]*"[^>]* x="([0-9.]+)"', svg)
    if not columns:
        raise ValueError("No contribution cells found")
    left = (CANVAS_W - max(map(float, columns)) - 14) / 2
    return f"""<g transform="scale(1.6)">{scene}</g><g transform="translate(0 30)">
    <rect x="66" y="194" width="892" height="130" rx="8" fill="#121225" fill-opacity=".90" stroke="#ebad67"/>
    <rect x="70" y="198" width="884" height="122" rx="5" fill="none" stroke="#8e594a"/>
    <path fill="#ffd592" d="M66 252l7 7-7 7-7-7zM958 252l7 7-7 7-7-7z"/>
    <g id="grid" transform="translate({left:.2f} 203)">
    """


def glassify(svg: str) -> str:
    svg = restyle(svg)
    open_tag = (
        f'<svg viewBox="0 0 {CANVAS_W} {CANVAS_H}" width="2560" '
        f'height="920" xmlns="http://www.w3.org/2000/svg" '
        'xmlns:xlink="http://www.w3.org/1999/xlink">'
    )
    svg = re.sub(r"<svg\b[^>]*>", open_tag, svg, count=1)
    # Insert scenery after <style>...</style> (or after <desc> if style is first).
    style_end = re.search(r"</style>", svg)
    if not style_end:
        raise ValueError("snake SVG has no style block")
    insert_at = style_end.end()
    svg = svg[:insert_at] + scenery(svg) + svg[insert_at:]
    svg = re.sub(r"</svg>\s*$", "</g></g></svg>\n", svg, count=1)
    return svg


def process(path: Path) -> None:
    original = path.read_text(encoding="utf-8")
    if "Generated with https://github.com/Platane/snk" not in original:
        raise ValueError(f"{path} does not look like a Platane/snk file")
    path.write_text(glassify(original), encoding="utf-8")
    print(f"glassified {path} ({path.stat().st_size} bytes)")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("svgs", nargs="+", type=Path)
    args = parser.parse_args()
    for svg in args.svgs:
        process(svg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
