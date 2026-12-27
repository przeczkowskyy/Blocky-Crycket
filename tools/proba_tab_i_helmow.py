#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba klawisza Tab (ekwipunek) i trzynastu hełmów według ikon w Play (agent Pawła 26.12.2026). Osobny magazyn próby.

    python -B tools/proba_tab_i_helmow.py <folder wyników POZA repo> [--studio <id>]
    python -B tools/proba_tab_i_helmow.py <folder> --helmy <id,id,...> [--rasa Goblin]    (same hełmy, bez prób Tab)
      + --probnik <plik.json>  [[hex, …], …] — kulki w tych barwach w świetle gry („*hex” = świecące), zrzut „probnik”
      + --komplet            do hełmu reszta zestawu; --tekstury <barwy_zbroi.json>  nowe palety zbroi tylko w tym Play
      + --z-klata            do hełmu napierśnik z tego samego zestawu (czy barwy pasują)

  T01 lista graczy Robloxa ukryta (Tab wolny), na przycisku EQUIPMENT klawisz „TAB”, napis ≥ 10 px (zrzut t1)
  T02 Tab otwiera ekwipunek (zrzut t2), drugi Tab zamyka
  T03 Tab w polu tekstowym (czat, kody) nie otwiera ekwipunku
  T04 HUD ukryty (walka, cutscenka): Tab nic nie robi; po powrocie HUD lista graczy dalej ukryta
  T05 przy otwartym sklepie Tab nie nakłada dwóch okien
  T06 układ telefonu: bez klawisza „TAB”
  H01 każdy hełm zakłada się na kota (zrzuty h_<id>), siatki na miejscu
  H02 hełmy zakrywające uszy: uszy schowane, po zdjęciu hełmu wracają (goblin — największe uszy)
  H03 ruchome części hełmu (galaktyka, planety, gromy, szal) naprawdę się ruszają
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
HELMY = ["las_legenda_zoladz_helm", "bagno_komarnik_helm", "bagno_lowca_wazek_helm", "dzungla_banan_helm", "zwiad_kaptur_z_worka",
         "bagno_szperacz_helm", "zwiad_opaska_z_lopianu", "mag_kapelusz_z_gazety", "legenda_krol_topieli_helm",
         "las_legenda_straznik_helm", "dzungla_papuga_helm", "legenda_pancernik_helm", "legenda_lowca_ognikow_helm"]
# CALE: prawdziwe uszy schowane (Zakrywa); OPASKI: uszy na wierzchu; pozostałe zastępują uszy osłonami w kolorze hełmu
CALE = {"bagno_komarnik_helm", "bagno_szperacz_helm", "dzungla_papuga_helm", "legenda_pancernik_helm", "legenda_lowca_ognikow_helm"}
OPASKI = {"bagno_lowca_wazek_helm", "dzungla_banan_helm", "zwiad_opaska_z_lopianu"}
TAB = {"action": "keyPress", "key_code": "Tab"}
STAN = H + LP + '''local pg = lp.PlayerGui local k = pg.HUD.LeftColumn:FindFirstChild("KlawiszTab", true)
local lista = game:GetService("StarterGui"):GetCoreGuiEnabled(Enum.CoreGuiType.PlayerList)
local eq = k and k.Parent
return H:JSONEncode({ lista = lista, eq = pg.EquipmentPanel.Enabled, sklep = pg.SklepRobux.Enabled, klawisz = k and k.Visible,
wys = k and k.TextBounds.Y, rozm = k and { k.AbsoluteSize.X, k.AbsoluteSize.Y }, przycisk = eq and { eq.AbsoluteSize.X, eq.AbsoluteSize.Y } })'''
KOT = '''local kot for _, m in workspace.KotyRasSwiatLokalne:GetDescendants() do
if m:IsA("Model") and m:FindFirstChild("LeftEar", true) and m:FindFirstChild("Head", true) then kot = m break end end '''
# kot próby ma własną wykutą zbroję (atrybuty StrojKuzni_*) — zdejmujemy ją u klienta, inaczej widać dwa hełmy naraz
UBIERZ = H + LP + '''for a in lp:GetAttributes() do if string.find(a, "^StrojKuzni_") or string.find(a, "^StrojProba_") then lp:SetAttribute(a, nil) end end
for _, x in lp.PlayerGui:GetChildren() do if x:IsA("ScreenGui") then x.Enabled = false end end -- okna otwierane same (nagrody dzienne)
lp:SetAttribute("StrojKotaProba", "%s") task.wait(1.2) ''' + KOT + '''
local uszy = {} for _, n in { "LeftEar", "RightEar" } do local k = kot and kot:FindFirstChild(n, true)
if k then for _, d in kot:GetDescendants() do if d:IsA("Weld") or d:IsA("WeldConstraint") then
local q = if d.Part0 == k then d.Part1 elseif d.Part1 == k then d.Part0 else nil
if q and not q:FindFirstAncestor("StrojKota") then table.insert(uszy, q.Name .. "=" .. q.Transparency) end end end end end
local m = kot and kot:FindFirstChild("%s", true) local s = {} if m then for _, d in m:GetDescendants() do if d:IsA("MeshPart") then table.insert(s, d) end end end
game:GetService("ContentProvider"):PreloadAsync(s)
local g = kot and kot:FindFirstChild("Head", true) local f = nil
if g then local p, l = g.Position, lp.Character.HumanoidRootPart.CFrame
local o = p + l.LookVector * 5 + l.RightVector * 2.5 + Vector3.new(0, 1, 0) f = { o.X, o.Y, o.Z, p.X, p.Y + 0.3, p.Z } end
return H:JSONEncode({ kot = kot ~= nil, siatki = #s, uszy = uszy, kamera = f })'''

# o ile (studa albo radiany) każda siatka przesunęła się względem głowy w 0,7 s
RUCH = H + LP + KOT + '''local g = kot and kot:FindFirstChild("Head", true) local m = kot and kot:FindFirstChild("%s", true) local a, w = {}, {}
if not (g and m) then return "{}" end
for _, d in m:GetDescendants() do if d:IsA("BasePart") then a[d] = g.CFrame:ToObjectSpace(d.CFrame) end end
task.wait(0.7)
for d, c in a do local n = g.CFrame:ToObjectSpace(d.CFrame) local _, k = (c:Inverse() * n):ToAxisAngle()
w[d.Name] = math.floor(((n.Position - c.Position).Magnitude + math.abs(k)) * 1000) / 1000 end return H:JSONEncode(w)'''

# próbnik barw: kulki obok kota w świetle gry (ten sam materiał co hełmy), żeby dobrać barwę bez wgrywania; tylko u klienta
PROBNIK = H + LP + KOT + '''local rz = H:JSONDecode([==[%s]==]) local p = kot:FindFirstChild("Head", true).Position
local l = lp.Character.HumanoidRootPart.CFrame local o = p + l.LookVector * 5 + l.RightVector * 2.5 + Vector3.new(0, 1, 0)
local f = CFrame.lookAt(p + (o - p) * 0.3, o) local m = Instance.new("Model") m.Name = "ProbnikBarw"
for y, r in rz do for x, h in r do local neon = string.sub(h, 1, 1) == "*" local k = Instance.new("Part") k.Anchored = true k.CanCollide = false
k.Shape = if neon then Enum.PartType.Block else Enum.PartType.Ball k.Size = if neon then Vector3.new(0.3, 0.3, 0.1) else Vector3.one * 0.55
k.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic k.Color = Color3.fromHex(string.sub(h, if neon then 2 else 1))
k.CFrame = f * CFrame.new((#r / 2 + 0.5 - x) * 0.6, (#rz / 2 + 0.5 - y) * 0.6, 0) k.Parent = m end end
m.Parent = workspace task.wait(0.5) return "ok"'''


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
    tylko = argv[argv.index("--helmy") + 1].split(",") if "--helmy" in argv else None
    rasa = argv[argv.index("--rasa") + 1] if "--rasa" in argv else "Goblin"
    lista, cale, opaski, ruchome = HELMY, CALE, OPASKI, []
    if tylko:                                               # co ma schować uszy i co się rusza, mówi opis hełmu
        sys.path.insert(0, REPO)
        from swiat.postacie import helmy_ikony as HI
        Z = HI._z_gry()
        opisy = {i: HI.przedmiot_nowy(Z, i)[1] for i in tylko}
        lista, opaski = tylko, set()
        cale = {i for i, o in opisy.items() if "LeftEar" in (o.get("zakrywa") or ())}
        ruchome = [i for i, o in opisy.items() if any(v.get("ruch") for v in o["siatki"].values())]
    probnik = json.load(open(argv[argv.index("--probnik") + 1], encoding="utf-8")) if "--probnik" in argv else None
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

            def proby_tab():
                def tab():
                    call("user_keyboard_input", {"datamodel_type": "Client", "actions": [TAB]})
                    time.sleep(0.8)
                    return js(STAN, "Client")

                def zamknij_okna():
                    # nagrody dzienne, opcje (nowy wpis) i raport otwierają się same — ekwipunek zamyka każde z nich i siebie
                    for _ in range(2):
                        luau('game.ReplicatedStorage.HUDButtonPressed:Fire("Equipment") return "ok"', "Client")
                        time.sleep(0.8)
                time.sleep(9)
                zamknij_okna()
                t1 = js(STAN, "Client")
                if t1["eq"]:
                    zamknij_okna()
                    t1 = js(STAN, "Client")
                zrzut("t1_hud")
                punkt("T01", t1["lista"] is False and t1["klawisz"] and (t1["wys"] or 0) >= 10 and not t1["eq"], t1)
                t2 = tab()
                zrzut("t2_eq")
                t2b = tab()
                punkt("T02", t2["eq"] and not t2b["eq"], [t2["eq"], t2b["eq"]])
                luau(LP + 'local g = Instance.new("ScreenGui") g.Name = "ProbaTab" local t = Instance.new("TextBox") t.Size = UDim2.fromOffset(200, 40) '
                     't.Parent = g g.Parent = lp.PlayerGui task.wait(0.2) t:CaptureFocus() return "ok"', "Client")
                t3 = tab()
                luau(LP + 'local g = lp.PlayerGui.ProbaTab g.TextBox:ReleaseFocus() g:Destroy() return "ok"', "Client")
                punkt("T03", not t3["eq"], t3["eq"])
                luau(LP + 'lp.PlayerGui.HUD.Enabled = false return "ok"', "Client")
                t4 = tab()
                luau(LP + 'lp.PlayerGui.HUD.Enabled = true return "ok"', "Client")
                time.sleep(0.4)
                t4b = js(STAN, "Client")
                punkt("T04", not t4["eq"] and t4b["lista"] is False, [t4["eq"], t4b["lista"]])
                luau('game.ReplicatedStorage.HUDButtonPressed:Fire("Shop") return "ok"', "Client")
                time.sleep(1)
                t5 = js(STAN, "Client")
                t5b = tab()
                punkt("T05", t5["sklep"] and not (t5b["sklep"] and t5b["eq"]), "sklep %s; po Tab: sklep %s, ekwipunek %s" % (t5["sklep"], t5b["sklep"], t5b["eq"]))
                if t5b["eq"]:
                    tab()
                elif t5b["sklep"]:
                    luau('game.ReplicatedStorage.HUDButtonPressed:Fire("Shop") return "ok"', "Client")
                t6 = js(LP + 'lp.PlayerGui.HUD:SetAttribute("TelefonProba", true) task.wait(0.6) ' + STAN, "Client")
                luau(LP + 'lp.PlayerGui.HUD:SetAttribute("TelefonProba", nil) return "ok"', "Client")
                punkt("T06", t6["klawisz"] is False, t6["klawisz"])

            if not tylko:
                proby_tab()
            else:
                time.sleep(4)
            luau(LP + 'lp:SetAttribute("Race", "%s") lp.PlayerGui.HUD.Enabled = false return "ok"' % rasa, "Client")
            time.sleep(1.5)
            if "--tekstury" in argv:
                st = json.load(open(argv[argv.index("--tekstury") + 1], encoding="utf-8"))
                print("tekstury:", luau(H + '''local z = H:JSONDecode([==[%s]==]) local n = 0
for _, d in game.ReplicatedStorage.ZbrojeKota:GetDescendants() do local t = d:IsA("MeshPart") and z[string.match(d.TextureID, "%%d+") or ""]
if t then d.TextureID = "rbxassetid://" .. t n += 1 end end
local l = {} for _, t in z do table.insert(l, "rbxassetid://" .. t) end -- wynik PreloadAsync dla samych id bywa błędny: liczy się zdjęcie
game:GetService("ContentProvider"):PreloadAsync(l) return tostring(n)''' % json.dumps({k: v["nowa"] for k, v in st.items()}), "Client"))
            bez = js(UBIERZ % ("", "-"), "Client")
            brak, uszy_zle, zakrywa, stoi = [], [], [], []
            for i in lista:
                ubior = i + "," + i[:-5] + "_klata" if "--z-klata" in argv and i.endswith("_helm") else i
                if "--komplet" in argv:
                    ubior = ",".join(q["id"] for q in Z.opis_zestawu(HI.HELMY[i][0])["przedmioty"])
                w = js(UBIERZ % (ubior, i), "Client")
                if "--komplet" in argv:
                    time.sleep(4)                           # świeże tekstury dochodzą po chwili
                if not w["siatki"]:
                    brak.append(i)
                if i in ruchome:
                    r1 = js(RUCH % i, "Client")
                    if not r1 or not any(v > 0.02 for v in r1.values()):
                        stoi.append(i)
                    print("ruch", i, r1, flush=True)
                if w["uszy"] and all(u.endswith("=1") for u in w["uszy"]):
                    zakrywa.append(i)
                    zrzut("h_" + i, w["kamera"])
                    po = js(UBIERZ % ("", "-"), "Client")
                    if po["uszy"] != bez["uszy"]:
                        uszy_zle.append([i, po["uszy"]])
                else:
                    zrzut("h_" + i, w["kamera"])
            if probnik:
                luau(PROBNIK % json.dumps(probnik), "Client")
                zrzut("probnik", w["kamera"])
            punkt("H01", bez["kot"] and not brak, "bez siatek: %s" % brak)
            punkt("H02", not (cale - set(zakrywa)) and not (opaski & set(zakrywa)) and any(not u.endswith("=1") for u in bez["uszy"]) and not uszy_zle,
                  "chowają uszy: %s; nie wróciły: %s; uszy bez hełmu %s" % (zakrywa, uszy_zle, bez["uszy"]))
            if ruchome:
                punkt("H03", not stoi, "stoją: %s z %s" % (stoi, ruchome))
            kon = call("get_console_output")["text"]
            blad = [x for x in kon.splitlines() if re.search(r"HUDClient|ClassSelect|StrojeKotaSiatki|KotRasySwiat", x) and re.search(r"rror|attempt|nil value|:\d+:", x)]
            punkt("K01", not blad, blad[:5] or "brak błędów")
        finally:
            print("Stop:", call("start_stop_play", {"is_start": False})["text"][:60], flush=True)
            time.sleep(2)
            print("magazyn:", zapis_prob.koniec(lambda n, a, t: call(n, a, t)), flush=True)
    print("WYNIK:", "wszystko OK" if not zle else "nie przeszły " + ", ".join(zle))
    sys.exit(1 if zle else 0)


if __name__ == "__main__":
    main()
