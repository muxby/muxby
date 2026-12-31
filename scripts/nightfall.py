"""Pixel scenery and sprite animation for the profile. Rebuild with Python + Pillow."""

from base64 import b64encode
from io import BytesIO
from math import sin, hypot
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "assets" / "atelier"


def layer(w, h):
    global canvas, draw, rng
    canvas = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(canvas)
    rng = Random(1242)


def png():
    stream = BytesIO()
    canvas.save(stream, "PNG", optimize=True)
    w, h = canvas.size
    data = b64encode(stream.getvalue()).decode()
    return f'<image width="{w}" height="{h}" style="image-rendering:pixelated" xlink:href="data:image/png;base64,{data}"/>'


def mix(a, b, t):
    t = min(1, max(0, t))
    return tuple(
        round(i * (1 - t) + j * t) for i, j in zip(bytes.fromhex(a), bytes.fromhex(b))
    )


def rect(x, y, w, h, c):
    draw.rectangle((x, y, x + w - 1, y + h - 1), c)


def dot(x, y, r, c):
    draw.ellipse((x - r, y - r, x + r, y + r), c)


def pine(x, y, h, c, light):
    rect(x, y - h, 1, h, c)
    for j in range(2, h - 1):
        span = int(j * 0.19 * (0.6 + 0.4 * (j % 5) / 4))
        a, b = span + rng.randrange(2), span + rng.randrange(2)
        rect(x - a, y - h + j, a + b + 1, 1, c)
        if j % 3 == 0:
            rect(x + b - 1, y - h + j, 2, 1, light)


def ridge(points, base, c, light, trees=0):
    for (x, y), (xx, yy) in zip(points, points[1:]):
        for i in range(x, xx):
            top = round(
                y
                + (yy - y) * (i - x) / (xx - x)
                + 1.6 * sin(i * 0.19)
                + sin(i * 0.52)
                + rng.uniform(-1, 1)
            )
            top = min(top, base - 1)
            rect(i, top, 1, base - top, c)
            if trees and rng.random() < 0.31:
                pine(i, top + 2, rng.randint(4, trees), c, light)
            elif rng.random() < 0.72:
                rect(i, top, 1, rng.randrange(1, 5), light)


def tower(x, y, w, h):
    wall, shadow, rim = "#503653", "#342c4e", "#f69a71"
    rect(x, y, w, h, wall)
    rect(x, y, w // 2, h, shadow)
    rect(x + w - 2, y, 2, h, "#a45661")
    rect(x + w - 1, y, 1, h, rim)
    for j in (0, 4, h - 4):
        rect(x - 1, y + j, w + 2, 2, shadow)
        rect(x + w - 2, y + j, 3, 1, rim)
    for j in range(y + 7, y + h - 4, 7):
        for i in range(x + 1, x + w - 1, 3):
            rect(i, j, 1, 3, rng.choice(["#ffbe68", "#fff4ad", shadow]))
    tip = x + w // 2
    peak = y - w - 3
    draw.polygon([(x - 2, y), (tip, peak), (x + w + 1, y)], shadow)
    draw.polygon([(tip, peak), (x + w, y - 1), (tip + 1, y - 1)], "#81405a")
    draw.line((tip, peak, x + w, y - 1), rim)
    rect(tip, peak - 6, 1, 7, shadow)
    draw.polygon(
        [(tip - 1, peak - 6), (tip - 9, peak - 5), (tip - 1, peak - 3)], "#ec5146"
    )


def valley():
    layer(640, 230)
    stops = [
        (0, "191b48"),
        (27, "544077"),
        (54, "bd557f"),
        (81, "ff9165"),
        (103, "ffd590"),
        (117, "ff8462"),
        (146, "6b4979"),
        (209, "152338"),
    ]
    for (a, c), (b, d) in zip(stops, stops[1:]):
        for y in range(a, b + 1):
            rect(0, y, 640, 1, mix(c, d, (y - a) / (b - a)))
    for i in range(205):
        rect(
            rng.randrange(640),
            rng.randrange(59),
            1,
            1,
            rng.choice(["#b285b2", "#797299", "#fff1ca"]),
        )
    # Amber lunar disc and its light scattering through the upper atmosphere.
    for y in range(104):
        for x in range(265, 496):
            r = hypot(x - 380, y - 65)
            c = bytes(canvas.getpixel((x, y))[:3]).hex()
            if r < 104:
                draw.point(
                    (x, y),
                    mix(
                        c,
                        "ff9145",
                        0.52 * (1 - r / 104) ** 2 + 0.2 * (r < 36) + 0.08 * (r < 45),
                    ),
                )
    dot(380, 65, 31, "#ffc567")
    dot(380, 65, 30, "#fff7be")
    for i in range(46):
        x, y = rng.randint(-28, 27), rng.randint(-26, 26)
        if hypot(x, y) < 25 and sin(x * 0.2 + y * 0.12) > 0.22:
            dot(x + 380, y + 65, rng.randint(1, 4), "#ffe6a2")
    # Build the banks of clouds in overlapping shelves, each with a sunlit lip.
    for cx, cy, r, colors in [
        (62, 46, 36, "453262 704074 d06083 ffab75"),
        (575, 40, 38, "443263 763c73 d65d77 ff9a6b"),
        (202, 57, 15, "8d4477 b24f78 f97a72 ffac79"),
        (490, 68, 20, "994676 cc5773 ff8671 ffb879"),
        (16, 77, 30, "673664 97426a e56368 ff9859"),
        (272, 78, 13, "cc5c73 e56c71 ff9868 ffb56c"),
        (603, 84, 24, "8a3860 b84760 f9785c ffa86b"),
    ]:
        cols = ["#" + v for v in colors.split()]
        lobes = []
        for j in range(46):
            dx = rng.uniform(-2.9, 2.9)
            size = int(r * rng.uniform(0.14, 0.77) * (1 - abs(dx) * 0.24)) + 1
            lobes.append(
                (
                    int(cx + dx * r),
                    int(cy - r * 0.42 * (1 - abs(dx) / 3) + rng.randint(-3, 4)),
                    size,
                )
            )
        side = 1 if cx < 380 else -1
        for k in [3, 2, 1, 0]:
            for x, y, s in lobes:
                dot(
                    x + side * k,
                    y + k,
                    max(1, s - (3 - k) * (1 if s > 7 else 0)),
                    cols[k],
                )
        for j in range(45):
            x = cx + rng.randint(-3 * r, 3 * r)
            rect(
                x,
                cy + rng.randint(1, r // 2 + 2),
                rng.randrange(3, 30),
                rng.randint(1, 2),
                rng.choice(cols[1:]),
            )
    for i in range(36):
        rect(
            rng.randint(260, 436),
            rng.randrange(72, 96),
            rng.randint(2, 50),
            1,
            rng.choice(["#ffbd7d", "#ff9f6a", "#ffda8c"]),
        )
    ridge(
        [
            (0, 63),
            (150, 70),
            (208, 84),
            (248, 61),
            (297, 89),
            (327, 80),
            (379, 104),
            (458, 75),
            (540, 84),
            (640, 64),
        ],
        115,
        "#c66170",
        "#f89075",
    )
    ridge(
        [
            (0, 45),
            (83, 64),
            (232, 98),
            (272, 89),
            (380, 114),
            (480, 86),
            (510, 70),
            (558, 83),
            (640, 45),
        ],
        116,
        "#82456a",
        "#ae526d",
        8,
    )
    for x, y, w, h in [
        (114, 62, 11, 32),
        (157, 43, 13, 48),
        (144, 31, 12, 55),
        (129, 49, 11, 44),
        (172, 60, 9, 31),
        (135, 64, 26, 30),
        (117, 71, 9, 18),
        (161, 61, 13, 34),
        (146, 56, 9, 35),
    ]:
        tower(x, y, w, h)
    ridge(
        [
            (0, 55),
            (61, 83),
            (96, 88),
            (126, 78),
            (172, 76),
            (197, 89),
            (240, 100),
            (289, 107),
            (308, 116),
            (405, 116),
            (493, 93),
            (547, 98),
            (641, 50),
        ],
        118,
        "#392e52",
        "#64395b",
        10,
    )
    for x in range(90, 221):
        y = round(87 + abs(153 - x) * 0.24 + rng.randint(-3, 3))
        rect(x, y, 1, rng.randint(3, 13), "#282744")
        if x % 6 == 0:
            rect(x, y - 4, 1, 2, "#ffc878")
    for y in range(117, 210):
        spread = (y - 117) // 2 + 5
        for i in range(13):
            rect(
                380 + rng.randint(-spread, spread),
                y,
                rng.randint(1, 13),
                1,
                rng.choice(["#ffffbb", "#ff9e64", "#ffe284"]),
            )
        for i in range(22):
            x = rng.randrange(640)
            rect(
                x,
                y,
                rng.randint(2, 18),
                1,
                canvas.getpixel((x, min(209, y + rng.randint(-9, 9)))),
            )
    ridge(
        [
            (0, 77),
            (105, 107),
            (205, 121),
            (275, 132),
            (396, 157),
            (520, 120),
            (640, 63),
        ],
        230,
        "#252540",
        "#44304f",
        18,
    )
    ridge(
        [(0, 74), (69, 135), (180, 187), (317, 229), (463, 193), (563, 145), (640, 78)],
        230,
        "#11192d",
        "#262744",
        34,
    )
    for x, h in [
        (9, 117),
        (27, 97),
        (42, 66),
        (57, 54),
        (624, 105),
        (596, 66),
        (637, 138),
    ]:
        pine(x, 143, h, "#101629", "#322441")
    for i in range(520):
        x = rng.randrange(640)
        y = (
            rng.randrange(220, 234)
            if 60 < x < 580
            else rng.randrange(158 + int(min(x, 640 - x) * 0.68), 234)
        )
        dot(
            x,
            y,
            rng.choice([1, 2, 2, 3]),
            rng.choice(["#502344", "#271932", "#872e40", "#bd3e36", "#f07439"]),
        )
    return png()


def sprite(lines, palette):
    layer(max(map(len, lines)), len(lines))
    for y, row in enumerate(lines):
        for x, p in enumerate(row):
            if palette.get(p):
                draw.point((x, y), palette[p])
    return png()


def flight():
    # Silhouette with a long curling tail, four wing positions and two horns.
    dragon = """..............................k..k
..............................kk.k
..............................kkkkkk
.............................kkkkkykkk
............................kkkkkkkkkk
...........................kkkkkk...
..k................kkkkkkkkkkkk....
kk.k............kkkkkkkkkkkkkk.....
....kk........kkkkkkkkkkkkkkk......
......kkk..kkkkkkkkkkkkkkk.........
.........kkkk...kkk...kk...........
...............kk......kk..........
..............kkk.......kk.........""".splitlines()
    body = sprite(dragon, {"k": "#251b34", "y": "#ffee80"})
    wings = [
        """kk
.kkkkk
..kkkkkkk
...kddddkkk
...kkdddddkkk
....kddkkdddkk
....kdddkkdddkk
....kddddkkdddkk
....kkddddkkdddkk
....kkkkdddkkdddkk
....k..kkkddkkdddk
........kkkkdkkddkk
..........kkkkkkddk
...........kk.kkkkkk
...............kkkkk
.................kkk""",
        """.kkkkkkkkkk
...kkkkkkkkkkkk
.....kkdddddkkkkkk
......kddkkkddddkkk
......kddddkkkdddkkk
......kkkkdddkkkddkk
.........kkkkddkkkdkk
............kkkkdkkkk
...............kkkkkk
..................kkk""",
        """..........kkkkkkkkkkkk
.....kkkkkkkkkkddkkkkk
kkkkkkkkkddddddddddkkk
...kkddddddkkkkkkkkkk
.....kkkkkkkk""",
        """.................kkkkk
...............kkkkkkk
.............kkkddkkk
...........kkkdddkdkk
..........kkdddkkddk
.........kkdddkkddkk
........kkdddkkddkk
.......kkddkkkdddk
......kkddkkddddkk
......kdkkkddkkkkk
.....kkkkkkkkk...k
.....kkkkk
.....kk""",
    ]
    art = ""
    for i, (s, y) in enumerate(zip(wings, [-9, -3, 6, 6])):
        wing = sprite(s.splitlines(), {"k": "#251b34", "d": "#6e293b"})
        art += f'<g class="pose{i}" transform="translate(2 {y})">{wing}</g>'
    return f'<g class="fly"><g class="bob">{art}{body}</g></g>'


def gleams(points):
    return "".join(
        f'<path class="glow{i%3}" fill="#fff4b2" d="M{x-2} {y}h5v1h-5zM{x} {y-2}h1v5h-1z"/>'
        for i, (x, y) in enumerate(points)
    )


def animate_valley():
    style = """
    .fly{animation:pass 19s linear infinite}
    @keyframes pass{0%{transform:translate(-50px,65px)}25%{transform:translate(126px,22px)}
    48%{transform:translate(288px,51px)}60%{transform:translate(369px,56px)}
    82%{transform:translate(524px,28px)}100%{transform:translate(655px,17px)}}
    .bob{animation:bob 1.2s ease-in-out infinite}
    @keyframes bob{50%{transform:translateY(-3px)}}
    .pose0{animation:beat0 1.2s steps(1) infinite}
    .pose1{animation:beat1 1.2s steps(1) infinite}
    .pose2{animation:beat2 1.2s steps(1) infinite}
    .pose3{animation:beat3 1.2s steps(1) infinite}
    @keyframes beat0{0%,84%{opacity:1}18%{opacity:0}}
    @keyframes beat1{0%,32%,84%{opacity:0}18%,68%{opacity:1}}
    @keyframes beat2{0%,44%,68%{opacity:0}32%,56%{opacity:1}}
    @keyframes beat3{0%,56%{opacity:0}44%{opacity:1}}
    .glow0,.glow1,.glow2{animation:shine 3s ease-in-out infinite alternate}
    .glow1{animation-delay:-2s}.glow2{animation-delay:-4s}
    @keyframes shine{0%{opacity:.12}100%{opacity:1}}
    .ripple{animation:ripples 2.3s steps(6) infinite alternate}
    @keyframes ripples{0%{opacity:.2}100%{transform:translateX(6px);opacity:1}}
    .mote{animation:drift 5s steps(28) infinite}
    @keyframes drift{0%,100%{opacity:0}40%{opacity:1}100%{transform:translate(9px,-28px)}}
    @media(prefers-reduced-motion:reduce){
      #valley *{animation:none!important}
      .fly{transform:translate(360px,52px)}
      .pose1,.pose2,.pose3{opacity:0}
    }"""
    scene = valley()
    for i in range(42):
        x, y = rng.randint(342, 407), rng.randrange(118, 133)
        scene += f'<path class="ripple" style="animation-delay:-{i*.31:.2f}s" fill="#fff4bb" d="M{x} {y}h{rng.randrange(1,9)}v1H{x}z"/>'
    for i in range(36):
        x = rng.randint(0, 56) if i % 2 else rng.randint(579, 639)
        scene += f'<path class="mote" style="animation-delay:-{i*.29:.2f}s" fill="#ffb65b" d="M{x} {rng.randint(145,231)}h2v2h-2z"/>'
    scene += gleams(
        [
            (33, 18),
            (207, 25),
            (270, 12),
            (337, 33),
            (422, 13),
            (526, 9),
            (602, 22),
            (145, 66),
        ]
    )
    scene += flight()
    return (
        f'<g id="valley" shape-rendering="crispEdges"><style>{style}</style>{scene}</g>'
    )


def lake():
    """A pine belt, village and moonlit water behind the forge sprites."""
    layer(600, 240)
    for x in range(600):
        y = int(97 + 8 * sin(x / 48) + 7 * sin(x / 21))
        if x > 485:
            y = 108
        rect(x, y, 1, 134 - y, "#273336")
        if rng.random() < 0.37:
            pine(
                x,
                y + 4,
                rng.randint(8, 26) if x < 486 or x > 556 else 6,
                "#273336",
                "#425151",
            )
    for i in range(26):
        x = rng.choice(
            [rng.randint(48, 151), rng.randint(326, 398), rng.randint(441, 487)]
        )
        y = rng.randint(100, 119)
        w = rng.randint(8, 17)
        rect(x, y, w, 134 - y, "#1c2329")
        draw.polygon([(x - 2, y), (x + w // 2, y - 6), (x + w + 2, y)], "#141a23")
        draw.line((x - 2, y, x + w // 2, y - 6), "#735140")
        rect(x + 2, y + 2, 2, 3, "#ffc051")
        rect(x + w - 4, y + 2, 1, 3, "#ce6834")
    ridge(
        [
            (0, 121),
            (123, 134),
            (199, 121),
            (321, 132),
            (456, 125),
            (510, 115),
            (600, 126),
        ],
        140,
        "#182428",
        "#32423e",
        11,
    )
    for y in range(133, 174):
        rect(0, y, 600, 1, mix("416360", "18282d", (y - 133) / 40))
        for _ in range(28):
            rect(
                rng.randrange(600),
                y,
                rng.randrange(1, 11),
                1,
                rng.choice(["#415e5c", "#263a3e", "#334f4d"]),
            )
        for anchor in (83, 514, 461):
            w = 4 + int((y - 133) / 3)
            rect(
                anchor + rng.randint(-w, w),
                y,
                rng.randint(1, 10),
                1,
                rng.choice(["#c66134", "#8a4933", "#d49348", "#414646"]),
            )
    for x, h in [
        (4, 100),
        (18, 71),
        (33, 51),
        (43, 37),
        (593, 98),
        (573, 66),
        (558, 40),
    ]:
        pine(x, 166, h, "#101820", "#273935")
    # The forge's open door, roof tiles and crossbar window.
    for j in range(5):
        for x in range(523 - j * 4, 531 + j * 4, 4):
            if 535 <= x <= 544:
                continue
            rect(x, 69 + j * 2, 3, 1, rng.choice(["#594043", "#3d343c", "#775143"]))
    rect(510, 86, 9, 9, "#141720")
    rect(511, 87, 7, 7, "#ffc465")
    rect(514, 87, 1, 7, "#48262a")
    rect(511, 90, 7, 1, "#48262a")
    rect(530, 87, 10, 17, "#10131a")
    rect(531, 88, 7, 16, "#a94a24")
    rect(531, 88, 2, 16, "#ffe295")
    for j in range(4):
        rect(529 - j * 2, 104 + 2 * j, 12 + j * 3, 2, "#745042")
        rect(529 - j * 2, 104 + 2 * j, 5 + j, 1, "#d18845")
    art = png()
    for i in range(32):
        x = rng.choice([83, 514, 461]) + rng.randrange(-11, 11)
        y = rng.randrange(135, 162)
        art += f'<path class="lake" style="animation-delay:-{i*.17:.2f}s" fill="#ffbd69" d="M{x} {y}h6v1h-6z"/>'
    for x, y in [(514, 90), (532, 96), (84, 140), (446, 36)]:
        art += f'<circle class="hearth" cx="{x}" cy="{y}" r="23" fill="url(#light)"/>'
    return f"""<g transform="scale(2)" xmlns:xlink="http://www.w3.org/1999/xlink">
    <defs><radialGradient id="light"><stop stop-color="#ffb335" stop-opacity=".45"/><stop offset="1" stop-color="#fc7023" stop-opacity="0"/></radialGradient></defs>
    <style>
    .lake{{animation:water 1.6s steps(4) infinite alternate}}
    @keyframes water{{from{{opacity:.1}}to{{opacity:1;transform:translateX(-4px)}}}}
    .hearth{{animation:lamp 2.4s steps(6) infinite alternate}}
    @keyframes lamp{{from{{opacity:.4}}to{{opacity:1}}}}
    @media(prefers-reduced-motion:reduce){{.lake,.hearth{{animation:none}}}}
    </style>{art}</g>"""


def build_scenes():
    from build_atelier import DRAGON_SIT, HEART, PALETTE, shut_eyes

    scene = animate_valley()
    (OUT / "dragon-valley.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 640 230" width="2560" height="920">'
        + scene
        + "</svg>"
    )
    # A shell opens along the same zigzag seam on both halves.
    layer(34, 38)
    draw.ellipse((2, 0, 31, 36), "#6f3425")
    draw.ellipse((3, 1, 30, 35), "#e5983e")
    draw.ellipse((5, 1, 28, 30), "#ffe4a3")
    draw.ellipse((7, 4, 15, 16), "#fff9d4")
    for x, y, r in [
        (17, 12, 2),
        (7, 21, 2),
        (25, 19, 3),
        (20, 30, 2),
        (12, 28, 3),
        (22, 5, 1),
        (4, 15, 1),
    ]:
        dot(x, y, r, "#cd542c")
    egg = canvas.copy()
    halves = []
    for half in [0, 1]:
        layer(34, 38)
        for x in range(34):
            seam = 21 + abs((x % 8) - 4)
            for y in range(38):
                if (y >= seam) == half:
                    canvas.putpixel((x, y), egg.getpixel((x, y)))
            if 3 <= x <= 30:
                rect(x, seam + half - 1, 1, 1, "#8e3d22")
        halves.append(png())
    body = sprite(DRAGON_SIT, PALETTE)
    heart = sprite(HEART, PALETTE)
    nest = f"""<g id="nest" shape-rendering="crispEdges" xmlns:xlink="http://www.w3.org/1999/xlink">
    <style>
    #shell{{animation:tilt 8s steps(2) infinite;transform-origin:17px 36px}}
    @keyframes tilt{{0%,10%,22%,33%,100%{{transform:rotate(0)}}14%,26%{{transform:rotate(-9deg)}}18%,30%{{transform:rotate(9deg)}}}}
    #cap{{animation:crack 8s steps(6) infinite;transform-origin:17px 21px}}
    @keyframes crack{{0%,33%,92%,100%{{transform:none}}40%,83%{{transform:translate(-6px,-17px) rotate(-18deg)}}}}
    #baby{{animation:hatch 8s steps(7) infinite}}
    @keyframes hatch{{0%,33%,92%,100%{{transform:translateY(25px)}}44%,82%{{transform:translateY(0)}}65%{{transform:translateY(2px)}}}}
    #heart{{animation:love 8s steps(10) infinite}}
    @keyframes love{{0%,46%,78%,100%{{opacity:0}}48%{{opacity:1}}74%{{transform:translateY(-11px);opacity:1}}}}
    #lids{{animation:wink 8s steps(1) infinite}}
    @keyframes wink{{0%,58%,71%{{opacity:0}}56%,69%{{opacity:1}}}}
    @media(prefers-reduced-motion:reduce){{#nest *{{animation:none!important}}#cap{{transform:translate(-6px,-17px) rotate(-18deg)}}#lids{{opacity:0}}}}
    </style>
    <defs><clipPath id="rim"><rect x="0" y="-12" width="35" height="39"/></clipPath></defs>
    <g id="shell"><g clip-path="url(#rim)"><g id="baby"><g transform="translate(2 -4)">{body}<g id="lids">{shut_eyes(0,0,1)}</g></g></g></g>
    {halves[1]}<g id="cap">{halves[0]}</g></g><g transform="translate(31 0)"><g id="heart">{heart}</g></g></g>"""
    (OUT / "hatchling.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-18 -26 72 70">'
        + nest
        + "</svg>"
    )


if __name__ == "__main__":
    build_scenes()
