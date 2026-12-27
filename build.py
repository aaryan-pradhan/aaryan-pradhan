#!/usr/bin/env python3
"""Draw profile.svg: a pixel-art, line-numbered page in the style of
pokerbot.sequoiacap.com. Light and dark themes live in the one file.

    python3 build.py        # needs GITHUB_TOKEN or a logged-in `gh`
"""
import base64, datetime, json, os, subprocess, urllib.request

USER = "aaryan-pradhan"
W, X, CW = 880, 60, 800      # canvas width, text column x, text column width
ROW = 24                      # height of one numbered line
LOGO, TILE = 30, 40            # stack logo (20px art at 1.5x) and its tile
TILE_ROW = TILE + 8           # tile plus an 8px gap

LETTERHEAD = ["AARYAN PRADHAN", "IIT KHARAGPUR, CLASS OF 2027", "BOMBAY 400076"]
HELLO = "HI, I TINKER WITH OPEN-SOURCE SOFTWARE."
ABOUT = [
    "i love math for its objectivity.",
    "indian national mathematics olympiad awardee.",
    "perfect score at the american mathematics competition.",
    "department rank 1 at iit kharagpur, 9.6 cgpa.",
    "goldman sachs india hackathon finalist.",
    "quant intern at systematic volatility trading desk at goldman.",
    "imc prosperity: global rank 24.",
]
BASE, ROWB = 0x7FFE2027, 16  # dump start address, bytes per row
CODE = ["auto* p = reinterpret_cast<unsigned char*>(&about);",
        "for (size_t i = 0; i < sizeof about; i++) dump(p[i]);"]
PROMPT = "$ ./about"
STACK = [
    # 14 tiles fill a row edge to edge, so each row holds a multiple of 14.
    ("LANGUAGES", ["PYTHON", "C", "C++", "C#", "RUST", "GO", "OCAML", "JAVA", "KOTLIN", "TYPESCRIPT", "R",
                   "RUBY", "MATLAB", "BASH"]),
    ("WEB", ["REACT", "NEXTJS", "VUE", "ANGULAR", "SVELTE", "NODE", "EXPRESS", "NESTJS", "DJANGO", "FLASK",
             "FASTAPI", "TAILWIND", "VITE", "GRAPHQL"]),
    ("DATA", ["POSTGRES", "MONGODB", "REDIS", "SQLITE", "DUCKDB", "CLICKHOUSE", "ELASTICSEARCH", "DYNAMODB",
              "FIREBASE", "SUPABASE", "KAFKA", "RABBITMQ", "CELERY", "BULLMQ"]),
    ("ML", ["PYTORCH", "TENSORFLOW", "KERAS", "SCIKIT-LEARN", "LIGHTGBM", "HUGGING FACE", "LANGCHAIN", "NUMPY",
            "PANDAS", "SCIPY", "PLOTLY", "OPENCV", "SPARK", "JUPYTER"]),
    ("TOOLS", ["GIT", "GITHUB", "GITHUB ACTIONS", "DOCKER", "KUBERNETES", "AWS", "LINUX MINT", "ARCH", "NEOVIM",
               "VS CODE", "LATEX", "MAKE", "CMAKE", "VITEST"]),
]
# 20x20 pixel-art logos in icons/, in official colours: shrunk from Devicon
# (MIT, see icons/LICENSE-devicon) and Simple Icons (CC0, Celery, SciPy and
# LangChain); Bash, LaTeX, BullMQ, LightGBM and Make drawn by hand.
# Near-black logos would vanish on the dark page, so they invert there.
DARK_INVERT = {"RUST", "EXPRESS", "DJANGO", "FLASK", "GITHUB", "KAFKA", "PANDAS", "AWS"}

# 5-wide pixel font, rows top to bottom; lowercase descends 2 rows.
FONT = {
    "a": "..... ..... .###. ....# .#### #...# .#### ..... .....",
    "b": "#.... #.... ####. #...# #...# #...# ####. ..... .....",
    "c": "..... ..... .###. #.... #.... #...# .###. ..... .....",
    "d": "....# ....# .#### #...# #...# #...# .#### ..... .....",
    "e": "..... ..... .###. #...# ##### #.... .###. ..... .....",
    "f": "..##. .#..# .#... ###.. .#... .#... .#... ..... .....",
    "g": "..... ..... .#### #...# #...# #...# .#### ....# .###.",
    "h": "#.... #.... ####. #...# #...# #...# #...# ..... .....",
    "i": "..#.. ..... .##.. ..#.. ..#.. ..#.. .###. ..... .....",
    "j": "...#. ..... ..##. ...#. ...#. ...#. ...#. #..#. .##..",
    "k": "#.... #.... #..#. #.#.. ##... #.#.. #..#. ..... .....",
    "l": ".##.. ..#.. ..#.. ..#.. ..#.. ..#.. .###. ..... .....",
    "m": "..... ..... ##.#. #.#.# #.#.# #.#.# #.#.# ..... .....",
    "n": "..... ..... ####. #...# #...# #...# #...# ..... .....",
    "o": "..... ..... .###. #...# #...# #...# .###. ..... .....",
    "p": "..... ..... ####. #...# #...# #...# ####. #.... #....",
    "q": "..... ..... .#### #...# #...# #...# .#### ....# ....#",
    "r": "..... ..... #.##. ##..# #.... #.... #.... ..... .....",
    "s": "..... ..... .#### #.... .###. ....# ####. ..... .....",
    "t": ".#... .#... ###.. .#... .#... .#..# ..##. ..... .....",
    "u": "..... ..... #...# #...# #...# #..## .##.# ..... .....",
    "v": "..... ..... #...# #...# #...# .#.#. ..#.. ..... .....",
    "w": "..... ..... #...# #...# #.#.# #.#.# .#.#. ..... .....",
    "x": "..... ..... #...# .#.#. ..#.. .#.#. #...# ..... .....",
    "y": "..... ..... #...# #...# #...# #...# .#### ....# .###.",
    "z": "..... ..... ##### ...#. ..#.. .#... ##### ..... .....",
    "0": ".###. #...# #..## #.#.# ##..# #...# .###.",
    "1": "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.",
    "2": ".###. #...# ....# ...#. ..#.. .#... #####",
    "3": "####. ....# ....# .###. ....# ....# ####.",
    "4": "...#. ..##. .#.#. #..#. ##### ...#. ...#.",
    "5": "##### #.... ####. ....# ....# #...# .###.",
    "6": "..##. .#... #.... ####. #...# #...# .###.",
    "7": "##### ....# ...#. ..#.. .#... .#... .#...",
    "8": ".###. #...# #...# .###. #...# #...# .###.",
    "9": ".###. #...# #...# .#### ....# ...#. .##..",
    ".": "..... ..... ..... ..... ..... .##.. .##..",
    ",": "..... ..... ..... ..... .##.. ..#.. .#...",
    ":": "..... .##.. .##.. ..... .##.. .##.. .....",
    "'": "..#.. ..#.. .#... ..... ..... ..... .....",
    "-": "..... ..... ..... .###. ..... ..... .....",
    "/": "....# ....# ...#. ..#.. .#... #.... #....",
    ">": ".#... ..#.. ...#. ....# ...#. ..#.. .#...",
    "+": "..... ..#.. ..#.. ##### ..#.. ..#.. .....",
    '"': ".#.#. .#.#. ..... ..... ..... ..... .....",
    "*": "..... #.#.# .###. ##### .###. #.#.# .....",
    "<": "...#. ..#.. .#... #.... .#... ..#.. ...#.",
    ";": "..... .##.. .##.. ..... .##.. ..#.. .#...",
    "_": "..... ..... ..... ..... ..... ..... #####",
    "&": ".##.. #..#. #.#.. .#... #.#.# #..#. .##.#",
    "[": ".###. .#... .#... .#... .#... .#... .###.",
    "]": ".###. ...#. ...#. ...#. ...#. ...#. .###.",
    "\\": "#.... #.... .#... ..#.. ...#. ....# ....#",
    "$": "..#.. .#### #.#.. .###. ..#.# ####. ..#..",
    "#": ".#.#. .#.#. ##### .#.#. ##### .#.#. .#.#.",
    "(": "...#. ..#.. .#... .#... .#... ..#.. ...#.",
    ")": ".#... ..#.. ...#. ...#. ...#. ..#.. .#...",
    "=": "..... ..... ##### ..... ##### ..... .....",
}

# 12x13 penguin. o outline, k back, w belly, e pupil, y beak and feet.
PENGUIN = [
    "....oooo....",
    "...okkkko...",
    "..okkkkkko..",
    "..owekweko..",
    "..okyyyyko..",
    ".okwwyywwko.",
    ".okwwwwwwko.",
    "okkwwwwwwkko",
    "okkwwwwwwkko",
    ".okwwwwwwko.",
    "..okwwwwko..",
    "...oooooo...",
]
FEET = ["..yyy..yyy..", "...yy..yy..."]
SPRITE_FILL = {"k": "#1b1b1b", "w": "#ffffff", "e": "#000000", "y": "#ffc400"}

CSS = """
svg{--paper:#ffffff;--ink:#111111;--grey:#8a8a8a}
@media (prefers-color-scheme:dark){svg{--paper:#0d1117;--ink:#e6edf3;--grey:#6e7681}.inv{filter:invert(1) hue-rotate(180deg)}}
.p{fill:var(--paper)}.i{fill:var(--ink)}.g{fill:var(--grey)}
.l1,.l2,.l3,.l4{fill:var(--ink)}.l1{opacity:.32}.l2{opacity:.52}.l3{opacity:.75}
.blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
"""


def runs(rows, on):
    """Path of horizontal pixel runs where rows[r][c] is in `on`."""
    d = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            if row[c] in on:
                n = 1
                while c + n < len(row) and row[c + n] in on:
                    n += 1
                d.append(f"M{c} {r}h{n}v1h-{n}z")
                c += n
            else:
                c += 1
    return "".join(d)


def icon(name, x, y, size):
    """A logo from icons/, inlined so profile.svg stays one self-contained file."""
    slug = name.lower().replace(" ", "-").replace("#", "sharp").replace("+", "p")
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons", slug + ".svg")
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    cls = ' class="inv"' if name in DARK_INVERT else ""
    return f'<image{cls} x="{x}" y="{y}" width="{size}" height="{size}" href="data:image/svg+xml;base64,{data}"/>'


def width(s, scale=2):
    return len(s) * 6 * scale - scale


def text(s, x, y, cls, scale=2):
    s = s.lower()
    missing = set(s) - set(FONT) - {" "}
    assert not missing, f"no glyph for {missing}"
    uses = "".join(f'<use href="#g{ord(ch)}" x="{i * 6}"/>' for i, ch in enumerate(s) if ch != " ")
    return f'<g class="{cls}" transform="translate({x} {y}) scale({scale})">{uses}</g>'


def sprite(feet, outline, dy=0):
    rows = PENGUIN + [feet]
    paths = [f'<path class="{outline}" d="{runs(rows, "o")}"/>']
    paths += [f'<path fill="{f}" d="{runs(rows, c)}"/>' for c, f in SPRITE_FILL.items()]
    return f'<g transform="translate(0 {dy})">{"".join(paths)}</g>'


def discrete(attr, values, times, repeat=True):
    end = 'repeatCount="indefinite"' if repeat else 'fill="freeze"'
    kt = ";".join(f"{t:.4f}" for t in times)
    return f'<animate attributeName="{attr}" calcMode="discrete" values="{";".join(map(str, values))}" keyTimes="{kt}" dur="{{dur}}s" {end}/>'


def longest_streak(days):
    best = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] else 0
        best = max(best, cur)
    return best


def fetch():
    token = os.environ.get("GITHUB_TOKEN") or subprocess.run(
        ["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    query = ('{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions '
             'weeks{contributionDays{contributionCount weekday}}}}}}' % USER)
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                 {"Authorization": f"bearer {token}"})
    data = json.load(urllib.request.urlopen(req))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


GHOST = 0.14
SHADES = [1, 5, 10, 15]  # smallest daily count for each shade; the legend prints these


def render(cal, today):
    out, defs = [], []
    ids = iter(range(10**6))
    y, n = 20, 0

    def line(cls="i", left="", right="", center="", h=ROW, number=True):
        nonlocal y, n
        if number:
            n += 1
            out.append(text(str(n), 40 - width(str(n), 1), y + 9, "g", 1))
        ty = y + (ROW - 14) // 2
        if left:
            out.append(text(left, X, ty, cls))
        if right:
            out.append(text(right, X + CW - width(right), ty, cls))
        if center:
            out.append(text(center, X + (CW - width(center)) // 2, ty, cls))
        y += h

    def reveal(body, x, ty, n, pitch, t0, step, dur, repeat):
        cid = f"c{next(ids)}"
        times = [0] + [(t0 + j * step) / dur for j in range(n + 1)]
        anim = discrete("width", [0] + [j * pitch for j in range(n + 1)], times, repeat).format(dur=dur)
        defs.append(f'<clipPath id="{cid}"><rect x="{x - 1}" y="{ty - 2}" height="22" width="0">{anim}</rect></clipPath>')
        return f'<g clip-path="url(#{cid})">{body}</g>'

    def typed(s, x, ty, cls, t0, step, dur, repeat):
        return reveal(text(s, x, ty, cls), x, ty, len(s), 12, t0, step, dur, repeat)

    rule = "# " + "-" * (CW // 12 - 2)

    # Letterhead, on paper.
    for s in LETTERHEAD:
        line(left=s)
    head_y = y - len(LETTERHEAD) * ROW
    blink = discrete("opacity", [0, 1, 0], [0, 0.96, 0.99]).format(dur=5)
    out.append(f'<g transform="translate({X + CW - 48} {head_y}) scale(4)">{sprite(FEET[0], "i")}'
               f'<path fill="#1b1b1b" opacity="0" d="M3 3h2v1h-2zM6 3h2v1h-2z">{blink}</path></g>')
    line(number=True)
    ty = y + 5
    step, t0 = 0.05, 0.4
    dur = t0 + len(HELLO) * step
    out.append(f'<rect class="i" x="{X - 8}" y="{y}" width="{width(HELLO) + 30}" height="{ROW}"/>')
    out.append(typed(HELLO, X, ty, "p", t0, step, dur, repeat=False))
    xs = [X] + [X + j * 12 for j in range(len(HELLO) + 1)]
    times = [0] + [(t0 + j * step) / dur for j in range(len(HELLO) + 1)]
    out.append(f'<rect class="p blink" y="{ty}" width="10" height="14" x="{X}">'
               f'{discrete("x", xs, times, repeat=False).format(dur=dur)}</rect>')
    line()
    line()
    line(left=rule, cls="g")
    line(center="EXHIBIT A: A YEAR OF CODE [STATIC SCALE]", cls="i")
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    line(left="365 DAYS, ONE PENGUIN", right="UPDATED DAILY", cls="i")
    line(left=f"CONTRIBUTIONS: {cal['totalContributions']:,}",
         right=f"LONGEST STREAK: {longest_streak(days)} DAYS", cls="i")

    # Contribution grid. A penguin walks it week by week, lighting each column.
    weeks = cal["weeks"]
    gx = X + (CW - (len(weeks) * 13 - 3)) // 2
    gy = y + 34
    ghost, lit = [], []
    for c, w in enumerate(weeks):
        for d in w["contributionDays"]:
            cell = f'x="{gx + c * 13}" y="{gy + d["weekday"] * 13}" width="10" height="10"'
            ghost.append(f'<rect {cell} opacity="{GHOST}"/>')
            level = sum(d["contributionCount"] >= s for s in SHADES)
            if level:
                lit.append(f'<rect class="l{level}" {cell}/>')
    T, walk = 16, 0.6
    times = [walk * k / len(weeks) for k in range(len(weeks) + 1)]
    walk = discrete("width", [k * 13 for k in range(len(weeks) + 1)], times).format(dur=T)
    defs.append(f'<clipPath id="walk"><rect x="{gx}" y="{gy}" height="91" width="0">{walk}</rect></clipPath>')
    out.append(f'<g class="i">{"".join(ghost)}</g><g clip-path="url(#walk)">{"".join(lit)}</g>')
    py = gy - 30
    pos = [f"{gx - 34},{py}"] + [f"{gx + (k - 1) * 13 - 7},{py}" for k in range(1, len(weeks) + 1)]
    frame_a = ["visible" if k % 2 == 0 or k == len(weeks) else "hidden" for k in range(len(weeks) + 1)]
    frame_b = ["hidden" if v == "visible" else "visible" for v in frame_a]
    out.append(
        f'<g><animateTransform attributeName="transform" type="translate" calcMode="discrete" '
        f'values="{";".join(pos)}" keyTimes="{";".join(f"{t:.4f}" for t in times)}" dur="{T}s" repeatCount="indefinite"/>'
        f'<g transform="scale(2)">'
        f'<g>{sprite(FEET[0], "i")}{discrete("visibility", frame_a, times).format(dur=T)}</g>'
        f'<g visibility="hidden">{sprite(FEET[1], "i", -1)}{discrete("visibility", frame_b, times).format(dur=T)}</g>'
        f'</g></g>')
    y = gy + 91 + 8
    lx = gx + len(weeks) * 13 - 3
    for level in range(len(SHADES), 0, -1):
        label = f"{SHADES[level - 1]}+"
        lx -= width(label)
        out.append(text(label, lx, y + 5, "g"))
        lx -= 16
        out.append(f'<rect class="l{level}" x="{lx}" y="{y + 7}" width="10" height="10"/>')
        lx -= 14
    out.append(text("PER DAY:", lx - width("PER DAY:"), y + 5, "g"))
    line()
    line(left=rule, cls="g")

    # About me: typed line by line, held, then typed again.
    line(center="EXHIBIT B: ABOUT ME", cls="i")
    line()
    # The array as it sits in memory: each string's bytes, then its 00.
    for c in CODE:
        line(left=c, cls="i")
    line()
    line(left=PROMPT, cls="g")
    data = b"".join(s.encode() + b"\0" for s in ABOUT)
    rows = [data[k:k + ROWB] for k in range(0, len(data), ROWB)]
    T2, step, pitch = 20, 0.03, 42
    hx = X + CW - (ROWB - 1) * pitch - 22  # hex flush right; each char sits under its byte
    out.append(text("offset", X, y + 5, "g"))
    out += [text(f"{k:02x}", hx + k * pitch, y + 5, "g") for k in range(ROWB)]
    line()
    t, events = 0.6, [(0, hx, y + 5)]
    for r, row in enumerate(rows):
        ty = y + 5
        out.append(text(f"0x{BASE + r * ROWB:08x}", X, ty, "g"))
        hexes = "".join(text(f"{b:02x}", hx + k * pitch, ty, "i" if b else "g") for k, b in enumerate(row))
        out.append(reveal(hexes, hx, ty, len(row), pitch, t, step, T2, repeat=True))
        events += [(t + j * step, hx + j * pitch, ty) for j in range(len(row) + 1)]
        t += len(row) * step + 0.2
        line()
    assert t < T2, t
    ts = [e[0] / T2 for e in events]
    out.append(f'<rect class="i blink" width="10" height="14" x="{X}" y="{events[0][2]}">'
               f'{discrete("x", [e[1] for e in events], ts).format(dur=T2)}'
               f'{discrete("y", [e[2] for e in events], ts).format(dur=T2)}</rect>')
    line()
    # The same strings, decoded once and left on screen to read.
    line(left="$ strings ./about", cls="g")
    t, step = 1.0, 0.02
    for s in ABOUT:
        ty = y + (ROW - 14) // 2
        out.append(typed(s, X, ty, "i", t, step, t + len(s) * step, repeat=False))
        t += len(s) * step + 0.2
        line()
    line()
    line(left=rule, cls="g")

    # Stack: bare logos; a light sweeps across them, like pokerbot's speed toggle.
    line(center="EXHIBIT C: STACK", cls="i")
    line()
    tiles = []
    for label, items in STACK:
        tx = X + 132
        out.append(text(label, X, y + 5, "g"))
        for item in items:
            if tx + TILE > X + CW:
                line(h=TILE_ROW)
                tx = X + 132
            tiles.append((tx, y, item))
            tx += TILE + 8
        line(h=TILE_ROW)
    slot, hold = 0.22, 6
    D = len(tiles) * slot + hold
    at = 100 * slot / D
    # The lit tile fills with ink and its logo's colours invert; the group
    # filter stacks on any dark-theme .inv filter of the logo inside it.
    css = [f"@keyframes hb{{0%{{opacity:1}}{at:.2f}%{{opacity:0}}}}",
           f"@keyframes hl{{0%{{filter:invert(1)}}{at:.2f}%{{filter:none}}}}",
           f".tb{{fill:var(--ink);opacity:0;animation:hb {D:.2f}s steps(1) infinite}}",
           f".tl{{animation:hl {D:.2f}s steps(1) infinite}}"]
    pad = (TILE - LOGO) // 2
    for k, (tx, ty, item) in enumerate(tiles):
        top = ty + 12 - TILE // 2  # centred on the row's line number
        delay = f'style="animation-delay:{k * slot:.2f}s"'
        out.append(f'<rect class="tb" {delay} x="{tx}" y="{top}" width="{TILE}" height="{TILE}" rx="5"/>')
        out.append(f'<g class="tl" {delay}>{icon(item, tx + pad, top + pad, LOGO)}</g>')
    line(left=rule, cls="g")
    line(left=f"LAST UPDATED {today.isoformat()}", right="END OF FILE", cls="g")
    y += 12

    glyphs = "".join(f'<path id="g{ord(c)}" d="{runs(rows.split(), "#")}"/>' for c, rows in FONT.items())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {y}" width="{W}" height="{y}" '
            f'shape-rendering="crispEdges" role="img" aria-label="Aaryan Pradhan, IIT Kharagpur, class of 2027">'
            f'<title>Aaryan Pradhan</title><style>{CSS}{"".join(css)}</style>'
            f'<defs>{glyphs}{"".join(defs)}</defs><rect class="p" width="{W}" height="{y}"/>{"".join(out)}</svg>')


if __name__ == "__main__":
    with open("profile.svg", "w") as f:
        f.write(render(fetch(), datetime.date.today()))
