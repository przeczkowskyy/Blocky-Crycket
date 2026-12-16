#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba auto-walki w Play (D-287, 16.12.2026, agent Karola) — seria, warunki stopu, Strażnik, 5 własnych wygranych.

    python -B tools/proba_auto_walki.py <folder wyników POZA repo> [--studio <id>] [--bez-filmu]

Play przez tools/studio_mcp.py (znacznik próby D-110: świeży gracz w pamięci, prawdziwy zapis nietknięty). Studio musi
być w trybie Edit (cudzy Play — STOP). Gracz wybiera klasę, potem:
  A01 gotowość: ReplicatedStorage/AutoWalkaZdalna, ServerStorage/AutoWalka/Sprawdz; świeży gracz: seria wyłączona,
      AutoDostepna brak (zablokowana); przycisk AUTO w mieście schowany
  A02 zablokowana: „start” → odmowa „zablokowana”
  A03 drzewko: węzeł AUTO FIGHT bez pokonanego Strażnika nie do kupienia; po PokonalStraznikaLasu kupiony →
      ST_AutoFight = 20, AutoDostepna = 20
  A04 las: przeniesienie do Lasu — AutoKraina_LasPasGra i przycisk AUTO widoczny (zrzut a1)
  A05 nowy gatunek: walka z flagą auto ze slime bez 5 własnych wygranych → odmowa serwera „auto_nowy_gatunek”
  A06 seria bez gatunków staje sama z powodem „nowe_gatunki”
  A07 5 własnych wygranych: jedna prawdziwa walka (E przez haczyk) + 4 sygnały WynikWalki → AutoGatunki = lesny_slime
      (po 4 jeszcze nie)
  A08 seria 3 walk (ST_AutoFight = 3 na czas próby), start STUKNIĘCIEM przycisku AUTO: postać sama podchodzi, walki
      grają się do końca, licznik 3/3, koniec „koniec_serii”; w trakcie pominięcie odrzucone („auto”), napis „AUTO n/3”
      (klatki filmu)
  A09 Strażnik: walka z flagą auto ze Strażnikiem → odmowa „auto_straznik” (bez względu na serię)
  A10 przegrana kończy serię („przegrana”; wynik walki podany sygnałem WynikWalki z auto = true)
  A11 pełny plecak: składnik slime do limitu kuźni → AutoPelne = lesny_slime, seria staje z powodem „pelny_plecak”
  A12 AUTO PASS (atrybut próby AutoPass): AutoDostepna = 0, start → „AUTO 0/∞” (zrzut a3), stop stuknięciem („gracz”)
  A13 konsola bez błędów auto-walki, drzewka i pakietu potworów
Film: klatki z A08 → film_serii.mp4 (ffmpeg). Nazwy kont w wynikach są maskowane.
"""
import io
import json
import os
import subprocess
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
ATR = ("AutoWalka", "AutoLicznik", "AutoLimit", "AutoPowod", "AutoDostepna", "AutoGatunki", "AutoPelne", "ST_AutoFight",
       "PokonalStraznikaLasu", "AutoPass")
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
    "obiekty": (H + 'return H:JSONEncode({ zdalna = game.ReplicatedStorage:FindFirstChild("AutoWalkaZdalna") ~= nil, '
                'sprawdz = game.ServerStorage:FindFirstChild("AutoWalka") ~= nil and game.ServerStorage.AutoWalka:FindFirstChild("Sprawdz") ~= nil })'),
    "atrybuty": H + GR + 'local w = {} for _, a in { %s } do w[a] = g:GetAttribute(a) end return H:JSONEncode(w)' % ", ".join('"%s"' % a for a in ATR),
    # przycisk AUTO u klienta: widoczność, napis, środek na ekranie
    "przycisk": (H + LP + 'local g = lp.PlayerGui:FindFirstChild("AutoWalka") local p = g and g:FindFirstChild("Przycisk") '
                 'local t = p and p:FindFirstChild("Tekst", true) local k = p and p:FindFirstChild("Klodka") '
                 'local w = { jest = g ~= nil, widac = g ~= nil and g.Enabled, napis = t and t.Text, klodka = k and k.Visible, '
                 'kraina = lp:GetAttribute("AutoKraina_LasPasGra") } '
                 'if p then local a, s = p.AbsolutePosition, p.AbsoluteSize w.srodek = { math.floor(a.X + s.X / 2), math.floor(a.Y + s.Y / 2) } '
                 'w.bok = s.X end return H:JSONEncode(w)'),
    "zdalna": H + 'local w = game.ReplicatedStorage.AutoWalkaZdalna:InvokeServer("%s", %s) return H:JSONEncode(w)',
    "kup": 'game.ReplicatedStorage.SkillTreeBuy:FireServer("%s") return "ok"',
    "drzewko": H + GR + 'return H:JSONEncode({ drzewko = g:GetAttribute("SkillTree"), st = g:GetAttribute("ST_AutoFight"), gemy = g:GetAttribute("Gems") })',
    "ustaw": GR + 'g:SetAttribute("%s", %s) return "ok"',
    "do_lasu": (GR + 'g:SetAttribute("WidzialPrzelotLasu", true) local f = workspace.LasPasGra.Sygnaly.PrzeniesDoLasu '
                'local r = f:Invoke(g, { punkt = "las", przelotPo = 0 }) return tostring(type(r) == "table" and r.ok == true)'),
    "kamera": LP + 'return workspace.CurrentCamera.CameraType.Name',
    "test_bohater": KP + 'k:SetAttribute("TestBohater", true) return "ok"',
    "bohater": KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("bohater", "wojownik", "%s"))',
    # najbliższy wolny potwór gatunku (albo Strażnik) i przestawienie postaci obok niego (serwer)
    "obok": (H + GR + KP + 'local hrp = g.Character.HumanoidRootPart local naj, d = nil, 1e9 '
             'for _, c in k.Stan:GetChildren() do local p = c:GetAttribute("Pozycja") '
             'local pasuje = if "%s" == "straznik" then c:GetAttribute("Straznik") == true else c:GetAttribute("Gatunek") == "%s" '
             'if pasuje and p and c:GetAttribute("Stan") ~= "zajety" and (p - hrp.Position).Magnitude < d then naj, d = c, (p - hrp.Position).Magnitude end end '
             'if not naj then return H:JSONEncode({ id = false }) end local p = naj:GetAttribute("Pozycja") '
             'g.Character:PivotTo(CFrame.new(p + Vector3.new(%s, 3, 0))) return H:JSONEncode({ id = naj.Name, d = d })'),
    "walcz": KP + 'k:SetAttribute("OstatniaOdmowa", nil) return tostring(k.Sygnaly.SterowanieKlienta:Invoke("%s", "%s"))',
    "odmowa": KP + 'return tostring(k:GetAttribute("OstatniaOdmowa"))',
    "stan_klienta": H + KP + 'local s = k.Sygnaly.SterowanieKlienta:Invoke("stan") return H:JSONEncode({ walka = s.walka, autoCel = s.autoCel, autoKraina = s.autoKraina })',
    "wynik": (GR + 'workspace.LasPasGra.Sygnaly.WynikWalki:Fire(g, { id = "proba_auto", strefa = "proba", gatunek = "%s", '
              'straznik = false, rzadki = false, wynik = "%s", poziom = 1, koniec = os.clock() + 1, auto = %s }) return "ok"'),
    "pominiecie": H + 'local f = workspace.TestWalki2.Zdalne.PominiecieWalki2 local w = f:InvokeServer("czy", "LasPasGra") return H:JSONEncode(w)',
    # składnik slime do limitu kuźni wprost w pakiecie zapisu gracza próby (znacznik próby: zapis w pamięci)
    "skladnik": (H + GR + 'local D = require(workspace.Kuznia.Moduly.DaneKuzni) local f = workspace.StanGracza.Sygnaly.DanePakietu '
                 'local nazwa = (D.stan and D.stan.pakiet) or "kuznia" local pk = f:Invoke("czytaj", g, nazwa) '
                 'if type(pk) ~= "table" then pk = {} end pk.skladniki = pk.skladniki or {} '
                 'pk.skladniki[D.gatunki.lesny_slime] = D.skladnikMaks local w = f:Invoke("zapisz", g, nazwa, pk) '
                 'local po = f:Invoke("czytaj", g, nazwa) '
                 'return H:JSONEncode({ zapis = type(w) == "table" and w.ok, sztuk = type(po) == "table" and po.skladniki and po.skladniki[D.gatunki.lesny_slime], maks = D.skladnikMaks })'),
    "serwer_walk": KP + 'return tostring(k:GetAttribute("SerwerLicznikWalk"))',
    "faza": H + 'local s = workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("stan") return H:JSONEncode({ faza = type(s) == "table" and s.faza or false })',
    "zamknij": 'workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("zamknij") return "ok"',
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
    film = "--bez-filmu" not in argv
    os.makedirs(wyj, exist_ok=True)
    kl_dir = os.path.join(wyj, "klatki")
    os.makedirs(kl_dir, exist_ok=True)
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

        def zrzut(nazwa, katalog=None):
            try:
                from PIL import Image
                r = call("screen_capture", {"capture_id": nazwa}, timeout=90)
                if r["is_error"] or not r.get("images"):
                    return None
                cel = os.path.join(katalog or wyj, nazwa + ".jpg")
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

        def zdalna(polecenie, powod=None):
            time.sleep(0.45)  # serwer: najwyżej jedna prośba na 0,4 s
            return js(KOD["zdalna"] % (polecenie, json.dumps(powod) if powod else "nil"), "Client")

        def przycisk():
            return js(KOD["przycisk"], "Client")

        def obok(gatunek, dx=4):
            return js(KOD["obok"] % (gatunek, gatunek, dx), "Server")

        def odmowa_auto(gatunek, dx=4):
            cel = obok(gatunek, dx)
            time.sleep(1.0)
            if not cel.get("id"):
                return cel, "brak potwora"
            # po walce bywa odpoczynek (klient wtedy nie prosi serwera) — ponawiamy do 40 s
            w = None
            for _ in range(8):
                luau(KOD["walcz"] % ("walcz_auto", cel["id"]), "Client")
                w = czekaj(lambda: (lambda o: o if o != "nil" else None)(luau(KOD["odmowa"], "Client")), 5, 0.4)
                if w:
                    break
            return cel, w

        if "Current Studio Mode: Edit" not in call("get_studio_state")["text"]:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        print("Play:", call("start_stop_play", {"is_start": True})["text"][:80], flush=True)
        klatki = []
        try:
            czekaj(lambda: "true" == luau(LP + 'return tostring(lp ~= nil and lp.Character ~= nil)', "Client"), 90)
            maski.extend([luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server").strip('"'),
                          luau('return tostring(game:GetService("Players"):GetPlayers()[1].UserId)', "Server").strip('"')])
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
            time.sleep(3.0)

            # A01 gotowość
            ob = js(KOD["obiekty"], "Server")
            a0 = atr()
            p0 = przycisk()
            zapisz("A01", {"obiekty": ob, "atrybuty": a0, "przycisk": p0})
            punkt("A01", ob.get("zdalna") and ob.get("sprawdz") and a0.get("AutoWalka") is False and a0.get("AutoDostepna") is None
                  and p0.get("jest") and not p0.get("widac"),
                  "zdalna %s, Sprawdz %s; AutoWalka %s, AutoDostepna %s; przycisk jest %s, widać w mieście %s" % (
                      ob.get("zdalna"), ob.get("sprawdz"), a0.get("AutoWalka"), a0.get("AutoDostepna"), p0.get("jest"), p0.get("widac")))

            # A02 zablokowana
            w2 = zdalna("start")
            punkt("A02", w2.get("ok") is False and w2.get("powod") == "zablokowana", "start bez odblokowania → %s" % w2)

            # A03 drzewko
            luau(KOD["ustaw"] % ("Gems", "5000"), "Server")
            luau(KOD["ustaw"] % ("PokonalStraznikaLasu", "false"), "Server")
            time.sleep(0.5)
            luau(KOD["kup"] % "Player_Root", "Client")
            time.sleep(0.6)
            luau(KOD["kup"] % "Player_AutoFight", "Client")
            time.sleep(1.0)
            d1 = js(KOD["drzewko"], "Server")
            luau(KOD["ustaw"] % ("PokonalStraznikaLasu", "true"), "Server")
            time.sleep(0.6)
            luau(KOD["kup"] % "Player_AutoFight", "Client")
            time.sleep(1.2)
            d2 = js(KOD["drzewko"], "Server")
            a3 = atr()
            zapisz("A03", {"przed": d1, "po": d2, "atrybuty": a3})
            punkt("A03", "Player_AutoFight" not in (d1.get("drzewko") or "") and d1.get("st") is None
                  and "Player_AutoFight" in (d2.get("drzewko") or "") and d2.get("st") == 20 and a3.get("AutoDostepna") == 20,
                  "bez Strażnika: kupiony %s, ST %s; po Strażniku: kupiony %s, ST_AutoFight %s, AutoDostepna %s" % (
                      "Player_AutoFight" in (d1.get("drzewko") or ""), d1.get("st"), "Player_AutoFight" in (d2.get("drzewko") or ""),
                      d2.get("st"), a3.get("AutoDostepna")))

            # A04 las
            print("do lasu:", luau(KOD["do_lasu"], "Server"), flush=True)
            czekaj(lambda: luau(KOD["kamera"], "Client") == "Custom", 40, 1.0)
            time.sleep(2.5)
            luau(KOD["test_bohater"], "Server")
            time.sleep(0.5)
            print("bohater:", luau(KOD["bohater"] % "12", "Client"), flush=True)
            p4 = czekaj(lambda: (lambda p: p if p.get("widac") else None)(przycisk()), 15, 0.5) or przycisk()
            zrzut("a1_przycisk_w_lesie")
            zapisz("A04", p4)
            punkt("A04", p4.get("widac") and p4.get("kraina") is True and p4.get("napis") == "AUTO" and not p4.get("klodka")
                  and (p4.get("bok") or 0) >= 64,
                  "w Lesie: przycisk widać %s, napis %s, kłódka %s, bok %s px, AutoKraina %s" % (
                      p4.get("widac"), p4.get("napis"), p4.get("klodka"), p4.get("bok"), p4.get("kraina")))

            # A05 nowy gatunek → odmowa serwera; A06 seria bez gatunków staje sama
            w5 = zdalna("start")
            cel5, odm5 = odmowa_auto("lesny_slime")
            zapisz("A05", {"start": w5, "cel": cel5, "odmowa": odm5})
            punkt("A05", w5.get("ok") is True and odm5 == "auto_nowy_gatunek",
                  "start %s (limit %s); walka auto ze slime %s → odmowa %s" % (w5.get("ok"), w5.get("limit"), cel5.get("id"), odm5))
            a6 = czekaj(lambda: (lambda a: a if a.get("AutoWalka") is False else None)(atr()), 25, 1.0) or atr()
            zapisz("A06", a6)
            punkt("A06", a6.get("AutoWalka") is False and a6.get("AutoPowod") == "nowe_gatunki",
                  "seria bez gatunków: AutoWalka %s, powód %s" % (a6.get("AutoWalka"), a6.get("AutoPowod")))

            # A07 5 własnych wygranych (1 prawdziwa + 4 sygnały)
            time.sleep(2.0)
            cel7 = obok("lesny_slime")
            time.sleep(1.0)
            prawdziwa = None
            if cel7.get("id"):
                licznik0 = luau(KOD["serwer_walk"], "Client")
                luau(KOD["walcz"] % ("walcz", cel7["id"]), "Client")
                czekaj(lambda: js(KOD["stan_klienta"], "Client").get("walka") is True, 15, 0.4)
                # zwykła walka (bez serii): okno wyniku czeka na gracza — zamykamy je jak gracz
                czekaj(lambda: js(KOD["faza"], "Client").get("faza") in ("wynik", "brak", "koniec"), 120, 1.0)
                time.sleep(1.0)
                luau(KOD["zamknij"], "Client")
                czekaj(lambda: js(KOD["stan_klienta"], "Client").get("walka") is False, 20, 0.5)
                prawdziwa = {"cel": cel7.get("id"), "licznik_przed": licznik0, "odmowa": luau(KOD["odmowa"], "Client")}
            time.sleep(2.5)
            for _ in range(3):
                luau(KOD["wynik"] % ("lesny_slime", "wygrana", "false"), "Server")
                time.sleep(0.3)
            a7a = atr()
            luau(KOD["wynik"] % ("lesny_slime", "wygrana", "false"), "Server")
            time.sleep(0.6)
            a7b = atr()
            zapisz("A07", {"prawdziwa": prawdziwa, "po_4": a7a, "po_5": a7b})
            punkt("A07", prawdziwa is not None and "lesny_slime" not in (a7a.get("AutoGatunki") or "")
                  and "lesny_slime" in (a7b.get("AutoGatunki") or ""),
                  "prawdziwa walka %s; po 4 wygranych AutoGatunki „%s”, po 5 „%s”" % (
                      prawdziwa, a7a.get("AutoGatunki"), a7b.get("AutoGatunki")))

            # A08 seria 3 walk, start stuknięciem przycisku
            luau(KOD["ustaw"] % ("ST_AutoFight", "3"), "Server")
            time.sleep(0.8)
            obok("lesny_slime", 14)
            time.sleep(1.5)
            p8 = przycisk()
            if p8.get("srodek"):
                klik(p8["srodek"])
            napisy, pomin, n_kl, t0 = set(), None, 0, time.time()
            a8 = atr()
            while time.time() - t0 < 300:
                a8 = atr()
                if a8.get("AutoWalka") is False and t0 + 3 < time.time():
                    break
                p = przycisk()
                if p.get("napis"):
                    napisy.add(p["napis"])
                st = js(KOD["stan_klienta"], "Client")
                if st.get("walka") and pomin is None:
                    pomin = js(KOD["pominiecie"], "Client")
                if film:
                    n_kl += 1
                    k = zrzut("k_%04d" % n_kl, kl_dir)
                    if k:
                        klatki.append(k)
                else:
                    time.sleep(1.0)
            time.sleep(1.5)
            p8b = przycisk()
            zrzut("a2_koniec_serii")
            zapisz("A08", {"atrybuty": a8, "napisy": sorted(napisy), "pominiecie": pomin, "klatki": n_kl})
            punkt("A08", a8.get("AutoWalka") is False and a8.get("AutoPowod") == "koniec_serii" and a8.get("AutoLicznik") == 3
                  and any(x.startswith("AUTO ") and x.endswith("/3") for x in napisy)
                  and isinstance(pomin, dict) and pomin.get("ok") is False and pomin.get("powod") == "auto",
                  "seria: licznik %s/%s, powód %s; napisy %s; pominięcie w serii %s; klatek %d; po serii napis %s" % (
                      a8.get("AutoLicznik"), a8.get("AutoLimit"), a8.get("AutoPowod"), sorted(napisy), pomin, n_kl, p8b.get("napis")))

            # A09 Strażnik
            cel9, odm9 = odmowa_auto("straznik", 9)
            zapisz("A09", {"cel": cel9, "odmowa": odm9})
            punkt("A09", odm9 == "auto_straznik", "walka auto ze Strażnikiem %s → odmowa %s" % (cel9.get("id"), odm9))

            # A10 przegrana kończy serię
            obok("lesny_slime", 30)
            time.sleep(1.5)
            w10 = zdalna("start")
            luau(KOD["wynik"] % ("lesny_slime", "przegrana", "true"), "Server")
            a10 = czekaj(lambda: (lambda a: a if a.get("AutoWalka") is False else None)(atr()), 8, 0.5) or atr()
            zapisz("A10", {"start": w10, "atrybuty": a10})
            punkt("A10", w10.get("ok") is True and a10.get("AutoWalka") is False and a10.get("AutoPowod") == "przegrana",
                  "start %s; po przegranej AutoWalka %s, powód %s" % (w10.get("ok"), a10.get("AutoWalka"), a10.get("AutoPowod")))

            # A11 pełny plecak
            sk = js(KOD["skladnik"], "Server")
            time.sleep(0.8)
            w11 = zdalna("start")
            a11a = atr()
            a11 = czekaj(lambda: (lambda a: a if a.get("AutoWalka") is False else None)(atr()), 30, 1.0) or atr()
            zapisz("A11", {"skladnik": sk, "start": w11, "po_starcie": a11a, "koniec": a11})
            punkt("A11", "lesny_slime" in (a11a.get("AutoPelne") or "") and a11.get("AutoWalka") is False
                  and a11.get("AutoPowod") == "pelny_plecak" and a11.get("AutoLicznik") == 0,
                  "składnik: %s; AutoPelne „%s”; seria: AutoWalka %s, powód %s, walk %s" % (
                      sk, a11a.get("AutoPelne"), a11.get("AutoWalka"), a11.get("AutoPowod"), a11.get("AutoLicznik")))

            # A12 AUTO PASS (seria z A11 musi stać)
            if atr().get("AutoWalka"):
                zdalna("stop", "gracz")
            luau(KOD["ustaw"] % ("AutoPass", "true"), "Server")
            time.sleep(0.8)
            a12a = atr()
            w12 = zdalna("start")
            time.sleep(1.2)
            p12 = przycisk()
            zrzut("a3_auto_pass")
            if p12.get("srodek"):
                time.sleep(0.5)
                klik(p12["srodek"])
            a12 = czekaj(lambda: (lambda a: a if a.get("AutoWalka") is False else None)(atr()), 8, 0.5) or atr()
            zapisz("A12", {"przed": a12a, "start": w12, "przycisk": p12, "po": a12})
            punkt("A12", a12a.get("AutoDostepna") == 0 and w12.get("ok") is True and w12.get("limit") == 0
                  and (p12.get("napis") or "").endswith("/∞") and a12.get("AutoWalka") is False and a12.get("AutoPowod") == "gracz",
                  "AutoDostepna %s; start %s (limit %s); napis %s; po stuknięciu AutoWalka %s, powód %s" % (
                      a12a.get("AutoDostepna"), w12.get("ok"), w12.get("limit"), p12.get("napis"), a12.get("AutoWalka"), a12.get("AutoPowod")))
        finally:
            kons = ""
            try:
                kons = call("get_console_output")["text"] or ""
            except Exception:  # noqa: BLE001
                pass
            klucze = ("[AutoWalka]", "AutoWalka", "KlientPotworow", "SerwerPotworow", "SkillTree", "OdtwarzaczWalki2", "SerwerWalki2")
            zle = [l for l in kons.splitlines() if any(x in l for x in klucze)
                   and any(x in l.lower() for x in ("error", "stack", "błąd", "attempt to", "nil value"))]
            seria = [l for l in kons.splitlines() if "[AutoWalka]" in l][:20]
            zapisz("konsola", {"bledy": zle[:40], "seria": seria})
            punkt("A13", not zle, "konsola: %d wpisów z błędem; wpisy serii: %s" % (len(zle), seria[:6]))
            print("Stop:", call("start_stop_play", {"is_start": False})["text"][:80], flush=True)
            czekaj(lambda: "Current Studio Mode: Edit" in call("get_studio_state")["text"], 40, 0.5)
    if film and klatki:
        mp4 = os.path.join(wyj, "film_serii.mp4")
        lista = os.path.join(kl_dir, "lista.txt")
        with open(lista, "w", encoding="utf-8") as f:
            for k in klatki:
                f.write("file '%s'\nduration 0.25\n" % k.replace("\\", "/"))
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista,
                            "-vf", "scale=1280:-2,format=yuv420p", "-r", "24", "-c:v", "libx264", "-crf", "26", mp4],
                           capture_output=True, text=True)
        print("film:", mp4 if r.returncode == 0 else ("ffmpeg: " + (r.stderr or "")[:300]), flush=True)
    bledy = [x for x in LISTA if x[1] != "OK"]
    print("WYNIK: %d/%d OK" % (len(LISTA) - len(bledy), len(LISTA)))
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()
