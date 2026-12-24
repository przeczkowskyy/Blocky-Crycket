# -*- coding: utf-8 -*-
"""Próba narzędzi testowych panelu admina w Play (24.12.2026) — bez zapisu człowieka (tools/zapis_prob.py).

    python -B swiat/panel_admina/testy/proba_testow.py <folder wyników POZA repo> [--studio <id>] [--czesc walka|dane|okna|swiat] [--okna]

  --czesc    tylko część próby (każda ok. minuty): walka = T01–T03, dane = T04, T05, T07, okna = T06, swiat = T09; bez tego całość

  T01 zakładki testowe są, dane walk z pięciu krain (25 przeciwników)
  T02 walka testowa ze Strażnikiem każdej krainy: rusza, arena tej krainy, „Zakończ” ją zamyka; bez łupu i XP
  T03 symulacja 200 walk; to samo ziarno = ta sama walka
  T04 animacje: każda postać z listy staje przed graczem i ma klipy; pauza i klatka po klatce
  T05 dane: poziom, Rybki, klasa, Strażnik; „Cofnij” przywraca
  T06 okna: po każdym przycisku widać dokładnie to okno, poprzednie zamknięte (z --okna: zrzut każdego)
  T07 sceny: awans (poziom na serwerze bez zmian), wyklucie, dobicie
  T08 konsola bez błędów panelu
  T09 świat: komplet sprzętu krainy, teleport do krainy i do miasteczka, wyklucie, przelot krainy (kamera scenki)
"""
import json
import os
import re
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "tools")):
    sys.path.insert(0, _s)

H = 'local H = game:GetService("HttpService") '
TEST = H + 'local w = workspace.PanelAdmina.Sygnaly.SterowanieKlienta:Invoke("test", { co = "%s", arg = %s }) return H:JSONEncode(w or {})'
OTWORZ = H + 'return H:JSONEncode(workspace.PanelAdmina.Sygnaly.SterowanieKlienta:Invoke("otworz", "%s") or {})'
GRACZ = H + ('local g = game:GetService("Players"):GetPlayers()[1] return H:JSONEncode({ poziom = g:GetAttribute("Level"), '
             'rybki = g:GetAttribute("Gold"), diamenty = g:GetAttribute("Gems"), xp = g:GetAttribute("XP"), klasa = g:GetAttribute("Class"), '
             'rasa = g:GetAttribute("Race"), gory = g:GetAttribute("PokonalStraznikaPustyni") or false, '
             'ziarno = workspace.PanelAdmina:GetAttribute("TestOstatnieZiarno") or 0 })')
# jedno okno przez panel: czekaj najwyżej 2 s, aż będzie widać DOKŁADNIE jego ekran (poprzednie ma się zamknąć)
OKNO = """
local pg, kam = game:GetService("Players").LocalPlayer.PlayerGui, workspace.CurrentCamera
local function widoczne()
	local w = {}
	for _, n in { "EquipmentPanel", "SkillTree", "OknoKuzni", "OknoEnchantera", "OknoPetow", "OknoIndeksu", "Opcje", "SklepRobux", "OknoQuestow" } do
		local g = pg:FindFirstChild(n)
		if g and g.Enabled then table.insert(w, n) end
	end
	if kam.CameraType == Enum.CameraType.Scriptable then table.insert(w, "kamera") end
	return table.concat(w, "+")
end
workspace.PanelAdmina.Sygnaly.SterowanieKlienta:Invoke("otworz", "Okna")
local w = workspace.PanelAdmina.Sygnaly.SterowanieKlienta:Invoke("test", { co = "okno", arg = "%s" }) or {}
local t0 = os.clock()
repeat task.wait(0.1) until widoczne() == "%s" or os.clock() - t0 > 2
return H:JSONEncode({ ok = w.ok, powod = w.powod, widac = widoczne() })
"""
EKRAN = {"Equipment": "EquipmentPanel", "Skills": "SkillTree", "SkillsTab": "SkillTree", "Pets": "OknoPetow", "Index": "OknoIndeksu",
         "IndexItems": "OknoIndeksu", "Quests": "", "Teleport": "kamera", "Options": "Opcje", "Shop": "SklepRobux", "tablica": "OknoQuestow",
         "tablica_cele": "OknoQuestow", "mistrz_gier": "kamera", "kuznia": "OknoKuzni", "kuznia_szanse": "OknoKuzni", "kuznia_armor": "OknoKuzni",
         "ulepszanie_kuzni": "OknoKuzni", "enchanter": "OknoEnchantera", "enchanter_odds": "OknoEnchantera", "enchanter_spells": "OknoEnchantera",
         "bizuteria": "OknoEnchantera", "ulepszanie_bizuterii": "OknoEnchantera"}  # Quests: szuflada w HUD, bez własnego ekranu
STRAZNICY = {"las": "straznik_lasu", "bagno": "straznik_topieli", "dzungla": "waz_stu_lian", "pustynia": "straznik_klepsydry",
             "gory": "kamienny_pasterz"}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    wyj = os.path.abspath(argv[0])
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    lista = []
    czesc = argv[argv.index("--czesc") + 1] if "--czesc" in argv else None

    def punkt(kod, ok, opis):
        lista.append((kod, "OK" if ok else "BŁĄD", opis))
        log("%s %s — %s" % lista[-1])

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, argv[argv.index("--studio") + 1] if "--studio" in argv else None)

        def call(n, a=None, timeout=None):
            return s.call(n, dict(a or {}, studio_id=sid), timeout=timeout)

        def luau(kod, dm="Client"):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
            if r["is_error"]:
                raise StudioError(r["text"][:600])
            return r["text"].strip()

        def js(kod, dm="Client"):
            w = json.loads(luau(kod, dm))
            return w if isinstance(w, dict) else {}

        def test(co, arg="nil"):
            return js(TEST % (co, arg))

        def zrzut(nazwa):
            try:
                with open(os.path.join(wyj, nazwa + ".jpg"), "wb") as f:
                    f.write(call("screen_capture", {"capture_id": nazwa}, timeout=60)["images"][0])
            except Exception as e:  # noqa: BLE001
                log("zrzut", nazwa, str(e)[:120])

        def czekaj(warunek, limit, co=0.5):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    w = warunek()
                    if w:
                        return w
                except Exception:  # noqa: BLE001
                    pass
                time.sleep(co)
            return None

        if "Current Studio Mode: Edit" not in call("get_studio_state")["text"]:
            sys.exit("Studio nie jest w trybie Edit")
        call("start_stop_play", {"is_start": True})
        try:
            # klasa z serwera, potem prawdziwe kliknięcie PLAY — bez niego ekran wyboru rasy leży na wszystkim
            luau('game:GetService("ReplicatedStorage"):WaitForChild("ChooseClass"):FireServer("Warrior") return "ok"')
            czekaj(lambda: luau('return tostring(workspace.PanelAdmina:GetAttribute("KlientPaneluGotowy"))') == "true", 60)

            def wybor(stan):
                return luau('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("ClassSelect") '
                            'return tostring(g ~= nil and g.Enabled)') == stan

            czekaj(lambda: wybor("true"), 30)
            weszlo = None
            for _ in range(6):
                r = call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                    {"action": "moveTo", "instance_path": "LocalPlayer.PlayerGui.ClassSelect.PlayButton"},
                    {"action": "mouseButtonClick", "mouse_button": "left"}]})
                if r["is_error"]:
                    log("klik PLAY:", r["text"][:200])
                weszlo = czekaj(lambda: wybor("false"), 4)
                if weszlo:
                    break
            punkt("T00", weszlo, "ekran wyboru klasy i rasy zamknięty, rasa " + str(js(GRACZ, "Server").get("rasa")))
            if not weszlo:
                zrzut("brak_wejscia")
                return 1
            time.sleep(2)
            if czesc in (None, "walka"):
                js(OTWORZ % "Walka")
                time.sleep(1)
                zrzut("panel_walka")
                d = js(H + 'task.wait(0.4) local w = workspace.PanelAdmina.Zdalne.PanelAdmina:InvokeServer("test_dane") '
                           'return H:JSONEncode({ ok = w.ok, ile = w.przeciwnicy and #w.przeciwnicy, rasy = w.rasy and #w.rasy })')
                punkt("T01", d.get("ok") and d.get("ile") == 25 and d.get("rasy", 0) >= 6, d)

                przed = js(GRACZ, "Server")
                for kraina, wrog in STRAZNICY.items():
                    js(OTWORZ % "Walka")
                    w = test("walka", '{ kraina = "%s", przeciwnik = "%s", bohater = "wzor", klasa = "mag", poziomPrzeciwnika = 30, '
                                      'poziom = 30, um = { "kula_ognia", "czarna_dziura" }, mana = true }' % (kraina, wrog))
                    st = czekaj(lambda: (lambda x: x if x.get("faza") == "odtwarzanie" and (x.get("tau") or 0) > 1 else None)(test("stan")), 30) or test("stan")
                    test("przewin", "4")
                    time.sleep(1.2)
                    zrzut("walka_" + kraina)
                    test("zakoncz")
                    po = czekaj(lambda: (lambda x: x if not x.get("trwa") else None)(test("stan")), 15) or {}
                    punkt("T02 " + kraina, w.get("ok") and st.get("faza") == "odtwarzanie" and st.get("arena") == kraina and po.get("trwa") is False,
                          {"start": w, "faza": st.get("faza"), "arena": st.get("arena"), "po": po.get("info")})
                po = js(GRACZ, "Server")
                punkt("T02 bez łupu", all(po.get(k) == przed.get(k) for k in ("rybki", "xp", "poziom", "diamenty")),
                      {k: (przed.get(k), po.get(k)) for k in ("rybki", "xp", "poziom", "diamenty")})

                js(OTWORZ % "Walka")
                a = test("symuluj")
                punkt("T03", a.get("ok") and a.get("ile") == 200, {k: a.get(k) for k in ("ok", "powod", "wygrane", "tury")})
                zrzut("panel_symulacja")

            if czesc in (None, "dane"):
                js(OTWORZ % "Animacje")
                ile = test("stan").get("postaci")
                klucze = js(H + 'local w = {} for _, b in game.Players.LocalPlayer.PlayerGui.PanelAdmina.Okno.Animacje.Wiersze:GetDescendants() do '
                            'if b:IsA("TextButton") and b.Parent:FindFirstChild("wojownik") then table.insert(w, b.Name) end end return H:JSONEncode({ k = w })').get("k", [])
                zle = {}
                for k in klucze:
                    w = test("postac", '"%s"' % k)
                    if not w.get("ok") or not w.get("klipow"):
                        zle[k] = w
                test("postac", '"yeti_szronobrody"')
                time.sleep(1)
                zrzut("panel_animacje")
                test("klip", '"atak"')
                time.sleep(0.4)
                kl = [test("klatka"), test("klatka")]
                punkt("T04", ile and ile == len(klucze) and not zle and kl[1].get("pauza") and kl[1].get("czas", 0) > kl[0].get("czas", 9),
                      {"postaci": ile, "zle": zle, "klatki": kl})

                js(OTWORZ % "Dane")
                p0 = js(GRACZ, "Server")
                for arg in ('{ "poziom", 40 }', '{ "rybki", 123456 }', '{ "klasa", "mag" }', '{ "straznik_pustynia", true }'):
                    test("ustaw", arg)
                time.sleep(1)
                p1 = js(GRACZ, "Server")
                zrzut("panel_dane")
                test("cofnij")
                time.sleep(1)
                p2 = js(GRACZ, "Server")
                punkt("T05", (p1["poziom"], p1["rybki"], p1["klasa"], p1["gory"]) == (40, 123456, "Mage", True)
                      and all(p0.get(k) == p2.get(k) for k in ("poziom", "rybki", "klasa", "gory", "diamenty")), {"przed": p0, "po": p1, "cofniete": p2})

                js(OTWORZ % "Sceny")
                time.sleep(1)
                zrzut("panel_sceny")
                p0 = js(GRACZ, "Server")
                test("awans")
                time.sleep(1.5)
                zrzut("scena_awans")
                time.sleep(3)
                p1 = js(GRACZ, "Server")
                jaj = test("jajko", '"jajko_lesne"')
                test("dobicie")
                time.sleep(1.2)
                zrzut("scena_dobicie")
                punkt("T07", p0.get("poziom") == p1.get("poziom") and jaj.get("pety", 0) > 0, {"poziom": (p0.get("poziom"), p1.get("poziom")), "jajko": jaj})

            if czesc in (None, "okna"):
                js(OTWORZ % "Okna")
                time.sleep(1)
                zrzut("panel_okna")
                nazwy = re.findall(r'\{ "[^"]+", "(HUDButtonPressed|OknoMiejsca)", "(\w+)" \}',
                                   open(os.path.join(TU, "..", "zrodla", "KlientTestow.luau"), encoding="utf-8").read())
                nazwy.sort(key=lambda x: EKRAN[x[1]] == "kamera")  # sceny z własną kamerą na końcu
                for zd, nazwa in nazwy:
                    w = js(H + OKNO % ("%s_%s" % (zd, nazwa), EKRAN[nazwa]))
                    if "--okna" in argv:
                        time.sleep(0.5)  # wejście okna trwa ok. pół sekundy
                        zrzut("okno_" + nazwa)
                    punkt("T06 " + nazwa, w.get("ok") and w.get("widac") == EKRAN[nazwa], w)

            if czesc in (None, "swiat"):
                def serwer(akcja, arg):
                    return js(H + 'return H:JSONEncode(workspace.PanelAdmina.Zdalne.PanelAdmina:InvokeServer("%s", "%s") or {})' % (akcja, arg))

                def poz():
                    return js(H + 'local r = game:GetService("Players").LocalPlayer.Character.HumanoidRootPart.Position '
                                  'return H:JSONEncode({ x = r.X, y = r.Y, z = r.Z, kamera = workspace.CurrentCamera.CameraType.Name })')

                w = serwer("test_sprzet", "bagno")
                punkt("T09 sprzęt", w.get("ok") and w.get("ile", 0) > 3, w)
                time.sleep(0.4)  # limit zapytań panelu
                w = serwer("test_teleport", "gory")
                punkt("T09 zamknięta kraina", w.get("ok") is False and w.get("powod") == "zamknieta", w)
                js(OTWORZ % "Dane")
                for k in ("las", "bagno", "dzungla", "pustynia"):
                    test("ustaw", '{ "straznik_%s", true }' % k)
                    time.sleep(0.4)
                p0 = poz()
                for cel in ("las", "gory", "miasteczko"):
                    w = serwer("test_teleport", cel)
                    p1 = czekaj(lambda: (lambda q: q if abs(q["x"] - p0["x"]) + abs(q["z"] - p0["z"]) > 60 else None)(poz()), 6)
                    time.sleep(1)
                    zrzut("teleport_" + cel)
                    punkt("T09 teleport " + cel, w.get("ok") and p1, {"serwer": w, "z": p0, "do": p1})
                    if cel == "las":
                        js(OTWORZ % "Sceny")
                        test("jajko", '"jajko_lesne"')
                        test("wyklucie", '"jelonek_gaju"')
                        kam = czekaj(lambda: poz()["kamera"] == "Scriptable", 6, 0.2)
                        time.sleep(2)
                        zrzut("scena_wyklucie")
                        punkt("T09 wyklucie", kam, "kamera pokazu ruszyła: %s" % kam)
                        czekaj(lambda: poz()["kamera"] == "Custom", 25)
                    p0 = poz()
                czekaj(lambda: poz()["kamera"] == "Custom", 30)  # pierwsze wejście w Góry samo odpala ich przelot
                w = serwer("test_przelot", "las")
                kam = czekaj(lambda: poz()["kamera"] == "Scriptable", 8, 0.2)
                time.sleep(1.5)
                zrzut("scena_przelot")
                punkt("T09 przelot", w.get("ok") and kam, {"serwer": w, "kamera": kam})

            konsola = call("get_console_output")["text"]
            with open(os.path.join(wyj, "konsola.txt"), "w", encoding="utf-8") as f:
                f.write(konsola)
            zle = [x for x in konsola.splitlines() if re.search(r"KlientTestow|SerwerTestow|LogikaTestow|KlientPanelu|SerwerPanelu|PanelAdmina\]", x)
                   and "walka testowa:" not in x]
            punkt("T08", not zle, zle[:8])
        finally:
            call("start_stop_play", {"is_start": False})
    with open(os.path.join(wyj, "lista.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join("%s %s %s" % x for x in lista))
    return 0 if all(x[1] == "OK" for x in lista) else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
