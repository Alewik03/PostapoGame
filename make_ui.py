"""Grafika paskow zdrowia i baterii. Uzycie: python make_ui.py Sprites/UI"""
import sys, os
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else "Sprites/UI"; os.makedirs(OUT, exist_ok=True); sys.argv = ["x"]
from make_meble import C, sh, METAL, CIEMNY, GUMA, RDZA, Item

SERCE = ["..###...###..", ".#####.#####.", "#############", "#############", "#############", ".###########.", "..#########..", "...#######...", "....#####....", ".....###.....", "......#......"]
BATERIA = ["....#####....", "..#########..", "..#########..", "..#########..", "..#########..", "..#########..", "..#########..", "..#########..", "..#########..", "..#########..", "..#########.."]

BIEG = ["........###..", "........###..", "....#####....", "..##.####....", "..#..###.##..", "....####..##.", "....#####....", "...##..##....", ".###....##...", "##.......##..", "............."]

def ramka(ikona, kolor, seed):
    i = Item(4, 1, seed); i.box(0, 0, 99, 17, C("#5f6a62"), 1); i.rust(4, 6); i.grime(3, 14)
    i.rect(2, 2, 16, 15, GUMA); i.rect(18, 4, 97, 13, sh(C("#5f6a62"), .42)); i.rect(19, 5, 96, 12, GUMA)
    for x, y in ((1, 1), (98, 1), (1, 16), (98, 16)): i.px(x, y, sh(METAL, 1.4))
    for y, row in enumerate(ikona):
        for x, z in enumerate(row):
            if z == "#":
                brzeg = any(not (0 <= x + a < 13 and 0 <= y + b < 11) or ikona[y + b][x + a] != "#" for a, b in ((1, 0), (0, 1)))
                i.px(3 + x, 3 + y, sh(kolor, .65) if brzeg and ikona is not BIEG else kolor)
    if ikona is SERCE: i.rect(5, 5, 6, 6, sh(kolor, 1.7))
    elif ikona is BATERIA:
        i.rect(7, 3, 11, 3, METAL); i.rect(6, 5, 6, 12, sh(kolor, 1.4))
        for x, y in ((10, 5), (9, 6), (9, 7), (8, 8), (9, 8), (10, 8), (11, 8), (10, 9), (10, 10), (9, 11)): i.px(x, y, GUMA)      # blyskawica
    return i.im.crop((0, 0, 100, 18))
def wypelnienie(kolor):
    im = Image.new("RGBA", (78, 8))
    for x in range(78):
        for y in range(8): im.putpixel((x, y), sh(kolor, [1.45, 1.2, 1.05, 1, 1, .9, .78, .62][y] * (.72 if x % 20 == 19 else 1)))
    return im

CYFRY = {"0": "01110 11011 11011 11011 11011 11011 01110", "1": "00110 01110 00110 00110 00110 00110 01111", "2": "11110 00011 00011 01110 11000 11000 11111",
 "3": "11110 00011 00011 01110 00011 00011 11110", "4": "11011 11011 11011 11111 00011 00011 00011", "5": "11111 11000 11110 00011 00011 11011 01110",
 "6": "01110 11000 11000 11110 11011 11011 01110", "7": "11111 00011 00011 00110 00110 01100 01100", "8": "01110 11011 11011 01110 11011 11011 01110",
 "9": "01110 11011 11011 01111 00011 00011 01110", "%": "11001 11001 00010 00100 01000 10011 10011"}
def cyfry():
    """czcionka obrazkowa: 11 znakow 0-9 i %, kazdy 7x9 z ciemnym obrysem"""
    im = Image.new("RGBA", (77, 9))
    for n, z in enumerate(CYFRY.values()):
        p = {(x + 1, y + 1) for y, row in enumerate(z.split()) for x, v in enumerate(row) if v == "1"}
        for x in range(7):
            for y in range(9):
                if (x, y) in p: im.putpixel((n * 7 + x, y), C("#e6e2d2"))
                elif any((x + a, y + b) in p for a in (-1, 0, 1) for b in (-1, 0, 1)): im.putpixel((n * 7 + x, y), C("#141618"))
    return im

MALE = "111101101101111 010110010010111 111001111100111 111001111001111 101101111001001 111100111001111 111100111101111 111001010010010 111101111101111 111101111001111".split()
def ekwipunek():
    """10 przegrodek 24x24 co 26 px, pod kazda numer klawisza"""
    i = Item(9, 2, 203); i.box(0, 0, 263, 35, C("#5f6a62"), 1); i.rust(8, 7); i.grime(6, 16)
    for n in range(10):
        x = 3 + n * 26; i.rect(x - 1, 2, x + 24, 27, sh(C("#5f6a62"), .8)); i.rect(x, 3, x + 23, 26, C("#1d1f21", 215))
        for k, v in enumerate(MALE[(n + 1) % 10]):
            if v == "1": i.px(x + 10 + k % 3, 29 + k // 3, C("#d5d0bd"))
    for x, y in ((1, 1), (262, 1), (1, 34), (262, 34)): i.px(x, y, sh(METAL, 1.4))
    return i.im.crop((0, 0, 264, 36))
def klawisz_e():
    i = Item(1, 1, 204); j = C("#d5d0bd"); i.rect(1, 0, 14, 16, GUMA); i.rect(0, 1, 15, 15, GUMA)
    i.rect(1, 1, 14, 15, sh(j, .55)); i.rect(1, 1, 14, 12, j); i.rect(2, 1, 13, 1, sh(j, 1.25)); i.rect(1, 12, 14, 12, sh(j, .8))
    i.rect(5, 3, 6, 10, GUMA); [i.rect(5, y, 10 - (y == 6), y + (y != 6), GUMA) for y in (3, 6, 9)]
    return i.im.crop((0, 0, 16, 17))

ekwipunek().save(f"{OUT}/ekwipunek.png"); klawisz_e().save(f"{OUT}/klawisz_e.png")
ramka(SERCE, C("#a8322c"), 201).save(f"{OUT}/ramka_zdrowie.png"); ramka(BATERIA, C("#b39a3c"), 202).save(f"{OUT}/ramka_bateria.png")
ramka(BIEG, C("#8fb56a"), 205).save(f"{OUT}/ramka_stamina.png"); wypelnienie(C("#6f9a4a")).save(f"{OUT}/pasek_stamina.png")
wypelnienie(C("#a8322c")).save(f"{OUT}/pasek_zdrowie.png"); wypelnienie(C("#b39a3c")).save(f"{OUT}/pasek_bateria.png"); cyfry().save(f"{OUT}/cyfry.png")
