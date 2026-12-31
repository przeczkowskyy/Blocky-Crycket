# -*- coding: utf-8 -*-
"""Render odcinka partiami klatek: kartą graficzną mogą się dzielić inne sesje (wspólna blokada gpu_lock w blender.py).

    ODC=4 python -B kolejka.py <katalog klatek> [--partia 30] [--przerwa 8] [--probki 28] [--ostre 36:1,21,5] [--tylko 21,3] [--rozm 1080x1920]
                               [--gdy-wolny 5] [--ram 3]

Liczy brakujące klatki w kolejności filmu, po --partia na jedno uruchomienie Blendera; klatkę do powtórki wystarczy skasować.
Między partiami:
  * --przerwa sekund: wtedy wchodzi sesja, która czeka na blokadę,
  * plik „<katalog klatek>.STOP” wstrzymuje do odwołania (do skasowania pliku),
  * plik %TEMP%\\studio_play.flag, czyli próba Play w Studio, wstrzymuje najwyżej na 6 minut od ostatniego zapisu pliku
    (dłuższa próba dotyka go co parę minut; flaga zostawiona po przerwanej próbie nie zatrzymuje renderu na długo),
  * --gdy-wolny N: liczy tylko wtedy, gdy od N minut nikt nie ruszył myszy ani klawiatury. Z małą partią (12 klatek, ok. minuty)
    render można zostawić na dzień: ustępuje człowiekowi, gdy ten siada do komputera, i sam wraca.
  * --ram N: partia rusza dopiero, gdy wolne jest N GB pamięci (30.12.2026: Studio na 7 GB i render zawiesiły komputer).
Każda partia bierze aktualny skrypt odcinka z dysku, więc dalsze ujęcia wolno poprawiać w trakcie renderu.
"""
import ast
import importlib
import os
import re
import subprocess
import sys
import tempfile
import time

TU = os.path.dirname(os.path.abspath(__file__))
ODC = os.environ.get("ODC", "4")
A = sys.argv[1:]
FLAGA = os.path.join(tempfile.gettempdir(), "studio_play.flag")
opcja = lambda n, d: A[A.index(n) + 1] if n in A else d


def plan():
    """[(ujęcie, liczba klatek, przesunięcie numerów, katalog)] w kolejności filmu; bez Blendera, z tekstu skryptu odcinka."""
    s = open(os.path.join(TU, "odcinek%s.py" % ODC), encoding="utf-8").read()
    wez = lambda n: ast.literal_eval(re.search(r"^%s = (\{.*?\}|\[.*?\])\s*$" % n, s, re.S | re.M).group(1))
    czesci, kolej = wez("CZESCI"), wez("KOLEJNOSC")
    c = importlib.import_module("czasy" + ODC)
    uj = {n: (a, b) for n, a, b, *_ in c.UJECIA}
    kl = lambda t: int(round(t * 24))
    w = []
    for nr in kolej:
        kn, od, do = czesci.get(nr) or (nr, *uj[nr])
        w.append((nr, kl(do) - kl(od), kl(od) - kl(uj[kn][0]), kn))
    return w


def bez_ruchu():
    """Minuty od ostatniego ruchu myszy albo klawiatury (tylko Windows)."""
    if os.name != "nt":
        return 1e9
    import ctypes

    class Ostatni(ctypes.Structure):
        _fields_ = [("rozmiar", ctypes.c_uint), ("chwila", ctypes.c_uint)]
    o = Ostatni(ctypes.sizeof(Ostatni), 0)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(o))
    return ((ctypes.windll.kernel32.GetTickCount() - o.chwila) & 0xFFFFFFFF) / 60000.0


def wolna_pamiec():
    """Wolna pamięć w GB (tylko Windows)."""
    if os.name != "nt":
        return 1e9
    import ctypes

    class Stan(ctypes.Structure):
        _fields_ = [("rozmiar", ctypes.c_ulong), ("zajete", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("razem", "wolne", "strony", "wstron", "wirt", "wwirt", "roz")]
    m = Stan(ctypes.sizeof(Stan))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.wolne / 2 ** 30


def poczekaj(kat):
    while os.path.exists(kat + ".STOP"):
        time.sleep(5)
    ile, t = float(opcja("--gdy-wolny", "0")), time.time()
    while ile and bez_ruchu() < ile:
        time.sleep(10)
    if time.time() - t > 5:
        print(time.strftime("%H:%M:%S"), "czekałem %d s, bo ktoś używał komputera" % (time.time() - t), flush=True)
    gb, t = float(opcja("--ram", "0")), time.time()
    while gb and wolna_pamiec() < gb:
        time.sleep(15)
    if time.time() - t > 5:
        print(time.strftime("%H:%M:%S"), "czekałem %d s na wolną pamięć" % (time.time() - t), flush=True)
    t = time.time()
    while os.path.exists(FLAGA) and time.time() - os.path.getmtime(FLAGA) < 360:
        time.sleep(3)
    if time.time() - t > 5:
        print(time.strftime("%H:%M:%S"), "czekałem %d s na próbę w Studio" % (time.time() - t), flush=True)


def main():
    kat, partia, przerwa = os.path.abspath(A[0]), int(opcja("--partia", "30")), float(opcja("--przerwa", "8"))
    ostre, _, lista = opcja("--ostre", "36:").partition(":")
    ostre_uj = {int(q) for q in lista.split(",") if q}
    tylko = [int(q) for q in opcja("--tylko", "").split(",") if q]
    P = plan()
    P = [next(p for p in P if p[0] == n) for n in tylko] if tylko else P
    print("%d ujęć, %d klatek" % (len(P), sum(p[1] for p in P)), flush=True)
    zle = 0
    for nr, N, przes, kn in P:
        plik = lambda k: os.path.join(kat, "u%02d" % kn, "%04d.png" % (k + przes))
        brak = lambda: [k for k in range(1, N + 1) if not (os.path.exists(plik(k)) and os.path.getsize(plik(k)) > 5000)]
        while brak():
            poczekaj(kat)
            b = brak()[:partia]
            t = time.time()
            r = subprocess.run([sys.executable, "-B", os.path.join(TU, "blender.py"), "odcinek%s.py" % ODC, str(nr), kat, "--klatki", ",".join(map(str, b)),
                                "--rozm", opcja("--rozm", "1080x1920"), "--probki", ostre if nr in ostre_uj else opcja("--probki", "28"), "--gest", opcja("--gest", "1.0")],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
            zostalo = len(set(b) & set(brak()))
            print(time.strftime("%H:%M:%S"), "ujęcie %d: klatki %d–%d w %.0f s%s" % (nr, b[0], b[-1], time.time() - t, "" if not zostalo else ", BRAKUJE %d" % zostalo), flush=True)
            if zostalo:
                zle += 1
                print("\n".join(l for l in r.stdout.splitlines() if "rror" in l or "Trace" in l or "File" in l)[-1500:], flush=True)
                if zle >= 3:
                    sys.exit("trzy nieudane partie, przerywam")
                time.sleep(20)
            else:
                zle = 0
            time.sleep(przerwa)
    print(time.strftime("%H:%M:%S"), "koniec kolejki", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
