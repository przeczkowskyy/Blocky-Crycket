# -*- coding: utf-8 -*-
"""Składa dźwięki strzałów z kotkiem: obróbka pojedynczych plików i gotowa ścieżka na każdy strzał.

    python swiat/strzaly_dzwiek/miks.py                 # wszystko
    python swiat/strzaly_dzwiek/miks.py sonic czas      # wybrane strzały (pojedynek: obrona gol)

Wejście: `oryginaly/*.wav` (z `pobierz.py`), kiedy co gra: `kiedy.py` i `kiedy_pojedynek.py` (czasy z kodu animacji).
Wynik: `sciezki/<strzał>.ogg` i `podglad/<strzał>.wav` (do filmu). Ścieżka ma dokładnie długość pętli strzału,
a ogony z końca wchodzą w początek, więc można ją grać w kółko razem z animacją.

Obróbka: atak dosunięty do chwili zdarzenia, dół poniżej 35 Hz obcięty, a niskie uderzenia dostają wyższe składowe,
bo głośnik telefonu nie gra poniżej ok. 200 Hz.
"""
import pathlib
import subprocess
import sys
import wave
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d

import kiedy
import kiedy_fala
import kiedy_klebek
import kiedy_pojedynek

TU = pathlib.Path(__file__).resolve().parent
SR = 48000
CEL_LUFS = -15.0  # wszystkie strzały tak samo głośne
STRZALY = {**kiedy.STRZALY, **kiedy_pojedynek.STRZALY, **kiedy_fala.STRZALY, **kiedy_klebek.STRZALY}


def wczytaj(nazwa):
    with wave.open(str(TU / "oryginaly" / f"{nazwa}.wav")) as w:
        assert w.getframerate() == SR and w.getsampwidth() in (2, 3), (nazwa, w.getparams())
        b = w.readframes(w.getnframes())
        if w.getsampwidth() == 2:
            x = np.frombuffer(b, "<i2") / 32768
        else:  # 24 bity: dopisany pusty najmłodszy bajt daje zwykłe 32 bity
            c = np.zeros((len(b) // 3, 4), np.uint8)
            c[:, 1:] = np.frombuffer(b, np.uint8).reshape(-1, 3)
            x = c.view("<i4")[:, 0] / 2147483648
        return x.reshape(-1, w.getnchannels()).mean(1)


def filtr(x, rodzaj, f, rzad=2):
    return signal.sosfilt(signal.butter(rzad, f, rodzaj, fs=SR, output="sos"), x)


def obwiednia(x, okno=0.01):
    n = max(1, int(SR * okno))
    return np.sqrt(np.maximum(0, signal.fftconvolve(x ** 2, np.ones(n) / n, "same")))


def glosnosc(x):
    """Najgłośniejsze 100 ms po filtrze zbliżonym do ucha (góra +4 dB, dół obcięty), w dB."""
    y = filtr(x, "highpass", 90) + 0.6 * filtr(x, "highpass", 1500)
    return 20 * np.log10(obwiednia(y, 0.1).max() + 1e-9)


def dzwiek(nazwa, od=None, do=None, tempo=1.0, wspak=False, cieplo=0.0, gora=0.0, dol=35, wejscie=0.002, wyjscie=0.06, slizg=None, zwarcie=1.0, sala=0.0, wytnij=None, **_):
    """Jeden dźwięk po obróbce: próbki o wyrównanej głośności i miejsce ataku (s)."""
    x = wczytaj(nazwa)
    if wytnij:  # skraca przerwę między sylabami: 20 ms przenikania w miejscu cięcia
        a, b, k = int(wytnij[0] * SR), int(wytnij[1] * SR), int(0.02 * SR)
        p = np.linspace(0, 1, k)
        x, do = np.concatenate([x[:a], x[a:a + k] * (1 - p) + x[b:b + k] * p, x[b + k:]]), do - (b - a) / SR if do else do
    x = x[int((od or 0) * SR): int(do * SR) if do else None]
    if wspak:
        x = x[::-1]
    if tempo != 1.0:  # szybciej = wyżej, jak na taśmie
        n = int(len(x) / tempo)
        x = np.interp(np.arange(n) * tempo, np.arange(len(x)), filtr(x, "lowpass", 20000 / tempo) if tempo > 1 else x)
    if zwarcie != 1.0:  # szybciej bez zmiany wysokości głosu
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={zwarcie}",
                                          "-f", "f64le", "-"], input=x.tobytes(), capture_output=True, check=True).stdout).copy()
    if slizg:  # ton jedzie w górę: prędkość odtwarzania rośnie od pierwszej do drugiej wartości
        n = int(len(x) / np.mean(slizg))
        x = np.interp(np.cumsum(np.linspace(*slizg, n)), np.arange(len(x)), x)
    x = filtr(x, "highpass", dol)
    if cieplo:  # z niskiego uderzenia robi składowe 100–900 Hz, słyszalne na telefonie
        n = filtr(x, "lowpass", 220)
        n = np.tanh(6 * n / (abs(n).max() + 1e-9)) * obwiednia(n, 0.03) * 1.4
        x = x * (1 - 0.35 * cieplo) + cieplo * filtr(filtr(n, "highpass", 110), "lowpass", 1400)
    if gora:
        x = x + gora * filtr(x, "highpass", 900)
    if sala:  # krótki pogłos dużej areny
        t = np.arange(int(0.9 * SR)) / SR
        echo = filtr(np.random.default_rng(7).standard_normal(len(t)) * np.exp(-t / 0.16) * (t > 0.018), "bandpass", (250, 5000))
        mokry = signal.fftconvolve(np.concatenate([x, np.zeros(len(t))]), echo)[: len(x) + len(t)]
        x = np.concatenate([x, np.zeros(len(t))]) / abs(x).max() + sala * mokry / abs(mokry).max()
    e = obwiednia(x)
    prog = e > 0.10 * e.max()
    atak = max(0, np.argmax(prog) - int(0.004 * SR))
    koniec = min(len(x), len(x) - np.argmax(e[::-1] > 0.012 * e.max()) + int(0.02 * SR))
    if not wspak and od is None:
        x, atak = x[max(0, atak - int(0.006 * SR)): koniec].copy(), min(atak, int(0.006 * SR))
    else:
        x = x[:koniec].copy()
    a, b = min(len(x), int(wejscie * SR)), min(len(x), int(wyjscie * SR))
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b) ** 1.5
    x *= 10 ** ((-14 - glosnosc(x)) / 20)
    return x, atak / SR


def sciezka(strzal):
    tor = suma(*STRZALY[strzal])
    x = wyrownaj(tor, kiedy.WZMOCNIENIE_DB)
    return wyrownaj(tor, kiedy.WZMOCNIENIE_DB + CEL_LUFS - glosnosc_calosci(x))


def suma(D, lista, uderzenia, pod=None, pod_glosem=kiedy.POD_GLOSEM, przed=0.09, zejscie=0.07):
    """Wszystkie zdarzenia razem, przed ogranicznikiem. `pod`: (od, do) — tam cichnę także pod cudzy okrzyk z innego toru.
    uderzenia: chwile albo (chwila, ile zostaje z reszty); `przed`: ile sekund wcześniej zaczyna się cichnięcie, `zejscie`: ile trwa."""
    obcy = pod
    n = int(round(D * SR))
    tor, glosy, pod = np.zeros((n, 2)), np.zeros((n, 2)), np.zeros(n)
    if obcy:
        pod[int(obcy[0] * SR): int(obcy[1] * SR)] = 1
    pamiec = {}
    for t, nazwa, db, opcje in lista:
        klucz = (nazwa, tuple(sorted(opcje.items(), key=str)))
        if klucz not in pamiec:
            pamiec[klucz] = dzwiek(nazwa, **opcje)
        x, atak = pamiec[klucz]
        pan = opcje.get("pan", 0.0)  # −1 lewo … 1 prawo
        # koniec=True: podany czas to koniec dźwięku (narastanie kończy się równo z uderzeniem)
        start = t - len(x) / SR if opcje.get("koniec") else t - atak
        i = (int(round(start * SR)) + np.arange(len(x))) % n  # ogon z końca pętli wchodzi w początek
        g = np.full(len(x), 10 ** (db / 20))
        for h in uderzenia:  # tuż przed wielkim uderzeniem wszystko, co grało, cichnie i robi mu miejsce
            h, zostaje = h if isinstance(h, tuple) else (h, kiedy.CISZEJ)
            if start + 0.08 < h and not opcje.get("bez_ciszy"):
                g *= 1 - (1 - zostaje) * np.clip((np.arange(len(x)) / SR + start - h + przed) / zejscie, 0, 1)
        k = (pan + 1) * np.pi / 4
        if opcje.get("glos"):  # słowa mają być zrozumiałe: reszta cichnie pod głosem
            np.maximum.at(pod, i, np.minimum(1, obwiednia(x, 0.08) / (0.25 * obwiednia(x, 0.08).max())))
        np.add.at(glosy if opcje.get("glos") or opcje.get("nad") else tor, i, np.stack([x * np.cos(k), x * np.sin(k)], 1) * g[:, None] * np.sqrt(2) * 0.9)
    okno = signal.windows.hann(int(0.16 * SR) | 1)
    pod = signal.fftconvolve(np.tile(pod, 3), okno / okno.sum(), "same")[n: 2 * n]
    return tor * (1 - (1 - pod_glosem) * np.clip(pod, 0, 1))[:, None] + glosy


def glosnosc_calosci(x):
    """Głośność zintegrowana wg BS.1770 (przybliżenie: filtr K, okna 400 ms, dwie bramki)."""
    y = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x, axis=0)
    y = signal.lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], y, axis=0)
    k = np.concatenate([[0], np.cumsum((y ** 2).sum(1))])
    o, h = int(0.4 * SR), int(0.1 * SR)
    m = np.array([(k[i + o] - k[i]) / o for i in range(0, len(y) - o, h)]) + 1e-12
    m = m[-0.691 + 10 * np.log10(m) > -70]
    m = m[10 * np.log10(m) > 10 * np.log10(m.mean()) - 10]
    return -0.691 + 10 * np.log10(m.mean())


def wyrownaj(tor, db, sufit=10 ** (-3.5 / 20)):
    """Łagodny ogranicznik szczytów (kolowo, żeby pętla nie miała szwu) i głośność całości; sufit ma zapas na OGG."""
    tor = tor * 10 ** (db / 20)
    m = int(0.006 * SR) | 1
    szczyt = np.abs(tor).max(1)
    kolo = np.concatenate([szczyt[-SR:], szczyt, szczyt[:SR]])
    potrzeba = np.minimum(1, sufit / np.maximum(maximum_filter1d(kolo, 2 * m + 1), 1e-9))
    okno = signal.windows.hann(2 * m + 1)
    # wolne puszczanie: po uderzeniu głośność wraca przez ok. 120 ms
    zwol = np.exp(-1 / (0.12 * SR))
    g = np.log(potrzeba)
    out = signal.lfilter([1 - zwol], [1, -zwol], g)
    g = np.exp(np.minimum(g, out))
    g = signal.fftconvolve(g, okno / okno.sum(), "same")[SR:-SR]
    return np.clip(tor * g[:, None], -sufit, sufit)


def zapisz(strzal, x):
    (TU / "podglad").mkdir(exist_ok=True)
    (TU / "sciezki").mkdir(exist_ok=True)
    w = TU / "podglad" / f"{strzal}.wav"
    with wave.open(str(w), "wb") as f:
        f.setnchannels(2), f.setsampwidth(2), f.setframerate(SR)
        f.writeframes((x * 32767).round().astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(w), "-c:a", "libvorbis", "-q:a", "6",
                    str(TU / "sciezki" / f"{strzal}.ogg")], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(w), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    konc = r[r.rfind("Summary"):].split()
    return float(konc[konc.index("I:") + 1]), float(konc[konc.index("Peak:") + 1])


def jeden(s):
    x = sciezka(s)
    lufs, tp = zapisz(s, x)
    tel = filtr(x.mean(1), "highpass", 250, 4)
    strata = 20 * np.log10(np.sqrt((tel ** 2).mean()) / np.sqrt((x.mean(1) ** 2).mean()))
    return (f"{s:6} {len(x) / SR:6.2f} s  {lufs:6.1f} LUFS  szczyt {tp:5.1f} dB  szew {np.abs(x[0] - x[-1]).max():.4f}  "
            f"na telefonie zostaje {strata:5.1f} dB  zdarzeń {len(STRZALY[s][1])}")


def main():
    with ProcessPoolExecutor(4) as pula:
        print(*pula.map(jeden, sys.argv[1:] or list(STRZALY)), sep="\n")


if __name__ == "__main__":
    main()
