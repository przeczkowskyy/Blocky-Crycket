# -*- coding: utf-8 -*-
"""Wgranie `crycket11_pojedynki.ogg` do Roblox przez okno Studio z grą Crycket 11 (tryb Edit), na konto zalogowane w Studio.

    python swiat/strzaly_dzwiek/wgraj_gre.py

To samo co `tools/roblox_upload_audio.py wgraj-studio`, tylko okno jest wskazane po nazwie pliku: tamto narzędzie zna jedynie okno
głównej gry. Zostają wszystkie blokady: zgoda człowieka na dokładnie ten plik (`zgoda`),
rejestr wgrane.json, limit miesięczny i odmowa Studio, gdy folder nie jest udostępniony (wtedy koniec, bez kopiowania pliku).
Po udanym wgraniu wpisuje numer zasobu do Crycket11/zrodla/klient/Dzwiek.luau (stała NAGRANIE); wtedy gra przechodzi na nowe tory.

Stan z 25.12.2026: Studio odmówiło, bo gra Crycket 11 nie jest opublikowana, a okno bez opublikowanej gry nie ma zgód Open Cloud.
Do tego czasu działa tamto narzędzie (tak wgrano plik 25.12.2026, na polecenie Pawła); numer trzeba wtedy wpisać ręcznie.
Potrzebne w tym oknie: zakresy `asset:read` i `asset:write` oraz folder assets/audio/arkusz dopuszczony do wgrywania.
"""
import datetime as dt
import json
import pathlib
import re
import sys
import time

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "tools"), str(R / "swiat" / "postacie"), str(R / "Crycket11" / "narzedzia")]
import okno  # noqa: E402
import roblox_import as RI  # noqa: E402
import roblox_upload_audio as RA  # noqa: E402
from studio_mcp import StudioError, StudioMCP  # noqa: E402

PLIK, NAZWA = R / "assets" / "audio" / "arkusz" / "crycket11_pojedynki.ogg", "Crycket 11 pojedynki"
DZWIEK = R / "Crycket11" / "zrodla" / "klient" / "Dzwiek.luau"


def wpisz_numer(numer):
    t, ile = re.subn(r'^local NAGRANIE = "[^"]*"', f'local NAGRANIE = "rbxassetid://{int(numer)}"', DZWIEK.read_text(encoding="utf-8"), flags=re.M)
    if ile != 1:
        sys.exit(f"Wgrane jako {numer}, ale w {DZWIEK.name} nie ma stałej NAGRANIE: wpisz numer ręcznie.")
    DZWIEK.write_text(t, encoding="utf-8", newline="\n")


def main():
    blad = RA.problem_pliku(PLIK) or RA.problem_zgody(PLIK)
    if blad:
        sys.exit("NIE WGRANO: " + blad)
    rel, suma = RA.wzgledna(PLIK), RA.sha256(PLIK)
    rejestr = RA.wczytaj(RA.WGRANE, {"wgrane": []})
    stary = [w for w in rejestr["wgrane"] if w.get("plik") == rel and w.get("sha256") == suma]
    if stary:
        if stary[0].get("assetId"):
            wpisz_numer(stary[0]["assetId"])
        sys.exit("Ten plik był już wysyłany: " + json.dumps(stary[0], ensure_ascii=False))
    if RA.wgrane_w_tym_miesiacu() >= RA.LIMIT_MIESIAC_BEZ_WERYFIKACJI:
        sys.exit("NIE WGRANO: miesięczny limit wgrań dźwięku wyczerpany")

    def wpis(**pola):
        w = {"plik": rel, "sha256": suma, "nazwa": NAZWA, "droga": "studio", "kiedy": dt.datetime.now().strftime("%Y-%m-%d %H:%M"), **pola}
        rejestr["wgrane"] = [x for x in rejestr["wgrane"] if (x.get("plik"), x.get("sha256")) != (rel, suma)] + [w]
        RA.zapisz(RA.WGRANE, rejestr)
        return w

    with StudioMCP(timeout=300) as s:
        o = okno.Okno(s)
        if o.tryb == "Play":
            sys.exit("Okno Crycket11 jest w Play: wgrywanie tylko w Edit.")
        kto = json.loads(o.luau(RA.KTO_LUAU, "Edit"))

        def chmura(metoda, adres, body=None, files=None, scopes=("asset:read",)):
            arg = {"method": metoda, "endpoint": adres, "scopes": list(scopes), "studio_id": o.id}
            if body is not None:
                arg["body"] = json.dumps(body)
            if files:
                arg["files"] = files
            r = s.call("open_cloud_invoke", arg, timeout=300)
            kod, dane = RI.rozbierz_odpowiedz(r["text"] or "")
            return kod, dane, r["text"] or "", bool(r["is_error"])

        wpis(etap="wysylanie")  # bez tego zapisu nie wysyłamy
        kod, dane, tekst, zle, wyjatek = 0, None, "", False, None
        try:
            kod, dane, tekst, zle = chmura("POST", "/assets/v1/assets", {"request": {
                "assetType": "Audio", "displayName": NAZWA, "description": "Sound effects for the game.",
                "creationContext": {"creator": {"userId": str(kto["userId"])}}}},
                files=[{"name": "fileContent", "path": str(PLIK)}], scopes=("asset:read", "asset:write"))
        except StudioError as e:
            wyjatek = e
        etap, op, opis = RI.ocen_wyslanie(kod, dane, tekst, wyjatek, zle)
        bez_zgody = "Could not acquire an Open Cloud access token" in (tekst or str(wyjatek or ""))  # Studio odmawia, zanim cokolwiek wyśle
        if etap == "nie_wyslano" or bez_zgody:
            rejestr["wgrane"] = [x for x in rejestr["wgrane"] if (x.get("plik"), x.get("sha256")) != (rel, suma)]
            RA.zapisz(RA.WGRANE, rejestr)
            sys.exit(("NIE WGRANO: okno Crycket11 nie ma zgód Open Cloud. " if bez_zgody else "NIE WGRANO: Studio nie ma dostępu do folderu assets/audio/arkusz. ") + RA.bez_liczb(tekst or wyjatek))
        if etap != "operacja":
            wpis(etap=etap if etap == "odrzucone_zadanie" else "nieznane", kod_http=kod)
            sys.exit(f"{etap}: {opis} {RA.bez_liczb(tekst or wyjatek)}")
        w, koniec, stan = wpis(etap="operacja", operacja=op), time.time() + 90, {"gotowe": False, "asset": "", "moderacja": "", "blad": None}
        while time.time() < koniec and not stan["gotowe"] and not stan["blad"]:
            time.sleep(4)
            stan = RI.wynik_operacji(chmura("GET", f"/assets/v1/operations/{op}")[1])
        w = wpis(etap="gotowe" if stan["asset"] else "blad" if stan["blad"] else "operacja", operacja=op, gotowe=bool(stan["gotowe"]), assetId=stan["asset"] or None,
                 moderacja=stan["moderacja"] or None, blad=RA.bez_liczb(json.dumps(stan["blad"], ensure_ascii=False)) if stan["blad"] else None)
        if stan["asset"]:
            wpisz_numer(stan["asset"])
        print(json.dumps(w, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
