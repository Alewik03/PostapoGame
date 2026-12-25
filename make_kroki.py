"""Kroki gracza na kafelkach. Uzycie: python make_kroki.py music/Kroki [twarde|gumowe|ciezkie]
Tylko krotkie, mocno stlumione uderzenia i szum: zadnych tonow, bo one brzmia jak blacha."""
import sys, os, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
FS = 44100
def filtr(x, f, typ, n=1): return sosfilt(butter(n, f, typ, fs=FS, output="sos"), x)
def obw(n, t0, atak, zanik):
    t = np.arange(n) / FS - t0; return np.where(t < 0, 0, np.minimum(np.maximum(t, 0) / atak, 1) * np.exp(-np.maximum(t - atak, 0) / zanik))
def szum(r, n, lo, hi): return filtr(filtr(r.normal(size=n), lo, "high"), hi, "low", 2)
def cialo(r, n, t0, dl, lo, hi):
    """gluche 'tup': jedno pchniecie w podloge (pol fali), bez drgan po nim"""
    y = np.zeros(n); i = int(t0 * FS); m = int(dl * FS); y[i:i + m] = np.sin(np.pi * np.arange(m) / m) ** 2 * r.uniform(.9, 1.1); y = filtr(filtr(y, lo, "high"), hi, "low", 2); return y / np.abs(y).max()
def kontakt(r, n, t0, b, sila):
    """but styka sie z plytka: gluche tup + suchy stuk podeszwy + krotki trzask twardej powierzchni"""
    y = cialo(r, n, t0, b["tup_dl"] * r.uniform(.85, 1.2), 170, 650) * b["tup"]
    for k in range(3):                                                    # podeszwa nie dotyka calej plytki naraz
        t = t0 + (0 if k == 0 else r.uniform(.002, .011)); g = 1 if k == 0 else r.uniform(.25, .6)
        y += szum(r, n, 260 * r.uniform(.85, 1.2), 1500 * r.uniform(.8, 1.25)) * obw(n, t, b.get("atak", .0007), b["stuk_t"] * r.uniform(.8, 1.25)) * b["stuk"] * g
        y += szum(r, n, 1500 * r.uniform(.85, 1.2), b["jasnosc"] * r.uniform(.85, 1.15)) * obw(n, t, .0003, .0022 * r.uniform(.8, 1.4)) * b["trzask"] * g
    return y * sila
def szur(r, n, t0, dl, lo, hi):
    """podeszwa sunie po plytce (nierowno, z zacieciami)"""
    t = (np.arange(n) / FS - t0) / dl; k = max(4, int(n / FS * 90)); e = np.where((t > 0) & (t < 1), np.sin(np.pi * np.clip(t, 0, 1)), 0) * np.interp(np.linspace(0, k - 1, n), np.arange(k), r.uniform(.15, 1, k)); return szum(r, n, lo, hi) * e
def pokoj(r, x, ile):
    """rozmyte echo korytarza; za kazdym razem inne, zeby nie bylo stalego 'dzwonka'"""
    n = int(.42 * FS); t = np.arange(n) / FS; ir = filtr(r.normal(size=n), 900, "low") * np.exp(-t / .075) + .45 * filtr(filtr(r.normal(size=n), 900, "high"), 3600, "low") * np.exp(-t / .045)
    ir *= np.clip((t - .004) / .012, 0, 1); return x + fftconvolve(x, ir / np.sqrt((ir ** 2).sum()))[:len(x)] * ile
BUTY = {"twarde":  dict(tup=.42, tup_dl=.0042, stuk=1.5, stuk_t=.0095, trzask=.95, jasnosc=7000, szur=.045),
        "gumowe":  dict(tup=.46, tup_dl=.0050, stuk=1.35, stuk_t=.0130, trzask=.26, jasnosc=4200, szur=.080),
        "ciezkie": dict(tup=.62, tup_dl=.0055, stuk=1.5, stuk_t=.0150, trzask=.50, jasnosc=5200, szur=.060)}
def chod(r, b):
    n = int(.5 * FS); d = r.uniform(.085, .125)
    y = kontakt(r, n, .006, b, 1) + kontakt(r, n, .006 + d, dict(b, tup=b["tup"] * .5, trzask=b["trzask"] * .7), r.uniform(.28, .5)) + szur(r, n, .02, d + .03, 700, 3800) * b["szur"] * r.uniform(.5, 1.3)
    return pokoj(r, y, .16)
def sprint(r, b):
    n = int(.45 * FS); b = dict(b, tup=b["tup"] * 1.35, stuk=b["stuk"] * 1.2, stuk_t=b["stuk_t"] * 1.25, trzask=b["trzask"] * 1.15)
    y = kontakt(r, n, .005, b, 1) + kontakt(r, n, .005 + r.uniform(.013, .026), b, r.uniform(.45, .75)) + szur(r, n, .05, r.uniform(.05, .09), 900, 4800) * b["szur"] * r.uniform(1.6, 3)
    return pokoj(r, y, .24)
def kucanie(r, b):
    n = int(.5 * FS); d = r.uniform(.14, .19); b = dict(b, atak=.006, tup=b["tup"] * .5, tup_dl=b["tup_dl"] * 1.05, stuk=b["stuk"] * .5, trzask=b["trzask"] * .05)
    y = kontakt(r, n, .01, b, .7) + kontakt(r, n, .01 + d, b, r.uniform(.35, .55)) + szur(r, n, .02, d + .06, 500, 2600) * b["szur"] * r.uniform(1.2, 2)
    return pokoj(r, y, .10)
def glosnosc(y):
    """odczuwana glosnosc najglosniejszych 50 ms (krzywa A)"""
    f = np.fft.rfftfreq(len(y), 1 / FS); f2 = f ** 2 + 1e-9; A = 1.259 * 12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2)); a = np.fft.irfft(np.fft.rfft(y) * A, len(y)); return np.sqrt(np.convolve(a ** 2, np.ones(2205) / 2205, "same").max())
def koniec(y, cel):
    y = filtr(y, 85, "high", 2); b = int(.09 * FS); y[-b:] *= np.linspace(1, 0, b) ** 2; y = y / glosnosc(y) * cel; return np.where(np.abs(y) > .6, np.sign(y) * (.6 + .35 * np.tanh((np.abs(y) - .6) / .35)), y)
ZESTAW = (("chod", chod, 8, .115), ("sprint", sprint, 8, .15), ("kucanie", kucanie, 6, .10))
def zestaw(but): return {n: [koniec(fn(np.random.default_rng([j, i, 5]), BUTY[but]), cel) for i in range(ile)] for j, (n, fn, ile, cel) in enumerate(ZESTAW)}
def zapisz(plik, y):
    with wave.open(plik, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(FS); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for n, L in zestaw(sys.argv[2] if len(sys.argv) > 2 else "twarde").items():
        for i, y in enumerate(L): zapisz(f"{out}/krok_{n}_{i + 1}.wav", y)
