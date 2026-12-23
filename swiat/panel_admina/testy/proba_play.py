# -*- coding: utf-8 -*-
"""Próba panelu admina w Roblox Studio (5.12.2026) — jedna sesja Play na MAGAZYNIE PRÓBY, nigdy na zapisie człowieka.

    python -B swiat/panel_admina/testy/proba_play.py <folder wyników POZA repo> [--studio <id>]
    python -B swiat/panel_admina/testy/proba_play.py --sprawdz     # bez Studio: każdy kawałek Luau parsuje się

Play idzie przez tools/studio_mcp.py → tools/zapis_prob.py (znacznik próby). Przed Play próba ustawia w trybie Edit
StanGracza.ZapisProbaMagazyn = true (serwer stanu pracuje na …_Studio_Proba) i PanelAdmina.BezPrzeniesienia = true
(po „nowej grze” gracz zostaje w grze, żeby sprawdzić przywrócenie). Rekord i kopie próby są kasowane przed i po.
Jeden zrzut (P12: zakładka Zapis ze skrótem testera).

LISTA (OK / BŁĄD / ?):
  P01 gotowość: serwer i klient panelu, zapis na magazynie próby, gracz „aktywny”
  P02 admin: przycisk ADM w PlayerGui, „stan” ok, katalog > 100 przedmiotów
  P03 okno i filtry: otwarte, liczba kafelków; filtr slot = broń, kraina = Bagno
  P04 przymiarka: broń, tarcza, hełm i zbroja gładka na kocie (Bron, Tarcza, bryły stroju), jeden na slot,
      zapis i ekwipunek bez zmian (StrojProba_, StrojKuzni_, profil)
  P05 „Zdejmij wszystko”: kot bez broni i stroju; P06 „Wróć do ekwipunku”: atrybut zdjęty, broń startowa wraca
  P07 odmowy: zły przedmiot, zła akcja, za szybko, „Nowa gra” bez TAK
  P08 „Nowa gra” z TAK: kopia (Złoto z gry), rekord bez profilu i bez sesji, StanGraczaZapis „po_resecie”
  P09 „Przywróć” (bez BezPrzeniesienia): rekord = kopia, gracz wyrzucony z komunikatem (Studio)
  P10 po Stop: rekord próby nadal = kopia, sesja oddana; sprzątanie
  P12 skrót testera Gór (23.12.2026): kopia, poziom 65, Rybki, strażnicy, komplet Epic Pustyni założony; drugi raz bez dubli
  P11 konsola: bez błędów [PanelAdmina] / [StanGracza] / KotRasySwiat
"""
import json
import os
import re
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
STAN = os.path.join(REPO, "swiat", "stan_gracza")
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "tools", "walka"),
           os.path.join(REPO, "tools"), STAN):  # STAN na początku: dane.py stanu gracza przed innymi o tej nazwie
    if _s in sys.path:
        sys.path.remove(_s)
    sys.path.insert(0, _s)
import dane as DANE  # noqa: E402
import zapis_prob as ZP  # noqa: E402

D = DANE.aktualny()[1]
G = D["zapis"]
MAGAZYN_PROBY = G["magazyn"] + G["przyrostek_studio"] + G["proba"]["przyrostek"]
MIEJSCE = 129485428021967

H = 'local H = game:GetService("HttpService") '
GR = 'local gracz = game:GetService("Players"):GetPlayers()[1] '
PA = 'local pa = workspace:FindFirstChild("PanelAdmina") '
ZD = 'local z = workspace.PanelAdmina.Zdalne.PanelAdmina '
HK = 'local hk = workspace.PanelAdmina.Sygnaly.SterowanieKlienta '
# rekord próby (Edit albo serwer Play): tylko magazyn …_Studio_Proba
REKORD = H + ('local nazwa = "%s" if not string.find(nazwa, "_Studio_Proba", 1, true) then return "STOP" end '
              'local uid = %s local ds = game:GetService("DataStoreService"):GetDataStore(nazwa) '
              'local kasuj = %s local w = {} for _, k in { "%s", "%s" } do '
              'local ok, r = pcall(function() return ds:GetAsync(k .. uid) end) '
              'if kasuj and ok and r ~= nil then local okU, bl = pcall(function() ds:RemoveAsync(k .. uid) end) '
              'if not okU then w.bladUsuwania = tostring(bl) end end '
              'if ok and type(r) == "table" then local p = r.profil '
              'w[k] = { profil = type(p) == "table" and { zloto = p.zloto, poziom = p.poziom, klasa = p.idKlasy } or false, '
              'sesja = r.sesja ~= nil, kopie = type(r.kopie) == "table" and #r.kopie or nil, '
              'zlotoKopii = type(r.kopie) == "table" and r.kopie[1] and r.kopie[1].profil.zloto or nil } '
              'else w[k] = ok and "brak" or ("blad " .. tostring(r)) end end return H:JSONEncode(w)')
UID_EDIT = 'game:GetService("StudioService"):GetUserId()'
UID_PLAY = 'game:GetService("Players"):GetPlayers()[1].UserId'
KOD = {
    "edit": H + PA + ('local s = workspace:FindFirstChild("StanGracza") '
                      'return H:JSONEncode({ panel = pa ~= nil and pa:GetAttribute("Wygenerowane") == true, '
                      'admini = pa and #string.split(pa:GetAttribute("Admini") or "", ",") or 0, '
                      'stan = s ~= nil, sygnal = s ~= nil and s.Sygnaly:FindFirstChild("ZapisAdmina") ~= nil, '
                      'koty = game:GetService("ReplicatedStorage"):FindFirstChild("KotyRasSwiat") ~= nil })'),
    "bez_przeniesienia": PA + 'pa:SetAttribute("BezPrzeniesienia", %s) return "OK"',
    "gotowy_klient": 'local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)',
    "serwer": H + GR + PA + ('local s = workspace:FindFirstChild("StanGracza") if not gracz then return "{}" end '
                             'return H:JSONEncode({ panel = pa:GetAttribute("SerwerPaneluGotowy"), '
                             'katalog = pa:GetAttribute("KatalogPrzedmiotow"), zapisStan = s:GetAttribute("ZapisStan"), '
                             'magazyn = s:GetAttribute("ZapisMagazyn"), gracz = gracz:GetAttribute("StanGraczaZapis"), '
                             'wczytany = gracz:GetAttribute("StanGraczaWczytany"), przymiarka = gracz:GetAttribute("PrzymiarkaAdmina"), '
                             'stroj = gracz:GetAttribute("StrojProba_wojownik") or false, kuznia = gracz:GetAttribute("StrojKuzni_wojownik") or false, '
                             'zloto = gracz:GetAttribute("Gold"), poziom = gracz:GetAttribute("Level"), klasa = gracz:GetAttribute("Class"), '
                             'rasa = gracz:GetAttribute("Race"), nowych = s:GetAttribute("LicznikNowychGier"), '
                             'przywrocen = s:GetAttribute("LicznikPrzywrocen") })'),
    "klasa": ('local RS = game:GetService("ReplicatedStorage") RS:WaitForChild("ChooseClass"):FireServer("Warrior") '
              'task.wait(0.7) RS:WaitForChild("ChooseRace"):FireServer("Human") return "ok"'),
    "klient": H + PA + ('local g = game:GetService("Players").LocalPlayer:FindFirstChild("PlayerGui") '
                        'local gui = g and g:FindFirstChild("PanelAdmina") '
                        'return H:JSONEncode({ gotowy = pa:GetAttribute("KlientPaneluGotowy"), '
                        'przycisk = gui ~= nil and gui:FindFirstChild("Otworz") ~= nil })'),
    "pytaj": H + ZD + 'task.wait(0.25) return H:JSONEncode(z:InvokeServer("%s", %s))',
    "hak": H + HK + 'return H:JSONEncode(hk:Invoke("%s", %s))',
    # kot gracza w świecie (lokalny model klienta KotRasySwiatClient)
    "kot": H + ('local p = game:GetService("Players").LocalPlayer local f = workspace:FindFirstChild("KotyRasSwiatLokalne") '
                'local m = f and f:FindFirstChild(p.Name) if not m then return H:JSONEncode({ brak = true }) end '
                'local czesci, stroj = 0, 0 for _, d in m:GetDescendants() do if d:IsA("BasePart") then czesci += 1 end end '
                'local s = m:FindFirstChild("StrojKota") if s then for _, d in s:GetDescendants() do if d:IsA("BasePart") then stroj += 1 end end end '
                'local b = m:FindFirstChild("Bron") '
                'return H:JSONEncode({ czesci = czesci, stroj = stroj, bron = b ~= nil, tarcza = m:FindFirstChild("Tarcza") ~= nil })'),
    "przyznaj": H + GR + ('local w = workspace.StanGracza.Sygnaly.SterowanieSerwera:Invoke("przyznaj", gracz, { zloto = %d, doswiadczenie = %d }) '
                          'return H:JSONEncode({ ok = type(w) == "table" and w.ok == true })'),
    "gracze": 'return tostring(#game:GetService("Players"):GetPlayers())',
}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def sprawdz_kod():
    import luau_mini as LM
    kody = {n: re.sub(r"%[sd]", "0", k) for n, k in KOD.items()}
    kody["rekord"] = REKORD % (MAGAZYN_PROBY, UID_EDIT, "false", G["klucz"], G["kopie"]["klucz"])
    bledy = []
    for nazwa, kod in kody.items():
        try:
            LM.Parser(kod, nazwa, LM.Interpreter()).program()
        except LM.BladSkladni as e:
            bledy.append("%s: %s" % (nazwa, e))
    print("sprawdz: %d kawałków Luau, %s" % (len(kody), "OK" if not bledy else "BŁĘDY:\n  " + "\n  ".join(bledy)))
    return 0 if not bledy else 1


def main():
    argv = sys.argv[1:]
    if "--sprawdz" in argv:
        return sprawdz_kod()
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    wyj = os.path.abspath(argv[0])
    try:
        w_repo = os.path.commonpath([os.path.normcase(wyj), os.path.normcase(REPO)]) == os.path.normcase(REPO)
    except ValueError:
        w_repo = False
    if w_repo:
        sys.exit("Folder wyników leży w repozytorium — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402

    WYNIKI, LISTA = {}, []

    def zapisz(k, v):
        WYNIKI[k] = v
        with open(os.path.join(wyj, "wyniki.json"), "w", encoding="utf-8") as f:
            json.dump(WYNIKI, f, ensure_ascii=False, indent=1)

    def punkt(kod, ok, opis):
        LISTA.append((kod, "OK" if ok is True else ("BŁĄD" if ok is False else "?"), opis))
        log("%s %s — %s" % (kod, LISTA[-1][1], opis))
        with open(os.path.join(wyj, "lista.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join("%s %-4s %s" % x for x in LISTA) + "\n")

    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, studio)

        def call(n, a=None, timeout=None):
            d = dict(a or {})
            d["studio_id"] = sid
            return s.call(n, d, timeout=timeout)

        def luau(kod, dm, proby=2):
            for i in range(proby):
                try:
                    r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
                    if r["is_error"]:
                        raise StudioError(r["text"][:800])
                    return r["text"].strip()
                except Exception as e:  # noqa: BLE001
                    if i == proby - 1:
                        raise
                    log("luau: ponawiam po błędzie:", str(e)[:200])
                    time.sleep(3)

        def js(kod, dm="Server"):
            w = json.loads(luau(kod, dm))
            return {} if w == [] else w

        def pytaj(akcja, arg="nil"):
            return js(KOD["pytaj"] % (akcja, arg), "Client")

        def hak(polecenie, arg="nil"):
            return js(KOD["hak"] % (polecenie, arg), "Client")

        def tryb():
            return call("get_studio_state")["text"]

        def czekaj_na(warunek, limit, co=0.5):
            t0 = time.time()
            while time.time() - t0 < limit:
                try:
                    w = warunek()
                except Exception:  # noqa: BLE001
                    w = None
                if w:
                    return w
                time.sleep(co)
            return None

        def rekord(dm="Edit", kasuj=False):
            return js(REKORD % (MAGAZYN_PROBY, UID_EDIT if dm == "Edit" else UID_PLAY, "true" if kasuj else "false",
                                G["klucz"], G["kopie"]["klucz"]), dm)

        if "Current Studio Mode: Edit" not in tryb():
            sys.exit("Studio nie jest w trybie Edit — ta próba sama włącza Play")
        edit = js(KOD["edit"], "Edit")
        zapisz("edit", edit)
        log("Edit:", edit)
        if not (edit.get("panel") and edit.get("sygnal")):
            sys.exit("STOP: brak Workspace/PanelAdmina albo StanGracza/Sygnaly/ZapisAdmina — zbuduj.py")
        rp = rekord(kasuj=True)
        zapisz("rekord_przed", rp)
        if rp.get("bladUsuwania"):   # np. „Access forbidden” w Studio: próba jedzie dalej na zapisie z poprzedniego przebiegu
            log("UWAGA: próbny zapis nie został usunięty:", rp["bladUsuwania"][:120])
        if luau(ZP.kod_magazynu(), "Edit") != "OK":
            sys.exit("STOP: nie ustawiłem magazynu próby")
        luau(KOD["bez_przeniesienia"] % "true", "Edit")
        try:
            log("Play:", call("start_stop_play", {"is_start": True})["text"][:60])
            czekaj_na(lambda: "Client" in tryb() and luau(KOD["gotowy_klient"], "Client") == "true", 90, 1.0)
            sw = czekaj_na(lambda: (lambda w: w if w.get("wczytany") is True and w.get("panel") else None)(
                js(KOD["serwer"])), 90, 0.5) or {}
            zapisz("P01", sw)
            punkt("P01", sw.get("panel") is True and sw.get("magazyn") == MAGAZYN_PROBY and sw.get("gracz") == "aktywny",
                  "serwer panelu %r, magazyn %r, zapis gracza %r" % (sw.get("panel"), sw.get("magazyn"), sw.get("gracz")))
            luau(KOD["klasa"], "Client")
            czekaj_na(lambda: js(KOD["serwer"]).get("rasa") == "Human", 15, 0.5)
            kl = czekaj_na(lambda: (lambda w: w if w.get("gotowy") and w.get("przycisk") else None)(js(KOD["klient"], "Client")),
                           30, 0.5) or {}
            st = pytaj("stan")
            # 23.12.2026: katalog z Górami ma ponad 100 tys. znaków — narzędzie Studio ucina tak długi wynik, więc sam skrót pól
            kat = {"przedmioty": [dict(zip(("id", "slot", "rzadkosc", "zrodlo", "ikona"), w.split("|"))) for w in luau(
                ZD + 'local w for _ = 1, 5 do w = z:InvokeServer("katalog") if w.przedmioty then break end task.wait(0.3) end '   # LimitZapytanS
                'local t = {} for _, p in w.przedmioty or {} do table.insert(t, '
                'table.concat({ p.id, p.slot, p.rzadkosc or "", p.zrodlo or "", if p.ikona then "1" else "" }, "|")) end '
                'return table.concat(t, "\\n")', "Client").splitlines() if w.count("|") == 4]}
            n = len(kat.get("przedmioty") or [])
            sloty = {}
            for p in kat.get("przedmioty") or []:
                sloty[p["slot"]] = sloty.get(p["slot"], 0) + 1
            zapisz("P02", {"klient": kl, "stan": st, "katalog": n, "sloty": sloty,
                           "bez_ikony": [p["id"] for p in kat.get("przedmioty") or [] if not p.get("ikona")]})
            punkt("P02", bool(kl.get("przycisk")) and st.get("ok") is True and n > 100,
                  "przycisk %r, stan %r, katalog %d (sloty %s)" % (kl.get("przycisk"), st.get("ok"), n, sloty))
            o = hak("otworz", '"Przymierzalnia"')
            f1 = hak("filtr", '{ slot = "Weapon" }')
            f2 = hak("filtr", '{ slot = "", kraina = "bagno" }')
            f3 = hak("filtr", '{ kraina = "" }')
            zapisz("P03", {"otworz": o, "bronie": f1, "bagno": f2, "wszystko": f3})
            punkt("P03", o.get("widoczne") == n and 0 < f1.get("widoczne", 0) < n and 0 < f2.get("widoczne", 0) < n
                  and f3.get("widoczne") == n,
                  "kafelków %r; broń %r, Bagno %r, znów wszystko %r" % (o.get("widoczne"), f1.get("widoczne"),
                                                                       f2.get("widoczne"), f3.get("widoczne")))
            # przymiarka: broń, tarcza, hełm i klata gładkie (z katalogu — pierwsze Unique / legendarne)
            po = {p["id"]: p for p in kat.get("przedmioty") or []}

            def pierwszy(slot, zrodlo=None):
                for r in ("unique", "legendarny", "epicki", "zwykly"):
                    for p in kat.get("przedmioty") or []:
                        if p["slot"] == slot and p["rzadkosc"] == r and (zrodlo is None or p["zrodlo"] == zrodlo):
                            return p["id"]
                return None
            wybor = [pierwszy("Weapon"), pierwszy("OffHand"), pierwszy("Helmet", "zbroja"), pierwszy("Chest", "zbroja")]
            przed_kot = czekaj_na(lambda: (lambda w: w if not w.get("brak") else None)(js(KOD["kot"], "Client")), 20, 0.5) or {}
            przed_sw = js(KOD["serwer"])
            for id_ in wybor:
                if id_:
                    hak("kliknij", '"%s"' % id_)
            drugi = pierwszy("Weapon", "bron")
            bron2 = [p["id"] for p in kat.get("przedmioty") or [] if p["slot"] == "Weapon" and p["id"] != wybor[0]][:1]
            if bron2:
                k2 = hak("kliknij", '"%s"' % bron2[0])
            else:
                k2 = {}
            time.sleep(1.0)
            po_kot = js(KOD["kot"], "Client")
            po_sw = js(KOD["serwer"])
            lista = (po_sw.get("przymiarka") or "").split(",")
            zapisz("P04", {"wybor": wybor, "drugi": drugi, "bron2": bron2, "przed_kot": przed_kot, "po_kot": po_kot,
                           "przed": przed_sw, "po": po_sw, "kliknij2": k2})
            jeden_na_slot = len(lista) == len(set(po[i]["slot"] for i in lista if i in po)) and (not bron2 or bron2[0] in lista)
            punkt("P04", po_kot.get("bron") is True and po_kot.get("tarcza") is True 
                  # kot bez stroju: brył ma przybyć; w stroju z poprzedniego przebiegu wystarczy, że przymiarka go zmieniła
                  and (po_kot.get("stroj", 0) > przed_kot.get("stroj", 0) or (przed_kot.get("stroj", 0) > 5 and po_kot.get("stroj") != przed_kot.get("stroj")))
                  and jeden_na_slot and po_sw.get("stroj") == przed_sw.get("stroj") and po_sw.get("kuznia") == przed_sw.get("kuznia"),
                  "na kocie: broń %r, tarcza %r, bryły stroju %r → %r; atrybut %r; jeden na slot %r; ekwipunek bez zmian %r"
                  % (po_kot.get("bron"), po_kot.get("tarcza"), przed_kot.get("stroj"), po_kot.get("stroj"), po_sw.get("przymiarka"),
                     jeden_na_slot, po_sw.get("stroj") == przed_sw.get("stroj")))
            z1 = pytaj("zdejmij")
            time.sleep(1.0)
            k_z = js(KOD["kot"], "Client")
            s_z = js(KOD["serwer"])
            punkt("P05", z1.get("ok") is True and s_z.get("przymiarka") == "" and not k_z.get("bron") and not k_z.get("tarcza")
                  and k_z.get("stroj") == 0,
                  "atrybut %r, broń %r, tarcza %r, bryły stroju %r" % (s_z.get("przymiarka"), k_z.get("bron"), k_z.get("tarcza"),
                                                                     k_z.get("stroj")))
            w1 = pytaj("wroc")
            time.sleep(1.0)
            k_w = js(KOD["kot"], "Client")
            s_w = js(KOD["serwer"])
            zapisz("P05_P06", {"zdejmij": [z1, k_z, s_z], "wroc": [w1, k_w, s_w]})
            punkt("P06", w1.get("ok") is True and s_w.get("przymiarka") is None and k_w.get("stroj") == przed_kot.get("stroj"),
                  "atrybut %r, bryły stroju %r (przed przymiarką %r), broń w modelu %r"
                  % (s_w.get("przymiarka"), k_w.get("stroj"), przed_kot.get("stroj"), k_w.get("bron")))
            # odmowy
            o1 = pytaj("przymierz", '"nie_ma_takiego"')
            o2 = pytaj("przymierz", '"zły id"')
            o3 = pytaj("kasuj_wszystko")
            o4 = pytaj("nowa_gra", '"nie"')
            # 7.12.2026: dwa zapytania wysłane w tej samej klatce (task.spawn) — kolejne wywołania czekały na odpowiedź
            # pierwszego, a obieg zapytania w Studio bywa dłuższy niż limit 0,15 s (6.12: oba przeszły; Dziennik zmian 6.12
            # „progi czasu … (panel admina …)”); reguła serwera ta sama: jedno przechodzi, drugie „za_szybko”
            # 11.12.2026 (regresja): oba dostały „za_szybko” — limit liczy się też od odmowy tuż wyżej (o4), więc przerwa
            time.sleep(0.6)
            szybko = js(H + ZD + 'local a local b task.spawn(function() a = z:InvokeServer("stan") end) '
                        'b = z:InvokeServer("stan") local t0 = os.clock() while a == nil and os.clock() - t0 < 5 do task.wait() end '
                        'local function w(r) if type(r) ~= "table" then return tostring(r) end return r.ok and "ok" or tostring(r.powod) end '
                        'return H:JSONEncode({ a = w(a), b = w(b) })', "Client")
            dwa = sorted([str(szybko.get("a")), str(szybko.get("b"))])
            zapisz("P07", {"nieznany": o1, "zly": o2, "akcja": o3, "bez_tak": o4, "szybko": szybko})
            punkt("P07", o1.get("powod") == "nieznany_przedmiot" and o2.get("powod") == "zly_przedmiot"
                  and o3.get("powod") == "zle_zapytanie" and o4.get("powod") == "potwierdzenie" and dwa == ["ok", "za_szybko"],
                  "nieznany %r, zły %r, akcja %r, bez TAK %r, dwa naraz %r" % (o1.get("powod"), o2.get("powod"), o3.get("powod"),
                                                                              o4.get("powod"), dwa))
            # 23.12.2026: skrót testera — kopia, poziom, Rybki, strażnicy, komplet Epic Pustyni założony, PEAKS w teleporcie
            TESTER = H + """local g = game.Players:GetPlayers()[1] local kz = workspace.Kuznia.Sygnaly.SterowanieSerwera:Invoke("stan", g)
                local sl, krainy, n = {}, {}, 0 local d = kz and kz.dane
                if d then for slot, uid in d.zalozone do for _, e in d.egzemplarze do if e.uid == uid then
                    n += 1 sl[slot] = e.id .. "/" .. e.rzadkosc krainy[e.kraina] = true end end end end
                local kr = {} for k in krainy do table.insert(kr, k) end
                return H:JSONEncode({ poziom = g:GetAttribute("Level"), zloto = g:GetAttribute("Gold"),
                    pustynia = g:GetAttribute("PokonalStraznikaPustyni") == true, gory = g:GetAttribute("PokonalStraznikaGor") == true,
                    zalozone = n, sloty = sl, krainy = kr, egzemplarzy = d and #d.egzemplarze or 0, zapis = g:GetAttribute("StanGraczaZapis") })"""
            time.sleep(3.2)   # limit zmian zapisu (LimitZapisuS) liczy się od „nowej gry” bez TAK z P07
            t0_ = js(TESTER)
            t1_ = pytaj("tester_gor")
            time.sleep(1.5)
            t2_ = js(TESTER)
            hak("otworz", '"Zapis"')
            time.sleep(3.2)
            t3_ = pytaj("tester_gor")   # drugi raz: nic się nie dubluje
            time.sleep(1.0)
            t4_ = js(TESTER)
            try:
                with open(os.path.join(wyj, "P12_panel.jpg"), "wb") as f:
                    f.write(call("screen_capture", {"capture_id": "panel_tester"}, timeout=60)["images"][0])
            except Exception as e:  # noqa: BLE001
                log("zrzut panelu:", str(e)[:120])
            zapisz("P12", {"przed": t0_, "wynik": t1_, "po": t2_, "drugi": t3_, "po_drugim": t4_})
            punkt("P12", t1_.get("ok") is True and t2_.get("zalozone", 0) >= 6
                  # próbny zapis z poprzedniego przebiegu ma już komplet: wtedy skrót nie dokłada nic (+0)
                  and (t1_.get("sprzet", 0) >= 6 or (t0_.get("zalozone", 0) >= 6 and t0_.get("krainy") == ["pustynia"])) and t2_.get("poziom") == 65 and t2_.get("pustynia") is True
                  and t2_.get("gory") is False and t2_.get("zloto", 0) >= 250000 and t2_.get("krainy") == ["pustynia"]
                  and t2_.get("zapis") == "aktywny" and t3_.get("ok") is True and t3_.get("sprzet") == 0
                  and t4_.get("egzemplarzy") == t2_.get("egzemplarzy"),
                  "poziom %r → %r, Rybki %r, sprzęt +%r (założone %r z %r), strażnik Pustyni %r, drugi raz +%r, zapis %r"
                  % (t0_.get("poziom"), t2_.get("poziom"), t2_.get("zloto"), t1_.get("sprzet"), t2_.get("zalozone"), t2_.get("krainy"),
                     t2_.get("pustynia"), t3_.get("sprzet"), t2_.get("zapis")))
            # P13: zaraz po skrócie gracz wchodzi w Góry teleportem i nic go nie cofa (brama Pustyni i Góry czytają zapis)
            GDZIE = H + """local g = game.Players:GetPlayers()[1] local k = workspace.GoryPasGra
                local r = g.Character and g.Character:FindFirstChild("HumanoidRootPart")
                return H:JSONEncode({ x = r and r.Position.X, z = r and r.Position.Z, cofniec = k:GetAttribute("LicznikCofniec") or 0,
                    cofniecPustyni = workspace.PustyniaPasGra:GetAttribute("LicznikCofniec") or 0 })"""
            g0 = js(GDZIE)
            wej = js(H + """local g = game.Players:GetPlayers()[1]
                return H:JSONEncode(workspace.GoryPasGra.Sygnaly.PrzeniesDoGor:Invoke(g, { punkt = "przybycie" }) or {})""")
            time.sleep(8.0)
            g1 = js(GDZIE)
            zapisz("P13", {"przed": g0, "wejscie": wej, "po": g1})
            punkt("P13", wej.get("ok") is True and (g1.get("x") or 0) > 2776 and g1.get("cofniec") == g0.get("cofniec")
                  and g1.get("cofniecPustyni") == g0.get("cofniecPustyni"),
                  "wejście w Góry po skrócie: %r, po 8 s x %.0f, cofnięć Gór %r→%r, Pustyni %r→%r"
                  % (wej.get("ok"), g1.get("x") or 0, g0.get("cofniec"), g1.get("cofniec"), g0.get("cofniecPustyni"), g1.get("cofniecPustyni")))
            time.sleep(3.2)
            # zapis: gra (Złoto), nowa gra z TAK (kopie: dwie ze skrótu testera i ta)
            js(KOD["przyznaj"] % (777, 60))
            time.sleep(1.0)
            sw8 = js(KOD["serwer"])
            time.sleep(3.2)
            z0 = pytaj("zapis")
            time.sleep(3.2)
            ng = pytaj("nowa_gra", '"tak"')
            time.sleep(1.0)
            r8 = rekord("Server")
            s8 = js(KOD["serwer"])
            hz = hak("otworz", '"Zapis"')
            time.sleep(1.5)
            okno_zapisu = hak("stan")
            zapisz("P08", {"przed": sw8, "zapis": z0, "nowa_gra": ng, "rekord": r8, "po": s8, "okno": okno_zapisu, "hak": hz})
            rg, rk = r8.get(G["klucz"], {}), r8.get(G["kopie"]["klucz"], {})
            punkt("P08", ng.get("ok") is True and ng.get("przeniesienie") == "bez_przeniesienia" and isinstance(rg, dict)
                  and rg.get("profil") is False and rg.get("sesja") is False and isinstance(rk, dict) and rk.get("kopie") == min(3, G["kopie"]["maks"])
                  and rk.get("zlotoKopii") == sw8.get("zloto") and s8.get("gracz") == "po_resecie",
                  "nowa gra %r (%r); rekord: profil %r, sesja %r; kopii %r, Złoto w kopii %r (w grze było %r); zapis gracza %r"
                  % (ng.get("ok"), ng.get("przeniesienie") or ng.get("powod"), rg.get("profil") if isinstance(rg, dict) else rg,
                     rg.get("sesja") if isinstance(rg, dict) else None, rk.get("kopie") if isinstance(rk, dict) else rk,
                     rk.get("zlotoKopii") if isinstance(rk, dict) else None, sw8.get("zloto"), s8.get("gracz")))
            # przywrócenie z wyjściem gracza (Studio: Kick z komunikatem)
            luau(PA + 'pa:SetAttribute("BezPrzeniesienia", false) return "OK"', "Server")
            time.sleep(3.2)
            pw = pytaj("przywroc")
            r9 = rekord("Server")
            odp9 = []          # odpowiedzi serwera po wyrzuceniu gracza (także błędy narzędzia), żeby było widać, co się stało

            def pusto():
                try:
                    odp9.append(luau(KOD["gracze"], "Server"))
                except Exception as e:  # noqa: BLE001
                    odp9.append("błąd: " + str(e)[:80])
                return odp9[-1] == "0"
            wyszedl = czekaj_na(pusto, 20, 0.5)
            log("P09 gracze na serwerze:", odp9[:3], "…", odp9[-3:], "(%d odczytów)" % len(odp9))
            zapisz("P09", {"przywroc": pw, "rekord": r9, "wyszedl": bool(wyszedl), "odpowiedzi": odp9[-6:]})
            rg9 = r9.get(G["klucz"], {})
            punkt("P09", pw.get("ok") is True and pw.get("przeniesienie") == "wyjscie" and isinstance(rg9, dict)
                  and isinstance(rg9.get("profil"), dict) and rg9["profil"].get("zloto") == sw8.get("zloto") and bool(wyszedl),
                  "przywróć %r (%r); rekord: Złoto %r; gracz wyszedł z serwera %r"
                  % (pw.get("ok"), pw.get("przeniesienie") or pw.get("powod"),
                     rg9.get("profil", {}).get("zloto") if isinstance(rg9, dict) and isinstance(rg9.get("profil"), dict) else rg9,
                     bool(wyszedl)))
            konsola = call("get_console_output")["text"]
            zle = [w for w in konsola.splitlines() if re.search(r"PanelAdmina|StanGracza\].*(błąd|Błąd|nie powiod)|KotRasySwiat", w)
                   and re.search(r"error|Error|błąd|Błąd|nie powiod|warn", w, re.I)]
            zapisz("P11", {"zle": zle[:40], "panel": [w for w in konsola.splitlines() if "PanelAdmina" in w][:20]})
            punkt("P11", not zle, "wierszy z błędem: %d" % len(zle))
        finally:
            if "Current Studio Mode: Edit" not in tryb():
                log("Stop:", call("start_stop_play", {"is_start": False})["text"][:60])
                czekaj_na(lambda: "Current Studio Mode: Edit" in tryb(), 60, 1.0)
                time.sleep(2.0)
            luau(PA + 'pa:SetAttribute("BezPrzeniesienia", nil) return "OK"', "Edit")
        r10 = czekaj_na(lambda: (lambda w: w if isinstance(w.get(G["klucz"]), dict) and not w[G["klucz"]].get("sesja") else None)(
            rekord()), 40, 5) or rekord()
        rg10 = r10.get(G["klucz"], {})
        punkt("P10", isinstance(rg10, dict) and isinstance(rg10.get("profil"), dict) and rg10["profil"].get("zloto") == sw8.get("zloto")
              and not rg10.get("sesja"),
              "po Stop rekord: %r" % (rg10,))
        zapisz("P10", {"rekord": r10, "sprzatanie": rekord(kasuj=True), "po": rekord()})
    print("\n".join("%s %-4s %s" % x for x in LISTA))
    return 0 if all(x[1] == "OK" for x in LISTA) else 1


if __name__ == "__main__":
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    sys.exit(main())
