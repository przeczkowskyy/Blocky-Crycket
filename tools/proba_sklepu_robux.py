#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba sklepu Robux w Play (Karol 18.12.2026: „sklep Robux, tak aby faktycznie już można było w nim kupić” oraz
auto-walka po zakupie AUTO PASS; agent Karola).

    python -B tools/proba_sklepu_robux.py <folder wyników POZA repo> [--studio <id>]

Play przez tools/studio_mcp.py (znacznik próby D-110) z osobnym MAGAZYNEM PRÓBY (ZapisProbaMagazyn — zapis …_Studio_Proba,
prawdziwy zapis gracza nietknięty), żeby paragon przeszedł całą drogę z zapisem profilu. Okna zakupu Roblox narzędzie
nie kliknie, więc zakup udają haczyki tylko-Studio: ServerStorage/SklepRobux/ProbaParagonu (ta sama funkcja co
ProcessReceipt) i ProbaPrzepustki (ta sama ścieżka co PromptGamePassPurchaseFinished).
  S01 gotowość: zdalne sklepu, haczyki, Sygnaly/ZapiszTeraz; zapis profilu „aktywny” (magazyn próby); w mieście
      żadna kraina nie „widzi” postaci (AutoKraina_* — przycisk AUTO tylko w krainach)
  S02 okno sklepu (komputer): karty AUTO PASS, SKIP PASS i 3 paczki Diamentów, żadnej atrapy; ceny na guzikach (zrzut s1)
  S03 paragon 700 Diamentów: PurchaseGranted, Gems +700, PurchaseId w pakiecie sklep_robux, zapis teraz; podziękowanie
      handlarza (zrzut s2)
  S04 ten sam paragon drugi raz: PurchaseGranted bez drugiego przyznania; nieznany produkt i nieobecny gracz → NotProcessedYet
  S05 (na końcu, bo okno zakupu Roblox zostaje na ekranie) prośba o zakup od klienta: zła pozycja → odmowa „nieznana”;
      paczka → ok (okno zakupu Roblox)
  S06 Las, przy trollu (gracz na czas próby bez AUTO PASS — konto twórcy gry ma karnety z urzędu): stuknięcie
      zablokowanego AUTO → dymek o AUTO PASS i okno zakupu; zakup (haczyk) → AutoPass, dymek „AUTO PASS unlocked”, seria
      rusza sama; bez 5 wygranych z trollem dymek mówi „n/5”; postać „widzi” tylko kraina Las (zrzut s3)
  S07 po 5 wygranych ze slime: seria sama podchodzi do potworów, walki grają się i zamykają same, licznik ≥ 2
  S08 karnet kupiony: guzik „OWNED”, prośba o zakup → „masz_juz”
  S09 konsola bez błędów sklepu, przepustek, auto-walki i stanu gracza
Nazwy kont w wynikach są maskowane.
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
LP = 'local lp = game:GetService("Players").LocalPlayer '
KP = 'local k = workspace:FindFirstChild("LasPasGra") '
AUTOPASS, PROD_M = 2130740975, 3747707591
ATR = ("Gems", "AutoPass", "SkipPass", "AutoDostepna", "AutoWalka", "AutoLicznik", "AutoPowod", "AutoGatunki", "AutoWygrane",
       "StanGraczaWczytany", "StanGraczaZapis")
KOD = {
    "wybor_stan": (H + LP + 'local g = lp.PlayerGui:FindFirstChild("ClassSelect") '
                   'return H:JSONEncode({ ekran = g ~= nil and g.Enabled, klasa = lp:GetAttribute("Class") or false, '
                   'rasa = lp:GetAttribute("Race") or false, kamera = workspace.CurrentCamera.CameraType.Name })'),
    "wybor": ('local RS = game:GetService("ReplicatedStorage") RS:WaitForChild("ChooseClass"):FireServer("Warrior") '
              'task.wait(0.8) RS:WaitForChild("ChooseRace"):FireServer("Elf") task.wait(0.8) ' + LP +
              'local s = lp.PlayerGui:FindFirstChild("ClassSelect") if s then s.Enabled = false end '
              'local hud = lp.PlayerGui:FindFirstChild("HUD") if hud then hud.Enabled = true end return tostring(lp:GetAttribute("Class"))'),
    "ukryj": ('local SG = game:GetService("StarterGui") pcall(function() SG:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false) '
              'SG:SetCoreGuiEnabled(Enum.CoreGuiType.Chat, false) end) return "ok"'),
    "atrybuty": H + GR + 'local w = {} for _, a in { %s } do w[a] = g:GetAttribute(a) end return H:JSONEncode(w)' % ", ".join('"%s"' % a for a in ATR),
    "obiekty": (H + 'local RS, SS = game.ReplicatedStorage, game.ServerStorage local f = SS:FindFirstChild("SklepRobux") '
                'local sy = workspace.StanGracza:FindFirstChild("Sygnaly") '
                'return H:JSONEncode({ zdalna = RS:FindFirstChild("SklepRobuxZdalna") ~= nil, zdarzenie = RS:FindFirstChild("SklepRobuxZdarzenie") ~= nil, '
                'paragon = f ~= nil and f:FindFirstChild("ProbaParagonu") ~= nil, przepustki = f ~= nil and f:FindFirstChild("ProbaPrzepustki") ~= nil, '
                'zapisz_teraz = sy ~= nil and sy:FindFirstChild("ZapiszTeraz") ~= nil, '
                'zapis = workspace.StanGracza:GetAttribute("ZapisStan"), teraz = workspace.StanGracza:GetAttribute("LicznikZapisowTeraz") or 0 })'),
    "otworz_sklep": 'game.ReplicatedStorage.HUDButtonPressed:Fire("Shop") return "ok"',
    "zamknij_sklep": 'game.ReplicatedStorage.HUDButtonPressed:Fire("Shop") return "ok"',
    # karty w oknie sklepu: nazwa → tekst guzika ceny; napis handlarza
    "karty": (H + LP + 'local g = lp.PlayerGui:FindFirstChild("SklepRobux") local w = { karty = {}, otwarte = false } '
              'if g then for _, d in g:GetDescendants() do if d:IsA("GuiObject") and string.sub(d.Name, 1, 6) == "Karta_" then '
              'local c = d:FindFirstChild("Price", true) w.karty[string.sub(d.Name, 7)] = c and c.Text or "?" end end '
              'local ps = g:FindFirstChild("Pssst", true) local t = ps and ps:FindFirstChildWhichIsA("TextLabel", true) '
              # 23.12.2026: przy zamkniętym sklepie podziękowanie pokazuje pigułka CandyKomunikaty
              'local kk = g.Parent:FindFirstChild("Komunikaty") kk = kk and kk:FindFirstChild("Komunikat") if kk then t = kk.Tekst end '
              'w.handlarz = t and t.Text local pan = g:FindFirstChildWhichIsA("GuiObject") w.otwarte = g.Enabled end return H:JSONEncode(w)'),
    "paragon": (GR + 'local f = game.ServerStorage.SklepRobux.ProbaParagonu '
                'return tostring(f:Invoke({ PlayerId = %s, ProductId = %d, PurchaseId = "%s", CurrencySpent = 199 }))'),
    "pakiet": (H + GR + 'local w = workspace.StanGracza.Sygnaly.DanePakietu:Invoke("czytaj", g, "sklep_robux") '
               'local n = 0 if type(w) == "table" and type(w.p) == "table" then for _ in w.p do n += 1 end end '
               'return H:JSONEncode({ ma = type(w) == "table" and type(w.p) == "table" and w.p["%s"] ~= nil, paragonow = n, '
               'n = type(w) == "table" and w.n, g = type(w) == "table" and w.g })'),
    "kup": H + 'local w = game.ReplicatedStorage.SklepRobuxZdalna:InvokeServer("kup", %s) return H:JSONEncode(w)',
    "przepustka": GR + 'return tostring(game.ServerStorage.SklepRobux.ProbaPrzepustki:Invoke(g, %d))',
    "ustaw": GR + 'g:SetAttribute("%s", %s) return "ok"',
    "do_lasu": (GR + 'g:SetAttribute("WidzialPrzelotLasu", true) local f = workspace.LasPasGra.Sygnaly.PrzeniesDoLasu '
                'local r = f:Invoke(g, { punkt = "las", przelotPo = 0 }) return tostring(type(r) == "table" and r.ok == true)'),
    "kamera": LP + 'return workspace.CurrentCamera.CameraType.Name',
    # krainy, w których klient potworów widzi postać (AutoKraina_<kontener> = true)
    "krainy": (LP + 'local w = {} for n, v in lp:GetAttributes() do if string.sub(n, 1, 11) == "AutoKraina_" then '
               'table.insert(w, string.sub(n, 12) .. "=" .. tostring(v)) end end table.sort(w) return table.concat(w, ",")'),
    "test_bohater": KP + 'k:SetAttribute("TestBohater", true) return "ok"',
    "bohater": KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("bohater", "wojownik", "%s"))',
    "przycisk": (H + LP + 'local g = lp.PlayerGui:FindFirstChild("AutoWalka") local p = g and g:FindFirstChild("Przycisk", true) '
                 'local t = p and p:FindFirstChild("Tekst", true) local k = p and p:FindFirstChild("Klodka") '
                 'local w = { widac = g ~= nil and g.Enabled, napis = t and t.Text, klodka = k and k.Visible } '
                 'local d = g and g:FindFirstChild("Dymek", true) if d then w.dymek = d.Visible and d.Tekst.Text or false end '
                 'if p then local a, s = p.AbsolutePosition, p.AbsoluteSize w.srodek = { math.floor(a.X + s.X / 2), math.floor(a.Y + s.Y / 2) } end '
                 'return H:JSONEncode(w)'),
    "obok": (H + GR + KP + 'local hrp = g.Character.HumanoidRootPart local naj, d = nil, 1e9 '
             'for _, c in k.Stan:GetChildren() do local p = c:GetAttribute("Pozycja") '
             'if c:GetAttribute("Gatunek") == "%s" and p and c:GetAttribute("Stan") ~= "zajety" and (p - hrp.Position).Magnitude < d then naj, d = c, (p - hrp.Position).Magnitude end end '
             'if not naj then return H:JSONEncode({ id = false }) end local p = naj:GetAttribute("Pozycja") '
             'g.Character:PivotTo(CFrame.new(p + Vector3.new(%s, 3, 0))) return H:JSONEncode({ id = naj.Name })'),
    "wynik": (GR + 'workspace.LasPasGra.Sygnaly.WynikWalki:Fire(g, { id = "proba_sklep", strefa = "proba", gatunek = "%s", '
              'straznik = false, rzadki = false, wynik = "wygrana", poziom = 1, koniec = os.clock() + 1, auto = false }) return "ok"'),
    "stop": H + 'local w = game.ReplicatedStorage.AutoWalkaZdalna:InvokeServer("stop", "gracz") return H:JSONEncode(w)',
    "start": H + 'local w = game.ReplicatedStorage.AutoWalkaZdalna:InvokeServer("start") return H:JSONEncode(w)',
    "faza": H + 'local s = workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("stan") return H:JSONEncode({ faza = type(s) == "table" and s.faza or false })',
}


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
                Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(cel, quality=86)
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

        def atr():
            return js(KOD["atrybuty"], "Server")

        def przycisk():
            return js(KOD["przycisk"], "Client")

        if "Current Studio Mode: Edit" not in call("get_studio_state")["text"]:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        print("magazyn próby:", zapis_prob._luau(lambda n, a, t: call(n, a, t), zapis_prob.kod_magazynu(), {}), flush=True)
        print("Play:", call("start_stop_play", {"is_start": True})["text"][:80], flush=True)
        try:
            czekaj(lambda: "true" == luau(LP + 'return tostring(lp ~= nil and lp.Character ~= nil)', "Client"), 90)
            maski.extend([luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server").strip('"'),
                          luau('return game:GetService("Players"):GetPlayers()[1].DisplayName', "Server").strip('"')])
            uid = luau('return tostring(game:GetService("Players"):GetPlayers()[1].UserId)', "Server").strip('"')
            maski.append(uid)
            for _ in range(12):
                w = js(KOD["wybor_stan"], "Client")
                if w.get("klasa") and w.get("rasa") and not w.get("ekran") and w.get("kamera") == "Custom":
                    break
                call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
                time.sleep(1.6)
            w = js(KOD["wybor_stan"], "Client")
            if not (w.get("klasa") and w.get("rasa")) or w.get("ekran"):
                print("klasa (zdalnie):", luau(KOD["wybor"], "Client"), flush=True)
            luau(KOD["ukryj"], "Client")
            czekaj(lambda: atr().get("StanGraczaWczytany") is True, 40, 1.0)
            time.sleep(2.0)

            # S01 gotowość
            ob = js(KOD["obiekty"], "Server")
            a1 = atr()
            kr1 = luau(KOD["krainy"], "Client")
            zapisz("S01", {"obiekty": ob, "atrybuty": a1, "krainy_miasto": kr1})
            punkt("S01", all(ob.get(k) for k in ("zdalna", "zdarzenie", "paragon", "przepustki", "zapisz_teraz"))
                  and a1.get("StanGraczaZapis") == "aktywny" and "=true" not in kr1,
                  "zdalne %s/%s, haczyki %s/%s, ZapiszTeraz %s; zapis „%s”, stan gracza „%s”; krainy w mieście %s" % (
                      ob.get("zdalna"), ob.get("zdarzenie"), ob.get("paragon"), ob.get("przepustki"), ob.get("zapisz_teraz"),
                      ob.get("zapis"), a1.get("StanGraczaZapis"), kr1))

            # S02 okno sklepu
            luau(KOD["otworz_sklep"], "Client")
            time.sleep(3.0)
            k2 = js(KOD["karty"], "Client")
            zrzut("s1_sklep_komputer")
            karty = k2.get("karty") or {}
            oczek = {"autopass", "skippass", "gems_s", "gems_m", "gems_l"}
            # Karol 19.12 (zadanie: D-306): nowe produkty (STARTER PACK, 2X EXP 30 MIN, VIP, 2X EXP) są w oknie, gdy Roblox
            # ma je w sprzedaży — próba ich nie wymaga (sprawdza je tools/proba_sklepu_d306.py)
            d306 = {"starter", "vip", "exp2x", "exp15", "gems15", "stats15"}      # i D-353
            zapisz("S02", k2)
            punkt("S02", set(karty) - d306 == oczek and all(v not in ("?", "", "0") for v in karty.values()),
                  "karty %s (oczekiwane %s); ceny %s" % (sorted(karty), sorted(oczek), karty))

            # S03 paragon 700 Diamentów
            g0 = atr().get("Gems") or 0
            pid = "PROBA-%d-1" % int(time.time())
            pk0 = js(KOD["pakiet"] % pid, "Server")
            ob0 = js(KOD["obiekty"], "Server")
            t0 = time.time()
            d3 = luau(KOD["paragon"] % (uid, PROD_M, pid), "Server")
            czas3 = round(time.time() - t0, 1)
            a3 = atr()
            pk3 = js(KOD["pakiet"] % pid, "Server")
            ob3 = js(KOD["obiekty"], "Server")
            time.sleep(0.8)
            k3 = js(KOD["karty"], "Client")
            zrzut("s2_podziekowanie")
            zapisz("S03", {"decyzja": d3, "czas_s": czas3, "gemy": [g0, a3.get("Gems")], "pakiet": pk3, "handlarz": k3.get("handlarz"),
                           "zapisy_teraz": [ob0.get("teraz"), ob3.get("teraz")]})
            punkt("S03", d3.endswith("PurchaseGranted") and (a3.get("Gems") or 0) - g0 == 700 and pk3.get("ma") is True
                      and (ob3.get("teraz") or 0) > (ob0.get("teraz") or 0) and "700" in str(k3.get("handlarz") or ""),
                  "decyzja %s (%.1f s); Diamenty %s → %s; PurchaseId w profilu %s; zapisy „teraz” %s → %s; handlarz „%s”" % (
                      d3, czas3, g0, a3.get("Gems"), pk3.get("ma"), ob0.get("teraz"), ob3.get("teraz"), k3.get("handlarz")))

            # S04 powtórka paragonu, nieznany produkt, nieobecny gracz
            d4 = luau(KOD["paragon"] % (uid, PROD_M, pid), "Server")
            a4 = atr()
            d4b = luau(KOD["paragon"] % (uid, 123, pid + "x"), "Server")
            d4c = luau(KOD["paragon"] % ("1", PROD_M, pid + "y"), "Server")
            pk4 = js(KOD["pakiet"] % pid, "Server")
            zapisz("S04", {"powtorka": d4, "gemy": a4.get("Gems"), "nieznany": d4b, "nieobecny": d4c, "pakiet": pk4})
            punkt("S04", d4.endswith("PurchaseGranted") and a4.get("Gems") == a3.get("Gems") and d4b.endswith("NotProcessedYet")
                  and d4c.endswith("NotProcessedYet") and pk4.get("paragonow") == (pk0.get("paragonow") or 0) + 1,
                  "powtórka %s, Diamenty %s (było %s); nieznany produkt %s; nieobecny gracz %s; paragonów w profilu %s → %s" % (
                      d4, a4.get("Gems"), a3.get("Gems"), d4b, d4c, pk0.get("paragonow"), pk4.get("paragonow")))

            luau(KOD["zamknij_sklep"], "Client")
            time.sleep(1.0)

            # S06 Las: zablokowany AUTO → zakup → seria rusza sama; podpowiedź 0/5
            # konto twórcy gry ma karnety z urzędu (Roblox) — na czas próby gracz bez AUTO PASS
            luau(KOD["ustaw"] % ("AutoPass", "nil"), "Server")
            print("do lasu:", luau(KOD["do_lasu"], "Server"), flush=True)
            czekaj(lambda: luau(KOD["kamera"], "Client") == "Custom", 40, 1.0)
            time.sleep(2.5)
            luau(KOD["test_bohater"], "Server")
            time.sleep(0.5)
            print("bohater:", luau(KOD["bohater"] % "10", "Client"), flush=True)
            obok = js(KOD["obok"] % ("lesny_troll", 14), "Server")
            time.sleep(1.5)
            p6 = czekaj(lambda: (lambda p: p if p.get("widac") else None)(przycisk()), 15, 0.5) or przycisk()
            if p6.get("srodek"):
                klik(p6["srodek"])
            p6b = czekaj(lambda: (lambda p: p if p.get("dymek") else None)(przycisk()), 4, 0.25) or przycisk()
            time.sleep(1.5)
            pr6 = luau(KOD["przepustka"] % AUTOPASS, "Server")
            dymki, a6, t6 = [], {}, time.time()
            while time.time() - t6 < 7:
                d = przycisk().get("dymek")
                if d and (not dymki or dymki[-1] != d):
                    dymki.append(d)
                time.sleep(0.2)
            a6 = atr()
            kr6 = luau(KOD["krainy"], "Client")
            p6c = {"dymek": next((d for d in dymki if "unlocked" in str(d)), None)}
            p6d = {"dymek": next((d for d in dymki if "/5" in str(d)), None)}
            zrzut("s3_auto_podpowiedz")
            zapisz("S06", {"slime": obok, "przed": p6, "dymek_klodka": p6b, "przepustka": pr6, "atrybuty": a6, "dymki": dymki,
                           "krainy": kr6})
            punkt("S06", p6.get("klodka") is True and "AUTO PASS" in str(p6b.get("dymek") or "") and pr6 == "true"
                  and a6.get("AutoPass") is True and a6.get("AutoWalka") is True and "unlocked" in str(p6c.get("dymek") or "")
                  and "/5" in str(p6d.get("dymek") or "") and kr6 == "BagnoPasGra=false,DzunglaPasGra=false,LasPasGra=true,PustyniaPasGra=false",
                  "kłódka %s, dymek „%s”; zakup %s → AutoPass %s, seria %s; dymek „%s”; podpowiedź „%s”; krainy %s" % (
                      p6.get("klodka"), p6b.get("dymek"), pr6, a6.get("AutoPass"), a6.get("AutoWalka"), p6c.get("dymek"),
                      p6d.get("dymek"), kr6))
            # bez gatunku seria i tak stanie (nowe_gatunki) — zatrzymujemy ją sami
            time.sleep(0.5)
            print("stop:", js(KOD["stop"], "Client"), flush=True)
            time.sleep(1.0)

            # S07 5 wygranych ze slime (sygnały WynikWalki) → seria walczy sama
            for _ in range(5):
                luau(KOD["wynik"] % "lesny_slime", "Server")
                time.sleep(0.3)
            time.sleep(1.0)
            js(KOD["obok"] % ("lesny_slime", 14), "Server")
            time.sleep(1.5)
            p7 = przycisk()
            if p7.get("srodek"):
                klik(p7["srodek"])
            start7 = "klik"
            if not czekaj(lambda: atr().get("AutoWalka") is True, 4, 0.5):
                start7 = "prośba (klik nie ruszył): %s" % js(KOD["start"], "Client")
            t7, fazy, napisy, a7 = time.time(), set(), set(), atr()
            while time.time() - t7 < 240:
                a7 = atr()
                if (a7.get("AutoLicznik") or 0) >= 2 or (a7.get("AutoWalka") is False and time.time() - t7 > 5):
                    break
                fazy.add(js(KOD["faza"], "Client").get("faza"))
                napisy.add(przycisk().get("napis"))
                time.sleep(1.0)
            a7 = atr()
            zapisz("S07", {"start": start7, "atrybuty": a7, "fazy": sorted(str(x) for x in fazy), "napisy": sorted(str(x) for x in napisy),
                           "czas_s": round(time.time() - t7, 1)})
            punkt("S07", (a7.get("AutoLicznik") or 0) >= 2 and "lesny_slime" in (a7.get("AutoGatunki") or ""),
                  "start: %s; AutoGatunki „%s”; seria: walk %s, trwa %s, powód %s, %.0f s; fazy okna %s; napisy %s" % (
                      start7, a7.get("AutoGatunki"), a7.get("AutoLicznik"), a7.get("AutoWalka"), a7.get("AutoPowod"),
                      time.time() - t7, sorted(str(x) for x in fazy), sorted(str(x) for x in napisy)))
            if a7.get("AutoWalka"):
                time.sleep(0.5)
                js(KOD["stop"], "Client")

            # S08 karnet kupiony w oknie sklepu
            time.sleep(4.0)
            luau(KOD["otworz_sklep"], "Client")
            time.sleep(2.5)
            k8 = js(KOD["karty"], "Client")
            time.sleep(1.1)
            w8 = js(KOD["kup"] % '"autopass"', "Client")
            zapisz("S08", {"karty": k8, "kup": w8})
            punkt("S08", (k8.get("karty") or {}).get("autopass") == "OWNED" and w8.get("powod") == "masz_juz",
                  "guzik AUTO PASS „%s”; prośba o zakup → %s" % ((k8.get("karty") or {}).get("autopass"), w8))

            # S05 prośby klienta (na końcu: okno zakupu Roblox zostaje na ekranie)
            time.sleep(1.1)
            w5a = js(KOD["kup"] % '"mega"', "Client")
            time.sleep(1.1)
            w5b = js(KOD["kup"] % '"gems_s"', "Client")
            zapisz("S05", {"atrapa": w5a, "paczka": w5b})
            punkt("S05", w5a.get("ok") is False and w5a.get("powod") == "nieznana" and w5b.get("ok") is True,
                  "„mega” (dawna atrapa) → %s; „gems_s” → %s (okno zakupu Roblox)" % (w5a, w5b))

            # S09 konsola
            r = call("get_console_output", {})
            tekst = r.get("text") or ""
            zle = [l for l in tekst.splitlines() if ("SklepRobux" in l or "Przepustki" in l or "AutoWalka" in l or "SerwerStanu" in l
                                                       or "StanGracza" in l) and ("error" in l.lower() or "Error" in l or "BŁĄD" in l
                                                                                  or "attempt to" in l or "Stack" in l)]
            zapisz("S09", {"bledy": zle[:20]})
            punkt("S09", not zle, "błędy w konsoli: %d %s" % (len(zle), zle[:3]))
        finally:
            print("Stop:", call("start_stop_play", {"is_start": False})["text"][:80], flush=True)
            czekaj(lambda: "Current Studio Mode: Edit" in call("get_studio_state")["text"], 40, 0.5)
    bledy = [x for x in LISTA if x[1] != "OK"]
    print("WYNIK: %d/%d OK" % (len(LISTA) - len(bledy), len(LISTA)))
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()
