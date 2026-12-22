"""Draw a year of GitHub contributions as crayon hills with the puppy walking over them.

Usage: GITHUB_TOKEN=... python scripts/hills.py <login> assets
"""
import json
import math
import os
import sys
import urllib.request
from datetime import date

from creatures import FLOOR, GW, frames
from scene import (BLUE, GREEN, INK, ORANGE, PINK, PURPLE, RED, W, YELLOW, cloud, letters, save, shape, stroke, sun, svg)

H, BASE, TALLEST = 300, 262, 124
LEFT, RIGHT = 24, W - 24
LAP = 44                    # seconds for the puppy to cross the year
MONTH_COLORS = [BLUE, PURPLE, GREEN, PINK, YELLOW, ORANGE, RED]
QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(login):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "commit-hills"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def heights(totals):
    """Blend neighbouring weeks so the year reads as hills, and lift quiet weeks a little."""
    soft = []
    for i in range(len(totals)):
        near = [(math.exp(-((i - j) ** 2) / 1.6), v) for j, v in enumerate(totals) if abs(i - j) <= 4]
        soft.append(sum(w * v for w, v in near) / sum(w for w, _ in near))
    peak = max(soft) or 1
    return [12 + (TALLEST - 12) * (v / peak) ** .65 for v in soft]


def draw(calendar):
    weeks = [w["contributionDays"] for w in calendar["weeks"]]
    totals = [sum(d["contributionCount"] for d in w) for w in weeks]
    days = [d for w in weeks for d in w]
    high = heights(totals)
    gap = (RIGHT - LEFT) / (len(weeks) - 1)

    def top(x):
        """Hill surface at x, eased between weeks."""
        at = min(max((x - LEFT) / gap, 0), len(high) - 1.001)
        i = int(at)
        ease = (1 - math.cos((at - i) * math.pi)) / 2
        return BASE - (high[i] + (high[i + 1] - high[i]) * ease)

    fill, months, seen, tint = [], [], None, -1
    for i, week in enumerate(weeks):
        x, first = LEFT + i * gap, date.fromisoformat(week[0]["date"])
        if first.month != seen:
            tint += 1
            if seen is not None and i < len(weeks) - 2:
                months.append(letters(f"{first:%b}".upper(), x - 4, BASE + 12, 2, INK, 2, jitter=.2))
            seen = first.month
        color = MONTH_COLORS[tint % len(MONTH_COLORS)]
        for dx in (-gap / 4, gap / 4):
            px = min(max(x + dx, LEFT - 4), RIGHT + 4)
            fill.append(stroke(f"{px:.1f},{top(px) + 4:.1f} {px:.1f},{BASE}", color, 9))
    ridge = " ".join(f"{x},{top(x):.1f}" for x in range(LEFT - 8, RIGHT + 9, 6))

    # A flag on the biggest week; the crow sits on the highest hill well away from it.
    best = max(range(len(totals)), key=totals.__getitem__)
    fx = LEFT + best * gap
    fy = top(fx)
    side = -1 if fx > W - 120 else 1
    flag = shape(f"M{fx:.0f} {fy:.0f}V{fy - 40:.0f}", width=4) + shape(
        f"M{fx:.0f} {fy - 40:.0f}l{34 * side} 3 -2 19 {-32 * side} 1z", RED, INK, 3)
    number = str(totals[best])
    nx = fx + (17 * side) - len(number) * 5
    label = letters(number, nx, fy - 34, 2, "#fffaf0", 2.4, jitter=0)
    perch = max((i for i in range(4, len(high) - 4) if abs(i - best) > 8), key=high.__getitem__)
    cx = LEFT + perch * gap

    size, half = 2.1, GW * 2.1 / 2
    stops, n = [], 90
    for k in range(n + 1):
        mid = -half - 10 + (W + 2 * half + 20) * k / n
        stops.append(f"{100 * k / n:.2f}%{{transform:translate({mid - half:.1f}px,{top(mid) + 2:.1f}px)}}")
    pace = .56
    pup = "".join(f'<g class="f" style="animation-duration:{pace}s;animation-delay:{-(4 - i) % 4 * -pace / 4:.3f}s">{p}</g>'
                  for i, p in enumerate(frames("pup", sticker=True)))
    rest = LEFT + 14 * gap

    # The crow leaves just before the puppy gets there, and comes back once it has gone.
    near = 100 * (cx - 70 + half + 10) / (W + 2 * half + 20)
    fly = (f"0%,{near:.1f}%{{transform:none}}{near + 5:.1f}%{{transform:translate(150px,-{top(cx) + 20:.0f}px)}}"
           f"{near + 5.01:.2f}%,{min(near + 26, 94):.1f}%{{transform:translate(-190px,-{top(cx) + 20:.0f}px)}}{min(near + 32, 99):.1f}%,to{{transform:none}}")
    crow = frames("crow", sticker=True)[0]
    start = .3 * LAP
    total = calendar["totalContributions"]
    loud = max(days, key=lambda d: d["contributionCount"])
    day = date.fromisoformat(loud["date"])
    said = f"{total} contributions this year. Biggest day {day:%b} {day.day}, biggest week {totals[best]}."

    movers = (
        f"<style>@keyframes pup{{{''.join(stops)}}}@keyframes crow{{{fly}}}</style>"
        f'<g transform="translate({cx - GW * 1.6 / 2:.1f} {top(cx) + 3 - FLOOR * 1.6:.1f})"><g style="animation:crow {LAP}s ease-in-out -{start:.1f}s infinite">'
        f'<g transform="scale(1.6)" shape-rendering="crispEdges">{crow}</g></g></g>'
        f'<g style="transform:translate({rest - half:.1f}px,{top(rest) + 2:.1f}px);animation:pup {LAP}s linear -{start:.1f}s infinite">'
        f'<g transform="translate(0 {-FLOOR * size}) scale({size})" shape-rendering="crispEdges">{pup}</g></g>')
    pen = (letters(f"{total} CONTRIBUTIONS", 26, 24, 3, INK, 2.8)
           + letters(f"BIGGEST DAY {day:%b} {day.day}".upper(), 26, 52, 2.2, INK, 2.2)
           + "".join(months) + label)
    art = cloud(560, 14) + sun(784, 48) + "".join(fill) + stroke(ridge, INK, 5) + flag
    return svg(H, said, art, movers, pen=pen), said


if __name__ == "__main__":
    login, folder = sys.argv[1], sys.argv[2]
    picture, said = draw(fetch(login))
    save(folder, "hills", picture)
    print(said, len(picture) // 1024, "KB")
