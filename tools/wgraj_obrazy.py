#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wgrywa obrazy PNG do Roblox przez Studio (konto zalogowane w Studio) i prowadzi rejestr numerów — ogólna wersja
swiat/postacie/ikony_broni.py (ta sama droga, te same bezpieczniki).

    python -B tools/wgraj_obrazy.py wgraj --rejestr <plik.json> --zgoda "<kto, kiedy, cytat>" [--opis "<…>"] \
        [--luau <Modul.luau>] [--sucho] <plik.png> [<plik.png> …]
    python -B tools/wgraj_obrazy.py moderacja --rejestr <plik.json>
    python -B tools/wgraj_obrazy.py luau --rejestr <plik.json> --luau <Modul.luau>

Zasady (jak w ikony_broni.py):
- Klucz = nazwa pliku bez .png. Obraz z numerem i tym samym sha256 nigdy nie jest wgrywany drugi raz.
- Numer operacji zapisuje się w rejestrze PRZED czekaniem na wynik — przerwane wgrywanie przy następnym razie tylko
  dopytuje o operację. Niewiadomy wynik wysłania = nie wysyłamy drugi raz (pole operacja_nieznana).
- Studio przyjmuje pliki tylko z zatwierdzonych folderów: plik idzie na czas wysyłki przez kopię w
  swiat/postacie/wynik/_wgrywanie (folder wyników postaci), potem kopia znika.
- Gra należy do innego konta niż obrazy, więc grze nadaje się prawo „Use”.
- Wgrywać tylko po wyraźnym „tak” człowieka dla tych plików; treść zgody zapisuje się w rejestrze (--zgoda).
- assets/manifest.json nie jest ruszany.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
POCZEKALNIA = os.path.join(REPO, "swiat", "postacie", "wynik", "_wgrywanie")


def rel(p):
    return os.path.relpath(os.path.abspath(p), REPO).replace(os.sep, "/")


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def wczytaj(rejestr):
    if os.path.isfile(rejestr):
        with open(rejestr, encoding="utf-8") as f:
            return json.load(f)
    return {}


def zapisz(rejestr, d):
    d.setdefault("opis", "Obrazy wgrane do Roblox. Rejestr pisze tools/wgraj_obrazy.py — nie edytować ręcznie.")
    tmp = rejestr + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")
    # folder repo bywa synchronizowany z chmurą: synchronizacja potrafi na chwilę zablokować plik (WinError 5) — ponów, zamiast przerywać
    # wgrywanie w połowie (29.11.2026: przerwane po 51 z 79 obrazów)
    for proba in range(20):
        try:
            os.replace(tmp, rejestr)
            return
        except PermissionError:
            if proba == 19:
                raise
            time.sleep(0.5)


KTO = r"""
local SS = game:GetService("StudioService")
return game:GetService("HttpService"):JSONEncode({ placeId = game.PlaceId, universeId = game.GameId, userId = SS:GetUserId() })
"""

RESOLVE = r'''
local IS = game:GetService("InsertService")
local wyn = {}
for _, id in __IDS__ do
	local ok, m = pcall(IS.LoadAsset, IS, id)
	local img = nil
	if ok and m then
		local d = m:FindFirstChildWhichIsA("Decal", true)
		img = d and d.Texture:match("%d+")
		m:Destroy()
	end
	table.insert(wyn, tostring(id) .. "=" .. tostring(img))
end
return table.concat(wyn, ",")
'''


class Chmura:
    def __init__(self, s, sid, RI):
        self.s, self.sid, self.RI = s, sid, RI

    def __call__(self, metoda, endpoint, body=None, files=None, scopes=("asset:read",)):
        arg = {"method": metoda, "endpoint": endpoint, "scopes": list(scopes), "studio_id": self.sid}
        if body is not None:
            arg["body"] = json.dumps(body)
        if files:
            arg["files"] = files
        wynik = self.s.call("open_cloud_invoke", arg, timeout=300)
        kod, dane = self.RI.rozbierz_odpowiedz(wynik["text"] or "")
        return kod, dane, wynik["text"] or "", bool(wynik["is_error"])


def _sesja():
    sys.path.insert(0, TU)
    sys.path.insert(0, os.path.join(REPO, "swiat", "postacie"))
    import roblox_import as RI
    from studio_mcp import StudioMCP, StudioError, first_studio_id
    return RI, StudioMCP, StudioError, first_studio_id


def moderacja_zasobu(chmura, RI, asset):
    kod, dane, _t, _b = chmura("GET", "/assets/v1/assets/%s?readMask=moderationResult" % asset)
    if kod == 200 and dane:
        return RI.moderacja_z_zasobu(dane) or "?"
    return "? (HTTP %s)" % kod


def nadaj_uzycie(chmura, universe, ids):
    ok_wszystkie = []
    for i in range(0, len(ids), 20):
        kawalek = ids[i:i + 20]
        kod, dane, _t, _b = chmura("PATCH", "/asset-permissions-api/v1/assets/permissions", {
            "subjectType": "Universe", "subjectId": str(universe), "action": "Use",
            "requests": [{"assetId": int(x)} for x in kawalek]}, scopes=("asset-permissions:write",))
        ok_wszystkie += [str(x) for x in (dane or {}).get("successAssetIds") or []]
    print("prawo Use dla gry: %d z %d" % (len(ok_wszystkie), len(ids)))
    return set(ok_wszystkie)


def cmd_wgraj(a):
    d = wczytaj(a.rejestr)
    ob = d.setdefault("obrazy", {})
    for p in a.pliki:
        if not os.path.isfile(p):
            raise SystemExit("brak pliku: " + p)
        k = os.path.splitext(os.path.basename(p))[0]
        e = ob.setdefault(k, {})
        if e.get("sha256") and e["sha256"] != sha(p) and e.get("obraz"):
            print("  %s: plik zmienił się po wgraniu (obraz %s) — wgraj wyśle nową wersję" % (k, e["obraz"]))
            if not a.sucho:
                stare = {x: e.pop(x) for x in ("obraz", "decal", "wgrany_sha256", "uzycie_gry", "moderacja",
                                               "moderacja_decal", "operacja", "operacja_sha256", "wgrano") if x in e}
                e.setdefault("historia", []).append(stare)
        e.update({"plik": rel(p), "sha256": sha(p)})
    if a.opis:
        d["opis_zestawu"] = a.opis
    # 29.11.2026: rejestr z kilku partii — nie gub poprzedniej zgody (dopisz), a zgodę zapisz też przy każdym wgranym obrazie
    if d.get("zgoda") and a.zgoda not in d["zgoda"]:
        d["zgoda"] = d["zgoda"] + " | " + a.zgoda
    else:
        d["zgoda"] = a.zgoda
    lista = [k for k, e in ob.items() if not (e.get("obraz") and e.get("wgrany_sha256") == e["sha256"])]
    print("do wgrania / dokończenia: %d" % len(lista))
    if a.sucho:
        for k in lista:
            print("  %-28s %s (%d B)" % (k, ob[k]["plik"], os.path.getsize(os.path.join(REPO, ob[k]["plik"]))))
        print("sucho: nic nie wysłano")
        return
    zapisz(a.rejestr, d)
    if lista:
        RI, StudioMCP, StudioError, first_studio_id = _sesja()
        with StudioMCP(timeout=300) as s:
            sid = a.studio or first_studio_id(s)
            r = s.call("execute_luau", {"code": KTO, "datamodel_type": "Edit", "studio_id": sid}, timeout=60)
            kto = json.loads(r["text"].strip())
            if kto["placeId"] != RI.PLACE_ID:
                raise SystemExit("To nie jest miejsce gry — nic nie wysłano.")
            chmura = Chmura(s, sid, RI)

            def wyslij(k, sciezka):
                try:
                    kod, dane, tekst, blad = chmura("POST", "/assets/v1/assets", {"request": {
                        "assetType": "Decal", "displayName": ("BC " + k)[:50],
                        "description": "Blocky&Crycket: " + (a.opis or k)[:200],
                        "creationContext": {"creator": {"userId": str(kto["userId"])}}}},
                        files=[{"name": "fileContent", "path": sciezka}], scopes=("asset:read", "asset:write"))
                    return RI.ocen_wyslanie(kod, dane, tekst, None, blad)
                except StudioError as ex:
                    return RI.ocen_wyslanie(0, None, "", ex, True)

            try:
                for k in lista:
                    e = ob[k]
                    plik = os.path.join(REPO, e["plik"])
                    op = e.get("operacja") if e.get("operacja_sha256") == sha(plik) else None
                    if not op:
                        if e.get("operacja_nieznana") == sha(plik):
                            print("  %s: poprzednie wysłanie skończyło się niewiadomą — nie wysyłam drugi raz" % k)
                            continue
                        os.makedirs(POCZEKALNIA, exist_ok=True)
                        kopia = os.path.join(POCZEKALNIA, k + ".png")
                        shutil.copyfile(plik, kopia)
                        try:
                            etap, op, opis = wyslij(k, kopia)
                        finally:
                            os.remove(kopia)
                        if etap != "operacja":
                            print("  %s: NIE WGRANO (%s: %s)" % (k, etap, str(opis)[:200]))
                            if etap == "nieznane":
                                e["operacja_nieznana"] = sha(plik)
                                zapisz(a.rejestr, d)
                            if etap == "nie_wyslano":
                                raise SystemExit("Studio nie przyjęło pliku z folderu wyników postaci — przerywam.")
                            continue
                        e.update({"operacja": op, "operacja_sha256": sha(plik), "wgrano": time.strftime("%Y-%m-%d %H:%M"), "zgoda": a.zgoda})
                        zapisz(a.rejestr, d)
                    stan = {"asset": ""}
                    koniec = time.time() + 120
                    while time.time() < koniec:
                        _k, dane, _t, _b = chmura("GET", "/assets/v1/operations/%s" % op)
                        stan = RI.wynik_operacji(dane)
                        if stan["gotowe"] or stan["blad"]:
                            break
                        time.sleep(3)
                    if not stan.get("asset"):
                        print("  %s: operacja bez numeru zasobu (%s) — powtórz wgraj później" % (k, stan.get("blad")))
                        continue
                    e.update({"decal": str(stan["asset"]), "moderacja_decal": stan.get("moderacja") or "?"})
                    zapisz(a.rejestr, d)
                    print("  %s: decal %s" % (k, stan["asset"]))
            finally:
                if os.path.isdir(POCZEKALNIA):
                    try:
                        os.rmdir(POCZEKALNIA)
                    except OSError:
                        pass
            brak = {k: e["decal"] for k, e in ob.items() if e.get("decal") and not e.get("obraz")}
            if brak:
                time.sleep(3)
                kod = RESOLVE.replace("__IDS__", "{" + ",".join(str(int(v)) for v in brak.values()) + "}")
                r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=300)
                if r["is_error"]:
                    raise SystemExit("Studio: " + r["text"][:300])
                pary = dict(x.split("=") for x in r["text"].strip().strip('"').split(","))
                for k, dec in brak.items():
                    img = pary.get(str(dec))
                    if img and img != "nil":
                        ob[k].update({"obraz": str(img), "wgrany_sha256": ob[k].get("operacja_sha256") or ob[k]["sha256"]})
                    else:
                        print("  %s: brak numeru obrazu (moderacja w toku?) — powtórz wgraj" % k)
                zapisz(a.rejestr, d)
            ids = [e["obraz"] for e in ob.values() if e.get("obraz") and not e.get("uzycie_gry")]
            if ids:
                ok = nadaj_uzycie(chmura, kto["universeId"], ids)
                for e in ob.values():
                    if e.get("obraz") in ok:
                        e["uzycie_gry"] = True
                zapisz(a.rejestr, d)
            for k, e in ob.items():
                if e.get("obraz"):
                    e["moderacja"] = moderacja_zasobu(chmura, RI, e["obraz"])
            zapisz(a.rejestr, d)
    for k, e in sorted(ob.items()):
        print("  %-28s obraz %-16s %s" % (k, e.get("obraz") or "-", e.get("moderacja") or "-"))
    if a.luau:
        cmd_luau(a)


def cmd_moderacja(a):
    d = wczytaj(a.rejestr)
    RI, StudioMCP, StudioError, first_studio_id = _sesja()
    with StudioMCP(timeout=300) as s:
        chmura = Chmura(s, a.studio or first_studio_id(s), RI)
        for k, e in d.get("obrazy", {}).items():
            if e.get("obraz"):
                e["moderacja"] = moderacja_zasobu(chmura, RI, e["obraz"])
                print("  %-28s %s" % (k, e["moderacja"]))
    zapisz(a.rejestr, d)


def cmd_luau(a):
    d = wczytaj(a.rejestr)
    wiersze = ['\t%s = "rbxassetid://%s",' % (k, e["obraz"]) for k, e in sorted(d.get("obrazy", {}).items()) if e.get("obraz")]
    straznik = ('if not game:GetService("RunService"):IsStudio() then\n\treturn {}\nend\n\n'
                if getattr(a, "straznik_studio", False) else "")
    tekst = ("--[[\n\tWYGENEROWANE przez tools/wgraj_obrazy.py z %s (nie edytować ręcznie).\n\t%s\n]]\n%sreturn {\n"
             % (rel(a.rejestr), d.get("opis_zestawu") or "", straznik) + "\n".join(wiersze) + "\n}\n")
    os.makedirs(os.path.dirname(os.path.abspath(a.luau)), exist_ok=True)
    with open(a.luau, "w", encoding="utf-8", newline="\n") as f:
        f.write(tekst)
    print("%s: %d obrazów" % (rel(a.luau), len(wiersze)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="co", required=True)
    w = sub.add_parser("wgraj")
    w.add_argument("--rejestr", required=True)
    w.add_argument("--zgoda", required=True)
    w.add_argument("--opis", default="")
    w.add_argument("--luau", default=None)
    w.add_argument("--straznik-studio", action="store_true", help="moduł pakietu próbnego: strażnik Studio na początku")
    w.add_argument("--sucho", action="store_true")
    w.add_argument("--studio", default=None)
    w.add_argument("pliki", nargs="+")
    m = sub.add_parser("moderacja")
    m.add_argument("--rejestr", required=True)
    m.add_argument("--studio", default=None)
    lu = sub.add_parser("luau")
    lu.add_argument("--rejestr", required=True)
    lu.add_argument("--luau", required=True)
    lu.add_argument("--straznik-studio", action="store_true", help="moduł pakietu próbnego: strażnik Studio na początku")
    a = ap.parse_args()
    {"wgraj": cmd_wgraj, "moderacja": cmd_moderacja, "luau": cmd_luau}[a.co](a)


if __name__ == "__main__":
    main()
