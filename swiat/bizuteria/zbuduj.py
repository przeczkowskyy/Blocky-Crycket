#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Buduje w Roblox Studio kontener Workspace/Bizuteria — serwer biżuterii z sakiew u maga (D-271).

    python -B swiat/bizuteria/zbuduj.py --sucho      # bez Studio: dane, testy, plan
    python -B swiat/bizuteria/zbuduj.py              # buduje / odbudowuje kontener (Studio w trybie Edit)
    python -B swiat/bizuteria/zbuduj.py --skrypty    # tylko moduły i skrypty
    python -B swiat/bizuteria/zbuduj.py --usun
    … [--studio <studio_id>] [--publikacja]

Powstaje tylko Workspace/Bizuteria (atrybut Wygenerowane = true): Moduly/DaneBizuterii, Moduly/LogikaBizuterii,
SerwerBizuterii (Script, Server), Sygnaly/SterowanieSerwera (haczyki prób). W Play serwer tworzy
ReplicatedStorage/Bizuteria (RemoteFunction). Zasady wspólnego miejsca jak w swiat/kuznia/zbuduj.py: placeId gry,
tylko Edit, tylko własny kontener, punkty historii, bez zapisu, publikacji i Lighting.
"""
import argparse
import importlib.util
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))


def _modul(nazwa, sciezka):
    spec = importlib.util.spec_from_file_location(nazwa, sciezka)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nazwa] = m
    spec.loader.exec_module(m)
    return m


PUB = _modul("publikacja_bc", os.path.join(REPO, "tools", "publikacja_bc.py"))
DANE = _modul("dane_bizuterii", os.path.join(TU, "dane.py"))
_KZ = _modul("zbuduj_kuzni_wzor", os.path.join(REPO, "swiat", "kuznia", "zbuduj.py"))  # tylko wzory kodu Luau

MIEJSCE = 129485428021967
ZRODLO = "swiat/bizuteria"
ZRODLA = os.path.join(TU, "zrodla")
KONTENER = "Bizuteria"
SKRYPTY = [
    ("DaneBizuterii.luau", "ModuleScript", "Moduly/DaneBizuterii", None),
    ("LogikaBizuterii.luau", "ModuleScript", "Moduly/LogikaBizuterii", None),
    ("SerwerBizuterii.server.luau", "Script", "SerwerBizuterii", "Server"),
]
FOLDERY = ["Moduly", "Sygnaly"]
INNE = [("BindableFunction", "Sygnaly/SterowanieSerwera")]


def _ustaw_wzor():
    for k, v in (("KONTENER", KONTENER), ("ZRODLO", ZRODLO), ("SKRYPTY", SKRYPTY), ("FOLDERY", FOLDERY), ("INNE", INNE),
                 ("ZRODLA", ZRODLA)):
        setattr(_KZ, k, v)


def zrodla_pakietu():
    w = []
    for plik, klasa, sciezka, kontekst in SKRYPTY:
        with open(os.path.join(ZRODLA, plik), encoding="utf-8-sig") as f:
            w.append((sciezka, klasa, kontekst, f.read().replace("\r\n", "\n"), plik))
    return w


def sprawdz_offline():
    if subprocess.run([sys.executable, "-B", os.path.join(TU, "dane.py"), "--sprawdz"]).returncode != 0:
        sys.exit("BŁĄD: DaneBizuterii.luau nieaktualny — uruchom python -B swiat/bizuteria/dane.py")
    r = subprocess.run([sys.executable, "-B", os.path.join(TU, "testy", "test_bizuterii.py")], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    print("testy:", (r.stderr.strip().splitlines() or ["?"])[-1])
    if r.returncode != 0:
        print(r.stderr[-3000:])
        sys.exit("BŁĄD: testy biżuterii")


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--sucho", action="store_true")
    ap.add_argument("--skrypty", action="store_true")
    ap.add_argument("--usun", action="store_true")
    ap.add_argument("--studio", default=None)
    PUB.dodaj_flage(ap)
    a = ap.parse_args()
    _ustaw_wzor()
    skrot = ""
    zrodla = []
    if not a.usun:
        sprawdz_offline()
        zrodla = PUB.wydanie(zrodla_pakietu(), "bizuteria", a.publikacja, tekst=3, nazwa=0)
        skrot = DANE.tekst()[1]
        print("Kontener: Workspace/%s · Skrot danych: %s" % (KONTENER, skrot))
        for sciezka, klasa, kontekst, tekst, plik in zrodla:
            print("  %-26s → %s (%d znaków)" % (sciezka, klasa, len(tekst)))
    if a.sucho:
        print("sucho: OK")
        return
    for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
        sys.path.insert(0, _s)
    from cel_studio import MIEJSCE as MIEJSCE_GRY, wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    if MIEJSCE_GRY != MIEJSCE:
        sys.exit("BŁĄD: placeId w cel_studio.py ≠ %s" % MIEJSCE)
    try:
        with StudioMCP() as s:
            s.studios(wait=15)
            sid = wybierz_studio(s, a.studio)
            stan = s.call("get_studio_state", {"studio_id": sid})["text"]
            if "Current Studio Mode: Edit" not in stan:
                sys.exit("Studio nie jest w trybie Edit — zatrzymaj Play i spróbuj ponownie.\n" + stan)

            def wykonaj(kod):
                kod = _KZ.NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", str(MIEJSCE)) + kod
                r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
                if r["is_error"]:
                    raise StudioError(r["text"][:3000])
                w = r["text"].strip()
                if w.startswith("STOP"):
                    print(w)
                    sys.exit(2)
                return w

            t0 = time.time()
            if a.skrypty:
                wykonaj('local f = workspace:FindFirstChild("%s") if not f or f:GetAttribute("Wygenerowane") ~= true '
                        'then return "STOP: brak kontenera — zbuduj całość" end '
                        'game:GetService("ChangeHistoryService"):SetWaypoint("%s: przed wymianą skryptów") '
                        'f:SetAttribute("Skrot", "%s") return "OK"' % (KONTENER, KONTENER, skrot))
            else:
                w = wykonaj(_KZ.kod_start(a.usun, time.strftime("%Y-%m-%dT%H:%M:%S"), skrot))
                print("start:", w)
                if a.usun or w != "OK":
                    return
            for sciezka, klasa, kontekst, tekst, plik in zrodla:
                print("  skrypt:", wykonaj(_KZ.kod_skryptu(sciezka, klasa, kontekst, tekst)))
            print("  wydanie:", wykonaj(PUB.kod_kontenera(KONTENER, "bizuteria", a.publikacja)))
            print("gotowe: %s (%.0f s)" % (wykonaj(_KZ.kod_konca("zbudowano")), time.time() - t0))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
