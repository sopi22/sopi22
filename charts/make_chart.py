"""Draws charts/tests-light.svg and charts/tests-dark.svg from charts/tests.json.

    python charts/make_chart.py

Only Python's standard library. tests.json holds, for each project, the
days on which the number of tests changed and the number from then on.
"""
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
DATA = json.loads((HERE / "tests.json").read_text(encoding="utf-8"))
THEMES = {
    "light": dict(text="#1f2328", soft="#59636e", grid="#d1d9e0", line="#bf3989", fill="#bf3989", card="#f6f8fa", edge="#d1d9e0"),
    "dark": dict(text="#f0f6fc", soft="#9198a1", grid="#3d444d", line="#f778ba", fill="#f778ba", card="#151b23", edge="#3d444d"),
}
W, H = 880, 372
LEFT, RIGHT, TOP, BOTTOM = 58, 612, 86, 312          # the plot
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


def day(text):
    return date.fromisoformat(text)


def thousands(n):
    return f"{n:,}"


def chart(theme):
    c = THEMES[theme]
    projects = DATA["projects"]
    main = projects[0]
    first = min(day(p["points"][0][0]) for p in projects)
    last = max(day(p["points"][-1][0]) for p in projects)
    span = (last - first).days or 1
    top_value = 1800

    def x(d):
        return LEFT + (RIGHT - LEFT) * (d - first).days / span

    def y(n):
        return BOTTOM - (BOTTOM - TOP) * n / top_value

    def steps(points, x0=None, fx=x, fy=y, until=last):
        """A step line: the number holds until the day it changes."""
        d0, n0 = day(points[0][0]), points[0][1]
        path = [f"M{fx(d0):.1f},{fy(n0):.1f}"]
        for when, n in points[1:]:
            path.append(f"H{fx(day(when)):.1f}V{fy(n):.1f}")
        path.append(f"H{fx(until):.1f}")
        return "".join(path)

    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
             f'aria-label="Chart: the number of tests in my projects, from {main["points"][0][1]} in {first:%B %Y} to '
             f'{sum(p["points"][-1][1] for p in projects):,} on {last:%-d %B %Y}">')
    o.append(f'<style>text{{font-family:{SANS};fill:{c["text"]}}}.soft{{fill:{c["soft"]}}}.num{{font-family:{MONO}}}</style>')
    total = sum(p["points"][-1][1] for p in projects)
    o.append(f'<text x="{LEFT - 40}" y="34" font-size="19" font-weight="600">Tests in my projects</text>')
    o.append(f'<text x="{LEFT - 40}" y="56" font-size="12.5" class="soft">Counted from the git history, commit by commit. A test is added with every fault I fix.</text>')
    # grid and y labels
    for n in (0, 500, 1000, 1500):
        dashes = "" if n == 0 else ' stroke-dasharray="2 4"'
        o.append(f'<line x1="{LEFT}" x2="{RIGHT}" y1="{y(n):.1f}" y2="{y(n):.1f}" stroke="{c["grid"]}" stroke-width="1"{dashes}/>')
        o.append(f'<text x="{LEFT - 10}" y="{y(n) + 4:.1f}" font-size="11" text-anchor="end" class="soft num">{thousands(n)}</text>')
    # months
    m = date(first.year, first.month, 1)
    while m <= last:
        if m >= first:
            o.append(f'<line x1="{x(m):.1f}" x2="{x(m):.1f}" y1="{BOTTOM}" y2="{BOTTOM + 5}" stroke="{c["grid"]}"/>')
            o.append(f'<text x="{x(m) + 4:.1f}" y="{BOTTOM + 19}" font-size="11" class="soft">{m:%b}</text>')
        m = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    # the main line, with the area under it
    line = steps(main["points"])
    o.append(f'<path d="{line}V{BOTTOM}H{x(day(main["points"][0][0])):.1f}Z" fill="{c["fill"]}" opacity="0.13"/>')
    o.append(f'<path d="{line}" fill="none" stroke="{c["line"]}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>')
    # three marks on it: where it started, the biggest day, today
    pts = main["points"]
    jump = max(range(1, len(pts)), key=lambda i: pts[i][1] - pts[i - 1][1])
    while jump + 1 < len(pts) and pts[jump + 1][0] == pts[jump][0] and pts[jump + 1][1] > pts[jump][1]:
        jump += 1          # the last, highest count of that same day
    marks = [
        (day(pts[0][0]), pts[0][1], f'{pts[0][1]} tests', f'{day(pts[0][0]):%-d %b %Y}', "start", 8, -30),
        (day(pts[jump][0]), pts[jump][1], f'{thousands(pts[jump][1])}', f'{day(pts[jump][0]):%-d %b}: it learned to read dates', "end", -10, -6),
        (last, pts[-1][1], f'{thousands(pts[-1][1])}', f'{last:%-d %b %Y}', "end", -10, -14),
    ]
    for d, n, big, small, anchor, dx, dy in marks:
        o.append(f'<circle cx="{x(d):.1f}" cy="{y(n):.1f}" r="4.2" fill="{c["line"]}" stroke="{c["card"]}" stroke-width="1.6"/>')
        o.append(f'<text x="{x(d) + dx:.1f}" y="{y(n) + dy:.1f}" font-size="13" font-weight="600" text-anchor="{anchor}" class="num">{big}</text>')
        o.append(f'<text x="{x(d) + dx:.1f}" y="{y(n) + dy + 15:.1f}" font-size="11" text-anchor="{anchor}" class="soft">{small}</text>')
    # the side panel: one row for each project
    px, pw = 640, 222
    o.append(f'<rect x="{px}" y="{TOP - 62}" width="{pw}" height="{BOTTOM - TOP + 86}" rx="10" fill="{c["card"]}" stroke="{c["edge"]}"/>')
    o.append(f'<text x="{px + 18}" y="{TOP - 22}" font-size="30" font-weight="600" class="num">{thousands(total)}</text>')
    o.append(f'<text x="{px + 18}" y="{TOP - 3}" font-size="11.5" class="soft">tests, all run on every push</text>')
    row = TOP + 30
    for p in projects:
        n = p["points"][-1][1]
        since = day(p["points"][0][0])
        o.append(f'<line x1="{px + 18}" x2="{px + pw - 18}" y1="{row - 20}" y2="{row - 20}" stroke="{c["edge"]}"/>')
        o.append(f'<text x="{px + 18}" y="{row}" font-size="13.5" font-weight="600">{p["name"]}</text>')
        o.append(f'<text x="{px + 18}" y="{row + 17}" font-size="11" class="soft">{p["language"]} · since {since:%b %Y}</text>')
        o.append(f'<text x="{px + pw - 18}" y="{row + 2}" font-size="17" font-weight="600" text-anchor="end" class="num">{thousands(n)}</text>')
        # its own small line, on its own scale
        sx0, sx1, sy0, sy1 = px + 18, px + pw - 18, row + 44, row + 27
        hi = max(v for _, v in p["points"])
        small = steps(p["points"], fx=lambda d: sx0 + (sx1 - sx0) * (d - first).days / span, fy=lambda v: sy0 - (sy0 - sy1) * v / hi)
        o.append(f'<path d="{small}" fill="none" stroke="{c["line"]}" stroke-width="1.5" opacity="0.85" stroke-linejoin="round"/>')
        row += 78
    o.append(f'<text x="{LEFT - 40}" y="{H - 12}" font-size="10.5" class="soft">Counted by pytest and Pester at each commit on main. Drawn from charts/tests.json on {last:%-d %B %Y}.</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


for theme in THEMES:
    (HERE / f"tests-{theme}.svg").write_text(chart(theme), encoding="utf-8")
    print("wrote", f"tests-{theme}.svg")
