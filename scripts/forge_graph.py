"""Restyle the original night-rainbow chart, preserving the generated metrics."""

from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "atelier"


def forge(svg):
    # One triplet per isometric cuboid, ordered top, left and right.
    faces = list(
        re.finditer(
            r'<animate attributeName="fill" values="rgb\(([^)]+)\)[^"]*"[^>]*></animate>',
            svg,
        )
    )
    if len(faces) < 1000 or len(faces) % 3:
        raise ValueError("Unexpected isometric chart format")
    palette = [
        ("354644", "263432", "1d292a"),
        ("78b1a0", "46786a", "34594f"),
        ("ffbf55", "cf7d30", "934125"),
        ("ff8843", "db5127", "9a2d1d"),
        ("fff0a2", "ffbb47", "de5c29"),
    ]
    # Derive levels from the top face brightness before removing the hue cycle.
    colors = []
    for i in range(0, len(faces), 3):
        value = max(map(int, faces[i][1].split(",")))
        level = sum(value > t for t in (90, 120, 145, 170))
        colors.extend((c, level, (i // 21) * 0.13) for c in palette[level])

    def color_face(m):
        c, level, delay = next(pairs)
        if not level:
            return f' fill="#{c}">'
        return f' fill="#{c}"><animate attributeName="fill" values="#{c};#{c};#ffdc86;#{c}" keyTimes="0;0.90;0.95;1" dur="8s" begin="-{delay:.2f}s" repeatCount="indefinite"/>'

    pairs = iter(colors)
    svg = re.sub(">" + faces[0].re.pattern, color_face, svg)
    # Assign legend and donut sectors the same set of swatches in source order.
    split = svg.index('<g transform="translate(40, 520)">')
    lanes = svg[split:]
    swatches = list(
        dict.fromkeys(re.findall('fill="(#[0-9a-fA-F]{6})" stroke="#00000f"', lanes))
    )
    for old, new in zip(
        swatches, ["#e66232", "#f8bd59", "#79b6a5", "#ba5545", "#eee4cc", "#5e6671"]
    ):
        lanes = lanes.replace(old, new)
    svg = svg[:split] + lanes
    for old, new in [
        ("#00000f", "#111519"),
        ("#eeeeff", "#f0e8d5"),
        ("#aaaaaa", "#c4b395"),
        ("rgb(255,200,55)", "#f2b849"),
    ]:
        svg = svg.replace(old, new)
    projector = (
        (ASSETS / "projector.svg").read_text().split(">", 1)[1].split("</svg>")[0]
    )
    egg = (ASSETS / "hatchling.svg").read_text().split(">", 1)[1].split("</svg>")[0]
    panel = projector.replace("<!-- hatchling -->", egg)
    trim = f"""<rect x="7" y="7" width="1266" height="836" fill="none" stroke="#92672f"/>
    <text x="38" y="65" style="font: 31px Georgia,serif;letter-spacing:4px" fill="#f5d39a">COMMIT MOUNTAINS</text>
    <path stroke="#a07639" d="M40 85H430"/>
    <g transform="translate(404 12) scale(.79)">{panel}</g>"""
    svg = svg.replace("</rect>", "</rect>" + trim, 1)
    ET.fromstring(svg)
    return svg


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    (folder / "profile-forge.svg").write_text(
        forge((folder / "profile-night-rainbow.svg").read_text())
    )
