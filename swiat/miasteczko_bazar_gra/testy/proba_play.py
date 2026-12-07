# -*- coding: utf-8 -*-
"""Próba „miasteczka-bazaru w grze” w Roblox Studio (tryb Play). Pierwsze przebiegi 17.11.2026 w nocy (wyniki w
../wyniki/, opis w README pakietu); poprawki po nich opisuje README („Poprawki po próbach w grze”, punkt 5).
Uzupełnienie: testy/proba_dodatkowa.py (kamera odwrócona, dymki 13 miejsc, Kamień Powrotu, koszt, zrzuty do README).

    python -B swiat/miasteczko_bazar_gra/testy/proba_play.py <folder wyjściowy poza repo> [--studio <studio_id>]
           [--bez-zrzutow] [--bez-biegu]

Warunki: Studio w trybie Edit, otwarte miejsce gry (placeId sprawdza cel_studio), zbudowane Workspace/MiasteczkoBazar
(swiat/miasteczko_bazar, tools/studio_buduj.py) i Workspace/MiasteczkoBazarGra (python -B swiat/miasteczko_bazar_gra/
zbuduj.py); najlepiej też TeleportChmury, LasPas + LasPasGra (portal, Las) i start gry przeniesiony na start bazaru
(tools/studio/start_w_miasteczku.py — B09). Skrypt sam włącza i wyłącza
Play, w trybie Play zmienia tylko atrybuty WŁASNEGO kontenera (DymkiWylaczone, BezDymku, Proba*) i stan graczy
haczykami pakietu; niczego nie zapisuje w miejscu i niczego nie publikuje. Wyniki: <wyj>/wyniki.json, lista kontrolna
na ekranie i w <wyj>/lista.txt, zrzuty <wyj>/<nazwa>.jpg (tylko zrzuty, bez filmów).

LISTA KONTROLNA (każdy punkt kończy się OK / BŁĄD / ? w liście):
  B01 gotowość: SerwerBazaruGotowy, ZgodnoscLogikiBazaru „OK n/n”, Podpowiedzi = 11 (26.11.2026: bez przejść stare ↔
      nowe miasteczko), KlientBazaruGotowy, atrybuty Las / Chmury (jest / brak — zapisane)
  B02 start bazaru: haczyk „przenies bazar” → postać ≤ 1,5 st od PunktStartuBazaru, patrzy na +X; podpowiedzi E
      włączone
  B03 czasy biegu: ze startu do każdego punktu E (character_navigation, pomiar w grze od ruszenia do 2,5 st od
      stoiska) — porównanie z planem siatki (czasy_biegu.plan) i celami: sklepy ≤ 5 s, portal ≤ 6 s
  B04 E przy każdym sprzedawcy i bramie (prawdziwe E z klawiatury, postać na stoisku twarzą do podpowiedzi):
      serwer OstatnieE = <gracz>:<id>:<akcja>, klient: OknoMiejsca z właściwym id (słuchacz próby), sygnał HUD tam,
      gdzie przypisany (karczma → Quests, sklepy → Shop, zagroda → Pets), dymek „… w budowie”, gdy nic się nie otworzyło;
      zbrojownia (19.11.2026): gdy stoi Workspace/SklepProba — okno sklepu SklepProbaOkno i tylko ono (makieta „Shop”
      schowana), bez dymku; bez SklepProba, ale z oknem zgłoszonym atrybutem OknoMiejsca.zbrojownia (ShopClient
      w miejscu gry) — bez dymku i okno „Shop” na ekranie; bez żadnego okna — dymek. Od 26.11.2026: gdy w PlayerGui
      stoi okno sklepu Pawła („Shop” z towarem z serwera sklepu, 44f6579) — tylko ono, okno próbne się nie otwiera
  B05 istniejące okna: które okna otworzyły się od razu (historia klienta „otwarto”) — dziś oczekiwane: żadne okno
      Pawła (Shop / Pets / Quests jeszcze nie istnieją), portal → TeleportChmury Trwa = true
  B06 kamera we wnętrzach: na stoisku karczmy, mistrza gier, maga i zbrojmistrza (30.11.2026: bez trenera), kamera ustawiona za plecami
      — odległość kamery od głowy (domyślnie ok. 12,5; < 6 = kamera ściśnięta) i czy promień kamera → głowa trafia
      w część (obrócona kamera: testy/proba_dodatkowa.py, D01)
  B07 portal → chmury → Las i powrót: E przy portalu → TeleportChmury (Trwa), wybór „las” haczykiem klienta →
      postać w Lesie; potem Otworz → „miasteczko” → postać na starcie bazaru (≤ 3 st; od 26.11.2026 krainy.json nie zna
      starego miasteczka)
  B08 Brama Leśna → Las: E na stoisku Bramy Leśnej → postać w Lesie (X ≥ 1066) w ≤ 6 s; bez LasPasGra — dymek
      „Las jeszcze niegotowy”; drugie E zaraz po przejściu → dymek „Chwila…” (blokada czasu)
  B09 start gry w bazarze (26.11.2026, zamiast dawnych przejść stare ↔ nowe miasteczko): pierwsza pozycja postaci po
      wejściu do gry ≤ 4 st (w poziomie) od startu bazaru; w Punkty nie ma „E stare_miasteczko” ani „E nowe_miasteczko”;
      w Workspace nie ma starego startu (DemoLesnaBaza) ani starego miasteczka (KrzyweMiasteczko)
  B10 tablica: SurfaceGui pokazuje gracza („1. <nazwa> — Lv … · Power …”, od 28.11.2026 po angielsku), wiersze = liczba graczy
  B11 działka i lochy: E przy Bramie Twierdzy → dymek działki z danych; E przy wrotach → dymek lochów z danych; haczyk
      „lochy true” → BazarLochyOtwarte = true i kłódka niewidoczna TYLKO u klienta (LocalTransparencyModifier = 1,
      na serwerze bez zmian), E → OknoMiejsca("lochy"); „lochy false” przywraca
  B12 niewidzialne ściany: przy każdym z 4 brzegów pola gry marsz 30 st na zewnątrz (Humanoid:MoveTo) i skoki —
      postać zostaje w polu gry (± 1,5 st) i nie spada (y > −5); od 1.12.2026 (D-212, bariery przy murach) także
      7 marszów ze skokami w stronę murów (wschodni z przejścia za Bramą Leśną, południowy ze skrzynek przy straganach
      i z zaułka za wrotami lochów, za domem placyku, północne obok portalu) — postać nie wchodzi na koronę ani za mur
      (najdalszy punkt ≤ linia muru + 0,6 st)
  B13 dymek wyłączany atrybutem: DymkiWylaczone = true → E przy zbrojowni bez dymku; BezDymku = "zbrojownia" — też;
      po usunięciu atrybutów dymek wraca. Gdy zbrojownia ma zgłoszone okno (sklep albo ShopClient — dymku tam nigdy nie
      ma), ten sam test idzie przy pierwszym miejscu, które w B04 pokazało dymek (26.11.2026: mistrz gier ma okno Pawła
      MistrzGier3D, więc dziś karczma)
  B14 czas klatki: RenderStepped 8 s na starcie, w karczmie, przy zagrodzie i przy Bramie Leśnej (średnio, p95)
  B15 konsola: bez błędów z [MiasteczkoBazarGra] i bez „error” ze skryptów pakietu
  (ręcznie, poza skryptem: telefon w emulatorze Studio — przycisk E i czytelność dymków; dwóch graczy (Test →
   Clients and Servers, 2) — dymki i lochy tylko u tego, kto nacisnął E, tablica z dwoma wierszami)

ZRZUTY (w <wyj>, 8 sztuk): 01_start_bazar, 02_podpowiedz_zbrojownia, 03_dymek_zbrojmistrz, 04_karczma_kamera,
  05_tablica_ranking, 06_chmury_makieta, 07_las_po_bramie, 08_start_gry.
"""
import io
import json
import math
import os
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))

KP = 'local k = workspace:FindFirstChild("MiasteczkoBazarGra") local H = game:GetService("HttpService") '
# zamiana Vector3 / nieskończoności / instancji na liczby i napisy, żeby JSONEncode nie zawiódł
J = ('local function J(v) local t = typeof(v) if t == "Vector3" then return { v.X, v.Y, v.Z } '
     'elseif t == "table" then local o = {} if #v > 0 then for i, b in ipairs(v) do o[i] = J(b) end '
     'else for a, b in v do o[tostring(a)] = J(b) end end return o '
     'elseif t == "number" and (v ~= v or v == math.huge or v == -math.huge) then return tostring(v) '
     'elseif t == "Instance" then return v:GetFullName() end return v end ')
HRP = 'local hrp = game:GetService("Players"):GetPlayers()[1].Character.HumanoidRootPart '
WYNIKI = {}
LISTA = []


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def odl_xz(a, b):
    return math.hypot(a[0] - b[0], a[2] - b[2])


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    wyj = os.path.abspath(argv[0])
    if os.path.commonpath([wyj, REPO]) == REPO:
        sys.exit("Folder wyjściowy ma być poza repozytorium (zrzuty nie trafiają do git): %s" % wyj)
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    bez_zrzutow = "--bez-zrzutow" in argv
    bez_biegu = "--bez-biegu" in argv
    os.makedirs(wyj, exist_ok=True)

    # offline: dane pakietu i plan czasów biegu (bez Studio)
    sys.path.insert(0, PAKIET)
    import dane as DANE  # noqa: E402
    import czasy_biegu  # noqa: E402
    _, _, D = DANE.dane_z_przypadkami()
    M = D["miejsca"]
    plan = czasy_biegu.plan(D) or {}

    for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox"),
               os.path.join(REPO, "swiat", "test_walki2", "testy")):
        sys.path.insert(0, _s)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    try:
        from czuwanie import nie_usypiaj  # noqa: E402
    except ImportError:
        def nie_usypiaj():
            return False
    try:
        from PIL import Image  # noqa: E402
    except ImportError:
        Image = None

    def zapisz(klucz, wartosc):
        WYNIKI[klucz] = wartosc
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

        def luau(kod, dm, proby=3):
            for i in range(proby):
                try:
                    r = call("execute_luau", {"code": kod, "datamodel_type": dm}, timeout=120)
                    if r["is_error"]:
                        raise StudioError(r["text"][:800])
                    return r["text"].strip()
                except Exception as e:  # noqa: BLE001 — Studio czasem chwilę nie odpowiada
                    if i == proby - 1:
                        raise
                    log("luau: ponawiam po błędzie:", str(e)[:200])
                    time.sleep(8)

        def js(kod, dm):
            # pusta tabela Luau (np. { trwa = nil }) przychodzi z JSONEncode jako [] — to „nic”, czyli {} (1.12.2026: portal
            # bez gemu Strażnika Lasu, D-205, nie ustawia Trwa i próba padała na .get listy)
            w = json.loads(luau(KP + J + kod, dm))
            return {} if w == [] else w

        def stan_studio():
            return call("get_studio_state")["text"]

        def zrzut(nazwa):
            if bez_zrzutow:
                return
            nie_usypiaj()
            r = call("screen_capture", {"capture_id": "bazar_" + nazwa}, timeout=150)
            if r["is_error"] or not r.get("images"):
                log("zrzut %s: BŁĄD %s" % (nazwa, r["text"][:120]))
                return
            dane = r["images"][0]
            if Image is not None:
                im = Image.open(io.BytesIO(dane)).convert("RGB")
                if im.width > 1280:
                    im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
                im.save(os.path.join(wyj, nazwa + ".jpg"), "JPEG", quality=85)
            else:
                with open(os.path.join(wyj, nazwa + ".png"), "wb") as f:
                    f.write(dane)
            log("zrzut", nazwa)

        def atrybuty(nazwy, dm="Server"):
            w = js('local o = {} if not k then return H:JSONEncode({ brak = true }) end '
                   'for _, n in { %s } do o[n] = J(k:GetAttribute(n)) end return H:JSONEncode(o)'
                   % ", ".join('"%s"' % n for n in nazwy), dm)
            # pusta tabela Luau (żaden atrybut nie ustawiony) przychodzi z JSONEncode jako [] — to „nic”, nie lista
            return w if isinstance(w, dict) else {}

        def hak(polecenie, *argi, dm="Server"):
            nazwa = "SterowanieSerwera" if dm == "Server" else "SterowanieKlienta"
            a = ", ".join("nil" if x is None else json.dumps(x, ensure_ascii=False) for x in argi)
            return js('return H:JSONEncode(J(k.Sygnaly.%s:Invoke("%s"%s)))' % (nazwa, polecenie, (", " + a) if a else ""), dm)

        def klient():
            return hak("stan", dm="Client")

        def przestaw(p, patrz=None):
            """Postać na punkcie p (grunt + 3,2), twarzą do patrz (poziomo)."""
            x, y, z = p
            px, pz = (patrz[0], patrz[2]) if patrz else (x + 1, z)
            # stoisko = punkt E (ten sam X, Z): CFrame.lookAt na punkt w tym samym miejscu daje NaN i postać ginie pod
            # mapą (próba 17.11.2026)
            if math.hypot(px - x, pz - z) < 0.1:
                px, pz = x + 1, z
            luau(HRP + 'local p = Vector3.new(%f, %f, %f) hrp.Parent:PivotTo(CFrame.lookAt(p, Vector3.new(%f, p.Y, %f))) '
                       'hrp.AssemblyLinearVelocity = Vector3.zero return "ok"' % (x, y + 3.2, z, px, pz), "Server")

        def poz():
            return js(HRP + 'return H:JSONEncode(J(hrp.Position))', "Server")

        def nacisnij(klawisz):
            if klawisz == "E":
                kamera_za()
            call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": klawisz}]})

        def kamera_za():
            """Kamera gracza za plecami postaci. Podpowiedź E pokazuje się (i E działa) tylko, gdy jest na ekranie — po
            PivotTo kamera zostaje skierowana jak przy poprzednim punkcie (próba 17.11.2026: E przy zagrodzie nie działało,
            bo podpowiedź była za kamerą). Gracz, który podchodzi do sprzedawcy, ma ją przed sobą."""
            luau('local c = workspace.CurrentCamera local ch = game:GetService("Players").LocalPlayer.Character '
                 'if c.CameraType == Enum.CameraType.Custom and ch and ch:FindFirstChild("Head") then '
                 'c.CFrame = CFrame.lookAt(ch.Head.Position - ch.HumanoidRootPart.CFrame.LookVector * 12 + Vector3.new(0, 3.5, 0), ch.Head.Position) '
                 'end return "ok"', "Client")
            time.sleep(0.5)

        def czekaj_na(warunek, limit, co=0.5):
            t0 = time.time()
            while time.time() - t0 < limit:
                w = warunek()
                if w:
                    return w
                time.sleep(co)
            return None

        def e_w(mid, czekaj=1.2):
            """Postać na stoisku miejsca twarzą do podpowiedzi, prawdziwe E; → (OstatnieE serwera, ostatni wpis klienta)."""
            m = M[mid]
            przestaw(m["stoisko"], m["punkt"])
            time.sleep(0.9)
            hak("zeruj")
            nacisnij("E")
            time.sleep(czekaj)
            a = atrybuty(["OstatnieE"])
            if (":%s:" % mid) not in str(a.get("OstatnieE")):
                # podpowiedź pokazuje się chwilę po przeniesieniu postaci — drugie E (liczone w wynikach)
                WYNIKI.setdefault("ponowione_E", []).append(mid)
                nacisnij("E")
                time.sleep(czekaj)
                a = atrybuty(["OstatnieE"])
            kl = klient()
            hist = kl.get("historia") or []
            return a.get("OstatnieE"), (hist[-1] if hist else {}), kl

        def ekran_zbrojowni():
            """Okna u klienta po E zbrojowni: okno sklepu zbrojmistrza (swiat/sklep_proba), makieta „Shop” (ShopClient)
            i czy zbrojownia ma okno zgłoszone atrybutem zdarzenia OknoMiejsca (wtedy bazar nie pokazuje dymku)."""
            # shop_jest (26.11.2026): okno sklepu Pawła („Shop”, ShopClient z towarem z serwera sklepu, commit 44f6579)
            # stoi w PlayerGui — od tej pory to ono jest oknem zbrojowni, a okno próbne sklepu nie otwiera się na E
            return js('local pg = game:GetService("Players").LocalPlayer.PlayerGui local s = pg:FindFirstChild("Shop") '
                      'local o = pg:FindFirstChild("SklepProbaOkno") local e = game:GetService("ReplicatedStorage"):FindFirstChild("OknoMiejsca") '
                      'return H:JSONEncode({ sklep = o ~= nil and o.Enabled, shop = s ~= nil and s:IsA("ScreenGui") and s.Enabled, '
                      'shop_jest = s ~= nil and s:IsA("ScreenGui"), '
                      'zgloszone = e ~= nil and e:GetAttribute("zbrojownia") == true })', "Client")

        def klatki(sekundy=8):
            return js('local RS = game:GetService("RunService") local t = {} local c = RS.RenderStepped:Connect(function(dt) '
                      'table.insert(t, dt) end) task.wait(%d) c:Disconnect() table.sort(t) local s = 0 for _, d in t do s += d end '
                      'return H:JSONEncode({ n = #t, sr_ms = s / math.max(1, #t) * 1000, p95_ms = (t[math.max(1, math.floor(#t * 0.95))] or 0) * 1000 })'
                      % sekundy, "Client")

        nie_usypiaj()
        if "Current Studio Mode: Edit" not in stan_studio():
            sys.exit("Studio nie jest w trybie Edit — ta próba sama włącza Play")
        edit = json.loads(luau('local H = game:GetService("HttpService") local k = workspace:FindFirstChild("MiasteczkoBazarGra") '
                               'return H:JSONEncode({ kontener = k ~= nil and k:GetAttribute("Wygenerowane") == true, '
                               'mapa = workspace:FindFirstChild("MiasteczkoBazar") ~= nil, '
                               'chmury = workspace:FindFirstChild("TeleportChmury") ~= nil, '
                               'sklep = workspace:FindFirstChild("SklepProba") ~= nil, '
                               'las = workspace:FindFirstChild("LasPasGra") ~= nil, '
                               'stary_start = workspace:FindFirstChild("DemoLesnaBaza") ~= nil, '
                               'stare_miasteczko = workspace:FindFirstChild("KrzyweMiasteczko") ~= nil })', "Edit"))
        zapisz("edit", edit)
        if not edit["kontener"] or not edit["mapa"]:
            sys.exit("Brak Workspace/MiasteczkoBazarGra albo Workspace/MiasteczkoBazar w trybie Edit: %s" % edit)

        log("Play:", call("start_stop_play", {"is_start": True})["text"][:60])
        try:
            czekaj_na(lambda: "Client" in stan_studio() and luau(
                'local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)', "Client") == "true",
                90, 1.0)
            # pierwsza pozycja postaci po wejściu = miejsce startu gry (B09) — zanim cokolwiek ją przestawi
            pierwsza = js(HRP + 'return H:JSONEncode(J(hrp.Position))', "Server")
            time.sleep(3)
            # ekran wyboru klasy (src/client/ClassSelectClient) trzyma kamerę i wyłącza podpowiedzi E — Enter jak gracz
            wybor = {}
            for _ in range(20):
                wybor = js('local p = game:GetService("Players").LocalPlayer local g = p.PlayerGui:FindFirstChild("ClassSelect") '
                           'local c = workspace.CurrentCamera return H:JSONEncode({ ekran = g ~= nil and g.Enabled, kamera = c.CameraType.Name, '
                           'podpowiedzi = game:GetService("ProximityPromptService").Enabled })', "Client")
                if not wybor["ekran"] and wybor["kamera"] == "Custom" and wybor["podpowiedzi"]:
                    break
                nacisnij("Return")
                time.sleep(1.5)
            zapisz("wybor_klasy", wybor)
            # licznik odrodzeń i śmierci postaci (atrybuty WŁASNEGO kontenera, tylko w Play) — pierwsza próba 17.11.2026
            # skończyła B09 przy SpawnLocation bez E: trzeba odróżnić przeniesienie od odrodzenia
            luau(KP + 'local g = game:GetService("Players"):GetPlayers()[1] '
                      'local function smierc(c) local h = c:WaitForChild("Humanoid", 5) if h then h.Died:Connect(function() '
                      'k:SetAttribute("ProbaSmierci", (k:GetAttribute("ProbaSmierci") or 0) + 1) '
                      'k:SetAttribute("ProbaOstatniaSmierc", string.format("%.0f;%.0f;%.0f", c:GetPivot().X, c:GetPivot().Y, c:GetPivot().Z)) end) end end '
                      'if g.Character then task.spawn(smierc, g.Character) end '
                      'g.CharacterAdded:Connect(function(c) k:SetAttribute("ProbaOdrodzen", (k:GetAttribute("ProbaOdrodzen") or 0) + 1) task.spawn(smierc, c) end) '
                      'return "ok"', "Server")
            # słuchacz próby: każde OknoMiejsca zapisuje id w atrybucie WŁASNEGO kontenera (tylko u klienta)
            # 7.12.2026: pierwsze id od wyzerowania — przy magu ShopClient Pawła przekazuje zaraz „sklep_magiczny” dalej
            # jako „enchanter” (D-214: enchanter zamiast sklepu maga), a próba sprawdza, co wysłał bazar
            luau(KP + 'local e = game:GetService("ReplicatedStorage"):WaitForChild("OknoMiejsca", 10) if e then '
                      'e.Event:Connect(function(id) if k:GetAttribute("ProbaOkno") == nil then k:SetAttribute("ProbaOkno", id) end '
                      'k:SetAttribute("ProbaOkien", (k:GetAttribute("ProbaOkien") or 0) + 1) end) end '
                      'return tostring(e ~= nil)', "Client")
            # 7.12.2026: scenka króla przy bramie (Dziennik zmian 29.11 „bramy: król daje klucz”; w Studio tryb próby
            # BramaKlodka gra ją od nowa przy każdym wejściu) rusza, gdy kot podejdzie pod króla, i trzyma kamerę
            # (BramaKino) — w regresji 6.12 i 7.12 psuła B04/B07/B08. Król zostaje, scenka nie rusza: atrybut
            # KrolBezScenki tylko u klienta, haczyk BramaKlodka „do prób innych pakietów” (jak brama_klodka/testy/proba_przejscia.py)
            luau('local K = workspace:FindFirstChild("BramaKlodka") if K then K:SetAttribute("KrolBezScenki", true) end '
                 'return "ok"', "Client")
            # 7.12.2026: od 1.12 (D-205, Dziennik zmian „Teleport odblokowany gemem od Strażnika Lasu”) nowy gracz ma
            # Teleport zablokowany do pokonania Strażnika Lasu, a „inne próby w Play, które otwierają Teleport, […]
            # potrzebują haczyka odblokowania na starcie” — B07 jedzie chmurami, więc odblokowujemy haczykiem pakietu
            # teleportu (bez zapisu w profilu); blokadę samą sprawdza próba teleport_chmury
            WYNIKI["teleport_odblokowany"] = js(
                'local g = game:GetService("Players"):GetPlayers()[1] local t = workspace:FindFirstChild("TeleportChmury") '
                'local w = (t and g) and t.Sygnaly.SterowanieSerwera:Invoke("portal", "ustaw", "odblokowany", g) or nil '
                'return H:JSONEncode({ ok = w and w.ok or false, powod = w and w.powod or nil })', "Server")

            # ---------------------------------------------------------------- B01 gotowość
            gotowe = czekaj_na(lambda: (lambda a: a if a.get("SerwerBazaruGotowy") else None)(
                atrybuty(["SerwerBazaruGotowy", "ZgodnoscLogikiBazaru", "Podpowiedzi", "Las", "Chmury",
                          "PunktStartuBazaru"])), 40, 1.0) or {}
            kl = atrybuty(["KlientBazaruGotowy"], "Client")
            zapisz("B01", {"serwer": gotowe, "klient": kl})
            n = len(D["przypadki"])
            punkt("B01", gotowe.get("ZgodnoscLogikiBazaru") == "OK %d/%d" % (n, n) and gotowe.get("Podpowiedzi") == len(D["kolejnosc"])
                  and kl.get("KlientBazaruGotowy") is True,
                  "serwer %s | klient %s" % (gotowe, kl))

            # ---------------------------------------------------------------- B02 start bazaru
            w = hak("przenies", "bazar")
            time.sleep(1.5)
            p = poz()
            d = odl_xz(p, D["start"]["korzen"])
            pp = js('local n, wl = 0, 0 for _, c in k.Punkty:GetChildren() do local q = c:FindFirstChild("Podpowiedz") '
                    'if q then n += 1 if q.Enabled then wl += 1 end end end return H:JSONEncode({ n = n, wlaczone = wl })', "Client")
            zrzut("01_start_bazar")
            zapisz("B02", {"przenies": w, "pozycja": p, "odleglosc": d, "podpowiedzi": pp})
            punkt("B02", bool(w.get("ok")) and d <= 1.5 and pp["wlaczone"] == pp["n"] == len(D["kolejnosc"]),
                  "start: %.2f st od PunktStartuBazaru, podpowiedzi %s" % (d, pp))

            # ---------------------------------------------------------------- B03 czasy biegu
            if bez_biegu:
                punkt("B03", None, "pominięte (--bez-biegu)")
            else:
                biegi = {}
                for mid in D["kolejnosc"]:
                    m = M[mid]
                    if not m.get("stoisko"):
                        continue
                    hak("przenies", "bazar")
                    time.sleep(1.2)
                    st = m["stoisko"]
                    luau(KP + HRP + 'k:SetAttribute("ProbaBieg", nil) local s0 = hrp.Position local cel = Vector3.new(%f, hrp.Position.Y, %f) '
                                    'task.spawn(function() local t0, t1 = nil, nil local od = os.clock() while os.clock() - od < 20 do '
                                    'local p = hrp.Position if not t0 and (Vector3.new(p.X, 0, p.Z) - Vector3.new(s0.X, 0, s0.Z)).Magnitude > 0.5 then t0 = os.clock() end '
                                    'if t0 and (Vector3.new(p.X, 0, p.Z) - Vector3.new(cel.X, 0, cel.Z)).Magnitude < 2.5 then t1 = os.clock() break end '
                                    'task.wait() end k:SetAttribute("ProbaBieg", if t0 and t1 then t1 - t0 else -1) end) return "ok"'
                         % (st[0], st[2]), "Server")
                    call("character_navigation", {"datamodel_type": "Client", "x": st[0], "y": st[1] + 3, "z": st[2]}, timeout=60)
                    t = czekaj_na(lambda: atrybuty(["ProbaBieg"]).get("ProbaBieg"), 25, 0.5)
                    pl = plan.get(mid, {})
                    biegi[mid] = {"czas": t, "plan": pl.get("czas"), "cel": pl.get("cel"), "pozycja": poz()}
                zapisz("B03", biegi)
                zle = [mid for mid, b in biegi.items() if not (isinstance(b["czas"], (int, float)) and b["czas"] > 0)
                       or (b["cel"] is not None and b["czas"] > b["cel"] + 0.5)
                       or (b["plan"] is not None and b["czas"] > b["plan"] * 1.5 + 1.0)]
                punkt("B03", not zle, "bieg [s] (plan): %s; poza celem/planem: %s" % (
                    ", ".join("%s %s (%s)" % (mid, round(b["czas"], 2) if isinstance(b["czas"], (int, float)) else b["czas"], b["plan"])
                              for mid, b in biegi.items()), zle))

            # ---------------------------------------------------------------- B04–B05 E przy sprzedawcach i bramach
            okna = {}
            for mid in ("karczma", "mistrz_gier", "sklep_magiczny", "zbrojownia", "zagroda_petow", "tablica",
                        "dzialka"):
                if mid not in M:  # 30.11.2026: tablica bez punktu E w miejsca.json — pomijamy brakujące miejsca
                    continue
                if mid == "zbrojownia":
                    m = M[mid]
                    przestaw(m["stoisko"], m["punkt"])
                    time.sleep(1.2)
                    zrzut("02_podpowiedz_zbrojownia")
                luau(KP + 'k:SetAttribute("ProbaOkno", nil) return "ok"', "Client")
                ost, wpis, kl = e_w(mid)
                okno = atrybuty(["ProbaOkno"], "Client").get("ProbaOkno")
                okna[mid] = {"serwer": ost, "zdarzenie": okno, "klient": wpis, "dymki": kl.get("dymki")}
                if not ost:
                    # 7.12.2026 (diagnoza, tylko odczyt): 6.12 E przy karczmie nie doszło do serwera — stan podpowiedzi,
                    # odległość postaci, kamera i włączone ekrany w chwili błędu
                    okna[mid]["diagnoza"] = js(
                        KP + 'local lp = game:GetService("Players").LocalPlayer local c = lp.Character '
                        'local hrp = c and c:FindFirstChild("HumanoidRootPart") local e = k.Punkty:FindFirstChild("E %s") '
                        'local q = e and e:FindFirstChild("Podpowiedz") local ek = {} '
                        'for _, g in lp.PlayerGui:GetChildren() do if g:IsA("ScreenGui") and g.Enabled then table.insert(ek, g.Name) end end '
                        'return H:JSONEncode({ jest = q ~= nil, wlaczona = q and q.Enabled, zasieg = q and q.MaxActivationDistance, '
                        'odl = (hrp and e and e:IsA("BasePart")) and (hrp.Position - e.Position).Magnitude or false, '
                        'kotwica = hrp and hrp.Anchored, kamera = workspace.CurrentCamera.CameraType.Name, ekrany = ek })' % mid,
                        "Client")
                if mid == "zbrojownia":
                    okna[mid]["ekran"] = ekran_zbrojowni()
                    zrzut("03_dymek_zbrojmistrz")
            zapisz("B04", okna)
            zle = [mid for mid, w in okna.items()
                   # 7.12.2026: miejsce może otwierać okno o innym id — karczmarz woła „tablica” (okno questów Pawła;
                   # KlientBazaru: „29.11.2026 (pytanie 105)”, pole okno w miejsca.json); sprawdzamy id, które bazar wysyła
                   if not (str(w["serwer"]).endswith(":%s:okno" % mid) and w["zdarzenie"] == (M[mid].get("okno") or mid)
                           and (w["klient"].get("hud") == M[mid].get("hud"))
                           and (w["klient"].get("otwarto") or (w["dymki"] or {}).get(mid) == M[mid]["dymek"]))
                   and mid != "zbrojownia"]
            zb = okna.get("zbrojownia") or {}
            ze = zb.get("ekran") or {}
            dymek_zb = bool(zb.get("klient", {}).get("dymek"))
            if "zbrojownia" not in M:
                # 7.12.2026: zbrojowni w bazarze nie ma — w jej miejscu kuźnia, zbrojmistrz i jego E zniknęli
                # (Dziennik zmian 3.12 „kuźnia w miejscu zbrojowni”); E kowala sprawdza próba kowala (K04)
                ok_zb, opis_zb = True, "nic — zbrojowni nie ma od 3.12 (kuźnia)"
            elif ze.get("shop_jest") and ze.get("zgloszone"):
                # 26.11.2026: okno sklepu Pawła z towarem z serwera sklepu (ShopClient, 44f6579) zastąpiło okno próbne —
                # po E ma stać jego okno i tylko ono (okno próbne SklepProbaOkno nie otwiera się), bez dymku
                ok_zb, opis_zb = ze.get("shop") is True and ze.get("sklep") is not True and not dymek_zb, "okno Pawła (Shop), bez okna próbnego"
            elif edit.get("sklep"):        # okno sklepu zbrojmistrza (swiat/sklep_proba) — jedno okno, bez dymku
                ok_zb, opis_zb = ze.get("sklep") is True and ze.get("shop") is not True and not dymek_zb, "okno sklepu"
            elif ze.get("zgloszone"):      # inne okno zgłoszone atrybutem (ShopClient) — bez dymku, okno „Shop” na ekranie
                ok_zb, opis_zb = ze.get("shop") is True and not dymek_zb, "okno zgłoszone (Shop)"
            else:
                ok_zb, opis_zb = (zb.get("dymki") or {}).get("zbrojownia") == M["zbrojownia"]["dymek"], "dymek"
            if "zbrojownia" in M and not (ok_zb and str(zb.get("serwer")).endswith(":zbrojownia:okno")
                                          and zb.get("zdarzenie") == "zbrojownia"):
                zle.append("zbrojownia")
            punkt("B04", not zle, "E → okno (serwer, OknoMiejsca, HUD, dymek) — niezgodne: %s; zbrojownia: oczekiwane %s, "
                  "ekran %s, dymek %s" % (zle, opis_zb, ze, dymek_zb))
            otwarte = {mid: w["klient"].get("otwarto") for mid, w in okna.items() if w["klient"].get("otwarto")}
            ost, wpis, _ = e_w("portal_krain", 1.5)
            trwa = js('local t = workspace:FindFirstChild("TeleportChmury") return H:JSONEncode({ trwa = t and t:GetAttribute("Trwa") })', "Client")
            if trwa.get("trwa"):
                czekaj_na(lambda: js('local t = workspace:FindFirstChild("TeleportChmury") local s = t.Sygnaly.SterowanieKlienta:Invoke("stan") '
                                     'return H:JSONEncode({ g = s.biezacy and s.biezacy.faza == "wybor" or false })', "Client")["g"], 8, 0.4)
                zrzut("06_chmury_makieta")
                luau('local t = workspace:FindFirstChild("TeleportChmury") t.Sygnaly.SterowanieKlienta:Invoke("rezygnuj") return "ok"', "Client")
                time.sleep(3.5)
            zapisz("B05", {"otwarte_od_razu": otwarte, "portal": {"serwer": ost, "klient": wpis, "chmury_trwa": trwa}})
            punkt("B05", (wpis.get("chmury") == "otwarte") == bool(edit["chmury"]),
                  "okna otwarte od razu: %s; portal → chmury: %s (TeleportChmury %s)" % (otwarte or "żadne", wpis.get("chmury"),
                                                                                       "jest" if edit["chmury"] else "brak"))

            # ---------------------------------------------------------------- B06 kamera we wnętrzach
            kamera = {}
            for mid in ("karczma", "mistrz_gier", "sklep_magiczny", "zbrojownia"):
                if mid not in M:   # 7.12.2026: zbrojowni nie ma od 3.12 (kuźnia w jej miejscu)
                    continue
                m = M[mid]
                przestaw(m["stoisko"], m["punkt"])
                time.sleep(0.8)
                # kamera za plecami, jak u gracza, który wszedł do sklepu (bez tego kierunek kamery zostawał z poprzedniego
                # stoiska i wynik zależał od kolejności — pierwsza próba 17.11.2026); Poppercam przysuwa ją sam
                luau('local c = workspace.CurrentCamera local ch = game:GetService("Players").LocalPlayer.Character '
                     'c.CFrame = CFrame.lookAt(ch.Head.Position - ch.HumanoidRootPart.CFrame.LookVector * 12 + Vector3.new(0, 3.5, 0), ch.Head.Position) '
                     'return "ok"', "Client")
                time.sleep(1.2)
                kamera[mid] = js('local c = workspace.CurrentCamera local g = game:GetService("Players").LocalPlayer.Character.Head '
                                 'local par = RaycastParams.new() par.FilterType = Enum.RaycastFilterType.Exclude '
                                 'par.FilterDescendantsInstances = { game:GetService("Players").LocalPlayer.Character } '
                                 'local d = g.Position - c.CFrame.Position local r = workspace:Raycast(c.CFrame.Position, d, par) '
                                 'return H:JSONEncode({ odleglosc = d.Magnitude, zaslona = r and r.Instance:GetFullName() or nil })', "Client")
                if mid == "karczma":
                    zrzut("04_karczma_kamera")
            zapisz("B06", kamera)
            # próg 6 (było 8): przy mistrzu gier kamera za plecami opiera się o ramę drzwi karczmy (część z kolizją,
            # 7,8 st) i widać wszystko — to zwykła praca Poppercam, nie kamera w ścianie. Zasłona = błąd zawsze.
            # Kamerę odwróconą i ozdoby bez kolizji sprawdza testy/proba_dodatkowa.py (D01).
            zle = [mid for mid, w in kamera.items() if w["odleglosc"] < 6 or w.get("zaslona")]
            punkt("B06", not zle, "kamera (odległość od głowy, zasłona): %s" % {
                mid: (round(w["odleglosc"], 1), w.get("zaslona")) for mid, w in kamera.items()})

            # ---------------------------------------------------------------- B07 portal → chmury → Las i powrót
            if not edit["chmury"]:
                punkt("B07", None, "brak Workspace/TeleportChmury — pominięte")
            else:
                hak("przenies", "bazar")
                time.sleep(3.5)
                ost, wpis, _ = e_w("portal_krain", 0.5)
                ok_wybor = czekaj_na(lambda: js('local t = workspace.TeleportChmury local s = t.Sygnaly.SterowanieKlienta:Invoke("stan") '
                                                'return H:JSONEncode({ g = s.biezacy and s.biezacy.faza == "wybor" or false })', "Client")["g"], 8, 0.4)
                wybor_las = js('return H:JSONEncode(J(workspace.TeleportChmury.Sygnaly.SterowanieKlienta:Invoke("wybierz", "las")))', "Client")
                czekaj_na(lambda: not js('return H:JSONEncode({ t = workspace.TeleportChmury:GetAttribute("Trwa") == true })', "Client")["t"], 12, 0.5)
                p_las = poz()
                # pierwsze wejście do Lasu odpala przelot kamery pasa (ok. 2,4 + 13,4 s, postać zakotwiczona) — w tym
                # czasie chmury się nie otworzą („nie_w_wyborze” w pierwszej próbie 17.11.2026); czekamy na koniec
                # (przebieg 02:05: czekanie tylko na „brak” przechodziło, zanim przelot ruszył — rusza po 2,4 s — i przelot
                # startował po powrocie do bazaru, zostawiając kamerę skryptową na B09; haczyk „zapomnijPrzelot” w
                # przebiegu 02:13 zostawiał klienta pasa w oczekiwaniu na przelot — kamera skryptowa od B07 do końca)
                def faza_pasa():
                    return js('local l = workspace:FindFirstChild("LasPasGra") local f = l and l.Sygnaly:FindFirstChild("SterowaniePasa") '
                              'local g = f and f:Invoke("gracz") return H:JSONEncode({ faza = if g then g.faza else "brak", '
                              'widzial = g and g.pamiec and g.pamiec.widzialPrzelotLasu or false })', "Server")
                ruszyl = czekaj_na(lambda: (lambda w: w if w.get("faza") != "brak" else None)(faza_pasa()), 8, 0.4)
                przelot7 = czekaj_na(lambda: (lambda w: w if w.get("faza") == "brak" else None)(faza_pasa()), 30, 1.0)
                przelot7 = {"ruszyl": ruszyl, "koniec": przelot7}
                time.sleep(3.5)
                wybor_m, p_m = None, p_las
                for _ in range(3):
                    luau('workspace.TeleportChmury.Otworz:Fire() return "ok"', "Client")
                    if czekaj_na(lambda: js('local s = workspace.TeleportChmury.Sygnaly.SterowanieKlienta:Invoke("stan") '
                                            'return H:JSONEncode({ g = s.biezacy and s.biezacy.faza == "wybor" or false })', "Client")["g"], 8, 0.4):
                        wybor_m = js('return H:JSONEncode(J(workspace.TeleportChmury.Sygnaly.SterowanieKlienta:Invoke("wybierz", "miasteczko")))', "Client")
                        czekaj_na(lambda: not js('return H:JSONEncode({ t = workspace.TeleportChmury:GetAttribute("Trwa") == true })', "Client")["t"], 12, 0.5)
                        p_m = poz()
                        break
                    time.sleep(3.5)
                w_bazarze = D["bazar"]["pole_x"][0] <= p_m[0] <= D["bazar"]["pole_x"][1] and D["bazar"]["pole_z"][0] <= p_m[2] <= D["bazar"]["pole_z"][1]
                d_start = odl_xz(p_m, D["start"]["korzen"])
                # czy krainy.json przejścia przez chmury ma wpis bazaru (README pakietu: jednolinijkowa zmiana)
                try:
                    with open(os.path.join(REPO, "swiat", "teleport_chmury", "krainy.json"), encoding="utf-8") as f:
                        kr = json.load(f)
                    wpis_bazaru = any((p.get("atrybut") or [None])[0] == "MiasteczkoBazarGra" or p.get("gdy_jest") == "MiasteczkoBazarGra"
                                      for k7 in kr["krainy"] if k7["id"] == "miasteczko" for p in k7["przybycie"])
                except (OSError, ValueError, KeyError):
                    wpis_bazaru = None
                zapisz("B07", {"e": ost, "wybor": ok_wybor, "las": {"wybor": wybor_las, "pozycja": p_las}, "przelot": przelot7,
                               "powrot": {"wybor": wybor_m, "pozycja": p_m, "w_bazarze": w_bazarze, "od_startu": d_start},
                               "wpis_bazaru_w_krainy": wpis_bazaru})
                wrocil = odl_xz(p_m, p_las) > 50
                punkt("B07", bool(ok_wybor) and p_las[0] >= 1066 and wrocil and w_bazarze and d_start < 3 and wpis_bazaru is True,
                      "portal → chmury → Las (%.0f; %.0f; %.0f) → powrót (%.0f; %.0f; %.0f) %s" % (
                          p_las[0], p_las[1], p_las[2], p_m[0], p_m[1], p_m[2],
                          ("W BAZARZE, %.1f st od startu" % d_start) if w_bazarze else
                          ("w starym miasteczku" if wrocil else "NIE WRÓCIŁ (%s)" % wybor_m)))

            # ---------------------------------------------------------------- B08 Brama Leśna → Las
            # 26.11.2026 (próba po sprzątaniu mapy, Studio w tle — 15 kl./s): oba prawdziwe E przy Bramie nie dotarły
            # do serwera (OstatnieE zostało z B04), bo zaraz po B07 u klienta trwało jeszcze coś, co wyłącza podpowiedzi
            # E albo pochłania klawisze — przelot pierwszego wejścia do Lasu (KlientPasa / KlientCutscenki: kamera
            # skryptowa, ProximityPromptService.Enabled = false, blokada wszystkich akcji gracza) albo koniec przejścia
            # przez chmury. Przed E czekamy (do 40 s), aż klient jest gotowy: podpowiedzi włączone, kamera Custom, postać
            # nie zakotwiczona, bez chmur i bez przelotu; stan przed i po E idzie do wyników (B08.gotowosc).
            def gotowosc_e():
                return js('local p = game:GetService("Players").LocalPlayer local c = p.Character '
                          'local h = c and c:FindFirstChild("HumanoidRootPart") local t = workspace:FindFirstChild("TeleportChmury") '
                          'local l = workspace:FindFirstChild("LasPasGra") local f = l and l:FindFirstChild("Sygnaly") '
                          'f = f and f:FindFirstChild("SterowaniePasaKlienta") local ok, st = pcall(function() return f and f:Invoke("stan") end) '
                          'st = if ok and type(st) == "table" then st else {} '
                          'local e = k.Punkty:FindFirstChild("E brama_lesna") local q = e and e:FindFirstChild("Podpowiedz") '
                          'return H:JSONEncode({ pps = game:GetService("ProximityPromptService").Enabled, '
                          'kamera = workspace.CurrentCamera.CameraType.Name, kotwica = h ~= nil and h.Anchored, '
                          'chmury = t ~= nil and t:GetAttribute("Trwa") == true, przelot = st.przelot ~= nil and st.przelot ~= false, '
                          'podpowiedz = q ~= nil and q.Enabled })', "Client")

            def gotowy(g):
                return (g.get("pps") is True and g.get("kamera") == "Custom" and not g.get("kotwica")
                        and not g.get("chmury") and not g.get("przelot") and g.get("podpowiedz") is True)

            hak("przenies", "bazar")
            time.sleep(3.5)
            t8 = time.time()
            g8 = czekaj_na(lambda: (lambda g: g if gotowy(g) else None)(gotowosc_e()), 40, 1.0)
            gotowosc = {"przed": g8 or gotowosc_e(), "czekanie_s": round(time.time() - t8, 1)}
            ost, wpis, _ = e_w("brama_lesna", 0.6)
            p8 = czekaj_na(lambda: (lambda q: q if q[0] >= 1066 else None)(poz()), 6, 0.3)
            if not p8:
                gotowosc["po_E"] = gotowosc_e()
            dymek_las = (klient().get("dymki") or {}).get("brama_lesna")
            # drugie E zaraz po przejściu (blokada czasu 3 s): od razu, bez zerowania odstępu, haczykiem serwera „e”
            # (ta sama decyzja co po podpowiedzi, bez sprawdzania odległości) — prawdziwe E z ustawieniem kamery i zrzutem
            # trwało za długo i blokada mijała (przebieg 01:58), a powrót postaci pod bramę i znów do Lasu zostawiał
            # podpowiedzi E nieczynne w B09 (przebiegi 02:05, 02:19). Prawdziwe E przy bramie sprawdza pierwsze E wyżej.
            hak("e", "brama_lesna")
            time.sleep(0.5)
            drugie = atrybuty(["OstatnieE"]).get("OstatnieE")
            dymek2 = (klient().get("dymki") or {}).get("brama_lesna")
            if p8:
                zrzut("07_las_po_bramie")
            zapisz("B08", {"e": ost, "w_lesie": p8, "dymek": dymek_las, "drugie": drugie, "dymek2": dymek2, "las": edit["las"],
                           "gotowosc": gotowosc})
            if edit["las"]:
                punkt("B08", p8 is not None and str(drugie).endswith("dymek/za_szybko") and str(dymek2).startswith("Wait"),
                      "Brama Leśna → %s; drugie E: %s „%s”; klient przed E (po %.1f s): %s%s" % (
                          p8, drugie, dymek2, gotowosc["czekanie_s"], gotowosc["przed"],
                          "" if p8 else "; E nie dotarło do serwera, stan po E: %s" % gotowosc.get("po_E")))
            else:
                punkt("B08", str(ost).endswith("dymek/brak_lasu") and dymek_las is not None,
                      "bez LasPasGra: %s „%s”" % (ost, dymek_las))

            # ---------------------------------------------------------------- B09 start gry w bazarze
            # 26.11.2026 (Karol): gracz zaczyna od razu w bazarze — SpawnLocation na starcie bazaru
            # (tools/studio/start_w_miasteczku.py), przejść stare ↔ nowe miasteczko i starego startu już nie ma
            d_pierwsza = odl_xz(pierwsza, D["start"]["punkt"]) if pierwsza else None
            resztki = js('local o = {} for _, n in { "E stare_miasteczko", "E nowe_miasteczko" } do '
                         'if k.Punkty:FindFirstChild(n) then table.insert(o, n) end end return H:JSONEncode(o)', "Server")
            resztki = resztki if isinstance(resztki, list) else []
            hak("przenies", "bazar")
            time.sleep(1.0)
            zrzut("08_start_gry")
            zapisz("B09", {"pierwsza_pozycja": pierwsza, "od_startu_bazaru": d_pierwsza, "resztki_przejsc": resztki,
                           "stary_start": edit.get("stary_start"), "stare_miasteczko": edit.get("stare_miasteczko")})
            punkt("B09", d_pierwsza is not None and d_pierwsza <= 4 and not resztki and not edit.get("stary_start")
                  and not edit.get("stare_miasteczko"),
                  "pierwsza pozycja postaci %s st od startu bazaru; resztki przejść: %s; DemoLesnaBaza %s, KrzyweMiasteczko %s"
                  % (d_pierwsza and round(d_pierwsza, 1), resztki or "brak", edit.get("stary_start"), edit.get("stare_miasteczko")))

            # ---------------------------------------------------------------- B10 tablica
            wiersze = hak("tablica")
            imie = luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server")
            # od 29.11.2026 tablica nie ma punktu E (miejsca.json) — kadr ze startu bazaru
            przestaw(M["tablica"]["stoisko"] if "tablica" in M else D["start"]["punkt"], D["tablica"]["srodek"])
            time.sleep(1.5)
            zrzut("05_tablica_ranking")
            zapisz("B10", {"wiersze": wiersze, "gracz": imie})
            punkt("B10", isinstance(wiersze, list) and wiersze and str(wiersze[0]).startswith("1. %s — Lv " % imie),
                  "tablica: %s" % (wiersze[:2] if isinstance(wiersze, list) else wiersze))

            # ---------------------------------------------------------------- B11 działka i lochy
            e_dz, _, kd = e_w("dzialka")
            dzialka = (kd.get("dymki") or {}).get("dzialka")
            e_lo, _, kl1 = e_w("lochy")
            zamk = (kl1.get("dymki") or {}).get("lochy")
            hak("lochy", True)
            time.sleep(1.0)
            klodka_k = js('local b = workspace.MiasteczkoBazar.BramaLochow:FindFirstChild("Blokada") local n, u = 0, 0 '
                          'if b then for _, d in b:GetDescendants() do if d:IsA("BasePart") then n += 1 if d.LocalTransparencyModifier > 0.99 then u += 1 end end end end '
                          'return H:JSONEncode({ czesci = n, ukryte = u, atrybut = game:GetService("Players").LocalPlayer:GetAttribute("BazarLochyOtwarte") })', "Client")
            klodka_s = js('local b = workspace.MiasteczkoBazar.BramaLochow:FindFirstChild("Blokada") local u = 0 '
                          'if b then for _, d in b:GetDescendants() do if d:IsA("BasePart") and d.LocalTransparencyModifier > 0.99 then u += 1 end end end '
                          'return H:JSONEncode({ ukryte = u })', "Server")
            luau(KP + 'k:SetAttribute("ProbaOkno", nil) return "ok"', "Client")
            ost_l, _, kl2 = e_w("lochy")
            okno_l = atrybuty(["ProbaOkno"], "Client").get("ProbaOkno")
            hak("lochy", False)
            time.sleep(1.0)
            po = js('local b = workspace.MiasteczkoBazar.BramaLochow:FindFirstChild("Blokada") local u = 0 '
                    'if b then for _, d in b:GetDescendants() do if d:IsA("BasePart") and d.LocalTransparencyModifier > 0.99 then u += 1 end end end '
                    'return H:JSONEncode({ ukryte = u })', "Client")
            zapisz("B11", {"dzialka": dzialka, "e_dzialka": e_dz, "e_lochy": e_lo, "lochy_zamkniete": zamk, "klodka_klient": klodka_k, "klodka_serwer": klodka_s,
                           "otwarte": {"e": ost_l, "zdarzenie": okno_l, "dymki": kl2.get("dymki")}, "po_zamknieciu": po})
            punkt("B11", dzialka == D["miejsca"]["dzialka"]["dymek"] and zamk == D["miejsca"]["lochy"]["dymek"]
                  and klodka_k["atrybut"] is True
                  and klodka_k["czesci"] > 0 and klodka_k["ukryte"] == klodka_k["czesci"] and klodka_s["ukryte"] == 0
                  and okno_l == "lochy" and po["ukryte"] == 0,
                  "działka „%s”, lochy „%s”, kłódka u klienta %s / serwer %s, po odblokowaniu E → %s" % (
                      dzialka, zamk, klodka_k, klodka_s, okno_l))

            # ---------------------------------------------------------------- B12 niewidzialne ściany
            B = D["bazar"]
            # punkty startowe: osiągalne ze startu i najbliżej każdej ściany (siatka chodzenia mapy, offline);
            # bez numpy/Pillow — Brama Leśna (wschód) i środek placu przy brzegach
            przy = czasy_biegu.punkty_przy_scianach(D) or {
                "zachod": [B["pole_x"][0] + 4, D["start"]["punkt"][1], D["start"]["punkt"][2]],
                "wschod": M["brama_lesna"]["stoisko"],
                "polnoc": [D["start"]["punkt"][0], D["start"]["punkt"][1], D["start"]["punkt"][2] - 14],
                "poludnie": [D["start"]["punkt"][0], D["start"]["punkt"][1], D["start"]["punkt"][2] + 8]}
            kierunki = {"zachod": [-30, 0, 0], "wschod": [30, 0, 0], "polnoc": [0, 0, -30], "poludnie": [0, 0, 30]}
            brzegi = {n: (przy[n], kierunki[n]) for n in kierunki}
            # 30.11.2026: wybieg nowej zagrody (na miejscu sali) wychodzi za północny brzeg pola — marsz ze środka
            # wybiegu na północ (tył zagrody) i na zachód; postać ma zostać w polu albo w wybiegu
            U12 = json.load(io.open(os.path.join(REPO, "swiat", "miasteczko_bazar", "uklad.json"), encoding="utf-8"))
            zp12 = U12["granice"].get("zagroda_poza_polem")
            if zp12:
                X0, Z0 = U12["swiat"]["X0"], U12["swiat"]["Z0"]
                wyb = [X0 + (zp12["x"][0] + zp12["x"][1]) / 2, D["start"]["punkt"][1], Z0 + (zp12["z"][0] + zp12["z"][1]) / 2]
                brzegi["zagroda_tyl"] = (wyb, [0, 0, -30])
                brzegi["zagroda_zachod"] = (wyb, [-30, 0, 0])
            sciany = {}
            for nazwa, (p0, kier) in brzegi.items():
                przestaw(p0)
                time.sleep(0.6)
                sciany[nazwa] = js(HRP + 'local h = hrp.Parent:FindFirstChildOfClass("Humanoid") local cel = hrp.Position + Vector3.new(%f, 0, %f) '
                                         'local miny = hrp.Position.Y for i = 1, 12 do h:MoveTo(cel) h.Jump = true task.wait(0.3) miny = math.min(miny, hrp.Position.Y) end '
                                         'return H:JSONEncode({ pozycja = J(hrp.Position), miny = miny })' % (kier[0], kier[2]), "Server")
            # 1.12.2026 (D-212, bariery przy murach — miejsca.json → bariery): z miejsc, z których pomiar zasięgu
            # wchodził na koronę muru albo za mur, marsz ze skokami w stronę muru; postać zostaje przed linią muru
            # (oś, granica w układzie miasteczka, znak: +1 = nie dalej niż granica, −1 = nie bliżej niż granica)
            X0, Z0 = U12["swiat"]["X0"], U12["swiat"]["Z0"]
            przy_murach = {
                "mur_wsch_pn": ((66.0, -3.0), (66.0, -28.0), 2, -7.2, -1),   # z przejścia za Bramą Leśną wzdłuż muru
                "mur_wsch_pd": ((66.0, 3.0), (66.0, 28.0), 2, 7.2, 1),
                "mur_pd_zach": ((-64.0, 37.5), (-64.0, 52.0), 2, 40.6, 1),   # ze skrzynek przy straganach na koronę
                "mur_pd_wsch": ((62.0, 30.0), (62.0, 52.0), 2, 40.6, 1),     # zaułek za wrotami lochów
                "za_domem": ((-92.0, 38.0), (-80.0, 52.0), 2, 41.8, 1),      # zaułek przy domu placyku
                "mur_pn_zach": ((-15.0, -37.5), (-15.0, -52.0), 2, -40.6, -1),
                "mur_pn_wsch": ((15.0, -37.5), (15.0, -52.0), 2, -40.6, -1),
            }
            mury12 = {}
            for nazwa, (a12, b12, os12, gr12, zn12) in przy_murach.items():
                przestaw([X0 + a12[0], 0.3, Z0 + a12[1]])
                time.sleep(0.6)
                mury12[nazwa] = js(HRP + 'local h = hrp.Parent:FindFirstChildOfClass("Humanoid") local cel = Vector3.new(%f, hrp.Position.Y, %f) '
                                         'local miny, maks = hrp.Position.Y, %s for i = 1, 14 do h:MoveTo(cel) h.Jump = true task.wait(0.3) '
                                         'miny = math.min(miny, hrp.Position.Y) maks = %s end '
                                         'return H:JSONEncode({ pozycja = J(hrp.Position), miny = miny, najdalej = maks })'
                                   % (X0 + b12[0], Z0 + b12[1], "hrp.Position.%s" % "XYZ"[os12],
                                      "math.%s(maks, hrp.Position.%s)" % ("max" if zn12 > 0 else "min", "XYZ"[os12])), "Server")
                o0 = X0 if os12 == 0 else Z0
                mury12[nazwa]["granica"] = o0 + gr12
                mury12[nazwa]["ok"] = zn12 * (mury12[nazwa]["najdalej"] - (o0 + gr12)) <= 0.6 and mury12[nazwa]["miny"] > -5
            zapisz("B12", {"sciany": sciany, "mury": mury12})
            def w_wybiegu(p):
                return bool(zp12) and (X0 + zp12["x"][0] - 1.5 <= p[0] <= X0 + zp12["x"][1] + 1.5
                                       and Z0 + zp12["z"][0] - 1.5 <= p[2] <= Z0 + zp12["z"][1] + 1.5)
            def w_przejsciu(p):
                # od 29.11.2026 (D-170) marsz na wschód przez Bramę Leśną prowadzi korytarzem do Lasu — to przejście, nie
                # ucieczka: |z − z bramy| < 6,5 (PRZEJSCIE_POL) albo już w pasie Lasu (|z − Z0| ≤ 33)
                bz = M["brama_lesna"]["punkt"][2]
                return p[0] > B["pole_x"][1] and (abs(p[2] - bz) < 6.5 or (p[0] >= X0 + 102 and abs(p[2] - Z0) <= 33))
            zle = [n for n, w in sciany.items() if not ((B["pole_x"][0] - 1.5 <= w["pozycja"][0] <= B["pole_x"][1] + 1.5
                                                         and B["pole_z"][0] - 1.5 <= w["pozycja"][2] <= B["pole_z"][1] + 1.5
                                                         or w_wybiegu(w["pozycja"])
                                                         or (n == "wschod" and w_przejsciu(w["pozycja"]))) and w["miny"] > -5)]
            zle += [n for n, w in mury12.items() if not w["ok"]]
            punkt("B12", not zle, "ściany: %s; przy murach (najdalej / granica): %s; za polem albo za murem: %s" % (
                {n: [round(x, 1) for x in w["pozycja"]] for n, w in sciany.items()},
                {n: "%.1f/%.1f" % (w["najdalej"], w["granica"]) for n, w in mury12.items()}, zle))

            # ---------------------------------------------------------------- B13 dymek wyłączany atrybutem
            wyniki13 = {}
            # miejsce, przy którym bazar dziś pokazuje dymek (w B04): zbrojownia ze zgłoszonym oknem i mistrz gier
            # z oknem Pawła (MistrzGier3D, 641e578, od 25.11) dymku nie mają nigdy — wtedy pierwsze miejsce z dymkiem
            # (26.11.2026: karczma; wcześniej na sztywno mistrz_gier, który dziś ma okno → B13 nie mógł przejść)
            mid13 = next((m13 for m13 in ("zbrojownia", "mistrz_gier", "karczma", "dzialka")
                          if (okna.get(m13) or {}).get("klient", {}).get("dymek") is True), None)
            if mid13 is None:   # 7.12.2026: bez zbrojowni (od 3.12) — jak przy zgłoszonym oknie
                mid13 = "mistrz_gier" if (ekran_zbrojowni().get("zgloszone") or "zbrojownia" not in M) else "zbrojownia"
            for opis, kod in (("DymkiWylaczone", 'k:SetAttribute("DymkiWylaczone", true)'),
                              ("BezDymku", 'k:SetAttribute("DymkiWylaczone", nil) k:SetAttribute("BezDymku", "tablica, %s")' % mid13),
                              ("bez atrybutów", 'k:SetAttribute("DymkiWylaczone", nil) k:SetAttribute("BezDymku", nil)')):
                luau(KP + kod + ' return "ok"', "Server")
                time.sleep(4.0)  # poprzedni dymek gaśnie po D.czasy.dymek_s
                _, wpis, kl = e_w(mid13)
                wyniki13[opis] = {"dymek": wpis.get("dymek"), "widoczny": (kl.get("dymki") or {}).get(mid13)}
            wyniki13["miejsce"] = mid13
            zapisz("B13", wyniki13)
            punkt("B13", wyniki13["DymkiWylaczone"]["dymek"] is False and wyniki13["BezDymku"]["dymek"] is False
                  and wyniki13["bez atrybutów"]["dymek"] is True, "dymek (%s): %s" % (mid13, wyniki13))

            # ---------------------------------------------------------------- B14 czas klatki
            kl14 = {}
            for nazwa, p14 in (("start", D["start"]["punkt"]), ("karczma", M["karczma"]["stoisko"]),
                               ("zagroda", M["zagroda_petow"]["stoisko"]), ("brama_lesna", M["brama_lesna"]["stoisko"])):
                przestaw(p14)
                time.sleep(2.0)
                kl14[nazwa] = klatki()
            zapisz("B14", kl14)
            punkt("B14", None, "klatka śr./p95 [ms]: %s — ocenia człowiek (miarodajne tylko przy oknie Studio na wierzchu: tools/studio_okno.py --na-wierzch)" % {
                n: (round(w["sr_ms"], 1), round(w["p95_ms"], 1)) for n, w in kl14.items()})

            # ---------------------------------------------------------------- B15 konsola
            kons = call("get_console_output", {}, timeout=60)["text"]
            linie = [x.strip()[:240] for x in kons.splitlines() if "MiasteczkoBazarGra" in x or "rror" in x]
            bledy = [x for x in linie if ("rror" in x or "błąd" in x.lower()) and ("MiasteczkoBazarGra" in x or "Bazaru" in x)]
            zapisz("B15", linie[-60:])
            punkt("B15", not bledy, "%d wierszy [MiasteczkoBazarGra]/error, błędów pakietu: %d %s" % (len(linie), len(bledy), bledy[:3]))
        finally:
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:60])
            for _ in range(60):
                time.sleep(0.5)
                if "Current Studio Mode: Edit" in stan_studio():
                    break
            print("\nLISTA KONTROLNA:")
            for x in LISTA:
                print("  %s %-4s %s" % x)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
