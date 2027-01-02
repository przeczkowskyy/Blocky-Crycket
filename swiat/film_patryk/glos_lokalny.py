# -*- coding: utf-8 -*-
"""Darmowy polski lektor na własnym komputerze: Supertonic 3 (ONNX, procesor, bez internetu i kredytów).

    python -B swiat/film_patryk/glos_lokalny.py <folder modelu> <folder wav> --glosy M1,M3 [--kwestie a1,a2] [--tekst "..."] [--mnoznik 1.4] [--krokow 16] [--ziarno 1] [--podejsc 4 --ton 128] [--sylab 6.5]

Model: https://huggingface.co/Supertone/supertonic-3 (licencja OpenRAIL-M: wolno użyć w filmie, trzeba oznaczyć, że głos jest z AI). Potrzebne: numpy i onnxruntime.
--mnoznik przyspiesza nagranie razem z wysokością, jak w trendzie „In this town”. Kwestie są w czasy2.py.
--podejsc nagrywa kwestię kilka razy i zostawia tę, której wysokość jest najbliżej --ton (Hz przed przyspieszeniem), żeby lektor brzmiał równo w całym filmie.
--sylab wyrównuje tempo wszystkich kwestii do tylu sylab na sekundę (po przyspieszeniu).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from unicodedata import normalize

import numpy as np
import onnxruntime as ort

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import czasy2 as T

WYJ = 44100


class Lektor:
    def __init__(self, folder, watki=4):
        o = ort.SessionOptions()
        o.intra_op_num_threads = watki
        s = lambda n: ort.InferenceSession(os.path.join(folder, "onnx", n + ".onnx"), sess_options=o, providers=["CPUExecutionProvider"])
        self.f = folder
        self.dp, self.te, self.ve, self.vo = s("duration_predictor"), s("text_encoder"), s("vector_estimator"), s("vocoder")
        c = json.load(open(os.path.join(folder, "onnx", "tts.json"), encoding="utf-8"))
        self.sr = c["ae"]["sample_rate"]
        self.kawalek = c["ae"]["base_chunk_size"] * c["ttl"]["chunk_compress_factor"]
        self.wym = c["ttl"]["latent_dim"] * c["ttl"]["chunk_compress_factor"]
        self.znaki = json.load(open(os.path.join(folder, "onnx", "unicode_indexer.json"), encoding="utf-8"))

    def styl(self, n):
        d = json.load(open(os.path.join(self.f, "voice_styles", n + ".json"), encoding="utf-8"))
        return [np.array(d[k]["data"], np.float32).reshape(1, *d[k]["dims"][1:]) for k in ("style_ttl", "style_dp")]

    def mow(self, tekst, styl, krokow=16, tempo=1.0, ziarno=1):
        ttl, dp = styl
        t = "<pl>" + normalize("NFKD", tekst) + "</pl>"
        ids = np.array([[self.znaki[ord(c)] for c in t]], np.int64)
        tm = np.ones((1, 1, ids.shape[1]), np.float32)
        dl = self.dp.run(None, {"text_ids": ids, "style_dp": dp, "text_mask": tm})[0] / tempo
        emb = self.te.run(None, {"text_ids": ids, "style_ttl": ttl, "text_mask": tm})[0]
        n = int(np.ceil(int(float(dl.max()) * self.sr) / self.kawalek))
        x = np.random.default_rng(ziarno).standard_normal((1, self.wym, n)).astype(np.float32)
        lm = np.ones((1, 1, n), np.float32)
        for k in range(krokow):
            x = self.ve.run(None, {"noisy_latent": x, "text_emb": emb, "style_ttl": ttl, "text_mask": tm, "latent_mask": lm,
                                   "current_step": np.array([k], np.float32), "total_step": np.array([krokow], np.float32)})[0]
        return self.vo.run(None, {"latent": x})[0].reshape(-1)[:int(float(dl.max()) * self.sr)]


def wysokosc(x, sr):
    """Środkowa wysokość głosu w Hz (autokorelacja, zakres 70-330 Hz)."""
    F, n, g = [], int(.045 * sr), .25 * np.sqrt(np.mean(x ** 2))
    for i in range(0, len(x) - n, n // 2):
        w = x[i:i + n] - x[i:i + n].mean()
        if np.sqrt(np.mean(w ** 2)) < g:
            continue
        s = np.fft.irfft(np.abs(np.fft.rfft(w, 2 * n)) ** 2)[:n] / (n - np.arange(n) * .8)
        a, b = int(sr / 330), int(sr / 70)
        k = a + int(np.argmax(s[a:b]))
        if s[k] > .5 * s[0]:
            F.append(sr / k)
    return float(np.median(F)) if F else 0.0


def mowa(x, sr):
    """Długość samej mowy w sekundach, bez ciszy na brzegach."""
    g = np.flatnonzero(np.abs(x) > .03 * np.abs(x).max())
    return (g[-1] - g[0]) / sr


def zapisz(x, sr, plik, q):
    """Przyspieszenie razem z wysokością, lekka kompresja, obcięta cisza na brzegach."""
    f = "asetrate=%d,aresample=%d,highpass=f=80,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=4:release=60:makeup=4dB" % (int(sr * q), WYJ)
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f, "-f", "f32le", "-"],
                                     input=x.astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True).stdout, np.float32).copy()
    g = np.flatnonzero(np.abs(y) > .02 * np.abs(y).max())
    y = y[max(0, g[0] - 300):g[-1] + 1500]
    n = min(300, len(y) // 4)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(WYJ), "-ac", "1", "-i", "-", plik], input=y.tobytes(), check=True)
    return len(y) / WYJ


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model"); p.add_argument("wyjscie"); p.add_argument("--glosy", default="M1"); p.add_argument("--kwestie", default="")
    p.add_argument("--tekst", default=""); p.add_argument("--mnoznik", type=float, default=1.4); p.add_argument("--tempo", type=float, default=1.0)
    p.add_argument("--krokow", type=int, default=16); p.add_argument("--ziarno", type=int, default=1); p.add_argument("--podejsc", type=int, default=1); p.add_argument("--ton", type=float, default=128); p.add_argument("--sylab", type=float, default=0)
    a = p.parse_args()
    os.makedirs(a.wyjscie, exist_ok=True)
    L, glosy, t0 = Lektor(a.model), a.glosy.split(","), time.time()
    teksty = {"probka": a.tekst} if a.tekst else {k: T.KWESTIE[k][1] for k in (a.kwestie.split(",") if a.kwestie else T.KWESTIE)}
    for g in glosy:
        st = L.styl(g)
        for k, t in teksty.items():
            tempo = a.tempo
            if a.sylab:
                cel = (len(re.findall("[aąeęioóuy]+", t.lower())) / a.sylab + .1) * a.mnoznik
                tempo = float(np.clip(mowa(L.mow(t, st, 6, 1.0, a.ziarno), L.sr) / cel, .6, 1.15))
            X = [L.mow(t, st, a.krokow, tempo, a.ziarno + i) for i in range(a.podejsc)]
            H = [wysokosc(x, L.sr) for x in X]
            n = int(np.argmin([abs(np.log2(max(h, 1) / a.ton)) for h in H]))
            dl = zapisz(X[n], L.sr, os.path.join(a.wyjscie, (k if len(glosy) == 1 else g + "_" + k) + ".wav"), a.mnoznik)
            print(g, k, round(dl, 2), "s, tempo", round(tempo, 2), "wysokości", [round(h) for h in H], "wybrane", n + 1, flush=True)
    print("razem", round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    main()
