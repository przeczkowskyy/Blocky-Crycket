#!/usr/bin/env python3
"""Podgląd tablicy questów Candy Sky (makieta 25) złożonej z części na dysku, przed wgraniem do Roblox.
Układ i liczby te same co w src/client/OknoQuestowClient.client.luau (ekran projektu 1920 × 1080).

    python tools/questy_candy_podglad.py
Wynik: assets/processed/CandyQuesty/_podglad_okno.jpg
"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import indeks_sklep_candy_podglad as P  # noqa: E402

ROOT = P.ROOT
CQ = ROOT / "assets/processed/CandyQuesty"
CM = ROOT / "assets/processed/CandyMale"
NIEB_TXT = (78, 122, 172)
ZLOTY = (255, 194, 61)

# --- układ (ten sam w kodzie gry) ---
LEWA = (205, 245, 505, 925)          # panel lewej kolumny
ZAKL = [(225, 265), (225, 470)]      # DAILY, GOALS: lewy górny róg; rozmiar 260 × 185
ZW, ZH = 260, 185
WX, WY0, WW, WY_KONIEC = 530, 245, 1185, 933   # wiersze questów


def ob(n):
    for p in (CQ / f"{n}.png", CM / f"{n}.png", ROOT / f"assets/processed/CandyDrzewko/{n}.png",
              ROOT / f"assets/processed/CandyKit/{n}.png", ROOT / f"assets/processed/{n}"):
        if p.exists():
            return Image.open(p).convert("RGBA")
    raise FileNotFoundError(n)


def plyt(t, n, x, y, w, h, r, s):
    t.alpha_composite(P.slice9(ob(n), w, h, r, s), (round(x), round(y)))


def pig(t, n, x, y, w, h):
    im = ob(n)
    t.alpha_composite(P.slice9(im, w, h, im.height // 2 - 1, h / im.height), (round(x), round(y)))


def szary(im):
    from PIL import ImageOps
    g = ImageOps.grayscale(im.convert("RGB")).convert("RGBA")
    g.putalpha(im.getchannel("A"))
    return g


def pasek(t, x, y, w, h, frac, kolor):
    plyt(t, "QuestPasekTor", x, y, w, h, 29, h / 60)
    if frac > 0:
        fw = max(h, w * frac)
        plyt(t, "QuestPasek" + kolor, x, y, fw, h, 29, h / 60)


def napis(d, xy, s, px, szer, kolor=(255, 255, 255), obrys=None, kotwica="mm", fredoka=False):
    f = P.fr if fredoka else P.lg
    while px > 8 and d.textlength(s, font=f(px)) > szer:
        px -= 1
    P.tekst(d, xy, s, f(px), kolor, kotwica, (max(2, px * 0.09) if obrys is None else obrys))


QUESTY = [
    ("FOREST PATROL", "Win fights", 2, 5, 200, "fish", "untrack"),
    ("EGG HUNTER", "Hatch eggs", 3, 3, 300, "fish", "claim"),
    ("LUCKY ROLL", "Roll the dice", 0, 5, 150, "fish", "track"),
    ("FISH MARKET", "Earn fish", 210, 500, 3, "gems", "track"),
    ("STUDENT", "Buy skill tree upgrades", 1, 1, 2, "gems", "done"),
]
PRZYCISK = {"track": ("CandyPillGreen", "TRACK"), "untrack": ("QuestPigulkaNiebieska", "UNTRACK"),
            "claim": ("CandyPillYellow", "CLAIM"), "done": ("QuestPigulkaSzara", "DONE")}


def main():
    t, tw, d = P.rama("QUEST BOARD")
    plyt(tw, "QuestPanel", LEWA[0], LEWA[1], LEWA[2] - LEWA[0], LEWA[3] - LEWA[1], 40, 0.7)
    for i, (x, y) in enumerate(ZAKL):
        wyb = i == 0
        plyt(tw, "DrzZakladkaZolta" if wyb else "DrzZakladkaNiebieska", x, y, ZW, ZH, 55, 0.6)
        ik = ob("QuestSlonce" if i == 0 else "QuestPuchar")
        P.wklej(tw, P.fit(ik, 112, 112), x + ZW / 2, y + 74, "mm")
        napis(d, (x + ZW / 2, y + 152), "DAILY" if i == 0 else "GOALS", 42, ZW * 0.8, obrys=4)
    pig(tw, "MalePigulkaBiala", 225, 690, 260, 60)
    napis(d, (355, 718), "TRACKED 1/3", 30, 220, obrys=3)
    napis(d, (355, 800), "New quests in 1:11:23", 26, 260, NIEB_TXT, obrys=0, fredoka=True)
    krok = min(136, (WY_KONIEC - WY0) / len(QUESTY))    # wiersze dopasowane do liczby questów (5 dziennych, 6 celów)
    h = krok - 9
    for i, (nazwa, opis, p, c, nag, wal, st) in enumerate(QUESTY):
        y = WY0 + i * krok
        x = WX
        plyt(tw, "QuestWiersz", x, y, WW, h, 40, 0.75)
        cy = y + h / 2
        medal = P.fit(ob("QuestMedal"), h * 0.8, h * 0.8)
        if st == "done":
            medal = szary(medal)
        P.wklej(tw, medal, x + 64, cy, "mm")
        napis(d, (x + 124, y + h * 0.25), nazwa, 36, 420, obrys=3, kotwica="lm")
        napis(d, (x + 126, y + h * 0.53), opis, 23, 420, P.GRANAT, obrys=0, kotwica="lm", fredoka=True)
        pasek(tw, x + 124, y + h * 0.68, 330, h * 0.19, p / c, "Zolty" if p >= c else "Zielony")
        napis(d, (x + 472, y + h * 0.775), f"{p}/{c}", 26, 120, obrys=2, kotwica="lm")
        napis(d, (x + 800, cy), f"+{nag}", 44, 160, ZLOTY, obrys=4, kotwica="rm")
        ikona = ob("Fish.png") if wal == "fish" else P.obraz("SklDiament")
        P.wklej(tw, P.fit(ikona, 60, 60), x + 842, cy, "mm")
        pn, pt = PRZYCISK[st]
        bh = min(72, h * 0.6)
        pig(tw, pn, x + 900, cy - bh / 2, 262, bh)
        napis(d, (x + 1031, cy - 3), pt, 36, 190, obrys=3)
    napis(d, (960, 968), "", 24, 900, P.GRANAT, obrys=0, fredoka=True)
    t.alpha_composite(tw)
    t.convert("RGB").save(CQ / "_podglad_okno.jpg", quality=90)
    print(CQ / "_podglad_okno.jpg")


if __name__ == "__main__":
    main()
