"""Przedmioty do ekwipunku (24x24) i glowny lek (32x32, 4 klatki). Uzycie: python make_itemy.py Sprites/Przedmioty"""
import sys, os, math
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else "Sprites/Przedmioty"; os.makedirs(OUT, exist_ok=True); sys.argv = ["x"]
from make_meble import C, sh, mix, METAL, CIEMNY, GUMA, RDZA, Item

MOSIADZ, PAPIER, CZERWIEN, LEK = C("#b08d3e"), C("#c2b98f"), C("#a8322c"), C("#35d6cf")
MALE = {"K": "101 101 110 101 101", "O": "111 101 101 101 111", "D": "110 101 101 101 110"}

def skos(i, p0, p1, czesci):
    """przedmiot lezacy ukosnie: czesci = (od, do, pol szerokosci, kolor) wzdluz osi p0 -> p1"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    for x in range(24):
        for y in range(24):
            u = (x - p0[0]) * dx + (y - p0[1]) * dy; v = (y - p0[1]) * dx - (x - p0[0]) * dy
            for a, b, w, c in czesci:
                if a <= u < b and abs(v) <= w:
                    t = v / w; i.px(x, y, sh(c, 1.35 if t < -.35 else .72 if t > .45 else 1))
def obrys(i):
    """ciemny kontur dookola"""
    pelne = {(x, y): i.get(x, y) for x in range(i.w) for y in range(i.h) if i.get(x, y)[3] == 255}
    for (x, y), c in pelne.items():
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in pelne: i.px(x + a, y + b, sh(c, .3))
def gotowe(i, n=24): return i.done(1, 110).crop((0, 0, n, n))

def srubokret():
    i = Item(1, 1, 301); c = C("#c0562a")
    skos(i, (4, 19), (20, 3), [(-1, 9.5, 2.9, c), (9.5, 11, 1.7, CIEMNY), (11, 19.5, .9, C("#9aa3a5")), (19.5, 22, 1.5, C("#9aa3a5"))])
    for x, y in ((4, 17), (5, 18), (6, 19), (6, 15), (7, 16), (8, 17), (8, 13), (9, 14), (10, 15)): i.px(x, y, sh(c, .5))
    obrys(i); return gotowe(i)
def bateria():
    i = Item(1, 1, 302); z, k = C("#c9a83a"), C("#33383a")
    for x in range(6, 18):
        f = [.8, 1.1, 1.4, 1.25, 1.1, 1, 1, 1, .92, .82, .7, .6][x - 6]
        for y in range(5, 22): i.px(x, y, sh(METAL if y in (5, 21) else k if y >= 16 or y == 6 else z, f))
    i.rect(9, 2, 14, 4, METAL); i.rect(9, 2, 11, 3, sh(METAL, 1.4))
    for x, y in ((13, 8), (12, 9), (11, 10), (10, 11), (11, 11), (12, 11), (13, 11), (12, 12), (11, 13), (10, 14)): i.px(x, y, GUMA); i.px(x - 1, y, GUMA) if y < 11 else None
    i.rust(1, 5); obrys(i); return gotowe(i)
def apteczka():
    i = Item(1, 1, 303); b = C("#b9b6a8")
    i.rect(7, 2, 16, 6, GUMA); i.rect(8, 3, 15, 4, METAL); i.rect(9, 5, 14, 6, (0, 0, 0, 0))
    i.box(1, 6, 22, 20, b, 1); i.rect(2, 17, 21, 19, sh(b, .72)); i.rect(2, 16, 21, 16, sh(b, .5))
    i.rect(10, 8, 13, 15, CZERWIEN); i.rect(7, 10, 16, 13, CZERWIEN); i.rect(10, 8, 13, 8, sh(CZERWIEN, 1.35)); i.rect(7, 10, 9, 10, sh(CZERWIEN, 1.35)); i.rect(14, 10, 16, 10, sh(CZERWIEN, 1.35))
    i.rect(4, 15, 5, 18, METAL); i.rect(18, 15, 19, 18, METAL); i.grime(2, 5); return gotowe(i)
def klucz(kolor):
    i = Item(1, 1, 304); m = MOSIADZ
    i.disc(16.5, 6.5, 4.6, m, True); i.disc(16.5, 6.5, 1.6, (0, 0, 0, 0), True)
    for x in range(12, 22):
        for y in range(2, 12):
            if i.get(x, y)[3]: i.px(x, y, sh(m, 1.35 if x + y < 21 else .72 if x + y > 26 else 1))
    skos(i, (14, 9), (3, 20), [(0, 15, 1.1, m)])
    for x, y in ((7, 18), (8, 19), (8, 18), (4, 21), (5, 21), (5, 20), (9, 18), (6, 22)): i.px(x, y, sh(m, .9))
    obrys(i); z = Item(1, 1, 305)                                           # kolorowa zawieszka
    z.box(14, 13, 21, 21, kolor, 1); z.rect(16, 17, 19, 17, sh(kolor, .5)); z.rect(16, 19, 18, 19, sh(kolor, .5)); z.px(17, 14, GUMA); z.px(18, 14, GUMA)
    i.paste(z, 0, 0); i.line([(18, 8), (18, 13)], C("#8b8574")); return gotowe(i)
def kod():
    i = Item(1, 1, 306); p = PAPIER; i.box(3, 2, 20, 21, p, 0)
    for a in range(5): i.rect(20 - a, 21 - 4 + a, 20, 21 - 4 + a, (0, 0, 0, 0))                       # zagiety rog
    for a in range(5): i.rect(16, 17 + a, 20 - a, 17 + a, sh(p, .6))
    for n, z in enumerate("KOD"):
        for y, row in enumerate(MALE[z].split()):
            for x, v in enumerate(row):
                if v == "1": i.px(6 + n * 4 + x, 5 + y, GUMA)
    for n in range(4): i.rect(5 + n * 4, 12, 6 + n * 4, 14, CZERWIEN)
    i.rect(5, 16, 18, 16, sh(CZERWIEN, .8)); i.rect(5, 19, 12, 19, sh(p, .6)); i.grime(3, 10); return gotowe(i)

def lek(klatka, n=32):
    """szklana ampula ze swiecacym plynem w metalowej oprawie; n=32 na mape, n=24 do ekwipunku"""
    i = Item(1, 1, 307); s = n // 2; w = 6 if n == 32 else 5; g, d = (6, n - 8) if n == 32 else (5, n - 6)
    jasnosc = [1, 1.08, 1.16, 1.08][klatka]
    for x in range(s - w, s + w):
        t = (x - s + .5) / w; f = 1.45 - .55 * abs(t + .25) - (.25 if t > .6 else 0)
        for y in range(g, d + 1): i.px(x, y, sh(LEK, f * jasnosc * (.55 if y == g else 1.15 if y == g + 2 else 1)) if y > g + 1 else sh(C("#9fc4c6"), f * .8))
    i.rect(s - w + 1, g + 1, s - w + 2, d - 2, C("#e8fffb")); i.px(s + w - 2, d - 3, C("#b8fff6"))                 # odblask na szkle
    for a, (x, y) in enumerate(((s, d - 3), (s + 2, d - 8), (s - 1, d - 12))):
        yy = g + 3 + (y - g - 3 - klatka * 2) % (d - g - 4); i.px(x, yy, C("#eafffb")); i.px(x + 1, yy, C("#8ff7ee")) if a == 0 else None
    for y0, y1 in ((g - 4, g), (d, d + 4)):                                                                      # metalowe okucia
        i.box(s - w - 2, y0, s + w + 1, y1, C("#8d979a"), 1); i.rect(s - 2, y0 + 2, s + 1, y0 + 2, C("#d8b43a"))
    for x in (s - w - 1, s + w): i.rect(x, g + 1, x, d - 1, C("#5b6568"))
    i.rect(s - 1, (g + d) // 2 - 3, s, (g + d) // 2 + 4, C("#0f4f55")); i.rect(s - 4, (g + d) // 2, s + 3, (g + d) // 2 + 1, C("#0f4f55")) # krzyz
    obrys(i); im = gotowe(i, n)
    if n == 32:                                                                                                  # poswiata
        pelne = {(x, y) for x in range(32) for y in range(32) if im.getpixel((x, y))[3] == 255}
        for x in range(32):
            for y in range(32):
                if (x, y) not in pelne:
                    q = min(max(abs(x - a), abs(y - b)) + .4 * min(abs(x - a), abs(y - b)) for a, b in pelne)
                    if q < 4.5: im.putpixel((x, y), LEK[:3] + (round((95 - 20 * q) * jasnosc),))
    return im

if __name__ == "__main__":
    P = {"srubokret": srubokret(), "bateria": bateria(), "apteczka": apteczka(), "kod": kod(), "lek_ikona": lek(0, 24)}
    for n, k in (("czerwony", "#a8322c"), ("niebieski", "#3a6ea5"), ("zielony", "#4f8f4a"), ("zolty", "#c9a83a")): P["klucz_" + n] = klucz(C(k))
    P["lek"] = Image.new("RGBA", (128, 32))
    for k in range(4): P["lek"].paste(lek(k), (k * 32, 0))
    for n, im in P.items(): im.save(f"{OUT}/{n}.png")
