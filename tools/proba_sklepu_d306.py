#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba nowych produktów za Robuxy w Play (Karol 19.12.2026, zadanie: D-306 — STARTER PACK, VIP, 2X EXP, 2X EXP 30 MIN;
agent Karola). Wzór: tools/proba_sklepu_robux.py (ten sam magazyn próby i te same haczyki tylko-Studio).

    python -B tools/proba_sklepu_d306.py <folder wyników POZA repo> [--studio <id>]

Play przez tools/studio_mcp.py ze znacznikiem próby (D-110) i osobnym MAGAZYNEM PRÓBY (zapis …_Studio_Proba — prawdziwy
zapis gracza nietknięty). Okien zakupu Roblox narzędzie nie kliknie: zakup udają haczyki ServerStorage/SklepRobux/
ProbaParagonu (ta sama funkcja co ProcessReceipt), ProbaPrzepustki (ta sama ścieżka co zakup karnetu) i ProbaD306
(korzyści karnetów od razu, zapis reszty boostu, udawany region bez Diamentów, następny dzień UTC). Nowe produkty są
w Roblox zdjęte ze sprzedaży, póki kod nie jest w wydanej grze — okno pokazuje je w próbie dzięki atrybutowi
PokazWszystko na ScreenGui SklepRobux u klienta (D13 sprawdza też, że bez niego ich nie ma).
  D01 karnety po wejściu (konto twórcy ma je z urzędu, inaczej haczyk zakupu): StarterPack, Vip, Exp2x; STARTER: broń
      w kuźni (uid STARTER, Rare, wszystkie oceny B, broń poziomu 1 klasy) i flagi s.b, s.g w pakiecie; VIP: dzień v
  D02 STARTER drugi raz (korzyści od razu): bez drugiej broni i bez Diamentów
  D03 VIP: ten sam dzień — nic; następny dzień UTC — +50 Diamentów i +900 s 2X EXP raz (D-353)
  D04 region bez Diamentów: DiamentyZakazane, VIP następnego dnia bez Diamentów
  D05 premia EXP: PremiaXPSklep 1,2 (2X EXP + VIP, bez dziennej mikstury); łup z walki 100 EXP → +120; nagroda questu bez premii
  D06 paragon 2X EXP 30 MIN: PurchaseGranted, BoostXPDo ≈ +1800 s, pole b w profilu; ten sam paragon drugi raz — bez
      dodania; drugi zakup — +1800 s (razem ≈ 3600 s); premia 2,2
  D07 łup z walki przy boostcie: +220 (o 100 więcej niż bez boostu = ×3,2)
  D08 plakietka HUD „2X EXP mm:ss” nad paskiem EXP, napis ≥ 12 px (zrzut d1)
  D09 czas boostu płynie w grze: zapis reszty do profilu maleje
  D10 zagroda: 6 miejsc z VIP, 5 bez (atrybut na chwilę zdjęty)
  D11 napis [VIP] przed nazwą postaci
  D12 okno sklepu (komputer, PokazWszystko): BUNDLES, karnety, Diamenty; kupione karnety OWNED, boost z ceną (zrzut d2);
      opis STARTER bez Diamentów w regionie bez nich
  D13 bez PokazWszystko: produkty zdjęte ze sprzedaży znikają z okna
  D14 prośby klienta: STARTER → masz_juz; boost → ok (okno zakupu Roblox; na końcu)
  D15 konsola bez błędów sklepu, przepustek, kuźni, petów i stanu gracza
Nazwy kont w wynikach są maskowane.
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

STARTER, VIP, EXP2X, BOOST = 2132109692, 2129033695, 2129925709, 3748111936
H = 'local H = game:GetService("HttpService") '
GR = 'local g = game:GetService("Players"):GetPlayers()[1] '
LP = 'local lp = game:GetService("Players").LocalPlayer '
PD = 'local f = game.ServerStorage.SklepRobux.ProbaD306 '
ATR = ("Gems", "StarterPack", "Vip", "Exp2x", "BoostXPDo", "PremiaXPSklep", "DiamentyZakazane", "Class", "StanGraczaWczytany",
       "StanGraczaZapis", "Level")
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
    "hud_on": LP + 'local hud = lp.PlayerGui:FindFirstChild("HUD") if hud then hud.Enabled = true end return "ok"',
    "atrybuty": H + GR + 'local w = {} for _, a in { %s } do w[a] = g:GetAttribute(a) end w.teraz = workspace:GetServerTimeNow() '
                'return H:JSONEncode(w)' % ", ".join('"%s"' % a for a in ATR),
    "stan": H + GR + PD + 'return H:JSONEncode(f:Invoke("stan", g))',
    "korzysci": H + GR + PD + 'return H:JSONEncode(f:Invoke("korzysci", g))',
    "zapisz_boost": H + GR + PD + 'return H:JSONEncode(f:Invoke("zapisz_boost", g))',
    "polityka": H + GR + PD + 'return H:JSONEncode(f:Invoke("polityka", g, %s))',
    "dzien_plus": H + PD + 'return H:JSONEncode(f:Invoke("dzien_plus", 1))',
    "przepustka": GR + 'return tostring(game.ServerStorage.SklepRobux.ProbaPrzepustki:Invoke(g, %d))',
    "paragon": (GR + 'local f = game.ServerStorage.SklepRobux.ProbaParagonu '
                'return tostring(f:Invoke({ PlayerId = g.UserId, ProductId = %d, PurchaseId = "%s", CurrencySpent = 79 }))'),
    # broń STARTER w kuźni (haczyk stanu kuźni)
    "starter_bron": (H + GR + 'local w = workspace.Kuznia.Sygnaly.SterowanieSerwera:Invoke("stan", g) local e = {} '
                     'if type(w) == "table" and type(w.dane) == "table" then for _, x in w.dane.egzemplarze do '
                     'if x.uid == "STARTER" then table.insert(e, { id = x.id, rzadkosc = x.rzadkosc, kraina = x.kraina, '
                     'oceny = x.oceny, statystyki = x.statystyki, rozrzut = x.rozrzut }) end end end '
                     'local pula = {} local D = require(workspace.Kuznia.Moduly.DaneKuzni) '
                     'local P = D.przedmioty[e[1] and e[1].id or ""] '
                     'return H:JSONEncode({ ile = #e, e = e[1], poziom = P and P.poziom, slot = P and P.slot, '
                     'egzemplarzy = type(w) == "table" and type(w.dane) == "table" and #w.dane.egzemplarze or -1 })'),
    # łup przez Sygnaly/PrzyznajLup (walka albo nagroda questu); wynik = EXP z atrybutu OstatniLup kontenera
    "lup": (GR + 'local k = workspace.StanGracza local f = k.Sygnaly.PrzyznajLup '
            'local w = f:Invoke(g, { zrodlo = "%s", wynik = "%s", czas = 0, lup = { zloto = 0, doswiadczenie = 100 } }) '
            'return tostring(type(w) == "table" and w.ok) .. "|" .. tostring(k:GetAttribute("OstatniLup"))'),
    "zagroda": (H + GR + 'local w = workspace.PetyProba.Sygnaly.SterowanieSerwera:Invoke("zagroda", g) '
                'return H:JSONEncode({ miejsc = type(w) == "table" and type(w.stan) == "table" and w.stan.miejsc or false })'),
    "ustaw": GR + 'g:SetAttribute("%s", %s) return "ok"',
    "nazwa": GR + 'local h = g.Character and g.Character:FindFirstChildOfClass("Humanoid") return tostring(h and h.DisplayName)',
    "plakietka": (H + LP + 'local hud = lp.PlayerGui:FindFirstChild("HUD") local xp = hud and hud:FindFirstChild("XPPanel") '
                  'local b = xp and xp:FindFirstChild("Boost_xp") local t = b and b:FindFirstChild("Czas") '
                  'return H:JSONEncode({ jest = b ~= nil, widac = b ~= nil and b.Visible, tekst = t and t.Text, '
                  'px = t and math.floor(t.TextBounds.Y), h = b and math.floor(b.AbsoluteSize.Y), w = b and math.floor(b.AbsoluteSize.X), '
                  'xp_y = xp and math.floor(xp.AbsolutePosition.Y), b_y = b and math.floor(b.AbsolutePosition.Y + b.AbsoluteSize.Y) })'),
    "pokaz_wszystko": LP + 'local g = lp.PlayerGui:FindFirstChild("SklepRobux") if g then g:SetAttribute("PokazWszystko", %s) end return "ok"',
    "otworz_sklep": 'game.ReplicatedStorage.HUDButtonPressed:Fire("Shop") return "ok"',
    "karty": (H + LP + 'local g = lp.PlayerGui:FindFirstChild("SklepRobux") local w = { karty = {}, opisy = {}, sekcje = {} } '
              'if g then for _, d in g:GetDescendants() do if d:IsA("GuiObject") and string.sub(d.Name, 1, 6) == "Karta_" then '
              'local c = d:FindFirstChild("Price", true) local o = d:FindFirstChild("Desc") w.karty[string.sub(d.Name, 7)] = c and c.Text or "?" '
              'w.opisy[string.sub(d.Name, 7)] = o and o.Text elseif d:IsA("GuiObject") and string.sub(d.Name, 1, 7) == "Sekcja_" then '
              'table.insert(w.sekcje, string.sub(d.Name, 8)) end end '
              'local ps = g:FindFirstChild("Pssst", true) local t = ps and ps:FindFirstChildWhichIsA("TextLabel", true) '
              # 23.12.2026: przy zamkniętym sklepie podziękowanie pokazuje pigułka CandyKomunikaty
              'local kk = g.Parent:FindFirstChild("Komunikaty") kk = kk and kk:FindFirstChild("Komunikat") if kk then t = kk.Tekst end '
              'w.handlarz = t and t.Text w.otwarte = g.Enabled end return H:JSONEncode(w)'),
    "kup": H + 'local w = game.ReplicatedStorage.SklepRobuxZdalna:InvokeServer("kup", %s) return H:JSONEncode(w)',
}


def mikstury():
    """D-353: mikstury w oknie = te z numerem w Roblox; DIAMOND RUSH w tym punkcie zakrywa zakaz z D04"""
    with io.open(os.path.join(REPO, "src", "shared", "SklepRobuxDane.luau"), encoding="utf-8") as f:
        t = f.read()
    return {i for i in ("exp15", "stats15") if re.search(r'id = "%s"[^\n]*?produkt = [1-9]' % i, t)}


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
        return re.sub(r"Players\.[A-Za-z0-9_]+", "Players.<gracz>", t)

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
            return (r["text"] or "").strip().strip('"')

        def js(kod, dm):
            r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
            if r["is_error"]:
                raise StudioError(r["text"][:800])
            t = (r["text"] or "").strip()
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

        def exp_lupu(zrodlo, wynik):
            t = luau(KOD["lup"] % (zrodlo, wynik), "Server")
            m = re.search(r":(-?\d+)xp", t)
            return (t.split("|")[0] == "true"), (int(m.group(1)) if m else None)

        if "Current Studio Mode: Edit" not in call("get_studio_state")["text"]:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        print("magazyn próby:", zapis_prob._luau(lambda n, a, t: call(n, a, t), zapis_prob.kod_magazynu(), {}), flush=True)
        print("Play:", call("start_stop_play", {"is_start": True})["text"][:80], flush=True)
        try:
            czekaj(lambda: "true" == luau(LP + 'return tostring(lp ~= nil and lp.Character ~= nil)', "Client"), 90)
            maski.extend([luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server"),
                          luau('return game:GetService("Players"):GetPlayers()[1].DisplayName', "Server"),
                          luau('return tostring(game:GetService("Players"):GetPlayers()[1].UserId)', "Server")])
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
            luau(KOD["hud_on"], "Client")
            czekaj(lambda: atr().get("StanGraczaWczytany") is True, 40, 1.0)
            a0 = atr()
            # karnety: konto twórcy ma je z urzędu (UserOwnsGamePassAsync); inaczej zakup przez haczyk
            kupione = {}
            for nazwa, numer in (("StarterPack", STARTER), ("Vip", VIP), ("Exp2x", EXP2X)):
                if not czekaj(lambda: atr().get(nazwa) is True, 12, 1.0):
                    kupione[nazwa] = luau(KOD["przepustka"] % numer, "Server")
            # korzyści przychodzą z pętli serwera (co sekundę, gdy karnet przyszedł) — czekamy na flagi STARTER i dzień VIP
            st1 = czekaj(lambda: (lambda st: st if (st.get("pakiet") or {}).get("s", {}).get("b") and (st.get("pakiet") or {}).get("v")
                                  else None)(js(KOD["stan"], "Server")), 40, 1.5) or js(KOD["stan"], "Server")
            a1 = atr()
            b1 = js(KOD["starter_bron"], "Server")
            e1 = b1.get("e") or {}
            oceny = set((e1.get("oceny") or {}).values())
            pk1 = st1.get("pakiet") or {}
            zapisz("D01", {"atrybuty_start": a0, "kupione_haczykiem": kupione, "stan": st1, "atrybuty": a1, "bron": b1})
            punkt("D01", a1.get("StarterPack") is True and a1.get("Vip") is True and a1.get("Exp2x") is True
                  and b1.get("ile") == 1 and e1.get("rzadkosc") == "rare" and oceny == {"B"} and b1.get("poziom") == 1
                  and b1.get("slot") == "Weapon" and pk1.get("s", {}).get("b") is True and pk1.get("s", {}).get("g") is True
                  and pk1.get("v") == st1.get("dzien"),
                  "karnety %s/%s/%s (haczyk: %s); broń STARTER: %s szt., %s, %s, oceny %s, poziom %s, statystyki %s; "
                  "flagi s=%s, dzień VIP %s (dziś %s); Diamenty %s → %s" % (
                      a1.get("StarterPack"), a1.get("Vip"), a1.get("Exp2x"), kupione or "-", b1.get("ile"), e1.get("id"),
                      e1.get("rzadkosc"), sorted(oceny), b1.get("poziom"), e1.get("statystyki"), pk1.get("s"), pk1.get("v"),
                      st1.get("dzien"), a0.get("Gems"), a1.get("Gems")))

            # D02 STARTER drugi raz
            g2 = atr().get("Gems")
            k2 = js(KOD["korzysci"], "Server")
            time.sleep(0.5)
            a2 = atr()
            b2 = js(KOD["starter_bron"], "Server")
            zapisz("D02", {"korzysci": k2, "gemy": [g2, a2.get("Gems")], "bron": b2})
            punkt("D02", k2.get("ok") is True and a2.get("Gems") == g2 and b2.get("ile") == 1,
                  "korzyści %s; Diamenty %s → %s; broni STARTER %s" % (k2, g2, a2.get("Gems"), b2.get("ile")))

            # D03 VIP: ten sam dzień — nic; następny dzień — +30 raz
            dz = js(KOD["dzien_plus"], "Server")
            g3 = atr().get("Gems")
            js(KOD["korzysci"], "Server")
            g3b = atr().get("Gems")
            js(KOD["korzysci"], "Server")
            g3c = atr().get("Gems")
            st3 = js(KOD["stan"], "Server")
            zapisz("D03", {"dzien": dz, "gemy": [g2, g3, g3b, g3c], "v": (st3.get("pakiet") or {}).get("v")})
            punkt("D03", a2.get("Gems") == g2 and g3b == g3 + 50 and (st3.get("pakiet") or {}).get("vb") == dz.get("dzien") and g3c == g3b and (st3.get("pakiet") or {}).get("v") == dz.get("dzien"),
                  "ten sam dzień: bez zmian (%s); następny dzień %s: %s → %s, drugi raz %s; dzień w profilu %s" % (
                      g2, dz.get("dzien"), g3, g3b, g3c, (st3.get("pakiet") or {}).get("v")))

            # D04 region bez Diamentów
            js(KOD["polityka"] % "false", "Server")
            js(KOD["dzien_plus"], "Server")
            g4 = atr().get("Gems")
            js(KOD["korzysci"], "Server")
            a4 = atr()
            zapisz("D04", {"gemy": [g4, a4.get("Gems")], "bez_diamentow": a4.get("DiamentyZakazane")})
            punkt("D04", a4.get("Gems") == g4 and a4.get("DiamentyZakazane") is True,
                  "VIP następnego dnia bez Diamentów: %s → %s; DiamentyZakazane %s" % (g4, a4.get("Gems"), a4.get("DiamentyZakazane")))

            # D05 premia EXP bez boostu
            luau(KOD["ustaw"] % ("BoostXPDo", "nil"), "Server")       # D-353: bez dziennej mikstury VIP
            time.sleep(1.5)
            a5 = atr()
            ok5, xp5 = exp_lupu("LasPasGra", "wygrana")
            ok5b, xp5b = exp_lupu("Questy", "nagroda")
            zapisz("D05", {"premia": a5.get("PremiaXPSklep"), "walka": [ok5, xp5], "nagroda": [ok5b, xp5b]})
            punkt("D05", abs((a5.get("PremiaXPSklep") or 0) - 1.2) < 1e-6 and ok5 and xp5 is not None and xp5 >= 220
                  and ok5b and xp5b == 100,
                  "PremiaXPSklep %s; łup walki 100 → %s EXP (w tym +120 ze sklepu i premie petów/drzewka); nagroda questu 100 → %s" % (
                      a5.get("PremiaXPSklep"), xp5, xp5b))

            # D06 paragon boostu
            pid = "PROBA306-%d" % int(time.time())
            d6 = luau(KOD["paragon"] % (BOOST, pid + "-1"), "Server")
            a6 = atr()
            st6 = js(KOD["stan"], "Server")
            d6b = luau(KOD["paragon"] % (BOOST, pid + "-1"), "Server")
            a6b = atr()
            d6c = luau(KOD["paragon"] % (BOOST, pid + "-2"), "Server")
            a6c = atr()
            st6c = js(KOD["stan"], "Server")
            time.sleep(1.3)
            a6d = atr()
            r1 = (a6.get("BoostXPDo") or 0) - (a6.get("teraz") or 0)
            r2 = (a6b.get("BoostXPDo") or 0) - (a6.get("BoostXPDo") or 0)
            r3 = (a6c.get("BoostXPDo") or 0) - (a6c.get("teraz") or 0)
            # 19.12 (pierwsza próba): zapis „teraz” po paragonie trwa kilka sekund, a czas boostu w tym czasie płynie — drugi
            # zakup przesuwa KONIEC boostu o 1800 s (nie daje „3600 od teraz”)
            przesuw = (a6c.get("BoostXPDo") or 0) - (a6.get("BoostXPDo") or 0)
            # 26.12: profil trzyma resztę z chwili zakupu, a „teraz” czytamy po zapisie (kilka sekund później) — stąd ta sama
            # tolerancja 20 s co przy r1; reszta w profilu nie może być mniejsza niż w grze
            b6, b6c = (st6.get("pakiet") or {}).get("b"), (st6c.get("pakiet") or {}).get("b")
            zapisz("D06", {"decyzje": [d6, d6b, d6c], "reszta": [r1, r2, r3], "przesuw": przesuw, "b": [b6, b6c],
                           "premia": a6d.get("PremiaXPSklep")})
            punkt("D06", d6.endswith("PurchaseGranted") and d6b.endswith("PurchaseGranted") and d6c.endswith("PurchaseGranted")
                  and 1780 <= r1 <= 1801 and abs(r2) < 0.01 and abs(przesuw - 1800) <= 1.5 and b6 == 1800
                  and isinstance(b6c, (int, float)) and -2 <= b6c - r3 <= 20 and abs((a6d.get("PremiaXPSklep") or 0) - 2.2) < 1e-6,
                  "paragony %s / ten sam %s / drugi %s; reszta po 1. %.0f s, po powtórce +%.2f s, drugi zakup przesuwa koniec o "
                  "%.1f s (reszta %.0f s); w profilu %s → %s; premia %s" % (d6, d6b, d6c, r1, r2, przesuw, r3, b6, b6c,
                                                                           a6d.get("PremiaXPSklep")))

            # D07 łup przy boostcie
            ok7, xp7 = exp_lupu("LasPasGra", "wygrana")
            zapisz("D07", {"walka": [ok7, xp7], "bez_boostu": xp5})
            punkt("D07", ok7 and xp7 is not None and xp5 is not None and xp7 - xp5 == 100,
                  "łup walki 100 przy boostcie → %s EXP (bez boostu %s; różnica %s = +100%%)" % (
                      xp7, xp5, None if xp7 is None or xp5 is None else xp7 - xp5))

            # D08 plakietka HUD
            time.sleep(1.0)
            p8 = js(KOD["plakietka"], "Client")
            zrzut("d1_plakietka_hud")
            zapisz("D08", p8)
            punkt("D08", p8.get("widac") is True and re.match(r"^2X EXP (\d+:)?\d+:\d\d$", str(p8.get("tekst") or "")) is not None
                  and (p8.get("px") or 0) >= 12 and (p8.get("b_y") or 9999) <= (p8.get("xp_y") or 0) + 2,
                  "plakietka %s, „%s”, napis %s px, %s×%s px, nad paskiem EXP %s" % (
                      p8.get("widac"), p8.get("tekst"), p8.get("px"), p8.get("w"), p8.get("h"),
                      (p8.get("b_y") or 9999) <= (p8.get("xp_y") or 0) + 2))

            # D09 czas boostu płynie: zapis reszty maleje
            time.sleep(4.0)
            js(KOD["zapisz_boost"], "Server")
            st9 = js(KOD["stan"], "Server")
            b9 = (st9.get("pakiet") or {}).get("b")
            zapisz("D09", {"b": [b6c, b9]})
            punkt("D09", isinstance(b9, (int, float)) and isinstance(b6c, (int, float)) and 3 <= b6c - b9 <= 20,
                  "reszta boostu w profilu %s → %s s po kilku sekundach gry" % (b6c, b9))

            # D10 zagroda
            z10 = js(KOD["zagroda"], "Server")
            luau(KOD["ustaw"] % ("Vip", "nil"), "Server")
            time.sleep(0.3)
            z10b = js(KOD["zagroda"], "Server")
            luau(KOD["ustaw"] % ("Vip", "true"), "Server")
            time.sleep(1.2)
            zapisz("D10", {"vip": z10, "bez": z10b})
            punkt("D10", z10.get("miejsc") == 6 and z10b.get("miejsc") == 5,
                  "miejsc w zagrodzie: z VIP %s, bez %s" % (z10.get("miejsc"), z10b.get("miejsc")))

            # D11 napis VIP
            n11 = luau(KOD["nazwa"], "Server")
            zapisz("D11", {"nazwa": n11})
            punkt("D11", n11.startswith("[VIP] "), "nazwa postaci „%s”" % n11)

            # D12 okno sklepu z PokazWszystko; opis STARTER bez Diamentów (region z D04)
            luau(KOD["pokaz_wszystko"] % "true", "Client")
            luau(KOD["otworz_sklep"], "Client")
            time.sleep(3.0)
            k12 = js(KOD["karty"], "Client")
            zrzut("d2_sklep_komputer")
            karty = k12.get("karty") or {}
            oczek = {"starter", "vip", "exp2x", "autopass", "skippass", "gems_s", "gems_m", "gems_l",
                     "jajko_premium", "set", "demigod"} | mikstury()
            opis_st = (k12.get("opisy") or {}).get("starter") or ""
            js(KOD["polityka"] % "true", "Server")
            time.sleep(1.5)
            k12b = js(KOD["karty"], "Client")
            opis_st2 = (k12b.get("opisy") or {}).get("starter") or ""
            zapisz("D12", {"okno": k12, "po_regionie": k12b})
            punkt("D12", set(karty) == oczek and karty.get("starter") == "OWNED" and karty.get("vip") == "OWNED"
                  and karty.get("exp2x") == "OWNED" and "exp30" not in karty
                  and k12.get("sekcje", [])[:1] == ["Bundles"] and "Diamonds" not in opis_st and "Diamonds" in opis_st2,
                  "karty %s; sekcje %s; opis STARTER bez Diamentów „%s”, z nimi „%s”" % (
                      karty, k12.get("sekcje"), opis_st, opis_st2))

            # D13 bez PokazWszystko — produkty zdjęte ze sprzedaży znikają
            luau(KOD["pokaz_wszystko"] % "nil", "Client")
            time.sleep(1.5)
            k13 = js(KOD["karty"], "Client")
            nowe = {"exp15", "gems15", "stats15"}      # póki zdjęte ze sprzedaży (karnety są w sprzedaży od 25.12)
            zapisz("D13", k13)
            punkt("D13", not (set(k13.get("karty") or {}) & nowe) and {"autopass", "gems_s"} <= set(k13.get("karty") or {}),
                  "karty bez PokazWszystko: %s" % sorted(k13.get("karty") or {}))
            luau(KOD["pokaz_wszystko"] % "true", "Client")
            time.sleep(1.2)

            # D14 prośby klienta (na końcu: okno zakupu Roblox zostaje na ekranie)
            w14 = js(KOD["kup"] % '"starter"', "Client")
            time.sleep(1.1)
            w14b = js(KOD["kup"] % '"exp15"', "Client")
            zapisz("D14", {"starter": w14, "exp15": w14b})
            punkt("D14", w14.get("powod") == "masz_juz" and w14b.get("ok") is True,
                  "STARTER → %s; 2X EXP 15 MIN → %s" % (w14, w14b))

            # D15 konsola
            r = call("get_console_output", {})
            tekst = r.get("text") or ""
            klucze = ("SklepRobux", "Przepustki", "Kuzni", "Kuźni", "Petow", "Petów", "SerwerStanu", "StanGracza")
            zle = [l for l in tekst.splitlines() if any(k in l for k in klucze) and ("error" in l.lower() or "BŁĄD" in l
                                                                                      or "attempt to" in l or "Stack" in l)]
            druk = [l for l in tekst.splitlines() if "[SklepRobux]" in l][-12:]
            zapisz("D15", {"bledy": zle[:20], "sklep": druk})
            punkt("D15", not zle, "błędy w konsoli: %d %s" % (len(zle), zle[:3]))
        finally:
            print("Stop:", call("start_stop_play", {"is_start": False})["text"][:80], flush=True)
            czekaj(lambda: "Current Studio Mode: Edit" in call("get_studio_state")["text"], 40, 0.5)
    bledy = [x for x in LISTA if x[1] != "OK"]
    print("WYNIK: %d/%d OK" % (len(LISTA) - len(bledy), len(LISTA)))
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()
