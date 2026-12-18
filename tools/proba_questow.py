#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba nowych questów w Play (D-280, 15.12.2026) — liczniki z prawdziwych źródeł, odbiór nagród, okno z listą.

    python -B tools/proba_questow.py <folder wyników POZA repo> [--studio <id>]

Play przez tools/studio_mcp.py (znacznik próby: świeży gracz w pamięci, bez prawdziwego zapisu; poradnik wyłączony).
Gracz wybiera klasę, potem serwer próby:
  Q01 kuźnia: Rybki (StanGracza „nagroda”), składniki i token (haczyk kuźni), wykucie „OffHand” bez broni w ręku —
      pierwsze wykucie daje broń i zakłada ją samo (D-280); licznik „wykucia” → FIRST FORGE gotowe, HOT IRON 1/3
  Q02 atrybuty zapisu postępu: PokonalStraznikaLasu, WidzialPrzelotBagna → FOREST GUARDIAN, SWAMP EXPLORER gotowe
  Q03 wygrana ze Strażnikiem przez Sygnaly/WynikWalki Lasu → GUARDIAN HUNT gotowe, FOREST PATROL 1/5, FOREST HUNTER 1/50
  Q04 udane ulepszenie do B (ServerStorage.QuestPostep "ocena_B", jak serwer kuźni) → SHARP EDGE, FINE STEEL gotowe,
      MASTERWORK nie, WHETSTONE 1/3
  Q05 odbiór pięciu nowych questów przez ReplicatedStorage.Questy "odbierz" (klient) — Rybki i Diamenty rosną o nagrodę
  Q06 okno tablicy: DAILY (8 wierszy) i GOALS (27 wierszy; +2 Pustyni 18.12, D-302; +DESERT EXPLORER 18.12) w przewijanej liście, kolejność CLAIM → w toku → DONE,
      zrzuty góry i dołu listy
  Q07 konsola bez błędów questów i kuźni.
Nazwy kont w zapisanych wynikach są maskowane.
"""
import io
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), TU):
    if _s not in sys.path:
        sys.path.insert(0, _s)

H = 'local H = game:GetService("HttpService") '
GR = 'local g = game:GetService("Players"):GetPlayers()[1] '
KOD = {
    "wybor_stan": (H + 'local lp = game:GetService("Players").LocalPlayer local g = lp.PlayerGui:FindFirstChild("ClassSelect") '
                   'return H:JSONEncode({ ekran = g ~= nil and g.Enabled, klasa = lp:GetAttribute("Class") or false, '
                   'rasa = lp:GetAttribute("Race") or false, kamera = workspace.CurrentCamera.CameraType.Name })'),
    "wybor": ('local RS = game:GetService("ReplicatedStorage") RS:WaitForChild("ChooseClass"):FireServer("Warrior") '
              'task.wait(0.8) RS:WaitForChild("ChooseRace"):FireServer("Elf") task.wait(0.8) '
              'local lp = game:GetService("Players").LocalPlayer local s = lp.PlayerGui:FindFirstChild("ClassSelect") '
              'if s then s.Enabled = false end local hud = lp.PlayerGui:FindFirstChild("HUD") if hud then hud.Enabled = true end '
              'return tostring(lp:GetAttribute("Class"))'),
    "questy": H + ('local w = game:GetService("ReplicatedStorage").Questy:InvokeServer("stan") local t = {} '
                   'for _, l in { w.dzienne or {}, w.osiagniecia or {} } do for _, q in l do '
                   't[q.id] = { p = q.postep, c = q.cel, g = q.gotowe, o = q.odebrane, n = q.nagroda, w = q.waluta } end end '
                   'return H:JSONEncode({ ok = w.ok, q = t, dziennych = #(w.dzienne or {}), celow = #(w.osiagniecia or {}) })'),
    "kuznia": H + GR + ('local SG = workspace.StanGracza.Sygnaly.SterowanieSerwera '
                        'local n = SG:Invoke("nagroda", g, { zloto = 2000 }, "Questy") '
                        'local K = workspace.Kuznia.Sygnaly.SterowanieSerwera '
                        'local a = K:Invoke("daj_skladniki", g, { kula_slime = 6 }) local b = K:Invoke("daj_tokeny", g, "las", 1) '
                        'local w = K:Invoke("wykuj_ziarno", g, 7, "las", "OffHand", { kula_slime = 6 }) '
                        'local st = K:Invoke("stan", g) local d = type(st) == "table" and st.dane or {} '
                        'local p = type(w) == "table" and w.przedmiot or {} '
                        'return H:JSONEncode({ nagroda = type(n) == "table" and n.ok, skladniki = type(a) == "table" and a.ok, '
                        'tokeny = type(b) == "table" and b.ok, ok = type(w) == "table" and w.ok, powod = type(w) == "table" and w.powod, '
                        'slot = p.slot, id = p.id, samo = type(w) == "table" and w.zalozonoSamo, '
                        'bron = (d.zalozone or {}).Weapon ~= nil })'),
    "atrybuty": GR + 'g:SetAttribute("PokonalStraznikaLasu", true) g:SetAttribute("WidzialPrzelotBagna", true) return "ok"',
    "straznik": GR + ('local e = workspace.LasPasGra.Sygnaly.WynikWalki '
                      'e:Fire(g, { id = "proba_questow", strefa = "straznik", gatunek = "straznik_lasu", straznik = true, '
                      'rzadki = false, wynik = "wygrana", poziom = 5, koniec = os.clock() + 1 }) return "ok"'),
    "ocena": GR + 'game:GetService("ServerStorage").QuestPostep:Fire(g, "ocena_B", 1) return "ok"',
    "portfel": H + GR + 'return H:JSONEncode({ zloto = g:GetAttribute("Gold"), gemy = g:GetAttribute("Gems") })',
    "odbierz": H + ('local w = game:GetService("ReplicatedStorage").Questy:InvokeServer("odbierz", "%s") '
                    'return H:JSONEncode({ ok = w.ok, tekst = w.tekst })'),
    "otworz": 'game:GetService("ReplicatedStorage"):WaitForChild("OknoMiejsca"):Fire("tablica") return "ok"',
    # okno: kafel GOALS (środek), lista (rozmiar, płótno) i kolejność widocznych wierszy
    "okno": H + ('local pg = game:GetService("Players").LocalPlayer.PlayerGui local g = pg:FindFirstChild("OknoQuestow") '
                 'local L = g and g:FindFirstChild("Lista", true) local T = g and g:FindFirstChild("TabGoals", true) '
                 'local w = { otwarte = g ~= nil and g.Enabled, lista = L ~= nil } '
                 'if L then w.wys = L.AbsoluteSize.Y w.plotno = L.CanvasSize.Y.Offset w.przewiniete = L.CanvasPosition.Y '
                 'local r = {} for _, c in L:GetChildren() do if c:IsA("GuiObject") and c.Visible then '
                 'local n = c:FindFirstChild("QuestName", true) local b = c:FindFirstChild("Button", true) '
                 'local lb = b and b:FindFirstChild("Label") table.insert(r, { y = c.Position.Y.Offset, n = n and n.Text, '
                 'b = lb and lb.Text }) end end table.sort(r, function(a, b) return a.y < b.y end) w.wiersze = r end '
                 'if T then local a, s = T.AbsolutePosition, T.AbsoluteSize w.goals = { math.floor(a.X + s.X / 2), math.floor(a.Y + s.Y / 2) } end '
                 'return H:JSONEncode(w)'),
    "przewin": ('local L = game:GetService("Players").LocalPlayer.PlayerGui.OknoQuestow:FindFirstChild("Lista", true) '
                'L.CanvasPosition = Vector2.new(0, %d) return "ok"'),
    "ukryj": ('local SG = game:GetService("StarterGui") pcall(function() SG:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false) '
              'SG:SetCoreGuiEnabled(Enum.CoreGuiType.Chat, false) end) return "ok"'),
}
NOWE = {"d_kuznia", "d_ulepsz", "d_straznik", "o_kucie1", "o_pet", "o_sprzedaz", "o_zaklecie", "o_sakwa", "o_ocenaC",
        "o_straznik_las", "o_bagno", "o_ocenaB", "o_kucie25", "o_walki_las", "o_straznik_bagno", "o_dzungla", "o_ocenaA",
        "o_walki_bagno", "o_jajka30", "o_straznik_dzungla", "o_walki_dzungla",
        "o_pustynia", "o_straznik_pustynia", "o_walki_pustynia"}  # Karol 18.12: Pustynia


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

    WYNIKI, LISTA, maski = {}, [], []

    def maskuj(t):
        t = json.dumps(t, ensure_ascii=False) if not isinstance(t, str) else t
        for m in maski:
            if m:
                t = t.replace(m, "<konto>")
        return t

    def zapisz(k, v):
        WYNIKI[k] = v
        with open(os.path.join(wyj, "wyniki.json"), "w", encoding="utf-8") as f:
            f.write(maskuj(WYNIKI))

    def punkt(kod, ok, opis):
        LISTA.append((kod, "OK" if ok else "BŁĄD", maskuj(opis)))
        print(time.strftime("%H:%M:%S"), "%s %s — %s" % (kod, LISTA[-1][1], LISTA[-1][2]), flush=True)
        with open(os.path.join(wyj, "lista.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join("%s %-4s %s" % x for x in LISTA) + "\n")

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, studio)

        def call(n, a=None, timeout=None):
            d = dict(a or {})
            d["studio_id"] = sid
            return s.call(n, d, timeout=timeout)

        def luau(kod, dm):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
            if r["is_error"]:
                raise StudioError(r["text"][:800])
            return (r["text"] or "").strip()

        def js(kod, dm):
            t = luau(kod, dm)
            try:
                v = json.loads(t)
                return json.loads(v) if isinstance(v, str) else v
            except ValueError:
                return {"surowe": t[:300]}

        def zrzut(nazwa):
            try:
                from PIL import Image
                r = call("screen_capture", {"capture_id": nazwa}, timeout=90)
                if r["is_error"] or not r.get("images"):
                    return None
                cel = os.path.join(wyj, nazwa + ".jpg")
                Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(cel, quality=88)
                return cel
            except Exception as e:  # noqa: BLE001
                print("zrzut %s: %s" % (nazwa, e))
                return None

        def klik(xy):
            call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                {"action": "moveTo", "x": xy[0], "y": xy[1]}, {"action": "wait", "wait_time_ms": 120},
                {"action": "mouseButtonClick", "mouse_button": "left"}]})

        def czekaj(f, limit, krok=0.5):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    w = f()
                    if w:
                        return w
                except StudioError:
                    pass
                time.sleep(krok)
            return None

        def questy():
            return js(KOD["questy"], "Client")

        if "Current Studio Mode: Edit" not in call("get_studio_state")["text"]:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        print("Play:", call("start_stop_play", {"is_start": True})["text"][:80], flush=True)
        try:
            czekaj(lambda: "true" == luau('local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)', "Client"), 60)
            maski.extend([luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server").strip('"'),
                          luau('return tostring(game:GetService("Players"):GetPlayers()[1].UserId)', "Server").strip('"')])
            # wybór klasy i rasy jak gracz (Enter), w razie czego zdalne zdarzenia (jak swiat/poradnik/testy/proba_play.py)
            for _ in range(12):
                w = js(KOD["wybor_stan"], "Client")
                if w.get("klasa") and w.get("rasa") and not w.get("ekran") and w.get("kamera") == "Custom":
                    break
                call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
                time.sleep(1.6)
            w = js(KOD["wybor_stan"], "Client")
            if not (w.get("klasa") and w.get("rasa")) or w.get("ekran"):
                print("klasa (zdalnie):", luau(KOD["wybor"], "Client"), flush=True)
            print("wybór:", js(KOD["wybor_stan"], "Client"), flush=True)
            luau(KOD["ukryj"], "Client")
            q0 = czekaj(lambda: (lambda w: w if w.get("ok") and w.get("q") else None)(questy()), 30) or {}
            time.sleep(3.0)  # Questy: wczytanie profilu (próba: bez zapisu po BEZ_ZAPISU_S) i rozbieg
            q0 = questy()
            zapisz("start", q0)
            Q0 = q0.get("q") or {}
            print("questów: %s dziennych, %s celów; nowych w stanie: %d/%d" % (
                q0.get("dziennych"), q0.get("celow"), len(NOWE & set(Q0)), len(NOWE)), flush=True)
            # Q01 kuźnia
            kz = js(KOD["kuznia"], "Server")
            time.sleep(1.5)
            q = questy().get("q") or {}
            zapisz("kuznia", {"kuznia": kz, "questy": {k: q.get(k) for k in ("o_kucie1", "d_kuznia", "o_kucie25")}})
            punkt("Q01", kz.get("ok") and kz.get("slot") == "Weapon" and kz.get("samo") is True and kz.get("bron")
                  and (q.get("o_kucie1") or {}).get("g") and (q.get("d_kuznia") or {}).get("p") == 1,
                  "wykucie %s (%s), slot %s, założona sama %s, broń w ręku %s; FIRST FORGE %s, HOT IRON %s/%s" % (
                      kz.get("ok"), kz.get("powod") or kz.get("id"), kz.get("slot"), kz.get("samo"), kz.get("bron"),
                      (q.get("o_kucie1") or {}).get("g"), (q.get("d_kuznia") or {}).get("p"), (q.get("d_kuznia") or {}).get("c")))
            # Q02 atrybuty
            luau(KOD["atrybuty"], "Server")
            time.sleep(1.5)
            q = questy().get("q") or {}
            punkt("Q02", (q.get("o_straznik_las") or {}).get("g") and (q.get("o_bagno") or {}).get("g")
                  and not (q.get("o_dzungla") or {}).get("g") and not (q.get("o_straznik_bagno") or {}).get("g"),
                  "FOREST GUARDIAN %s, SWAMP EXPLORER %s, JUNGLE EXPLORER %s, SWAMP GUARDIAN %s" % tuple(
                      (q.get(k) or {}).get("g") for k in ("o_straznik_las", "o_bagno", "o_dzungla", "o_straznik_bagno")))
            # Q03 wygrana ze Strażnikiem
            luau(KOD["straznik"], "Server")
            time.sleep(1.5)
            q = questy().get("q") or {}
            punkt("Q03", (q.get("d_straznik") or {}).get("g") and (q.get("d_walki") or {}).get("p") == 1
                  and (q.get("o_walki_las") or {}).get("p") == 1 and (q.get("o_walki_bagno") or {}).get("p") == 0,
                  "GUARDIAN HUNT %s, FOREST PATROL %s/5, FOREST HUNTER %s/50, SWAMP HUNTER %s/50" % tuple(
                      (q.get(k) or {}).get(x) for k, x in (("d_straznik", "g"), ("d_walki", "p"), ("o_walki_las", "p"), ("o_walki_bagno", "p"))))
            # Q04 ulepszenie do B
            luau(KOD["ocena"], "Server")
            time.sleep(1.5)
            q = questy().get("q") or {}
            zapisz("po_zdarzeniach", q)
            punkt("Q04", (q.get("o_ocenaC") or {}).get("g") and (q.get("o_ocenaB") or {}).get("g")
                  and not (q.get("o_ocenaA") or {}).get("g") and (q.get("d_ulepsz") or {}).get("p") == 1,
                  "SHARP EDGE %s, FINE STEEL %s, MASTERWORK %s, WHETSTONE %s/3" % tuple(
                      (q.get(k) or {}).get(x) for k, x in (("o_ocenaC", "g"), ("o_ocenaB", "g"), ("o_ocenaA", "g"), ("d_ulepsz", "p"))))
            # Q05 odbiór
            odebrane, zle = [], []
            for qid in ("o_kucie1", "o_straznik_las", "d_straznik", "o_bagno", "o_ocenaB"):
                p0 = js(KOD["portfel"], "Server")
                time.sleep(0.4)  # Questy: najwyżej jedno zapytanie gracza na 0,25 s
                w = js(KOD["odbierz"] % qid, "Client")
                time.sleep(0.6)
                p1 = js(KOD["portfel"], "Server")
                n = q.get(qid) or {}
                przyrost = (p1.get("gemy") or 0) - (p0.get("gemy") or 0) if n.get("w") == "gems" else (p1.get("zloto") or 0) - (p0.get("zloto") or 0)
                (odebrane if w.get("ok") and przyrost == n.get("n") else zle).append("%s %s (%+d)" % (qid, w.get("tekst"), przyrost))
            q = questy().get("q") or {}
            zapisz("odbior", {"odebrane": odebrane, "zle": zle, "stan": {k: q.get(k) for k in ("o_kucie1", "o_straznik_las", "d_straznik", "o_bagno", "o_ocenaB")}})
            punkt("Q05", len(odebrane) == 5 and all((q.get(k) or {}).get("o") for k in ("o_kucie1", "o_straznik_las", "d_straznik", "o_bagno", "o_ocenaB")),
                  "odebrane: %s; błędy: %s" % ("; ".join(odebrane), "; ".join(zle) or "brak"))
            # Q06 okno (pół sekundy po ostatnim zapytaniu — okno przy otwarciu pyta serwer o stan)
            time.sleep(0.6)
            luau(KOD["otworz"], "Client")
            ok_d = czekaj(lambda: (lambda w: w if w.get("otwarte") and w.get("wiersze") else None)(js(KOD["okno"], "Client")), 10)
            time.sleep(1.2)
            zrzut("q1_daily")
            okd = js(KOD["okno"], "Client")
            if okd.get("goals"):
                klik(okd["goals"])
            time.sleep(1.2)
            okg = js(KOD["okno"], "Client")
            zrzut("q2_goals_gora")
            luau(KOD["przewin"] % 100000, "Client")
            time.sleep(0.8)
            okk = js(KOD["okno"], "Client")
            zrzut("q3_goals_dol")
            zapisz("okno", {"daily": okd, "goals": okg, "goals_dol": okk})
            wg = okg.get("wiersze") or []
            przyciski = [x.get("b") for x in wg]
            kolejnosc = przyciski == sorted(przyciski, key=lambda b: {"CLAIM": 0, "DONE": 2}.get(b, 1))
            punkt("Q06", bool(ok_d) and len(okd.get("wiersze") or []) == 8 and len(wg) == 27 and okg.get("plotno", 0) > okg.get("wys", 1e9)
                  and okk.get("przewiniete", 0) > 0 and kolejnosc,
                  "DAILY %d wierszy, GOALS %d wierszy; lista %s px, płótno %s px, przewinięcie na dół %s px; przyciski GOALS: %s" % (
                      len(okd.get("wiersze") or []), len(wg), okg.get("wys"), okg.get("plotno"), okk.get("przewiniete"), przyciski))
        finally:
            kons = ""
            try:
                kons = call("get_console_output")["text"] or ""
            except Exception:  # noqa: BLE001
                pass
            zle = [l for l in kons.splitlines() if any(x in l for x in ("[Questy]", "Questy.server", "OknoQuestow", "Kuznia", "OknoPetow"))
                   and any(x in l.lower() for x in ("error", "stack", "błąd", "brak nagrody"))]
            zapisz("konsola", zle[:40])
            punkt("Q07", not zle, "konsola: %d wpisów z błędem (questy, kuźnia, okno)" % len(zle))
            print("Stop:", call("start_stop_play", {"is_start": False})["text"][:80], flush=True)
            czekaj(lambda: "Current Studio Mode: Edit" in call("get_studio_state")["text"], 40, 0.5)
    bledy = [x for x in LISTA if x[1] != "OK"]
    print("WYNIK: %d/%d OK" % (len(LISTA) - len(bledy), len(LISTA)))
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()
