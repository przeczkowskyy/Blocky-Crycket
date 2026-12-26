#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: ulepszarka (UPGRADE w kuźni) pokazuje te same liczby co karta przedmiotu (Paweł 26.12.2026: „broń ma
8k DMG, a w upgraderze 163”). Osobny magazyn próby, zapis gracza nietknięty.

    python -B tools/proba_wartosci_ulepszarki.py <folder wyników POZA repo> [--studio <id>] [--telefon]

  --telefon: to samo na symulowanym Galaxy A06 (układ telefonu, stuknięcia palcem); po próbie symulator wyłączony
  U01 gracz próby dostaje składniki i wykuwa cztery bronie i trzy zbroje (serwer kuźni)
  U02 każdy przedmiot: każdy wiersz ulepszarki zaczyna się od liczby z karty (DMG, ARM, STR…), zrzuty u_<n>
  U03 broń: wartość po ulepszeniu jest wyższa od obecnej, wiersz mieści się w polu (TextFits)
  U04 poziom gracza 999 (duże liczby): dalej to samo co karta, napis się mieści (zrzut u_999)
  K01 konsola bez błędów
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

KOD, H, LP = D306.KOD, D306.H, D306.LP
SRV = (H + 'local g = game:GetService("Players"):GetPlayers()[1] local SK = workspace.Kuznia.Sygnaly.SterowanieSerwera '
       'local SG = workspace.StanGracza.Sygnaly ')
DAJ = SRV + '''SK:Invoke("daj_skladniki", g, { kula_slime = 60, mech_trolla = 60 })
SG.SterowanieSerwera:Invoke("przyznaj", g, { zloto = 200000, doswiadczenie = 0 })
local E = workspace.KowalProba.Kuznia.E g.Character:PivotTo(CFrame.new(E.Position + Vector3.new(0, 3, 5))) task.wait(0.4)
return tostring(g:GetAttribute("Gold"))'''
WYKUJ = H + '''local rf = game:GetService("ReplicatedStorage"):WaitForChild("Kuznia", 10) local o = {}
for _, s in { "Weapon", "Weapon", "Weapon", "Weapon", "Chest", "Helmet", "Boots" } do task.wait(0.5)
local r = rf:InvokeServer("wykuj", "las", s, { kula_slime = 4, mech_trolla = 4 })
table.insert(o, if r.ok then r.przedmiot.id .. ":" .. r.przedmiot.slot else tostring(r.powod)) end return H:JSONEncode(o)'''
OTWORZ = 'game.ReplicatedStorage.OknoMiejsca:Fire("ulepszanie_kuzni") task.wait(2) return "ok"'
STR = 'local str = lp.PlayerGui.OknoKuzni.Holder.Panel.Strony.StronaUlepszania '
# kafle listy: jedyne TextButton z LayoutOrder w ScrollingFrame strony
KAFLE = H + LP + STR + '''local w = {} for _, d in str:GetDescendants() do if d:IsA("ScrollingFrame") then for _, b in d:GetChildren() do
if b:IsA("TextButton") then local c = b.AbsolutePosition + b.AbsoluteSize / 2
table.insert(w, { b.LayoutOrder, c.X, c.Y }) end end end end table.sort(w, function(a, b) return a[1] < b[1] end) return H:JSONEncode(w)'''
# karta: ten sam moduł co w grze, na egzemplarzach z serwera (świeża kopia modułów, gdy polecenie ma własny require)
KARTY = H + LP + '''local cl = lp.PlayerScripts:WaitForChild("Client") local K = require(cl.KuzniaSerwer) local P = require(cl.PodpowiedzPrzedmiotu)
local Stan = require(cl.EkwipunekStan) local o = {} P.porownanie = false
for _, e in K.stan().przedmioty do local uid = Stan.zKuzni(e, true) or e.uid P.pokaz(uid, { zalozony = true }) task.wait(0.1)
local best local w = {} for _, g in lp.PlayerGui:GetDescendants() do if g.Name == "Tooltip" and g.Parent.Name == "PodpowiedzPrzedmiotu" and g.Visible
and g:FindFirstChild("ItemName") then best = g end end
if best then for i = 1, 8 do local s = best:FindFirstChild("Stat" .. i) if s and s.Visible then w[s:FindFirstChild("Name").Text] = s:FindFirstChild("Value").Text end end end
table.insert(o, { uid = e.uid, id = e.id, slot = e.slot, nazwa = best and best.ItemName.Text, staty = w }) P.schowaj() end return H:JSONEncode(o)'''
WIERSZE = H + LP + STR + '''local w = {} for _, r in str:FindFirstChild("Staty", true):GetChildren() do if r:IsA("GuiObject") then local t = {}
for _, d in r:GetChildren() do if d:IsA("TextLabel") then table.insert(t, { d.Text, d.TextFits, math.floor(d.TextBounds.Y), d.AbsolutePosition.X, d.AbsolutePosition.X + d.AbsoluteSize.X - d.TextBounds.X }) end end
table.insert(w, { id = r.Name, t = t }) end end local n = {} for _, d in str:GetDescendants() do if d:IsA("TextLabel") and #d.Text > 3 then table.insert(n, d.Text) end end
return H:JSONEncode({ w = w, napisy = n })'''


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

        def zrzut(nazwa, kam=None):
            from PIL import Image
            a = {"capture_id": nazwa, "datamodel_type": "Client"}
            if kam:
                a.update(camera_position=kam[:3], look_at_position=kam[3:])
            r = call("screen_capture", a, timeout=90)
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
        telefon = "--telefon" in argv
        if telefon:
            luau('local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("samsung_galaxy_a06") task.wait(0.3) '
                 's:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft) task.wait(0.4) return "ok"', "Edit")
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
            luau(KOD["hud_on"], "Client")

            time.sleep(8)
            # przesunięcie narzędzia myszy względem układu okien (telefon: wcięcie ekranu)
            luau('game:GetService("UserInputService").InputBegan:Connect(function(i) if i.Position.X > 0 then '
                 'workspace:SetAttribute("_ProbaDotyk", i.Position.X .. " " .. i.Position.Y) end end) return "ok"', "Client")

            def kliknij(x, y):
                call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                    {"action": "moveTo", "x": x, "y": y}, {"action": "mouseButtonDown", "mouse_button": "left"},
                    {"action": "wait", "wait_time_ms": 100}, {"action": "mouseButtonUp", "mouse_button": "left"}]})
            kliknij(400, 200)
            time.sleep(0.6)
            gdzie = [float(q) for q in luau('return tostring(workspace:GetAttribute("_ProbaDotyk"))', "Client").split()]
            dx, dy = 400 - gdzie[0], 200 - gdzie[1]
            print("przesunięcie kliknięć:", dx, dy)
            print("Rybki:", luau(DAJ, "Server"))
            wyk = js(WYKUJ, "Client")
            punkt("U01", sum(":" in x for x in wyk) == 7, wyk)

            def sprawdz(kod, ile, nazwa):
                karty = js(KARTY, "Client")
                print("karty:", json.dumps(karty, ensure_ascii=False))
                kafle = js(KAFLE, "Client")
                zle_w, zle_m, gorsze = [], [], []
                for n, (_, x, y) in enumerate(kafle[:min(ile, 13) if telefon else ile]):
                    kliknij(x + dx, y + dy)
                    time.sleep(1.1)
                    w = js(WIERSZE, "Client")
                    k = next((q for q in karty if (q["nazwa"] or "?").upper() in [s.upper() for s in w["napisy"]] and
                              all(any(r["t"][-1][0].startswith(v) for r in w["w"] if r["t"][0][0] == s) for s, v in q["staty"].items())), None)
                    opis = {r["t"][0][0]: r["t"][-1][0] for r in w["w"]}
                    print("  kafel", n + 1, k and k["nazwa"], opis, "| karta", k and k["staty"])
                    if k is None:
                        zle_w.append(opis)
                    zle_m += [r["t"][-1] for r in w["w"] if not r["t"][-1][1] or r["t"][-1][4] < r["t"][0][3] + 30]
                    if "DMG" in opis or "BLOCK" in opis:
                        zrzut("%s_%d" % (nazwa, n + 1))
                    if "DMG" in opis and ">" in opis["DMG"]:
                        def g(s):
                            q = s.split("-")[-1].strip()
                            return float(q[:-1]) * 1000 if q.endswith("K") else float(q)
                        a1, b1 = opis["DMG"].split(">")
                        if g(b1) <= g(a1):
                            gorsze.append(opis["DMG"])
                punkt(kod, len(kafle) >= 7 and not zle_w and not zle_m, "kafli %d; inne niż karta: %s; nie mieszczą się: %s" % (len(kafle), zle_w, zle_m))
                return gorsze
            luau(OTWORZ, "Client")
            gorsze = sprawdz("U02", 17, "u")
            punkt("U03", not gorsze, gorsze or "po ulepszeniu więcej niż teraz")
            luau('game:GetService("Players"):GetPlayers()[1]:SetAttribute("Level", 999) return "ok"', "Server")
            time.sleep(0.5)
            sprawdz("U04", 17, "u999")
            kon = call("get_console_output")["text"]
            blad = [x for x in kon.splitlines() if re.search(r"OknoUlepszania|OknoKuzni|PodpowiedzPrzedmiotu", x) and re.search(r"rror|attempt|nil value|:\d+:", x)]
            punkt("K01", not blad, blad[:5] or "brak błędów")
        finally:
            print("Stop:", call("start_stop_play", {"is_start": False})["text"][:60], flush=True)
            if telefon:
                luau('game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() return "ok"', "Edit")
            time.sleep(2)
            print("magazyn:", zapis_prob.koniec(lambda n, a, t: call(n, a, t)), flush=True)
    print("WYNIK:", "wszystko OK" if not zle else "nie przeszły " + ", ".join(zle))
    sys.exit(1 if zle else 0)


if __name__ == "__main__":
    main()
