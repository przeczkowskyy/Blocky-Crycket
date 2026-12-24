# -*- coding: utf-8 -*-
"""KOTY RAS V3 — uruchamianie ras innych niż elf (24.12.2026). Każda rasa ma własny plik koty_ras_v3_<rasa>.py, który
podaje KOLORY i `zbuduj()`; elf zostaje w koty_ras_v3.py. Status: propozycja, nic w grze.

    python -B swiat/postacie/koty_ras_v3_rasy.py licz <rasa>             # sama geometria: siatki, trójkąty, błędy (sekundy)
    python -B swiat/postacie/koty_ras_v3_rasy.py obwiednia <rasa>        # ile nowe ciało wystaje poza dzisiejsze
    python -B swiat/postacie/koty_ras_v3_rasy.py plansza <rasa> [--szybko] [--bez-zbroi]
                                        # Blender + JEDNA plansza do obejrzenia: %TEMP%/koty_ras_v3/<rasa>_plansza.jpg
    python -B swiat/postacie/koty_ras_v3_rasy.py zbroje <rasa> [zestaw …] [--szybko]  # przebicia: 12 zestawów albo wszystkie
    python -B swiat/postacie/koty_ras_v3_rasy.py bronie <rasa>           # broń i tarcza w łapie w klipach walki
    python -B swiat/postacie/koty_ras_v3_rasy.py wspolna                 # wszystkie rasy na jednej planszy (po `plansza` każdej)

Ciężkie kontrole (zbroje, bronie) idą w kolejce między agentami, Blender ma własną kolejkę — czekanie jest normalne.
"""
import concurrent.futures as CF
import importlib
import os
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

from swiat.postacie import koty_ras_v3 as B  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
RASY = ("czlowiek", "polbog", "goblin", "mroczny_elf", "ork", "demon")
WZOR = os.path.join(REPO, "assets", "raw", "RasyKoty", "styl_v3")
_ZBROJA, _BRON = B._zbroja, B._bron


def zaladuj(rasa):
    if rasa not in B.BUDOWA:
        m = importlib.import_module("swiat.postacie.koty_ras_v3_" + rasa)
        B.RASY[rasa] = {"nazwa": m.NAZWA, "kolory": m.KOLORY}
        B.BUDOWA[rasa] = m.zbuduj


def _zbroja_r(arg):                                          # proces potomny nie zna ras spoza bazy
    zaladuj(arg[0])
    return _ZBROJA(arg)


def _bron_r(arg):
    zaladuj(arg[0])
    return _BRON(arg)


def _wolne_gb():
    import ctypes

    class M(ctypes.Structure):
        _fields_ = [("dl", ctypes.c_ulong), ("proc", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in "abcdefg"]
    m = M(dl=ctypes.sizeof(M))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.b / 2 ** 30


class _Pula(CF.ProcessPoolExecutor):                         # tyle procesów, na ile starczy wolnej pamięci (3–8)
    def __init__(self, max_workers=None, **k):
        super().__init__(max_workers=min(max_workers or 8, max(3, min(8, int((_wolne_gb() - 1.0) / 0.35)))), **k)


# szybka kontrola w trakcie pracy: po jednym zestawie z każdego kształtu nakrycia i klaty; pełna raz na koniec
SZYBKIE = ("unique_ninja", "unique_arcykot", "legenda_krol_topieli", "legenda_pancernik", "bagno_rechotek", "dzungla_pirat",
           "dzungla_kokos", "las_mag1", "las_mag4", "las_zwiad3", "las_zwiad4", "las_woj5")


class Kolejka:
    """Jedna ciężka kontrola naraz na komputerze; blokada znika sama, gdy proces padnie."""

    def __enter__(self):
        import msvcrt
        os.makedirs(B.CACHE, exist_ok=True)
        self.f, t0 = open(os.path.join(B.CACHE, "kolejka.lock"), "a+"), time.time()
        while True:
            try:
                self.f.seek(0)
                msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK, 1)
                if time.time() - t0 > 2:
                    print("kolejka: czekano %.0f s" % (time.time() - t0))
                return self
            except OSError:
                time.sleep(1.0)

    def __exit__(self, *a):
        import msvcrt
        self.f.seek(0)
        msvcrt.locking(self.f.fileno(), msvcrt.LK_UNLCK, 1)
        self.f.close()


def licz(rasa):
    import numpy as np
    s = B.siatki(rasa)
    for k, x in s.items():
        V, F = x["V"], x["F"]
        pole = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
        brak = sorted(set(x["K"]) - set(B.RASY[rasa]["kolory"]))
        print("%-18s %-14s %5d trójkątów  min %s max %s%s%s" % (
            k, x["kosc"], len(F), np.round(V.min(0), 2).tolist(), np.round(V.max(0), 2).tolist(),
            "  NaN!" if not np.isfinite(V).all() else "", "  brak kolorów: %s" % brak if brak else ""))
        nz = B.niezgodne(V, F)
        if nz:
            print("    ODWRÓCONE ŚCIANY: %d krawędzi ze sprzecznym kierunkiem (w Roblox dziury)" % nz)
        if (pole < 1e-9).mean() > 0.05:
            print("    uwaga: %.0f%% zdegenerowanych trójkątów" % (100 * (pole < 1e-9).mean()))
    print("razem trójkątów:", sum(len(x["F"]) for x in s.values()), "| siatek:", len(s), "| elf: ok. 19–25 tys.")


def plansza(rasa, szybko=False, bez_zbroi=False):
    """Render nowego kota i jedna plansza: na górze wzór, niżej przód, 3/4, bok, tył, twarz, dzisiejszy
    kot z gry (kolory porównuj z NIM: to samo światło) i zbroje."""
    from PIL import Image, ImageDraw
    kadry = ["nowy_przod", "nowy_34", "nowy_bok", "nowy_tyl", "nowy_twarz", "stary_34", "stary_przod"]
    if not bez_zbroi:
        # po jednym ujęciu na zestaw (ostatni w ciosie), kształt PRZYMIARKA jak w bazie: ((zestaw, (ujęcia…)), …)
        kadry += ["zb_%s_%s" % (z, "cios" if "cios" in uj else uj[0]) for z, uj in B.PRZYMIARKA]
    B.rendery(rasa, tuple(kadry), szybko)
    S, kol = 400, 5
    wz = next((p for p in (os.path.join(WZOR, rasa + ".png"), os.path.join(REPO, "assets", "raw", "RasyKoty",
               "obroty_podstawowe", rasa + ".jpg")) if os.path.exists(p)), None)
    gora = 0
    if wz:
        w = Image.open(wz).convert("RGB")
        w = w.resize((S * kol, round(w.height * S * kol / w.width)))
        gora = w.height
    a = Image.new("RGB", (S * kol, gora + S * ((len(kadry) + kol - 1) // kol)), "white")
    if wz:
        a.paste(w, (0, 0))
    d = ImageDraw.Draw(a)
    for i, k in enumerate(kadry):
        x, y = (i % kol) * S, gora + (i // kol) * S
        a.paste(Image.open(os.path.join(B.CACHE, "%s_%s.png" % (rasa, k))).convert("RGB").resize((S, S)), (x, y))
        d.text((x + 6, y + 6), k, fill=(90, 40, 140))
    wyj = os.path.join(B.CACHE, rasa + "_plansza.jpg")
    a.save(wyj, quality=90)
    print(wyj)
    return wyj


WIERSZE = (("Dziś w grze", "stary_34"), ("Nowy", "nowy_34"), ("Twarz", "nowy_twarz"), ("Tył", "nowy_tyl"),
           ("W zbroi", "zb_legenda_pancernik_34"), ("Cios mieczem", "zb_las_woj5_cios"))


def wspolna(rasy=RASY, S=400):
    """Jedna plansza do zatwierdzenia: rasa w kolumnie, u góry dzisiejszy kot. Rendery muszą już być (`plansza <rasa>`)."""
    from PIL import Image, ImageDraw, ImageFont
    f = [ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", r) for r in (40, 30)]
    lewy, y = 190, 70
    wys = [S if k == "nowy_twarz" else S * 5 // 4 for _, k in WIERSZE]       # całe postacie bez pustych boków
    a = Image.new("RGB", (lewy + S * len(rasy), y + sum(wys)), "white")
    d = ImageDraw.Draw(a)
    for i, r in enumerate(rasy):
        zaladuj(r)
        d.text((lewy + S * i + S / 2, y / 2), B.RASY[r]["nazwa"], font=f[0], fill=(60, 40, 90), anchor="mm")
    for (t, k), h in zip(WIERSZE, wys):
        for i, r in enumerate(rasy):
            im = Image.open(os.path.join(B.CACHE, "%s_%s.png" % (r, k))).convert("RGB")
            m = 0 if h == S else im.width // 10
            a.paste(im.crop((m, 0, im.width - m, im.height)).resize((S, h), Image.LANCZOS), (lewy + S * i, y))
        d.multiline_text((lewy / 2, y + h / 2), t.replace(" ", "\n"), font=f[1], fill=(60, 40, 90), anchor="mm", align="center")
        y += h
    wyj = os.path.join(B.WYNIK, "rasy_makieta.jpg")
    a.save(wyj, quality=88)
    print(wyj, a.size)


def main(argv):
    if argv[:1] == ["wspolna"]:
        wspolna()
        return 0
    if len(argv) < 2 or argv[1] not in RASY + ("elf",):          # elf: tylko po to, by jego kontrole szły w tej samej kolejce
        print(__doc__)
        return 2
    kom, rasa = argv[0], argv[1]
    reszta = [a for a in argv[2:] if not a.startswith("--")]
    zaladuj(rasa)
    if kom == "licz":
        licz(rasa)
    elif kom == "obwiednia":
        B.obwiednia(rasa)
    elif kom == "plansza":
        plansza(rasa, "--szybko" in argv, "--bez-zbroi" in argv)
    elif kom in ("zbroje", "bronie"):
        CF.ProcessPoolExecutor = _Pula
        B._zbroja, B._bron = _zbroja_r, _bron_r
        with Kolejka():
            t0 = time.time()
            B.zbroje(rasa, reszta or (SZYBKIE if "--szybko" in argv else ())) if kom == "zbroje" else B.bronie(rasa)
            print("kontrola: %.0f s" % (time.time() - t0))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    from swiat.postacie import koty_ras_v3_rasy as _R        # funkcje potomne muszą mieć pełną nazwę modułu
    sys.exit(_R.main(sys.argv[1:]))
