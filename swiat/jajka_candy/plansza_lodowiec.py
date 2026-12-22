# -*- coding: utf-8 -*-
"""Plansze do oceny jajka Lodowca (Frozen Egg) i jego petów — PROPOZYCJA (Paweł 22.12.2026). Renderuje w Blenderze
(bez okna) i składa w PIL. Układ plansz i pomocnicze funkcje: plansza_gory.py; klatki klipów:
swiat/lodowiec_potwory/klatki_blender.py (jeden start Blendera na wszystkie pety).

    python -B swiat/jajka_candy/plansza_lodowiec.py jajko            → filmy/lodowiec_jajko_plansza.jpg
    python -B swiat/jajka_candy/plansza_lodowiec.py pety             → filmy/lodowiec_pety_plansza.jpg
    python -B swiat/jajka_candy/plansza_lodowiec.py arkusz [id,id]   → <LODOWIEC_TMP>/pet_<id>.jpg: po 8 klatek z każdego klipu
    python -B swiat/jajka_candy/plansza_lodowiec.py klipy            → filmy/lodowiec_klipy.mp4 (marsz i popis każdego peta)
"""
import importlib
import os
import sys
import tempfile

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
sys.path.insert(0, TU)
from PIL import Image, ImageDraw  # noqa: E402

import plansza_gory as PG  # noqa: E402
from swiat.lodowiec_potwory import podglad_klipu as pk  # noqa: E402
from swiat.postacie import pety_lodowca_candy as P  # noqa: E402

f, srodek, karta, blender, TUSZ, SZARY, FILMY = PG.f, PG.srodek, PG.karta, PG.blender, PG.TUSZ, PG.SZARY, PG.FILMY
TLO = (240, 247, 255)
OPISY = {"spoczynek": "stoi", "chod": "marsz", "radosc": "radość", "wyklucie": "wyklucie", "psota": "psota", "popis": "popis"}


def jajko(tmp):
    blender(os.path.join(TU, "jajko_lodowiec_blender.py"), tmp)
    S = Image.new("RGB", (1600, 1240), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Frozen Egg — jajko Lodowca (szkic do oceny)", font=f(42), fill=TUSZ)
    for j, (k, t) in enumerate((("przod", "przód"), ("34", "3/4"), ("tyl", "tył"), ("z_gory", "z góry (kamera gracza)"))):
        karta(S, Image.open(os.path.join(tmp, "j_lodowiec_%s.png" % k)).crop((40, 0, 740, 760)), 20 + j * 392, 80, 384, 417)
        srodek(d, 20 + j * 392 + 192, 502, t, f(22, False), SZARY)
    for i, t in enumerate(["Skorupa: granatowe niebo z gwiazdami i trzema pasami zorzy.",
                           "Dolna połowa siedzi w kostce lodu; każde kliknięcie odłupuje z niej kawał.",
                           "Na lodzie pomarańczowa plakietka LOST & FROZEN i zamarznięte zguby: rękawica, kompas, rybka.",
                           "Gniazdo: kry ze słojami, poduszki mchu i chorągiewka wyprawy."]):
        d.text((32, 548 + i * 34), "•  " + t, font=f(24, False), fill=TUSZ)
    d.text((24, 700), "Obok jajek innych krain", font=f(28), fill=TUSZ)
    karta(S, Image.open(os.path.join(tmp, "j_rzad.png")), 20, 746, 1560, 420)
    for i, t in enumerate(("Las", "Bagno", "Dżungla", "Pustynia", "Góry", "Lodowiec")):
        srodek(d, 20 + 1560 * (0.5 + (i - 2.5) * 0.1665), 1176, t, f(26))
    wy = os.path.join(FILMY, "lodowiec_jajko_plansza.jpg")
    S.save(wy, quality=90)
    print("ok", wy)


def pety(tmp):
    blender(os.path.join(TU, "pety_lodowca_blender.py"), tmp)
    kol_w, wys_k = 312, 330
    S = Image.new("RGB", (1600, 1570), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Pety Frozen Egg — szkic modeli do oceny", font=f(42), fill=TUSZ)
    for i, (pid, o) in enumerate(P.PETY.items()):
        x = 20 + i * (kol_w + 4)
        nazwa, kol = PG.RZADKOSC[o["rzadkosc"]]
        for j, k in enumerate(("przod", "34", "tyl")):
            karta(S, Image.open(os.path.join(tmp, "p_%s_%s.png" % (pid, k))), x, 80 + j * (wys_k + 8), kol_w, wys_k)
        y = 80 + 3 * (wys_k + 8) + 4
        srodek(d, x + kol_w / 2, y, o["nazwa"], f(30))
        dl = d.textlength(nazwa, font=f(22))
        d.rounded_rectangle((x + kol_w / 2 - dl / 2 - 14, y + 44, x + kol_w / 2 + dl / 2 + 14, y + 76), 16, fill="#" + kol)
        d.text((x + kol_w / 2 - dl / 2, y + 44), nazwa, font=f(22), fill="white")
        srodek(d, x + kol_w / 2, y + 84, o["pl"], f(20, False), SZARY)
    d.text((24, 1210), "Skala: pięć petów obok Little Yeti z Gór (pierwszy z lewej)", font=f(26), fill=TUSZ)
    karta(S, Image.open(os.path.join(tmp, "p_skala.png")), 20, 1250, 1560, 300)
    wy = os.path.join(FILMY, "lodowiec_pety_plansza.jpg")
    S.save(wy, quality=90)
    print("ok", wy)


def _model(pid):
    p = importlib.import_module("swiat.postacie." + pid).zbuduj()
    for x in sum(p.sprawdz(), []):
        print("  ", pid, x)
    return p.json()


def _klatki(ids, R, wybor):
    """Jeden start Blendera: ujęcia klipów wielu petów. wybor(opis klipu) → lista klatek albo None."""
    modele, plan = [], {}
    for pid in ids:
        d = _model(pid)
        uj = []
        for kl in d["klipy"]:
            kk = wybor(kl)
            if kk:
                # wyklucie zaczyna się w skorupie, pod ziemią sceny — w podglądzie to widać i tak ma być
                uj.append({"klip": kl["n"], "klatki": kk, "plik": "p_%s_%s_%%03d.jpg" % (pid, kl["n"]), "rozm": [R, R],
                           "kier": (1.5, 0.35, 0.8) if kl["n"] == "chod" else (0.55, 0.3, 1.0)})
        modele.append({"d": d, "ujecia": uj})
        plan[pid] = uj
    pk.uruchom({"modele": modele})
    return plan


def arkusz(_tmp):
    ids = sys.argv[2].split(",") if len(sys.argv) > 2 else list(P.PETY)
    R = 210
    plan = _klatki(ids, R, lambda kl: [round(kl["dlugosc"] * i / (8 if kl["petla"] else 7)) for i in range(8)] if kl["n"] not in ("popis", "psota")
                   else [round(kl["dlugosc"] * i / 15) for i in range(16)])
    for pid, uj in plan.items():
        n = sum(len(u["klatki"]) // 8 for u in uj)
        S = Image.new("RGB", (R * 8, R * n), TLO)
        d, j = ImageDraw.Draw(S), 0
        for u in uj:
            for i, kl in enumerate(u["klatki"]):
                S.paste(Image.open(os.path.join(pk.rr.TMP, u["plik"] % i)), (R * (i % 8), R * (j + i // 8)))
                d.text((R * (i % 8) + 4, R * (j + i // 8) + 2), "%s %d" % (u["klip"], kl), fill=TUSZ, font=pk.czcionka(13))
            j += len(u["klatki"]) // 8
        wy = os.path.join(pk.rr.TMP, "pet_%s.jpg" % pid)
        S.save(wy, quality=84)
        print(wy)


def klipy(_tmp):
    def wybor(kl):
        n = int(kl["dlugosc"])
        return {"chod": list(range(n)) * 3, "popis": list(range(n)) + [n] * 8, "psota": list(range(n)) + [n] * 8}.get(kl["n"])
    plan = _klatki(list(P.PETY), 420, wybor)
    pl, po = [], []
    for pid, uj in plan.items():
        o = P.PETY[pid]
        for u in uj:
            pl += [os.path.join(pk.rr.TMP, u["plik"] % i) for i in range(len(u["klatki"]))]
            po += ["%s (%s) — %s" % (o["nazwa"], PG.RZADKOSC[o["rzadkosc"]][0], OPISY[u["klip"]])] * len(u["klatki"])
    pk.zloz_film(pl, po, os.path.join(FILMY, "lodowiec_klipy.mp4"))


if __name__ == "__main__":
    co = sys.argv[1] if len(sys.argv) > 1 else "jajko"
    with tempfile.TemporaryDirectory() as t:
        {"jajko": jajko, "pety": pety, "klipy": klipy, "arkusz": arkusz}[co](t)
