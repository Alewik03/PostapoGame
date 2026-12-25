"""Generuje tileset.png (128x64, kafelki 16x16) i podglad.png.
Zmien kolory w PALETA i uruchom ponownie: python make_tiles.py"""
import random
from PIL import Image, ImageDraw

T = 16
PALETA = {
    # podloga: od najciemniejszego (fuga) do najjasniejszego
    "podloga": ["#313a2a", "#3a4430", "#404b35", "#47533b", "#515e44"],
    # sciana: fuga, cien cegly, cegla, cegla jasna, krawedz
    "sciana": ["#271a19", "#3a2624", "#4a302d", "#573a35", "#7a564b"],
    "obrys": "#120d0d",
    "rdza": ["#4a3a28", "#5d452b"],
    "krew": ["#3d1717", "#571b1b"],
    "metal": ["#1a1f1e", "#39423f", "#56625d", "#74817a"],
    "pustka": ["#0c0c0b", "#111110"],
}

def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)

P = {k: [rgb(c) for c in v] if isinstance(v, list) else rgb(v) for k, v in PALETA.items()}
F, W, M = P["podloga"], P["sciana"], P["metal"]

def floor(seed, noise=9):
    r = random.Random(seed)
    im = Image.new("RGBA", (T, T), F[2]); px = im.load()
    for _ in range(noise):                       # drobne plamki 1-2 px
        x, y, c = r.randrange(15), r.randrange(15), r.choice([F[1], F[3]])
        px[x, y] = c
        if r.random() < .5 and x < 14: px[x + 1, y] = c
    for i in range(15):                          # swiatlo z gory/lewej
        if r.random() < .8: px[i, 0] = F[3]
        if r.random() < .8: px[0, i] = F[3]
    for i in range(T):                           # fuga na dole i z prawej
        px[i, 15] = F[0]; px[15, i] = F[0]
    return im

def floor_crack():
    im = floor(4); px = im.load()
    for x, y in [(3,0),(3,1),(4,2),(4,3),(5,4),(6,5),(6,6),(7,7),(9,8),(8,8),(10,9),(10,10),(11,11),(5,7),(4,8),(3,9),(11,7),(12,6)]:
        px[x, y] = F[0]
        if px[x + 1, y] != F[0]: px[x + 1, y] = F[3]
    return im

def stain(im, seed, cols, circles, drops=()):
    """circles: (x, y, promien) - suma kol z lekko poszarpanym brzegiem"""
    r = random.Random(seed); px = im.load()
    pts = set()
    for y in range(1, 15):
        for x in range(1, 15):
            if any((x - a) ** 2 + (y - b) ** 2 <= (c + r.uniform(-.4, .4)) ** 2 for a, b, c in circles):
                pts.add((x, y))
    for x, y in pts:
        inner = all((x + a, y + b) in pts for a, b in [(1,0),(-1,0),(0,1),(0,-1)])
        px[x, y] = cols[1] if inner else cols[0]
    for p in drops: px[p] = cols[0]
    return im

def floor_worn():
    im = floor(3, 26); px = im.load()
    for x, y in [(14,14),(13,14),(14,13),(12,14),(14,12),(13,13)]: px[x, y] = F[1]
    return im

def grate(hatch=False):
    im = floor(6); d = ImageDraw.Draw(im)
    a, b = (1, 13) if hatch else (3, 11)
    d.rectangle([a, a, b, b], fill=M[0], outline=M[1])
    d.line([a, a, b, a], fill=M[2]); d.line([a, a, a, b], fill=M[2])
    for y in range(a + 2, b - 1, 2): d.line([a + 2, y, b - 2, y], fill=M[2] if hatch else M[1])
    if hatch:
        for p in [(a, a), (b, a), (a, b), (b, b)]: d.point(p, fill=M[3])
    return im

def wall(mask, seed=0):
    """mask: sasiednia sciana  1=gora 2=prawo 4=dol 8=lewo"""
    r = random.Random(seed)
    im = Image.new("RGBA", (T, T), W[0]); d = ImageDraw.Draw(im); px = im.load()
    for row in range(4):                         # cegly 8x4, co drugi rzad przesuniety
        for k in range(-1, 2):
            x0, y0 = k * 8 + (4 if row % 2 else 0), row * 4
            c = W[2] if (row * 2 + k) % 3 else W[3]
            d.rectangle([x0, y0, x0 + 6, y0 + 2], fill=c)
            d.line([x0, y0 + 2, x0 + 6, y0 + 2], fill=W[1])
    n, e, s, w = [not mask & b for b in (1, 2, 4, 8)]
    if s: d.line([0, 12, 15, 12], fill=W[0])
    if e: d.line([12, 0, 12, 15], fill=W[0])
    if s: d.line([0, 14, 15, 14], fill=W[1]); d.line([0, 13, 15, 13], fill=W[2])
    if e: d.line([14, 0, 14, 15], fill=W[1]); d.line([13, 0, 13, 15], fill=W[2])
    if n: d.line([0, 1, 13 if e else 15, 1], fill=W[4]); d.line([0, 2, 13 if e else 15, 2], fill=W[3])
    if w: d.line([1, 1 if n else 0, 1, 13 if s else 15], fill=W[4]); d.line([2, 2 if n else 0, 2, 13 if s else 15], fill=W[3])
    o = P["obrys"]
    if n: d.line([0, 0, 15, 0], fill=o)
    if s: d.line([0, 15, 15, 15], fill=o)
    if w: d.line([0, 0, 0, 15], fill=o)
    if e: d.line([15, 0, 15, 15], fill=o)
    return im

def wall_cracked():
    im = wall(15); px = im.load()
    for x, y in [(9,1),(8,2),(8,3),(7,4),(7,5),(6,6),(7,7),(8,8),(8,9),(9,10),(5,6),(4,7),(10,11)]: px[x, y] = P["obrys"]
    return im

def wall_missing():
    im = wall(15); d = ImageDraw.Draw(im)
    d.rectangle([4, 4, 10, 6], fill=P["obrys"]); d.line([4, 7, 10, 7], fill=W[3])
    d.point([(5, 6), (9, 5)], fill=W[1])
    return im

def void():
    r = random.Random(1); im = Image.new("RGBA", (T, T), P["pustka"][0]); px = im.load()
    for _ in range(10): px[r.randrange(T), r.randrange(T)] = P["pustka"][1]
    return im

def shadow(top, left, corner=False):
    im = Image.new("RGBA", (T, T), (0, 0, 0, 0)); px = im.load()
    for y in range(T):
        for x in range(T):
            k = min(y if top else 99, x if left else 99)
            if corner: k = max(x, y)
            if k < 5: px[x, y] = (0, 0, 0, [120, 100, 75, 50, 25][k])
    return im

tiles = {
    (0,0): floor(1), (1,0): floor(2), (2,0): floor_worn(), (3,0): floor_crack(),
    (4,0): stain(floor(5), 8, P["rdza"], [(6, 7, 3.6), (9, 9, 2.6)], [(11, 4), (3, 12)]), (5,0): stain(floor(7), 11, P["krew"], [(6, 9, 3.8), (9, 7, 2.4)], [(12, 4), (13, 3), (12, 9), (3, 4), (10, 12), (11, 5)]),
    (6,0): grate(), (7,0): grate(True),
    (0,3): void(), (1,3): wall_cracked(), (2,3): wall_missing(),
    (4,3): shadow(1, 0), (5,3): shadow(0, 1), (6,3): shadow(1, 1), (7,3): shadow(0, 0, True),
}
for m in range(16): tiles[(m % 8, 1 + m // 8)] = wall(m)

sheet = Image.new("RGBA", (8 * T, 4 * T), (0, 0, 0, 0))
for (x, y), im in tiles.items(): sheet.paste(im, (x * T, y * T))
sheet.save("tileset.png")

# ---------- podglad: korytarz jak na zrzucie ----------
MAP = [
    "  ##......##    ",
    "###........#####",
    "..##......##....",
    "..#........#....",
    "..##......##....",
    "...........#....",
    "..##......##....",
    "..#.............",
    "####......######",
    "   #......#     ",
]
def at(x, y):
    return MAP[y][x] if 0 <= y < len(MAP) and 0 <= x < len(MAP[0]) else None
def solid(x, y): return at(x, y) in ("#", None)
special = {(5,2): (3,0), (7,4): (5,0), (4,7): (4,0), (8,6): (6,0), (13,6): (7,0), (0,3): (2,0), (6,9): (2,0), (14,3): (3,0)}
r = random.Random(5)
H, Wd = len(MAP), len(MAP[0])
pv = Image.new("RGBA", (Wd * T, H * T))
for y in range(H):
    for x in range(Wd):
        c = at(x, y); pos = (x * T, y * T)
        if c == " ": pv.paste(tiles[(0,3)], pos); continue
        if c == "#":
            m = sum(b for b, (dx, dy) in zip((1,2,4,8), ((0,-1),(1,0),(0,1),(-1,0))) if solid(x+dx, y+dy))
            pv.paste(tiles[(m % 8, 1 + m // 8)], pos); continue
        t = special.get((x, y)) or r.choice([(0,0)] * 5 + [(1,0)] * 4 + [(2,0)])
        im = tiles[t].copy()
        up, lf = at(x, y-1) == "#", at(x-1, y) == "#"
        s = (6,3) if up and lf else (4,3) if up else (5,3) if lf else (7,3) if at(x-1, y-1) == "#" else None
        if s: im = Image.alpha_composite(im, tiles[s])
        pv.paste(im, pos)
pv.resize((pv.width * 5, pv.height * 5), Image.NEAREST).save("podglad.png")
sheet_big = Image.new("RGBA", sheet.size, rgb("#8a8a8a")); sheet_big.alpha_composite(sheet)
sheet_big.resize((1024, 512), Image.NEAREST).save("tileset_x8.png")
