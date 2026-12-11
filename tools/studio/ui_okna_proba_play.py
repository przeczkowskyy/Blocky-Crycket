#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba UI w Roblox Studio (agent Karola, 11.12.2026; Karol: „UI się baguje, jak się ją włącza… po założeniu /
odłożeniu itemu jest lag”) — sama włącza i wyłącza Play przez tools/studio_mcp.py (znacznik próby: bez zapisu gracza).

    python -B tools/studio/ui_okna_proba_play.py <folder wyników POZA repo> [--studio <id>] [--czekaj 6]

Co mierzy (skrypty w tools/studio/pomiary_ui/, klient):
  U01 wstępne wczytywanie grafik (atrybuty skryptu PreloadUI): skończone przed pierwszym oknem, bez maruderów
  U02 pierwsze otwarcie okien z przycisków HUD (Equipment, Pets, Skills, Index, Forge, Enchanter, Upgrade, Shop):
      ile RÓŻNYCH obrazków jest niewczytanych po ok. 0,1 s od pokazania okna i po ilu ms widać komplet
  U03 drugie otwarcie tych samych okien (porównanie: to, co zostaje i wtedy, to animacja albo obszar poza widokiem)
  U04 zdjęcie i założenie zbroi prawdziwym dwuklikiem w oknie ekwipunku: najdłuższa klatka wobec mediany
  U05 kot w świecie: model bez AnimSaves, klip spoczynku gra, po zmianie stroju nowy model też gra
  U06 konsola bez błędów skryptów
Znane wyjątki (nie są błędem): kuźnia — obrazki poza widocznym obszarem listy nie wczytują się, dopóki gracz nie
przewinie; drzewko — kafle pojawiają się ok. 0,2 s po otwarciu także przy drugim otwarciu.
Pamięć: przy małej ilości wolnej pamięci komputera (11.12: 2,2 GB z 15,8) silnik po ok. 20 s zwalnia część rozgrzanych
grafik i okna otwierane na końcu (sklep, drzewko) znów doczytują 6–12 obrazków (za każdym razem innych). Wolna pamięć
na starcie jest w wyniku (`wolna_pamiec_gb`); BŁĄD przy U02 oceniaj razem z nią.
Wynik: <folder>/ui_okna.json i podsumowanie na ekranie. Logi mogą zawierać nazwę konta — nigdy do repo.
"""
import argparse
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
POMIARY = os.path.join(TU, "pomiary_ui")
OKNA_1 = '{ {"Equipment", "EquipmentPanel"}, {"Pets"}, {"Skills"}, {"Index"}, {"Forge"}, {"Enchanter"}, {"Upgrade"}, {"Shop"} }'
OKNA_2 = '{ {"Equipment", "EquipmentPanel"}, {"Pets"}, {"Skills"}, {"Index"}, {"Forge"}, {"Shop"} }'
WYJATKI = {"Forge", "Skills"}  # opis w nagłówku
EQ = "LocalPlayer.PlayerGui.EquipmentPanel.Panel."


def kod(nazwa, **podstaw):
    with open(os.path.join(POMIARY, nazwa), encoding="utf-8") as f:
        s = f.read()
    for k, v in podstaw.items():
        s = s.replace("__%s__" % k, str(v))
    return s


def wolna_pamiec_gb():
    """Wolna pamięć RAM komputera w GB (tylko Windows; gdzie indziej None)."""
    try:
        import ctypes

        class Stan(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [
                (n, ctypes.c_ulonglong) for n in ("total", "avail", "ptotal", "pavail", "vtotal", "vavail", "ext")]
        st = Stan()
        st.dwLength = ctypes.sizeof(Stan)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):
            return round(st.avail / 2 ** 30, 1)
    except Exception:
        pass
    return None


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--studio", default=None)
    ap.add_argument("--czekaj", type=float, default=6.0, help="sekundy od wejścia do gry do pierwszego okna")
    a = ap.parse_args()
    if os.path.abspath(a.folder).startswith(REPO + os.sep):
        sys.exit("Folder wyników musi leżeć poza repo (logi mogą zawierać nazwę konta).")
    os.makedirs(a.folder, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP  # noqa: E402
    wyniki, oceny = {"wolna_pamiec_gb": wolna_pamiec_gb()}, []
    print("Wolna pamięć komputera: %s GB" % wyniki["wolna_pamiec_gb"])

    def ocen(nazwa, stan, opis=""):
        oceny.append((nazwa, stan, opis))
        print("  %-4s %s %s" % (stan, nazwa, opis))

    with StudioMCP() as s:
        s.studios(wait=15)
        sid = wybierz_studio(s, a.studio)
        if "Current Studio Mode: Edit" not in s.call("get_studio_state", {"studio_id": sid})["text"]:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (ktoś gra?).")

        def luau(tekst, model="Client", limit=180):
            r = s.call("execute_luau", {"code": tekst, "datamodel_type": model, "studio_id": sid}, timeout=limit)
            t = r["text"].strip()
            poczatki = [t.index(z) for z in "[{" if z in t]
            if poczatki:
                try:
                    return json.loads(t[min(poczatki):])
                except ValueError:
                    pass
            return {"tekst": t[:1500]}

        def mysz(sciezka, razy):
            s.call("user_mouse_input", {"datamodel_type": "Client", "studio_id": sid, "actions":
                   [{"action": "moveTo", "instance_path": sciezka}]
                   + [{"action": "mouseButtonClick", "mouse_button": "left"}] * razy}, timeout=60)

        def dwuklik(sciezka):
            luau(kod("eq_nasluch.luau", CZAS=7))
            mysz(sciezka, 2)
            d = luau(kod("eq_odczyt.luau"))
            kl = sorted(k[1] for k in d.get("klatki", [])) or [0]
            return {"mediana_ms": kl[len(kl) // 2], "najdluzsza_ms": kl[-1],
                    "atrybuty": [z for z in d.get("zdarzenia", []) if z[1] == "atrybut"][:6]}

        print("Play: start")
        s.call("start_stop_play", {"is_start": True, "studio_id": sid}, timeout=180)
        kon = ""
        try:
            time.sleep(5)
            luau(kod("gotowy_serwer.luau"), "Server")
            for _ in range(14):
                e = luau(kod("ekran.luau"))
                if e.get("kamera") == "Custom" and e.get("wybor") is False and e.get("klasa"):
                    break
                s.call("user_keyboard_input", {"datamodel_type": "Client", "studio_id": sid,
                                               "actions": [{"action": "keyPress", "key_code": "Return"}]}, timeout=60)
                time.sleep(2)
            else:
                raise RuntimeError("nie udało się przejść wyboru klasy")
            time.sleep(a.czekaj)
            w = wyniki["wczytywanie"] = luau(kod("wczytywanie.luau"))
            ocen("U01 wczytywanie", "OK" if w.get("Pracuje") is False and w.get("Kolejka") == 0 and not w.get("Maruderzy")
                 and (w.get("Podgrzane") or 0) > 300 else "BŁĄD", json.dumps(w, ensure_ascii=False))
            for etykieta, okna, czas in (("U02 pierwsze otwarcie", OKNA_1, 2.5), ("U03 drugie otwarcie", OKNA_2, 1.2)):
                lista = luau(kod("okna.luau", OKNA=okna, CZAS=czas), limit=240)
                wyniki[etykieta] = lista
                if not isinstance(lista, list):
                    ocen(etykieta, "BŁĄD", str(lista)[:300])
                    continue
                for o in lista:
                    pozne = len(o.get("pozne") or [])
                    wyjatek = o["przycisk"] in WYJATKI
                    stan = "?" if not o.get("gui") else "OK" if pozne == 0 else "?" if wyjatek else "BŁĄD"
                    ocen("%s %s" % (etykieta, o["przycisk"]), stan, "spóźnionych obrazków %d, komplet po %s ms%s" % (
                        pozne, o.get("wszystkie_wczytane_ms"), " (znany wyjątek)" if wyjatek and pozne else ""))
            luau('local g = game:GetService("Players").LocalPlayer.PlayerGui.EquipmentPanel if not g.Enabled then '
                 'game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("Equipment") task.wait(0.8) end return "{}"')
            z = wyniki["zdejmij"] = dwuklik(EQ + "Character.EquipSlots.Slot_Chest")
            mysz(EQ + "TabArmor", 1)
            time.sleep(1)
            n = wyniki["zaloz"] = dwuklik(EQ + "BackpackGrid.BagSlot01")
            for nazwa, r in (("zdjęcie", z), ("założenie", n)):
                ocen("U04 " + nazwa, "OK" if r["atrybuty"] and r["najdluzsza_ms"] <= 2.5 * max(r["mediana_ms"], 16) else
                     "?" if not r["atrybuty"] else "BŁĄD", "najdłuższa klatka %s ms, mediana %s ms, zmian stroju %d" % (
                         r["najdluzsza_ms"], r["mediana_ms"], len(r["atrybuty"])))
            k = wyniki["kot"] = luau(kod("kot.luau"))
            stany = [k.get(x) or {} for x in ("przed", "po_zmianie", "po_powrocie")]
            ocen("U05 kot", "OK" if all(st.get("stawow_w_ruchu", 0) > 0 and st.get("animsaves") is False for st in stany)
                 and stany[1].get("elementow", 0) > stany[0].get("elementow", 0) == stany[2].get("elementow", -1) else "BŁĄD",
                 "elementów %s → %s → %s, stawów w ruchu %s, najdłuższa klatka %s ms" % (
                     stany[0].get("elementow"), stany[1].get("elementow"), stany[2].get("elementow"),
                     [st.get("stawow_w_ruchu") for st in stany], k.get("najdluzsza_klatka_ms")))
        finally:
            try:
                kon = s.call("get_console_output", {"studio_id": sid}, timeout=60)["text"]
            finally:
                print("Play: stop")
                s.call("start_stop_play", {"is_start": False, "studio_id": sid}, timeout=180)
        zle = [l for l in kon.splitlines() if re.search(r"(?i)(stack begin|attempt to|^\s*error|: error)", l)
               and "AssistantCommand" not in l]
        ocen("U06 konsola", "OK" if not zle else "BŁĄD", " | ".join(x[:160] for x in zle[:6]))
    wyniki["oceny"] = oceny
    with open(os.path.join(a.folder, "ui_okna.json"), "w", encoding="utf-8") as f:
        json.dump(wyniki, f, ensure_ascii=False, indent=1)
    licz = {st: sum(1 for o in oceny if o[1] == st) for st in ("OK", "?", "BŁĄD")}
    print("RAZEM: OK %d, ? %d, BŁĄD %d → %s" % (licz["OK"], licz["?"], licz["BŁĄD"], os.path.join(a.folder, "ui_okna.json")))
    sys.exit(1 if licz["BŁĄD"] else 0)


if __name__ == "__main__":
    main()
