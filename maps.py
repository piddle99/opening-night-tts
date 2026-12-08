"""Draws the five battle maps: textured floors, walls, doors, props, lighting, grid."""
import math, random, textwrap
from PIL import Image, ImageColor, ImageDraw, ImageFont

PX = 70  # pixels per 5-ft square


def P(v):
    return int(v * PX)


def font(size, bold=True):
    return ImageFont.truetype(f"C:/Windows/Fonts/georgia{'b' if bold else ''}.ttf", size)


def shade(c, k, a=255):
    return tuple(max(0, min(255, int(v * k))) for v in ImageColor.getrgb(c)[:3]) + (a,)


# ---------- floor textures: each returns an RGBA image of the given size ----------
def wood(r, w, h, c):
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im); ph = PX // 3
    for y in range(0, h, ph):
        k = r.uniform(0.85, 1.12)
        d.rectangle([0, y, w, y + ph], fill=shade(c, k))
        for _ in range(w // 35):
            gx, gy = r.randint(0, w), y + r.randint(4, ph - 4)
            d.line([gx, gy, gx + r.randint(15, 60), gy], fill=shade(c, k * 0.86))
        x = r.randint(0, 3 * PX)
        while x < w:
            d.line([x, y, x, y + ph], fill=shade(c, 0.5), width=2); x += r.randint(2 * PX, 5 * PX)
        d.line([0, y, w, y], fill=shade(c, 0.5), width=2)
    return im


def stone(r, w, h, c):
    im = Image.new("RGBA", (w, h), shade(c, 0.4)); d = ImageDraw.Draw(im); s = PX // 2
    for y in range(0, h, s):
        x = -r.randint(0, s)
        while x < w:
            bw = r.randint(s, int(s * 1.8))
            d.rounded_rectangle([x + 2, y + 2, x + bw - 2, y + s - 2], 4, fill=shade(c, r.uniform(0.8, 1.15)))
            x += bw
    return im


def speckle(r, w, h, c, n, size):
    im = Image.new("RGBA", (w, h), shade(c, 1)); d = ImageDraw.Draw(im)
    for _ in range(w * h // n):
        x, y, s = r.randint(0, w), r.randint(0, h), r.randint(1, size)
        d.ellipse([x - s, y - s, x + s, y + s], fill=shade(c, r.uniform(0.7, 1.3)))
    return im


def dirt(r, w, h, c):
    return speckle(r, w, h, c, 60, 4)


def gravel(r, w, h, c):
    im = speckle(r, w, h, c, 25, 2); d = ImageDraw.Draw(im)
    for x in range(0, w, 3 * PX):
        d.line([x, 0, x, h], fill=shade(c, 0.6), width=3)
    return im


def carpet(r, w, h, c):
    im = Image.new("RGBA", (w, h), shade(c, 1)); d = ImageDraw.Draw(im)
    for i in range(-h, w, PX // 2):
        d.line([i, 0, i + h, h], fill=shade(c, 1.12), width=2)
        d.line([i, h, i + h, 0], fill=shade(c, 0.88), width=2)
    d.rectangle([10, 10, w - 10, h - 10], outline="#c9a227", width=3)
    return im


def checker(r, w, h, c):
    a, b = c; im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    for y in range(0, h, PX // 2):
        for x in range(0, w, PX // 2):
            col = a if (x + y) // (PX // 2) % 2 == 0 else b
            d.rectangle([x, y, x + PX // 2, y + PX // 2], fill=shade(col, r.uniform(0.93, 1.07)))
    return im


TEX = {
    "wood": (wood, "#7a5230"), "darkwood": (wood, "#4e3725"), "stone": (stone, "#6b655d"),
    "flag": (stone, "#4a443e"), "dirt": (dirt, "#4a3d30"), "roof": (gravel, "#55565c"),
    "alley": (stone, "#2c2c31"), "red": (carpet, "#7a2424"), "purple": (carpet, "#4f3360"),
    "marble": (checker, ("#d8d2c4", "#a89f8e")), "kitchen": (checker, ("#c9c2b2", "#4f4f4f")),
}


# ---------- props: (draw, glow-draw, rng, *args in squares) ----------
def crate(d, g, r, x, y):
    b = [P(x), P(y), P(x + .8), P(y + .8)]
    d.rectangle(b, fill="#8a6a3e", outline="#3b2a18", width=3)
    d.line(b, fill="#5e4527", width=3); d.line([b[0], b[3], b[2], b[1]], fill="#5e4527", width=3)


def barrel(d, g, r, x, y):
    cx, cy, R = P(x + .4), P(y + .4), P(.38)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill="#6e4a2a", outline="#2e1f12", width=3)
    d.ellipse([cx - R * .6, cy - R * .6, cx + R * .6, cy + R * .6], outline="#3a2a1a", width=2)


def table(d, g, r, x, y):
    cx, cy = P(x), P(y)
    for a in range(0, 360, 60):
        sx, sy = cx + P(.85) * math.cos(math.radians(a)), cy + P(.85) * math.sin(math.radians(a))
        d.rounded_rectangle([sx - 10, sy - 10, sx + 10, sy + 10], 3, fill="#4a2f1a")
    d.ellipse([cx - P(.7), cy - P(.7), cx + P(.7), cy + P(.7)], fill="#e8e1d0", outline="#8a7f6a", width=2)
    g.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(255, 214, 120, 50))
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill="#ffe9a0")


def boiler(d, g, r, x, y):
    cx, cy, R = P(x), P(y), P(1.2)
    d.line([cx, cy, cx + P(2.6), cy], fill="#4a4a4a", width=16)
    d.line([cx, cy, cx, cy - P(3)], fill="#4a4a4a", width=16)
    g.rectangle([cx - 40, cy + R - 10, cx + 40, cy + R + 50], fill=(255, 120, 40, 60))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill="#6d6f73", outline="#2b2b2b", width=6)
    d.ellipse([cx - R * .7, cy - R * .7, cx + R * .7, cy + R * .7], outline="#55575a", width=4)
    for a in range(0, 360, 30):
        px, py = cx + R * .85 * math.cos(math.radians(a)), cy + R * .85 * math.sin(math.radians(a))
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill="#2b2b2b")
    d.rectangle([cx - 25, cy + R - 14, cx + 25, cy + R + 4], fill="#ff8a30", outline="#2b2b2b", width=3)


def rack(d, g, r, x, y, w):
    d.line([P(x), P(y), P(x + w), P(y)], fill="#333", width=6)
    for i in range(int(w * 5)):
        d.rectangle([P(x + i * .2) + 1, P(y) + 3, P(x + i * .2 + .17), P(y + .5)],
                    fill=r.choice(["#8b1a1a", "#2a4a7a", "#c9a227", "#3a6a3a", "#6a2c6a", "#ddd"]))


def trunk(d, g, r, x, y):
    b = [P(x), P(y), P(x + 1), P(y + .65)]
    d.rectangle(b, fill="#5a3b22", outline="#24160c", width=3)
    for t in (.2, .8):
        d.line([P(x + t), b[1], P(x + t), b[3]], fill="#b08d3a", width=4)


def piano(d, g, r, x, y):
    pts = [(0, 0), (1.6, 0), (1.6, .5), (1.2, 1.05), (.5, 1.15), (0, 1.1)]
    d.polygon([(P(x + a), P(y + b)) for a, b in pts], fill="#111", outline="#555")
    d.rectangle([P(x), P(y), P(x + 1.6), P(y + .18)], fill="#eee", outline="#111")
    for i in range(1, 16):
        d.line([P(x + i * .1), P(y), P(x + i * .1), P(y + .18)], fill="#111")


def chandelier(d, g, r, x, y, s=1.0):
    cx, cy, R = P(x), P(y), P(s)
    g.ellipse([cx - R * 2.2, cy - R * 2.2, cx + R * 2.2, cy + R * 2.2], fill=(255, 214, 120, 45))
    g.ellipse([cx - R * 1.4, cy - R * 1.4, cx + R * 1.4, cy + R * 1.4], fill=(255, 214, 120, 40))
    for a in range(0, 360, 45):
        d.line([cx, cy, cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))], fill="#b08d3a", width=3)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline="#d4af37", width=5)
    for a in range(0, 360, 30):
        px, py = cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill="#fff2b0")
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill="#d4af37")


def tower(d, g, r, x, y, s):
    cx, cy, R = P(x), P(y), P(s)
    for a in (45, 135, 225, 315):
        lx, ly = cx + R * 1.05 * math.cos(math.radians(a)), cy + R * 1.05 * math.sin(math.radians(a))
        d.rectangle([lx - 9, ly - 9, lx + 9, ly + 9], fill="#2b2b2b")
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill="#7b5a3a", outline="#3a2a1a", width=6)
    for a in range(0, 360, 15):
        d.line([cx, cy, cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))], fill="#5e432a", width=2)
    d.ellipse([cx - R * .25, cy - R * .25, cx + R * .25, cy + R * .25], fill="#4a3424", outline="#2b1d12", width=3)
    d.ellipse([cx - R * .92, cy - R * .92, cx + R * .92, cy + R * .92], outline="#3a3a3a", width=4)


def billboard(d, g, r, x, y, w):
    b = [P(x), P(y), P(x + w), P(y + 1.3)]
    d.rectangle(b, fill="#1d2b4a", outline="#2b2b2b", width=8)
    d.text(((b[0] + b[2]) // 2, (b[1] + b[3]) // 2), "THE CLOCKWORK\nNIGHTINGALE", font=font(26),
           fill="#ffd76a", anchor="mm", align="center")
    for i in range(int(w * 3) + 1):
        bx = b[0] + i * (b[2] - b[0]) / (w * 3)
        for by in (b[1], b[3]):
            g.ellipse([bx - 10, by - 10, bx + 10, by + 10], fill=(255, 220, 120, 70))
            d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill="#fff2b0")


def chimney(d, g, r, x, y):
    b = [P(x), P(y), P(x + 1), P(y + 1)]
    d.rectangle(b, fill="#7a3b2a", outline="#2a140e", width=3)
    for i in range(1, 4):
        d.line([b[0], b[1] + i * PX // 4, b[2], b[1] + i * PX // 4], fill="#4a2418", width=2)
    d.rectangle([P(x + .3), P(y + .3), P(x + .7), P(y + .7)], fill="#111")


def vent(d, g, r, x, y):
    d.rectangle([P(x), P(y), P(x + .7), P(y + .7)], fill="#8a8d92", outline="#3a3a3a", width=3)
    for i in range(1, 5):
        d.line([P(x + .1), P(y + i * .14), P(x + .6), P(y + i * .14)], fill="#4a4a4a", width=2)


def skylight(d, g, r, x, y, w, h):
    d.rectangle([P(x), P(y), P(x + w), P(y + h)], fill="#5f8fb0", outline="#c0c0c0", width=5)
    for i in range(1, int(w)):
        d.line([P(x + i), P(y), P(x + i), P(y + h)], fill="#c0c0c0", width=3)
    d.line([P(x + .2), P(y + h - .2), P(x + .8), P(y + .2)], fill="#b8d8ee", width=4)


def stairs(d, g, r, x, y, w, h):
    n = int(h * 3)
    for i in range(n):
        d.rectangle([P(x), P(y) + i * P(h) // n, P(x + w), P(y) + (i + 1) * P(h) // n],
                    fill=shade("#7a6a55", 1.1 - i * .5 / n), outline="#2a221a", width=2)


def desk(d, g, r, x, y):
    d.rectangle([P(x), P(y), P(x + 1.6), P(y + .8)], fill="#5a3a22", outline="#24160c", width=3)
    for i in range(4):
        px, py = P(x + .15 + r.random() * 1.1), P(y + .1 + r.random() * .45)
        d.rectangle([px, py, px + 18, py + 24], fill="#efe6cf", outline="#9a8f78")
    g.ellipse([P(x + 1.4) - 40, P(y + .2) - 40, P(x + 1.4) + 40, P(y + .2) + 40], fill=(255, 214, 120, 60))
    d.ellipse([P(x + 1.4) - 5, P(y + .2) - 5, P(x + 1.4) + 5, P(y + .2) + 5], fill="#fff2b0")
    d.rounded_rectangle([P(x + .55), P(y + .95), P(x + 1.05), P(y + 1.4)], 6, fill="#4a2f1a")


def counter(d, g, r, x, y, w):
    d.rectangle([P(x), P(y), P(x + w), P(y + .7)], fill="#8c8c8c", outline="#333", width=3)
    for i in range(int(w)):
        d.ellipse([P(x + i + .3), P(y + .15), P(x + i + .7), P(y + .55)], fill=r.choice(["#c0c0c0", "#b5651d", "#ddd"]))


def stove(d, g, r, x, y):
    d.rectangle([P(x), P(y), P(x + 1), P(y + 1)], fill="#222", outline="#555", width=3)
    g.rectangle([P(x), P(y), P(x + 1), P(y + 1)], fill=(255, 120, 40, 40))
    for a, b in ((.25, .25), (.75, .25), (.25, .75), (.75, .75)):
        d.ellipse([P(x + a) - 10, P(y + b) - 10, P(x + a) + 10, P(y + b) + 10], outline="#c04a1a", width=3)


def pedestal(d, g, r, x, y):
    cx, cy = P(x), P(y)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill="#cfc7b5", outline="#6a6253", width=3)
    g.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(160, 220, 255, 50))
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=r.choice(["#3fa7d6", "#d63f6a", "#3fd68a"]))


def painting(d, g, r, x, y):
    d.rectangle([P(x), P(y), P(x + 1.2), P(y + .3)], fill=r.choice(["#3a5a7a", "#7a3a3a", "#4a6a3a"]),
                outline="#d4af37", width=4)


def rubble(d, g, r, x, y, n=10):
    for _ in range(n):
        cx, cy, s = P(x + r.uniform(0, 1.6)), P(y + r.uniform(0, 1.6)), r.randint(6, 18)
        d.polygon([(cx + s * math.cos(a) * r.uniform(.6, 1), cy + s * math.sin(a) * r.uniform(.6, 1))
                   for a in [i * math.pi / 3 for i in range(6)]], fill=shade("#7a746a", r.uniform(.7, 1.2)), outline="#2a2622")


def nest(d, g, r, x, y):
    for _ in range(25):
        cx, cy = P(x + r.uniform(0, 1.2)), P(y + r.uniform(0, 1))
        d.line([cx, cy, cx + r.randint(-20, 20), cy + r.randint(-12, 12)], fill=r.choice(["#b89a5a", "#8a6a3e", "#d8c08a"]), width=3)
    for _ in range(4):
        cx, cy = P(x + r.uniform(.2, 1)), P(y + r.uniform(.2, .8))
        d.ellipse([cx - 4, cy - 3, cx + 4, cy + 3], fill="#222")


def fire(d, g, r, x, y):
    cx, cy = P(x), P(y)
    g.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], fill=(255, 140, 50, 55))
    for a in range(0, 360, 40):
        px, py = cx + 24 * math.cos(math.radians(a)), cy + 24 * math.sin(math.radians(a))
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill="#6a6a6a", outline="#333")
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill="#ff7a1a"); d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill="#ffe08a")


def vanity(d, g, r, x, y):
    d.rectangle([P(x), P(y), P(x + 1.2), P(y + .45)], fill="#6b4423", outline="#2a1a0e", width=3)
    d.ellipse([P(x + .3), P(y) - 8, P(x + .9), P(y + .2)], fill="#a8d0e6", outline="#d4af37", width=3)
    g.ellipse([P(x + .6) - 45, P(y) - 20, P(x + .6) + 45, P(y) + 60], fill=(255, 230, 160, 45))
    d.ellipse([P(x + .45), P(y + .6), P(x + .75), P(y + .9)], fill="#7a2424")


def plant(d, g, r, x, y):
    cx, cy = P(x), P(y)
    for a in range(0, 360, 45):
        px, py = cx + 18 * math.cos(math.radians(a)), cy + 18 * math.sin(math.radians(a))
        d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=shade("#3a7a3a", r.uniform(.8, 1.2)))
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill="#5a3a22")


def railing(d, g, r, x, y, w):
    d.line([P(x), P(y), P(x + w), P(y)], fill="#2a2a2a", width=6)
    for i in range(int(w * 2) + 1):
        d.ellipse([P(x + i / 2) - 5, P(y) - 5, P(x + i / 2) + 5, P(y) + 5], fill="#555")


def bench(d, g, r, x, y, w):
    d.rectangle([P(x), P(y), P(x + w), P(y + .45)], fill="#6b4423", outline="#2a1a0e", width=3)
    for i in range(1, 3):
        d.line([P(x), P(y + i * .15), P(x + w), P(y + i * .15)], fill="#4a2f1a", width=2)


def ghostlight(d, g, r, x, y):
    cx, cy = P(x), P(y)
    g.ellipse([cx - 150, cy - 150, cx + 150, cy + 150], fill=(255, 240, 190, 45))
    g.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=(255, 240, 190, 55))
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill="#333")
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill="#fffbe0")


def sandbag(d, g, r, x, y):
    for i in range(3):
        d.ellipse([P(x + i * .25), P(y + (i % 2) * .2), P(x + i * .25 + .4), P(y + (i % 2) * .2 + .3)], fill="#a8916a", outline="#5a4a32", width=2)


def plank(d, g, r, x, y, n, vertical=False):
    for i in range(3):
        if vertical:
            d.rectangle([P(x + .2 + i * .2), P(y), P(x + .38 + i * .2), P(y + n)], fill=shade("#8a6a3e", r.uniform(.85, 1.1)), outline="#3b2a18", width=2)
        else:
            d.rectangle([P(x), P(y + .2 + i * .2), P(x + n), P(y + .38 + i * .2)], fill=shade("#8a6a3e", r.uniform(.85, 1.1)), outline="#3b2a18", width=2)


def ladder(d, g, r, x, y, n):
    d.line([P(x + .3), P(y), P(x + .3), P(y + n)], fill="#666", width=5)
    d.line([P(x + .7), P(y), P(x + .7), P(y + n)], fill="#666", width=5)
    for i in range(int(n * 4)):
        d.line([P(x + .3), P(y + i * .25), P(x + .7), P(y + i * .25)], fill="#888", width=3)


def dumpster(d, g, r, x, y):
    d.rectangle([P(x), P(y), P(x + 2), P(y + 1)], fill="#2f5d3a", outline="#14281a", width=4)
    d.line([P(x + 1), P(y), P(x + 1), P(y + 1)], fill="#14281a", width=3)


def bird(d, g, r, x, y):
    cx, cy, R = P(x), P(y), P(1.1)
    g.ellipse([cx - R * 2, cy - R * 2, cx + R * 2, cy + R * 2], fill=(255, 214, 120, 40))
    for side in (-1, 1):
        d.ellipse([cx + side * R * .6 - R * .9, cy - R * .5, cx + side * R * .6 + R * .9, cy + R * .3], fill="#8c6d2a", outline="#3a2a10", width=3)
    for a in range(0, 360, 20):
        px, py = cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))
        d.rectangle([px - 7, py - 7, px + 7, py + 7], fill="#8c6d2a")
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill="#b08d3a", outline="#3a2a10", width=4)
    d.ellipse([cx - R * .5, cy - R * .5, cx + R * .5, cy + R * .5], outline="#6a5220", width=4)
    d.ellipse([cx - 8, cy - R * .6 - 8, cx + 8, cy - R * .6 + 8], fill="#c0392b")


def shelf(d, g, r, x, y, w):
    d.rectangle([P(x), P(y), P(x + w), P(y + .4)], fill="#4a2f1a", outline="#24160c", width=3)
    xx = P(x) + 4
    while xx < P(x + w) - 8:
        bw = r.randint(5, 10)
        d.rectangle([xx, P(y) + 4, xx + bw, P(y + .4) - 4], fill=r.choice(["#7a2424", "#2a4a7a", "#3a6a3a", "#c9a227", "#5a3a6a"]))
        xx += bw + 1


def couch(d, g, r, x, y, w):
    d.rounded_rectangle([P(x), P(y), P(x + w), P(y + .9)], 12, fill="#6a2c4a", outline="#2a1020", width=3)
    for i in range(1, int(w)):
        d.line([P(x + i), P(y + .3), P(x + i), P(y + .9)], fill="#4a1c34", width=3)


def stand(d, g, r, x, y):
    d.line([P(x), P(y + .1), P(x + .5), P(y + .1)], fill="#222", width=5)
    d.rectangle([P(x + .05), P(y + .1), P(x + .45), P(y + .3)], fill="#efe6cf")


def coil(d, g, r, x, y):
    for s in (22, 15, 8):
        d.ellipse([P(x) - s, P(y) - s, P(x) + s, P(y) + s], outline="#b89a5a", width=4)


def booth(d, g, r, x, y):
    d.rectangle([P(x), P(y), P(x + 2), P(y + 1.5)], fill="#7a2424", outline="#d4af37", width=5)
    d.rectangle([P(x + .3), P(y + .2), P(x + 1.7), P(y + .6)], fill="#a8d0e6")
    d.text((P(x + 1), P(y + 1.05)), "TICKETS", font=font(16), fill="#ffd76a", anchor="mm")


def curtain(d, g, r, x, y, w, gap=0):
    a, b = P(x + (w - gap) / 2), P(x + (w + gap) / 2)
    for i in range(P(x), P(x + w), 8):
        if not a <= i < b:
            d.rectangle([i, P(y), i + 8, P(y + .6)], fill="#8b1a1a" if (i // 8) % 2 else "#6a1010")
    d.line([P(x), P(y + .6), a, P(y + .6)], fill="#d4af37", width=4)
    d.line([b, P(y + .6), P(x + w), P(y + .6)], fill="#d4af37", width=4)


def seats(d, g, r, x, y, w, h):
    mid = x + w / 2
    for row in range(int(h)):
        for col in range(int(w)):
            sx = x + col
            if abs(sx + .5 - mid) < 1.0:
                continue  # centre aisle
            d.rounded_rectangle([P(sx + .12), P(y + row + .2), P(sx + .88), P(y + row + .85)], 6, fill="#4a1010", outline="#2a0808", width=2)
            d.rectangle([P(sx + .12), P(y + row + .7), P(sx + .88), P(y + row + .85)], fill="#2a0808")


PROPS = {f.__name__: f for f in [crate, barrel, table, boiler, rack, trunk, piano, chandelier, tower, billboard,
                                  chimney, vent, skylight, stairs, desk, counter, stove, pedestal, painting, rubble,
                                  nest, fire, vanity, plant, railing, bench, ghostlight, sandbag, plank, ladder,
                                  dumpster, bird, shelf, couch, stand, coil, booth, curtain, seats]}

# ---------- the maps: (w, h, outside texture, rooms, doors, props) ----------
# rooms: (x, y, w, h, label, texture)   doors: (x, y, "h" on a horizontal wall | "v" on a vertical wall)
MAPS = {
    "The Rattlecask Cellar": (24, 18, "flag", [
        (1, 1, 7, 6, "Stairs & Prop Storage", "darkwood"),
        (9, 1, 7, 6, "Costume Room", "purple"),
        (17, 1, 6, 9, "Boiler Room", "stone"),
        (1, 8, 15, 9, "Rat Warren", "dirt"),
        (17, 11, 6, 6, "Collapsed Wall", "flag")],
        [(4, 7, "h"), (4, 8, "h"), (12, 7, "h"), (12, 8, "h"), (17, 8, "v"), (16, 13, "v"), (17, 13, "v")], [
        ("stairs", 1.2, 1.2, 2, 3), ("crate", 4.2, 1.4), ("crate", 5.1, 1.4), ("crate", 4.6, 2.3), ("crate", 6.8, 4.2),
        ("crate", 6.8, 5.1), ("barrel", 1.3, 5.3), ("barrel", 2.2, 5.6), ("barrel", 3.3, 4.6), ("rack", 9.6, 1.5, 6),
        ("rack", 9.6, 3.3, 5), ("trunk", 13.8, 5.6), ("trunk", 11.6, 5.8), ("vanity", 9.4, 4.4), ("boiler", 20, 5),
        ("barrel", 17.4, 8.6), ("barrel", 21.5, 8.6), ("nest", 3, 10.5), ("nest", 8.5, 14.5), ("nest", 13, 9.3),
        ("rubble", 1.3, 14.8, 12), ("rubble", 6, 8.3, 8), ("fire", 12, 14), ("crate", 13.6, 15.3), ("barrel", 10.3, 15.6),
        ("rubble", 17.4, 11.4, 16), ("rubble", 19.5, 13.5, 16), ("rubble", 21, 11.5, 10)]),
    "Brasswing Spire Gala": (28, 20, "flag", [
        (1, 1, 16, 12, "Glass Ballroom", "marble"),
        (18, 1, 9, 6, "Gallery", "red"),
        (18, 8, 9, 5, "Kitchen", "kitchen"),
        (1, 14, 16, 5, "Balcony", "stone"),
        (18, 14, 9, 5, "Service Stair", "darkwood")],
        [(17, 4, "v"), (18, 4, "v"), (17, 10, "v"), (18, 10, "v"), (8, 13, "h"), (8, 14, "h"), (22, 13, "h"), (22, 14, "h")], [
        ("chandelier", 9, 7, 1.3), ("table", 3.5, 3.5), ("table", 3.5, 10.5), ("table", 14.5, 3.5), ("table", 14.5, 10.5),
        ("piano", 8.2, 1.5), ("plant", 1.7, 1.7), ("plant", 16.3, 1.7), ("plant", 1.7, 12.3), ("plant", 16.3, 12.3),
        ("painting", 19, 1.15), ("painting", 22, 1.15), ("painting", 25, 1.15),
        ("pedestal", 19.8, 3.5), ("pedestal", 22.5, 3.5), ("pedestal", 25.2, 3.5), ("pedestal", 22.5, 5.6),
        ("counter", 18.4, 8.4, 8), ("stove", 19.5, 10.8), ("stove", 21.5, 10.8), ("crate", 25.5, 11.6), ("barrel", 24.4, 11.7),
        ("railing", 1, 18.85, 16), ("bench", 3, 16, 3), ("bench", 12, 16, 3), ("plant", 8, 15), ("plant", 10, 15),
        ("stairs", 18.6, 14.6, 3, 3.8), ("crate", 25.4, 14.6), ("crate", 25.4, 15.6), ("barrel", 24.2, 17.4)]),
    "The Gilded Lantern": (26, 22, "flag", [
        (6, 1, 14, 7, "Stage", "wood"),
        (6, 8, 14, 2, "Orchestra Pit", "darkwood"),
        (4, 11, 18, 10, "House Seating", "red"),
        (1, 1, 4, 9, "Dressing Rooms", "purple"),
        (21, 1, 4, 5, "Prop Loft", "darkwood"),
        (21, 6, 4, 4, "Playwright's Office", "wood")],
        [(5, 4, "v"), (6, 4, "v"), (20, 3, "v"), (21, 3, "v"), (20, 8, "v"), (21, 8, "v"), (12, 10, "h"), (12, 11, "h")], [
        ("curtain", 6, 6.9, 14, 6), ("ghostlight", 13, 4), ("sandbag", 7, 1.5), ("sandbag", 18, 1.5),
        ("crate", 7, 4.5), ("trunk", 18.4, 4.8), ("coil", 8.8, 2),
        ("stand", 7, 8.5), ("stand", 8.5, 8.5), ("stand", 10, 8.5), ("stand", 15, 8.5), ("stand", 16.5, 8.5), ("piano", 17.8, 8.1),
        ("seats", 4, 12, 18, 9),
        ("vanity", 1.3, 1.6), ("vanity", 1.3, 4.6), ("vanity", 1.3, 7.6), ("rack", 3.2, 2, 1.6),
        ("crate", 21.4, 1.4), ("crate", 23.8, 1.4), ("coil", 22.6, 4.6), ("rack", 21.4, 3.4, 3.2),
        ("shelf", 21.2, 6.15, 3.6), ("desk", 22, 7.5)]),
    "Rooftops of Broadway": (30, 16, "alley", [
        (1, 1, 9, 14, "Billboard Roof", "roof"),
        (11, 1, 9, 9, "Water Tower Roof", "roof"),
        (11, 11, 9, 4, "Fire Escape Alley", "alley"),
        (21, 1, 8, 14, "Theater Roof", "roof")],
        [], [
        ("billboard", 1.5, 1.4, 8), ("chimney", 7.5, 9), ("chimney", 2, 12.5), ("vent", 5, 12), ("skylight", 3, 6, 3, 2),
        ("tower", 15.5, 5, 2.3), ("vent", 11.6, 8.6), ("vent", 18.6, 1.6), ("ladder", 15, 9.5, 2),
        ("dumpster", 12, 12.2), ("barrel", 17, 12.5), ("barrel", 18, 13.4),
        ("skylight", 23, 4, 4, 3), ("chimney", 27, 11), ("vent", 22, 12), ("vent", 22, 9),
        ("plank", 10, 4, 1), ("plank", 20, 6, 1), ("plank", 10, 12.5, 1)]),
    "The Belvedere Theater": (30, 24, "flag", [
        (8, 1, 14, 8, "Stage", "wood"),
        (2, 1, 5, 8, "Wings (Left)", "darkwood"),
        (23, 1, 5, 8, "Wings (Right)", "darkwood"),
        (8, 9, 14, 2, "Orchestra Pit", "darkwood"),
        (5, 12, 20, 7, "House Seating", "red"),
        (5, 20, 20, 3, "Lobby", "marble"),
        (2, 10, 2, 13, "Fly Gallery (above)", "darkwood"),
        (26, 10, 3, 13, "Green Room", "purple")],
        [(7, 4, "v"), (8, 4, "v"), (22, 4, "v"), (23, 4, "v"), (14, 19, "h"), (14, 20, "h"), (25, 21, "v"), (26, 21, "v")], [
        ("curtain", 8, 7.9, 14, 8), ("ghostlight", 10, 3), ("bird", 15, 4), ("stairs", 18.5, 1.4, 2.5, 2),
        ("sandbag", 2.4, 1.4), ("coil", 3.2, 4), ("coil", 3.2, 6), ("rack", 4.2, 7.6, 2.4),
        ("crate", 23.4, 1.4), ("crate", 24.3, 1.4), ("trunk", 26.6, 7.6), ("crate", 23.4, 6.6),
        ("stand", 9, 9.5), ("stand", 10.5, 9.5), ("stand", 12, 9.5), ("stand", 17, 9.5), ("stand", 18.5, 9.5), ("piano", 19.8, 9.1),
        ("seats", 5, 12, 20, 7),
        ("chandelier", 15, 21.5, .6), ("booth", 6, 20.8), ("plant", 22.5, 21.5), ("plant", 24.3, 21.5),
        ("ladder", 2.5, 10.4, 12), ("sandbag", 2.1, 21.6),
        ("couch", 26.2, 11, 2.6), ("vanity", 26.6, 16), ("trunk", 27, 20), ("plant", 28.3, 13.5)]),
}


def draw_map(name, path):
    w, h, outside, rooms, doors, props = MAPS[name]
    r = random.Random(name)
    fn, col = TEX[outside]
    im = fn(r, w * PX, h * PX, col)
    for x, y, rw, rh, _, tex in rooms:
        fn, col = TEX[tex]
        im.alpha_composite(fn(r, rw * PX, rh * PX, col), (x * PX, y * PX))
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d, g = ImageDraw.Draw(im), ImageDraw.Draw(glow)
    for p in props:
        PROPS[p[0]](d, g, r, *p[1:])
    for x, y, rw, rh, _, _ in rooms:  # walls
        d.rectangle([x * PX, y * PX, (x + rw) * PX, (y + rh) * PX], outline="#15110e", width=12)
    for x, y, o in doors:
        box = [P(x + .15), P(y) - 9, P(x + .85), P(y) + 9] if o == "h" else [P(x) - 9, P(y + .15), P(x) + 9, P(y + .85)]
        d.rectangle(box, fill="#9a7444", outline="#2a1a0e", width=3)
    im.alpha_composite(glow)
    # grid + vignette
    over = Image.new("RGBA", im.size, (0, 0, 0, 0)); o = ImageDraw.Draw(over)
    for i in range(0, w * PX + 1, PX):
        o.line([i, 0, i, h * PX], fill=(0, 0, 0, 70), width=2)
    for j in range(0, h * PX + 1, PX):
        o.line([0, j, w * PX, j], fill=(0, 0, 0, 70), width=2)
    vig = Image.radial_gradient("L").resize(im.size).point(lambda v: int(v * .55))
    over.alpha_composite(Image.merge("RGBA", [Image.new("L", im.size, 0)] * 3 + [vig]))
    im.alpha_composite(over)
    d = ImageDraw.Draw(im)
    for x, y, rw, rh, label, _ in rooms:
        d.text((x * PX + 14, y * PX + 12), "\n".join(textwrap.wrap(label, 18)), font=font(24),
               fill="#f3ead8", stroke_width=3, stroke_fill="#111")
    d.text((w * PX - 14, h * PX - 10), name, font=font(30), fill="#ffd76a", stroke_width=3, stroke_fill="#111", anchor="rd")
    im.convert("RGB").save(path)
