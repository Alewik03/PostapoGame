"""Kafelki 32x32: opuszczony szpital, widok z gory. Zapisuje 4 PNG do Sprites/Szpital/.
Zmien kolory w PALETA i uruchom ponownie: python make_szpital.py"""
import os
import random
from PIL import Image, ImageDraw

T = 32
K = 16                                         # rozmiar jednego kafla posadzki
PALETA = {
    "kafle":   ["#8b887c", "#7b796f"],             # dwa odcienie szachownicy
    "fuga":    "#5a574f",
    "brud":    "#54493a",
    "beton":   ["#4c4a46", "#565450", "#413f3c"],
    "pasek":   "#4d6577",                          # linia prowadzaca na podlodze
    "mur":     ["#16171b", "#1b1c21"],             # wierzch sciany
    "tynk":    ["#0b0b0d", "#77746a", "#5c5a53", "#2b2b2e"],   # obrys, krawedz, krawedz, cien
    "blacha":  ["#4a5156", "#555d63", "#40464b"],
    "rant":    ["#08090a", "#8b969b", "#5f686d", "#23272a", "#33393d"],
    "krew":    ["#3a1414", "#571a1a"],
}
def rgb(h, a=255): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)
P = {k: [rgb(c) for c in v] if isinstance(v, list) else rgb(v) for k, v in PALETA.items()}
def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (a[3],)
def shade(c, f): return tuple(min(255, round(v * f)) for v in c[:3]) + (c[3],)
def empty(w=T, h=T): return Image.new("RGBA", (w, h), (0, 0, 0, 0))

def clump(r, w, h, n, start=None, margin=0):
    """zwarta, nieregularna plama n pikseli"""
    pts = {start or (r.randrange(margin, w - margin), r.randrange(margin, h - margin))}
    while len(pts) < n:
        x, y = r.choice(sorted(pts)); nb = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (x + dx, y + dy)
                if q not in pts and margin <= q[0] < w - margin and margin <= q[1] < h - margin:
                    nb.append((sum((q[0]+a, q[1]+b) in pts for a, b in [(1,0),(-1,0),(0,1),(0,-1)]), r.random(), q))
        if nb: pts.add(max(nb)[2] if r.random() < .55 else r.choice(nb)[2])
    return pts

# ---------------------------------------------------------------- podloga
def floor(seed, dirt=1, missing=(), crack=()):
    r = random.Random(seed); im = Image.new("RGBA", (T, T)); px = im.load()
    for y in range(T):
        for x in range(T):
            c = P["kafle"][(x // K + y // K) % 2]
            if x % K == K - 1 or y % K == K - 1: c = P["fuga"]
            elif x % K == 0 or y % K == 0: c = shade(c, 1.06)
            elif r.random() < .05: c = shade(c, .96)
            px[x, y] = c
    for _ in range(dirt):
        for p in clump(r, T, T, r.randrange(25, 80)): px[p] = mix(px[p], P["brud"], .17)
    for _ in range(6 + dirt * 5):
        p = r.randrange(T), r.randrange(T); px[p] = mix(px[p], P["brud"], .4)
    for _ in range(1 + dirt):                    # wyszczerbione rogi kafli
        x, y = r.randrange(2) * K, r.randrange(2) * K
        for q in [(0, 0), (1, 0), (0, 1)]: px[x + q[0], y + q[1]] = P["fuga"]
    for tx, ty in missing:                       # odpadniety kafel -> widac beton
        ox, oy = tx * K, ty * K
        for y in range(K - 1):
            for x in range(K - 1):
                px[ox + x, oy + y] = P["beton"][2 if x == 0 or y == 0 else r.choice([0, 0, 0, 0, 1, 2])]
        n, left = r.randrange(4, 7), r.random() < .5   # resztka kafla w dolnym rogu
        for y in range(n):
            for x in range(y + 1):
                px[ox + (x if left else K - 2 - x), oy + K - 1 - n + y] = P["kafle"][(tx + ty) % 2]
        for _ in range(3):
            x, y = ox + r.randrange(3, 11), oy + r.randrange(3, 8)
            px[x, y] = P["kafle"][0]; px[x + 1, y] = P["kafle"][1]
    for line in crack:
        for (a, b), (c, d) in zip(line, line[1:]):
            n = max(abs(c - a), abs(d - b))
            for i in range(n + 1):
                x, y = a + (c - a) * i // n, b + (d - b) * i // n
                px[x, y] = shade(P["fuga"], .7)
                if x < T - 1 and px[x + 1, y] != shade(P["fuga"], .7): px[x + 1, y] = shade(P["kafle"][0], 1.08)
    return im

def concrete():
    r = random.Random(3); im = Image.new("RGBA", (T, T), P["beton"][0]); px = im.load()
    for _ in range(110): px[r.randrange(T), r.randrange(T)] = P["beton"][r.choice([1, 2])]
    return im

def stripe(sides, seed, wear):
    r = random.Random(seed); im = floor(seed, 1); px = im.load(); a, b = 13, 18
    for y in range(T):
        for x in range(T):
            mx, my = a <= x <= b, a <= y <= b
            inside = (mx and my) or (mx and y < a and "n" in sides) or (mx and y > b and "s" in sides) or \
                (my and x < a and "w" in sides) or (my and x > b and "e" in sides)
            if inside and r.random() > wear * .2: px[x, y] = mix(px[x, y], P["pasek"], .72)
    clean = floor(seed, 1).load()
    for _ in range(int(wear * 9)):               # placki zdartej farby
        for p in clump(r, T, T, 16): px[p] = clean[p]
    return im

CRACK = [[(5, 0), (7, 5), (11, 9), (13, 14), (18, 17), (21, 23), (25, 26), (27, 31)], [(13, 14), (9, 18), (8, 23)], [(18, 17), (24, 14), (28, 15)]]
floors = [floor(1, 0), floor(2, 1), floor(9, 2), floor(4, 4), floor(5, 1, crack=CRACK),
          floor(6, 1, [(1, 0)]), floor(7, 2, [(0, 0), (0, 1), (1, 1)]), concrete(),
          stripe("ns", 11, .4), stripe("ew", 12, .4), stripe("se", 13, .4), stripe("sw", 14, .4),
          stripe("ne", 15, .4), stripe("nw", 16, .4), stripe("ns", 17, 1.5), stripe("ew", 18, 1.5)]

# ---------------------------------------------------------------- autotile 47
N, NE, E, SE, S, SW, W_, NW = (1 << i for i in range(8))
def valid(m):
    return all(not m & c or (m & a and m & b) for c, a, b in [(NE, N, E), (SE, S, E), (SW, S, W_), (NW, N, W_)])
MASKS = [m for m in range(256) if valid(m)]

def dist(m, x, y):
    """odleglosc piksela od najblizszej otwartej krawedzi/rogu"""
    d = [99]
    if not m & N: d.append(y)
    if not m & S: d.append(T - 1 - y)
    if not m & W_: d.append(x)
    if not m & E: d.append(T - 1 - x)
    if not m & NE: d.append(max(T - 1 - x, y))
    if not m & SE: d.append(max(T - 1 - x, T - 1 - y))
    if not m & SW: d.append(max(x, T - 1 - y))
    if not m & NW: d.append(max(x, y))
    return min(d)

WALL_EDGE = [0, 1, 1, 1, 2, 3, 3]                # kolor z palety "tynk" wg odleglosci od krawedzi
VENT_EDGE = [0, 1, 2, 2, 3, 3, 4]                # to samo dla "rant"

def wall(m):
    r = random.Random(m); im = Image.new("RGBA", (T, T)); px = im.load()
    for y in range(T):
        for x in range(T):
            d = dist(m, x, y)
            if d < len(WALL_EDGE):
                c = P["tynk"][WALL_EDGE[d]]
                if 1 <= d <= 3 and r.random() < .06: c = P["tynk"][2]
            else: c = P["mur"][1 if r.random() < .05 else 0]
            px[x, y] = c
    for _ in range(3):                           # obity tynk
        for p in clump(r, T, T, 9):
            if 1 <= dist(m, *p) <= 4: px[p] = P["tynk"][3]
    return im

def vent(m, seed=None, kind=None):
    r = random.Random(1000 + m if seed is None else seed)
    im = Image.new("RGBA", (T, T), P["blacha"][0]); px = im.load()
    along_x = bool(m & (E | W_)) and not m & (N | S)
    for _ in range(26):                          # rysy wzdluz kanalu
        x, y, c = r.randrange(T), r.randrange(T), P["blacha"][r.choice([1, 2])]
        for i in range(r.randrange(3, 9)):
            q = (x + i, y) if along_x else (x, y + i)
            if q[0] < T and q[1] < T: px[q] = c
    dark, lite = P["rant"][3], P["blacha"][1]
    if m & N:                                    # laczenie blach co kafelek
        for x in range(T): px[x, 0] = dark; px[x, 1] = lite
        for x in range(9, 25, 4): px[x, 3] = P["rant"][2]; px[x, 4] = dark
    if m & W_:
        for y in range(T): px[0, y] = dark; px[1, y] = lite
        for y in range(9, 25, 4): px[3, y] = P["rant"][2]; px[4, y] = dark
    if kind == "kurz":
        for _ in range(3):
            for p in clump(r, T, T, 70, margin=6): px[p] = mix(px[p], rgb("#7d7564"), .28)
    if kind == "krew":
        for p in clump(r, T, T, 95, (13, 15), 7): px[p] = P["krew"][1]
        for i in range(17, T):                   # smuga
            for o in range(12, 20):
                if r.random() < .75 - (i - 17) * .03: px[(i, o) if along_x else (o, i)] = P["krew"][r.random() < .4]
    if kind == "krata":
        for a in range(8, 24):
            for b in range(9, 23):
                px[(a, b) if along_x else (b, a)] = P["rant"][2] if a in (8, 23) or b in (9, 22) else P["rant"][0] if a % 3 else P["rant"][4]
    for y in range(T):
        for x in range(T):
            d = dist(m, x, y)
            if d < len(VENT_EDGE): px[x, y] = P["rant"][VENT_EDGE[d]]
    return im

walls = [wall(m) for m in MASKS]
vents = [vent(m) for m in MASKS] + [empty()]
vents += [vent(N | S, 1, "kurz"), vent(N | S, 2, "krew"), vent(N | S, 3, "krata"),
          vent(E | W_, 4, "kurz"), vent(E | W_, 5, "krew"), vent(E | W_, 6, "krata")]

# ---------------------------------------------------------------- dekoracje (przezroczyste)
def shadow(kind):
    im = empty(); px = im.load()
    for y in range(T):
        for x in range(T):
            k = {"n": y, "w": x, "nw": min(x, y), "rog": max(x, y)}[kind]
            if k < 10: px[x, y] = (0, 0, 0, 115 - k * 11)
    return im

def rubble(w, h, n, seed):
    r = random.Random(seed); im = empty(w, h); px = im.load()
    cols = [rgb("#8f8b80"), rgb("#6f6c64"), P["beton"][1], P["kafle"][0]]
    for _ in range(n):
        s = r.choice([1, 2, 2, 3, 3, 4, 6]); c = r.choice(cols)
        cx = int(min(max(r.gauss(w / 2, w / 6), 2), w - s - 3)); cy = int(min(max(r.gauss(h / 2, h / 6), 2), h - s - 3))
        for x in range(s):
            for y in range(s):
                if s > 3 and (x, y) in ((0, 0), (s - 1, 0), (0, s - 1)): continue
                px[cx + x, cy + y] = shade(c, 1.14) if y == 0 else shade(c, .85) if y == s - 1 and s > 2 else c
            px[cx + x, cy + s] = (20, 18, 16, 170)
    return im

def papers(seed, spots):
    r = random.Random(seed); im = empty(); w, l = rgb("#aaa694"), rgb("#75726a")
    for x, y, ang in spots:
        p = Image.new("RGBA", (10, 13), shade(w, r.uniform(.85, 1.05))); d = ImageDraw.Draw(p)
        for i in range(2, 11, 2): d.line([2, i, r.randrange(4, 8), i], fill=l)
        p = p.rotate(ang, expand=True, resample=Image.NEAREST)
        dark = Image.new("RGBA", p.size, (15, 14, 12, 150)); im.paste(dark, (x + 1, y + 1), p); im.paste(p, (x, y), p)
    return im

def scatter(seed, n, cols, length=1):
    r = random.Random(seed); im = empty(); px = im.load()
    for _ in range(n):
        x, y = int(min(max(r.gauss(16, 6), 1), 29)), int(min(max(r.gauss(16, 6), 1), 29)); c = r.choice(cols)
        for i in range(r.randrange(1, length + 1)): px[x + (i + 1) // 2, y + i // 2] = c
    return im

def syringe():
    im = empty(); d = ImageDraw.Draw(im); g = rgb("#98a3a3")
    d.line([8, 23, 18, 13], fill=(15, 14, 12, 120)); d.line([10, 21, 18, 13], fill=g, width=3)
    d.line([11, 20, 15, 16], fill=P["krew"][1]); d.line([19, 12, 25, 6], fill=rgb("#c3c9c9"))
    d.line([7, 24, 9, 22], fill=g); d.line([5, 22, 9, 26], fill=g)
    return im

def pills():
    r = random.Random(3); im = empty(); px = im.load()
    for _ in range(9):
        x, y = r.randrange(5, 25), r.randrange(5, 25); a, b = rgb("#b9b4a4"), r.choice([rgb("#8c3b33"), rgb("#b9b4a4")])
        for i in range(4): px[x + i, y] = a if i < 2 else b; px[x + i, y + 1] = shade(a if i < 2 else b, .8)
    return im

def stain(size, seed, color, n, alpha, drops=0):
    r = random.Random(seed); im = empty(size, size); px = im.load()
    pts = clump(r, size, size, n, (size // 2, size // 2), 2)
    for x, y in pts:
        edge = sum((x + a, y + b) in pts for a, b in [(1,0),(-1,0),(0,1),(0,-1)]) < 4
        px[x, y] = color[:3] + (alpha + (30 if edge else r.choice([0, 0, 0, -10])),)
    for _ in range(drops):
        x, y = r.randrange(2, size - 3), r.randrange(2, size - 3)
        for q in [(0, 0), (1, 0), (0, 1)]: px[x + q[0], y + q[1]] = color[:3] + (alpha,)
    return im

def blood(size, n, drag=False):
    r = random.Random(8); im = empty(size, size); px = im.load(); c = (size // 4 if drag else size // 2, size // 2)
    pts = clump(r, size // 2 if drag else size, size, n, c, 2)
    for x, y in pts:
        inner = all((x + a, y + b) in pts for a, b in [(1,0),(-1,0),(0,1),(0,-1)])
        px[x, y] = P["krew"][1] if inner else P["krew"][0]
    if drag:                                     # smuga po ciagnieciu
        for i in range(size // 4, size - 2):
            for o in range(13):
                if r.random() < (.95 - (i - 16) * .019) * (.45 if o % 4 == 3 else 1):
                    px[i, size // 2 - 4 - i // 6 + o] = P["krew"][r.random() < .5]
    for _ in range(9): x, y = r.randrange(2, size - 3), r.randrange(2, size - 3); px[x, y] = px[x + 1, y] = P["krew"][0]
    return im

mould, soot = rgb("#3f3a26"), rgb("#1c1a18")
glass = [rgb("#a8bcc0", 220), rgb("#7f979c", 220), rgb("#d0dcdc", 230)]
small = [shadow("n"), shadow("w"), shadow("nw"), shadow("rog"),
         rubble(T, T, 14, 2), rubble(T, T, 20, 9), papers(1, [(4, 5, 12), (15, 13, -28)]), papers(4, [(3, 14, 70), (14, 4, -8), (17, 17, 35)]),
         scatter(5, 34, glass, 4), scatter(7, 12, P["krew"], 3), blood(T, 130), syringe(),
         pills(), stain(T, 3, mould, 260, 80, 3), stain(T, 4, soot, 300, 75, 4), stain(T, 12, mould, 130, 95, 2)]
large = [stain(64, 3, mould, 1300, 85, 14), stain(64, 4, soot, 1500, 75, 18), blood(64, 420, True), rubble(64, 64, 70, 6)]

# ---------------------------------------------------------------- zapis
os.makedirs("Sprites/Szpital", exist_ok=True)
def sheet(tiles, rows, name, extra=()):
    im = empty(8 * T, rows * T)
    for i, t in enumerate(tiles): im.paste(t, (i % 8 * T, i // 8 * T))
    for i, t in enumerate(extra): im.paste(t, (i * 2 * T, 2 * T))
    im.save(f"Sprites/Szpital/{name}.png"); return im

sheets = [sheet(floors, 2, "podloga"), sheet(walls, 6, "sciany"), sheet(vents, 7, "wentylacja"), sheet(small, 4, "dekoracje", large)]
