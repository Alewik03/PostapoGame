"""Meble i sprzet szpitalny z gory, siatka 32x32. Uzycie: python make_meble.py Sprites/Szpital
Zapisuje wyposazenie_0/90/180/270.png (te same meble w 4 obrotach). Z dopiskiem --podglad takze arkusz z podpisami."""
import math, random, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
def C(h, a=255): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)
def sh(c, f): return tuple(min(255, max(0, round(v * f))) for v in c[:3]) + (c[3],)
def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (a[3],)

BIEL, METAL, CIEMNY, GUMA = C("#a3a398"), C("#737b7d"), C("#3d4447"), C("#1d1f21")
TURKUS, BORDO, POSCIEL, MATERAC = C("#2c565f"), C("#43150f"), C("#a09d8d"), C("#857d60")
DREWNO, RDZA, KREW, KREW2 = C("#5d4633"), C("#6a4327"), C("#571a1a"), C("#3a1414")
SZKLO, EKRAN, ZIELEN, ZOLTY = C("#7f9da3"), C("#0f1a18"), C("#4fae6a"), C("#b39a3c")

class Item:
    def __init__(s, w, h, seed=1):
        s.w, s.h, s.r = w * 32, h * 32, random.Random(seed)
        s.im = Image.new("RGBA", (s.w, s.h), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.under = None
    def px(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.im.putpixel((int(x), int(y)), c)
    def get(s, x, y): return s.im.getpixel((x, y))
    def box(s, x0, y0, x1, y1, c, cut=1, flat=False):
        """bryla: ciemny obrys, swiatlo z gory/lewej, cien z dolu/prawej"""
        o = sh(c, .42); d = s.d
        d.rectangle([x0, y0, x1, y1], fill=c, outline=o)
        if not flat and x1 - x0 > 3 and y1 - y0 > 3:
            d.line([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=sh(c, .74)); d.line([x1 - 1, y0 + 1, x1 - 1, y1 - 1], fill=sh(c, .82))
            d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=sh(c, 1.22)); d.line([x0 + 1, y0 + 1, x0 + 1, y1 - 2], fill=sh(c, 1.12))
        for i in range(cut):                     # sciete rogi
            for j in range(cut - i):
                for x, y in ((x0 + i, y0 + j), (x1 - i, y0 + j), (x0 + i, y1 - j), (x1 - i, y1 - j)): s.px(x, y, (0, 0, 0, 0))
        if cut > 1:
            for i in range(cut):
                j = cut - i - 1 + 1
                for x, y in ((x0 + i, y0 + j), (x1 - i, y0 + j), (x0 + i, y1 - j), (x1 - i, y1 - j)):
                    if y0 <= y <= y1: s.px(x, y, o)
    def disc(s, cx, cy, r, c, flat=False):
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for x in range(int(cx - r) - 1, int(cx + r) + 2):
                q = math.hypot(x - cx, y - cy)
                if q <= r + .3:
                    k = sh(c, .42) if q > r - .8 else c
                    if not flat and q <= r - .8:
                        t = ((x - cx) + (y - cy)) / max(r, 1); k = sh(c, 1.18 if t < -.7 else .8 if t > .8 else 1)
                    s.px(x, y, k)
    def line(s, pts, c, w=1): s.d.line([tuple(p) for p in pts], fill=c, width=w)
    def rect(s, x0, y0, x1, y1, c): s.d.rectangle([x0, y0, x1, y1], fill=c)
    def cable(s, pts, c=GUMA):
        """gladka krzywa przez punkty (Catmull-Rom)"""
        p = [pts[0]] + pts + [pts[-1]]
        for a, b, e, f in zip(p, p[1:], p[2:], p[3:]):
            for i in range(41):
                t = i / 40
                q = [.5 * (2 * b[k] + (e[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * e[k] - f[k]) * t * t + (3 * b[k] - a[k] - 3 * e[k] + f[k]) * t ** 3) for k in (0, 1)]
                s.px(round(q[0]), round(q[1]), c)
    def blob(s, cx, cy, n, c, t=1.0, edge=None, only=True):
        pts = {(cx, cy)}
        while len(pts) < n:
            x, y = s.r.choice(sorted(pts)); a, b = s.r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)]); q = (x + a, y + b)
            if sum((q[0] + i, q[1] + j) in pts for i, j in [(1, 0), (-1, 0), (0, 1), (0, -1)]) >= (2 if len(pts) > 6 and s.r.random() < .6 else 1): pts.add(q)
        for x, y in pts:
            if not (0 <= x < s.w and 0 <= y < s.h): continue
            o = s.get(x, y)
            if only and o[3] < 255: continue
            rim = edge and any((x + i, y + j) not in pts for i, j in [(1, 0), (-1, 0), (0, 1), (0, -1)])
            s.px(x, y, mix(o, edge if rim else c, t) if o[3] else c)
    def blood(s, x, y, n):
        s.blob(x, y, n, KREW, .9, KREW2)
        for _ in range(n // 14):
            a, b = x + s.r.randrange(-9, 10), y + s.r.randrange(-9, 10)
            if 0 <= a < s.w and 0 <= b < s.h and s.get(a, b)[3] == 255: s.px(a, b, KREW2)
    def grime(s, n=3, size=26, c=C("#3b3325"), t=.25):
        full = [(x, y) for x in range(s.w) for y in range(s.h) if s.get(x, y)[3] == 255]
        for _ in range(n): s.blob(*s.r.choice(full), size, c, t)
        for _ in range(n * 4):
            x, y = s.r.choice(full); s.px(x, y, mix(s.get(x, y), c, .45))
    def rust(s, n=3, size=7): s.grime(n, size, RDZA, .6)
    def rot(s, deg):
        k = 5; b = s.im.resize((s.w * k, s.h * k), Image.NEAREST).rotate(deg, Image.NEAREST).resize((s.w, s.h), Image.NEAREST)
        s.im = b; s.d = ImageDraw.Draw(s.im); return s
    def paste(s, o, x, y): s.im.alpha_composite(o.im, (x, y)); return s
    def done(s, off=2, a=95):
        """rzuca cien na podloge"""
        m = s.im.getchannel("A").point(lambda v: a if v > 128 else 0); base = Image.new("RGBA", s.im.size, (0, 0, 0, 0))
        base.paste(Image.new("RGBA", s.im.size, (8, 8, 10, 255)), (off, off), None); al = Image.new("L", s.im.size, 0)
        al.paste(m, (off, off)); base.putalpha(al); base.alpha_composite(s.im); return base

# ================================================================= LOZKA 1x2
def bed(seed, frame=BIEL):
    i = Item(1, 2, seed)
    for x in (4, 26):
        for y in (3, 58): i.rect(x, y, x + 1, y + 3, GUMA)
    i.box(4, 5, 27, 58, sh(frame, .62)); i.box(3, 2, 28, 5, frame); i.box(3, 57, 28, 60, frame)
    return i
def mattress(i, c=MATERAC): i.box(6, 7, 25, 56, c, 2)
def pillow(i, x=9, y=9, c=C("#aeab9b")):
    i.box(x, y, x + 13, y + 8, c, 2); i.line([(x + 4, y + 4), (x + 8, y + 5)], sh(c, .84)); i.px(x + 3, y + 5, sh(c, .84))
def blanket(i, y0=25, c=TURKUS, y1=57):
    i.box(5, y0, 26, y1, c); i.rect(6, y0 + 1, 25, y0 + 4, POSCIEL); i.line([(6, y0 + 5), (25, y0 + 5)], sh(POSCIEL, .6))
    for a, b, e, f in [(9, 12, 12, 20), (20, 14, 17, 26), (12, 24, 9, 29), (22, 9, 21, 13)]:
        i.line([(a, y0 + b), (e, min(y0 + f, y1 - 2))], sh(c, .78)); i.line([(a + 1, y0 + b), (e + 1, min(y0 + f, y1 - 2))], sh(c, 1.15))
def bed_made(): i = bed(1); mattress(i, POSCIEL); pillow(i); blanket(i); i.grime(4); i.rust(2); return i
def bed_blood(): i = bed(2); mattress(i, POSCIEL); pillow(i); blanket(i, 33); i.grime(3); i.blood(15, 25, 120); i.blood(19, 40, 45); return i
def bed_bare():
    i = bed(3); mattress(i)
    for x in range(9, 25, 4): i.line([(x, 9), (x, 54)], sh(MATERAC, .87))
    for y in (20, 32, 44):
        for x in (11, 20): i.px(x, y, sh(MATERAC, .55))
    i.blob(14, 38, 130, C("#4d3f24"), .45, C("#3f331d")); i.blob(19, 17, 45, C("#4d3f24"), .35, C("#3f331d")); i.grime(4); i.rust(3); return i
def bed_messy():
    i = bed(4); mattress(i, POSCIEL); pillow(i, 11, 8)
    p = [(5, 34), (12, 28), (17, 33), (26, 30), (29, 41), (27, 52), (30, 58), (17, 56), (8, 58), (4, 47)]
    i.d.polygon(p, fill=TURKUS, outline=sh(TURKUS, .42))
    for a in [[(9, 36), (15, 41), (13, 50)], [(20, 35), (18, 43), (24, 50)], [(8, 48), (12, 53)]]:
        i.line(a, sh(TURKUS, .72)); i.line([(x + 1, y) for x, y in a], sh(TURKUS, 1.25))
    i.line([(8, 21), (13, 25), (22, 22)], sh(POSCIEL, .78)); i.grime(4); return i
def bed_frame():
    i = Item(1, 2, 5); f = METAL
    for y in range(8, 56, 5): i.line([(6, y), (25, y)], sh(f, .55))
    for x in range(8, 25, 4): i.line([(x, 6), (x, 57)], sh(f, .7))
    for x in (4, 25): i.box(x, 4, x + 2, 59, f, 0, True); i.line([(x + 1, 5), (x + 1, 58)], sh(f, 1.2))
    i.box(3, 2, 28, 5, f); i.box(3, 57, 28, 60, f); i.line([(15, 30), (18, 39), (13, 46)], sh(f, .5)); i.rust(9, 12); return i
def bed_straps():
    i = bed(6, METAL); mattress(i, sh(MATERAC, .9)); pillow(i, 9, 9, C("#8f8a76")); i.blob(15, 13, 30, KREW2, .7)
    for y in (24, 36, 49):
        i.rect(4, y, 27, y + 2, C("#4b3423")); i.line([(4, y), (27, y)], C("#6b4c33")); i.line([(4, y + 3), (27, y + 3)], sh(MATERAC, .55))
        i.box(18, y - 1, 21, y + 3, C("#8d8f8a"), 0, True)
    i.blood(10, 31, 45); i.grime(5); i.rust(3); return i
def gurney_base(seed):
    i = Item(1, 2, seed)
    for x in (5, 27):
        for y in (7, 54): i.disc(x, y, 1.6, GUMA, True)
    for x in (7, 24): i.line([(x, 3), (x, 60)], METAL); i.line([(x + 1, 3), (x + 1, 60)], sh(METAL, .55))
    for y in (3, 60): i.line([(7, y), (25, y)], METAL)
    i.box(9, 6, 23, 57, C("#2c3236"), 2); return i
def gurney():
    i = gurney_base(7); i.line([(10, 22), (22, 22)], C("#1b1f22")); i.line([(10, 23), (22, 23)], C("#454d52"))
    for y in (31, 45): i.rect(8, y, 24, y + 1, C("#8a7a35"))
    i.box(11, 8, 21, 14, POSCIEL, 2); i.grime(3); return i
def gurney_body():
    i = gurney_base(8); c = C("#aaa798"); p = [(12, 4), (20, 4), (25, 13), (26, 26), (25, 44), (24, 60), (8, 60), (7, 44), (6, 26), (7, 13)]
    i.d.polygon(p, fill=sh(c, .84), outline=sh(c, .4)); l = sh(c, 1.12)
    i.d.ellipse([12, 6, 19, 14], fill=l); i.d.rounded_rectangle([9, 17, 22, 36], 3, fill=c); i.rect(10, 18, 20, 20, l); i.rect(10, 36, 14, 53, c); i.rect(17, 36, 21, 53, c)
    i.line([(15, 37), (15, 54)], sh(c, .66)); i.line([(11, 15), (20, 15)], sh(c, .66)); i.rect(10, 54, 14, 57, l); i.rect(17, 54, 21, 57, l)
    i.line([(8, 22), (8, 40)], sh(c, .66)); i.line([(23, 22), (24, 40)], sh(c, .66)); i.blood(16, 24, 65); i.blood(15, 10, 18); return i
def op_table():
    i = Item(1, 2, 9); i.box(10, 26, 21, 46, CIEMNY); k = C("#2b3a3d")
    i.box(1, 19, 9, 23, k); i.box(22, 19, 30, 23, k); i.box(10, 3, 21, 12, k, 2); i.box(8, 13, 23, 34, k); i.box(8, 35, 15, 59, k); i.box(16, 35, 23, 59, k)
    for y in (16, 27): i.rect(7, y, 24, y + 1, METAL)
    i.blood(14, 26, 60); i.blood(19, 47, 20); i.grime(2); return i
def couch():
    i = Item(1, 2, 10); i.box(5, 4, 26, 59, CIEMNY); i.box(6, 5, 25, 18, TURKUS, 2); i.box(6, 19, 25, 58, TURKUS)
    i.rect(10, 6, 21, 49, C("#a7a596")); i.line([(10, 6), (10, 49)], C("#c0beb0")); i.line([(21, 6), (21, 49)], C("#7e7c70"))
    for x in range(10, 22): i.px(x, 50 + (x * 7 % 3), C("#a7a596")); i.px(x, 50, C("#a7a596"))
    i.blob(23, 54, 14, C("#9b8a58"), 1); i.grime(4); return i

# ================================================================= KRZESLA
def seat(i, x, y, c, w=20):
    """krzeslo oparciem do gory"""
    i.box(x, y, x + w - 1, y + 6, sh(c, 1.18), 1); i.box(x, y + 6, x + w - 1, y + 22, c, 1); i.line([(x + 1, y + 7), (x + w - 2, y + 7)], sh(c, .68))
def arms(i, x, y, w=20):
    for a in (x - 3, x + w - 1): i.box(a, y + 4, a + 3, y + 19, BORDO, 0)
def chair(seed, kind=""):
    i = Item(1, 1, seed); i.rect(5, 27, 6, 28, GUMA); i.rect(24, 27, 25, 28, GUMA); seat(i, 6, 4, TURKUS); arms(i, 6, 4)
    if kind == "torn": i.blob(17, 17, 30, C("#8b8468"), 1, C("#5b5642")); i.line([(9, 13), (12, 18)], sh(TURKUS, .5)); i.line([(10, 13), (13, 18)], C("#8b8468"))
    if kind == "blood": i.blood(14, 16, 60)
    i.grime(3, 16); return i
def chair_plastic(seed, c, broken=False):
    i = Item(1, 1, seed)
    for x, y in ((6, 6), (24, 6), (6, 26), (24, 26)): i.rect(x, y, x + 1, y + 1, METAL)
    i.box(7, 4, 24, 9, sh(c, 1.15), 2); i.box(6, 9, 25, 26, c, 2); i.d.ellipse([10, 13, 21, 22], fill=sh(c, .86)); i.line([(8, 10), (23, 10)], sh(c, .65)); i.rect(12, 6, 19, 6, sh(c, .5))
    if broken:
        i.line([(25, 18), (20, 17), (17, 20), (13, 19)], sh(c, .35)); i.d.polygon([(26, 19), (21, 21), (21, 27), (26, 27)], fill=(0, 0, 0, 0)); i.line([(21, 21), (21, 26)], sh(c, .42))
    i.grime(3, 16); return i
def chair_fallen():
    i = Item(1, 1, 14)
    for a in ([(9, 10), (4, 4)], [(22, 10), (27, 4)], [(9, 24), (4, 29)], [(22, 24), (27, 29)]): i.line(a, METAL, 2)
    i.box(8, 8, 23, 23, sh(TURKUS, .62)); i.rect(11, 11, 20, 20, C("#4c3a2a")); i.line([(11, 11), (20, 20)], C("#35281c")); i.line([(20, 11), (11, 20)], C("#35281c")); i.box(8, 23, 23, 27, TURKUS); i.rust(3); return i.rot(-24)
def stool():
    i = Item(1, 1, 15)
    for k in range(5): a = k * 1.2566 - 1.57; i.line([(16, 16), (16 + 11 * math.cos(a), 16 + 11 * math.sin(a))], METAL, 2); i.disc(16 + 11 * math.cos(a), 16 + 11 * math.sin(a), 1.4, GUMA, True)
    i.disc(16, 16, 7.5, C("#2f3538")); i.line([(13, 14), (18, 18)], C("#8b8468")); i.grime(1, 10); return i
def bench(n, seed, missing=(), torn=(), blood=()):
    i = Item(n, 1, seed); w = n * 32; i.box(2, 14, w - 4, 18, METAL, 0)
    for x in (4, w - 9): i.box(x, 6, x + 3, 28, CIEMNY, 0)
    for k in range(n):
        x = 5 + k * 32 + (k == 0) - (k == n - 1)
        if k in missing: i.rect(x + 7, 13, x + 13, 19, sh(METAL, .5)); i.px(x + 8, 14, RDZA); i.px(x + 12, 18, RDZA); continue
        seat(i, x, 3, TURKUS, 21)
        if k in torn: i.blob(x + 9, 17, 34, C("#8b8468"), 1, C("#5b5642"))
        if k in blood: i.blood(x + 11, 15, 60)
    for k in range(n + 1):
        x = min(max(k * 32 - 2, 1), w - 5); i.box(x, 7, x + 3, 21, BORDO, 0)
    i.grime(2 * n, 16); i.rust(2); return i
def wheelchair(seed, c=C("#23292c")):
    i = Item(1, 1, seed)
    i.box(3, 6, 5, 24, GUMA, 0, True); i.box(26, 6, 28, 24, GUMA, 0, True); i.line([(4, 8), (4, 22)], METAL); i.line([(27, 8), (27, 22)], METAL)
    i.box(7, 9, 24, 23, c); i.box(7, 5, 24, 9, sh(c, 1.35)); i.line([(8, 2), (8, 6)], GUMA, 2); i.line([(23, 2), (23, 6)], GUMA, 2)
    for x in (6, 25): i.line([(x, 8), (x, 21)], sh(METAL, 1.1))
    for x in (9, 18): i.line([(x + 2, 24), (x + 2, 26)], METAL); i.box(x, 26, x + 5, 29, CIEMNY, 0)
    i.grime(2, 14); i.rust(2, 5); return i

# ================================================================= SPRZET 1x1
def star(i, cx, cy, r=9):
    for k in range(5):
        a = k * 1.2566 - 1.57; x, y = cx + r * math.cos(a), cy + r * math.sin(a); i.line([(cx, cy), (x, y)], METAL, 2); i.disc(x, y, 1.4, GUMA, True)
def bag(i, x, y, c=C("#8fa7a2")): i.box(x, y, x + 6, y + 9, c); i.rect(x + 2, y + 5, x + 4, y + 7, sh(c, .72)); i.rect(x + 2, y + 2, x + 4, y + 3, C("#b9beb4"))
def iv_stand(): i = Item(1, 1, 20); star(i, 16, 19); i.line([(8, 10), (23, 10)], sh(METAL, 1.3)); i.line([(16, 10), (16, 19)], sh(METAL, 1.3), 2); bag(i, 4, 7); bag(i, 21, 7, C("#6e2723")); i.cable([(7, 17), (5, 22), (9, 27), (14, 28)], C("#a9b3ae")); return i
def iv_fallen(): i = Item(1, 1, 21); star(i, 9, 22, 7); i.line([(9, 22), (27, 5)], sh(METAL, 1.3), 2); i.line([(24, 3), (29, 8)], METAL); bag(i, 21, 11); i.blob(18, 25, 26, C("#6f8480", 200), .6, None, False); i.cable([(24, 20), (22, 25), (17, 27)], C("#a9b3ae")); return i
def cart(i, c=BIEL):
    for x in (6, 24):
        for y in (8, 27): i.disc(x, y, 1.6, GUMA, True)
    i.box(5, 7, 26, 28, c)
def ekg(i, x0, x1, y, c=ZIELEN):
    p = [(x0, y), (x0 + 3, y), (x0 + 5, y - 3), (x0 + 7, y + 2), (x0 + 8, y), (x1, y)]; i.line(p, c)
def monitor(): i = Item(1, 1, 22); cart(i); i.box(6, 4, 25, 16, CIEMNY); i.rect(8, 6, 21, 13, EKRAN); ekg(i, 8, 21, 10); i.px(23, 7, C("#a33a32")); i.px(23, 9, ZIELEN); i.px(23, 11, ZOLTY); i.rect(9, 20, 20, 24, sh(BIEL, .85)); i.cable([(24, 16), (29, 20), (25, 26), (28, 30)]); i.grime(2, 16); return i
def monitor_dead():
    i = Item(1, 1, 23); cart(i); i.box(6, 4, 25, 16, CIEMNY); i.rect(8, 6, 21, 13, EKRAN)
    for a in ([(14, 9), (9, 6)], [(14, 9), (20, 7)], [(14, 9), (12, 13)], [(14, 9), (18, 13)]): i.line(a, SZKLO)
    i.cable([(8, 16), (4, 22), (8, 29)]); i.blood(18, 22, 30); i.grime(3, 18); return i
def defib(): i = Item(1, 1, 24); cart(i, C("#7c3a2f")); i.box(8, 9, 23, 20, BIEL); i.rect(10, 11, 16, 15, EKRAN); ekg(i, 10, 16, 13); i.rect(18, 11, 19, 12, ZIELEN); i.rect(21, 11, 21, 12, C("#a33a32")); i.box(8, 22, 13, 26, CIEMNY, 0); i.box(17, 22, 22, 26, CIEMNY, 0); i.cable([(11, 22), (15, 19), (19, 22)]); i.grime(2, 14); return i
def oxygen():
    i = Item(1, 1, 25); i.box(4, 9, 27, 27, sh(METAL, .7))
    for x, c in ((10, C("#4d6a72")), (21, C("#9a9b90"))): i.disc(x, 17, 5.6, c); i.disc(x, 17, 2.2, C("#8d7a3a")); i.line([(x, 17), (x + 3, 12)], C("#8d7a3a"))
    i.line([(5, 6), (26, 6)], METAL, 2); i.line([(6, 6), (6, 9)], METAL); i.line([(25, 6), (25, 9)], METAL); i.rust(3); return i
def tray(blood=False):
    i = Item(1, 1, 26 + blood); cart(i, METAL); i.box(7, 9, 24, 26, C("#8d9594")); l = C("#c5cbc8")
    i.line([(10, 12), (10, 20)], l); i.line([(9, 21), (9, 23)], sh(l, .6)); i.line([(13, 12), (13, 22)], l); i.line([(12, 20), (14, 22)], l); i.line([(16, 12), (18, 21)], l); i.line([(18, 12), (16, 21)], l); i.disc(21, 21, 2, sh(l, .75), True); i.rect(20, 12, 22, 16, POSCIEL)
    if blood: i.blood(14, 17, 48)
    i.grime(2, 10); return i
def ventilator(): i = Item(1, 1, 28); cart(i, C("#8f9a98")); i.box(7, 6, 24, 15, CIEMNY); i.rect(9, 8, 17, 12, EKRAN); i.line([(9, 11), (12, 9), (14, 11), (17, 9)], C("#5c9ab0")); [i.disc(x, 19, 1.7, CIEMNY, True) for x in (10, 16, 22)]; i.cable([(10, 25), (3, 27), (4, 20), (2, 14)], SZKLO); i.cable([(12, 25), (6, 30), (3, 29)], SZKLO); i.grime(3, 14); return i
def usg(): i = Item(1, 1, 29); cart(i, C("#989a90")); i.box(8, 3, 23, 13, CIEMNY); i.rect(10, 5, 21, 11, EKRAN); i.d.polygon([(15, 5), (16, 5), (20, 11), (11, 11)], fill=C("#59666a")); i.px(15, 9, EKRAN); i.px(14, 8, C("#8b989c")); i.box(7, 16, 24, 23, C("#6a7072"), 0); [i.px(x, y, C("#a9aea9")) for x in range(9, 19, 2) for y in (18, 20)]; i.disc(21, 19, 1.5, TURKUS, True); i.box(25, 15, 28, 20, CIEMNY, 0); i.cable([(27, 20), (30, 25), (26, 30)]); i.grime(2, 14); return i
def bin_(c, spilled=False):
    i = Item(1, 1, 31 + spilled)
    if spilled:
        i.box(3, 8, 17, 24, c, 2); i.d.ellipse([14, 8, 20, 24], fill=C("#1a1512"), outline=sh(c, .42))
        for x, y, k in ((22, 12, POSCIEL), (25, 17, C("#93372f")), (21, 20, SZKLO), (27, 23, POSCIEL), (23, 25, ZOLTY)): i.rect(x, y, x + 2, y + 1 + (x % 2), k)
        i.rect(8, 14, 10, 17, GUMA); return i.rot(-8)
    i.box(7, 6, 24, 25, c, 3); i.box(9, 8, 22, 23, sh(c, 1.1), 3); biohaz(i, 15, 15); i.grime(2, 14); return i
def biohaz(i, x, y):
    for a, b in ((0, -3), (-1, -3), (1, -3), (-3, 2), (-3, 1), (-2, 3), (3, 2), (3, 1), (2, 3), (0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, -2), (2, -2), (-1, 2), (1, 2)): i.px(x + a, y + b, GUMA)
def sink(): i = Item(1, 1, 33); i.box(4, 3, 27, 24, BIEL, 2); i.box(7, 8, 24, 22, sh(BIEL, .72), 3); i.disc(15, 16, 1.5, GUMA, True); i.box(14, 4, 17, 11, METAL, 0); i.px(10, 5, C("#a33a32")); i.px(21, 5, C("#4a7f96")); i.blob(17, 18, 22, RDZA, .45); i.grime(3, 12); return i
def toilet(broken=False):
    i = Item(1, 1, 34 + broken); i.box(8, 2, 23, 9, BIEL); i.rect(14, 4, 17, 5, METAL); i.box(9, 9, 22, 28, BIEL, 4); i.d.ellipse([12, 13, 19, 25], fill=C("#45412f"), outline=sh(BIEL, .55)); i.d.ellipse([13, 17, 18, 23], fill=C("#2b2a1f"))
    if broken: i.d.polygon([(23, 18), (17, 22), (19, 29), (24, 29)], fill=(0, 0, 0, 0)); i.line([(17, 22), (21, 19)], sh(BIEL, .4)); [i.rect(x, y, x + 2, y + 1, BIEL) for x, y in ((22, 25), (26, 22), (25, 28), (19, 29))]; i.line([(9, 4), (14, 8)], sh(BIEL, .4))
    i.grime(4, 14); return i
def files(opened=False):
    i = Item(1, 1, 36 + opened); c = C("#5f6a62"); i.box(5, 2, 26, 17 if opened else 24, c); i.line([(6, 13), (25, 13)], sh(c, .8))
    if opened:
        i.box(6, 17, 25, 29, sh(c, .8)); i.rect(8, 19, 23, 27, C("#2a2d2a"))
        for y in (20, 22, 24, 26): i.line([(9, y), (22 - y % 4, y)], C("#a39f8a"))
    else: i.rect(12, 20, 19, 21, sh(c, 1.5)); i.box(8, 4, 17, 11, C("#a39f8a"), 0); i.line([(10, 7), (15, 7)], C("#75726a"))
    i.rust(3); i.grime(2, 14); return i
def boxes():
    i = Item(1, 1, 38); c = C("#7a6245"); i.box(3, 10, 18, 27, c, 0); i.rect(10, 11, 11, 26, sh(c, 1.25)); i.box(17, 4, 29, 16, sh(c, .88), 0); i.line([(18, 10), (28, 10)], sh(c, 1.15)); i.rect(5, 20, 8, 20, KREW); i.rect(6, 19, 7, 21, KREW); i.box(20, 18, 28, 26, sh(c, 1.08), 0); i.grime(4, 14); return i
def films():
    i = Item(1, 1, 39)
    for x, y, a in ((3, 4, 14), (14, 13, -20)):
        f = Item(1, 1, 1); f.box(6, 4, 19, 21, C("#141b22"), 0, True); ribs(f, 7, 6, 11, 13); f.rot(a); i.im.alpha_composite(f.im.crop((0, 0, 32 - x + 2, 32 - y + 2)), (x - 2 if x > 2 else 0, y - 2))
    i.d = ImageDraw.Draw(i.im); return i
def ribs(i, x, y, w, h):
    c, m = C("#8fa9b5"), x + w // 2
    i.line([(m, y), (m, y + h)], C("#b5c9d0"))
    for k in range(1, h - 2, 3): i.line([(m - 1, y + k), (x + 1, y + k + 1), (x, y + k + 2)], sh(c, .8)); i.line([(m + 1, y + k), (x + w - 1, y + k + 1), (x + w, y + k + 2)], sh(c, .8))

# ================================================================= WIEKSZE MEBLE
def screen(torn=False):
    i = Item(2, 1, 40 + torn); p = [(2, 18), (21, 11), (42, 19), (61, 12)]; c = C("#7d8f88")
    for k, (a, b) in enumerate(zip(p, p[1:])):
        f = c if k % 2 else sh(c, .86)
        i.d.polygon([a, b, (b[0], b[1] + 7), (a[0], a[1] + 7)], fill=f, outline=sh(c, .42)); i.line([(a[0] + 1, a[1] + 1), (b[0] - 1, b[1] + 1)], sh(f, 1.3))
        for t in (.25, .5, .75): x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; i.line([(x, y + 2), (x, y + 6)], sh(f, .75))
        if torn and k == 1: i.d.polygon([(29, 16), (36, 18), (34, 26), (27, 22)], fill=(0, 0, 0, 0)); i.line([(29, 16), (27, 22)], sh(c, .42))
    for x, y in p: i.rect(x - 1, y - 1, x + 1, y + 8, METAL); i.px(x, y + 9, GUMA)
    if torn: i.blood(52, 18, 45)
    i.grime(4, 20); return i
def medcab(broken=False):
    i = Item(2, 1, 42 + broken); i.box(2, 2, 61, 25, BIEL)
    for x in (4, 33):
        i.rect(x, 5, x + 26, 22, C("#26302f")); i.line([(x, 13), (x + 26, 13)], sh(BIEL, .7))
        for k in range(8):
            if i.r.random() < (.45 if broken else .85): q = x + 2 + k * 3; o = i.r.choice([C("#8c4a36"), C("#7d8f88"), POSCIEL, C("#4f6e7a"), ZOLTY]); i.rect(q, 8, q + 1, 12, o); i.px(q, 8, sh(o, 1.3))
            if i.r.random() < (.35 if broken else .8): q = x + 2 + k * 3; o = i.r.choice([C("#8c4a36"), SZKLO, POSCIEL, C("#4f6e7a")]); i.rect(q, 17, q + 1, 21, o)
        if not broken or x == 4: i.line([(x + 18, 5), (x + 8, 21)], C("#7f9da3", 255)); i.line([(x + 21, 5), (x + 11, 21)], C("#5c7378"))
    if broken: i.d.polygon([(34, 6), (40, 5), (37, 11)], fill=SZKLO); i.d.polygon([(58, 22), (52, 22), (58, 16)], fill=SZKLO); [i.rect(x, y, x + 1, y, C("#c0d0d2")) for x, y in ((38, 28), (44, 27), (49, 29), (55, 28), (41, 30))]
    i.rect(30, 12, 32, 14, C("#a33a32")); i.grime(4, 20); return i
def desk(kind):
    i = Item(2, 1, 44 + kind); i.box(2, 5, 61, 28, DREWNO)
    for y in (11, 17, 23): i.line([(4, y), (24 + y, y)], sh(DREWNO, .87))
    if kind == 0:
        i.box(20, 3, 41, 13, C("#8b887a")); i.rect(23, 6, 38, 11, EKRAN); i.line([(25, 7), (29, 10)], SZKLO); i.box(20, 17, 39, 23, C("#8b887a"), 0); [i.px(x, y, C("#565349")) for x in range(22, 38, 2) for y in (19, 21)]; i.box(43, 18, 46, 22, C("#8b887a"), 0); i.cable([(44, 18), (45, 14), (41, 11)]); i.box(6, 9, 14, 20, POSCIEL, 0); [i.line([(8, y), (12, y)], C("#75726a")) for y in (12, 14, 16)]; i.disc(54, 13, 3, C("#7c3a2f")); i.disc(54, 13, 1.3, C("#1d120c"), True)
    else:
        for x, y, a in ((5, 7, 0), (15, 11, 0), (27, 8, 0), (46, 14, 0)): i.box(x, y, x + 9, y + 12, i.r.choice([POSCIEL, sh(POSCIEL, .9), C("#8f8157")]), 0); [i.line([(x + 2, y + k), (x + 7 - k % 3, y + k)], C("#75726a")) for k in (3, 5, 7)]
        i.d.ellipse([38, 6, 45, 12], fill=C("#35503f"), outline=GUMA); i.line([(45, 9), (52, 7)], CIEMNY, 2); i.blood(33, 20, 34)
    i.grime(4, 22); return i
def shelf(empty=False):
    i = Item(2, 1, 46 + empty); i.box(2, 3, 61, 22, sh(METAL, .8)); i.rect(4, 5, 59, 20, C("#22262a")); x = 5
    while x < 57:
        w = i.r.choice([2, 3, 3, 4])
        if i.r.random() < (.35 if empty else .92): c = i.r.choice([C("#6e3b30"), C("#3f5a61"), C("#7d7449"), C("#5d5a50"), C("#454c3c")]); h = i.r.choice([0, 1, 2]); i.box(x, 6 + h, x + w, 19, c, 0, True); i.rect(x + 1, 10 + h, x + w - 1, 12 + h, POSCIEL)
        x += w + 1
    if empty: i.box(20, 24, 31, 28, C("#6e3b30"), 0); i.box(36, 23, 40, 30, C("#3f5a61"), 0)
    i.rust(3); i.grime(3, 16); return i
def lab():
    i = Item(3, 1, 48); i.box(2, 4, 93, 28, C("#7b827f")); i.rect(4, 6, 91, 8, C("#666d6b"))
    i.box(8, 14, 20, 26, CIEMNY, 0); i.box(11, 7, 17, 20, C("#9b9c92")); i.disc(14, 10, 2.2, GUMA, True); i.disc(14, 22, 2, C("#aeb9b7"), True)
    i.box(28, 11, 45, 19, C("#8a6a45"), 0)
    for k, c in enumerate([C("#7a2f2a"), C("#4f8a5c"), C("#7a2f2a"), C("#5b7f8c"), C("#a08a3b")]): i.disc(31 + k * 3, 15, 1.3, c, True)
    i.disc(54, 14, 4.6, SZKLO); i.disc(54, 14, 2.2, C("#4f8a5c"), True); i.disc(63, 21, 3.4, SZKLO); i.d.polygon([(69, 24), (75, 24), (73, 14), (71, 14)], fill=SZKLO, outline=sh(SZKLO, .5)); i.rect(71, 20, 73, 23, C("#7a2f2a"))
    i.box(79, 10, 90, 24, sh(BIEL, .75), 2); i.disc(84, 17, 1.4, GUMA, True); i.box(83, 5, 86, 12, METAL, 0); i.blob(38, 24, 26, C("#4f6b3f"), .7); i.grime(5, 24); return i
def cant_table(dirty=False):
    i = Item(2, 2, 50 + dirty); i.disc(31.5, 31.5, 25, C("#827c6c")); i.disc(31.5, 31.5, 22.5, C("#8d8776"), True)
    for y in range(16, 50, 7): i.line([(18, y), (44, y + 1)], C("#837d6d"))
    i.box(18, 24, 34, 36, C("#5b4a3a")); i.disc(26, 30, 4, BIEL); i.disc(26, 30, 2, C("#5a4c2c"), True); i.disc(43, 24, 2.6, SZKLO); i.line([(37, 34), (42, 40)], C("#b3b8b4")); i.blob(38, 45, 40, C("#54452b"), .5); i.grime(5, 30); return i
def or_lamp():
    i = Item(2, 2, 52); i.line([(8, 8), (30, 14)], METAL, 3); i.line([(30, 14), (36, 34)], METAL, 3); i.disc(8, 8, 5, CIEMNY); i.disc(30, 14, 3, CIEMNY); i.disc(38, 38, 20, sh(BIEL, .9)); i.disc(38, 38, 16, sh(BIEL, .7), True)
    for k in range(7):
        a = k * 1.047; x, y = (38, 38) if k == 6 else (38 + 10.5 * math.cos(a), 38 + 10.5 * math.sin(a)); i.disc(x, y, 4.2, C("#2a2f30") if k in (1, 4) else C("#b9bda9")); i.px(x - 1, y - 1, C("#e2e4d2") if k not in (1, 4) else SZKLO)
    i.grime(4, 24); return i

# ================================================================= RTG
def rad(i, cx, cy, r=6):
    i.disc(cx, cy, r, ZOLTY, True)
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            q, a = math.hypot(x, y), (math.degrees(math.atan2(-y, x)) - 60) % 120
            if q < 1.2 or (2 < q <= r - 1 and a < 60 and True): i.px(cx + x, cy + y, GUMA)
def rtg():
    i = Item(3, 3, 60)
    i.box(26, 60, 70, 90, CIEMNY); i.box(4, 56, 91, 84, BIEL, 2); i.box(8, 60, 87, 80, C("#2d3639"), 1); i.line([(9, 70), (86, 70)], C("#3d484c"))     # stol
    i.box(9, 63, 20, 77, TURKUS, 2); i.box(4, 84, 91, 87, METAL, 0)
    for x in range(12, 88, 15): i.rect(x, 85, x + 4, 86, CIEMNY)
    for y in (6, 20): i.box(0, y, 95, y + 4, METAL, 0); i.line([(1, y + 1), (94, y + 1)], sh(METAL, 1.3))        # szyny sufitowe
    for x in (6, 88): i.box(x - 3, 4, x + 3, 26, CIEMNY, 0)
    x0, y0, x1, y1 = 38, 60, 60, 80                                                                               # pole swiatla
    for y in range(y0 + 1, y1): [i.px(x, y, mix(i.get(x, y), C("#d9cf8a"), .32)) for x in range(x0, x1 + 1)]
    i.line([(49, y0 + 1), (49, y1 - 1)], C("#a89f63")); i.line([(x0, 70), (x1, 70)], C("#a89f63"))
    i.box(36, 3, 62, 28, sh(BIEL, .92), 2); i.box(43, 8, 55, 24, METAL); i.box(45, 24, 53, 40, sh(METAL, 1.15), 0); [i.line([(46, y), (52, y)], sh(METAL, .7)) for y in (28, 32, 36)]   # kolumna
    i.box(28, 38, 70, 55, BIEL, 3); i.box(24, 42, 30, 51, CIEMNY); i.box(68, 42, 74, 51, CIEMNY); i.box(42, 48, 56, 61, C("#3a4144")); i.rect(45, 57, 53, 59, C("#cfc78d"))   # lampa
    rad(i, 36, 46, 4); i.rect(58, 43, 65, 47, EKRAN); i.px(60, 45, ZIELEN); i.px(63, 45, C("#a33a32"))
    i.cable([(72, 46), (83, 40), (78, 30), (88, 25)]); i.cable([(73, 49), (87, 45), (84, 32), (90, 25)]); i.grime(9, 40); i.rust(5, 10); i.blood(72, 73, 60); return i
def tomograf():
    i = Item(3, 4, 68); w = C("#a7a79c")
    i.box(33, 88, 62, 124, CIEMNY); i.box(3, 6, 92, 56, w, 6); i.box(8, 11, 87, 34, sh(w, 1.05), 3); i.line([(8, 38), (87, 38)], sh(w, .75))
    i.d.ellipse([22, 34, 73, 70], fill=sh(w, .8), outline=sh(w, .42)); i.d.ellipse([27, 39, 68, 67], fill=C("#101416"), outline=C("#3a4346"))                                                        # tunel
    i.d.rectangle([20, 57, 76, 72], fill=(0, 0, 0, 0)); i.box(3, 50, 92, 56, sh(w, .78), 0); i.rect(28, 48, 67, 55, C("#101416")); i.line([(27, 47), (27, 56), (68, 56), (68, 47)], sh(w, .42))
    i.box(34, 46, 61, 121, BIEL, 2); i.box(37, 49, 58, 118, C("#2f4a50"), 1); i.box(40, 51, 55, 62, sh(TURKUS, 1.2), 2)
    for y in (76, 96): i.rect(35, y, 60, y + 2, C("#4b3423")); i.rect(45, y - 1, 49, y + 3, METAL)
    for y in range(47, 53): [i.px(x, y, mix(i.get(x, y), C("#08090a"), .6)) for x in range(34, 62)]
    for x in (11, 74): i.box(x, 42, x + 10, 48, EKRAN, 0); i.px(x + 2, 44, ZIELEN); i.px(x + 4, 44, ZOLTY); i.px(x + 6, 44, C("#a33a32")); i.line([(x + 2, 46), (x + 7, 46)], SZKLO)
    i.box(56, 13, 82, 30, C("#1d2224"), 1)                                                                                                     # wyrwany panel
    for y, c in ((16, C("#8c3b33")), (19, C("#4f6e7a")), (22, ZOLTY), (25, C("#4f8a5c"))): i.cable([(58, y), (64, y + 2), (71, y - 1), (80, y + 2)], c)
    i.box(66, 17, 74, 25, C("#6b5a3a"), 0); rad(i, 21, 22, 6); [i.line([(32, y), (50, y)], sh(w, .7)) for y in range(16, 30, 3)]; i.grime(10, 46); i.rust(4, 9); i.blood(48, 84, 70); return i
def carm():
    i = Item(2, 2, 62)
    for x, y in ((5, 14), (5, 48), (26, 12), (26, 50)): i.disc(x, y, 2.4, GUMA, True)
    i.box(3, 16, 27, 46, BIEL, 2); i.box(6, 19, 18, 30, CIEMNY); i.rect(8, 21, 16, 28, EKRAN); ribs(i, 9, 21, 6, 7); [i.rect(x, y, x + 1, y + 1, k) for x, y, k in ((7, 34, ZIELEN), (11, 34, ZOLTY), (15, 34, C("#a33a32")))]; i.line([(6, 41), (22, 41)], sh(BIEL, .7))
    i.box(24, 26, 44, 36, METAL); i.d.arc([24, 5, 62, 57], -110, 110, fill=sh(BIEL, .42), width=7); i.d.arc([25, 6, 61, 56], -110, 110, fill=sh(BIEL, 1.05), width=5)
    i.box(30, 3, 46, 16, C("#8b8d84"), 3); i.disc(38, 9.5, 4, C("#2d3639")); i.box(31, 48, 45, 60, CIEMNY, 2); i.rect(35, 51, 41, 53, ZOLTY); i.cable([(20, 46), (24, 55), (31, 56)]); i.grime(5, 26); i.rust(2); return i
def bucky():
    i = Item(2, 1, 63); i.box(4, 2, 59, 6, METAL, 0); i.box(26, 2, 37, 12, CIEMNY); i.box(14, 8, 49, 18, BIEL, 1); i.box(17, 12, 46, 19, C("#2d3639"), 0); i.line([(31, 13), (31, 18)], C("#a89f63")); i.line([(19, 15), (44, 15)], C("#a89f63"))
    for x in (9, 51): i.box(x, 9, x + 3, 20, CIEMNY, 0)
    i.rect(23, 26, 28, 29, ZOLTY); i.rect(35, 26, 40, 29, ZOLTY); i.grime(3, 18); return i
def console():
    i = Item(2, 1, 64); i.box(2, 4, 61, 28, C("#6f7678")); i.box(5, 2, 28, 14, CIEMNY); i.rect(7, 4, 26, 12, C("#141d24")); ribs(i, 10, 4, 12, 8); i.box(31, 2, 47, 14, CIEMNY); i.rect(33, 4, 45, 12, EKRAN); i.line([(34, 6), (41, 6)], ZIELEN); i.line([(34, 8), (43, 8)], sh(ZIELEN, .7)); i.line([(34, 10), (38, 10)], ZIELEN)
    i.box(6, 18, 27, 25, C("#4c5355"), 0); [i.px(x, y, C("#a9aea9")) for x in range(8, 26, 2) for y in (20, 22)]
    for k, c in enumerate([ZIELEN, ZOLTY, C("#a33a32"), POSCIEL]): i.box(31 + k * 4, 18, 33 + k * 4, 21, c, 0, True)
    i.disc(35, 25, 1.7, GUMA, True); i.disc(42, 25, 1.7, GUMA, True); rad(i, 54, 10, 4); i.disc(54, 21, 3.3, C("#8c2f28")); i.grime(4, 20); return i
def lightbox(broken=False):
    i = Item(2, 1, 65 + broken); i.box(2, 4, 61, 26, METAL); g = C("#2a3336") if broken else C("#b4c6c4")
    for x in (4, 33): i.rect(x, 6, x + 26, 24, g)
    for x in ((8,) if broken else (8, 37)): i.box(x, 6, x + 18, 24, C("#141b22"), 0, True); ribs(i, x + 3, 8, 12, 14)
    if broken: [i.line(a, SZKLO) for a in ([(46, 14), (35, 7)], [(46, 14), (57, 9)], [(46, 14), (40, 24)], [(46, 14), (56, 23)])]
    else: [i.line([(x, 7), (x, 23)], C("#dbe6e2")) for x in (5, 58)]
    i.grime(3, 16); return i

SHEET = [
 ("ŁÓŻKA I NOSZE", [("pościelone", bed_made), ("krew", bed_blood), ("goły materac", bed_bare), ("rozgrzebane", bed_messy), ("sama rama", bed_frame), ("z pasami", bed_straps), ("nosze", gurney), ("zwłoki", gurney_body), ("stół oper.", op_table), ("kozetka", couch)]),
 ("KRZESŁA I POCZEKALNIA", [("krzesło", lambda: chair(11)), ("podarte", lambda: chair(12, "torn")), ("krew", lambda: chair(13, "blood")), ("wywrócone", chair_fallen), ("plastik", lambda: chair_plastic(16, C("#8d8a7c"))), ("pęknięte", lambda: chair_plastic(17, C("#8a6a3a"), True)), ("taboret", stool), ("wózek", lambda: wheelchair(18)), ("wózek 2", lambda: wheelchair(19, C("#4a2420")).rot(32) or 0)]),
 ("", [("ławka 3", lambda: bench(3, 71)), ("ławka 3: brak siedzenia, podarta", lambda: bench(3, 72, (1,), (2,))), ("ławka 3: krew", lambda: bench(3, 73, (), (0,), (1,))), ("ławka 2", lambda: bench(2, 74)), ("ławka 2 podarta", lambda: bench(2, 75, (), (1,)))]),
 ("SPRZĘT SZPITALNY", [("kroplówka", iv_stand), ("kropl. leży", iv_fallen), ("monitor", monitor), ("rozbity", monitor_dead), ("defibrylator", defib), ("butle tlen", oxygen), ("narzędzia", tray), ("narz. krew", lambda: tray(True)), ("respirator", ventilator), ("USG", usg), ("odpady", lambda: bin_(C("#9a842f"))), ("rozsypane", lambda: bin_(C("#9a842f"), True))]),
 ("MEBLE", [("umywalka", sink), ("toaleta", toilet), ("rozbita", lambda: toilet(True)), ("kartoteka", files), ("otwarta", lambda: files(True)), ("kartony", boxes), ("parawan", screen), ("parawan podarty", lambda: screen(True)), ("szafka na leki", medcab)]),
 ("", [("szafka rozbita", lambda: medcab(True)), ("biurko z PC", lambda: desk(0)), ("biurko, papiery", lambda: desk(1)), ("regał", shelf), ("regał pusty", lambda: shelf(True)), ("blat laboratoryjny", lab)]),
 ("DUŻE", [("lampa operacyjna", or_lamp), ("stolik ze stołówki", cant_table), ("ramię C (RTG mobilny)", carm)]),
 ("PRACOWNIA RTG", [("aparat RTG 3x3", rtg), ("tomograf 3x4", tomograf), ("statyw do klatki", bucky), ("konsola", console), ("negatoskop", lightbox), ("rozbity", lambda: lightbox(True)), ("klisze", films)]),
]
COLS = 14
IDS = """bed_made bed_blood bed_bare bed_messy bed_frame bed_straps gurney gurney_body op_table couch
chair chair_torn chair_blood chair_fallen plastic plastic_broken stool wheelchair wheelchair2
bench3 bench3_broken bench3_blood bench2 bench2_torn
iv iv_fallen monitor monitor_dead defib oxygen tray tray_blood ventilator usg bin bin_spilled
sink toilet toilet_broken files files_open boxes screen screen_torn medcab
medcab_broken desk_pc desk_papers shelf shelf_empty lab or_lamp cant_table carm
rtg ct bucky console lightbox lightbox_broken films""".split()
BEZ_KOLIZJI = {"or_lamp", "films", "iv_fallen"}
WYSOKIE = {"shelf", "shelf_empty", "medcab", "medcab_broken", "screen", "screen_torn", "ct"}   # zaslaniaja widok potworowi
KOLIZJE = {"rtg": [(4, 38, 91, 88)], "ct": [(3, 6, 92, 57), (33, 57, 62, 124)], "bucky": [(9, 2, 54, 20)], "iv": [(9, 9, 23, 26)],
           "bin_spilled": [(3, 8, 20, 24)], "cant_table": [(10, 10, 53, 53)], "medcab_broken": [(2, 2, 61, 25)], "shelf_empty": [(2, 3, 61, 22)], "toilet_broken": [(8, 2, 23, 28)]}
OBROTY = (0, 90, 180, 270)                       # zgodnie z ruchem wskazowek zegara

def arkusze():
    """{obrot: (obraz, {id: (kol, wiersz, szer, wys, [prostokaty kolizji])})}"""
    base = [f() for _, items in SHEET for _, f in items]; assert len(base) == len(IDS)
    boxes = {}
    for n, it in zip(IDS, base):
        a, b, c, d = it.im.getchannel("A").point(lambda v: 255 if v == 255 else 0).getbbox()
        boxes[n] = [] if n in BEZ_KOLIZJI else KOLIZJE.get(n, [(a + 1, b + 1, c - 2, d - 2)])
    out = {}
    for rot in OBROTY:
        ims = {}
        for n, it in zip(IDS, base):
            o = Item(1, 1); o.im = it.im; r = boxes[n]
            for _ in range(rot // 90):
                h = o.im.height; o.im = o.im.transpose(Image.ROTATE_270); r = [(h - 1 - d, a, h - 1 - b, c) for a, b, c, d in r]
            ims[n] = (o.done(), r)
        used, pos = set(), {}                    # ciasne ukladanie, od najwiekszych
        for n in sorted(IDS, key=lambda q: (-ims[q][0].height, -ims[q][0].width, IDS.index(q))):
            w, h = ims[n][0].width // 32, ims[n][0].height // 32
            x, y = next((x, y) for y in range(99) for x in range(COLS - w + 1) if not any((x + i, y + j) in used for i in range(w) for j in range(h)))
            used |= {(x + i, y + j) for i in range(w) for j in range(h)}; pos[n] = (x, y, w, h, ims[n][1])
        sheet = Image.new("RGBA", (COLS * 32, (max(y for _, y in used) + 1) * 32), (0, 0, 0, 0))
        for n, (x, y, *_ ) in pos.items(): sheet.paste(ims[n][0], (x * 32, y * 32))
        out[rot] = (sheet, pos)
    return out

# ================================================================= LADY (portiernia, apteka)
# Podstawa: pracownik u gory, klient na dole. Kolejne wiersze lady.png to obroty 0/90/180/270.
LADY = ["prosta", "okienko", "okienko_pekniete", "komputer", "papiery", "leki", "dzwonek", "krew", "koniec_lewy", "koniec_prawy", "rog_zewn", "rog_wewn"]
BLAT = C("#8a8878")
def lada(kind):
    i = Item(1, 1, 90 + LADY.index(kind)); r = i.r
    def band(k, x, y):
        """przekroj lady: blat roboczy | szyba | drewniana polka dla klienta"""
        if k < 3 or k > 28: return None
        if k in (3, 28): return sh(DREWNO, .4)
        if k == 4: return sh(BLAT, 1.2)
        if k < 16: return sh(BLAT, r.choice([1, 1, 1, .97, 1.03]))
        if k == 16: return sh(BLAT, .62)
        if k == 17: return C("#a9c3c6")
        if k == 18: return C("#5f7f85")
        if k == 19: return sh(DREWNO, 1.4)
        return sh(DREWNO, .72 if k >= 26 else .88 if (k * 5 + (x + y) // 7) % 6 == 0 else 1)
    f = {"rog_zewn": lambda x, y: max(x, y), "rog_wewn": lambda x, y: min(x, y)}.get(kind, lambda x, y: y)
    for y in range(32):
        for x in range(32):
            c = band(f(x, y), x, y)
            if c: i.px(x, y, c)
    if not kind.startswith("rog"):
        for x in (0, 31): i.px(x, 17, METAL); i.px(x, 18, CIEMNY)          # slupki szyby
    if kind == "rog_zewn": i.rect(16, 16, 19, 19, METAL); i.rect(17, 17, 18, 18, CIEMNY)
    if kind == "rog_wewn": i.rect(16, 16, 19, 19, METAL); i.rect(17, 17, 18, 18, CIEMNY)
    if kind.startswith("okienko"):
        for x in range(9, 23): [i.px(x, y, i.get(1, 15) if y < 17 else sh(DREWNO, 1)) for y in (16, 17, 18, 19)]
        i.rect(8, 16, 8, 19, METAL); i.rect(23, 16, 23, 19, METAL); i.box(11, 14, 20, 21, METAL, 1); i.rect(13, 16, 18, 19, CIEMNY)   # podajnik
        if kind.endswith("te"): [i.px(x, y, C("#c0d0d2")) for x, y in ((3, 14), (5, 15), (6, 20), (26, 21), (28, 14), (25, 13), (4, 22), (29, 20))]; i.rect(1, 17, 5, 18, sh(BLAT, .6)); i.line([(26, 15), (29, 20)], C("#c0d0d2"))
    if kind == "komputer": i.box(7, 5, 24, 11, C("#77746a")); i.rect(9, 7, 22, 9, EKRAN); i.line([(10, 8), (15, 8)], ZIELEN); i.box(9, 12, 22, 15, C("#6a675e"), 0, True); [i.px(x, 13, C("#a9a698")) for x in range(11, 21, 2)]
    if kind == "papiery": i.box(4, 5, 12, 14, POSCIEL, 0); [i.line([(6, y), (10, y)], C("#75726a")) for y in (7, 9, 11)]; i.box(16, 6, 27, 13, C("#8f8157"), 0); i.line([(18, 8), (24, 8)], C("#5b5234")); i.line([(21, 22), (26, 24)], C("#35506a"))
    if kind == "leki":
        for x, y, c in ((5, 6, C("#8c4a36")), (9, 7, C("#8c4a36")), (14, 5, C("#4f6e7a")), (19, 8, POSCIEL), (24, 6, C("#8c4a36"))): i.box(x, y, x + 3, y + 6, c, 0); i.rect(x + 1, y, x + 2, y + 1, POSCIEL)
        [i.px(x, y, c) for x, y, c in ((12, 22, POSCIEL), (15, 23, C("#8c3b33")), (18, 21, POSCIEL))]
    if kind == "dzwonek": i.disc(15, 23, 3, C("#a08a3b")); i.px(15, 23, C("#e0cf86")); i.box(5, 6, 13, 13, POSCIEL, 0); i.line([(7, 8), (11, 8)], C("#75726a"))
    if kind == "krew": i.blood(14, 21, 60); i.blood(20, 11, 30)
    if kind == "koniec_lewy": i.d.rectangle([0, 0, 1, 31], fill=(0, 0, 0, 0)); i.line([(2, 3), (2, 28)], sh(DREWNO, .4)); i.rect(3, 4, 4, 27, sh(DREWNO, 1.1)); i.px(2, 3, (0, 0, 0, 0)); i.px(2, 28, (0, 0, 0, 0))
    if kind == "koniec_prawy": i.d.rectangle([30, 0, 31, 31], fill=(0, 0, 0, 0)); i.line([(29, 3), (29, 28)], sh(DREWNO, .4)); i.rect(27, 4, 28, 27, sh(DREWNO, .8)); i.px(29, 3, (0, 0, 0, 0)); i.px(29, 28, (0, 0, 0, 0))
    i.grime(2, 14); return i
def lada_kolizje(kind):
    return {"koniec_lewy": [(2, 3, 31, 28)], "koniec_prawy": [(0, 3, 29, 28)], "rog_zewn": [(0, 3, 28, 28), (3, 0, 28, 3)], "rog_wewn": [(3, 3, 28, 31), (28, 3, 31, 28)]}.get(kind, [(0, 3, 31, 28)])
def lady():
    """(obraz, {(rodzaj, obrot): (kol, wiersz, [kolizje])})"""
    im = Image.new("RGBA", (len(LADY) * 32, 128), (0, 0, 0, 0)); info = {}
    for col, k in enumerate(LADY):
        it = lada(k); r = lada_kolizje(k)
        for row, rot in enumerate(OBROTY):
            im.paste(it.done(), (col * 32, row * 32)); info[k, rot] = (col, row, r)
            it.im = it.im.transpose(Image.ROTATE_270); r = [(31 - d, a, 31 - b, c) for a, b, c, d in r]
    return im, info

# ================================================================= SZAFKI DO CHOWANIA (scenes/locker*.tscn)
SZAFKI = ["zielona", "szara", "krew", "uchylona"]
def szafka(kind):
    """dwudrzwiowa szafa ubraniowa 64x32: wierzch u gory, pod nim front z wywietrznikami"""
    k = SZAFKI.index(kind); i = Item(2, 1, 120 + k); c = {"szara": C("#7b7f7c"), "krew": BIEL, "uchylona": C("#3f646a")}.get(kind, C("#5f6a62"))
    i.box(0, 0, 63, 28, c, 1); i.rect(2, 2, 61, 5, sh(c, 1.16)); i.line([(1, 6), (62, 6)], sh(c, .42)); i.line([(2, 5), (61, 5)], sh(c, .95))
    for x in (0, 1):                                            # drzwi
        X = 2 + x * 30; i.box(X, 7, X + 29, 26, c, 0)
        for y in (9, 11, 13): i.line([(X + 9, y), (X + 20, y)], sh(c, .34)); i.line([(X + 9, y + 1), (X + 20, y + 1)], sh(c, 1.2))
        for y in (10, 22): i.rect(X + (1 if not x else 27), y, X + (2 if not x else 28), y + 2, sh(c, .55))      # zawiasy
        h = X + (25 if not x else 3); i.rect(h, 15, h + 1, 19, C("#b4b7b0")); i.px(h, 20, sh(c, .4)); i.px(h + 1, 20, sh(c, .4))
        i.rect(X + 12, 16, X + 17, 18, C("#a39f8a")); i.line([(X + 13, 17), (X + 16, 17)], C("#5b584c"))         # tabliczka
    i.rect(2, 27, 61, 27, sh(c, .5))
    dziura = lambda x, y, n: i.blob(x, y, n, GUMA, 1, sh(c, .55))
    if kind == "zielona": dziura(50, 22, 9); i.box(36, 1, 45, 4, C("#a39f8a"), 0, True); i.line([(38, 2), (43, 2)], C("#75726a")); i.rust(5, 9)
    if kind == "szara": dziura(17, 22, 22); dziura(55, 13, 26); i.blob(8, 21, 30, RDZA, .85, sh(RDZA, .7)); i.blob(44, 23, 26, RDZA, .85, sh(RDZA, .7)); i.rust(6, 10)
    if kind == "krew":
        i.blood(27, 18, 60); i.blood(40, 23, 34)
        for x, y, n in ((24, 21, 5), (27, 22, 4), (30, 21, 5), (38, 24, 2)): i.line([(x, y), (x, y + n - 1)], KREW2)
        for q in range(4): i.line([(45 + q * 3, 15 + q % 2), (47 + q * 3, 21 + q % 2)], KREW)                       # slad po palcach
        i.rust(3, 7)
    if kind == "uchylona":
        i.rect(28, 8, 35, 25, GUMA); i.rect(29, 9, 34, 10, C("#34393b")); i.line([(31, 11), (31, 17)], C("#59605f")); i.rect(30, 14, 33, 22, C("#2f3330"))    # wnetrze z ubraniem
        i.box(35, 8, 40, 28, sh(c, .78), 0); i.rect(36, 16, 36, 19, C("#b4b7b0")); i.blob(12, 21, 16, sh(c, .7), .8, sh(c, .5)); i.rust(5, 8)
    i.grime(4, 18); i.im.paste((0, 0, 0, 0), (0, 29, 64, 32)); return i

if __name__ == "__main__" and OUT != ".":
    for k in SZAFKI: szafka(k).done().save(f"{OUT}/szafka_{k}.png")
    lady()[0].save(f"{OUT}/lady.png")
if __name__ == "__main__" and OUT != ".":        # python make_meble.py Sprites/Szpital
    for rot, (im, pos) in arkusze().items(): im.save(f"{OUT}/wyposazenie_{rot}.png"); print(rot, im.size, len(pos))

if __name__ == "__main__" and "--podglad" in sys.argv:
    placed, y = [], 0
    for title, items in SHEET:
        ims = [(n, f().done()) for n, f in items]; h = max(i.height for _, i in ims); x = 0; col_y = 0
        for k, (n, im) in enumerate(ims):
            if im.height <= 32 and h >= 96:      # male rzeczy obok duzych ukladaj w slupku
                if x + im.width > COLS * 32 or col_y == 0 and k and ims[k - 1][1].height > 32: pass
                placed.append((title, n, im, x, y + col_y)); col_y += 32
                if col_y >= h: col_y = 0; x += 64
            else: placed.append((title, n, im, x, y)); x += im.width
            title = ""
        assert x <= COLS * 32, (items[0][0], x); y += h
    sheet = Image.new("RGBA", (COLS * 32, y), (0, 0, 0, 0))
    for _, _, im, x, yy in placed: sheet.alpha_composite(im, (x, yy))
    sheet.save(f"{OUT}/wyposazenie.png"); print(sheet.size, len(placed), "elementow")
    # podglad z podpisami na szpitalnej podlodze
    Z = 3; font = ImageFont.truetype("arial.ttf", 13); big = ImageFont.truetype("arialbd.ttf", 19)
    tile = Image.open("Sprites/Szpital/podloga.png").convert("RGBA").crop((0, 0, 32, 32)); hero = Image.open("Sprites/Postacie/PostacGlownyBohater.png").convert("RGBA")
    rows = []; [rows.append(p[4]) for p in placed if p[4] not in rows and p[3] == 0]
    rowof = lambda yy: max(k for k, r in enumerate(rows) if r <= yy)
    GAP, LAB = 30, 17; xs = {}; H = 0; ry = []
    for k, r in enumerate(rows):
        H += GAP if any(p[0] for p in placed if p[4] == r) else 4; ry.append(H)
        rh = (rows + [y])[k + 1] - r; H += rh * Z + LAB * max(1, rh // 32 if rh >= 96 else 1) + 6
    pad = 10; prev = Image.new("RGBA", (COLS * 32 * Z + 13 * pad + 20, H + 10), C("#24262a")); d = ImageDraw.Draw(prev); cnt = {}
    for t, n, im, x, yy in placed:
        k = rowof(yy); sub = (yy - rows[k]) // 32; key = (k, x)
        if key not in xs: xs[key] = 10 + x * Z + cnt.get(k, 0) * pad; cnt[k] = cnt.get(k, 0) + 1
        X, Y = xs[key], ry[k] + (yy - rows[k]) * Z + sub * LAB
        if t: d.text((10, ry[k] - 25), t, font=big, fill=C("#d8d3c0"))
        bg = Image.new("RGBA", im.size); [bg.paste(tile, (a, b)) for a in range(0, im.width, 32) for b in range(0, im.height, 32)]; bg.alpha_composite(im)
        prev.paste(bg.resize((im.width * Z, im.height * Z), 0), (X, Y)); d.text((X + 1, Y + im.height * Z + 1), n, font=font, fill=C("#aeb1b3"))
    k = max(range(len(rows)), key=lambda q: 1 if any(p[4] == rows[q] and p[1].startswith("lampa") for p in placed) else 0)
    X = prev.width - 260; bg = Image.new("RGBA", (64, 64)); [bg.paste(tile, (a, b)) for a in (0, 32) for b in (0, 32)]; bg.alpha_composite(hero, (13, 13)); prev.paste(bg.resize((192, 192), 0), (X, ry[k])); d.text((X, ry[k] + 193), "Twoja postać, dla skali", font=font, fill=C("#aeb1b3"))
    prev.convert("RGB").save(f"{OUT}/wyposazenie_podglad.png"); print(prev.size)
