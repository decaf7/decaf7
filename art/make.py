"""Draws the pixel pictures of this profile.   python3 art/make.py   (needs Pillow, only to turn letters into pixels)"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).resolve().parent
SKY, GLOW, NIGHT, EDGE, MILK, TEA, SCREEN = "#A58CC0", "#B7A1D0", "#2B2140", "#4B3A69", "#F3ECF8", "#A9D79B", "#191228"
CUPS = ("#F3ECF8", "#E58FA8", "#7FB7D9", "#F0C36B", "#C9B3E0", "#E9835F", TEA)
RINGS = ("#FF9A86", "#FF8597", "#F57DB4", "#DB7FD9", "#B985F5", "#9A8CFF", "#7FA0FF")


class Grid:
    def __init__(s, w, h): s.w, s.h, s.p = w, h, {}
    def box(s, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w): s.p[i, j] = c
        return s
    def words(s, x, y, text, c, size=10, font="/System/Library/Fonts/Geneva.ttf", bold=0):
        f = ImageFont.truetype(font, size); w = int(f.getlength(text)) + 4
        im = Image.new("1", (w, size * 2)); ImageDraw.Draw(im).text((0, 0), text, 1, font=f)
        for j in range(im.height):
            for i in range(w):
                if im.getpixel((i, j)):
                    for b in range(bold + 1): s.p[x + i + b, y + j] = c
        return w
    def svg(s, cell):
        out = []
        for j in range(s.h):
            i = 0
            while i < s.w:
                c = s.p.get((i, j)); n = i + 1
                while c and n < s.w and s.p.get((n, j)) == c: n += 1
                if c: out.append(f'<path fill="{c}" d="M{i*cell} {j*cell}h{(n-i)*cell}v{cell}h-{(n-i)*cell}z"/>')
                i = n
        return "".join(out)


def big(g, x, y, text, c):
    """Letters of the name, drawn by hand on a small grid."""
    L = {"M": ["##...##", "###.###", "#######", "##.#.##", "##...##", "##...##", "##...##", "##...##"],
         "e": [".....", ".....", ".###.", "##.##", "#####", "##...", "##.##", ".###."], "s": [".....", ".....", ".####", "##...", ".###.", "...##", "...##", "####."],
         "h": ["##...", "##...", "####.", "##.##", "##.##", "##.##", "##.##", "##.##"], "a": [".....", ".....", ".###.", "...##", ".####", "##.##", "##.##", ".####"],
         "l": ["##", "##", "##", "##", "##", "##", "##", "##"]}
    for ch in text:
        for j, row in enumerate(L[ch]):
            for i, v in enumerate(row):
                if v == "#": g.box(x + i * 2, y + j * 2, 2, 2, c)
        x += len(L[ch][0]) * 2 + 2


def page(w, h, body, title, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}" shape-rendering="crispEdges"><style>{css}'
            '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>' + body + "</svg>\n")


def steam(x, y, cell, c=MILK):
    """Two shapes that take turns, as in an old game."""
    a, b = [(1, 0), (0, 1), (0, 2), (1, 3), (1, 4), (0, 5)], [(0, 0), (1, 1), (1, 2), (0, 3), (0, 4), (1, 5)]
    draw = lambda pts, k: f'<g class="s{k}">' + "".join(f'<rect x="{(x+i)*cell}" y="{(y+j)*cell}" width="{cell}" height="{cell}" fill="{c}" opacity="{.35+.1*j:.2f}"/>' for i, j in pts) + "</g>"
    return draw(a, 1) + draw(b, 2)
STEAM = "@keyframes a{0%,49%{opacity:1}50%,100%{opacity:0}}@keyframes b{0%,49%{opacity:0}50%,100%{opacity:1}}.s1{animation:a 1.6s infinite}.s2{opacity:0;animation:b 1.6s infinite}"


def hero():
    C, W, H = 8, 160, 54; g = Grid(W, H); g.box(0, 0, W, H, SKY)
    for j in range(-22, 23):                                          # a pale disc behind the desk, like a low sun
        half = round(math.sqrt(22 * 22 - j * j)); g.box(119 - half, max(0, 25 + j), 2 * half, 1, GLOW)
    g.box(0, 43, W, 11, NIGHT); g.box(0, 43, W, 1, EDGE)
    big(g, 12, 8, "Meshal", MILK)
    for k, c in enumerate(CUPS):                                       # seven cups: decaf7
        x = 12 + k * 9; g.box(x, 38, 5, 5, c); g.box(x + 5, 39, 1, 1, c); g.box(x + 6, 40, 1, 1, c); g.box(x + 5, 41, 1, 1, c); g.box(x, 42, 5, 1, c); g.box(x + 1, 38, 3, 1, "#5A3B2E")
    g.box(100, 19, 38, 22, NIGHT); g.box(102, 21, 34, 18, SCREEN); g.box(96, 41, 46, 2, "#6C5A8C"); g.box(113, 41, 12, 1, EDGE)
    body = g.svg(C)
    code = [(0, 8, 4), (2, 14, 2), (4, 9, 5), (4, 17, 0), (2, 6, 3), (0, 11, 6), (2, 19, 1)]; css = STEAM
    for k, (ind, n, col) in enumerate(code):                           # the screen fills once, then stays
        body += f'<rect class="t t{k}" x="{(104+ind)*C}" y="{(23+k*2)*C}" width="{n*C}" height="{C}" fill="{RINGS[col]}"/>'
        css += f".t{k}{{animation-delay:{.3+k*.35:.2f}s;animation-timing-function:steps({n})}}"
    css += "@keyframes t{from{transform:scaleX(0)}}.t{transform-box:fill-box;transform-origin:left;animation:t .35s both}"
    body += steam(12 + 6 * 9 + 1, 31, C)
    (OUT / "desk.svg").write_text(page(W * C, H * C, body, "Meshal. A desk in pixels: a laptop writing code and seven cups, the last one still steaming.", css))


def tile(name, title, paint, css="", extra=""):
    C, W, H = 8, 76, 34; g = Grid(W, H); g.box(0, 0, W, H, SKY); paint(g)
    (OUT / f"{name}.svg").write_text(page(W * C, H * C, g.svg(C) + (extra(C) if extra else ""), title, css))


def tiles():
    def a(g):                                                          # an agent at work: a list that ticks itself off
        g.box(0, 28, 76, 6, NIGHT); g.box(18, 4, 40, 24, NIGHT); g.box(19, 7, 38, 20, MILK)
        for k, c in enumerate(("#E58FA8", "#F0C36B", TEA)): g.box(19 + k * 2, 5, 1, 1, c)
        for k, n in enumerate((22, 16, 20)): g.box(22, 9 + k * 6, 5, 5, EDGE); g.box(23, 10 + k * 6, 3, 3, MILK); g.box(30, 11 + k * 6, n, 1, EDGE)
    def ticks(C):
        out = "".join(f'<rect class="k k{k}" x="{23*C}" y="{(10+k*6)*C}" width="{3*C}" height="{3*C}" fill="{RINGS[1 + k * 2]}"/>' for k in range(3))
        hand = Grid(8, 9)
        for j, n in enumerate((1, 2, 3, 4, 5, 6, 3)): hand.box(0, j, n, 1, NIGHT)
        return out + f'<g class="h"><g transform="translate({25*C} {12*C})">{hand.svg(C)}</g></g>'
    css = ("@keyframes h{0%,20%{transform:translateY(0)}33%,53%{transform:translateY(48px)}66%,90%{transform:translateY(96px)}100%{transform:translateY(0)}}.h{animation:h 6s steps(4) infinite}"
           + "".join(f"@keyframes k{k}{{0%,{8+k*33}%{{opacity:0}}{9+k*33}%,96%{{opacity:1}}97%,100%{{opacity:0}}}}.k{k}{{animation:k{k} 6s infinite}}" for k in range(3)))
    tile("agents", "AI agents: a list of jobs that ticks itself off", a, css, ticks)
    def b(g):                                                          # two languages, one site: the same page, mirrored
        g.box(0, 28, 76, 6, NIGHT)
        for x, flip in ((7, 0), (40, 1)):
            g.box(x, 5, 29, 23, NIGHT); g.box(x + 1, 8, 27, 19, MILK)
            for k, c in enumerate(("#E58FA8", "#F0C36B", TEA)): g.box(x + 1 + k * 2, 6, 1, 1, c)
            for j, n in ((10, 12), (12, 18), (14, 15)): g.box(x + 3 if not flip else x + 26 - n, j, n, 1, EDGE)
            for k in range(3): g.box(x + 3 + k * 8, 18, 7, 6, ("#7FB7D9", "#C9B3E0", "#F0C36B")[k if not flip else 2 - k])
    tile("aldeyabi", "Al-Deyabi Group: the same web page twice, from left to right and from right to left", b)
    def c(g):                                                          # a clapper and a strip of film
        g.box(0, 28, 76, 6, NIGHT); g.box(24, 12, 28, 16, SCREEN); g.box(24, 7, 28, 4, MILK)
        for k in range(5):
            for j in range(4): g.box(26 + k * 6 - j + 2, 7 + j, 3, 1, SCREEN)
        for j, n in ((16, 18), (19, 12), (22, 15)): g.box(28, j, n, 1, "#C9B3E0")
        for x in (6, 58):
            g.box(x, 4, 12, 24, NIGHT)
            for k in range(4): g.box(x + 3, 5 + k * 6, 6, 5, RINGS[k + (2 if x > 9 else 0)]); g.box(x + 1, 6 + k * 6, 1, 2, SKY); g.box(x + 10, 6 + k * 6, 1, 2, SKY)
    tile("athran", "Athran: a clapperboard between two strips of film", c)
    def d(g):                                                          # threads waiting for their turn on one processor
        g.box(0, 28, 76, 6, NIGHT); g.box(47, 6, 20, 20, NIGHT); g.box(50, 9, 14, 14, EDGE); g.box(54, 13, 6, 6, TEA)
        for k in range(5): g.box(49 + k * 4, 4, 1, 2, NIGHT); g.box(49 + k * 4, 26, 1, 2, NIGHT); g.box(67, 8 + k * 4, 2, 1, NIGHT); g.box(45, 8 + k * 4, 2, 1, NIGHT)
        for k, (y, col) in enumerate(((8, 0), (12, 2), (16, 4), (20, 6))): g.box(6, y, 38, 1, GLOW)
    run = lambda C: "".join(f'<rect class="r r{k}" x="{6*C}" y="{y*C}" width="{8*C}" height="{C}" fill="{RINGS[col]}"/>' for k, (y, col) in enumerate(((8, 0), (12, 2), (16, 4), (20, 6))))
    tile("pintos", "Pintos: four threads running to one processor", d, "@keyframes r{25%,100%{transform:translateX(240px)}}.r{animation:r 6s steps(15) infinite}" + "".join(f".r{k}{{animation-delay:{k*1.5}s}}" for k in range(4)), run)


def menu():
    C, W, H = 4, 320, 122; g = Grid(W, H); g.box(0, 0, W, H, NIGHT); g.box(3, 3, W - 6, H - 6, EDGE); g.box(4, 4, W - 8, H - 8, NIGHT)
    cols = (("Languages", ("TypeScript", "JavaScript", "Python", "C", "SQL", "HTML and CSS"), RINGS[1]), ("Frameworks", ("React", "Next.js", "Node.js", "Tailwind", "Framer Motion"), "#F0C36B"),
            ("Tools", ("Claude Code", "Supabase", "PostgreSQL", "Vercel", "Git and Linux", "Figma"), TEA))
    for k, (head, rows, c) in enumerate(cols):
        x = 18 + k * 102; g.words(x, 12, head, c, 12, bold=1); g.box(x, 31, 78, 1, EDGE)
        for j, t in enumerate(rows): g.words(x, 36 + j * 12, t, MILK, 10)
    (OUT / "menu.svg").write_text(page(W * C, H * C, g.svg(C), "What I work with. " + ". ".join(f"{h}: {', '.join(r)}" for h, r, _ in cols)))


hero(); tiles(); menu()
