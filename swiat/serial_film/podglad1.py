#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd ruchu odcinka na samym procesorze, gdy karta graficzna jest zajęta: małe klatki co kilka i tablica na każde ujęcie.

    ODC=3 python -B swiat/serial_film/podglad1.py <katalog> [--co 3] [--naraz 2] [--watki 2] [--rozm 216x384] [--probki 6] [--gest 0.25] [ujęcie[:kl,kl…] …]
Najniższy priorytet, bez kolejki karty; nowy Blender czeka, gdy wolnej pamięci jest mniej niż 2,5 GB. Klatki: <katalog>/uNN/0001.png,
tablice: <katalog>/ruch_uNN.jpg. Gotowych klatek nie liczy drugi raz (po zmianie ujęcia trzeba usunąć jego folder); podane klatki liczy zawsze.
"""
import ctypes
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np

TU = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get("BLENDER_EXE", r"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe")
ODC = os.environ.get("ODC", "1")
A = sys.argv[1:]


def op(n, d):
    if n in A:
        i = A.index(n)
        w = A[i + 1]
        del A[i:i + 2]
        return w
    return d


CO, NARAZ, WATKI, ROZM, PROBKI, GEST = op("--co", "3"), int(op("--naraz", "2")), op("--watki", "2"), op("--rozm", "216x384"), op("--probki", "6"), op("--gest", "0.25")
RAM, KOL, JASNO = float(op("--ram", "2.5")), int(op("--kol", "9")), float(op("--gamma", "0.75"))


def wolne():
    """Wolna pamięć w GB."""
    class MS(ctypes.Structure):
        _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tot", ctypes.c_ulonglong), ("av", ctypes.c_ulonglong)] + [(c, ctypes.c_ulonglong) for c in "abcde"]
    m = MS()
    m.l = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.av / 2 ** 30


def licz(q):
    u, _, kl = q.partition(":")
    while wolne() < RAM:
        time.sleep(10)
    t0 = time.time()
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-t", WATKI, "--python-exit-code", "1", "--python", os.path.join(TU, "odcinek%s.py" % ODC), "--", u, KAT]
                       + (["--klatki", kl] if kl else ["--co", CO]) + ["--rozm", ROZM, "--probki", PROBKI, "--gest", GEST, "--bez-rozmycia"],
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, BC_PROCESOR="1", PYTHONIOENCODING="utf-8"), creationflags=0x08000040)
    w = r.stdout.decode("utf-8", "replace")
    m = re.search(r"ujęcie \d+: (\d+) klatek", w)
    return "ujęcie %s: %s klatek, %.0f s, %s%s" % (u, m.group(1) if m else "0", time.time() - t0, time.strftime("%H:%M"), "  BŁĄD\n" + w[-900:] if r.returncode else "")


def tablica(kd):
    ob = []
    for p in sorted(os.listdir(kd)):
        a = cv2.imdecode(np.fromfile(os.path.join(kd, p), np.uint8), cv2.IMREAD_COLOR) if re.fullmatch(r"\d{4}\.png", p) else None
        if a is not None:
            a = np.clip(255 * (a / 255.0) ** JASNO, 0, 255).astype(np.uint8)
            cv2.putText(a, "%s:%d" % (os.path.basename(kd)[1:], int(p[:4])), (5, 17), 0, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
            ob.append(a)
    if ob:
        w = [np.hstack(ob[i:i + KOL] + [np.zeros_like(ob[0])] * (KOL - len(ob[i:i + KOL]))) for i in range(0, len(ob), KOL)]
        cv2.imencode(".jpg", np.vstack(w), [1, 86])[1].tofile(os.path.join(KAT, "ruch_%s.jpg" % os.path.basename(kd)))


def kolejnosc():
    s = open(os.path.join(TU, "odcinek%s.py" % ODC), encoding="utf-8").read()
    m = re.search(r"^KOLEJNOSC = \[([\d, ]+)\]", s, re.M)
    if m:
        return m.group(1).replace(" ", "").split(",")
    return [str(q) for q in sorted({int(x) for x in re.findall(r"^def u(\d+)\(", s, re.M)})]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    KAT = os.path.abspath(A[0])
    os.makedirs(KAT, exist_ok=True)
    with ThreadPoolExecutor(NARAZ) as ex:
        for w in ex.map(licz, A[1:] or kolejnosc()):
            print(w, flush=True)
    for d in sorted(os.listdir(KAT)):
        if re.fullmatch(r"u\d\d", d):
            tablica(os.path.join(KAT, d))
    print("tablice gotowe", time.strftime("%H:%M"))
