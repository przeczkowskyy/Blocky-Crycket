#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd Pustyni-pasa BEZ Blendera i bez Studio — rysownik brył lasu-pasa (swiat/las_pas/podglad.py) na częściach Pustyni.

    python -B swiat/pustynia_pas/podglad.py                       # wszystkie kadry → swiat/pustynia_pas/podglad/*.jpg
    python -B swiat/pustynia_pas/podglad.py --tylko gora,oaza     # wybrane kadry
    python -B swiat/pustynia_pas/podglad.py --wyj <folder>        # gdzie indziej (np. robocze)

Kadry: `gora` (rzut z góry całej Pustyni, u w górę, v w prawo), `gora_strefy` (to samo z placami walki, pętlami, osią
Traktu i otwarciami), cztery ujęcia z ukosa (`oaza`, `wirowisko`, `wawoz`, `ruiny_krag`) i dwa z oczu gracza
(`oczy_przybycie`, `oczy_krag`) oraz plansza zbiorcza `plansza.jpg` (rzut z góry poziomo + sześć ujęć). Obrazy mają
najwyżej 1280 px szerokości. Te same kamery w świecie Studio → `ujecia_swiat.json` (dla tools/studio_zrzuty.py po budowie).

Z lasu-pasa: wczytywanie brył, cieniowanie, rzut perspektywiczny i z góry, podpisy (bez zmian). Pustynia ma niebo i mgłę
podglądu w ciepłej brzoskwini, a kontury brył osłabione (styl Candy Sky nie ma ciemnych obwódek) — atrybuty rysownika
ustawiane tylko w tym procesie. W kadrach przy wejściu widać też koniec Dżungli-pasa (części Dżungli od u 2740, bez grupy
ZapowiedzPustyni, która ma zniknąć przed budową Pustyni).
TO NIE JEST WYGLĄD Z ROBLOX: brak cieni rzucanych, poświaty Neonu, gładkich kul (kule to tu wielościany) i mgły z Lighting
— tylko kształty, kolory i układ.
"""
import argparse
import json
import math
import os
import sys
import tempfile
import time

import numpy as np
from PIL import Image, ImageDraw

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.las_pas import podglad as rys  # noqa: E402
from swiat.las_pas.kontekst import PLAC_R  # noqa: E402
from swiat.pustynia_pas.kontekst import D, ODCINKI_SCIEZKI, v_sciezki  # noqa: E402

X0, Z0 = rys.X0, rys.Z0
DZUNGLA = os.path.join(REPO, "swiat", "dzungla_pas", "czesci.json")
SILA_KONTURU = 0.16
SZER = 1280
# kadry: (kamera [u, wys, v], cel [u, wys, v], kąt widzenia w pionie °, opis)
KADRY = {
    "oczy_przybycie": ((954.0 + D, 6.1, 0.0), (1030.0 + D, 4.0, 0.0), 62.0, "z oczu gracza na kaflach przybycia (Arrival Oasis)"),
    "oaza": ((946.0 + D, 30.0, -12.0), (1070.0 + D, 0.0, 6.0), 54.0, "Arrival Oasis, Kanał Oazy i Rolling Dunes z Balonem Karawany"),
    "wirowisko": ((1196.0 + D, 30.0, 14.0), (1330.0 + D, 0.0, -2.0), 52.0, "Solny Bród i Whirl Flats z Iglicą Soli"),
    "wawoz": ((1384.0 + D, 12.0, 8.0), (1520.0 + D, 10.0, -16.0), 58.0, "Skalny Łuk, Cactus Canyon, Pastelowa Piramida i Kaktus-Olbrzym"),
    "ruiny_krag": ((1630.0 + D, 34.0, 14.0), (1800.0 + D, 4.0, -2.0), 52.0,
                   "Schody Świątyni, Sphinx Ruins, Brama Kotów, Hourglass Ring z Wielką Klepsydrą i brama do Gór"),
    "oczy_krag": ((1722.0 + D, 5.6, 0.0), (1814.0 + D, 8.0, 3.0), 62.0, "z oczu gracza przed Bramą Kotów — Hourglass Ring"),
}
PLANSZA = ("oczy_przybycie", "oaza", "wirowisko", "wawoz", "ruiny_krag", "oczy_krag")


def ustaw_niebo():
    """Ciepłe brzoskwiniowe niebo i mgła podglądu (mgła lokalna Pustyni) oraz słabe kontury brył — rysownik lasu czyta te
    atrybuty przy każdym kadrze; zmiana dotyczy tylko tego procesu."""
    rys.NIEBO_GORA = np.array((0.62, 0.84, 0.96))
    rys.NIEBO_DOL = np.array((0.99, 0.91, 0.80))
    stare = rys.Plotno.kontury

    def kontury(self, sila=0.5):
        return stare(self, SILA_KONTURU)
    rys.Plotno.kontury = kontury


def sciany_dzungli(u_od=2740.0):
    """Ściany końca Dżungli-pasa (dla kadrów przy wejściu) — bez ZapowiedzPustyni (do usunięcia przed budową Pustyni)."""
    if not os.path.isfile(DZUNGLA):
        return []
    with open(DZUNGLA, encoding="utf-8") as f:
        d = json.load(f)
    zost = [c for c in d["czesci"] if "/ZapowiedzPustyni" not in d["grupy"][c[1]] and c[2] - X0 > u_od]
    d = dict(d, czesci=zost)
    fd, tmp = tempfile.mkstemp(suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(d, f)
        _, sc = rys.wczytaj(tmp)
    finally:
        os.remove(tmp)
    return [(P, n, k, pid + 10 ** 6, neon, grunt, alfa) for P, n, k, pid, neon, grunt, alfa in sc]


def plansza_gory(img, rzut, plan, u0, u1, strefy=False):
    """Rzut z góry na planszy (szer. ≤ 1280): po lewej przegrody, po prawej przejścia, punkty orientacyjne i strefy."""
    ml, mt, mr, mb = 290, 112, 440, 70
    W, H = img.width + ml + mr, img.height + mt + mb
    out = Image.new("RGB", (W, H), (244, 243, 234))
    out.paste(img, (ml, mt))
    d = ImageDraw.Draw(out, "RGBA")
    f1, f2, f3, f4 = rys.czcionka(26, True), rys.czcionka(16), rys.czcionka(16, True), rys.czcionka(14)
    xr = ml + img.width + 14

    def px(u, v):
        x, y = rzut(u, v)
        return x + ml, y + mt
    d.text((16, 10), "Pustynia jako wąski pas — rzut z góry z części" + (" · strefy potworów" if strefy else ""), fill=(40, 34, 30), font=f1)
    d.text((16, 48), "swiat/pustynia_pas/czesci.json · u w górę (u góry brama do Gór), v w prawo · układ Dżungli + 940 · "
                     "SZKIC, nic nie jest zbudowane", fill=(110, 84, 60), font=f2)
    d.text((16, 72), "rysunek własny w Pillow z brył części — to NIE jest wygląd z Roblox (bez cieni, świateł i gładkich kul)",
           fill=(150, 60, 40), font=f2)
    for q in plan["przegrody"]:
        _, y1 = px(q["u_od"], -90)
        _, y2 = px(q["u_do"], -90)
        d.line((ml - 10, y1, ml, y1), fill=(60, 50, 40, 255), width=2)
        d.line((ml - 10, y2, ml, y2), fill=(60, 50, 40, 255), width=2)
        d.text((12, (y1 + y2) / 2 - 20), q["nazwa"], fill=(40, 34, 30), font=f3)
        d.text((12, (y1 + y2) / 2), "u %d–%d" % (q["u_od"], q["u_do"]), fill=(110, 84, 60), font=f4)
    _, yb = px(2814, -90)
    d.text((12, yb - 18), "brama Dżungli (u 2814)", fill=(110, 84, 60), font=f4)
    et = []
    for t_ in plan["przejscia"]:
        et.append(((t_["u_od"] + t_["u_do"]) / 2.0, t_["nazwa"], "otwarcie %d st" % (t_["otwarcie"][1] - t_["otwarcie"][0]), (40, 90, 170)))
    for z_ in plan["punkty_orientacyjne"]:
        if z_["id"].endswith("_prawy"):
            continue
        et.append((z_["u"], "Posągi Kotów" if z_["id"].endswith("_lewy") else z_["nazwa"], "wys. %d" % z_["wys"], (90, 70, 40)))
    if strefy:
        for st in plan["strefy"]:
            p = st["poziomy"]
            et.append((st["srodek"][0], "%s · %s (%s)" % (st["id"], st["potwor"], st["klasa"]),
                       "poz. %s · %d/%d naraz" % ("%d" % p[0] if p[0] == p[1] else "%d–%d" % tuple(p), st["naraz"], st["max"]),
                       (170, 40, 40)))
        s_ = plan["straznik"]
        et.append((s_["miejsce"][0], s_["potwor"], "poz. %d" % s_["poziom"], (170, 40, 40)))
    et.sort(key=lambda e: -e[0])
    ostatni = -1e9
    for u, n1, n2, kol in et:
        _, yu = px(u, 0)
        y = max(yu - 18, ostatni + 38)
        ostatni = y
        d.line((ml + img.width, yu, xr - 4, y + 11), fill=kol + (160,), width=1)
        d.text((xr, y), n1, fill=kol, font=f3)
        d.text((xr, y + 18), n2, fill=(110, 84, 60), font=f4)
    if strefy:
        sk = img.width / 180.0
        rr = PLAC_R * sk
        for st in plan["strefy"]:
            tr = st["trasa"] + [st["trasa"][0]]
            d.line([px(u, v) for u, v in tr], fill=(255, 210, 40, 230), width=2)
            for u, v in st["trasa"]:
                x, y = px(u, v)
                d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(230, 40, 40, 200), width=2)
            for u, v in st["dom"]["pts"]:
                x, y = px(u, v)
                d.rectangle((x - 4, y - 4, x + 4, y + 4), fill=(170, 60, 230, 255))
        x, y = px(*plan["straznik"]["miejsce"])
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(230, 40, 40, 220), width=3)
        for t_ in plan["przejscia"]:
            a_ = px(t_["u_do"], t_["otwarcie"][0])
            b_ = px(t_["u_od"], t_["otwarcie"][1])
            d.rectangle((a_[0], a_[1], b_[0], b_[1]), outline=(40, 140, 255, 230), width=2)
        for a_, b_ in ODCINKI_SCIEZKI:
            d.line([px(u, v_sciezki(u)) for u in np.arange(a_, b_ + 0.1, 4.0)], fill=(255, 255, 255, 170), width=1)
        for m in plan["miejsca"]:
            x, y = px(m["u"], m["v"])
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 60, 60, 255) if m["id"] == "przybycie" else (60, 200, 255, 255))
        d.text((ml, H - mb + 8), "czerwone koła: place walki r 12 · żółte: pętle · fiolet: domy potworów", fill=(60, 50, 40), font=f4)
        d.text((ml, H - mb + 28), "niebieskie ramki: otwarcia przejść · biała kreska: oś Traktu · kropki: miejsca (czerwona = "
                                  "przybycie)", fill=(60, 50, 40), font=f4)
    return out


def zapisz_ujecia(plik):
    wyn = []
    for nazwa, (kam, cel, fov, _) in KADRY.items():
        ogn = round(12.0 / math.tan(math.radians(fov) / 2.0), 1)
        wyn.append([nazwa, [X0 + kam[0], kam[1], Z0 + kam[2]], [X0 + cel[0], cel[1], Z0 + cel[2]], ogn, None])
    with open(plik, "w", encoding="utf-8", newline="\n") as f:
        f.write("[\n" + ",\n".join(" " + json.dumps(u, ensure_ascii=False) for u in wyn) + "\n]\n")


def plansza_zbiorcza(folder, img_gory, plik):
    """Jedna plansza: tytuł, rzut z góry położony poziomo (u w prawo: od bramy Dżungli do bramy Gór) i sześć ujęć
    w dwóch kolumnach. Szerokość 1280."""
    W = SZER
    f1, f2 = rys.czcionka(26, True), rys.czcionka(15)
    gora = img_gory.rotate(-90, expand=True)                       # u w prawo
    gora = gora.resize((W - 24, int(gora.height * (W - 24) / gora.width)), Image.LANCZOS)
    kw = (W - 36) // 2
    kh = int(kw * 0.625)
    rz = (len(PLANSZA) + 1) // 2
    y0 = 104
    H = y0 + gora.height + 34 + rz * (kh + 12) + 6
    out = Image.new("RGB", (W, H), (255, 246, 232))
    d = ImageDraw.Draw(out)
    d.text((14, 10), "PUSTYNIA — szkic pasa w stylu Candy Sky (offline, PROPOZYCJA)", fill=(60, 44, 30), font=f1)
    d.text((14, 46), "Arrival Oasis → Rolling Dunes → Whirl Flats → Cactus Canyon → Sphinx Ruins → Hourglass Ring → Gate to the Peaks · "
                     "Karawanowy Trakt przez całość", fill=(120, 84, 50), font=f2)
    d.text((14, 68), "swiat/pustynia_pas · rysunek własny w Pillow z brył części — to NIE jest wygląd z Roblox (bez cieni, świateł "
                     "i gładkich kul); nic nie jest zbudowane w Studio", fill=(170, 70, 50), font=f2)
    out.paste(gora, (12, y0))
    d.text((14, y0 + gora.height + 6), "rzut z góry: po lewej brama Dżungli (u 2814), po prawej brama do Gór (u 3754); góra obrazu = "
                                       "lewa ręka idącego", fill=(120, 84, 50), font=f2)
    y = y0 + gora.height + 34
    for i, nazwa in enumerate(PLANSZA):
        p = os.path.join(folder, nazwa + ".jpg")
        if not os.path.isfile(p):
            continue
        im = Image.open(p).convert("RGB")
        im = im.resize((kw, int(im.height * kw / im.width)), Image.LANCZOS).crop((0, 0, kw, kh))
        x = 12 + (i % 2) * (kw + 12)
        yy = y + (i // 2) * (kh + 12)
        out.paste(im, (x, yy))
    out.save(plik, quality=88)
    return out.size


def main():
    ap = argparse.ArgumentParser(description="Podgląd Pustyni-pasa w Pillow (bez Blendera)")
    ap.add_argument("--json", default=os.path.join(TU, "czesci.json"))
    ap.add_argument("--wyj", default=os.path.join(TU, "podglad"))
    ap.add_argument("--tylko", default="")
    ap.add_argument("--skala-gory", type=float, default=3.0)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(a.wyj, exist_ok=True)
    ustaw_niebo()
    t0 = time.time()
    d, sciany = rys.wczytaj(a.json)
    bag = sciany_dzungli()
    with open(os.path.join(TU, "plan_pustyni.json"), encoding="utf-8") as f:
        plan = json.load(f)
    tylko = set(x for x in a.tylko.split(",") if x)
    print("PODGLĄD: %d części Pustyni, %d ścian (+ %d ścian końca Dżungli-pasa) (%.1f s)" % (len(d["czesci"]), len(sciany), len(bag),
                                                                                           time.time() - t0))
    img_gory = None
    if not tylko or tylko & {"gora", "gora_strefy", "plansza"}:
        u0, u1 = 926.0 + D, 1910.0 + D
        img, rzut = rys.kadr_gora(sciany + [x for x in bag if x[0][:, 0].max() - X0 > u0], a.skala_gory, u0=u0, u1=u1)
        for nazwa, strefy in (("gora", False), ("gora_strefy", True)):
            if not tylko or nazwa in tylko:
                plansza_gory(img, rzut, plan, u0, u1, strefy).save(os.path.join(a.wyj, nazwa + ".jpg"), quality=86)
        img_gory = img
        print("  gora (%.1f s)" % (time.time() - t0))
    H = int(SZER * 0.625)
    for nazwa, (kam, cel, fov, opis) in KADRY.items():
        if tylko and nazwa not in tylko:
            continue
        t1 = time.time()
        sc = sciany + bag if kam[0] < 1150 + D else sciany
        img = rys.kadr_perspektywa(sc, (X0 + kam[0], kam[1], Z0 + kam[2]), (X0 + cel[0], cel[1], Z0 + cel[2]), fov, SZER, H, mgla=330.0)
        rys.podpis(img, opis, "kamera u %g, wys. %g, v %g → u %g · rysunek własny w Pillow, to NIE jest wygląd z Roblox"
                   % (kam[0], kam[1], kam[2], cel[0])).save(os.path.join(a.wyj, nazwa + ".jpg"), quality=86)
        print("  %s (%.1f s)" % (nazwa, time.time() - t1))
    if img_gory is not None and (not tylko or "plansza" in tylko):
        wym = plansza_zbiorcza(a.wyj, img_gory, os.path.join(a.wyj, "plansza.jpg"))
        print("  plansza %d × %d" % wym)
    zapisz_ujecia(os.path.join(TU, "ujecia_swiat.json"))
    print("GOTOWE w %.0f s → %s (+ swiat/pustynia_pas/ujecia_swiat.json)" % (time.time() - t0,
                                                                             os.path.relpath(a.wyj, REPO).replace(os.sep, "/")))


if __name__ == "__main__":
    main()
