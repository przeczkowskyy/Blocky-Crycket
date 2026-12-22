# -*- coding: utf-8 -*-
"""Podgląd efektów umiejętności bez Studia: prawdziwy EfektyLodowca.luau → bryły co klatkę → Blender z klipem potwora.

    python -B swiat/lodowiec_potwory/podglad_efektu.py arkusz [id,id | nazwa,nazwa]   # 8 chwil na umiejętność → <TMP>/efekty_<id>.jpg
    python -B swiat/lodowiec_potwory/podglad_efektu.py film [id,id]                   # podglad/efekty_<id>.mp4
"""
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(TU)))
from swiat.lodowiec_potwory import podglad_klipu as pk, render as rr  # noqa: E402
from swiat.lodowiec_potwory import swiat_luau as sl  # noqa: E402
from swiat.lodowiec_potwory.szkielet import Szkielet  # noqa: E402

# umiejętność: model, klip, klatka trafienia albo wypuszczenia, odległość celu, zaczepy (Bron, Pocisk), efekt
#   rodzaj „wrecz” = scenka bez pocisku; „pocisk” = wypuszczenie w `kl`, lot `lot` sekund; „aura” = na siebie
UM = {
    "Bowling": ("omszala_zgraja", "umiejetnosc", 22, 8.6, ("Pocisk", "Pocisk"), ("wrecz", "kregle")),
    "Totem": ("omszala_zgraja", "skupienie", 9, None, None, ("aura", "totem")),
    "Cold Flash": ("zorzoskop", "umiejetnosc", 13, 11.0, ("Noga", "Pocisk"), ("pocisk", "zdjecie", "wizjer", 0.34)),
    "Aurora Veil": ("zorzoskop", "bariera", 13, None, None, ("aura", "zorza")),
    "Topple": ("glazomlot", "miazdzacy_cios", 30, 8.8, ("Plyta", "Glowa"), ("wrecz", "plyta")),
    "Tuck In": ("glazomlot", "kamienna_skora", 4, None, None, ("aura", "skorupa")),
    "Breach": ("narwal_wiertlorog", "umiejetnosc", 40, 12.6, ("Rog", "Pocisk"), ("wrecz", "wynurzenie")),
    "Brine Spout": ("narwal_wiertlorog", "kwasny_plusk", 13, 12.0, ("Rog", "Pocisk"), ("pocisk", "solanka", "struga_solanki", 0.45)),
    "Tusk Quake": ("mamut_mrozokiel", "ogluszajace_uderzenie", 13, 18.0, ("Kiel", "Kiel"), ("pocisk", "kly", "rysa", 0.42)),
    "Deep Breath": ("mamut_mrozokiel", "lodowy_pocisk", 13, 18.0, ("Kiel", "Traba"), ("pocisk", "zamiec", "wir", 0.6)),
    "Refreeze": ("mamut_mrozokiel", "kamienna_skora", 7, None, None, ("aura", "zamarza")),
    "Ice breaks": ("mamut_mrozokiel", "pekniecie", 5, None, None, ("aura", "peka")),
}
KAM = (1.0, 0.42, 0.42)                                       # kierunek kamery (jak w walce: z boku, lekko od przodu potwora)
# wysokość, szerokość i głębokość modeli (zmierzone w Blenderze: podglad_klipu.py wymiary)
WYM = {"omszala_zgraja": (4.0, 7.8, 5.2), "zorzoskop": (8.2, 5.2, 7.7), "glazomlot": (8.5, 7.1, 5.9), "narwal_wiertlorog": (8.6, 8.0, 16.5),
       "mamut_mrozokiel": (15.9, 8.5, 22.3)}
WYS_CELU = 5.9
FPS = 30


def wymiary(d, sz):
    """Obrys modelu w spoczynku z danych brył (z zapasem jednej bryły)."""
    return WYM[d["id"]]


def kamera(nazwa):
    """Oko i punkt patrzenia: kadr mieści potwora, cel i to, co leci w górę."""
    mid, klip, _, odl, _, _ = UM[nazwa]
    wys, _, gl = WYM[mid]
    wys = {"Totem": 9.0, "Breach": 13.0, "Topple": 9.5}.get(nazwa, wys)
    szer = max((odl + gl * 0.45 + 3.6) if odl else gl + 5.5, (wys + 3.0) * 1.42)
    cel = (0.0, wys * 0.46 - 0.3, (odl + 3.2 - gl * 0.45) / 2 if odl else 0.0)
    q, dal = math.sqrt(sum(v * v for v in KAM)), szer / 0.72 * 1.02
    return tuple(cel[i] + KAM[i] / q * dal for i in range(3)), cel


def zagraj(nazwa, d, ogon=1.5, chybiony=False, krok=1.0 / FPS, koniec=None):
    """Symulacja jednej umiejętności. Zwraca (klatki klipu, bryły na klatkę, ruch celu, szczyt brył, świat)."""
    mid, klip, kl, odl, zacz, ef = UM[nazwa]
    sz = Szkielet(d)
    wys, szer, gl = wymiary(d, sz)
    oko, _ = kamera(nazwa)
    s = sl.Swiat(kamera=oko)
    stan = {"f": 0.0}
    A = s.aktor(sl.CF(), wys, szer, gl, lambda n: (lambda w: sl.V3(*w) if w else None)(sz.punkt(klip, stan["f"], {"Bron": zacz[0], "Pocisk": zacz[1]}.get(n, n) if zacz else n)))
    cel = sl.V3(0, 0, odl or 0)
    D = s.aktor(sl.patrz(cel, sl.V3(0, 0, 0)) if odl else sl.CF(), WYS_CELU, 3.0, 2.2, lambda n: sl.V3(cel.x, 3.2, cel.z))
    lot = ef[3] if ef[0] == "pocisk" else 0.0
    t_wyp, t_traf = kl / 30.0, kl / 30.0 + lot
    dl = sz.klipy[klip][0]
    N = int(round((max(dl / 30.0, t_traf + ogon)) / krok)) if koniec is None else koniec
    pun = sl.V3(0, 3.1, (odl or 0) - 1.0)

    def k(od=None, czas=0.0):
        return sl.tab(A=A, D=D, kier=sl.V3(0, 0, 1), od=od, punkt=pun, ziemia=cel, s=1.05, krytyk=False, unik=chybiony, czas=czas, doskok=0.3)
    bryly, ruch, klatki, szczyt, zrob = [], [], [], 0, set()
    for i in range(N + 1):
        t = i * krok
        stan["f"] = min(t * 30.0, dl)
        if ef[0] == "aura":
            if t >= t_wyp and "a" not in zrob:
                zrob.add("a")
                s.I.wywolaj(s.M.get("WYBUCHY").get(ef[1]), [s.fx, sl.V3(0, wys * 0.5, 0), 1.0, A])
        else:
            if "s" not in zrob:
                zrob.add("s")
                s.scenka(ef[1], "start", k(czas=t_wyp if ef[0] == "pocisk" else t_traf))
            if ef[0] == "pocisk" and t >= t_wyp - 1e-6 and "w" not in zrob:
                zrob.add("w")
                od = sl.V3(*sz.punkt(klip, stan["f"], zacz[1]))
                s.scenka(ef[1], "wypuszczenie", k(od, lot))
                s.wolaj("pocisk", ef[2], od, pun, lot, sl.tab(chybiony=chybiony, ziemia=0.0))
            if t >= t_traf - 1e-6 and "t" not in zrob and not chybiony:
                zrob.add("t")
                s.scenka(ef[1], "trafienie", k())
        s.krok(krok)
        w = s.widoczne()
        szczyt = max(szczyt, len(w))
        bryly.append(w)
        klatki.append(stan["f"])
        u = t - t_traf
        if odl and u > 0 and not chybiony:                       # prosta reakcja celu: podskok i odchył, potem wraca
            ruch.append([0, 0.9 * math.sin(math.pi * min(1, u / 0.35)), 0.7 * (1 - math.exp(-u * 12)) * max(0, 1 - u / 1.2), -16 * math.exp(-u * 3.5)])
        else:
            ruch.append([0, 0, 0, 0])
    return klatki, bryly, ruch, szczyt, s


def ujecie(nazwa, d, wybor, rozm):
    mid, klip, kl, odl, _, ef = UM[nazwa]
    kk, br, ru, szczyt, s = zagraj(nazwa, d)
    s.zamknij()
    lot = ef[3] if ef[0] == "pocisk" else 0
    traf = kl + lot * 30
    if wybor == "arkusz":
        kl2 = ([kl * 0.55, kl + 1, kl + lot * 15, traf + 1, traf + 4, traf + 9, traf + 18, traf + 32] if ef[0] == "pocisk" else
               [kl * 0.4, kl * 0.8, traf - 1, traf + 1, traf + 4, traf + 9, traf + 18, traf + 30] if ef[0] == "wrecz" else [max(0, kl - 2)] + [kl + x for x in (2, 6, 10, 15, 22, 30, 38)])
        ind = [min(len(kk) - 1, round(x)) for x in kl2]
    else:
        ind = list(range(len(kk)))
    print("%-12s szczyt %3d brył, %.1f s" % (nazwa, szczyt, len(kk) / 30.0))
    kadr = [(-3, 0, -3), (3, 8, 3)]
    return {"klip": klip, "klatki": [kk[i] for i in ind], "bryly": [br[i] for i in ind], "plik": "e_%s_%%03d.jpg" % nazwa.replace(" ", ""), "rozm": rozm, "kier": KAM, "kadr": kadr, "margines": 1.05,
            "oko": kamera(nazwa), "cel": {"poz": [0, 0, odl], "ruch": [ru[i] for i in ind]} if odl else None, "_ind": ind}


def main():
    from PIL import Image, ImageDraw
    sys.stdout.reconfigure(encoding="utf-8")
    tryb = sys.argv[1] if len(sys.argv) > 1 else "arkusz"
    fil = sys.argv[2].split(",") if len(sys.argv) > 2 else rr.IDS
    nazwy = [n for n, u in UM.items() if n in fil or u[0] in fil]
    rozm = [420, 300] if tryb == "arkusz" else [640, 440]
    modele, plan = [], []
    for mid in dict.fromkeys(UM[n][0] for n in nazwy):
        d = rr.model(mid)
        uj = [ujecie(n, d, tryb, rozm) for n in nazwy if UM[n][0] == mid]
        plan.append((mid, [n for n in nazwy if UM[n][0] == mid], uj))
        modele.append({"d": d, "ujecia": uj})
    pk.uruchom({"modele": modele})
    for mid, nn, uj in plan:
        if tryb == "arkusz":
            W, H = rozm
            S = Image.new("RGB", (W * 4, (H * 2 + 24) * len(nn)), (255, 246, 226))
            dr = ImageDraw.Draw(S)
            for j, (n, u) in enumerate(zip(nn, uj)):
                dr.text((6, j * (H * 2 + 24) + 3), n, fill=(40, 30, 60), font=pk.czcionka(15))
                for i, f in enumerate(u["_ind"]):
                    x, y = W * (i % 4), j * (H * 2 + 24) + 24 + H * (i // 4)
                    S.paste(Image.open(os.path.join(rr.TMP, u["plik"] % i)), (x, y))
                    dr.text((x + 5, y + 3), "%.2f s" % (f / 30.0), fill=(255, 255, 255), font=pk.czcionka(14), stroke_width=2, stroke_fill=(30, 26, 60))
            p = os.path.join(rr.TMP, "efekty_%s.jpg" % mid)
            S.save(p, quality=86)
            print(p)
        else:
            pl = [os.path.join(rr.TMP, u["plik"] % i) for u in uj for i in range(len(u["klatki"]))]
            po = [n for n, u in zip(nn, uj) for _ in u["klatki"]]
            pk.zloz_film(pl, po, os.path.join(TU, "podglad", "efekty_%s.mp4" % mid), crf=26)


if __name__ == "__main__":
    main()
