"""Original pixel creatures, one per project. Drawn small, outlined and shaded in code."""
from PIL import Image, ImageDraw

GW, GH = 34, 40          # grid size in pixels
FLOOR = 38               # feet touch this row
INK = (33, 26, 36)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


class Pen:
    def __init__(self):
        self.im = Image.new("RGBA", (GW, GH), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def rect(self, x0, y0, x1, y1, c, r=0):
        self.d.rounded_rectangle((x0, y0, x1, y1), r, fill=c + (255,))

    def oval(self, x0, y0, x1, y1, c):
        self.d.ellipse((x0, y0, x1, y1), fill=c + (255,))

    def line(self, pts, c, w=1):
        self.d.line(pts, fill=c + (255,), width=w)

    def dots(self, pts, c):
        for p in pts:
            self.im.putpixel(p, c + (255,))


def light(im, colors):
    """Darken the right/bottom rim and lighten the top-left rim of each body colour."""
    src, out = im.load(), im.copy()
    dst = out.load()
    for y in range(GH):
        for x in range(GW):
            c = src[x, y][:3]
            if not src[x, y][3] or c not in colors:
                continue

            def solid(dx, dy):
                a, b = x + dx, y + dy
                return 0 <= a < GW and 0 <= b < GH and src[a, b][3]
            if not solid(3, 0) or not solid(0, 3):
                dst[x, y] = shade(c, .76) + (255,)
            elif not solid(-2, 0) or not solid(0, -2):
                dst[x, y] = shade(c, 1.16) + (255,)
    return out


def outline(im, color=INK):
    src, out = im.load(), im.copy()
    dst = out.load()
    for y in range(GH):
        for x in range(GW):
            if src[x, y][3]:
                continue
            if any(0 <= x + a < GW and 0 <= y + b < GH and src[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                dst[x, y] = color + (255,)
    return out


def legs(p, xs, c, step, top, foot=None):
    """step 0/2 = one foot forward, 1/3 = passing."""
    for i, x in enumerate(xs):
        lead = {0: 2, 1: 0, 2: -2, 3: 0}[step] * (1 if i % 2 == 0 else -1)
        lift = 1 if (step == 1 and i % 2 == 1) or (step == 3 and i % 2 == 0) else 0
        p.rect(x + lead // 2, top, x + lead // 2 + 2, FLOOR - 2 - lift, c)
        p.rect(x + lead, FLOOR - 2 - lift, x + lead + 3, FLOOR - 1 - lift, foot or shade(c, .8))


def pup(step, b):                       # the GitHub avatar, as a walker
    gold, ear, cream = (232, 176, 98), (176, 108, 54), (250, 226, 180)
    p = Pen()
    wag = (0, 1, 2, 1)[step]
    p.line([(7, 28 + b), (4, 25 + b - wag), (4, 23 + b - wag)], gold, 2)
    legs(p, (11, 19), gold, step, 30)
    p.rect(9, 22 + b, 23, 32 + b, gold, 3)
    p.rect(14, 25 + b, 22, 32 + b, cream, 2)
    p.rect(6, 7 + b, 28, 23 + b, gold, 6)
    p.rect(3, 9 + b, 8, 20 + b, ear, 2)
    p.rect(27, 9 + b, 31, 20 + b, ear, 2)
    p.rect(14, 15 + b, 26, 22 + b, cream, 3)
    im = light(p.im, {gold, ear, cream})
    q = Pen(); q.im, q.d = im, ImageDraw.Draw(im)
    for x in (12, 23):
        q.rect(x, 12 + b, x + 2, 15 + b, INK); q.dots([(x, 12 + b)], (255, 255, 255))
    q.rect(18, 16 + b, 21, 17 + b, INK)
    q.dots([(19, 18 + b), (18, 19 + b), (17, 19 + b), (20, 19 + b), (21, 19 + b)], INK)
    q.rect(19, 20 + b, 20, 21 + b, (226, 92, 98))
    return outline(im)


def listener(step, b):                  # BeatScan: all headphones
    blue, cup = (92, 150, 214), (240, 96, 76)
    p = Pen()
    legs(p, (11, 19), blue, step, 30, (52, 74, 140))
    p.rect(7, 9 + b, 27, 33 + b, blue, 8)
    p.d.arc((5, 3 + b, 29, 27 + b), 180, 360, fill=(58, 48, 70, 255), width=2)
    p.rect(3, 13 + b, 8, 22 + b, cup, 2)
    p.rect(26, 13 + b, 31, 22 + b, cup, 2)
    im = light(p.im, {blue, cup})
    q = Pen(); q.im, q.d = im, ImageDraw.Draw(im)
    for x in (13, 21):                  # eyes shut, listening
        q.dots([(x, 17 + b), (x + 1, 18 + b), (x + 2, 18 + b), (x + 3, 17 + b)], INK)
    q.rect(17, 21 + b, 19, 22 + b, INK)
    for i, h in enumerate(((1, 3, 2, 4, 1), (2, 4, 1, 3, 2), (3, 2, 4, 1, 3), (2, 1, 3, 2, 4))[step]):
        q.rect(12 + i * 2, 30 + b - h, 12 + i * 2, 30 + b, (232, 242, 255))
    return outline(im)


def refuser(step, b):                   # NO: black, tall, struck through in red
    coal, red = (62, 56, 72), (238, 48, 40)
    p = Pen()
    legs(p, (12, 18), coal, step, 31)
    p.rect(9, 7 + b, 25, 34 + b, coal, 6)
    p.d.polygon([(9, 11 + b), (9, 3 + b), (14, 8 + b)], fill=coal + (255,))
    p.d.polygon([(25, 11 + b), (25, 3 + b), (20, 8 + b)], fill=coal + (255,))
    im = light(p.im, {coal})
    q = Pen(); q.im, q.d = im, ImageDraw.Draw(im)
    for x in (12, 19):
        q.rect(x, 12 + b, x + 4, 16 + b, (246, 240, 226), 1)
        q.rect(x + 2, 14 + b, x + 3, 15 + b, INK)
    q.line([(11, 10 + b), (16, 12 + b)], INK); q.line([(23, 10 + b), (18, 12 + b)], INK)
    q.line([(14, 20 + b), (20, 20 + b)], (246, 240, 226))
    q.d.polygon([(6, 29 + b), (28, 23 + b), (28, 26 + b), (6, 32 + b)], fill=red + (255,))
    return outline(im)


def patient(step, b):                   # PatchPath: patched up, still walking
    peach, pants = (244, 150, 92), (92, 166, 150)
    p = Pen()
    legs(p, (11, 19), pants, step, 31, (70, 60, 78))
    p.rect(7, 26 + b, 26, 33 + b, pants, 2)
    p.rect(6, 6 + b, 27, 28 + b, peach, 7)
    p.line([(16, 6 + b), (15, 3 + b), (18, 1 + b)], peach, 2)
    im = light(p.im, {peach, pants})
    q = Pen(); q.im, q.d = im, ImageDraw.Draw(im)
    q.rect(20, 13 + b, 22, 16 + b, INK); q.dots([(20, 13 + b)], (255, 255, 255))
    q.line([(10, 13 + b), (13, 16 + b)], INK); q.line([(13, 13 + b), (10, 16 + b)], INK)
    q.line([(12, 22 + b), (21, 22 + b)], INK)
    for x in (13, 16, 19):
        q.line([(x, 21 + b), (x, 23 + b)], INK)
    q.d.line([(20, 7 + b), (26, 12 + b)], fill=(250, 236, 206, 255), width=3)
    q.dots([(22, 9 + b), (24, 10 + b)], (206, 150, 110))
    return outline(im)


def counter(step, b):                   # SaaS metering: one eye, one meter
    green, screen = (138, 184, 84), (40, 48, 44)
    p = Pen()
    legs(p, (8, 14, 20), green, step, 32)
    p.rect(5, 12 + b, 27, 34 + b, green, 5)
    p.line([(10, 12 + b), (8, 7 + b)], green, 2); p.oval(6, 4 + b, 9, 7 + b, (246, 206, 84))
    p.line([(22, 12 + b), (24, 7 + b)], green, 2); p.oval(23, 4 + b, 26, 7 + b, (246, 206, 84))
    im = light(p.im, {green})
    q = Pen(); q.im, q.d = im, ImageDraw.Draw(im)
    q.oval(11, 13 + b, 21, 21 + b, (250, 246, 232)); q.rect(16, 15 + b, 19, 19 + b, INK); q.dots([(17, 16 + b)], (255, 255, 255))
    q.rect(9, 24 + b, 23, 30 + b, screen, 1)
    n = step + 1
    for i in range(4):
        q.rect(11 + i * 3, 26 + b, 12 + i * 3, 28 + b, (150, 240, 130) if i < n else (78, 92, 80))
    return outline(im)


def ghost(step, b):                     # floats, so no legs
    sheet = (226, 214, 240)
    p = Pen()
    p.oval(7, 5, 27, 26, sheet)
    p.rect(7, 15, 27, 31, sheet)
    for i in range(4):                  # hem ripples
        x = 7 + i * 5 + (step % 2)
        p.oval(x, 28, min(x + 5, 27), 34 + (i + step) % 2, sheet)
    im = light(p.im, {sheet})
    q = Pen(); q.im, q.d = im, ImageDraw.Draw(im)
    q.oval(11, 13, 14, 18, INK); q.oval(20, 13, 23, 18, INK)
    q.dots([(12, 14), (21, 14)], (255, 255, 255))
    q.oval(16, 20, 18, 23, INK)
    q.rect(9, 20, 11, 21, (240, 150, 170)); q.rect(23, 20, 25, 21, (240, 150, 170))
    return outline(im)


def shroom(step, b):                    # hops
    cap, stem = (214, 58, 62), (246, 228, 196)
    p = Pen()
    p.rect(12, 22, 22, 36, stem, 3)
    p.rect(11, 35, 15, 37, shade(stem, .8)); p.rect(19, 35, 23, 37, shade(stem, .8))
    p.oval(5, 10, 29, 32, cap)
    p.d.rectangle((0, 25, GW, 39), fill=(0, 0, 0, 0))
    p.rect(12, 25, 22, 35, stem, 2)
    p.rect(11, 35, 15, 37, shade(stem, .8)); p.rect(19, 35, 23, 37, shade(stem, .8))
    im = light(p.im, {cap, stem})
    q = Pen(); q.im, q.d = im, ImageDraw.Draw(im)
    for box in ((9, 16, 13, 19), (17, 12, 21, 15), (22, 19, 26, 22), (15, 20, 17, 22)):
        q.oval(*box, (250, 238, 220))
    q.rect(14, 28, 15, 30, INK); q.rect(19, 28, 20, 30, INK)
    q.dots([(16, 32), (17, 33), (18, 32)], INK)
    return outline(im)


def monitor(step, b):                   # an old computer out for a walk
    case, glass = (214, 200, 168), (34, 58, 52)
    glow = (140, 240, 160)
    p = Pen()
    legs(p, (10, 20), (110, 100, 96), step, 31)
    p.rect(4, 9 + b, 29, 32 + b, case, 3)
    im = light(p.im, {case})
    q = Pen(); q.im, q.d = im, ImageDraw.Draw(im)
    q.rect(7, 12 + b, 26, 26 + b, glass, 2)
    if step == 3:                       # blink
        q.rect(11, 18 + b, 13, 18 + b, glow); q.rect(20, 18 + b, 22, 18 + b, glow)
    else:
        q.rect(11, 16 + b, 12, 19 + b, glow); q.rect(21, 16 + b, 22, 19 + b, glow)
    q.dots([(14, 21 + b), (15, 22 + b), (16, 22 + b), (17, 22 + b), (18, 22 + b), (19, 21 + b)], glow)
    q.rect(22, 29 + b, 25, 29 + b, INK); q.rect(8, 29 + b, 9, 29 + b, (226, 76, 70))
    return outline(im)


def cactus(step, b):                    # shuffles along in its pot
    green, pot, pink = (86, 158, 96), (206, 112, 70), (240, 130, 164)
    p = Pen()
    legs(p, (12, 19), shade(pot, .8), step, 34)
    p.rect(12, 7 + b, 22, 28 + b, green, 5)
    p.rect(4, 13 + b, 7, 21 + b, green, 1); p.rect(4, 19 + b, 13, 22 + b, green, 1)
    p.rect(27, 10 + b, 30, 18 + b, green, 1); p.rect(21, 16 + b, 30, 19 + b, green, 1)
    p.rect(9, 26 + b, 25, 34 + b, pot, 1)
    im = light(p.im, {green, pot})
    q = Pen(); q.im, q.d = im, ImageDraw.Draw(im)
    q.rect(8, 26 + b, 26, 28 + b, shade(pot, 1.12))
    q.oval(14, 3 + b, 17, 6 + b, pink); q.oval(18, 3 + b, 21, 6 + b, pink); q.rect(17, 5 + b, 18, 7 + b, (250, 210, 90))
    q.rect(14, 14 + b, 15, 16 + b, INK); q.rect(19, 14 + b, 20, 16 + b, INK)
    q.line([(16, 19 + b), (18, 19 + b)], INK)
    q.dots([(14, 10 + b), (20, 11 + b), (14, 22 + b), (20, 23 + b), (5, 15 + b), (29, 12 + b)], (222, 240, 200))
    return outline(im)


def crow(step, b):                      # small, quick, always in a hurry
    coal, beak = (58, 58, 84), (242, 166, 60)
    p = Pen()
    p.d.polygon([(3, 25), (12, 25), (12, 31)], fill=coal + (255,))
    p.oval(8, 20, 24, 34, coal)
    p.oval(16, 13, 27, 25, coal)
    p.d.polygon([(26, 17), (32, 20), (26, 22)], fill=beak + (255,))
    p.line([(14, 33), (14, 37), (17, 37)], beak); p.line([(19, 33), (19, 37), (22, 37)], beak)
    im = light(p.im, {coal})
    q = Pen(); q.im, q.d = im, ImageDraw.Draw(im)
    q.oval(20, 16, 24, 20, (250, 246, 232)); q.rect(22, 17, 23, 18, INK)
    wing = 23 if step % 2 else 26
    q.d.polygon([(9, wing), (19, 24), (17, 30)], fill=shade(coal, .7) + (255,))
    return outline(im)


CAST = {"pup": pup, "listener": listener, "refuser": refuser, "patient": patient, "counter": counter,
        "ghost": ghost, "shroom": shroom, "monitor": monitor, "cactus": cactus, "crow": crow}


def paths(im):
    """Merge each colour into horizontal runs so the SVG stays small."""
    px, runs = im.load(), {}
    for y in range(GH):
        x = 0
        while x < GW:
            c = px[x, y]
            n = 1
            while x + n < GW and px[x + n, y] == c:
                n += 1
            if c[3]:
                runs.setdefault("#%02x%02x%02x" % c[:3], []).append(f"M{x} {y}h{n}v1h-{n}z")
            x += n
    return "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in runs.items())


def frames(name, sticker=False):
    """Four walk frames; the body rises one pixel while the legs pass.

    sticker adds a cream edge, so dark creatures stay visible on GitHub's dark theme."""
    drawn = [CAST[name](s, -1 if s % 2 else 0) for s in range(4)]
    return [paths(outline(im, (244, 235, 216)) if sticker else im) for im in drawn]


if __name__ == "__main__":               # contact sheet for checking the drawings
    import sys
    sheet = Image.new("RGBA", (GW * 4, GH * len(CAST)), (244, 235, 216, 255))
    for r, fn in enumerate(CAST.values()):
        for s in range(4):
            f = fn(s, -1 if s % 2 else 0)
            sheet.paste(f, (s * GW, r * GH), f)
    sheet.resize((sheet.width * 5, sheet.height * 5), 0).save(sys.argv[1])
