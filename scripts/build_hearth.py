#!/usr/bin/env python3
"""Desk night scene and the three hearth cards.

The desk and project cards use
CSS for lamp, steam, and coals, and outlined chapter type so the letterforms
match the forge map.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_atelier as A  # noqa: E402
import typeset as ts  # noqa: E402


def ornament(cx: float, y: float, half: float = 48) -> str:
    return f"""<g opacity=".8">
  <path d="M{cx - half} {y} H{cx - 8}" stroke="#C9A227" stroke-width="1"/>
  <path d="M{cx + 8} {y} H{cx + half}" stroke="#C9A227" stroke-width="1"/>
  <path d="M{cx} {y - 4} L{cx + 4} {y} L{cx} {y + 4} L{cx - 4} {y} Z" fill="#C9A227"/>
</g>"""


def _rivets(x: float, y: float, w: float, h: float, fill: str = "#8A6E1F") -> str:
    bits = []
    for px, py in (
        (x + 6, y + 6),
        (x + w - 6, y + 6),
        (x + 6, y + h - 6),
        (x + w - 6, y + h - 6),
    ):
        bits.append(f'<circle cx="{px}" cy="{py}" r="1.5" fill="{fill}"/>')
    return "\n".join(bits)


def css_sparks(prefix: str, pts: list[tuple[float, float]]) -> tuple[str, str]:
    rules, groups = [], []
    for i, (x, y) in enumerate(pts):
        cls = f"{prefix}-{i}"
        name = f"{prefix.replace('-', '_')}_{i}"
        dur = 2.4 + (i % 4) * 0.28
        delay = i * 0.32
        rules.append(
            f".{cls}{{opacity:.25;animation:{name} {dur:.2f}s ease-in-out infinite;animation-delay:{delay:.2f}s}}"
            f"@keyframes {name}{{0%,100%{{opacity:.2;transform:translate(0,0)}}"
            f"50%{{opacity:1;transform:translate(0,-9px)}}}}"
        )
        groups.append(
            f'<circle class="{cls}" cx="{x}" cy="{y}" r="1.7" fill="#F2C14E"/>'
        )
    return "\n".join(rules), "\n".join(groups)


def css_steam(origin: tuple[float, float], count: int = 4) -> tuple[str, str]:
    ox, oy = origin
    rules, groups = [], []
    for i in range(count):
        cls = f"hob-steam-{i}"
        name = f"hobSteam{i}"
        delay = i * 0.45
        dx, dy = 4 + i * 5, -42 - i * 6
        rules.append(
            f".{cls}{{opacity:.2;animation:{name} 3.1s linear infinite;animation-delay:{delay:.2f}s}}"
            f"@keyframes {name}{{0%{{opacity:.15;transform:translate(0,0)}}"
            f"22%{{opacity:.55;transform:translate({dx * 0.3:.0f}px,{-abs(dy) * 0.28:.0f}px)}}"
            f"100%{{opacity:0;transform:translate({dx}px,{dy}px)}}}}"
        )
        groups.append(
            f'<ellipse class="{cls}" cx="{ox + i * 7}" cy="{oy}" rx="{6 + i}" ry="{9 + i}" fill="#8A9098"/>'
        )
    return "\n".join(rules), "\n".join(groups)


def plate_frame(w: int, h: int) -> str:
    return (
        f'<rect width="{w}" height="{h}" fill="#17181C"/>'
        f'<rect x="8" y="8" width="{w - 16}" height="{h - 16}" fill="none" stroke="#8A6E1F" stroke-width="1" opacity=".55"/>'
    )


def bankers_lamp(x: float, y: float) -> str:
    """Brass desk lamp. Shade is gold, stem is iron, glow is CSS."""
    return f"""<g class="desk-lamp">
  <ellipse class="desk-glow" cx="{x + 36}" cy="{y - 8}" rx="78" ry="70" fill="url(#lampGlow)"/>
  <rect x="{x + 28}" y="{y + 78}" width="16" height="8" fill="#2A2D35"/>
  <rect x="{x + 22}" y="{y + 84}" width="28" height="6" fill="#8A6E1F"/>
  <path d="M{x + 36} {y + 78} C{x + 36} {y + 48} {x + 18} {y + 36} {x + 18} {y + 18}" fill="none" stroke="#8A6E1F" stroke-width="4"/>
  <path d="M{x - 8} {y + 14} L{x + 62} {y + 8} L{x + 58} {y + 28} L{x - 4} {y + 32} Z" fill="#C9A227"/>
  <path d="M{x - 2} {y + 16} L{x + 54} {y + 11} L{x + 51} {y + 24} L{x + 1} {y + 28} Z" fill="#1B1D22"/>
  <ellipse class="desk-bulb" cx="{x + 26}" cy="{y + 22}" rx="16" ry="7" fill="#F2C14E"/>
</g>"""


def notebook(x: float, y: float) -> str:
    return f"""<g>
  <rect x="{x}" y="{y}" width="132" height="52" fill="#2A2D35"/>
  <rect x="{x}" y="{y}" width="132" height="5" fill="#C9A227"/>
  <rect x="{x + 10}" y="{y + 16}" width="78" height="3" fill="#4E535D"/>
  <rect x="{x + 10}" y="{y + 26}" width="96" height="3" fill="#4E535D"/>
  <rect x="{x + 10}" y="{y + 36}" width="62" height="3" fill="#4E535D"/>
  <rect x="{x + 108}" y="{y + 14}" width="14" height="22" fill="#1B1D22"/>
  <path d="M{x + 122} {y + 18} L{x + 148} {y + 6}" stroke="#8A6E1F" stroke-width="2"/>
  <rect x="{x + 146}" y="{y}" width="5" height="16" fill="#C9A227"/>
</g>"""


def night_window() -> str:
    """Draw the distant shore on a small pixel grid behind the opening sash."""
    import nightfall as N

    N.layer(156, 96)
    for y in range(96):
        N.rect(0, y, 156, 1, N.mix("13182b", "a64e42", y / 100))
    for i in range(45):
        N.rect(N.rng.randrange(155), N.rng.randrange(58), 1, 1, "#d6a979")
    N.ridge(
        [(0, 50), (32, 39), (75, 66), (116, 57), (156, 37)], 74, "#4c3443", "#a65b53"
    )
    N.ridge([(0, 53), (49, 68), (92, 75), (156, 53)], 78, "#28303d", "#504154", 12)
    for x in [22, 32, 43, 57, 66, 124, 135]:
        y = N.rng.randrange(66, 72)
        N.rect(x, y, 8, 78 - y, "#141824")
        N.draw.polygon([(x - 1, y), (x + 4, y - 5), (x + 8, y)], "#151928")
        N.rect(x + 2, y + 1, 2, 3, "#ffbd58")
    for y in range(78, 96):
        N.rect(0, y, 156, 1, N.mix("77404a", "22293a", (y - 78) / 17))
        for j in range(3):
            N.rect(
                94 + N.rng.randrange(-10, 10),
                y,
                N.rng.randrange(1, 9),
                1,
                N.rng.choice(["#ff9554", "#ab5746", "#743345"]),
            )
    for x, h in [(2, 76), (10, 51), (19, 34), (140, 46), (151, 65)]:
        N.pine(x, 95, h, "#111722", "#272435")
    return f"""<g transform="translate(550 27)" xmlns:xlink="http://www.w3.org/1999/xlink">
      <rect x="-9" y="-9" width="330" height="210" fill="#392c2a" stroke="#9a6c34" stroke-width="2"/>
      <g transform="scale(2)">{N.png()}</g>
      <g class="desk-moon">{A.blood_moon(188, 68, 33)}</g>
      <g clip-path="url(#pane)"><g class="flyby"><g transform="scale(1.35)">{N.flight()}</g></g></g>
      <path d="M67 0V192 M275 0V192" stroke="#271d22" stroke-width="7"/>
      <path d="M70 0V192 M278 0V192" stroke="#94603a" stroke-width="1.5"/>
      <rect x="-15" y="195" width="342" height="10" fill="#754431"/>
      <path d="M-15 195H327" stroke="#ed9c57" stroke-width="2"/>
    </g>"""


def build_desk() -> None:
    w, h = 900, 340
    spark_css, sparks = css_sparks(
        "desk-spark", [(291, 83), (348, 65), (385, 95), (465, 61)]
    )
    steam_css, steam = css_steam((802, 245), 3)
    stars_css, stars = A.twinkle_stars(
        [
            (86, 91, 5, "3s"),
            (199, 74, 6, "2s"),
            (223, 135, 4, "4s"),
            (128, 65, 3, "3.4s"),
        ]
    )
    css = f"""
    {spark_css}
    {steam_css}
    {stars_css}
    .desk-glow,.desk-moon{{animation:glow 3s ease-in-out infinite alternate}}
    @keyframes glow{{from{{opacity:.7}}to{{opacity:1}}}}
    .desk-polaroid{{transform:rotate(-4deg);transform-origin:150px 160px}}
    .lid{{animation:blink 5s steps(1) infinite}}
    @keyframes blink{{0%,46%,51%{{opacity:0}}43%,49%{{opacity:1}}}}
    .love{{animation:love 4s steps(10) infinite}}
    @keyframes love{{0%,100%{{opacity:0}}25%,70%{{opacity:1}}100%{{transform:translateY(-18px)}}}}
    .cursor{{animation:cursor 1.3s steps(1) infinite}}
    @keyframes cursor{{50%{{opacity:0}}}}
    .flyby{{animation:cross 13s linear infinite}}
    @keyframes cross{{from{{transform:translate(-65px,63px)}}to{{transform:translate(332px,41px)}}}}
    .pose1,.pose2,.pose3{{opacity:0}}
    .pose0{{animation:lift 1.1s steps(1) infinite}}
    .pose3{{animation:dip 1.1s steps(1) infinite}}
    .pose1{{animation:glide 1.1s steps(1) infinite}}
    @keyframes lift{{0%,88%{{opacity:1}}30%{{opacity:0}}}}
    @keyframes dip{{0%,69%{{opacity:0}}48%{{opacity:1}}}}
    @keyframes glide{{0%,48%,88%{{opacity:0}}30%,69%{{opacity:1}}}}
    @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.lid{{opacity:0}}.flyby{{transform:translate(161px,54px)}}}}
    """
    extra_defs = """
    <clipPath id="pane"><rect width="312" height="192"/></clipPath>
    <radialGradient id="lampGlow">
      <stop stop-color="#ffcf67" stop-opacity=".7"/>
      <stop offset="1" stop-color="#e45e21" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="moonHalo">
      <stop stop-color="#ff9846"/><stop offset="1" stop-color="#ff7e3c" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="pine" x2="0" y2="1">
      <stop stop-color="#17232d"/><stop offset="1" stop-color="#406358"/>
    </linearGradient>
    """
    photo = f"""<g class="desk-polaroid">
      <rect x="43" y="36" width="228" height="268" fill="#0f1013" opacity=".75"/>
      <rect x="35" y="28" width="228" height="268" fill="#eee4d2" stroke="#b58945" stroke-width="2"/>
      <rect x="50" y="43" width="198" height="182" fill="url(#pine)"/>
      <path d="M50 178L80 159 145 183 201 155 248 164V225H50Z" fill="#182322"/>
      {stars}
      <ellipse cx="150" cy="209" rx="74" ry="10" fill="#0e1418"/>
      {A.rle_rects(A.DRAGON_SIT,84,72,4.5)}
      <g class="lid">{A.shut_eyes(84,72,4.5)}</g>
      <g class="love">{A.rle_rects(A.HEART,202,107,3.5)}</g>
      <path d="M112 17L188 21 186 46 110 42Z" fill="#d6b16c" opacity=".82"/>
      {ts.outline("First useful commit","heading",149,253,"#241c1c","middle",size=18,face="display",caps=False,max_width=193)}
      {ts.outline("the night it compiled","standfirst",149,276,"#66462f","middle",size=15)}
    </g>"""
    keys = "".join(
        f'<rect x="{385+i*16}" y="{258+j*10}" width="13" height="7" rx="1" fill="{("#786359" if j==0 else "#534a4c")}"/>'
        for j in range(3)
        for i in range(13)
    )
    body = f"""{plate_frame(w,h)}
      <path d="M294 20V241M518 20V241" stroke="#282127" stroke-width="2"/>
      {night_window()}
      <rect x="10" y="238" width="880" height="92" fill="#3b2524"/>
      <path d="M10 240H890 M10 304H890 M10 326H890" stroke="#84502f" stroke-width="3"/>
      <path d="M12 277H888 M12 310H888" stroke="#271d22" stroke-width="3"/>
      {bankers_lamp(286,155)}
      {sparks}
      <rect x="472" y="215" width="30" height="30" fill="#514345"/>
      <rect x="441" y="241" width="92" height="6" fill="#a5753c"/>
      <rect x="367" y="97" width="240" height="134" rx="8" fill="#352e31" stroke="#a6733e" stroke-width="3"/>
      <rect x="375" y="105" width="224" height="116" fill="#0c141a"/>
      <path d="M375 126H599" stroke="#443c35" stroke-width="2"/>
      <circle cx="388" cy="116" r="3.5" fill="#ec6a31"/><circle cx="399" cy="116" r="3.5" fill="#efb94d"/><circle cx="410" cy="116" r="3.5" fill="#76a88b"/>
      <g font-family="monospace" font-size="17" fill="#eadaca">
      <text x="390" y="153">$ cargo build</text>
      <text x="390" y="179" fill="#91ceac">  Finished</text>
      <text x="390" y="205">$</text></g>
      <path class="cursor" fill="#ffb75e" d="M405 191h10v16h-10z"/>
      <rect x="378" y="253" width="220" height="38" rx="5" fill="#1b1920"/>{keys}
      {notebook(625,225)}
      {A.fox_group(655,164,3.6)}
      {A.rle_rects(A.TEACUP,783,244,8)}
      {steam}
      {photo}
      <path d="M10 313H890" stroke="#b77b40"/>
      """
    art = A.svg_wrap(
        w,
        h,
        "The night it compiled",
        "Dragon portrait beside a successful build, a fox on a notebook and a dragon flying past the window.",
        body,
        extra_defs=extra_defs,
        extra_css=css,
    )
    for name in ("desk-night", "desk"):
        A.write(A.OUT / "atelier" / f"{name}.svg", art)


def project_plate(title, caption, content, css):
    stars_css, stars = A.twinkle_stars(
        [
            (45, 86, 4, "3s"),
            (291, 110, 5, "2.5s"),
            (97, 102, 3, "3.5s"),
            (321, 160, 3, "4s"),
        ]
    )
    scene = f"""
    {plate_frame(360,280)}
    {_rivets(12,12,336,256)}
    <ellipse cx="180" cy="149" rx="141" ry="86" fill="url(#lamp)" opacity=".26"/>
    {stars}
    {ts.outline(title,"heading",180,48,"#f5e7ca","middle",face="display",size=29,caps=False,max_width=306)}
    {ornament(180,65,80)}
    <path d="M48 216H312" stroke="#705236" stroke-width="2"/>
    <path d="M85 220H275" stroke="#432f29" stroke-width="2"/>
    {content}
    {ts.outline(caption,"standfirst",180,250,"#f8ca81","middle",size=22,max_width=310)}
    """
    css += (
        stars_css + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    )
    return A.svg_wrap(360, 280, title, caption, scene, extra_css=css)


def build_kettle() -> None:
    steam_css, steam = css_steam((208, 108), 4)
    spark_css, sparks = css_sparks("hob-spark", [(168, 196), (252, 188), (210, 176)])
    css = f"""
.hob-glow{{animation:hobGlow 2.8s ease-in-out infinite}}
@keyframes hobGlow{{0%,100%{{opacity:.5}}50%{{opacity:1}}}}
.hob-lid{{transform-box:fill-box;transform-origin:center;animation:hobLid 1.5s ease-in-out infinite}}
@keyframes hobLid{{0%,100%{{transform:rotate(0deg)}}35%{{transform:rotate(-8deg)}}70%{{transform:rotate(6deg)}}}}
{steam_css}
{spark_css}
"""
    body = f"""<g transform="translate(0 24) scale(.83)">
  <ellipse class="hob-glow" cx="210" cy="218" rx="86" ry="22" fill="url(#hearth)"/>
  <ellipse cx="210" cy="224" rx="70" ry="11" fill="#0F1013"/>
  <ellipse cx="210" cy="222" rx="54" ry="6" fill="#E4572E" opacity=".45"/>
  <path d="M152 158 L108 140 L100 156 L146 182 Z" fill="#2A2D35" stroke="#3A3E48" stroke-width="2"/>
  <path d="M148 156 C150 114 270 114 272 156 L264 208 C262 232 158 232 156 208 Z" fill="#2A2D35" stroke="#3A3E48" stroke-width="2"/>
  <path d="M162 180 H258" stroke="#C9A227" stroke-width="3.2"/>
  <path d="M272 160 C322 158 324 202 268 204" fill="none" stroke="#C9A227" stroke-width="6" stroke-linecap="round"/>
  <ellipse cx="210" cy="132" rx="48" ry="9" fill="#3A3E48"/>
  <rect class="hob-lid" x="196" y="104" width="28" height="18" fill="#C9A227"/>
  <rect x="204" y="98" width="12" height="8" fill="#8A6E1F"/>
{steam}
{sparks}
  {A.rle_rects(A.TEACUP, 318, 206, 5)}
  <g transform="translate(209 186)"><circle r="17" fill="#272128" stroke="#d9a363" stroke-width="2"/>
    <path d="M-9 -7L-2 0L-9 7M1 7H10" fill="none" stroke="#ffedac" stroke-width="3"/>
  </g>
  {A.rle_rects(A.DRAGON_SIT,68,170,2)}
  </g>"""
    art = project_plate("Manus", "Local desktop agent", body, css)
    for name in ("kettle-hob", "kettle"):
        A.write(A.OUT / "atelier" / f"{name}.svg", art)


def hanging_lantern(cx: float, cy: float) -> str:
    return f"""<g>
  <path d="M{cx} 64 V{cy - 48}" stroke="#8A6E1F" stroke-width="2"/>
  <path d="M{cx - 10} {cy - 48} H{cx + 10}" stroke="#C9A227" stroke-width="3"/>
  <ellipse class="keep-halo" cx="{cx}" cy="{cy}" rx="107" ry="92" fill="url(#lamp)"/>
  <rect x="{cx - 22}" y="{cy - 46}" width="44" height="8" fill="#C9A227"/>
  <path d="M{cx - 24} {cy - 38} L{cx + 24} {cy - 38} L{cx + 20} {cy + 28} L{cx - 20} {cy + 28} Z" fill="#2A2D35"/>
  <path d="M{cx - 18} {cy - 32} L{cx + 18} {cy - 32} L{cx + 16} {cy + 22} L{cx - 16} {cy + 22} Z" fill="#141519"/>
  <rect class="keep-flame" x="{cx - 10}" y="{cy - 18}" width="20" height="32" fill="#F2C14E"/>
  <path d="M{cx} {cy - 32} V{cy + 22} M{cx - 18} {cy - 6} H{cx + 18}" stroke="#1B1D22" stroke-width="1.3"/>
  <rect x="{cx - 24}" y="{cy + 28}" width="48" height="7" fill="#C9A227"/>
  <rect x="{cx - 5}" y="{cy + 35}" width="10" height="12" fill="#8A6E1F"/>
</g>"""


def build_lantern() -> None:
    spark_css, sparks = css_sparks(
        "keep-spark",
        [(88, 118), (196, 96), (210, 168), (78, 176), (154, 64)],
    )
    css = f"""
.keep-halo{{animation:keepHalo 3s ease-in-out infinite}}
@keyframes keepHalo{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}
.keep-flame{{animation:keepFlame 1.8s ease-in-out infinite}}
@keyframes keepFlame{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
{spark_css}
"""
    css += """
    .pendulum{transform-origin:180px 65px;animation:swing 3.2s ease-in-out infinite alternate}
    @keyframes swing{from{transform:rotate(-6deg)}to{transform:rotate(6deg)}}
    """
    body = f"""<g class="pendulum">{hanging_lantern(180,138)}</g>
    <g transform="translate(30 10)">{sparks}</g>
    <path d="M108 187Q144 181 180 194Q216 181 252 187L260 212H100Z" fill="#9b502e" stroke="#c98f42" stroke-width="3"/>
    <path d="M108 184Q144 177 180 191Q216 177 252 184L256 207Q211 202 180 213Q149 202 104 207Z" fill="#f5d8a2"/>
    <path d="M180 191V213M116 191L162 194M125 197L166 200M198 194L232 191M210 199L241 197" stroke="#966441" stroke-width="2" fill="none"/>
    <path d="M204 203L214 201V221L209 217L204 222Z" fill="#bd4425"/>
    """
    art = project_plate("Nuskha Saathi", "Prescriptions in Urdu", body, css)
    A.write(A.OUT / "atelier" / "lantern-keep.svg", art)
    A.write(A.OUT / "atelier" / "lantern.svg", art)


def build_coals() -> None:
    coals = [
        (200, 128, 26, 12, "#A33418"),
        (248, 122, 30, 13, "#E4572E"),
        (300, 130, 24, 11, "#A33418"),
        (224, 140, 22, 9, "#F2A03C"),
        (280, 142, 20, 9, "#E4572E"),
        (262, 118, 14, 8, "#F2C14E"),
    ]
    coal_css = []
    coal_svg = []
    for i, (cx, cy, rx, ry, fill) in enumerate(coals):
        cls = f"coal-bit-{i}"
        coal_css.append(
            f".{cls}{{animation:coalBit{i} {2.2 + i * 0.25}s ease-in-out infinite;animation-delay:{i * 0.2}s}}"
            f"@keyframes coalBit{i}{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}"
        )
        coal_svg.append(
            f'<ellipse class="{cls}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"/>'
        )
    spark_css, sparks = css_sparks(
        "coal-spark", [(214, 92), (262, 78), (312, 94), (238, 86)]
    )
    css = f"""
.coal-halo{{animation:coalHalo 3.2s ease-in-out infinite}}
@keyframes coalHalo{{0%,100%{{opacity:.5}}50%{{opacity:.95}}}}
{"".join(coal_css)}
{spark_css}
"""
    css += """
    .coal-flame{transform-origin:260px 137px;animation:flame .85s steps(4) infinite alternate}
    @keyframes flame{0%{transform:scale(1,.88)}50%{transform:scale(.95,1.05)}100%{transform:scale(1.1,.99)}}
    """
    body = f"""<g transform="translate(-43 52) scale(.86)">
  <ellipse class="coal-halo" cx="260" cy="118" rx="150" ry="56" fill="url(#hearth)"/>
  <ellipse cx="260" cy="148" rx="132" ry="40" fill="#2A2D35"/>
  <ellipse cx="260" cy="144" rx="118" ry="32" fill="#1A1C22"/>
  <path d="M142 144 A118 32 0 0 0 378 144" fill="none" stroke="#8A6E1F" stroke-width="2" opacity=".75"/>
  <rect x="148" y="168" width="8" height="22" fill="#2A2D35"/>
  <rect x="364" y="168" width="8" height="22" fill="#2A2D35"/>
  {chr(10).join(coal_svg)}
  <g class="coal-flame">
  <path fill="#bd3920" d="M225 128V98H233V83H241V96H248V73H256V52H264V65H272V78H280V98H290V86H298V122H290V134H238V128Z"/>
  <path fill="#ff8428" d="M235 127V109H246V116H251V90H260V77H266V97H276V111H286V128H279V136H244V127Z"/>
  <path fill="#ffe48c" d="M250 132V117H258V104H266V114H273V132Z"/>
  </g>
  {sparks}
  </g>"""
    art = project_plate("Ball Possession", "Football tracking", body, css)
    A.write(A.OUT / "atelier" / "coals-dish.svg", art)
    A.write(A.OUT / "atelier" / "ember.svg", art)
    A.write(A.OUT / "atelier" / "koi.svg", art)


def build() -> None:
    build_desk()
    build_kettle()
    build_lantern()
    build_coals()


if __name__ == "__main__":
    build()
