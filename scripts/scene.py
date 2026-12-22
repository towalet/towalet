"""Build the animated sketchbook strips: crayon doodles behind walking pixel creatures."""
import random
import sys

from creatures import FLOOR, GW, frames

W = 840
INK, RED, ORANGE, YELLOW, GREEN, BLUE, PINK, PURPLE = (
    "#26202a", "#dd3b2e", "#ee8433", "#f0bd36", "#3f9a5a", "#3d7fc4", "#e888a6", "#7d5bb0")
DARK = "#1d1822"           # pupils and mouths, the same in both themes
CHALK = "#ede6d6"          # replaces INK outlines on GitHub's dark theme


def save(folder, name, picture):
    """Backgrounds are see-through, so ink outlines need a light and a dark version. Others get one file."""
    if INK not in picture:
        with open(f"{folder}/{name}.svg", "w", encoding="utf-8", newline="\n") as handle:
            handle.write(picture)
        return
    for theme, line in (("light", INK), ("dark", CHALK)):
        with open(f"{folder}/{name}-{theme}.svg", "w", encoding="utf-8", newline="\n") as handle:
            handle.write(picture.replace(INK, line))

# Hand-lettered capitals on a 4x6 grid, drawn as pen strokes.
ABC = {
    "A": ["0,6 2,0 4,6", "1,4 3,4"], "B": ["0,0 0,6 3,6 4,4.5 3,3 0,3", "0,0 3,0 3.5,1.5 3,3"],
    "C": ["4,1 2,0 0,2 0,4 2,6 4,5"], "D": ["0,0 0,6 2.5,6 4,4 4,2 2.5,0 0,0"], "E": ["4,0 0,0 0,6 4,6", "0,3 3,3"],
    "F": ["4,0 0,0 0,6", "0,3 3,3"], "G": ["4,1 2,0 0,2 0,4 2,6 4,5 4,3 2.5,3"], "H": ["0,0 0,6", "4,0 4,6", "0,3 4,3"],
    "I": ["0.5,0 0.5,6"], "K": ["0,0 0,6", "4,0 0,3 4,6"], "L": ["0,0 0,6 4,6"], "M": ["0,6 0,0 2,3 4,0 4,6"],
    "N": ["0,6 0,0 4,6 4,0"], "O": ["2,0 0,2 0,4 2,6 4,4 4,2 2,0"], "P": ["0,6 0,0 3,0 4,1.5 3,3 0,3"],
    "R": ["0,6 0,0 3,0 4,1.5 3,3 0,3", "2,3 4,6"], "S": ["4,1 2,0 0,1 1,2.7 3,3.3 4,5 2,6 0,5"], "T": ["0,0 4,0", "2,0 2,6"],
    "J": ["4,0 4,4 2,6 0,4"], "0": ["2,0 0,2 0,4 2,6 4,4 4,2 2,0"], "1": ["1,1 2,0 2,6"], "2": ["0,1 2,0 4,1 4,2.5 0,6 4,6"],
    "3": ["0,0 4,0 2,2.5 4,4 2,6 0,5"], "4": ["3,6 3,0 0,4 4,4"], "5": ["4,0 0,0 0,2.5 3,2.5 4,4 2,6 0,5"],
    "6": ["3,0 0,3 0,5 2,6 4,5 3.5,3 0,3.5"], "7": ["0,0 4,0 1,6"], "8": ["2,0 0,1.5 4,4.5 2,6 0,4.5 4,1.5 2,0"],
    "9": ["4,2.5 1,3 0,1.5 2,0 4,1 4,3 2,6"],
    "U": ["0,0 0,4 2,6 4,4 4,0"], "V": ["0,0 2,6 4,0"], "W": ["0,0 1,6 2,2 3,6 4,0"], "Y": ["0,0 2,3 4,0", "2,3 2,6"],
}


def stroke(points, color, width, extra=""):
    return f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="{width}"{extra}/>'


def letters(word, x, y, size, color, width, gap=1.6, jitter=.35, cross=None):
    rnd, out, x0, tints = random.Random(word), [], x, []
    for ch in word:
        if ch != " ":
            dy = rnd.uniform(-jitter, jitter) * size
            tint = color if isinstance(color, str) else color[len(tints) % len(color)]
            tints.append(tint)
            for line in ABC[ch]:
                pts = " ".join(f"{x + float(a) * size:.1f},{y + dy + float(b) * size:.1f}"
                               for a, b in (p.split(",") for p in line.split()))
                out.append(stroke(pts, tint, width))
        x += ((1 if ch == "I" else 2.6 if ch == " " else 4) + gap) * size
    if cross:
        out.append(stroke(f"{x0 - 8},{y + 3.6 * size:.1f} {x},{y + 2.6 * size:.1f}", cross, width))
    return "".join(out)


def crayon(word, x, y, size, outer, inner, **kw):
    """Ink letters with a colour drawn down the middle."""
    return letters(word, x, y, size, INK, outer, **kw) + letters(word, x, y, size, (RED, BLUE, YELLOW, GREEN), inner, **kw)


def scribble(x0, y0, x1, y1, color, width=7, step=9):
    """Back-and-forth crayon fill."""
    pts, y, side = [], y0, 0
    while y <= y1:
        pts.append(f"{x1 if side else x0},{y}")
        side ^= 1
        y += step / 2
    return stroke(" ".join(pts), color, width, ' opacity=".85"')


def eye(x, y, r, look=(0, 0), white="#fffaf0"):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 1.15:.1f}" fill="{white}" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="{x + look[0]}" cy="{y + look[1]}" r="{r * .42:.1f}" fill="{DARK}"/>')


def shape(d, fill="none", color=INK, width=4):
    return f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{width}"/>'


def cassette(x, y):
    return (f'<g transform="translate({x} {y}) rotate(-7)">' + shape("M0 2L116 0 118 70 2 72z", "#f2b27c")
            + scribble(6, 8, 110, 63, ORANGE) + shape("M14 12L102 11 103 46 15 47z", "#fffaf0")
            + eye(38, 29, 11, (3, 2)) + eye(80, 29, 14, (-4, 2))
            + shape("M34 60L40 54 47 61 54 54 61 61 68 54 75 60", color=DARK, width=3.5) + "</g>")


def cloud(x, y):
    rain = "".join(shape(f"M{a} 62L{a - 6} {82 + b}", color=BLUE, width=4) for a, b in ((24, 0), (46, 9), (68, 2), (92, 8)))
    return (f'<g transform="translate({x} {y})">' + shape("M18 52C-6 50 -2 24 18 26 20 4 52 -2 60 14 78 2 100 14 96 30 118 32 114 54 94 52z", "#d5e7f3")
            + scribble(22, 28, 98, 46, "#8fc1e6", 8)
            + eye(42, 32, 7, (1, 2)) + eye(66, 31, 9, (-2, 3)) + shape("M46 45L64 44", color=DARK, width=3) + rain + "</g>")


def speaker(x, y):
    return (f'<g transform="translate({x} {y}) rotate(5)">' + scribble(4, 5, 60, 104, RED, 8)
            + shape("M0 0L66 2 64 110 2 108z")
            + f'<circle cx="33" cy="28" r="12" fill="#fffaf0" stroke="{INK}" stroke-width="4"/><circle cx="33" cy="28" r="4" fill="{DARK}"/>'
            + f'<ellipse cx="33" cy="74" rx="22" ry="20" fill="{DARK}"/>'
            + shape("M16 68L22 76 28 67 34 76 40 67 46 76 51 69", color="#fffaf0", width=4) + "</g>")


def sun(x, y):
    rays = "".join(f'<path d="M0 -24V-{34 + (i % 3) * 4}" transform="rotate({i * 36})" stroke="{ORANGE}" stroke-width="4.5"/>' for i in range(10))
    return (f'<g transform="translate({x} {y})">{rays}<circle r="18" fill="{YELLOW}" stroke="{INK}" stroke-width="3.5"/>'
            + eye(-6, -4, 4) + eye(7, -4, 5) + shape("M-7 8Q1 13 9 6", color=DARK, width=3) + "</g>")


def note(x, y, c, s=1):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M10 34V2L34 -3V29" fill="none" stroke="{c}" stroke-width="5"/>'
            f'<ellipse cx="4" cy="35" rx="7" ry="5" fill="{c}"/><ellipse cx="28" cy="30" rx="7" ry="5" fill="{c}"/></g>')


def bolt(x, y):
    return f'<g transform="translate({x} {y})">' + shape("M16 0L0 26 13 25 5 50 30 18 16 20 26 1z", YELLOW, INK, 3.5) + "</g>"


def star(x, y, c):
    return f'<g transform="translate({x} {y})">' + shape("M12 0L17 28 -2 10 27 9 5 28z", color=c, width=3) + "</g>"


def flower(x, y, c):
    petals = "".join(f'<circle cx="0" cy="-8" r="5.5" fill="{c}" transform="rotate({i * 72})"/>' for i in range(5))
    return f'<g transform="translate({x} {y})"><path d="M0 4L1 32M1 24L9 17" fill="none" stroke="{GREEN}" stroke-width="3.5"/>{petals}<circle r="4.5" fill="{YELLOW if c != YELLOW else RED}"/></g>'


def ground(y):
    rnd = random.Random(4)
    pts = " ".join(f"{x},{y + rnd.uniform(-2, 2):.1f}" for x in range(-10, W + 20, 30))
    tufts = "".join(shape(f"M{x} {y}L{x - 4} {y - 10}M{x + 3} {y}L{x + 5} {y - 13}M{x + 7} {y}L{x + 12} {y - 8}", color=GREEN, width=3)
                    for x in (52, 196, 410, 566, 748))
    return stroke(pts, GREEN, 6) + stroke(pts, "#79b866", 3, ' transform="translate(0 7)"') + tufts


def walker(name, y, size, seconds, start, still, back=False):
    """start: seconds already walked at load. still: resting x when motion is reduced."""
    body = "".join(f'<g class="f" style="animation-delay:{-(4 - i) % 4 * -.16:.2f}s">{p}</g>' for i, p in enumerate(frames(name, sticker=True)))
    flip = f"translate({GW * size} {y - (FLOOR + 1) * size}) scale({-size} {size})" if back else f"translate(0 {y - (FLOOR + 1) * size}) scale({size})"
    return (f'<g class="{"l" if back else "r"}" style="transform:translateX({still}px);animation-duration:{seconds}s;animation-delay:-{start}s">'
            f'<g transform="{flip}" shape-rendering="crispEdges">{body}</g></g>')


def svg(h, title, doodles, walkers, pen="", w=W):
    layers = ""
    if doodles:
        layers = "".join(f'<g class="b{i}" filter="url(#c{i})"><use href="#d"/></g>' for i in (1, 2))
    filters = "".join(
        f'<filter id="c{i}" filterUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
        f'<feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="2" seed="{i * 7}" result="w"/>'
        f'<feDisplacementMap in="SourceGraphic" in2="w" scale="7" xChannelSelector="R" yChannelSelector="G" result="d"/>'
        f'<feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="2" seed="{i}"/>'
        f'<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -6 0 0 0 4.1" result="g"/>'
        f'<feComposite in="d" in2="g" operator="in"/></filter>' for i in (1, 2))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t">
<title id="t">{title}</title>
<style>
.f{{opacity:0;animation:f .64s steps(1) infinite}}
.r,.l{{animation:r linear infinite}} .l{{animation-name:l}}
.b1{{animation:b 1.1s steps(1) infinite}} .b2{{opacity:0;animation:b 1.1s steps(1) -.55s infinite}}
@keyframes f{{0%{{opacity:1}}25%,100%{{opacity:0}}}}
@keyframes b{{0%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes r{{from{{transform:translateX(-110px)}}to{{transform:translateX({W + 10}px)}}}}
@keyframes l{{from{{transform:translateX({W + 10}px)}}to{{transform:translateX(-110px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.f:first-child{{opacity:1}}}}
</style>
<defs>{filters if doodles else ""}<clipPath id="p"><rect width="{w}" height="{h}" rx="10"/></clipPath>
<g id="d" stroke-linecap="round" stroke-linejoin="round">{doodles}</g></defs>
<g clip-path="url(#p)">{layers}<g stroke-linecap="round" stroke-linejoin="round">{pen}</g>{walkers}</g>
</svg>
"""


def hero():
    floor = 306
    art = (
        crayon("TOWA", 46, 40, 17, 17, 9, gap=1.5, jitter=.25)
        + cassette(452, 42) + cloud(606, 24) + sun(776, 52) + speaker(738, 116)
        + note(420, 128, PURPLE, .9) + bolt(572, 122) + star(424, 24, PINK)
        + ground(floor))
    pen = (
        letters("BEATS", 466, 136, 3, INK, 2.6) + letters("SLEEP", 466, 164, 3, INK, 2.6, cross=RED)
        + letters("SERVERS", 612, 136, 3, INK, 2.6) + letters("BUGS", 612, 164, 3, INK, 2.6, cross=RED))
    lap = 34
    crew = [("counter", 3), ("patient", 10), ("listener", 17), ("pup", 24)]
    walk = walker("refuser", floor, 2.7, 46, 4, 640, back=True)
    walk += "".join(walker(n, floor, 2.7, lap, t, 20 + i * 150) for i, (n, t) in enumerate(crew))
    return svg(330, "A crayon sketchbook page reading TOWA, with five pixel creatures walking across it", art, walk, pen=pen)


OFF_L, OFF_R = -110, W + 10
GAIT = {  # leg speed in seconds per cycle, body motion
    "walk": (.64, ""), "run": (.3, ""), "shuffle": (1.0, ""),
    "hop": (.5, "hop .5s infinite"), "float": (.9, "float 2.6s ease-in-out infinite"),
}


def strip(label, acts, skip, doodles="", h=124, size=2.7):
    """A see-through strip where creatures take turns.

    acts: (name, gait, start second, [(second, x), ...]); equal x twice in a row means standing still.
    skip: seconds into the show at page load, so the strip never opens empty."""
    total = max(stops[-1][0] for *_, stops in acts)
    css, out = [], []
    for n, (name, gait, start, stops) in enumerate(acts):
        pace, bounce = GAIT[gait]
        pct = lambda s: f"{100 * s / total:.2f}%"
        first = stops[0][1]
        keys = [f"0%{{transform:translateX({first}px)}}"] + [f"{pct(s)}{{transform:translateX({x}px)}}" for s, x in stops]
        css.append(f"@keyframes w{n}{{{''.join(keys)}to{{transform:translateX({stops[-1][1]}px)}}}}")
        art = frames(name, sticker=True)
        if len(set(art)) == 1:
            body = art[0]
        else:
            body = "".join(f'<g class="f" style="animation-duration:{pace}s;animation-delay:{-(4 - i) % 4 * -pace / 4:.3f}s">{p}</g>'
                           for i, p in enumerate(art))
        holds = [(a[0], b[0]) for a, b in zip(stops, stops[1:]) if a[1] == b[1]]
        if holds:                       # swap the walking frames for a standing one
            s, e = holds[0]
            css.append(f"@keyframes m{n}{{0%{{opacity:1}}{pct(s)},{pct(e)}{{opacity:0}}{pct(e + .01)},to{{opacity:1}}}}"
                       f"@keyframes i{n}{{0%{{opacity:0}}{pct(s)}{{opacity:1}}{pct(e)},to{{opacity:0}}}}")
            timing = f"{total}s step-end -{skip}s infinite"
            body = f'<g style="animation:m{n} {timing}">{body}</g><g style="opacity:0;animation:i{n} {timing}">{art[0]}</g>'
        if bounce:
            body = f'<g style="animation:{bounce}">{body}</g>'
        rest = 370 if n == 0 else OFF_L
        left = name == "crow" and stops[-1][1] < first
        flip = f"translate({GW * size} {h - 10 - (FLOOR + 1) * size}) scale({-size} {size})" if left else f"translate(0 {h - 10 - (FLOOR + 1) * size}) scale({size})"
        out.append(f'<g style="transform:translateX({rest}px);animation:w{n} {total}s linear -{skip}s infinite">'
                   f'<g transform="{flip}" shape-rendering="crispEdges">{body}</g></g>')
    css.append("@keyframes hop{0%,20%,to{transform:none;animation-timing-function:cubic-bezier(.2,.7,.4,1)}"
               "55%{transform:translateY(-7px);animation-timing-function:cubic-bezier(.6,0,.8,.3)}}"
               "@keyframes float{50%{transform:translateY(-4px)}}")
    return svg(h, label, doodles + ground(h - 8), f"<style>{''.join(css)}</style>" + "".join(out))


STRIPS = {
    # The puppy strolls by, a computer wanders back, then the puppy chases a crow.
    "walk-1": ("Pixel creatures passing by: a puppy, a walking computer, then the puppy chasing a crow", [
        ("pup", "walk", 0, [(0, OFF_L), (20, OFF_R)]),
        ("monitor", "walk", 18, [(18, OFF_R), (40, OFF_L)]),
        ("crow", "hop", 38, [(38, OFF_L), (47, OFF_R)]),
        ("pup", "run", 40, [(40, OFF_L), (49, OFF_R)]),
    ], 5, flower(300, 84, PINK) + star(660, 20, YELLOW) + note(120, 20, PURPLE, .8)),
    # A ghost floats past, NO walks in, stops, thinks better of it and leaves. A mushroom hops by.
    "walk-2": ("Pixel creatures passing by: a ghost, a grumpy black creature that turns back, and a hopping mushroom", [
        ("ghost", "float", 0, [(0, OFF_R), (20, OFF_L)]),
        ("refuser", "walk", 18, [(18, OFF_R), (29, 400), (32.5, 400), (43, OFF_R)]),
        ("shroom", "hop", 41, [(41, OFF_L), (55, OFF_R)]),
    ], 4, bolt(180, 24) + flower(520, 84, ORANGE) + flower(545, 90, PURPLE) + star(760, 34, PINK)),
    # A slow cactus, two friends together, then the bandaged one.
    "walk-3": ("Pixel creatures passing by: a potted cactus, two friends walking together, and a bandaged one", [
        ("cactus", "shuffle", 0, [(0, OFF_R), (30, OFF_L)]),
        ("listener", "walk", 28, [(28, OFF_L), (46, OFF_R)]),
        ("counter", "walk", 30.4, [(30.4, OFF_L), (48.4, OFF_R)]),
        ("patient", "walk", 46, [(46, OFF_R), (65, OFF_L)]),
    ], 16, note(640, 18, BLUE, .8) + flower(90, 84, RED) + flower(430, 88, YELLOW) + star(260, 26, GREEN)),
}


def heading(word, doodle=""):
    """Crayon lettering for a section title."""
    text = sum((1 if ch == "I" else 2.6 if ch == " " else 4) + 2.5 for ch in word) * 5
    w = int(text + 26 + (50 if doodle else 0))
    art = crayon(word, 8, 14, 5, 6.5, 3.8, gap=2.5, jitter=.3)
    if doodle:
        art += f'<g transform="translate({text + 12:.0f} 8)">{doodle}</g>'
    return svg(58, word.capitalize(), art, "", w=w)


def portrait(name, label, gait):
    """One creature standing next to its project. NO does not dance."""
    size, w, h = 2.7, 100, 116
    art = frames(name, sticker=True)
    if gait == "still":
        body = art[0]
    else:
        pace = 60 / 145 * (4 if gait == "slow" else 2)
        body = "".join(f'<g class="f" style="animation-duration:{pace:.3f}s;animation-delay:{-(4 - i) % 4 * -pace / 4:.3f}s">{p}</g>'
                       for i, p in enumerate(art))
    walker_ = f'<g transform="translate(4 {h - 3 - (FLOOR + 1) * size}) scale({size})" shape-rendering="crispEdges">{body}</g>'
    return svg(h, label, "", walker_, w=w)


if __name__ == "__main__":
    out = sys.argv[1]
    files = {
        "banner": hero(),
        "projects": heading("PROJECTS", bolt(4, -4)),
        "my-year": heading("MY YEAR", note(2, 2, PURPLE, .9)),
        "say-hi": heading("SAY HI", star(4, 6, PINK)),
        "beatscan": portrait("listener", "Blue creature with headphones", "beat"),
        "no": portrait("refuser", "Black creature with a red stripe, standing still", "still"),
        "patchpath": portrait("patient", "Orange creature with a bandage", "slow"),
        "metering": portrait("counter", "Green one-eyed creature with a meter", "beat"),
        **{name: strip(*args) for name, args in STRIPS.items()},
    }
    for name, text in files.items():
        save(out, name, text)
        print(name, len(text) // 1024, "KB")
