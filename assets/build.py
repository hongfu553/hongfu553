"""產生 README 用的 SVG 插圖：名字是電路板上的鍍金線路。

字型：俐方體 11 號（Cubic 11，SIL OFL 1.1）https://github.com/ACh-K/Cubic-11
用法：pip install pillow && python assets/build.py path/to/Cubic_11.ttf
"""
import sys
from collections import deque
from math import dist
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent
FONT = ImageFont.truetype(sys.argv[1], 12)

GOLD, GOLD_LO, LED = "#F5BE41", "#B47A17", "#4BE08F"
THEMES = {
    "light": dict(mask="#1A3FC4", copper="#3560E6", ink="#1F2328",
                  pcb=("#2650DC", "#1637A8", "#0F2882"), chip=("#F4F7FF", "#C3CFF0", "#97A7D8")),
    "dark": dict(mask="#12267F", copper="#2747B8", ink="#F0F6FC",
                 pcb=("#2446C4", "#162F8E", "#0F216A"), chip=("#E6ECFF", "#A9B7E2", "#7B8BC0")),
}


def bitmap(text):
    """文字轉成點陣座標集合，靠齊左緣。"""
    im = Image.new("1", (12 * len(text) + 8, 16))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((0, 0), text, font=FONT, fill=1)
    px = {(x, y) for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))}
    left = min(x for x, _ in px)
    return {(x - left, y) for x, y in px}


def label(text, cx, y, px, fill):
    cells = bitmap(text)
    x0 = cx - (max(x for x, _ in cells) + 1) * px / 2
    d = "".join(f"M{x0 + x * px:g},{y + cy * px:g}h{px}v{px}h{-px}z" for x, cy in sorted(cells))
    return f'<path fill="{fill}" d="{d}"/>'


def d_of(pts):
    return "M" + " ".join(f"{x:g},{y:g}" for x, y in pts)


# ---------- 主視覺 ----------

def graph(cells):
    """相鄰像素連成線路；斜向只在沒有直角路徑時才連。"""
    g = {c: set() for c in cells}
    for x, y in cells:
        for dx, dy in ((1, 0), (0, 1), (1, 1), (-1, 1)):
            n = (x + dx, y + dy)
            if n in cells and not (dx and dy and ((x + dx, y) in cells or (x, y + dy) in cells)):
                g[x, y].add(n)
                g[n].add((x, y))
    return g


def runs(g):
    """把線路拆成最長的直線段。"""
    out = []
    for dx, dy in ((1, 0), (0, 1), (1, 1), (-1, 1)):
        for x, y in sorted(g):
            if (x + dx, y + dy) in g[x, y] and (x - dx, y - dy) not in g[x, y]:
                end = (x, y)
                while (end[0] + dx, end[1] + dy) in g[end]:
                    end = (end[0] + dx, end[1] + dy)
                out.append(((x, y), end))
    return out


def farthest(g, start):
    """從起點走最短路徑到最遠的節點。"""
    prev, q = {start: None}, deque([start])
    while q:
        last = q.popleft()
        for n in sorted(g[last]):
            if n not in prev:
                prev[n] = last
                q.append(n)
    path = []
    while last:
        path.append(last)
        last = prev[last]
    return path[::-1]


def hero(t, name):
    W, H, S, EDGE = 1200, 480, 27, 424
    cells = bitmap("張紘輔")
    top = min(y for _, y in cells)
    cells = {(x, y - top) for x, y in cells}
    cols, rows = max(x for x, _ in cells), max(y for _, y in cells)
    g = graph(cells)
    ox, oy = (W - cols * S) / 2, 62

    def at(c):
        return ox + c[0] * S, oy + c[1] * S

    # 金手指
    fingers = [x for x in range(48, 1153, 24) if not 400 < x < 440]
    # 名字底部每一段筆畫的左端，接到最近的金手指
    feeds, free = {}, fingers[3:-3]
    for c in sorted(c for c in cells if c[1] == rows and (c[0] - 1, rows) not in cells):
        x, y = at(c)
        f = min(free, key=lambda v: abs(v - x))
        free = [v for v in free if v > f]
        bend = abs(f - x)
        feeds[c] = [(f, EDGE + 8), (f, y + 26 + bend), (x, y + 26), (x, y)]

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="張紘輔">',
         '<style>path{stroke-linejoin:round}'
         '.t{stroke-dasharray:1;animation:t .7s ease-out both}@keyframes t{from{stroke-dashoffset:1}}'
         '.v{animation:v .3s .9s both}@keyframes v{from{opacity:0}}'
         '.s{fill:none;stroke:#fff;stroke-width:7;stroke-linecap:round;animation:s 5s linear infinite both}'
         '@keyframes s{to{stroke-dashoffset:var(--e)}}'
         '@media(prefers-reduced-motion:reduce){.t,.v{animation:none}.s{display:none}}</style>',
         # 板子，含插槽缺口
         f'<path fill="{t["mask"]}" d="M14,0H{W - 14}l14,14V{EDGE - 14}l-14,14H1172V{H - 8}l-8,8H434V{EDGE + 10}'
         f'h-28V{H}H36l-8,-8V{EDGE}H14l-14,-14V14z"/>']

    # 沿著板邊走的匯流排
    bus = []
    for i in range(3):
        m, f = 16 + i * 9, fingers[i]
        c = 18 - i * 3
        yb = 404 - i * 9
        left = [(f, EDGE + 8), (f, yb + 8), (f - 8, yb), (m + c, yb), (m, yb - c), (m, m + c), (m + c, m)]
        bus.append(left + [(W - x, y) for x, y in reversed(left)])
    for pts in bus:
        o.append(f'<path fill="none" stroke="{t["copper"]}" stroke-width="3.5" d="{d_of(pts)}"/>')
    for pts in feeds.values():
        o.append(f'<path fill="none" stroke="{t["copper"]}" stroke-width="6" d="{d_of(pts)}"/>')
    for x in fingers:
        o.append(f'<path fill="{GOLD}" d="M{x - 8},{EDGE + 8}h16v{H - EDGE - 14}h-16z"/>')

    # 鍍金筆畫：先畫一層暗邊，再畫亮面
    segs = sorted(runs(g), key=lambda s: (s[0][0], s[0][1]))
    for color, width in ((GOLD_LO, 17), (GOLD, 13)):
        for a, b in segs:
            delay = a[0] / cols * .5
            o.append(f'<path class="t" pathLength="1" style="animation-delay:{delay:.2f}s" fill="none" '
                     f'stroke="{color}" stroke-width="{width}" stroke-linecap="round" d="{d_of([at(a), at(b)])}"/>')
    # 筆畫端點是導通孔
    o.append('<g class="v">')
    for c in sorted(g):
        if len(g[c]) <= 1:
            x, y = at(c)
            o.append(f'<circle cx="{x:g}" cy="{y:g}" r="11" fill="{GOLD}"/><circle cx="{x:g}" cy="{y:g}" r="4.5" fill="{t["mask"]}"/>')
    o.append("</g>")

    # 訊號：從金手指進來，沿筆畫走到最遠處
    signals = [pts[:-1] + [at(c) for c in farthest(g, c)] for c, pts in feeds.items()][::2] + [bus[1]]
    for i, pts in enumerate(signals):
        length = sum(dist(a, b) for a, b in zip(pts, pts[1:]))
        o.append(f'<path class="s" style="--e:{-length - 10:.0f}px;animation-delay:{1.4 + i * .7:.1f}s" '
                 f'stroke-dasharray="36 {length + 60:.0f}" stroke-dashoffset="44" d="{d_of(pts)}"/>')
    o.append("</svg>")
    (OUT / f"hero-{name}.svg").write_text("\n".join(o))


# ---------- 旅程：四塊等角電路板 ----------

class Iso:
    U = 22

    def __init__(self, cx, cy, t):
        self.cx, self.cy, self.t, self.o = cx, cy, t, []

    def p(self, x, y, z=0):
        return self.cx + (x - y) * self.U * .866, self.cy + (x + y) * self.U * .5 - z * self.U

    def face(self, pts, fill):
        self.o.append(f'<path fill="{fill}" d="{d_of([self.p(*q) for q in pts])}z"/>')

    def box(self, x, y, z, w, d, h, colors):
        X, Y, Z = x + w, y + d, z + h
        self.face([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], colors[0])
        self.face([(x, Y, Z), (X, Y, Z), (X, Y, z), (x, Y, z)], colors[1])
        self.face([(X, y, Z), (X, Y, Z), (X, Y, z), (X, y, z)], colors[2])

    def board(self):
        self.box(-3.6, -3.6, -.4, 7.2, 7.2, .4, self.t["pcb"])

    def chip(self, cx, cy, r, h=.7, led=LED):
        # 接腳
        n = max(2, int(r * 3))
        for i in range(n):
            k = -r + (i + .5) * 2 * r / n
            self.box(cx + k - .1, cy + r, 0, .2, .3, .12, (GOLD, GOLD_LO, GOLD_LO))
            self.box(cx + r, cy + k - .1, 0, .3, .2, .12, (GOLD, GOLD_LO, GOLD_LO))
        self.box(cx - r, cy - r, 0, 2 * r, 2 * r, h, self.t["chip"])
        a, s = cx - r + .25, .36
        b = cy - r + .25
        self.face([(a, b, h), (a + s, b, h), (a + s, b + s, h), (a, b + s, h)], led)

    def trace(self, *pts, color=GOLD, width=5):
        self.o.append(f'<path fill="none" stroke="{color}" stroke-width="{width}" '
                      f'd="{d_of([self.p(*q) for q in pts])}"/>')


RED = "#FF6A55"


def lan(s):      # 兩台電腦，線路斷在中間
    s.board()
    s.trace((-1, 0), (-.45, 0))
    s.trace((.45, 0), (1, 0))
    s.trace((-.3, -.45), (.3, .45), color=RED)
    s.trace((-.3, .45), (.3, -.45), color=RED)
    s.chip(-2.1, 0, 1, led=RED)
    s.chip(2.1, 0, 1, led=RED)


def vpn(s):      # 一條有外殼的隧道
    s.board()
    s.chip(-2.1, 0, 1)
    s.box(-1.1, -.45, 0, 2.2, .9, .62, (GOLD, "#D2952A", GOLD_LO))
    s.chip(2.1, 0, 1)


def network(s):  # 一個節點接很多節點
    s.board()
    for x, y in ((-2.5, -2.5), (2.5, -2.5), (-2.5, 2.5), (2.5, 2.5)):
        s.trace((0, 0), (x, 0), (x, y))
    for x, y, r in ((-2.5, -2.5, .6), (2.5, -2.5, .6), (-2.5, 2.5, .6), (0, 0, 1.2), (2.5, 2.5, .6)):
        s.chip(x, y, r)


def cloud(s):    # 一層層疊起來的伺服器
    s.board()
    for i in range(3):
        z = .1 + i * .95
        s.box(-1.7, -1.7, z, 3.4, 3.4, .75, s.t["chip"])
        for k in range(3):
            x = -1.45 + k * .5
            s.face([(x, 1.7, z + .24), (x + .32, 1.7, z + .24), (x + .32, 1.7, z + .52), (x, 1.7, z + .52)],
                   GOLD if (i, k) == (1, 1) else LED if k < 2 else GOLD_LO)
        s.trace((.2, 1.7, z + .38), (1.4, 1.7, z + .38), color=s.t["pcb"][1], width=4)


SCENES = [(lan, "Minecraft 連線"), (vpn, "VPN 串接"), (network, "網路架構"), (cloud, "雲端主機")]


def journey(t, name, cols, suffix):
    cw, ch, px = 300, 270, 3
    W, H = cw * cols, ch * (4 // cols)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="{"、".join(l for _, l in SCENES)}">']
    for i, (draw, text) in enumerate(SCENES):
        x, y = cw * (i % cols) + cw / 2, ch * (i // cols)
        s = Iso(x, y + 104, t)
        draw(s)
        o += s.o + [label(text, x, y + 212, px, t["ink"])]
    o.append("</svg>")
    (OUT / f"journey-{name}{suffix}.svg").write_text("\n".join(o))


for n, theme in THEMES.items():
    hero(theme, n)
    journey(theme, n, 4, "")
    journey(theme, n, 2, "-mobile")
