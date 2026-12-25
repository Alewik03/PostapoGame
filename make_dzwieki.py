"""Glos potwora zrobiony z niczego (synteza: struny glosowe + szum + rezonans gardla). Uzycie: python make_dzwieki.py music/Potwor"""
import sys, os, wave
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
OUT = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(OUT, exist_ok=True)
FS = 44100
def krzywa(t, *p): return np.interp(t / t[-1], [a for a, _ in p], [b for _, b in p])
def pasmo(x, lo, hi, n=2): return sosfilt(butter(n, [lo, hi], "band", fs=FS, output="sos"), x)
def dolny(x, f, n=2): return sosfilt(butter(n, f, "low", fs=FS, output="sos"), x)
def gladki(r, n, f):
    """wolno blądząca losowa linia (-1..1)"""
    k = max(4, int(n / FS * f) + 3); return np.interp(np.linspace(0, k - 1, n), np.arange(k), r.uniform(-1, 1, k))
def gardlo(x, formanty):
    """rezonans gardla; kazdy formant = (krzywa Hz, szerokosc wzgledna, sila), liczone blokami"""
    B, H = 2048, 512; w = np.hanning(B); x = np.pad(x, (B, B)); y = np.zeros(len(x)); f = np.fft.rfftfreq(B, 1 / FS)
    for i in range(0, len(x) - B, H):
        g = .03 * np.ones(len(f)); j = max(0, min(i - B // 2, len(x) - 2 * B - 1))
        for c, s, a in formanty: c = c[min(j, len(c) - 1)]; g += a / (1 + ((f - c) / (c * s)) ** 2)
        y[i:i + B] += np.fft.irfft(np.fft.rfft(x[i:i + B] * w) * g) * w
    return y[B:-B]
def koniec(x, szczyt=.9, wej=.01, wyj=.05):
    a, b = int(wej * FS), int(wyj * FS); x = x - x.mean(); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x / np.abs(x).max() * szczyt
def poglos(x, dl, ciemny, udzial, echa=(), seed=1):
    r = np.random.default_rng(seed); n = int(dl * FS); ir = r.normal(size=n) * 10 ** (-3 * np.arange(n) / n); ir = dolny(ir, ciemny); ir[:int(.03 * FS)] *= .2
    ir /= np.sqrt((ir ** 2).sum()); mokry = fftconvolve(x, ir); s = np.pad(x, (0, n - 1)); y = s * (1 - udzial) + mokry * udzial
    for op, g in echa:
        k = int(op * FS); y[k:] += dolny(np.pad(x, (0, n - 1))[:-k], ciemny * .8) * g
    return y

def charczenie(seed, dl, ton):
    """rzezenie: pojedyncze, nierowne klapniecia strun plus mokry oddech"""
    r = np.random.default_rng(seed); n = int(dl * FS); t = np.arange(n) / FS
    imp = np.zeros(n); p = 0.
    f0 = krzywa(t, (0, ton * .8), (.35, ton * 1.15), (1, ton * .6)) * (1 + .15 * gladki(r, n, 6))
    while p < n - 400:
        i = int(p); imp[i] += r.uniform(.4, 1); 
        if r.random() < .35: imp[i + r.integers(60, 380)] += r.uniform(.2, .6)              # podwojne klapniecie
        p += FS / f0[i] * r.uniform(.75, 1.35)
    puls = fftconvolve(imp, np.exp(-np.arange(900) / 130))[:n]; drg = fftconvolve(imp, np.exp(-np.arange(2500) / 700))[:n]
    szum = r.normal(size=n); zrodlo = dolny(puls, 2600) * 1.6 + szum * drg * .30 + pasmo(szum, 500, 5000) * .05
    a = 1 + .12 * gladki(r, n, 3); y = gardlo(zrodlo, [(330 * a, .22, 1.), (780 * a, .16, .75), (1750 * a, .12, .35), (3100 * a, .12, .16)])
    y += pasmo(y * np.sin(2 * np.pi * 31 * t), 60, 1200) * .8                                 # nizszy, chropowaty cien glosu
    env = krzywa(t, (0, 0), (.12, .8), (.4, 1), (.75, .65), (1, 0)) * (1 + .25 * gladki(r, n, 9)); y = np.tanh(y / np.abs(y).max() * 3.2) * env
    return koniec(poglos(y, .5, 2500, .22, seed=seed))
def wrzask(seed, dl, ton, nizej=.5):
    """krzyk: rozdarty glos kilku strun naraz, przesterowany"""
    r = np.random.default_rng(seed); n = int(dl * FS); t = np.arange(n) / FS; y0 = np.zeros(n)
    linia = krzywa(t, (0, .45), (.1, .95), (.3, 1.12), (.6, 1.), (.85, .78), (1, .45)) * (1 + .035 * gladki(r, n, 14) + .02 * np.sin(2 * np.pi * 7 * t))
    for m, g in ((1, 1.), (1.012, .7), (nizej, .8), (1.49, .35)):
        f = ton * m * linia * (1 + .03 * gladki(r, n, 40)); ph = np.cumsum(f) / FS; y0 += g * (2 * (ph % 1) - 1 + .5 * np.sign(np.sin(2 * np.pi * ph)))
    rw = 1 + .55 * np.sign(np.sin(2 * np.pi * np.cumsum(62 + 22 * gladki(r, n, 8)) / FS)) * krzywa(t, (0, 1), (.25, .35), (.6, .7), (1, 1))      # "rwanie" glosu
    szum = r.normal(size=n); zrodlo = np.tanh(y0 * rw * .8) + pasmo(szum, 900, 8000) * krzywa(t, (0, .5), (.3, .45), (1, 1.1)) * rw
    o = krzywa(t, (0, .7), (.2, 1.15), (.65, 1.05), (1, .75)); y = gardlo(zrodlo, [(820 * o, .2, 1.), (1450 * o, .14, .85), (2900 * o, .12, .7), (4300 * o, .12, .35)])
    y = np.tanh(y / np.abs(y).max() * 4.5) * krzywa(t, (0, 0), (.05, .9), (.3, 1), (.7, .85), (1, 0)) * (1 + .12 * gladki(r, n, 18))
    return y
def poscig(seed, dl, ton, nizej): return koniec(poglos(wrzask(seed, dl, ton, nizej), .9, 4200, .28, seed=seed), wyj=.2)
def daleki(seed, dl, ton):
    """ten sam glos, ale stlumiony scianami, z dlugim poglosem i odbiciami od korytarzy"""
    y = dolny(wrzask(seed, dl, ton, .5), 1300); y = sosfiltfilt(butter(1, 140, "high", fs=FS, output="sos"), y)
    return koniec(poglos(y, 5., 1100, .72, ((.42, .42), (.88, .26), (1.37, .15)), seed), .8, .08, 1.2)

Z = {"charczenie_1": charczenie(1, 1.7, 52), "charczenie_2": charczenie(2, 2.4, 43), "charczenie_3": charczenie(3, 1.2, 66), "charczenie_4": charczenie(4, 2.9, 38),
     "poscig_1": poscig(11, 1.7, 430, .5), "poscig_2": poscig(12, 1.2, 560, .5), "poscig_3": poscig(13, 2.1, 360, .667), "poscig_4": poscig(14, .9, 480, .5),
     "daleki_1": daleki(21, 2.3, 330), "daleki_2": daleki(22, 3., 255), "daleki_3": daleki(23, 1.7, 400)}
for n, y in Z.items():
    with wave.open(f"{OUT}/potwor_{n}.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(FS); w.writeframes((y * 32767).astype("<i2").tobytes())
