"""Potwor-zombie widziany z gory, patrzy w gore obrazka. Klatki 64x64: stanie (4), chodzenie (8), atak (7),
bieg na czterech lapach (8), zryw (3).
Uzycie: python make_potwor.py Sprites/Postacie/Potwor"""
import sys, os, math
import numpy as np
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(OUT, exist_ok=True)
N, CX, CY = 64, 31.5, 37.5
def P(*h): return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in h]
PAL = {"skora": P("262e29", "3f4a3d", "5f6b54", "808b6d", "a0a888"), "koszula": P("2a3235", "465254", "67767a", "8a9a9a", "adb8b2"),
       "kosc": P("3d3527", "6d6249", "9c8f6c", "c4b88f", "e2d9b6"), "mozg": P("2b0a0d", "551619", "842b2b", "ab4a44", "c96d62"),
       "krew": P("1d0808", "3a0f10", "571617", "741f1e", "8f2b27"), "oko": P("d8a21c", "ffd23c", "ffe682", "ffe682", "ffe682")}
YY, XX = np.mgrid[0:N, 0:N].astype(float); X, Y = XX - CX + .01, YY - CY + .01
def szum(a, b, s):
    h = np.sin(np.round(a) * 127.1 + np.round(b) * 311.7 + s * 74.7) * 43758.5453
    return h - np.floor(h)

class Scena:
    def __init__(s): s.z = np.full((N, N), -99.); s.m = np.full((N, N), "", dtype=object); s.t = np.zeros((N, N))
    def bryla(s, p0, p1, mat, detal=None):
        """zaokraglony walek od p0 do p1; punkt = (x, y, wysokosc, promien)"""
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; n = math.hypot(dx, dy) or 1e-6
        u = np.clip(((X - p0[0]) * dx + (Y - p0[1]) * dy) / n, 0, n); k = u / n
        d = np.hypot(X - p0[0] - dx * k, Y - p0[1] - dy * k); r = p0[3] + (p1[3] - p0[3]) * k; h = p0[2] + (p1[2] - p0[2]) * k
        z = np.where(d <= r, h + np.sqrt(np.maximum(r * r - d * d, 0)) * .8, -99.)
        gora = z > s.z; bok = ((Y - p0[1]) * dx - (X - p0[0]) * dy) / n; wzdluz = ((X - p0[0]) * dx + (Y - p0[1]) * dy) / n
        s.z = np.where(gora, z, s.z); s.m[gora] = mat; s.t[gora] = 0
        if detal: detal(s, gora, wzdluz, bok)
    def maluj(s, gdzie, mat, ton=0.): s.m[gdzie] = mat; s.t[gdzie] = ton
    def obraz(s):
        z = np.where(s.z < 0, 0, s.z); gx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / 2; gy = (np.roll(z, -1, 0) - np.roll(z, 1, 0)) / 2
        n = np.sqrt(gx ** 2 + gy ** 2 + 1); sw = (.22 * gx + .38 * gy + .9) / n            # swiatlo z gory i lekko z przodu
        sasiad = np.max([np.roll(z, a, b) for a in (1, -1) for b in (0, 1)], axis=0)
        ton = np.clip(np.floor((sw - .18) * 5.6 + (z - 12) * .045), 0, 4) + s.t - (sasiad - z > 5) * 1.3
        im = np.zeros((N, N, 4), np.uint8); pelne = s.z > -50
        for y in range(N):
            for x in range(N):
                if pelne[y, x]: im[y, x] = PAL[s.m[y, x]][int(np.clip(round(ton[y, x]), 0, 4))] + (255,)
        for y in range(1, N - 1):
            for x in range(1, N - 1):
                if not pelne[y, x] and (pelne[y - 1, x] or pelne[y + 1, x] or pelne[y, x - 1] or pelne[y, x + 1]): im[y, x] = (17, 19, 20, 255)
        return Image.fromarray(im)

def obr(p, a, o=(0, 2)):
    x, y = p[0] - o[0], p[1] - o[1]; return (o[0] + x * math.cos(a) - y * math.sin(a), o[1] + x * math.sin(a) + y * math.cos(a)) + tuple(p[2:])

def czerep(s, h, paszcza=False):
    """lysa glowa: dziura z mozgiem, szew, zolte oczy; paszcza = rozwarta szczeka z zebami"""
    s.bryla((h[0], h[1] - 4.2, 14, 4.2), (h[0], h[1] - 5.2, 13, 3.6), "skora", lambda c, g, u, v: c.maluj(g & (Y < h[1] - 7.2), "krew", -.5))
    def czaszka(c, g, u, v): c.maluj(g & (szum(X - h[0], Y - h[1], 40) < .12), "skora", -1)
    s.bryla(h, (h[0], h[1] + 1.6, 17, 6.3), "skora", czaszka); hx, hy = X - h[0], Y - h[1]; gl = s.z > 16
    ra = np.hypot(hx - 2.2, (hy - 1.2) * .9); s.maluj(gl & (ra < 3.9), "krew", -1); s.maluj(gl & (ra < 3), "mozg", 0); s.maluj(gl & (ra < 3) & (np.mod(np.round(hx + np.sin(hy * 1.7)), 2) == 0), "mozg", -1.5)
    s.maluj(gl & (np.abs(hx + 3) < .6) & (hy > -3) & (hy < 4), "skora", -2); s.maluj(gl & (np.abs(hx + 3) < 1.6) & (np.mod(np.round(hy), 3) == 0) & (hy > -3) & (hy < 4), "skora", -2)  # szew
    for zn in (-1, 1):
        s.maluj((s.z > 12) & (np.abs(hx - zn * 2.9) < 1.6) & (np.abs(hy + 5.4) < 1.1), "krew", -2); s.maluj((s.z > 12) & (np.abs(hx - zn * 2.9) < .8) & (np.abs(hy + 5.6) < .6), "oko", 0)
    if paszcza:
        p = (s.z > 5) & (np.hypot(hx / 3.4, (hy + 9.3) / 2.6) < 1); s.maluj(p, "krew", -2)
        s.maluj(p & (np.mod(np.round(hx), 2) == 0) & ((hy < -10.2) | (hy > -8.2)), "kosc", 1)

def potwor(stopaL=0., stopaP=0., skret=0., glowa=(0, 0), LR=((-17, -6), (-9, -19)), PR=((17, -7), (11, -17)), przod=0., oddech=0., slad=None):
    s = Scena(); q = lambda x, y, z, r: (lambda t: (t[0], t[1] - przod) + t[2:])(obr((x, y, z, r), skret))
    # nogi: bose stopy, lewa we krwi
    for zn, f in ((-1, stopaL), (1, stopaP)):
        x = zn * 8.2; s.bryla((x, 5 - przod * .5, 3, 4.3), (x, 4 - f * .55, 2, 3.5), "koszula", lambda c, g, u, v: c.maluj(g & (szum(u, v, 3) < .12), "krew", 0))
        def pal(c, g, u, v, zn=zn): c.maluj(g & (u > 6.2), "skora", -1); c.maluj(g & (szum(u, v, 5 + zn) < (.4 if zn < 0 else .1)), "krew", 0)
        s.bryla((x, 5 - f, 1.5, 2.8), (x + zn * .8, -2 - f, 1, 2.6), "skora", pal)
    # tulow w szpitalnej koszuli, z tylu rozcietej - widac kregoslup
    def koszula(c, g, u, v): c.maluj(g & (szum(u / 2, v / 2, 1) < .13), "koszula", -1)
    s.bryla(q(0, 9, 7, 8.2 + oddech), q(0, 0, 9, 9.5 + oddech), "koszula", koszula)
    s.bryla(q(-11.5, 0, 9, 6.6 + oddech * .5), q(11.5, -.5, 9.5, 6.9 + oddech * .5), "koszula", koszula)
    c, si = math.cos(-skret), math.sin(-skret); yy = Y + przod - 2; lx = X * c - yy * si; ly = X * si + yy * c + 2; tl = s.z > 7
    tl &= np.hypot(lx / 18.5, (ly - 3) / 16) < 1
    szer = 3.4 + 1.2 * np.sin(ly * .9); plecy = tl & (np.abs(lx) < szer) & (ly > -7) & (ly < 14)
    s.maluj(plecy, "skora", -.4); s.maluj(tl & ~plecy & (np.abs(lx) < szer + 1) & (ly > -7) & (ly < 14), "koszula", -1.6)
    kr = plecy & (np.abs(lx) < 1.3); s.maluj(kr, "skora", -1.4); s.maluj(kr & (np.mod(np.round(ly), 3) != 0), "kosc", -.4)
    s.maluj(plecy & ~kr & (np.mod(np.round(ly + np.abs(lx) * .5), 3) == 0), "skora", -1.3)                              # zebra
    for x, y, r, k in ((8, 3, 4.6, 0), (11, 7, 2.6, 1), (-9, -2, 2.8, 2), (-6, 9, 2.4, 3)):                             # plamy krwi
        s.maluj(tl & ~plecy & (np.hypot(lx - x, ly - y) + szum(lx, ly, 9 + k) * 1.8 < r), "krew", .2)
    # rece: krotki rekaw, sina skora, zakrwawione dlonie, pazury
    for zn, (lok, dlon), bark in ((-1, LR, (-13, -1)), (1, PR, (13, -1.5))):
        b, l, d = q(*bark, 10, 5.2), q(*lok, 11, 3.6), q(*dlon, 12, 2.7)
        def reka(c, g, u, v, zn=zn): c.maluj(g & (szum(u, v, 20 + zn) < .1), "skora", -1)
        def przedr(c, g, u, v, zn=zn, n=math.hypot(d[0] - l[0], d[1] - l[1])): reka(c, g, u, v); c.maluj(g & ((u / n + szum(u / 1.6, v / 1.6, 30 + zn) * .9 > (1.0 if zn > 0 else 1.25))), "krew", .3)
        s.bryla(b, l, "skora", reka); s.bryla(l, d, "skora", przedr)
        k = (b[0] + (l[0] - b[0]) * .4, b[1] + (l[1] - b[1]) * .4, 11, 4.8); s.bryla((b[0], b[1], 11, 5.6), k, "koszula", koszula)
        a = math.atan2(d[1] - l[1], d[0] - l[0]); s.bryla((d[0], d[1], 12.5, 3.1), (d[0] + math.cos(a) * 1.5, d[1] + math.sin(a) * 1.5, 12.5, 2.9), "krew")
        for e in (-.55, -.05, .45):
            p = (d[0] + math.cos(a + e) * 3, d[1] + math.sin(a + e) * 3, 14, .95); s.bryla(p, (d[0] + math.cos(a + e * .6) * 7.2, d[1] + math.sin(a + e * .6) * 7.2, 12, .6), "kosc")
    # glowa: lysa czaszka, dziura z mozgiem, zolte oczy z przodu
    czerep(s, q(glowa[0], -9 + glowa[1], 17, 6.7))
    im = s.obraz()
    if slad:                                                                    # smugi pazurow w klatce uderzenia
        a0, a1, moc = slad; tlo = Image.new("RGBA", (N, N))
        for y in range(N):
            for x in range(N):
                dx, dy = x - CX, y - CY + 4 + przod; r = math.hypot(dx, dy); a = math.degrees(math.atan2(dx, -dy))
                for rr in (22.5, 26, 29.5):
                    if min(a0, a1) <= a <= max(a0, a1) and abs(r - rr) < .75: tlo.putpixel((x, y), (232, 226, 205, int(moc * abs(a - a0) / abs(a1 - a0))))
        tlo.alpha_composite(im); im = tlo
    return im

def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(2))
def stanie(k):
    f = math.sin(k / 4 * math.tau); return potwor(2, -3, .03 * f, (.6 * f, 0), ((-17, -5 + f * .5), (-10, -17 + f)), ((17, -5 + f * .5), (12, -16 - f * .6)), 0, .45 * (f + 1) / 2)
def chodzenie(k):
    f = math.sin(k / 8 * math.tau); g = math.cos(k / 8 * math.tau)
    return potwor(12 * f, -10.5 * f, .13 * f, (1.3 * f, -.5 * abs(f)), ((-17, -6 - 2 * -f), (-9 + f, -19 + 3 * f)), ((17, -7 - 2 * f), (11 + f, -17 - 3 * f)), .8 * abs(g))
A = [  # skret, glowa, lewy lokiec/dlon, prawy lokiec/dlon, wychylenie, slad
    (.10, (0, 0), ((-17, -7), (-9, -19)), ((19, -4), (17, -15)), 0, None),
    (.42, (1, 1), ((-16, -9), (-7, -20)), ((21, 2), (25, -8)), -2, None),
    (.10, (0, -1), ((-17, -5), (-13, -16)), ((19, -11), (17, -25)), 2, (75, 25, 130)),
    (-.38, (-1, -2), ((-18, 0), (-19, -11)), ((12, -15), (-1, -25)), 5, (70, -30, 210)),
    (-.52, (-1, -2), ((-19, 2), (-22, -8)), ((9, -14), (-7, -21)), 4, (20, -48, 110)),
    (-.28, (-.5, -1), ((-18, -2), (-17, -13)), ((13, -11), (1, -21)), 2, None),
    (-.08, (0, 0), ((-17, -5), (-11, -18)), ((16, -8), (8, -18)), 1, None)]
def atak(k): sk, g, l, p, w, sl = A[k]; return potwor(-9 if w > 1 else -4, 4, sk, g, l, p, w, 0, sl)

def lapy(fala, dlug=1., rozped=1.):
    """poza na czterech lapach. fala: faza galopu, dlug: rozciagniecie tulowia (<1 = dopiero opada), rozped: dlugosc susa"""
    s = Scena(); e = math.cos(fala) * rozped; prawo = math.sin(fala) * .8
    bark, zad = -3 - 3 * e * dlug, -3 + (15 + 2.5 * e) * dlug; garb = 3 * (1 - e) / 2
    def krew(prog, z): return lambda c, g, u, v: c.maluj(g & (szum(u / 1.4, v / 1.4, z) < prog), "krew", .2)
    # tylne nogi: kolana szeroko na boki jak u pajaka; przy skupieniu stopy laduja przed kolanami
    for zn in (-1, 1):
        c = math.cos(fala + zn * .3) * rozped; bio = (zn * 5.5, zad, 8, 4.6)
        kol = (zn * (14.5 - 2 * c), zad - 3.5 + 4.5 * c, 7, 3.6); st = (zn * (12.5 - 4 * c), zad + 5 * c, 2, 2.7)
        s.bryla(kol, st, "skora", krew(.16, 50 + zn)); s.bryla(bio, kol, "skora", krew(.1, 52 + zn)); s.bryla(bio, (bio[0] + (kol[0] - bio[0]) * .5, bio[1] + (kol[1] - bio[1]) * .5, 8, 4.8), "koszula")
        s.bryla(st, (st[0] + zn * .6, st[1] - 3.5 * (1 if c < .3 else -1), 1.5, 2.3), "skora", krew(.35, 54 + zn))
    # tulow: waski, wygiety w luk, koszula zsunieta z plecow
    def koszula(c, g, u, v): c.maluj(g & (szum(u / 2, v / 2, 1) < .13), "koszula", -1)
    srodek = ((bark + zad) / 2); s.bryla((0, zad, 8, 6.6), (prawo, srodek, 10 + garb, 7), "koszula", koszula); s.bryla((prawo, srodek, 10 + garb, 7), (prawo, bark, 10, 8.4), "koszula", koszula)
    s.bryla((-9, bark, 9.5, 6.3), (9, bark, 9.5, 6.5), "koszula", koszula)
    lx = X - prawo * np.clip((zad - Y) / max(zad - srodek, 1), 0, 1); tl = (s.z > 9) & (np.abs(lx) < 13) & (Y < zad + 6)
    plecy = tl & (np.abs(lx) < 4.6 + 1.2 * np.sin(Y * .8)) & (Y > bark - 5); s.maluj(tl & ~plecy & (np.abs(lx) < 6.2) & (Y > bark - 5), "koszula", -1.6)
    krag = (Y - bark) * 13 / max(zad - bark, 1); s.maluj(plecy, "skora", -.3); s.maluj(plecy & (np.mod(np.round(krag + np.abs(lx) * .5), 3) == 0), "skora", -1.5)
    kr = plecy & (np.abs(lx) < 1.3); s.maluj(kr, "skora", -1.4); s.maluj(kr & (np.mod(np.round(krag), 3) != 0), "kosc", -.2)
    for x, y, rr, k in ((8, 2, 4.2, 0), (-8, 0, 2.4, 1), (-5, 11, 2.6, 2)): s.maluj(tl & ~plecy & (np.hypot(lx - x, Y - bark - y) + szum(lx, Y - bark, 9 + k) * 1.8 < rr), "krew", .2)
    # przednie lapy: wyrzucone do przodu, potem przeciagane pod siebie
    for zn in (-1, 1):
        c = math.cos(fala + zn * .35 + .25) * rozped; b = (zn * 11, bark - 1, 10, 5)
        l = (zn * (17 - 2.5 * c), bark - 5 - 5 * c, 8, 3.5); d = (zn * (11.5 - 2 * c), bark - 11 - 10.5 * c, 3, 2.7)
        def przedr(q, g, u, v, zn=zn, n=math.hypot(d[0] - l[0], d[1] - l[1])): q.maluj(g & (u / n + szum(u / 1.6, v / 1.6, 30 + zn) * .9 > (.9 if zn > 0 else 1.1)), "krew", .3)
        s.bryla(l, d, "skora", przedr); s.bryla(b, l, "skora", krew(.08, 20 + zn)); s.bryla((b[0], b[1], 10.5, 5.6), (b[0] + (l[0] - b[0]) * .4, b[1] + (l[1] - b[1]) * .4, 10.5, 4.8), "koszula", koszula)
        s.bryla(d, (d[0], d[1] - 1.5, 3.5, 2.9), "krew")
        for x in (-2.2, 0, 2.2): s.bryla((d[0] + x * .8, d[1] - 3, 5, .95), (d[0] + x * 1.3, d[1] - 6.6, 3, .6), "kosc")
    czerep(s, (prawo * 1.6, bark - 10 - 1.5 * e, 16, 6.4), True); return s.obraz()
def bieg(k): return lapy(k / 8 * math.tau)
def zryw(k): return lapy((-1.9, -1.3, -.6)[k], (.45, .7, .9)[k], (.45, .7, .95)[k])

ANIM = (("stanie", stanie, 4, 4), ("chodzenie", chodzenie, 8, 10), ("atak", atak, 7, 12), ("bieg", bieg, 8, 16), ("zryw", zryw, 3, 16))
def tres():
    """gotowe animacje do wezla AnimatedSprite2D"""
    o = ['[gd_resource type="SpriteFrames" format=3]\n', '[ext_resource type="Texture2D" path="res://Sprites/Postacie/Potwor/potwor.png" id="1"]\n']
    for w, (n, _, ile, _) in enumerate(ANIM):
        for k in range(ile): o.append(f'[sub_resource type="AtlasTexture" id="{n}_{k}"]\natlas = ExtResource("1")\nregion = Rect2({k * N}, {w * N}, {N}, {N})\n')
    a = ", ".join('{\n"frames": [%s],\n"loop": %s,\n"name": &"%s",\n"speed": %.1f\n}' % (", ".join('{\n"duration": 1.0,\n"texture": SubResource("%s_%d")\n}' % (n, k) for k in range(ile)), "false" if n in ("atak", "zryw") else "true", n, fps) for n, _, ile, fps in ANIM)
    return "\n".join(o) + "\n[resource]\nanimations = [" + a + "]\n"
if __name__ == "__main__":
    ark = Image.new("RGBA", (N * 8, N * len(ANIM)))
    for w, (n, f, ile, fps) in enumerate(ANIM):
        for k in range(ile): ark.paste(f(k), (k * N, w * N))
    ark.save(f"{OUT}/potwor.png")
    open(f"{OUT}/potwor_animacje.tres", "w", encoding="utf8", newline="\n").write(tres())
