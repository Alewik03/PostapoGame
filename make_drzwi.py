"""Skrzydla drzwi widziane z gory (32x14, zawias z lewej). Uzycie: python make_drzwi.py Sprites/Drzwi"""
import sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else "Sprites/Drzwi"; os.makedirs(OUT, exist_ok=True); sys.argv = ["x"]
from make_meble import C, sh, METAL, CIEMNY, GUMA, SZKLO, ZIELEN, Item

STAL = C("#8a938c")
def skrzydlo(kolor, seed, zamek=""):
    """skrzydlo z pasem w kolorze klucza; zamek: "", "klucz" albo "kod" (przy wolnym koncu)"""
    i = Item(1, 1, seed); i.box(0, 0, 31, 13, STAL, 0)
    i.rect(2, 5, 29, 8, kolor); i.rect(2, 5, 29, 5, sh(kolor, 1.3)); i.rect(2, 8, 29, 8, sh(kolor, .7))      # pas
    i.rect(6, 2, 15, 3, sh(SZKLO, .8)); i.rect(6, 10, 15, 11, sh(SZKLO, .55)); i.rect(7, 2, 9, 2, sh(SZKLO, 1.4))  # szybki
    i.rust(2, 6); i.grime(2, 9)
    for y in (2, 10): i.rect(1, y, 2, y + 1, CIEMNY)                                                          # zawiasy
    if zamek == "klucz":
        i.rect(20, 2, 28, 11, GUMA); i.rect(21, 3, 27, 10, C("#b08d3e")); i.rect(21, 3, 27, 3, C("#dcb95c")); i.rect(21, 10, 27, 10, C("#7a6028"))
        i.rect(23, 5, 25, 6, GUMA); i.rect(24, 5, 24, 8, GUMA)
    elif zamek == "kod":
        i.rect(19, 1, 29, 12, GUMA); i.rect(20, 2, 28, 11, CIEMNY); i.rect(21, 3, 25, 4, C("#143a22")); i.rect(27, 3, 27, 4, C("#e0483c"))
        for x in (21, 24, 27):
            for y in (6, 8, 10): i.rect(x, y, x + (x < 27), y, C("#c9c7b8"))
        i.px(22, 3, ZIELEN); i.px(24, 3, ZIELEN)
    else: i.rect(22, 3, 28, 4, sh(METAL, 1.35)); i.rect(22, 9, 28, 10, sh(METAL, .8))                          # uchwyt
    return i.im.crop((0, 0, 32, 14))

for n, (nazwa, k, z) in enumerate((("czerwone", "#a8322c", "klucz"), ("zolte", "#c9a83a", "klucz"), ("kod", "#3f6f78", "kod"))):
    skrzydlo(C(k), 401 + n, z).save(f"{OUT}/drzwi_{nazwa}_zamek.png"); skrzydlo(C(k), 411 + n).save(f"{OUT}/drzwi_{nazwa}.png")
