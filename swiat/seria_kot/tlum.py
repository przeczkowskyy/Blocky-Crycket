#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Robi z listy nicków opisy kotów do tłumu (plik osób dla `wdroz.py --dawni`), bez ręcznego dobierania strojów.

    python -B swiat/seria_kot/tlum.py <nicki.txt> <folder poza repo> [--ile 66]

Nicki (po jednym w wierszu, „#” = pomiń) podali sami widzowie; lista i wynik leżą poza repo. Z publicznego awatara bierzemy
kolor skóry (futro), kolor koszulki i spodni z obrazka oraz jedną rzecz na głowę: włosy, a gdy ich brak, czapkę. Broń, krew,
maski i rzeczy zasłaniające twarz odpadają po nazwie. Wynik: tlum.json, arkusz awatarów tlum_arkusz.png. Kto ma dostać własną
scenkę, dostaje opis ręczny w osoby.json.
"""
import argparse
import colorsys
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ZLE = re.compile(r"(?i)gun|rifle|pistol|sword|knife|blade|axe|weapon|bomb|blood|gore|kill|murder|dead|corpse|skull|hollow|mask|helmet|"
                 r"hood|head\b|headless|suit|costume|face|horror|scary|demon|devil|cigar|smok|beer|weed|nazi|cross\b|aura|bag")
SIEC = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}


def pobierz(adres, dane=None, surowe=False):
    r = urllib.request.Request(adres, data=json.dumps(dane).encode() if dane else None, headers=SIEC)
    b = urllib.request.urlopen(r, timeout=30).read()
    return b if surowe else json.loads(b)


def porcje(l, n):
    return [l[i:i + n] for i in range(0, len(l), n)]


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexa(k):
    return "%02X%02X%02X" % tuple(max(0, min(255, round(x))) for x in k)


def mieszaj(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def nie_czarny(k, v_min=0.2, v_max=0.97):
    """Czysta czerń i czysta biel gubią kształt bryły w świetle filmu."""
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in k))
    return tuple(255 * x for x in colorsys.hsv_to_rgb(h, s, max(v_min, min(v_max, v))))


def _piksele(o):
    b = o.tobytes()
    return [tuple(b[i:i + 4]) for i in range(0, len(b), 4)]


def srodkowy(obraz, x0, y0, x1, y1):
    w, h = obraz.size
    px = [p[:3] for p in _piksele(obraz.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))) if p[3] > 200]
    if len(px) < 40:
        return None
    return tuple(sorted(p[i] for p in px)[len(px) // 2] for i in range(3))


def opis(nick, nr, awatar, obraz):
    skora = rgb((awatar.get("bodyColor3s") or {}).get("headColor3") or "C99B6A")
    futro = nie_czarny(skora, 0.24)
    jasne = sum(futro) / 3
    kosz = nie_czarny(srodkowy(obraz, .44, .40, .56, .52) or (90, 110, 150), 0.12)
    spod = nie_czarny(srodkowy(obraz, .42, .66, .58, .76) or (50, 60, 90), 0.12)
    kolory = {"futro": hexa(futro), "pregi": hexa(mieszaj(futro, (0, 0, 0), .2) if jasne > 90 else mieszaj(futro, (255, 255, 255), .16)),
              "mordka": hexa(mieszaj(futro, (255, 255, 255), .62)), "koszulka": hexa(kosz), "spodenki": hexa(spod),
              "ucho": hexa(mieszaj(futro, (238, 140, 140), .6))}
    rzeczy = [a for a in awatar.get("assets", []) if not ZLE.search(a["name"])]
    wybor = [a for a in rzeczy if a["assetType"]["name"] == "HairAccessory"][:1] or [a for a in rzeczy if a["assetType"]["name"] == "Hat"][:1]
    rodzaj = {a["assetType"]["name"]: str(a["id"]) for a in wybor}
    # „uzytkownik” 0 = lekki szablon (awatary.luau): zwykłe ciało i jedna rzecz na głowie, bez reszty stroju
    return {"id": "t%02d" % nr, "nick": nick, "uzytkownik": 0, "konto": awatar["_id"], "glowa": hexa(futro), "rece": hexa(futro),
            "tulow": hexa(kosz), "nogi": hexa(spod), "wlosy": rodzaj.get("HairAccessory", ""), "czapka": rodzaj.get("Hat", ""),
            "kot": {"kolory": kolory, "gag": "kiwa", "czeka": True}, "_rzecz": wybor[0]["name"] if wybor else ""}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nicki")
    ap.add_argument("folder")
    ap.add_argument("--ile", type=int, default=66)
    a = ap.parse_args()
    from PIL import Image, ImageDraw
    with open(a.nicki, encoding="utf-8") as f:
        nicki = [w.strip() for w in f if w.strip() and not w.startswith("#")]
    konta = {}
    for p in porcje(nicki, 90):
        for k in pobierz("https://users.roblox.com/v1/usernames/users", {"usernames": p, "excludeBannedUsers": True})["data"]:
            konta[k["requestedUsername"].lower()] = (k["id"], k["name"])
    nicki = [n for n in nicki if n.lower() in konta]
    obrazy = {}
    for p in porcje([konta[n.lower()][0] for n in nicki], 90):
        for k in pobierz("https://thumbnails.roblox.com/v1/users/avatar?userIds=%s&size=420x420&format=Png&isCircular=false"
                         % ",".join(map(str, p)))["data"]:
            if k.get("state") == "Completed" and k.get("imageUrl"):
                obrazy[k["targetId"]] = k["imageUrl"]

    def jeden(n):
        nr, nazwa = konta[n.lower()]
        if nr not in obrazy:
            return None
        plik = os.path.join(a.folder, "pamiec", str(nr))
        for proba in range(5):  # Roblox odrzuca zbyt częste pytania (429): zapamiętujemy odpowiedzi i ponawiamy po przerwie
            try:
                if not os.path.isfile(plik + ".json"):
                    b = pobierz("https://avatar.roblox.com/v2/avatar/users/%d/avatar" % nr, surowe=True)
                    with open(plik + ".json", "wb") as f:
                        f.write(b)
                if not os.path.isfile(plik + ".png"):
                    b = pobierz(obrazy[nr], surowe=True)
                    with open(plik + ".png", "wb") as f:
                        f.write(b)
                with open(plik + ".json", encoding="utf-8") as f:
                    aw = json.load(f)
                with Image.open(plik + ".png") as o:
                    ob = o.convert("RGBA")
                break
            except (OSError, ValueError) as e:
                blad = e
                time.sleep(4 * (proba + 1))
        else:
            print("pomijam konto nr %d z listy: %s" % (nicki.index(n) + 1, blad))
            return None
        aw["_id"] = nr
        return nazwa, aw, ob

    os.makedirs(os.path.join(a.folder, "pamiec"), exist_ok=True)
    with ThreadPoolExecutor(3) as pula:
        dane = [d for d in pula.map(jeden, nicki[:a.ile + 4]) if d][:a.ile]
    osoby = [opis(n, i + 1, aw, ob) for i, (n, aw, ob) in enumerate(dane)]
    with open(os.path.join(a.folder, "tlum.json"), "w", encoding="utf-8") as f:
        json.dump(osoby, f, ensure_ascii=False, indent=1)
    kol, bok = 11, 170
    ark = Image.new("RGB", (kol * bok, ((len(osoby) + kol - 1) // kol) * (bok + 34)), (190, 195, 200))
    d = ImageDraw.Draw(ark)
    for i, (o, (_, _, ob)) in enumerate(zip(osoby, dane)):
        x, y = i % kol * bok, i // kol * (bok + 34)
        m = ob.resize((bok, bok))
        ark.paste(m, (x, y), m)
        for j, k in enumerate(("futro", "koszulka", "spodenki")):
            d.rectangle((x + j * 22 + 4, y + bok - 20, x + j * 22 + 24, y + bok - 2), fill="#" + o["kot"]["kolory"][k])
        d.text((x + 3, y + bok), "%d %s" % (i + 1, o["nick"][:19]), fill=(0, 0, 0), font_size=14)
        d.text((x + 3, y + bok + 16), o["_rzecz"][:24], fill=(60, 60, 60), font_size=11)
    ark.save(os.path.join(a.folder, "tlum_arkusz.png"))
    print("koty: %d, bez rzeczy na głowie: %d" % (len(osoby), sum(not o["_rzecz"] for o in osoby)))


if __name__ == "__main__":
    main()
