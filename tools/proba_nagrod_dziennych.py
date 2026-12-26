#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba nagród dziennych i mikstur w Play (agent Pawła 26.12.2026, D-353, D-354). Wzór: tools/proba_sklepu_d306.py
(osobny magazyn próby, prawdziwy zapis gracza nietknięty; zakupy udają haczyki tylko-Studio).

    python -B tools/proba_nagrod_dziennych.py <folder wyników POZA repo> [--studio <id>]

  N01 przycisk z kalendarzem na lewo od zębatki; okno DAILY REWARDS otwiera się samo (zrzut n1)
  N02 kliknięcie CLAIM: Rybki dnia 1 dochodzą, drugi odbiór tego samego dnia → „jutro” (zrzut n2)
  N03 szósty dzień: mikstura 2X EXP na 15 minut
  N04 paragony 2X EXP, DIAMOND RUSH i POWER UP: plakietki w HUD (zrzut n4), +3 Diamenty za wygraną, +10% statystyk
  N05 sekcja POTIONS w sklepie (zrzut n5)
  N06 okno WELCOME BACK z pięcioma petami (zrzut n6)
  N07 konsola bez błędów
"""
import io
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), TU):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import proba_sklepu_d306 as D306  # noqa: E402

KOD, H, GR, LP = D306.KOD, D306.H, D306.GR, D306.LP
OKNO = H + LP + '''local g = lp.PlayerGui:FindFirstChild("NagrodyDzienne") local hud = lp.PlayerGui:FindFirstChild("HUD")
local function m(o) return o and { math.floor(o.AbsolutePosition.X), math.floor(o.AbsolutePosition.Y), math.floor(o.AbsoluteSize.X), math.floor(o.AbsoluteSize.Y), o.Visible } end
local c = g and g:FindFirstChild("Claim", true) local l = c and c:FindFirstChild("Label", true) local d = hud and hud:FindFirstChild("DailyButton")
local ot = {} for _, x in lp.PlayerGui:GetChildren() do if x:IsA("ScreenGui") and x.Enabled and x:FindFirstChild("Backdrop") then table.insert(ot, x.Name) end end
local inset = game:GetService("GuiService"):GetGuiInset()
return H:JSONEncode({ otwarte = g and g.Enabled or false, claim = m(c), napis = l and l.Text, kalendarz = m(d), kropka = d and d.Kropka.Visible,
zebatka = m(hud and hud:FindFirstChild("OptionsButton")), okna = ot, inset = inset.Y })'''
ZDALNA = H + 'local w = game.ReplicatedStorage.NagrodyDzienne:InvokeServer("%s") return H:JSONEncode(w)'
STAN = H + GR + '''local s = workspace.StanGracza.Sygnaly.SterowanieSerwera:Invoke("stan", g)
return H:JSONEncode({ zloto = g:GetAttribute("Gold"), gemy = g:GetAttribute("Gems"), poziom = g:GetAttribute("Level"), teraz = workspace:GetServerTimeNow(),
xp = g:GetAttribute("BoostXPDo"), bg = g:GetAttribute("BoostGemyDo"), bs = g:GetAttribute("BoostStatyDo"), pg = g:GetAttribute("PremiaGemowSklep"),
sila = s.modyfikatory and s.modyfikatory.procent and s.modyfikatory.procent.Strength or 0, zrodla = s.zrodlaModyfikatorow })'''
PAKIET = GR + 'local w = workspace.StanGracza.Sygnaly.DanePakietu:Invoke("zapisz", g, "nagrody_dzienne", { d = os.time() // 86400 - 1, n = 5 }) return tostring(w.ok)'
ZERUJ = GR + ('workspace.StanGracza.Sygnaly.DanePakietu:Invoke("zapisz", g, "nagrody_dzienne", { d = 0, n = 0 }) '
              'local w = workspace.StanGracza.Sygnaly.ZapiszTeraz:Invoke(g) return tostring(w.ok)')
WYGRANA = GR + ('local w = workspace.StanGracza.Sygnaly.PrzyznajLup:Invoke(g, { zrodlo = "LasPasGra", wynik = "wygrana", czas = 0, lup = { zloto = 0, doswiadczenie = 0 } }) '
                'workspace.StanGracza.Sygnaly.SterowanieSerwera:Invoke("publikuj", g) return tostring(w.ok)')
PLAKIETKI = H + LP + '''local xp = lp.PlayerGui.HUD:FindFirstChild("XPPanel") local w = {} for _, n in { "xp", "gemy", "staty" } do
local b = xp:FindFirstChild("Boost_" .. n) local t = b and b:FindFirstChild("Czas")
w[n] = b and { b.Visible, t and t.Text, math.floor(b.AbsolutePosition.X), math.floor(b.AbsolutePosition.Y), math.floor(b.AbsoluteSize.X), math.floor(b.AbsoluteSize.Y) } or false end
return H:JSONEncode(w)'''
PRZEWIN = LP + '''local g = lp.PlayerGui.SklepRobux local s = g:FindFirstChild("Sekcja_Potions", true) local l = s and s:FindFirstAncestorWhichIsA("ScrollingFrame")
if not l then return "brak" end l.CanvasPosition = Vector2.new(0, l.CanvasPosition.Y + (s.AbsolutePosition.Y - l.AbsolutePosition.Y) * l.AbsoluteCanvasSize.Y / math.max(1, l.AbsoluteCanvasSize.Y) - 6) return "ok"'''
POWROT = LP + 'lp:SetAttribute("%s", "%s") return "ok"'
PETY = "posazek,epicki,0,5265;tukanik,rzadki,0,3240;lisciolis,rzadki,0,720;nenufarek,zwykly,0,1125;mchowy_slimak,zwykly,0,450"


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    for st in (sys.stdout, sys.stderr):
        if hasattr(st, "reconfigure"):
            st.reconfigure(encoding="utf-8", errors="replace")
    wyj = os.path.abspath(argv[0])
    if os.path.normcase(wyj).startswith(os.path.normcase(REPO)):
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    import zapis_prob  # noqa: E402
    zle = []

    def punkt(kod, ok, opis):
        if not ok:
            zle.append(kod)
        print(time.strftime("%H:%M:%S"), kod, "OK" if ok else "BŁĄD", "—", re.sub(r"Players\.\w+", "Players.<gracz>", str(opis)), flush=True)

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, studio)

        def call(n, a=None, timeout=None):
            return s.call(n, dict(a or {}, studio_id=sid), timeout=timeout)

        def luau(kod, dm):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
            if r["is_error"]:
                raise StudioError(r["text"][:800])
            return (r["text"] or "").strip().strip('"')

        def js(kod, dm):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
            if r["is_error"]:
                raise StudioError(r["text"][:800])
            v = json.loads(r["text"])
            return json.loads(v) if isinstance(v, str) else v

        def zrzut(nazwa):
            from PIL import Image
            r = call("screen_capture", {"capture_id": nazwa, "datamodel_type": "Client"}, timeout=90)
            if r["is_error"] or not r.get("images"):
                print("bez zrzutu", nazwa, (r.get("text") or "")[:200])
                return
            Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(os.path.join(wyj, nazwa + ".jpg"), quality=88)

        def czekaj(f, limit, krok=0.7):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    w = f()
                    if w:
                        return w
                except (StudioError, ValueError):
                    pass
                time.sleep(krok)
            return None

        if "Current Studio Mode: Edit" not in call("get_studio_state")["text"]:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        print("magazyn próby:", zapis_prob._luau(lambda n, a, t: call(n, a, t), zapis_prob.kod_magazynu(), {}), flush=True)
        call("start_stop_play", {"is_start": True})
        try:
            czekaj(lambda: "true" == luau(LP + 'return tostring(lp ~= nil and lp.Character ~= nil)', "Client"), 90)
            for _ in range(12):
                w = js(KOD["wybor_stan"], "Client")
                if w.get("klasa") and w.get("rasa") and not w.get("ekran") and w.get("kamera") == "Custom":
                    break
                call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
                time.sleep(1.6)
            w = js(KOD["wybor_stan"], "Client")
            if not (w.get("klasa") and w.get("rasa")) or w.get("ekran"):
                luau(KOD["wybor"], "Client")
            luau(KOD["ukryj"], "Client")
            luau(KOD["hud_on"], "Client")

            # N01 — okno opcji (nowy wpis CHANGELOG) może być pierwsze: zamykamy je i czekamy na nagrody
            okna = []

            def samo():
                o = js(OKNO, "Client")
                for x in o.get("okna") or []:
                    if x not in okna:
                        okna.append(x)
                if o["otwarte"]:
                    return o
                if "Opcje" in (o.get("okna") or []):
                    luau('game.ReplicatedStorage.HUDButtonPressed:Fire("Options") return "ok"', "Client")
                return None
            o1 = czekaj(samo, 60) or js(OKNO, "Client")
            time.sleep(1.5)
            o1 = js(OKNO, "Client")
            zrzut("n1_okno")
            k, z = o1.get("kalendarz"), o1.get("zebatka")
            punkt("N01", o1["otwarte"] and o1["napis"] == "CLAIM!" and o1["kropka"] and k and z and k[0] + k[2] <= z[0] and k[4], [o1, okna])

            a = js(STAN, "Server")
            c = o1["claim"]
            for y in (c[1] + c[3] // 2, c[1] + c[3] // 2 + (o1.get("inset") or 0)):      # raz bez paska Robloxa, raz z nim
                call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                    {"action": "moveTo", "x": c[0] + c[2] // 2, "y": y}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
                time.sleep(1.5)
                if js(OKNO, "Client")["napis"] != "CLAIM!":
                    break
            o2 = js(OKNO, "Client")
            klik = o2["napis"] != "CLAIM!"
            if not klik:
                print("kliknięcie nie trafiło — odbiór przez zdalną:", js(ZDALNA % "odbierz", "Client"))
            zrzut("n2_po_odbiorze")
            b = js(STAN, "Server")
            time.sleep(0.6)
            d2 = js(ZDALNA % "odbierz", "Client")
            rybki = 5 * (22 + 9 * (int(a["poziom"] or 1) - 1))
            punkt("N02", klik and abs(b["zloto"] - a["zloto"] - rybki) <= max(5, rybki * 0.05) and d2 == {"ok": False, "powod": "jutro"}
                  and str(o2["napis"]).startswith("NEXT IN") and not o2["kropka"],
                  ["klik", klik, a["zloto"], b["zloto"], "oczekiwane", rybki, d2, o2["napis"]])
            luau('game.ReplicatedStorage.HUDButtonPressed:Fire("Daily") return "ok"', "Client")

            luau(PAKIET, "Server")
            time.sleep(0.6)
            d3 = js(ZDALNA % "odbierz", "Client")
            time.sleep(1.5)
            c3 = js(STAN, "Server")
            punkt("N03", (d3.get("odebrano") or {}).get("boostS") == 900 and (c3.get("xp") or 0) - c3["teraz"] > 850, [d3, (c3.get("xp") or 0) - c3["teraz"]])

            pid = "PROBA353-%d" % int(time.time())
            import produkty_roblox as PR
            with io.open(PR.DANE, encoding="utf-8") as f:
                t = f.read()
            par = []
            for i in ("exp15", "gems15", "stats15"):
                nr = int(re.search(r'id = "%s"[^\n]*?produkt = (\d+)' % i, t).group(1))
                par.append(luau(KOD["paragon"] % (nr, pid + i), "Server"))
            time.sleep(2.5)
            e = js(STAN, "Server")
            luau(WYGRANA, "Server")
            time.sleep(1)
            e2 = js(STAN, "Server")
            pl = js(PLAKIETKI, "Client")
            zrzut("n4_plakietki")
            punkt("N04", all(p.endswith("PurchaseGranted") for p in par) and e.get("pg") == 3 and e2["gemy"] - e["gemy"] == 3
                  and "sklep_mikstura" in json.dumps(e["zrodla"]) and e["sila"] >= 0.0999 and all(pl[n] and pl[n][0] for n in pl),
                  [par, "gemy", e["gemy"], e2["gemy"], "siła", e["sila"], pl])

            luau(KOD["pokaz_wszystko"] % "true", "Client")
            luau(KOD["otworz_sklep"], "Client")
            time.sleep(3)
            luau(PRZEWIN, "Client")
            time.sleep(0.8)
            k5 = js(KOD["karty"], "Client")
            zrzut("n5_mikstury")
            ka = k5.get("karty") or {}
            punkt("N05", [ka.get(i) for i in ("exp15", "gems15", "stats15")] == ["49", "39", "29"] and "exp30" not in ka and "Potions" in k5["sekcje"], ka)
            luau(KOD["otworz_sklep"], "Client")
            time.sleep(0.8)

            luau(POWROT % ("RaportZagrody", "%d|10800|85740|4|1|%s" % (int(time.time()), PETY)), "Client")
            time.sleep(5)
            zrzut("n6_powrot")
            o6 = js(OKNO, "Client")
            punkt("N06", len(o6["okna"]) == 1, o6["okna"])

            tekst = call("get_console_output", {}).get("text") or ""
            zl = [l for l in tekst.splitlines() if ("error" in l.lower() or "attempt to" in l or "Stack" in l or "BŁĄD" in l) and "proba" not in l.lower()]
            punkt("N07", not zl, zl[:6])
        finally:
            # magazyn próby pamięta odbiór: zerujemy, żeby następna próba zaczęła od dnia 1 (okno otwiera się samo)
            try:
                print("zerowanie:", luau(ZERUJ, "Server"), flush=True)
            except StudioError as e:
                print("zerowanie nie wyszło:", e)
            print("Stop:", call("start_stop_play", {"is_start": False})["text"][:60], flush=True)
            time.sleep(2)
            print("magazyn:", zapis_prob.koniec(lambda n, a, t: call(n, a, t)), flush=True)
    sys.exit("Nie przeszły: " + ", ".join(zle) if zle else 0)


if __name__ == "__main__":
    main()
