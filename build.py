#!/usr/bin/env python3
"""Draw profile.svg: a pixel-art, line-numbered page in the style of
pokerbot.sequoiacap.com. Light and dark themes live in the one file.

    python3 build.py        # needs GITHUB_TOKEN or a logged-in `gh`
"""
import datetime, json, os, subprocess, urllib.request

USER = "aaryan-pradhan"
W, X, CW = 880, 60, 800      # canvas width, text column x, text column width
ROW = 24                      # height of one numbered line

LETTERHEAD = ["AARYAN PRADHAN", "IIT KHARAGPUR, CLASS OF 2027", "BOMBAY 400076"]
HELLO = "HI, I TINKER WITH OPEN-SOURCE SOFTWARE."
ABOUT = [
    "i use arch btw, but mint was my first love",
    "i write math notes like euclid: axioms, then proofs.",
]
BASE, ROWB = 0x7FFE2027, 16  # dump start address, bytes per row
CODE = ["auto* p = reinterpret_cast<unsigned char*>(&about);",
        "for (size_t i = 0; i < sizeof about; i++) dump(p[i]);"]
PROMPT = "$ ./about"
STACK = [
    ("LANGUAGES", ["PYTHON", "C++", "C", "C#", "RUST", "JAVA", "TYPESCRIPT", "JAVASCRIPT", "R", "BASH"]),
    ("WEB", ["REACT", "NODE", "EXPRESS", "DJANGO", "TAILWIND", "VITE", "FIREBASE"]),
    ("DATA", ["POSTGRES", "MONGODB", "REDIS", "CELERY", "BULLMQ"]),
    ("ML", ["PYTORCH", "SCIKIT-LEARN", "NUMPY", "SCIPY", "LIGHTGBM", "JUPYTER"]),
    ("TOOLS", ["DOCKER", "GIT", "LINUX MINT", "ARCH", "LATEX", "VITEST"]),
]
# 16x16 logos in brand colours: Simple Icons (CC0) shrunk to 16px, except
# C#, Java, BullMQ and LightGBM, drawn by hand. Each row is 4 hex digits.
ICONS = {
    "PYTHON": ("#3776AB", "07e00bf00ff007f07ffe7ffeffffffffffffffff7ffe7ffe0ff00ff00ff003c0"),
    "C++": ("#00599C", "018007e01ff83e7c781e700e73de63fe63fe73de700e781e3e7c1ff807e00180"),
    "C": ("#A8B9CC", "03e00ff81ffc3ffc7e3e7c1e7c00780078007c007c1e7e3e3ffe1ffc0ff807e0"),
    "C#": ("#9B4F96", "0000000000001f003192603f60126012603f601231801f000000000000000000"),
    "RUST": ("#000000", "03c00ff01db8300c7fe67ff6ee77cfe3cfe7ee777f7e780e381c1c380ff003c0"),
    "JAVA": ("#ED8B00", "0000024004800240048000003ff03ff63ff23ff21fec0fc07ffe3ffc00000000"),
    "TYPESCRIPT": ("#3178C6", "ffffffffffffffffffffffffffffc043f39ffb8ffbc3fbf3fbf9fb83fbc7ffff"),
    "JAVASCRIPT": ("#F7DF1E", "fffffffffffffffffffffffffffffee7fe43fe4ffe47fe73fe79f0c3f8e7ffff"),
    "R": ("#276DC3", "000000000ff03ffc7c06f1fbe1fde18fe1dd71fe3ffc1ffc03dc018e00000000"),
    "BASH": ("#4EAA25", "00000000000000000002000e003e007e00fe00fe00be00de00bc00f800e00080"),
    "REACT": ("#61DAFB", "00000c301188118813c81e784c32899189914c321e7813c8118811880c300000"),
    "NODE": ("#5FA04E", "018006601c18300c400244f2451245c24472451a45f24402340c181802600180"),
    "EXPRESS": ("#0A0A0A", "00000000ff00800080809a488100a110a02081489a0080048002ffff00000000"),
    "DJANGO": ("#092E20", "01cc01cc01cc01c00fcc1fcc39cc39cc39cc39cc3fcc1fdc001c001c00380030"),
    "TAILWIND": ("#06B6D4", "00000000000003c007e001f0007e003c3c007e000f8007e003c0000000000000"),
    "VITE": ("#9135FF", "0ff81ff83ff87ff0ffe0ffe003ff07fe0ffc0ff81ff800f000e000c000800000"),
    "FIREBASE": ("#DD2C00", "008001c002400220041004081e0c27042584248422842284318c11c80f7003c0"),
    "POSTGRES": ("#4169E1", "2d740010000100010618000000020000400c070c2a0a15080000000000900060"),
    "MONGODB": ("#47A248", "0000018003c007c007e007e007e00ff00ff007e007e007e003c0018000800000"),
    "REDIS": ("#FF4438", "000007f81ffc3ffe3dce338e078e0ffc1ffc3ff13f037b8ef3fce1fc60f00000"),
    "CELERY": ("#37814A", "fffffffff83ff00ff3dff3fff3fff3fff3fff3fff3fff3dff00ff83fffffffff"),
    "BULLMQ": ("#E5383B", "000000008001c003700e3ffc7ffedffb1bd81ff80ff00bd007e0000000000000"),
    "PYTORCH": ("#EE4C2C", "00000100030006200c001808300c2004600660066006300c300c18180ff003c0"),
    "SCIKIT-LEARN": ("#F7931E", "000000000000000000f801fc03fc63fcf6fcfefaff4d7bf00000000000000000"),
    "NUMPY": ("#013243", "018003c018183c3c018063c66006767676747e705e464e164e76067406600040"),
    "SCIPY": ("#8CAAE6", "00000fe01ff8387c7bbcfbd8fbe2f9fefe3effdec3de19dc3c3c1ff80fe00000"),
    "LIGHTGBM": ("#4CAF50", "0000000003c003c001801ff818183c3c3c3c18007c004400ee00ee0000000000"),
    "JUPYTER": ("#F37626", "000c018827f00c38100000000000000000000000000018180ff003e038001000"),
    "DOCKER": ("#6172FF", "0000000000003ee77efffeffff7eff98fff8fff8fff87ff03fe0000000000000"),
    "GIT": ("#F03C2E", "018003c001e00cf01e783e3c7f1eff4fff4f7f7e3e7c1e780ff007e003c00180"),
    "LINUX MINT": ("#86BE43", "07e01c38300c60064802cbf38a518a518a518811c81347e26006300c1c3807e0"),
    "ARCH": ("#1793D1", "0000010001800380038003c007c00fe00fe01ef01c703c783c78701c40060000"),
    "LATEX": ("#008080", "00000000200070007c00fe30fe707fe07fe07fc03fc01f801c00100000000000"),
    "VITEST": ("#00FF74", "003f007f00fe00fc81fce1f8f3f8fff0fff0ffe0ffe07fc01f800f8003000100"),
}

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
@media (prefers-color-scheme:dark){svg{--paper:#0d1117;--ink:#e6edf3;--grey:#6e7681}.fd{fill:var(--ink)}}
@media (prefers-color-scheme:light){.fl{fill:var(--ink)}}
.p{fill:var(--paper)}.i{fill:var(--ink)}.g{fill:var(--grey)}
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


def faint(colour, paper):
    """True when colour has under 1.5:1 contrast on paper, so a logo drawn in
    it falls back to ink. The label beside it carries the meaning; the logo
    only has to stay visible, so brand colours win down to near-invisible."""
    def lum(c):
        v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    lo, hi = sorted((lum(colour), lum(paper)))
    return (hi + 0.05) / (lo + 0.05) < 1.5


def icon(name, x, y):
    colour, bits = ICONS[name]
    rows = [f"{int(bits[i:i + 4], 16):016b}" for i in range(0, 64, 4)]
    cls = " ".join(c for c, paper in (("fl", "#ffffff"), ("fd", "#0d1117")) if faint(colour, paper))  # papers from CSS
    cls = f' class="{cls}"' if cls else ""
    return f'<path fill="{colour}"{cls} transform="translate({x} {y})" d="{runs(rows, "1")}"/>'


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
             'weeks{contributionDays{contributionCount contributionLevel weekday}}}}}}' % USER)
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                 {"Authorization": f"bearer {token}"})
    data = json.load(urllib.request.urlopen(req))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


GHOST = 0.14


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
    head_y = y - 3 * ROW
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
    line()

    line()
    line(center="EXHIBIT A: A YEAR OF CODE", cls="i")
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
            lit.append(f'<rect {cell} opacity="{GHOST if d["contributionLevel"] == "NONE" else 1}"/>')
    T, walk = 16, 0.6
    times = [walk * k / len(weeks) for k in range(len(weeks) + 1)]
    walk = discrete("width", [k * 13 for k in range(len(weeks) + 1)], times).format(dur=T)
    defs.append(f'<clipPath id="walk"><rect x="{gx}" y="{gy}" height="91" width="0">{walk}</rect></clipPath>')
    out.append(f'<g class="i">{"".join(ghost)}</g><g class="i" clip-path="url(#walk)">{"".join(lit)}</g>')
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
    y = gy + 91 + 12
    line()
    line()
    line(left=rule, cls="g")
    line()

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
    T2, step, pitch = 15, 0.05, 42
    hx = X + CW - (ROWB - 1) * pitch - 22  # hex flush right; each char sits under its byte
    out.append(text("offset", X, y + 5, "g"))
    out += [text(f"{k:02x}", hx + k * pitch, y + 5, "g") for k in range(ROWB)]
    line()
    t, events = 0.6, [(0, hx + 6, y + 1 + ROW)]
    for r, row in enumerate(rows):
        ty = y + 5
        out.append(text(f"0x{BASE + r * ROWB:08x}", X, ty, "g"))
        hexes = "".join(text(f"{b:02x}", hx + k * pitch, ty, "i" if b else "g") for k, b in enumerate(row))
        out.append(reveal(hexes, hx, ty, len(row), pitch, t, step, T2, repeat=True))
        line()
        ty = y + 1
        chars = "".join(text(chr(b), hx + k * pitch + 6, ty, "g") if b else text("\\0", hx + k * pitch, ty, "g")
                        for k, b in enumerate(row) if b != 32)
        out.append(reveal(chars, hx, ty, len(row), pitch, t, step, T2, repeat=True))
        events += [(t + j * step, hx + j * pitch + 6, ty) for j in range(len(row) + 1)]
        t += len(row) * step + 0.2
        line()
    assert t < T2, t
    ts = [e[0] / T2 for e in events]
    out.append(f'<rect class="i blink" width="10" height="14" x="{X}" y="{events[0][2]}">'
               f'{discrete("x", [e[1] for e in events], ts).format(dur=T2)}'
               f'{discrete("y", [e[2] for e in events], ts).format(dur=T2)}</rect>')
    line()
    line(left=rule, cls="g")
    line()

    # Stack: a selection box sweeps across the tiles, like pokerbot's speed toggle.
    line(center="EXHIBIT C: STACK", cls="i")
    line()
    tiles = []
    for label, items in STACK:
        tx = X + 132
        out.append(text(label, X, y + 5, "g"))
        for item in items:
            w = width(item) + 37  # 7 pad, 16 logo, 6 gap, text, 8 pad
            if tx + w > X + CW:
                line(h=ROW + 8)
                tx = X + 132
            tiles.append((tx, y, item, w))
            tx += w + 8
        line(h=ROW + 8)
    slot, hold = 0.22, 6
    D = len(tiles) * slot + hold
    at = 100 * slot / D
    css = [f"@keyframes hb{{0%{{fill:var(--ink)}}{at:.2f}%{{fill:var(--paper)}}}}",
           f"@keyframes hf{{0%{{fill:var(--paper)}}{at:.2f}%{{fill:var(--ink)}}}}",
           f".tb{{fill:var(--paper);stroke:var(--ink);stroke-width:2;animation:hb {D:.2f}s steps(1) infinite}}",
           f".tf{{fill:var(--ink);animation:hf {D:.2f}s steps(1) infinite}}"]
    for k, (tx, ty, item, w) in enumerate(tiles):
        delay = f"animation-delay:{k * slot:.2f}s"
        out.append(f'<rect class="tb" style="{delay}" x="{tx}" y="{ty + 1}" width="{w}" height="22"/>')
        out.append(icon(item, tx + 7, ty + 4))
        out.append(text(item, tx + 29, ty + 5, "tf").replace('class="tf"', f'class="tf" style="{delay}"'))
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
