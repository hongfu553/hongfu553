"""產生 README 用的 SVG 插圖。

字型：俐方體 11 號（Cubic 11，SIL OFL 1.1）https://github.com/ACh-K/Cubic-11
用法：pip install pillow && python assets/build.py path/to/Cubic_11.ttf
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent
FONT = ImageFont.truetype(sys.argv[1], 12)

THEMES = {
    "light": dict(
        sky="#8FC1F2", cloud="#C9E2FA", orb="#FFE27A", soy="#3B2016", soy_hi="#5E3524",
        front="#FFFDF6", top="#DDC894", side="#A98F5E", seam="#EFE6D0",
        onion=("#3E9B3A", "#86C94B"), chili="#DB3A26", ink="#1F2328",
        iso=("#FFF8E4", "#EEDFB9", "#D3BC8A")),
    "dark": dict(
        sky="#1B2A57", cloud="#2A3C70", orb="#F3F0DC", soy="#0F0A12", soy_hi="#2D1C22",
        front="#E9E6E4", top="#A09DBB", side="#62608A", seam="#D9D5D6",
        onion=("#2F8A45", "#74B650"), chili="#FF5A43", ink="#F0F6FC",
        iso=("#F4EEDF", "#CFC5B0", "#9C917F")),
}


def bitmap(text):
    """文字轉成點陣座標集合，靠齊 (0, 0)。"""
    im = Image.new("1", (12 * len(text) + 8, 16))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((0, 0), text, font=FONT, fill=1)
    px = {(x, y) for x in range(im.width) for y in range(im.height) if im.getpixel((x, y))}
    left = min(x for x, _ in px)
    return {(x - left, y) for x, y in px}


def poly(pts, fill):
    return f'<path fill="{fill}" d="M{" ".join(f"{x:g},{y:g}" for x, y in pts)}z"/>'


def rect(x, y, w, h, fill):
    return f'<path fill="{fill}" d="M{x:g},{y:g}h{w:g}v{h:g}h{-w:g}z"/>'


# ---------- 主視覺：用豆腐方塊蓋出名字 ----------

def hero(t, name):
    rnd = random.Random(553)
    W, H, S, D = 1200, 480, 28, 12
    cells = bitmap("張紘輔")
    y0 = min(y for _, y in cells)
    cells = {(x, y - y0) for x, y in cells}
    cols, rows = max(x for x, _ in cells) + 1, max(y for _, y in cells) + 1
    ground = 424
    ox, oy = (W - cols * S - D) / 2, ground - rows * S

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="張紘輔">',
         '<style>g.b{animation:b .42s cubic-bezier(.3,.9,.4,1) both}'
         '@keyframes b{from{transform:translateY(-420px)}}'
         '@media(prefers-reduced-motion:reduce){g.b{animation:none}}</style>',
         # 像素缺角
         f'<clipPath id="c"><path d="M16,0H{W-16}v8h8v8h8V{H-16}h-8v8h-8v8H16v-8h-8v-8h-8V16h8v-8h8z"/></clipPath>',
         f'<g clip-path="url(#c)">', rect(0, 0, W, H, t["sky"])]

    o.append(rect(1112, 28, 56, 56, t["orb"]))
    if name == "dark":
        o += [rect(1120, 36, 16, 16, "#D3CFB8"), rect(1144, 60, 16, 16, "#D3CFB8")]
        for _ in range(34):
            o.append(rect(rnd.randrange(0, 150) * 8, rnd.randrange(1, 36) * 8, 4, 4, "#AEB9E3"))
    for x, y, w in ((-40, 72, 260), (430, 24, 300), (900, 150, 340), (20, 250, 180)):
        o += [rect(x, y, w, 28, t["cloud"]), rect(x + 36, y - 24, w * .5, 24, t["cloud"]),
              rect(x + 60, y + 28, w * .6, 16, t["cloud"])]

    # 醬油
    o.append(rect(0, ground - 12, W, H, t["soy"]))
    for x, y, w in ((40, 440, 120), (190, 440, 24), (520, 452, 200), (930, 440, 150), (1100, 440, 24)):
        o.append(rect(x, y, w, 6, t["soy_hi"]))

    skyline = {}
    for x, y in cells:
        skyline[x] = min(y, skyline.get(x, 99))
    # 由下往上畫：上一排的正面會蓋住下一排的頂面
    for y in reversed(range(rows)):
        for gi in range(3):
            row = sorted(x for x, cy in cells if cy == y and gi * 12 <= x + 1 < (gi + 1) * 12 + (gi == 2) * 9)
            if not row:
                continue
            back, front = [], []
            for x in row:
                px, py = ox + x * S, oy + y * S
                if (x, y - 1) not in cells:
                    back.append(poly([(px, py), (px + D, py - D), (px + S + D, py - D), (px + S, py)], t["top"]))
                if (x + 1, y) not in cells:
                    back.append(poly([(px + S, py), (px + S + D, py - D), (px + S + D, py + S - D), (px + S, py + S)], t["side"]))
                front.append(rect(px, py, S + .3, S + .3, t["seam"]))
                front.append(rect(px, py, S - 1.5, S - 1.5, t["front"]))
                # 蔥花從上面灑下來，只落在每一直行的最頂端
                if skyline[x] == y:
                    for _ in range(4):
                        u, v = rnd.uniform(0, S - 9), rnd.uniform(3, D)
                        c = rnd.choice(t["onion"])
                        front.append(poly([(px + u + v, py - v), (px + u + v + 9, py - v),
                                           (px + u + v + 5, py - v + 5), (px + u + v - 4, py - v + 5)], c))
                    if rnd.random() < .7:
                        front.append(rect(px + rnd.randrange(2, S - 10), py, 7, rnd.choice((5, 9)), t["onion"][0]))
            delay = gi * .16 + (rows - 1 - y) * .055
            o.append(f'<g class="b" style="animation-delay:{delay:.2f}s">{"".join(back + front)}</g>')
    o.append("</g></svg>")
    (OUT / f"hero-{name}.svg").write_text("\n".join(o))


# ---------- 旅程：四個等角場景 ----------

class Iso:
    U = 22

    def __init__(self, cx, cy, t):
        self.cx, self.cy, self.t, self.o = cx, cy, t, []

    def p(self, x, y, z):
        return self.cx + (x - y) * self.U * .866, self.cy + (x + y) * self.U * .5 - z * self.U

    def box(self, x, y, z, w, d, h, colors=None, onion=0, seed=1):
        top, left, right = colors or self.t["iso"]
        p = self.p
        self.o += [
            poly([p(x, y, z + h), p(x + w, y, z + h), p(x + w, y + d, z + h), p(x, y + d, z + h)], top),
            poly([p(x, y + d, z + h), p(x + w, y + d, z + h), p(x + w, y + d, z), p(x, y + d, z)], left),
            poly([p(x + w, y, z + h), p(x + w, y + d, z + h), p(x + w, y + d, z), p(x + w, y, z)], right)]
        rnd = random.Random(seed)
        for _ in range(onion):
            a, b, s = x + rnd.uniform(.1, w - .5), y + rnd.uniform(.1, d - .5), .34
            self.o.append(poly([p(a, b, z + h), p(a + s, b, z + h), p(a + s, b + s, z + h), p(a, b + s, z + h)],
                               rnd.choice(self.t["onion"])))

    def cable(self, *pts, dash=False):
        d = " ".join("%g,%g" % self.p(*q) for q in pts)
        extra = ' stroke-dasharray="7 8"' if dash else ""
        self.o.append(f'<path fill="none" stroke="{self.t["chili"]}" stroke-width="6"{extra} d="M{d}"/>')

    def led(self, x, y, z, w=.34, c=None):
        """畫在左側面上的小燈。"""
        p = self.p
        self.o.append(poly([p(x, y, z), p(x + w, y, z), p(x + w, y, z + .3), p(x, y, z + .3)], c or self.t["onion"][0]))


def lan(s):      # 兩個玩家，連不起來
    s.box(-3.2, .6 - 1.6, 0, 2, 2, 2, onion=9, seed=2)
    s.cable((-1.2, 0, .5), (1.6, 0, .5), dash=True)
    s.box(1.6, -1, 0, 2, 2, 2, onion=9, seed=3)


def vpn(s):      # 一條隧道接起來
    t = s.t
    s.box(-3.2, -1, 0, 2, 2, 2, onion=9, seed=2)
    s.box(-1.2, -.45, .5, 2.8, .9, .9, (t["chili"], "#B32A1B", "#8E1F14"))
    s.box(1.6, -1, 0, 2, 2, 2, onion=9, seed=3)


def network(s):  # 一個節點接很多節點
    s.cable((0, 0, 0), (0, -3, 0))
    s.cable((0, 0, 0), (-3, 0, 0))
    s.box(-.6, -3.6, 0, 1.2, 1.2, 1.2, onion=4, seed=4)
    s.box(-3.6, -.6, 0, 1.2, 1.2, 1.2, onion=4, seed=5)
    s.cable((0, 0, 0), (3, 0, 0))
    s.cable((0, 0, 0), (0, 3, 0))
    s.box(-1, -1, 0, 2, 2, 2, onion=9, seed=6)
    s.box(2.4, -.6, 0, 1.2, 1.2, 1.2, onion=4, seed=7)
    s.box(-.6, 2.4, 0, 1.2, 1.2, 1.2, onion=4, seed=8)


def cloud(s):    # 雲上的伺服器
    sky = ("#CFE5FB", "#A5CBF1", "#86B3E2")
    s.box(-2.6, -2.2, -1, 4.6, 4, 1, sky)
    s.box(-1.4, 1.8, -1, 3, 1, .7, sky)
    s.box(2, -1.2, -1, 1, 2.4, .7, sky)
    for i in range(3):
        z = i * 1.25
        s.box(-1.3, -1.2, z, 2.4, 2.4, 1.05, onion=11 if i == 2 else 0, seed=9)
        s.led(-1, 1.2, z + .38)
        s.led(-.45, 1.2, z + .38, c=s.t["chili"] if i == 1 else None)


SCENES = [(lan, "Minecraft 連線"), (vpn, "VPN 串接"), (network, "網路架構"), (cloud, "雲端主機")]


def label(text, cx, y, px, fill):
    cells = bitmap(text)
    x0 = cx - (max(x for x, _ in cells) + 1) * px / 2
    d = "".join(f"M{x0 + x * px:g},{y + cy * px:g}h{px}v{px}h{-px}z" for x, cy in sorted(cells))
    return f'<path fill="{fill}" d="{d}"/>'


def journey(t, name, cols, suffix):
    cw, ch, px = 300, 264, 3
    W, H = cw * cols, ch * (4 // cols)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="{"、".join(l for _, l in SCENES)}">']
    for i, (draw, text) in enumerate(SCENES):
        x, y = cw * (i % cols) + cw / 2, ch * (i // cols)
        s = Iso(x, y + 112, t)
        draw(s)
        o += s.o + [label(text, x, y + 200, px, t["ink"])]
    o.append("</svg>")
    (OUT / f"journey-{name}{suffix}.svg").write_text("\n".join(o))


for n, theme in THEMES.items():
    hero(theme, n)
    journey(theme, n, 4, "")
    journey(theme, n, 2, "-mobile")
