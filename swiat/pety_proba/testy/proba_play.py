# -*- coding: utf-8 -*-
"""Próba „jajek i petów” w Roblox Studio (tryb Play) — część B zlecenia z 17.11.2026. Nie zmienia miejsca: sama włącza
i wyłącza Play, niczego nie zapisuje i nie publikuje.

    python -B swiat/pety_proba/testy/proba_play.py <folder wyników POZA repo> [--studio <id>] [--bez-zrzutow] [--bez-walki]
    python -B swiat/pety_proba/testy/proba_play.py <folder wyników POZA repo> --bagno   # tylko jajko Bagna (B00–B09)
    python -B swiat/pety_proba/testy/proba_play.py <folder wyników POZA repo> --dzungla # jajko Dżungli (te same B00–B09)
    python -B swiat/pety_proba/testy/proba_play.py <folder wyników POZA repo> --zagroda # zagroda daje Rybki i wybieg (Z01–Z11)
    python -B swiat/pety_proba/testy/proba_play.py <folder wyników POZA repo> --okno    # D-292: okno Pets — MERGE za Rybki, „!”, przeciąganie (O01–O08)
    python -B swiat/pety_proba/testy/proba_play.py <folder wyników POZA repo> --litosc  # D-309: ukryta litość jajek (L01–L06)
    python -B swiat/pety_proba/testy/proba_play.py --sprawdz      # bez Studio: parsuje każdy kawałek Luau (luau_mini)

LISTA --litosc (20.12.2026, D-309 — ukryta litość na legendarnego peta; warunki jak wyżej; P00–P02 i P15 jak zawsze):
  L01 świeży gracz próby (bez prawdziwego zapisu): licznik litości pusty (haczyk "litosc" — tylko w wersji do prób)
  L02 zakupy haczykiem z wymuszonym losem (r = 0,1 / 0,6 → pospolity / zwykły): dwa leśne i jedno Bagna → liczniki
      osobne: las 2, Bagno 1
  L03 licznik w pakiecie zapisu StanGracza (DanePakietu PetyProba → pole litosc) = licznik serwera
  L04 litość działa: licznik lasu od + 30 (180; ustawiony haczykiem) → r = 0,4 daje legendarnego (bez litości to pospolity),
      licznik lasu się zeruje, licznik Bagna zostaje
  L05 okno jajka (JajkoKorowe „info” u klienta) pokazuje szanse BAZOWE (legendarny i pospolity z danych), bez pola o
      litości; haczyk "stan" (czytają go okna) bez licznika
  L06 otwarcie wielokrotne: prawdziwe E przy leśnym jajku z Triple Hatch (atrybut ST_EggMulti = 2) → trzy jajka, każde
      liczy się osobno (licznik lasu +3, gdy nie wypadł legendarny); 5 × spacja otwiera jajo

Warunki (tryb Edit): Workspace/PetyProba (swiat/pety_proba/zbuduj.py — od 26.11.2026 BEZ starych inkubatorów),
Workspace/StanGracza (z sygnałami WydajZloto i Pety z poleceniem „sprzedaj” — swiat/stan_gracza/zbuduj.py --skrypty),
jajka ze scenką Pawła: Workspace/JajkoKorowePodglad (leśne, w mieście przy zagrodzie; skrypty src/ JajkoKorowe*) i
Workspace/JajkaBiomowPodglad (Bagno, Dżungla), Workspace/LasPas + LasPasGra, Workspace/MiasteczkoBazar +
MiasteczkoBazarGra (zagroda i E opiekunki), Workspace/TestWalki2 (walka z petem). Zakup jajka idzie tak, jak kupuje
gracz: prawdziwe E przy jajku ze scenką (serwer Pawła woła haczyk serwera petów), 5 kliknięć spacją otwiera jajo —
pełną scenkę (karta, rozpad, słup, kolory) sprawdza swiat/jajka_biomow/testy/proba_play.py, tu tylko zakup i pet.
Wyniki (wyniki.json, lista.txt) idą do podanego folderu — mogą zawierać nazwę konta, dlatego folder nie może leżeć
w repozytorium. Zrzuty (lista graczy i czat schowane) → swiat/pety_proba/klatki/.

Złoto do zakupów próba ustawia wprost w atrybucie Gold (przygotowanie testu — w grze daje je łup z walk). Wszystko
inne idzie drogą gracza: prawdziwe E, prawdziwe chodzenie postacią, E opiekunki w bazarze.

LISTA KONTROLNA (OK / BŁĄD / ?):
  P00 w Edit: kontenery na miejscu, BEZ starych inkubatorów (folderów Inkubator*, Punkty) i z Zdalne/SprzedajPety,
      leśne jajko ze scenką stoi; script_grep po innych piszących PetAktywny / PetyLiczba (i)
  P01 gotowość: SerwerPetowGotowy, ZgodnoscLogikiPetow „OK n/n”, KlientPetowGotowy, StanGracza gotowy, 0 lokalnych jajek
  P02 klasa wybrana (ekran wyboru zamknięty — HUD widać)
  P03 brak Rybek: Gold = 0, prawdziwe E przy leśnym jajku (miasto) → odmowa „You need … fish more”, Gold bez zmian, bez peta
  P04 kupno prawdziwym E (Gold = 2000): Złoto − cena, PetyLiczba 1, PetAktywny, zakup „jajko_lesne”; 5 × spacja otwiera
      jajo, klient petów przestaje czekać na scenkę; zrzut scenki
  P05 drugi zakup w czasie blokady serwera (haczyk; drugi E w scence sprawdza próba jajek, D4) → „trwa_wyklucie”
  P06 pet za graczem: marsz postacią ~40 st (character_navigation) — odległość peta ≤ 12 st w marszu, ≤ 6 po
      zatrzymaniu (7.12.2026: oba progi × mnożnik rozmiaru petów w świecie, D-201 — dziś 1,3); klip chód / spoczynek; zrzut
  P07 każdy pet w świecie: pięć petów obok siebie przy leśnym jajku (haczyk "pokaz"), zrzut całości i każdego z bliska
  P07b każdy z pięciu petów IDZIE ZA GRACZEM (pety kupione haczykiem "kup" z wymuszonym losem, aktywny wybrany
      haczykiem "wybierz" bez zasięgu — zaznaczone w opisie), marsz postacią, zrzut z kamery za plecami
  P08 napis wyklucia każdego peta (haczyk "wyklucie" — od 26.11 bez animacji inkubatora: sam napis z nazwą peta)
  P09 zagroda: pety stojące w zagrodzie (od 25.11 tyle, ile miejsc ma poziom) na miejscach i tablica (lista z kopiami),
      prawdziwe E opiekunki → okno „YOUR PETS” (od 29.11 schowane: okno ma zostać zamknięte); zrzuty
  P10 wybór aktywnego peta z okna (jak przycisk „Wybierz”: Jelonek Gaju) → PetAktywny, pet za graczem zmienia się; zrzut
  P11 premia peta przy łupie (StanGracza "przyznaj") → Złoto + premia (+5%), napis „+N … from pet”; skill peta
      w StanGracza/Sygnaly/Modyfikatory (źródło "pety": od D-286 +50% Siły, pasywki Kryształu; oczekiwane wartości
      z logika_petow.mod_peta) — gdy stan gracza ma sygnał; zrzut
  P11b łączenie w gwiazdki (D-286): trzy Ślimaki haczykiem "kup" → haczyk "polacz" → +1 gwiazdka, dwie kopie mniej,
      Rybki bez zmian; okno Pets z gwiazdkami nad kafelkiem i przyciskiem MERGE; zrzut
  P11c dochód poza grą (D-286): haczyk "offline" z przerwą 1 h → Rybki = 3600 s × stawka zagrody × ułamek, napis
      „While you were away: +N Fish” u klienta; przerwa 10 h → limit 4 h; zrzut
  P12 reset postaci zaraz po zakupie (haczyk) → pet jest u gracza, po odrodzeniu idzie za nim, konsola czysta
  P13 walka z petem przy boku (las-pas, slime): w walce pet znika (u siebie i PetCzeka dla innych), po walce wraca;
      łup z premią; zrzut w walce
  P14 bez sygnału StanGracza/Sygnaly/Pety (zmiana nazwy) → zakup (haczyk scenki) daje „Jajka nieczynne…”, bez błędów
  P15 konsola: bez błędów naszych skryptów ([PetyProba], „Script …PetyProba”)

LISTA --bagno (17.11 wieczór, jajko Bagna; warunki jak wyżej + Workspace/BagnoPas, BagnoPasGra, WskazowkiGry):
  B00 bez starych inkubatorów; jajko Bagna ze scenką stoi (model z JajkoId w JajkaBiomowPodglad)
  B01 ceny wszystkich jajek z serwera (Bagno od ceny startowej), 0 lokalnych jajek u klienta
  B02 jajko Bagna: zrzut z daleka; Gold = 0, prawdziwe E przy nowym jajku → odmowa z kwotą braku
  B03 wskazówka celu: Rybek tyle co jajko Bagna, gracz przy jajku → krok „f_jajko_bagno”, znacznik nad nowym jajkiem; zrzut
  B04 kupno prawdziwym E (Gold = 3000): Złoto − cena, licznik jajek Bagna 1, cena jajka leśnego bez zmian; 5 × spacja
  B05 pięć petów Bagna obok siebie przy jajku (haczyk "pokaz"), zrzut całości i każdego z bliska
  B06 każdy z pięciu petów Bagna IDZIE ZA GRACZEM (kupione haczykiem "kup" z wymuszonym losem, aktywny wybrany
      haczykiem bez zasięgu — zaznaczone w opisie), zrzut z kamery za plecami
  B07 napis wyklucia każdego peta Bagna (haczyk "wyklucie" — sam napis z nazwą peta)
  B08 zagroda z dziesięcioma petami (pięć leśnych dokupionych haczykiem): tablica w dwóch kolumnach, prawdziwe E
      opiekunki → okno „PRÓBA” podzielone na jajka, przewinięte do końca; zrzuty
  B09 wybór peta Bagna z okna → PetAktywny, pet za graczem

--dzungla (18.11, jajko Dżungli): te same punkty B00–B09 dla jajka Dżungli (Workspace/DzunglaPas, DzunglaPasGra,
WskazowkiGry; krok wskazówki „f_jajko_dzungla”; gracz dostaje PokonalStraznikaBagna jak po Strażniku Topieli),
zrzuty z przedrostkiem „dz” zamiast „b”.

LISTA --zagroda (25.11.2026, zagroda daje Rybki — PRZYGOTOWANE, jeszcze nieuruchomione; warunki jak wyżej, StanGracza
z poleceniem Pety("przychod") — swiat/stan_gracza/zbuduj.py --skrypty; zrzuty „z…”):
  Z01 trzy pety lasu (haczyk "kup" z wymuszonym losem): Żołędziak za graczem, Świetlikówka i Jelonek Gaju w zagrodzie
      (2 miejsca) — serwer "zagroda": stoja, miejsc, wczytany, Rybki/s
  Z02 naliczanie: Gold rośnie o Rybki/s × czas (co tik_s; ± jeden tik), LicznikPrzychodow > 0 (pety i stan gracza)
  Z03 napis „+N Rybek” nad zagrodą (gracz przy zagrodzie) — licznik plusów klienta rośnie; zrzut
  Z04 pety stojące w zagrodzie na znacznikach mapy (tyle modeli, ile stoi, najwyżej tyle, ile znaczników — 6 albo 8)
  Z05 E opiekunki → okno z wierszem zagrody („ZAGRODA: 2/2 miejsc · +N Rybek/min”, „Więcej miejsc …”); zrzut
  Z06 „Więcej miejsc” bez Rybek (Gold = 0) → odmowa „Brakuje ci … Rybek”, Gold bez zmian
  Z07 „Więcej miejsc” z Rybkami (Gold = cena + 50) → 4 miejsca, Gold = 50, napis „Miejsca w zagrodzie: 4”; zrzut okna
  Z08 „Z zagrody” (Świetlikówka) → nie stoi, wybór ręczny; „Najrzadsze” → wraca wybór domyślny
  Z09 pet za graczem nie stoi w zagrodzie: „Wybierz” Jelonka → Jelonek poza zagrodą, Żołędziak w zagrodzie
  Z10 (26.11.2026, po Z04) pety chodzą luzem po wybiegu: przez 14 s każdy pet zostaje w prostokącie wybiegu,
      model jest tam, gdzie liczy go spacer, któryś pet przeszedł co najmniej 2 study, w marszu gra klip chodu; zrzut
  Z11 (26.11.2026, na końcu) pełna zagroda: dokupione pety lasu i Bagna (haczyk), wszystkie miejsca najwyższego
      poziomu zagrody zajęte (od 3.12.2026 pięć, wcześniej osiem — liczba z ustawień) — pety chodzą luzem przez 36 s:
      nikt nie wychodzi z wybiegu, pety nie wchodzą w siebie (środki nie bliżej niż 1,5 st), co najmniej trzy
      czwarte przeszło 2 study; trzy zrzuty z góry
  Z12 (26.11.2026) sprzedaż: kafelki okna Pets mają Rybki/s i cenę kopii (serwer Pawła „stan”: rybki, wZagrodzie,
      sprzedaz), Zdalne/SprzedajPety istnieje
  Z13 sprzedaż przez okno Pets (ReplicatedStorage.OknoPetow „sprzedaj”, jak przycisk SELL): nadmiar kopii peta za graczem
      i pet spoza zagrody → Rybki + suma cen, PetyLiczba − sztuk, odpowiedź „Sold N pets for X fish”
  Z14 ochrona: ostatnia kopia peta za graczem i pet stojący w zagrodzie → odmowa z powodem, nic nie zabrane
  Z15 za szybko (druga prośba w czasie odstep_s) → „za_szybko”; licznik LicznikSprzedazy
  (P15) konsola: bez błędów naszych skryptów — jak w każdej próbie
"""
import io
import json
import math
import os
import re
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (PAKIET, os.path.join(REPO, "tools"), os.path.join(REPO, "tools", "walka"),
           os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "swiat", "test_walki2", "testy")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import dane_petow as DP  # noqa: E402
import logika_petow as LP  # noqa: E402

KLATKI = os.path.join(PAKIET, "klatki")
U = DP.ustawienia()
# 29.11.2026: okno „YOUR PETS” schowane (zagroda.pokaz_okno = false) — E opiekunki otwiera tylko okno PETS Pawła, więc przy
# schowanym oknie punkty „okno po E” oczekują, że okno Karola zostaje zamknięte (OKNO = czy ma się otworzyć)
OKNO = U["zagroda"].get("pokaz_okno") is not False
ZNANE_W_KONSOLI = ("Requester does not have permission for Asset",)

GR = 'local gracz = game:GetService("Players"):GetPlayers()[1] '
HRP = 'local hrp = game:GetService("Players"):GetPlayers()[1].Character.HumanoidRootPart '
KP = 'local k = workspace:FindFirstChild("LasPasGra") local H = game:GetService("HttpService") '
J = ('local H = game:GetService("HttpService") local function J(v) local t = typeof(v) if t == "Vector3" then return { v.X, v.Y, v.Z } '
     'elseif t == "table" then local o = {} if #v > 0 then for i, b in ipairs(v) do o[i] = J(b) end '
     'else for a, b in v do o[tostring(a)] = J(b) end end return o '
     'elseif t == "number" and (v ~= v or v == math.huge or v == -math.huge) then return tostring(v) '
     'elseif t == "Instance" then return v:GetFullName() end return v end ')

# Kawałki Luau (szablony %s / %d / %f) — --sprawdz parsuje każdy po podstawieniu zer (tools/walka/luau_mini.py).
KOD = {
    # D-309 (20.12.2026): pakiet zapisu petów gracza próby (licznik litości) i karta szans jajka u klienta (okno jajka)
    "pakiet_petow": GR + 'local f = workspace.StanGracza.Sygnaly.DanePakietu '
                    'return H:JSONEncode(J(f:Invoke("czytaj", gracz, "%s") or {}))',
    "info_jajka": 'return H:JSONEncode(J(game:GetService("ReplicatedStorage").JajkoKorowe:InvokeServer("info", "%s")))',
    "edit": ('local H = game:GetService("HttpService") local function jest(n) local o = workspace:FindFirstChild(n) '
             'return o ~= nil and o:GetAttribute("Wygenerowane") == true end '
             'return H:JSONEncode({ pety = jest("PetyProba"), stan = jest("StanGracza"), pas = jest("LasPasGra"), '
             'mapa = workspace:FindFirstChild("LasPas") ~= nil, bazar = jest("MiasteczkoBazarGra"), '
             'mapaBazaru = workspace:FindFirstChild("MiasteczkoBazar") ~= nil, walka = workspace:FindFirstChild("TestWalki2") ~= nil, '
             'syg = workspace:FindFirstChild("StanGracza") ~= nil and workspace.StanGracza.Sygnaly:FindFirstChild("Pety") ~= nil })'),
    "gracz_atr": GR + 'local o = {} for _, n in { %s } do o[n] = J(gracz:GetAttribute(n)) end return H:JSONEncode(o)',
    "kont_atr": 'local o = {} local f = workspace:FindFirstChild("%s") if not f then return H:JSONEncode({ brak = true }) end '
                'for _, n in { %s } do o[n] = J(f:GetAttribute(n)) end return H:JSONEncode(o)',
    "ustaw_atr": GR + 'gracz:SetAttribute("%s", %s) return "ok"',
    "przestaw": HRP + 'local p = Vector3.new(%f, %f, %f) hrp.Parent:PivotTo(CFrame.lookAt(p, Vector3.new(%f, p.Y, %f))) '
                      'hrp.AssemblyLinearVelocity = Vector3.zero return "ok"',
    "pozycja": HRP + 'return H:JSONEncode(J(hrp.Position))',
    # 7.12.2026: diagnoza B09 (tylko odczyt u klienta): kamera, odległość kamery od postaci, włączone ekrany, atrybuty gracza
    "diag_b09": ('local p = game:GetService("Players").LocalPlayer local c = workspace.CurrentCamera local e = {} '
                 'for _, g in p.PlayerGui:GetChildren() do if g:IsA("ScreenGui") and g.Enabled then table.insert(e, g.Name) end end '
                 'local hrp = p.Character and p.Character:FindFirstChild("HumanoidRootPart") '
                 'return H:JSONEncode(J({ kamera = c and c.CameraType.Name or "brak", '
                 'odl_kamery = if c and hrp then math.floor((c.CFrame.Position - hrp.Position).Magnitude) else -1, '
                 'ekrany = e, atrybuty = p:GetAttributes() }))'),
    "klient": 'return H:JSONEncode(J(workspace.PetyProba.Sygnaly.SterowanieKlienta:Invoke(%s)))',
    "serwer": 'return H:JSONEncode(J(workspace.PetyProba.Sygnaly.SterowanieSerwera:Invoke(%s)))',
    "kamera": ('local cam = workspace.CurrentCamera cam.CameraType = Enum.CameraType.Scriptable '
               'cam.CFrame = CFrame.lookAt(Vector3.new(%f, %f, %f), Vector3.new(%f, %f, %f)) return "ok"'),
    "kamera_za": ('local cam = workspace.CurrentCamera local h = game:GetService("Players").LocalPlayer.Character.HumanoidRootPart '
                  'cam.CameraType = Enum.CameraType.Scriptable local f = h.CFrame.LookVector '
                  'cam.CFrame = CFrame.lookAt(h.Position - f * %f + Vector3.new(0, %f, 0), h.Position + f * 3) return "ok"'),
    "kamera_zwykla": 'workspace.CurrentCamera.CameraType = Enum.CameraType.Custom return "ok"',
    "bez_nazwy": ('local SG = game:GetService("StarterGui") for _, t in { Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Chat } do '
                  'pcall(function() SG:SetCoreGuiEnabled(t, false) end) end return "ok"'),
    "wybor_klasy": ('local H = game:GetService("HttpService") local p = game:GetService("Players").LocalPlayer '
                    'local g = p.PlayerGui:FindFirstChild("ClassSelect") local hud = p.PlayerGui:FindFirstChild("HUD") '
                    'return H:JSONEncode({ ekran = g ~= nil and g.Enabled, hud = hud ~= nil and hud.Enabled, '
                    'klasa = p:GetAttribute("Class") or false })'),
    "zmien_klase": 'game:GetService("ReplicatedStorage"):WaitForChild("ChooseClass"):FireServer("%s") return "ok"',
    "reset": GR + 'local h = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid") if h then h.Health = 0 end return "ok"',
    "przemianuj": ('local s = workspace:FindFirstChild("StanGracza") local f = s and s.Sygnaly:FindFirstChild("%s") '
                   'if f then f.Name = "%s" end return tostring(f ~= nil)'),
    "przyznaj": ('local s = workspace.StanGracza return H:JSONEncode(J(s.Sygnaly.SterowanieSerwera:Invoke("przyznaj", '
                 'game:GetService("Players"):GetPlayers()[1], { zloto = %d, doswiadczenie = %d, tokeny_krainy = 0, gemy = 0, '
                 'shard_ewolucji = 0, kraina = "las" })))'),
    "potwor_w_strefie": KP + ('local najlepszy for _, c in k.Stan:GetChildren() do if c:GetAttribute("Strefa") == "%s" '
                              'and c:GetAttribute("Stan") ~= "zajety" then najlepszy = c break end end '
                              'if not najlepszy then return H:JSONEncode({}) end '
                              'return H:JSONEncode({ id = najlepszy.Name, p = J(najlepszy:GetAttribute("Pozycja")) })'),
    "walcz": KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s"))',
    "klient_potworow": KP + 'return H:JSONEncode(J(k.Sygnaly.SterowanieKlienta:Invoke("stan")))',
    "odtw": 'return H:JSONEncode(J(workspace.TestWalki2.Sygnaly.Sterowanie:Invoke(%s)))',
    "test_bohater": 'local k = workspace:FindFirstChild("%s") if k then k:SetAttribute("TestBohater", %s) end return "ok"',
    "gotowy_klient": 'local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)',
    "test_kamera": 'workspace.PetyProba:SetAttribute("TestKameraProby", %s) return "ok"',
    "przelot": ('local k = workspace:FindFirstChild("%s") local lp = game:GetService("Players").LocalPlayer '
                'local h = lp.Character and lp.Character:FindFirstChild("HumanoidRootPart") '
                'local p = k and (k.Sygnaly.SterowaniePasaKlienta:Invoke("stan") or {}).przelot '
                'return tostring((p ~= nil and p ~= false) or (h ~= nil and h.Anchored) or '
                'workspace.CurrentCamera.CameraType ~= Enum.CameraType.Custom)'),
    "okno_otwarte": ('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("PetyProbaOkno") '
                     'return tostring(g ~= nil and g.Enabled)'),
    "wskazowka": ('local w = workspace:FindFirstChild("WskazowkiGry") if not w then return H:JSONEncode({ brak = true }) end '
                  'return H:JSONEncode(J(w.Sygnaly.SterowanieKlienta:Invoke("stan")))'),
    "otworz_brame": 'return tostring(workspace.LasPasGra.Sygnaly.SterowaniePasa:Invoke("otworzBrame"))',
    "otworz_brame_bagna": 'return tostring(workspace.BagnoPasGra.Sygnaly.SterowaniePasa:Invoke("otworzBrame"))',
    "przewin_okno": ('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("PetyProbaOkno") '
                     'local l = g and g.Ramka:FindFirstChild("Lista") if l then l.CanvasPosition = Vector2.new(0, %d) end '
                     'return tostring(l ~= nil)'),
    # 26.11.2026: jajka ze scenką Pawła (model, przód) i brak starych inkubatorów
    "jajko_swiat": ('local k = workspace:FindFirstChild("%s") local m = k and k:FindFirstChild("%s") '
                    'if not m then return H:JSONEncode({ brak = true }) end local cf = m:GetPivot() local lv = cf.LookVector '
                    'return H:JSONEncode({ p = J(cf.Position), przod = { lv.X, lv.Z } })'),
    "bez_inkubatorow": ('local p = workspace:FindFirstChild("PetyProba") local o = {} '
                        'for _, n in { "Inkubator", "InkubatorBagna", "InkubatorDzungli", "Punkty" } do '
                        'o[n] = p ~= nil and p:FindFirstChild(n) ~= nil end '
                        'local z = p and p:FindFirstChild("Zdalne") '
                        'o.sprzedaz = z ~= nil and z:FindFirstChild("SprzedajPety") ~= nil '
                        'return H:JSONEncode(o)'),
    "strumien": GR + 'pcall(function() gracz:RequestStreamAroundAsync(Vector3.new(%f, %f, %f), 8) end) return "ok"',
    "okno_pets": 'return H:JSONEncode(J(game:GetService("ReplicatedStorage"):WaitForChild("OknoPetow", 10):InvokeServer(%s)))',
    "edit_dzungla": ('local H = game:GetService("HttpService") local function jest(n) local o = workspace:FindFirstChild(n) '
                     'return o ~= nil and o:GetAttribute("Wygenerowane") == true end '
                     'return H:JSONEncode({ bagno = jest("DzunglaPasGra"), mapa = workspace:FindFirstChild("DzunglaPas") ~= nil, '
                     'wskazowki = jest("WskazowkiGry"), inkubator = workspace:FindFirstChild("PetyProba") ~= nil and '
                     'workspace.PetyProba:FindFirstChild("%s") ~= nil })'),
    "edit_bagno": ('local H = game:GetService("HttpService") local function jest(n) local o = workspace:FindFirstChild(n) '
                   'return o ~= nil and o:GetAttribute("Wygenerowane") == true end '
                   'return H:JSONEncode({ bagno = jest("BagnoPasGra"), mapa = workspace:FindFirstChild("BagnoPas") ~= nil, '
                   'wskazowki = jest("WskazowkiGry"), inkubator = workspace:FindFirstChild("PetyProba") ~= nil and '
                   'workspace.PetyProba:FindFirstChild("%s") ~= nil })'),
}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def sprawdz_kod():
    """Bez Studio: każdy szablon z KOD (po podstawieniu zer) parsuje się w luau_mini."""
    import luau_mini as LM
    bledy = []
    for nazwa, szablon in KOD.items():
        kod = re.sub(r"%[sdf]", "0", szablon)
        if ("J(" in kod or "H:" in kod) and "local function J" not in kod:
            kod = J + kod
        try:
            LM.Parser(kod, nazwa, LM.Interpreter()).program()
        except LM.BladSkladni as e:
            bledy.append("%s: %s" % (nazwa, e))
    print("sprawdz: %d kawałków Luau, %s" % (len(KOD), "OK" if not bledy else "BŁĘDY:\n  " + "\n  ".join(bledy)))
    return 0 if not bledy else 1


def stoisko_zagrody(G):
    """Gdzie próba stawia gracza przed E Jagody (środek HumanoidRootPart). 26.11.2026: 2,5 st przed podpowiedzią Jagody,
    przodem do niej. Po przebudowie miasta 25.11 ok. 3 st od stoiska stoi jajko Pawła (Workspace/JajkoKorowePodglad,
    własna podpowiedź E „Kup jajko”, zasięg 12 st). Gdy podpowiedź Jagody stała jeszcze w starym miejscu (kontener
    MiasteczkoBazarGra zbudowany przed przebudową), E przed Jagodą kupowało jajko; przodem do Jagody jej podpowiedź
    wygrywa, z boku (1,5–3,5 st obok) — podpowiedź jajka."""
    ez, kz, pz = G["zagroda_e"], G["zagroda_kier"], G["zagroda_podpowiedz"]
    return (pz[0] + kz[0] * 2.5, ez[1] + 3.0, pz[2] + kz[2] * 2.5)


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
        sys.exit("Folder wyników leży w repozytorium (wyniki mogą zawierać nazwę konta) — podaj folder poza repo")
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    bez_zrzutow = "--bez-zrzutow" in argv
    bez_walki = "--bez-walki" in argv
    tylko_bagno = "--bagno" in argv or "--dzungla" in argv
    tylko_okno = "--okno" in argv                                  # 16.12.2026 D-292: okno Pets (O01–O08)
    tylko_zagroda = "--zagroda" in argv                            # 25.11.2026: zagroda daje Rybki (Z01–Z10)
    tylko_litosc = "--litosc" in argv                              # 20.12.2026 D-309: ukryta litość jajek (L01–L06)
    kraina_b = "dzungla" if "--dzungla" in argv else "bagno"      # biom próby jajka spoza lasu
    os.makedirs(wyj, exist_ok=True)
    os.makedirs(KLATKI, exist_ok=True)
    D = DP.dane_z_przypadkami()
    G = D["polozenia"]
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

    WYNIKI, LISTA = {}, []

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
                except Exception as e:  # noqa: BLE001 — Studio czasem nie odpowiada chwilę
                    if i == proby - 1:
                        raise
                    log("luau: ponawiam po błędzie:", str(e)[:200])
                    time.sleep(8)

        def js(kod, dm):
            w = json.loads(luau(J + kod, dm))
            return {} if w == [] else w

        ujecie = [None]   # (oko, cel) ostatniej kamery testu — zrzut ustawia je narzędziem (skrypty gry wracają do Custom)

        def zrzut(nazwa):
            if bez_zrzutow:
                return
            nie_usypiaj()
            a = {"capture_id": "pety_" + nazwa}
            if ujecie[0]:
                a["camera_position"] = list(ujecie[0][0])
                a["look_at_position"] = list(ujecie[0][1])
            r = call("screen_capture", a, timeout=150)
            if r["is_error"] or not r.get("images"):
                log("zrzut %s: BŁĄD %s" % (nazwa, r["text"][:120]))
                return
            dane = r["images"][0]
            if Image is not None:
                im = Image.open(io.BytesIO(dane)).convert("RGB")
                if im.width > 1280:
                    im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
                im.save(os.path.join(KLATKI, nazwa + ".jpg"), "JPEG", quality=85)
            else:
                with open(os.path.join(KLATKI, nazwa + ".png"), "wb") as f:
                    f.write(dane)
            log("zrzut", nazwa)

        def lua_lista(nazwy):
            return ", ".join('"%s"' % n for n in nazwy)

        def atr(*nazwy):
            return js(KOD["gracz_atr"] % lua_lista(nazwy), "Server")

        def kont(nazwa, atrybuty, dm="Server"):
            return js(KOD["kont_atr"] % (nazwa, lua_lista(atrybuty)), dm)

        def klient(argi):
            return js(KOD["klient"] % argi, "Client")

        def serwer(argi):
            return js(KOD["serwer"] % argi, "Server")

        def przestaw(p, patrz):
            luau(KOD["przestaw"] % (p[0], p[1], p[2], patrz[0], patrz[2]), "Server")

        def czekaj_na(warunek, limit, co=0.5):
            t0 = time.time()
            while time.time() - t0 < limit:
                w = warunek()
                if w:
                    return w
                time.sleep(co)
            return None

        def przytrzymaj_e():
            call("user_keyboard_input", {"datamodel_type": "Client", "actions": [
                {"action": "keyDown", "key_code": "E"},
                {"action": "wait", "wait_time_ms": 850},   # przytrzymanie E (opiekunka zagrody)
                {"action": "keyUp", "key_code": "E"}]})

        def nacisnij(klawisz):
            call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": klawisz}]})

        def kamera(oko, cel):
            # tylko ujęcie zrzutu (narzędzie screen_capture) — kamera gracza zostaje zwykła (E działa, pety widać)
            ujecie[0] = (tuple(oko), tuple(cel))

        def za_graczem(dal=9.0, wys=4.0, bok=3.0):
            p = js(KOD["pozycja"], "Server")
            kamera((p[0] - dal, p[1] + wys, p[2] + bok), (p[0] + 2.0, p[1] - 0.5, p[2]))

        def kamera_zwykla():
            ujecie[0] = None
            luau(KOD["kamera_zwykla"], "Client")

        JL = D["jajka"][0]
        # 26.11.2026: starych inkubatorów nie ma — gracz kupuje przy jajkach ze scenką Pawła; ich miejsce i przód czytamy
        # z modelu w Studio (jak swiat/jajka_biomow/testy/proba_play.py), stanowisko gracza 5 st przed jajem, twarzą do niego
        JAJKA_SWIAT = {"jajko_lesne": ("JajkoKorowePodglad", "Jajko korowe"),
                       "jajko_bagienne": ("JajkaBiomowPodglad", "Jajko Bagna"),
                       "jajko_dzungli": ("JajkaBiomowPodglad", "Jajko Dżungli")}

        def miejsce_jajka(jid, dm):
            k, m = JAJKA_SWIAT[jid]
            mj = js(KOD["jajko_swiat"] % (k, m), dm)
            if mj.get("brak"):
                return None
            pz = mj["przod"]
            n = math.hypot(pz[0], pz[1]) or 1.0
            return mj["p"], (pz[0] / n, pz[1] / n)

        mj0 = miejsce_jajka(JL["id"], "Edit")
        if not mj0:
            sys.exit("Brak leśnego jajka ze scenką (Workspace/JajkoKorowePodglad/Jajko korowe) — ta próba kupuje przy nim")
        gniazdo, kier = mj0
        stoi = (gniazdo[0] + kier[0] * 5.0, gniazdo[1] + 3.0, gniazdo[2] + kier[1] * 5.0)

        przelot_jajka = [False]

        def do_inkubatora():   # nazwa z czasów inkubatora: dziś stanowisko przy leśnym jajku ze scenką (miasto)
            luau(KOD["strumien"] % stoi, "Server")
            przestaw(stoi, gniazdo)
            time.sleep(1.2)
            # 7.12.2026: leśne jajko ze scenką stoi w prostokącie wejścia lasu (X ok. 1127, las od 1066), więc pierwsze
            # przestawienie to pierwsze wejście do lasu — gra przelot krainy (swiat/cutscenka_biomu, D-077; README:
            # „podpowiedzi E znikają na czas cutscenki”) i E przy jajku nic nie robi. Czekamy na koniec przelotu jak
            # w próbie Bagna (KOD „przelot” = przelot pasa, kotwica albo kamera nie Custom), potem stanowisko od nowa
            if not przelot_jajka[0]:
                przelot_jajka[0] = True
                czekaj_na(lambda: luau(KOD["przelot"] % "LasPasGra", "Client") == "true", 6, 0.4)
                czekaj_na(lambda: luau(KOD["przelot"] % "LasPasGra", "Client") == "false", 40, 1.0)
                przestaw(stoi, gniazdo)
                time.sleep(1.2)

        # Polana Przybycia lasu-pasa (dawne stanowisko jajka z mapy) — otwarta przestrzeń do marszu z petem
        _zl = DP._znaczniki("swiat/las_pas/krotki/znaczniki.json")
        polana = next(x["punkt_swiat"] for x in _zl["miejsca"] if x["id"] == "jajko")
        stoi_las = (polana[0] + 6.0, polana[1] + 3.0, polana[2])

        def otworz_scenke():
            # jak gracz: 5 kliknięć (spacja) otwiera jajo; klient petów czeka na koniec scenki (PokazWyklucia „koniec”)
            for _ in range(5):
                nacisnij("Space")
                time.sleep(0.8)
            return czekaj_na(lambda: not klient('"stan"').get("czekaNaScenke"), 40, 1.0)

        def oko_inkubatora(dal=11.0, wys=5.5, gn=None, kr=None, dy=0.0):
            # z boku (po stronie, na którą ląduje pet) — postać przy E nie zasłania jajka
            gn, kr = gn or gniazdo, kr or kier
            bok = (-kr[1], kr[0])
            return ((gn[0] + kr[0] * dal + bok[0] * 8.0, gn[1] + wys + dy, gn[2] + kr[1] * dal + bok[1] * 8.0),
                    (gn[0] + kr[0] * 2.0 + bok[0] * 1.5, gn[1] + 2.4 + dy, gn[2] + kr[1] * 2.0 + bok[1] * 1.5))

        # ---------------------------------------------------------------- jajko Bagna (--bagno)
        JB = next(j for j in D["jajka"] if j["kraina"] == kraina_b)
        KONT_B = {"bagno": "BagnoPasGra", "dzungla": "DzunglaPasGra"}[kraina_b]   # przelot kamery biomu
        PX = "b" if kraina_b == "bagno" else "dz"                                     # przedrostek zrzutów
        dy_b = 0.0
        gn_b, kier_b, stoi_b = gniazdo, kier, stoi      # nadpisuje proba_bagna() miejscem jajka biomu (Play, serwer)

        def do_inkubatora_bagna():   # stanowisko przy jajku biomu ze scenką
            luau(KOD["strumien"] % stoi_b, "Server")
            przestaw(stoi_b, gn_b)
            time.sleep(1.2)

        def proba_bagna():
            nonlocal gn_b, kier_b, stoi_b
            CB, KB, CL = JB["atrybuty"]["cena"], JB["atrybuty"]["kupione"], JL["atrybuty"]["cena"]
            eb = json.loads(luau(KOD["edit_" + kraina_b] % "Inkubator", "Server"))
            bi = js(KOD["bez_inkubatorow"], "Server")
            mjb = miejsce_jajka(JB["id"], "Server")
            zapisz("B_edit", {"pas": eb, "inkubatory": bi, "jajko": mjb})
            # ============================================================ B00 bez inkubatorów, jajko biomu stoi
            stare = [n for n in ("Inkubator", "InkubatorBagna", "InkubatorDzungli", "Punkty") if bi.get(n)]
            punkt("B00", not stare and mjb is not None and eb.get("bagno") is True,
                  "stare inkubatory w PetyProba: %s; jajko %s ze scenką: %s; biom: %s" % (
                      stare or "brak", JB["id"], "stoi" if mjb else "BRAK", eb))
            if not mjb:
                return
            gn_b, kier_b = mjb
            stoi_b = (gn_b[0] + kier_b[0] * 5.0, gn_b[1] + 3.0, gn_b[2] + kier_b[1] * 5.0)
            # ============================================================ B01 ceny, bez lokalnych jajek
            kl = klient('"stan"')
            st = serwer('"stan"')
            zapisz("B01", {"klient": kl, "serwer": st})
            punkt("B01", kl.get("lokalnychJajek") == 0 and (st.get("ceny") or {}).get(JB["id"]) == LP.cena(D, JB, 0)
                  and all((st.get("ceny") or {}).get(j["id"]) == LP.cena(D, j, 0) for j in D["jajka"]),
                  "lokalnych jajek %s, ceny %s" % (kl.get("lokalnychJajek"), st.get("ceny")))
            # ============================================================ B02 inkubator Bagna, brak Złota
            # wejście do Bagna wymaga pokonanego Strażnika lasu (serwer pasa cofa przed bramę) — haczyk jak w próbach
            # swiat/bagno_pas_gra/testy (otworzBrame); potem przelot kamery Bagna (podpowiedzi E w tym czasie nie działają)
            zapisz("B_brama", luau(KOD["otworz_brame"], "Server"))
            if kraina_b == "dzungla":   # Dżungla wpuszcza za Strażnikiem Topieli (DaneDzungli.wymaganie)
                zapisz("B_brama_bagna", luau(KOD["otworz_brame_bagna"], "Server"))
                luau(KOD["ustaw_atr"] % ("PokonalStraznikaBagna", "true"), "Server")
            luau(KOD["ustaw_atr"] % ("Gold", "0"), "Server")
            do_inkubatora_bagna()
            czekaj_na(lambda: luau(KOD["przelot"] % KONT_B, "Client") == "true", 6, 0.4)
            czekaj_na(lambda: luau(KOD["przelot"] % KONT_B, "Client") == "false", 40, 1.0)
            do_inkubatora_bagna()
            bok_b = (-kier_b[1], kier_b[0])
            kamera((gn_b[0] + kier_b[0] * 26.0 + bok_b[0] * 14.0, gn_b[1] + 13.0, gn_b[2] + kier_b[1] * 26.0 + bok_b[1] * 14.0),
                   (gn_b[0], gn_b[1] + 3.5, gn_b[2]))
            zrzut(PX + "01_jajko_z_daleka")
            kamera(*oko_inkubatora(dal=10.0, wys=9.0, gn=gn_b, kr=kier_b, dy=dy_b))
            nacisnij("E")                                 # podpowiedź jajka ze scenką: bez przytrzymania
            time.sleep(1.2)
            kl = klient('"stan"')
            odm = kont("PetyProba", ["OstatniaOdmowa"])
            po = atr("Gold", KB)
            zrzut(PX + "03_brak_zlota_bagno")
            zapisz("B02", {"klient": kl, "odmowa": odm, "po": po})
            # 7.12.2026: napisy petów po angielsku od 29.11 („…the egg costs N)”; Dziennik zmian „napisy po angielsku”)
            punkt("B02", odm.get("OstatniaOdmowa") == "za_malo" and ("costs %d" % LP.cena(D, JB, 0)) in str(kl.get("komunikat"))
                  and po.get("Gold") == 0, "komunikat %r, Gold %s" % (kl.get("komunikat"), po.get("Gold")))
            # ============================================================ B03 wskazówka „stać cię na jajko Bagna”
            luau(KOD["ustaw_atr"] % ("Gold", str(LP.cena(D, JB, 0))), "Server")
            kamera_zwykla()
            w3 = czekaj_na(lambda: (lambda w: w if w.get("krok") == "f_jajko_" + kraina_b else None)(
                js(KOD["wskazowka"], "Client")), 6, 0.5) or js(KOD["wskazowka"], "Client")
            zrzut(PX + "04_wskazowka_jajko_bagna")
            zapisz("B03", w3)
            zn = w3.get("znacznikNad")
            odl_zn = math.hypot(zn[0] - gn_b[0], zn[2] - gn_b[2]) if isinstance(zn, list) else None
            # Karol 18.12 (zadanie: regresja): podpowiedzi celu (Workspace/WskazowkiGry) zdjęte 17.12 („Wywal zupełnie te
            # GOALE”) — bez kontenera punkt „?” (nie dotyczy), nie BŁĄD
            punkt("B03", None if w3.get("brak") else (w3.get("krok") == "f_jajko_" + kraina_b and w3.get("cel") == "jajko"
                  and odl_zn is not None and odl_zn < 6.0), "nie dotyczy: brak Workspace/WskazowkiGry (podpowiedzi celu zdjęte 17.12)"
                  if w3.get("brak") else "krok %s (%r), kraina %s, jajko %s, kupione %s, znacznik %s st od jajka" % (
                      w3.get("krok"), w3.get("tekst"), w3.get("kraina"), w3.get("jajko"), w3.get("kupione"),
                      None if odl_zn is None else round(odl_zn, 1)))
            # ============================================================ B04 kupno prawdziwym E + wyklucie
            luau(KOD["ustaw_atr"] % ("Gold", "3000"), "Server")
            do_inkubatora_bagna()
            kamera(*oko_inkubatora(dal=10.0, wys=9.0, gn=gn_b, kr=kier_b, dy=dy_b))
            time.sleep(0.6)
            kl0 = klient('"stan"')
            nacisnij("E")
            time.sleep(1.2)
            zrzut(PX + "05_scenka_jajka")
            po4 = atr("Gold", "PetyLiczba", "PetAktywny", CB, KB, CL)
            mod4 = (serwer('"stan"') or {}).get("modyfikatory") or {}
            zapisz("B04", {"przed": kl0, "po": po4, "modyfikatory": mod4})
            g4 = po4.get("Gold")
            koniec4 = otworz_scenke()
            # zagroda nalicza Rybki także w trakcie punktu (pet za graczem nie stoi w zagrodzie, ale pety lasu mogą)
            punkt("B04", isinstance(g4, (int, float)) and 0 <= g4 - (3000 - LP.cena(D, JB, 0)) <= 5 and po4.get(KB) == 1
                  and po4.get(CB) == LP.cena(D, JB, 1) and po4.get(CL) == LP.cena(D, JL, 0)
                  and po4.get("PetAktywny") in JB["pula"] and bool(koniec4),
                  "E → Gold %s, pet %s, cena Bagna %s, cena lasu %s (bez zmian), scenka zamknięta %s" % (
                      g4, po4.get("PetAktywny"), po4.get(CB), po4.get(CL), bool(koniec4)))
            kamera_zwykla()
            # ============================================================ zakupy: komplet petów Bagna (haczyk)
            pety_b = list(JB["pula"])
            luau(KOD["ustaw_atr"] % ("Gold", "20000"), "Server")
            for r in (0.1, 0.6, 0.8, 0.9, 0.995):             # wymuszony los: każdy pet raz (test, nie gra)
                serwer('"zwolnij"')
                serwer('"kup", nil, "%s", %f' % (JB["id"], r))
                time.sleep(0.6)
            serwer('"zwolnij"')
            # ============================================================ B05 pięć petów Bagna w świecie
            baza = (gn_b[0] + kier_b[0] * 9.0, gn_b[1] + 0.6, gn_b[2] + kier_b[1] * 9.0)
            miejsca = {}
            for i, pid in enumerate(pety_b):
                o = (i - 2) * 3.6
                miejsca[pid] = (baza[0] + bok_b[0] * o, baza[1], baza[2] + bok_b[1] * o)
                klient('"pokaz", "%s", Vector3.new(%f, %f, %f)' % (pid, miejsca[pid][0], miejsca[pid][1], miejsca[pid][2]))
            time.sleep(1.0)
            kamera((baza[0] + kier_b[0] * 11.0, baza[1] + 4.0, baza[2] + kier_b[1] * 11.0), (baza[0], baza[1] + 1.2, baza[2]))
            zrzut(PX + "09_piec_petow_bagna")
            for pid in pety_b:
                m = miejsca[pid]
                kamera((m[0] + kier_b[0] * 4.6 + bok_b[0] * 1.2, m[1] + 2.0, m[2] + kier_b[1] * 4.6 + bok_b[1] * 1.2),
                       (m[0], m[1] + 1.0, m[2]))
                time.sleep(0.4)
                zrzut(PX + "10_pet_%s" % pid)
            klient('"pokaz_usun"')
            punkt("B05", None, "pięć petów Bagna — zrzuty b09_piec_petow_bagna i b10_pet_<id> do obejrzenia")
            # ============================================================ B06 każdy pet Bagna idzie za graczem
            kamera_zwykla()
            idzie = {}
            for i, pid in enumerate(pety_b):
                serwer('"wybierz", nil, "%s", true' % pid)    # haczyk: wybór bez podchodzenia do zagrody
                do_inkubatora_bagna()
                p0 = js(KOD["pozycja"], "Server")
                cel = (p0[0] + kier_b[0] * 8.0 + bok_b[0] * (6.0 - 3.0 * i), p0[1], p0[2] + kier_b[1] * 8.0 + bok_b[1] * (6.0 - 3.0 * i))
                call("character_navigation", {"datamodel_type": "Client", "x": cel[0], "y": cel[1], "z": cel[2]}, timeout=60)
                time.sleep(0.8)
                za_graczem()
                k6 = klient('"stan"')
                zrzut(PX + "11_idzie_za_graczem_%s" % pid)
                kamera_zwykla()
                idzie[pid] = {"mojPet": k6.get("mojPet"), "odleglosc": k6.get("odleglosc"), "klip": k6.get("klip")}
            zapisz("B06", idzie)
            punkt("B06", all(v["mojPet"] == k for k, v in idzie.items()),
                  "za graczem (pet wymuszony haczykiem): %s" % ", ".join(
                      "%s %s st %s" % (k, v["odleglosc"] and round(v["odleglosc"], 1), v["klip"]) for k, v in idzie.items()))
            # ============================================================ B07 napis wyklucia każdego peta Bagna
            napisy7 = {}
            for pid in pety_b:
                klient('"wyklucie", "%s", true' % pid)
                time.sleep(0.4)
                napisy7[pid] = klient('"stan"').get("komunikat")
            zapisz("B07", napisy7)
            punkt("B07", all(LP.pet(D, k)["nazwa"] in str(v) for k, v in napisy7.items()),
                  "napisy: %s" % ", ".join("%s → %r" % (k, v) for k, v in napisy7.items()))
            # ============================================================ B08 zagroda z dziesięcioma petami
            luau(KOD["ustaw_atr"] % ("Gold", "20000"), "Server")
            for r in (0.1, 0.6, 0.8, 0.9, 0.995):             # pięć leśnych (haczyk) — razem dziesięć petów
                serwer('"zwolnij"')
                serwer('"kup", nil, "%s", %f' % (JL["id"], r))
                time.sleep(0.6)
            serwer('"zwolnij"')
            serwer('"wybierz", nil, "%s", true' % JB["pula"][0])
            ez, kz = G["zagroda_e"], G["zagroda_kier"]
            stoi_z = stoisko_zagrody(G)
            przestaw(stoi_z, (ez[0] - kz[0] * 5, 0, ez[2] - kz[2] * 5))
            # lista mogła przyjść wcześniej (wybór peta) — czekamy też, aż pety staną na miejscach zagrody
            # od 25.11 (zagroda daje Rybki) na miejscach stoją tylko pety W ZAGRODZIE (na starcie 2 miejsca), nie ≥ 5
            def stoi8(k):
                n = len((k.get("zagroda") or {}).get("stoja") or [])
                return n >= 1 and k.get("petyWZagrodzie") == min(n, k.get("miejscNaMapie") or 0)
            k8 = czekaj_na(lambda: (lambda k: k if (k.get("wiersze") or 0) >= 10 and stoi8(k)
                                    else None)(klient('"stan"')), 15, 0.5) or klient('"stan"')
            kamera((ez[0] + kz[0] * 14.0, ez[1] + 9.0, ez[2] + kz[2] * 14.0), (ez[0] - kz[0] * 3.0, ez[1], ez[2] - kz[2] * 3.0))
            zrzut(PX + "13_zagroda_dziesiec")
            tb = G["zagroda_tablica"]
            kamera((tb[0] + kz[0] * 7.0, tb[1] + 3.6, tb[2] + kz[2] * 7.0), (tb[0], tb[1] + 3.4, tb[2]))
            zrzut(PX + "14_tablica_zagrody_dwa_jajka")
            kamera_zwykla()
            przestaw(stoi_z, (ez[0] - kz[0] * 5, 0, ez[2] - kz[2] * 5))
            time.sleep(1.0)
            przytrzymaj_e()                                   # E opiekunki → OknoMiejsca
            okno = czekaj_na(lambda: luau(KOD["okno_otwarte"], "Client") == "true", 5, 0.4)
            time.sleep(0.8)
            zrzut(PX + "15_okno_dziesiec_petow")
            luau(KOD["przewin_okno"] % 5000, "Client")
            time.sleep(0.5)
            zrzut(PX + "16_okno_przewiniete")
            zapisz("B08", {"klient": k8, "okno": bool(okno)})
            punkt("B08", bool(okno) == OKNO and (k8.get("wiersze") or 0) == 10 and stoi8(k8),
                  "wierszy %s, pety na miejscach %s (w zagrodzie %s), okno po E %s" % (
                      k8.get("wiersze"), k8.get("petyWZagrodzie"), len((k8.get("zagroda") or {}).get("stoja") or []), bool(okno)))
            # ============================================================ B09 wybór peta Bagna z okna
            klient('"wybierz", "%s"' % JB["pula"][-1])
            time.sleep(1.5)
            a9 = atr("PetAktywny")
            zrzut(PX + "17_okno_po_wyborze_bagna")
            klient('"zamknij"')
            time.sleep(1.5)
            # 11.12.2026 (regresja): w Dżungli w tym miejscu potrafi ruszyć przelot krainy (pierwsze wejście) — kamera
            # Scriptable ponad 1000 st od kota, pety schowane na czas scenki; czekamy na koniec przelotu (do 40 s)
            czekaj_na(lambda: luau('local cb = workspace:FindFirstChild("CutscenkaBiomu") return tostring(workspace.'
                                   'CurrentCamera.CameraType == Enum.CameraType.Custom and not (cb and '
                                   'cb:GetAttribute("KlientTrwa")))', "Client") == "true", 40, 0.5)
            k9 = czekaj_na(lambda: (lambda k: k if k.get("mojPet") else None)(klient('"stan"')), 5, 0.5) or klient('"stan"')
            # 7.12.2026: diagnoza bez zmiany warunku — przy BŁĘDZIE widać, czemu klient nie pokazuje peta (ukryte, okno, kamera)
            k9d = {} if k9.get("mojPet") else js(KOD["diag_b09"], "Client")
            zapisz("B09", {"atrybut": a9, "klient": k9, "diagnoza": k9d})
            punkt("B09", a9.get("PetAktywny") == JB["pula"][-1] and k9.get("mojPet") == JB["pula"][-1],
                  "aktywny %s, za graczem %s%s" % (a9.get("PetAktywny"), k9.get("mojPet"), "" if k9.get("mojPet") else
                                                  "; klient: towarzysze %s, ukryte %s, okno %s, wylega %s, czeka %s; %s" % (
                                                      k9.get("towarzysze"), k9.get("ukryte"), k9.get("okno"),
                                                      k9.get("wylegaSie"), k9.get("czekaNaScenke"),
                                                      {x: k9d.get(x) for x in ("kamera", "odl_kamery", "ekrany")})))

        # ---------------------------------------------------------------- zagroda daje Rybki (--zagroda, 25.11.2026)
        def proba_zagrody():
            Z = D["zagroda"]
            ez, kz = G["zagroda_e"], G["zagroda_kier"]
            stoi_z = stoisko_zagrody(G)

            def przy_zagrodzie():
                przestaw(stoi_z, (ez[0] - kz[0] * 5, 0, ez[2] - kz[2] * 5))
                time.sleep(1.0)

            def zagroda():
                return serwer('"zagroda"')

            # ================================================================ Z01
            luau(KOD["ustaw_atr"] % ("Gold", "5000"), "Server")
            for r in (0.0, 0.95, 0.99):                       # Żołędziak (za graczem), Świetlikówka, Jelonek Gaju
                serwer('"zwolnij"')
                serwer('"kup", nil, "%s", %f' % (JL["id"], r))
                time.sleep(0.6)
            serwer('"zwolnij"')
            z1 = zagroda()
            st1 = z1.get("stan") or {}
            zapisz("Z01", z1)
            punkt("Z01", st1.get("stoja") == ["jelonek_gaju", "swietlikowka"] and st1.get("miejsc") == Z["poziomy"][0]["miejsc"]
                  and z1.get("wczytany") is True, "w zagrodzie %s, miejsc %s, %s" % (st1.get("stoja"), st1.get("miejsc"),
                                                                                    st1.get("opis")))
            # ================================================================ Z02 naliczanie
            s = st1.get("stawka_s") or 0
            przed, t0 = atr("Gold").get("Gold") or 0, time.time()
            time.sleep(Z["tik_s"] * 4 + 2)
            po, t1 = atr("Gold").get("Gold") or 0, time.time()
            dl = (t1 - t0)
            lo, hi = int(s * (dl - 2 * Z["tik_s"])), int(s * (dl + Z["tik_s"])) + 1
            licz = kont("PetyProba", ["LicznikPrzychodow", "OstatniPrzychod"])
            zapisz("Z02", {"przed": przed, "po": po, "sekund": dl, "stawka_s": s, "licznik": licz})
            punkt("Z02", lo <= po - przed <= hi and (licz.get("LicznikPrzychodow") or 0) > 0,
                  "Gold %s → %s (+%s w %.0f s, oczekiwane %d…%d), licznik %s" % (przed, po, po - przed, dl, lo, hi,
                                                                                licz.get("LicznikPrzychodow")))
            # ================================================================ Z03 „+N” przy zagrodzie
            przy_zagrodzie()
            k0 = klient('"stan"')
            k3 = czekaj_na(lambda: (lambda k: k if (k.get("plusow") or 0) > (k0.get("plusow") or 0) else None)(
                klient('"stan"')), Z["tik_s"] * 4, 0.3) or {}
            kamera((ez[0] + kz[0] * 14.0, ez[1] + 9.0, ez[2] + kz[2] * 14.0), (ez[0] - kz[0] * 3.0, ez[1], ez[2] - kz[2] * 3.0))
            zrzut("z03_plus_przy_zagrodzie")
            punkt("Z03", bool(k3) and k3.get("bliskoZagrody") is True, "plusów %s → %s, ostatni +%s" % (
                k0.get("plusow"), k3.get("plusow"), k3.get("ostatniPlus")))
            # ================================================================ Z04 pety na znacznikach
            k4 = klient('"stan"')
            n_st = len((k4.get("zagroda") or {}).get("stoja") or [])
            zapisz("Z04", k4)
            punkt("Z04", k4.get("petyWZagrodzie") == min(n_st, k4.get("miejscNaMapie") or 0) and n_st > 0,
                  "modeli w zagrodzie %s, stoi %s, znaczników na mapie %s" % (k4.get("petyWZagrodzie"), n_st,
                                                                             k4.get("miejscNaMapie")))
            zrzut("z04_pety_w_zagrodzie")
            # ================================================================ Z10 pety chodzą luzem po wybiegu
            probki, t10 = [], time.time()
            while time.time() - t10 < 14.0:
                probki.append((klient('"stan"') or {}))
                time.sleep(0.5)
            start, droga, poza, rozjazd, marszow, chodow, najblizej = {}, {}, 0, 0.0, 0, 0, None
            for k in probki:
                pety = k.get("petyWybiegu") or []
                for p in pety:
                    poza += 1 if abs(p["a"]) > 1.02 or abs(p["b"]) > 1.02 else 0
                    rozjazd = max(rozjazd, math.hypot(p["kx"] - p["x"], p["kz"] - p["z"]))
                    start.setdefault(p["id"], (p["x"], p["z"]))
                    droga[p["id"]] = max(droga.get(p["id"], 0.0),
                                         math.hypot(p["x"] - start[p["id"]][0], p["z"] - start[p["id"]][1]))
                    if p["idzie"]:
                        marszow += 1
                        chodow += 1 if p["klip"] == "chod" else 0
                for i in range(len(pety)):
                    for j in range(i + 1, len(pety)):
                        d = math.hypot(pety[i]["x"] - pety[j]["x"], pety[i]["z"] - pety[j]["z"])
                        najblizej = d if najblizej is None else min(najblizej, d)
            czynny = bool(probki) and all(k.get("wybieg") is True for k in probki)
            zapisz("Z10", {"probek": len(probki), "czynny": czynny, "droga": droga, "poza": poza, "rozjazd": rozjazd,
                           "marszow": marszow, "chodow": chodow, "najblizej": najblizej,
                           "ostatnia": (probki[-1].get("petyWybiegu") if probki else None)})
            zrzut("z10_pety_luzem")
            punkt("Z10", czynny and len(droga) == n_st and poza == 0 and rozjazd <= 1.0
                  # 26.11.2026: przy dwóch petach próbek marszu jest kilkanaście — pojedyncza próbka z początku kroku
                  # (klip jeszcze nie ruszył) zrzucała wynik pod 90%; przy małej próbie dopuszczamy dwie takie próbki
                  and max(droga.values() or [0.0]) >= 2.0 and marszow > 0
                  and (chodow >= 0.9 * marszow or (marszow < 30 and marszow - chodow <= 2)),
                  "petów %d z %d, najdłuższa droga %.1f st, poza wybiegiem %d próbek, model od spaceru najwyżej %.2f st, "
                  "klip chodu w %d z %d próbek marszu, najbliżej siebie %s st" % (
                      len(droga), n_st, max(droga.values() or [0.0]), poza, rozjazd, chodow, marszow,
                      ("%.1f" % najblizej) if najblizej is not None else "—"))
            kamera_zwykla()
            # ================================================================ Z05 okno z wierszem zagrody
            przy_zagrodzie()
            przytrzymaj_e()                                   # E opiekunki → OknoMiejsca
            okno = czekaj_na(lambda: luau(KOD["okno_otwarte"], "Client") == "true", 5, 0.4)
            time.sleep(0.8)
            k5 = klient('"stan"')
            zrzut("z05_okno_zagrody")
            punkt("Z05", bool(okno) == OKNO and (k5.get("wierszZagrodyWOknie") is True or not OKNO),
                  "okno %s, wiersz zagrody %s" % (
                bool(okno), k5.get("wierszZagrodyWOknie")))
            # ================================================================ Z06 ulepszenie bez Rybek
            # 10.12.2026: zagroda ma jeden poziom (5 miejsc, bez ulepszeń — ustawienia „zagroda.poziomy”); punkty o
            # ulepszeniu nie dotyczą, a odwołanie do drugiego poziomu przerywało całą próbę
            if len(Z["poziomy"]) < 2:
                punkt("Z06", None, "nie dotyczy: zagroda ma jeden poziom (%d miejsc), ulepszeń nie ma" % Z["poziomy"][0]["miejsc"])
                punkt("Z07", None, "nie dotyczy: zagroda ma jeden poziom (%d miejsc), ulepszeń nie ma" % Z["poziomy"][0]["miejsc"])
            else:
                luau(KOD["ustaw_atr"] % ("Gold", "0"), "Server")
                t6 = time.time()
                time.sleep(0.4)
                klient('"ulepsz"')
                time.sleep(1.0)
                odm = kont("PetyProba", ["OstatniaOdmowa"])
                k6 = klient('"stan"')
                g6 = atr("Gold").get("Gold")
                c6 = Z["poziomy"][1]["cena"]  # 26.11 (Rybki, D-146): pełny napis z odmianą, nie samo „Brakuje”
                # odmowa nic nie zabiera (napis „masz 0”); zagroda nalicza dalej w trakcie punktu (26.11: raz Gold 1) —
                # dopuszczalne Rybki z tików od ustawienia Gold, jak w Z07
                g6_hi = int(((zagroda().get("stan") or {}).get("stawka_s") or 0) * (time.time() - t6 + Z["tik_s"])) + 1
                punkt("Z06", odm.get("OstatniaOdmowa") == "za_malo" and isinstance(g6, (int, float)) and 0 <= g6 <= g6_hi
                      and str(k6.get("komunikat")) == LP.tekst_braku_ulepszenia(D, c6, 0, c6),
                      "odmowa %s, napis %r, Gold %s (oczekiwane 0…%d)" % (odm.get("OstatniaOdmowa"), k6.get("komunikat"),
                                                                         g6, g6_hi))
                # ================================================================ Z07 ulepszenie za Rybki
                cena = Z["poziomy"][1]["cena"]
                luau(KOD["ustaw_atr"] % ("Gold", str(cena + 50)), "Server")
                t7 = time.time()
                time.sleep(0.6)
                klient('"ulepsz"')
                time.sleep(1.2)
                z7 = (zagroda().get("stan") or {})
                g7 = atr("Gold").get("Gold")
                # zagroda nalicza dalej w trakcie punktu (26.11: raz było 51) — dopuszczalne Rybki z tików od ustawienia Gold
                g7_hi = 50 + int((z7.get("stawka_s") or 0) * (time.time() - t7 + Z["tik_s"])) + 1
                k7 = klient('"stan"')
                zrzut("z07_okno_po_ulepszeniu")
                zapisz("Z07", {"stan": z7, "gold": g7, "komunikat": k7.get("komunikat")})
                punkt("Z07", z7.get("miejsc") == Z["poziomy"][1]["miejsc"] and isinstance(g7, (int, float)) and 50 <= g7 <= g7_hi,
                      "miejsc %s, Gold %s (oczekiwane 50…%d), napis %r" % (z7.get("miejsc"), g7, g7_hi, k7.get("komunikat")))
            # ================================================================ Z08 „Z zagrody” i „Najrzadsze”
            time.sleep(0.4)
            klient('"z_zagrody", "swietlikowka"')
            time.sleep(1.0)
            z8 = (zagroda().get("stan") or {})
            time.sleep(0.4)
            klient('"najrzadsze"')
            time.sleep(1.0)
            z8b = (zagroda().get("stan") or {})
            punkt("Z08", "swietlikowka" not in (z8.get("stoja") or []) and z8.get("reczny") is True
                  and "swietlikowka" in (z8b.get("stoja") or []) and z8b.get("reczny") is False,
                  "po „Z zagrody” %s (ręczny %s), po „Najrzadsze” %s" % (z8.get("stoja"), z8.get("reczny"), z8b.get("stoja")))
            # ================================================================ Z09 pet za graczem nie stoi w zagrodzie
            time.sleep(0.4)
            klient('"wybierz", "jelonek_gaju"')
            time.sleep(1.5)
            z9 = (zagroda().get("stan") or {})
            a9 = atr("PetAktywny")
            klient('"zamknij"')
            punkt("Z09", a9.get("PetAktywny") == "jelonek_gaju" and "jelonek_gaju" not in (z9.get("stoja") or [])
                  and "zoledziak" in (z9.get("stoja") or []), "aktywny %s, w zagrodzie %s" % (a9.get("PetAktywny"),
                                                                                             z9.get("stoja")))
            # ================================================================ Z11 pełna zagroda: pety luzem
            MIEJSC = Z["poziomy"][-1]["miejsc"]              # 11.12.2026: pełna zagroda = miejsca z ustawień (dziś 5)
            luau(KOD["ustaw_atr"] % ("Gold", "90000"), "Server")
            for jajko, r in ((JL, 0.6), (JL, 0.8), (JB, 0.1), (JB, 0.6), (JB, 0.8), (JB, 0.9), (JB, 0.995)):
                serwer('"zwolnij"')
                serwer('"kup", nil, "%s", %f' % (jajko["id"], r))
                time.sleep(0.6)
            serwer('"zwolnij"')
            for _ in range(max(0, len(Z["poziomy"]) - 1)):    # do najwyższego poziomu (przy jednym poziomie nic)
                serwer('"ulepsz"')
                time.sleep(0.6)
            klient('"najrzadsze"')
            time.sleep(1.0)
            przy_zagrodzie()
            # okno PETS Pawła (otwarte przez E w Z05) zasłania zagrodę — zamknięcie prawdziwym kliknięciem w X
            otwarte_pets = ('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("OknoPetow") '
                            'return tostring(g ~= nil and g.Enabled)')
            if luau(otwarte_pets, "Client") == "true":
                call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                    {"action": "moveTo", "instance_path": "LocalPlayer.PlayerGui.OknoPetow.Panel.CloseButton"},
                    {"action": "mouseButtonClick", "mouse_button": "left"}]})
                time.sleep(0.6)
                log("okno PETS po kliknięciu X otwarte:", luau(otwarte_pets, "Client"))
            z11 = (zagroda().get("stan") or {})
            n11 = len(z11.get("stoja") or [])
            czekaj_na(lambda: (klient('"stan"') or {}).get("petyWZagrodzie") == min(n11, MIEJSC), 12, 0.5)
            sr = (G.get("wybieg") or {}).get("srodek") or ez
            kxz = (kz[2], 0.0, -kz[0])                        # w bok zagrody; ujęcie zza tylnego płotu, z ukosa (łapa-szyld
            # nad bramką zasłania wybieg od strony uliczki)
            kamera((sr[0] - kz[0] * 15.0 + kxz[0] * 7.0, sr[1] + 17.0, sr[2] - kz[2] * 15.0 + kxz[2] * 7.0),
                   (sr[0] + kz[0] * 1.5, sr[1], sr[2] + kz[2] * 1.5))
            probki, t11, zrzutow = [], time.time(), 0
            while time.time() - t11 < 36.0:
                probki.append(klient('"stan"') or {})
                if zrzutow < 3 and time.time() - t11 >= (4.0, 16.0, 28.0)[zrzutow]:
                    zrzutow += 1
                    zrzut("z11_pelna_zagroda_%d" % zrzutow)
                time.sleep(0.5)
            start, droga, poza, najblizej, marszow, chodow, w_marszu = {}, {}, 0, None, 0, 0, []
            para = None                                       # 11.12.2026: która para i w której próbce stała najbliżej
            for nr_probki, k in enumerate(probki):
                pety = k.get("petyWybiegu") or []
                w_marszu.append(sum(1 for q in pety if q["idzie"]))
                for q in pety:
                    poza += 1 if abs(q["a"]) > 1.02 or abs(q["b"]) > 1.02 else 0
                    start.setdefault(q["id"], (q["x"], q["z"]))
                    droga[q["id"]] = max(droga.get(q["id"], 0.0),
                                         math.hypot(q["x"] - start[q["id"]][0], q["z"] - start[q["id"]][1]))
                    if q["idzie"]:
                        marszow += 1
                        chodow += 1 if q["klip"] == "chod" else 0
                for i in range(len(pety)):
                    for j in range(i + 1, len(pety)):
                        d = math.hypot(pety[i]["x"] - pety[j]["x"], pety[i]["z"] - pety[j]["z"])
                        if najblizej is None or d < najblizej:
                            najblizej = d
                            para = {"probka": nr_probki, "petow_w_probce": len(pety), "a": pety[i], "b": pety[j]}
            ruszylo = sum(1 for v in droga.values() if v >= 2.0)
            zapisz("Z11", {"stoja": z11.get("stoja"), "miejsc": z11.get("miejsc"), "probek": len(probki), "droga": droga,
                           "poza": poza, "najblizej": najblizej, "para": para, "marszow": marszow, "chodow": chodow,
                           "petow_w_probkach": [len(k.get("petyWybiegu") or []) for k in probki],
                           "w_marszu": w_marszu, "ostatnia": (probki[-1].get("petyWybiegu") if probki else None)})
            kamera_zwykla()
            punkt("Z11", n11 == MIEJSC and len(droga) == MIEJSC and poza == 0 and najblizej is not None and najblizej >= 1.5
                  and ruszylo >= math.ceil(0.75 * MIEJSC) and marszow > 0 and chodow >= 0.9 * marszow,
                  "w zagrodzie %d (miejsc %s), modeli %d, ruszyło %d z %d, poza wybiegiem %d próbek, najbliżej siebie %s st, "
                  "naraz w marszu średnio %.1f (najwyżej %d), klip chodu w %d z %d próbek marszu" % (
                      n11, z11.get("miejsc"), len(droga), ruszylo, len(droga), poza,
                      ("%.1f" % najblizej) if najblizej is not None else "—",
                      (sum(w_marszu) / float(len(w_marszu))) if w_marszu else 0.0, max(w_marszu or [0]), chodow, marszow))
            # ================================================================ Z12–Z15 sprzedaż petów (26.11.2026)
            SP = D["sprzedaz"]
            serwer('"zwolnij"')
            for r in (0.0, 0.0):                              # dwie kopie Żołędziaka więcej (haczyk)
                serwer('"kup", nil, "%s", %f' % (JL["id"], r))
                serwer('"zwolnij"')
            serwer('"wybierz", nil, "zoledziak", true')
            okno12 = js(KOD["okno_pets"] % '"stan"', "Client")
            bi = js(KOD["bez_inkubatorow"], "Server")
            wiersze12 = {x["pet"]: x for x in (okno12.get("pety") or [])}
            z12 = wiersze12.get("zoledziak") or {}
            zapisz("Z12", {"okno": okno12, "zdalne": bi})
            punkt("Z12", bi.get("sprzedaz") is True and z12.get("rybki") == LP.rybki_tekst(LP.stawka(D, "zoledziak"))
                  and z12.get("sprzedaz") == LP.cena_sprzedazy(D, "zoledziak")
                  and any(x.get("wZagrodzie") for x in wiersze12.values()),
                  "SprzedajPety %s; Żołędziak: %s, cena kopii %s, kopii %s; w zagrodzie: %s" % (
                      bi.get("sprzedaz"), z12.get("rybki"), z12.get("sprzedaz"), z12.get("kopie"),
                      [k for k, x in wiersze12.items() if x.get("wZagrodzie")]))
            stoja12 = ((serwer('"zagroda"') or {}).get("stan") or {}).get("stoja") or []
            poza = [k for k in wiersze12 if k not in stoja12 and k != "zoledziak"]
            przed13 = atr("Gold", "PetyLiczba")
            n_z = (z12.get("kopie") or 1) - 1
            lista13 = '{ { pet = "zoledziak", ile = %d }%s }' % (n_z, (', { pet = "%s", ile = 1 }' % poza[0]) if poza else "")
            w13 = js(KOD["okno_pets"] % ('"sprzedaj", ' + lista13), "Client")
            po13 = atr("Gold", "PetyLiczba", "PetAktywny")
            spr = w13.get("sprzedaz") or {}
            suma13 = n_z * LP.cena_sprzedazy(D, "zoledziak") + (LP.cena_sprzedazy(D, poza[0]) if poza else 0)
            sztuk13 = n_z + (1 if poza else 0)
            zapisz("Z13", {"lista": lista13, "odpowiedz": w13, "przed": przed13, "po": po13})
            dz = (po13.get("Gold") or 0) - (przed13.get("Gold") or 0)
            punkt("Z13", spr.get("ok") is True and spr.get("suma") == suma13 and suma13 <= dz <= suma13 + 10
                  and po13.get("PetyLiczba") == (przed13.get("PetyLiczba") or 0) - sztuk13 and po13.get("PetAktywny") == "zoledziak"
                  and str(w13.get("tekst") or "").startswith("Sold %d pet" % sztuk13),
                  "sprzedano %s za %s (oczekiwane %d za %d), Gold +%s, pety %s → %s, napis %r" % (
                      spr.get("sztuk"), spr.get("suma"), sztuk13, suma13, dz, przed13.get("PetyLiczba"),
                      po13.get("PetyLiczba"), w13.get("tekst")))
            time.sleep(SP["odstep_s"] + 0.2)
            przed14 = atr("Gold", "PetyLiczba")
            lista14 = '{ "zoledziak"%s }' % ((', "%s"' % stoja12[0]) if stoja12 else "")
            w14 = serwer('"sprzedaj", nil, %s' % lista14)
            po14 = atr("Gold", "PetyLiczba")
            powody14 = [(x.get("pet"), x.get("powod")) for x in (w14.get("wyniki") or [])]
            zapisz("Z14", {"odpowiedz": w14, "przed": przed14, "po": po14})
            punkt("Z14", w14.get("ok") is False and ("zoledziak", "aktywny") in powody14
                  and (not stoja12 or (stoja12[0], "w_zagrodzie") in powody14)
                  and po14.get("PetyLiczba") == przed14.get("PetyLiczba"),
                  "odmowy %s, pety %s → %s, tekst %r" % (powody14, przed14.get("PetyLiczba"), po14.get("PetyLiczba"),
                                                       w14.get("tekst")))
            w15 = serwer('"sprzedaj", nil, { "zoledziak" }')
            licz = kont("PetyProba", ["LicznikSprzedazy", "OstatniaSprzedaz"])
            zapisz("Z15", {"odpowiedz": w15, "licznik": licz})
            punkt("Z15", w15.get("powod") == "za_szybko" and (licz.get("LicznikSprzedazy") or 0) >= 1,
                  "druga prośba od razu: %s; LicznikSprzedazy %s" % (w15.get("powod"), licz.get("LicznikSprzedazy")))

        # ================================================================ O01–O08 okno Pets (D-292, Karol 16.12)
        OKNO_KL = ('local P = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("OknoPetow") '
                   'local pan = P and P:FindFirstChild("Panel") local o = { otwarte = P ~= nil and P.Enabled and pan ~= nil and pan.Visible } '
                   'if not pan then return H:JSONEncode(o) end local k = pan.Card local eb = k:FindFirstChild("EquipButton") '
                   'local lb = eb and eb:FindFirstChild("Label") o.guzik = eb and eb.Visible and lb and lb.Text or false '
                   'local pen = k:FindFirstChild("Pen") o.pen = pen and pen:FindFirstChild("Text") and pen.Text.Text '
                   'o.wykrzykniki = {} for _, c in pan.Backpack:GetChildren() do local t = c:FindFirstChild("Tile") '
                   'local g = t and t:FindFirstChild("GotowyMerge") if g and g.Visible then table.insert(o.wykrzykniki, c.Name) end end '
                   'o.duch = pan.Parent:FindFirstChild("PetGhost", true) ~= nil return H:JSONEncode(o)')
        SCIEZKA = "LocalPlayer.PlayerGui.OknoPetow.Panel."

        def mysz(akcje):
            r = call("user_mouse_input", {"datamodel_type": "Client", "actions": akcje})
            return not r["is_error"]

        def klik_okna(sciezka):
            return mysz([{"action": "moveTo", "instance_path": SCIEZKA + sciezka}, {"action": "wait", "wait_time_ms": 120},
                         {"action": "mouseButtonClick", "mouse_button": "left"}])

        def przeciagnij(z, do):
            return mysz([{"action": "moveTo", "instance_path": SCIEZKA + z}, {"action": "wait", "wait_time_ms": 150},
                         {"action": "mouseButtonDown", "mouse_button": "left"}, {"action": "wait", "wait_time_ms": 150},
                         {"action": "moveTo", "instance_path": SCIEZKA + do}, {"action": "wait", "wait_time_ms": 250},
                         {"action": "mouseButtonUp", "mouse_button": "left"}])

        def proba_litosci():
            """D-309 (Karol 20.12.2026): ukryta litość na legendarnego peta — L01–L06 (lista w nagłówku pliku)."""
            las, bagno = D["jajka"][0], D["jajka"][1]
            leg = las["pula"][-1]

            def kup_hakiem(jj, r):
                serwer('"zwolnij"')
                w = serwer('"kup", nil, "%s", %s' % (jj["id"], repr(float(r))))
                serwer('"zwolnij"')
                return w

            # ================================================================ L01
            l1 = serwer('"litosc"')
            zapisz("L01", l1)
            punkt("L01", l1 == {}, "licznik litości świeżego gracza próby: %s (ma być pusty)" % l1)
            # ================================================================ L02
            luau(KOD["ustaw_atr"] % ("Gold", "100000"), "Server")
            wyn = [kup_hakiem(jj, r).get("pet") for jj, r in ((las, 0.1), (bagno, 0.1), (las, 0.6))]
            l2 = serwer('"litosc"')
            zapisz("L02", {"pety": wyn, "licznik": l2})
            punkt("L02", wyn == [las["pula"][0], bagno["pula"][0], las["pula"][1]] and l2 == {las["id"]: 2, bagno["id"]: 1},
                  "pety %s, licznik %s (ma być las 2, Bagno 1)" % (wyn, l2))
            # ================================================================ L03
            pk = js(KOD["pakiet_petow"] % D["zagroda"]["pakiet_danych"], "Server")
            zapisz("L03", pk)
            punkt("L03", pk.get("litosc") == l2, "pakiet zapisu %s → litosc %s" % (D["zagroda"]["pakiet_danych"],
                                                                              pk.get("litosc")))
            # ================================================================ L04
            dl = LP.litosc(D, las)["od"] + 30
            ust = serwer('"litosc", nil, { %s = %d, %s = 1 }' % (las["id"], dl, bagno["id"]))
            w4 = kup_hakiem(las, 0.4)
            l4 = serwer('"litosc"')
            zapisz("L04", {"ustawiony": ust, "zakup": w4, "licznik": l4})
            punkt("L04", ust == {las["id"]: dl, bagno["id"]: 1} and w4.get("pet") == leg
                  and LP.losuj(D, las, 0.4) == las["pula"][0] and l4 == {bagno["id"]: 1},
                  "licznik lasu %d, r = 0,4 → %s (bez litości byłby %s), licznik po: %s" % (
                      dl, w4.get("pet"), LP.losuj(D, las, 0.4), l4))
            # ================================================================ L05
            inf = js(KOD["info_jajka"] % las["id"], "Client")
            sz = {x.get("pet"): x.get("szansa") for x in (inf.get("szanse") or [])}
            oczek = {s["pet"]: s["szansa"] for s in las["szanse"]}
            st5 = serwer('"stan"')
            zapisz("L05", {"info": inf, "stan_klucze": sorted(st5)})
            punkt("L05", bool(sz) and all(abs((sz.get(p) or -1) - v) < 1e-9 for p, v in oczek.items())
                  and "litosc" not in json.dumps(inf) and "litosc" not in st5,
                  "karta jajka: %s (bazowe: legendarny %s, pospolity %s); „stan” bez licznika: %s" % (
                      sz, LP.procent(oczek[leg]), LP.procent(oczek[las["pula"][0]]), "litosc" not in st5))
            # ================================================================ L06
            serwer('"litosc", nil, {}')
            przed = (serwer('"stan"').get("pety") or {}).get("kopie") or {}
            n_przed = (kont("PetyProba", ["LicznikZakupow"]) or {}).get("LicznikZakupow") or 0
            luau(KOD["ustaw_atr"] % ("ST_EggMulti", "2"), "Server")
            do_inkubatora()
            kamera(*oko_inkubatora())
            nacisnij("E")
            time.sleep(2.0)
            n_po = (kont("PetyProba", ["LicznikZakupow"]) or {}).get("LicznikZakupow") or 0
            otworz_scenke()
            zrzut("l06_litosc_triple_hatch")
            po = (serwer('"stan"').get("pety") or {}).get("kopie") or {}
            l6 = serwer('"litosc"')
            luau(KOD["ustaw_atr"] % ("ST_EggMulti", "nil"), "Server")
            ile = int(n_po) - int(n_przed)

            def kop(t, p):
                v = t.get(p)
                return v.get("kopie", 0) if isinstance(v, dict) else (v or 0)
            nowe_leg = kop(po, leg) - kop(przed, leg)
            ok6 = ile == 3 and (l6 == {las["id"]: 3} if nowe_leg == 0 else (l6.get(las["id"], 0) <= 2))
            zapisz("L06", {"zakupow": ile, "legendarnych": nowe_leg, "licznik": l6})
            punkt("L06", ok6, "Triple Hatch: %d jajek, nowych legendarnych %d, licznik lasu %s (bez legendarnego ma być 3)"
                  % (ile, nowe_leg, l6))

        def proba_okna():
            """D-292: płatne łączenie (Rybki), wykrzyknik Wykrzyknik_Pety, premia drugiego peta, przeciąganie na miejsca."""
            PET = "mchowy_slimak"

            def okno_rf(argi):
                return js(KOD["okno_pets"] % argi, "Client")

            def kom(wiersze, pid):
                ids = [x.get("pet") for x in wiersze]
                return "Backpack.Pet%02d" % (ids.index(pid) + 1) if pid in ids else None

            luau(KOD["ustaw_atr"] % ("Gold", 10 ** 6), "Server")
            time.sleep(0.3)
            for r in (0.6, 0.6, 0.6, 0.0):                       # 3× Mchowy Ślimak + Żołędziak (drugi pet do przeciągania)
                serwer('"zwolnij"')
                serwer('"kup", nil, "%s", %f' % (JL["id"], r))
                time.sleep(0.3)
            serwer('"zwolnij"')
            s1 = serwer('"stan"') or {}
            kopie = dict(((s1.get("pety") or {}).get("kopie")) or {})
            n0 = (s1.get("gwiazdki") or {}).get(PET, 0)
            cena = LP.cena_laczenia(D, PET, n0 + 1)              # cena za następną (n0+1) gwiazdkę
            time.sleep(1.8)                                        # okno liczy najtańsze łączenie po zmianie PetyLiczba (1 s)
            w1 = atr("Wykrzyknik_Pety", "PetAktywny")
            luau(KOD["ustaw_atr"] % ("Gold", "0"), "Server")
            time.sleep(0.6)
            w0 = atr("Wykrzyknik_Pety")
            luau(KOD["ustaw_atr"] % ("Gold", str(cena + 20)), "Server")
            time.sleep(0.6)
            w2 = atr("Wykrzyknik_Pety")
            zapisz("O01", {"kopie": kopie, "cena": cena, "przy_milionie": w1, "przy_zerze": w0, "przy_cenie": w2})
            punkt("O01", kopie.get(PET, 0) >= 3 and w1.get("Wykrzyknik_Pety") is True and w0.get("Wykrzyknik_Pety") is False
                  and w2.get("Wykrzyknik_Pety") is True,
                  "kopie Ślimaka %s, cena %d; wykrzyknik: 1M %s, 0 %s, cena+20 %s" % (
                      kopie.get(PET), cena, w1.get("Wykrzyknik_Pety"), w0.get("Wykrzyknik_Pety"), w2.get("Wykrzyknik_Pety")))
            o2 = okno_rf('"stan"')
            wiersze = o2.get("pety") or []
            wr = next((x for x in wiersze if x.get("pet") == PET), {})
            pol = wr.get("polacz") or {}
            zapisz("O02", {"wiersz": wr, "pierwszy": o2.get("pierwszy"), "drugi": o2.get("drugi")})
            punkt("O02", pol.get("moze") is True and pol.get("cena") == cena and pol.get("stac") is True and bool(pol.get("rybkiPo")),
                  "MERGE: moze %s, cena %s (oczek. %d), stac %s, Rybki %s → %s" % (
                      pol.get("moze"), pol.get("cena"), cena, pol.get("stac"), wr.get("rybki"), pol.get("rybkiPo")))
            # O03 okno otwarte, karta Ślimaka z ceną MERGE i „!” na kafelku
            luau('game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("Pets") return "ok"', "Client")
            time.sleep(1.5)
            sciezka = kom(wiersze, PET)
            klik_ok = bool(sciezka) and klik_okna(sciezka)
            time.sleep(0.8)
            k3 = js(OKNO_KL, "Client")
            zrzut("20_okno_merge_cena")
            zapisz("O03", {"klik": klik_ok, "okno": k3})
            punkt("O03", k3.get("otwarte") is True and str(k3.get("guzik") or "").startswith("MERGE %d" % cena)
                  and (sciezka or "").split(".")[-1] in (k3.get("wykrzykniki") or []) and "after MERGE" in str(k3.get("pen")),
                  "okno %s, guzik %r, kafelki z „!” %s, Pen %r" % (k3.get("otwarte"), k3.get("guzik"), k3.get("wykrzykniki"),
                                                                     k3.get("pen")))
            # O04 za mało Rybek: odmowa, kopie i Rybki bez zmian
            luau(KOD["ustaw_atr"] % ("Gold", str(cena - 1)), "Server")
            time.sleep(0.3)
            w4 = okno_rf('"polacz", "%s"' % PET)
            s4 = serwer('"stan"') or {}
            kopie4 = dict(((s4.get("pety") or {}).get("kopie")) or {})
            zl4 = atr("Gold").get("Gold") or 0
            zapisz("O04", {"odpowiedz": w4.get("polaczenie"), "tekst": w4.get("tekst"), "kopie": kopie4, "zloto": zl4})
            punkt("O04", (w4.get("polaczenie") or {}).get("ok") is False and kopie4.get(PET) == kopie.get(PET)
                  and "fish to merge" in str(w4.get("tekst")) and cena - 1 <= zl4 <= cena + 5,
                  "odmowa %s, napis %r, kopie %s, Rybki %s" % (w4.get("polaczenie"), w4.get("tekst"), kopie4.get(PET), zl4))
            # O05 MERGE na karcie: dwa stuknięcia (potwierdzenie), Rybki spadają o cenę
            luau(KOD["ustaw_atr"] % ("Gold", str(cena + 20)), "Server")
            time.sleep(0.8)
            zl5, t5 = atr("Gold").get("Gold") or 0, time.time()
            klik_okna("Card.EquipButton")
            time.sleep(0.4)
            k5a = js(OKNO_KL, "Client")
            klik_okna("Card.EquipButton")
            time.sleep(1.2)
            po5 = atr("Gold").get("Gold") or 0
            s5 = serwer('"stan"') or {}
            gw5 = (s5.get("gwiazdki") or {}).get(PET, 0)
            k5 = js(OKNO_KL, "Client")
            zrzut("21_po_merge")
            stawka5 = (((serwer('"zagroda"') or {}).get("stan") or {}).get("stawka_s") or 0)
            zapas5 = int(stawka5 * (time.time() - t5 + D["zagroda"]["tik_s"])) + 1
            dz5 = zl5 - po5
            zapisz("O05", {"przed": zl5, "po": po5, "gwiazdki": gw5, "po_1_kliku": k5a, "okno": k5})
            punkt("O05", gw5 == n0 + 1 and cena - zapas5 <= dz5 <= cena and "SURE" in str(k5a.get("guzik")),
                  "po 1. stuknięciu %r; gwiazdki %d → %d; Rybki %d → %d (cena %d, zagroda do +%d)" % (
                      k5a.get("guzik"), n0, gw5, zl5, po5, cena, zapas5))
            # O06 przeciągnięcie drugiego peta na miejsce 2 → premia drugiego peta (źródło „pety2”)
            o6 = okno_rf('"stan"')
            wiersze6 = o6.get("pety") or []
            inny = next((x.get("pet") for x in wiersze6 if x.get("pet") != o6.get("pierwszy")), None)
            ok6 = bool(inny) and przeciagnij(kom(wiersze6, inny), "EquippedStrip.Slot2")
            time.sleep(1.2)
            a6 = atr("PetAktywny", "PetAktywny2")
            m6 = (serwer('"stan"') or {}).get("modyfikatory") or {}
            k6 = js(OKNO_KL, "Client")
            zrzut("22_przeciagniety_na_miejsce_2")
            zapisz("O06", {"pet": inny, "mysz": ok6, "atrybuty": a6, "zrodla": m6.get("zrodla"), "okno": k6})
            punkt("O06", a6.get("PetAktywny2") == inny and "pety2" in (m6.get("zrodla") or []) and not k6.get("duch"),
                  "przeciągnięty %s → miejsce 2: PetAktywny2 %s, źródła premii %s" % (inny, a6.get("PetAktywny2"),
                                                                                      m6.get("zrodla")))
            # O07 z miejsca 2 z powrotem na siatkę → zdjęty, premia znika
            ok7 = przeciagnij("EquippedStrip.Slot2", "Backpack")
            time.sleep(1.2)
            a7 = atr("PetAktywny", "PetAktywny2")
            m7 = (serwer('"stan"') or {}).get("modyfikatory") or {}
            zapisz("O07", {"mysz": ok7, "atrybuty": a7, "zrodla": m7.get("zrodla")})
            punkt("O07", a7.get("PetAktywny2") is None and "pety2" not in (m7.get("zrodla") or []) and bool(a7.get("PetAktywny")),
                  "po zdjęciu: PetAktywny %s, PetAktywny2 %s, źródła %s" % (a7.get("PetAktywny"), a7.get("PetAktywny2"),
                                                                              m7.get("zrodla")))
            luau('game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("Pets") return "ok"', "Client")
            out = call("get_console_output")["text"]
            zle, ostatni = [], ""
            for l in out.splitlines():                           # stos ostrzeżenia „Infinite yield possible” to nie błąd
                stos = l.startswith("Script '") or l.startswith("Stack ")
                if not stos:
                    ostatni = l
                if (any(n in l for n in ("OknoPetow", "GwiazdkiPetow", "PetyProba", "StanGracza"))
                        and ("Error" in l or "error" in l or l.startswith("Script '"))
                        and not (stos and ostatni.startswith("Infinite yield possible"))
                        and not any(z in l for z in ZNANE_W_KONSOLI)):
                    zle.append(l)
            zapisz("O08", {"bledy": zle[:40]})
            punkt("O08", not zle, "błędów okna/petów/stanu w konsoli: %d" % len(zle))

        # ================================================================ P00 Edit
        nie_usypiaj()
        if "Current Studio Mode: Edit" not in call("get_studio_state")["text"]:
            sys.exit("Studio nie jest w trybie Edit — ta próba sama włącza Play")
        edit = json.loads(luau(KOD["edit"], "Edit"))
        zapisz("P00_edit", edit)
        grep = {}
        for q in ('"PetAktywny"', '"PetyLiczba"', 'SetAttribute%("Gold"'):
            grep[q] = call("script_grep", {"query": q}, timeout=120)["text"][:3000]
        zapisz("P00_script_grep", grep)
        if not (edit["pety"] and edit["stan"] and edit["syg"] and edit["mapa"]):
            punkt("P00", False, "brak kontenerów albo sygnału StanGracza/Sygnaly/Pety: %s" % edit)
            sys.exit(2)
        bi0 = js(KOD["bez_inkubatorow"], "Edit")
        zapisz("P00_inkubatory", bi0)
        stare0 = [n for n in ("Inkubator", "InkubatorBagna", "InkubatorDzungli", "Punkty") if bi0.get(n)]
        if stare0 or not bi0.get("sprzedaz"):
            punkt("P00", False, "kontener sprzed 26.11 (stare inkubatory %s, SprzedajPety %s) — pełna budowa "
                                "swiat/pety_proba/zbuduj.py" % (stare0, bi0.get("sprzedaz")))
            sys.exit(2)
        punkt("P00", None, "kontenery: %s; bez inkubatorów, SprzedajPety jest; leśne jajko ze scenką %s; script_grep "
                           "w wyniki.json (P00_script_grep)" % (edit, gniazdo))

        log("Play:", call("start_stop_play", {"is_start": True})["text"][:60])
        try:
            czekaj_na(lambda: "Client" in call("get_studio_state")["text"] and luau(KOD["gotowy_klient"], "Client") == "true",
                      90, 1.0)
            luau(KOD["bez_nazwy"], "Client")
            luau(KOD["test_kamera"] % "true", "Client")   # kamera do zrzutów nie chowa petów (wyłączane przed walką)
            time.sleep(3)
            # ================================================================ P01
            n = sum(len(v) for v in D["przypadki"].values())
            sa = czekaj_na(lambda: (lambda a: a if a.get("SerwerPetowGotowy") else None)(
                kont("PetyProba", ["SerwerPetowGotowy", "ZgodnoscLogikiPetow", "ZapasoweEZagrody"])), 40, 1.0) or {}
            ka = czekaj_na(lambda: (lambda a: a if a.get("KlientPetowGotowy") else None)(
                kont("PetyProba", ["KlientPetowGotowy"], "Client")), 40, 1.0) or {}
            st = kont("StanGracza", ["SerwerStanuGotowy"])
            kl = klient('"stan"')
            zapisz("P01", {"serwer": sa, "klient": ka, "stan": st, "klient_stan": kl})
            punkt("P01", sa.get("ZgodnoscLogikiPetow") == "OK %d/%d" % (n, n) and ka.get("KlientPetowGotowy") is True
                  and st.get("SerwerStanuGotowy") is True and kl.get("lokalnychJajek") == 0,
                  "serwer %s | klient %s | stan %s | lokalnych jajek %s (ma być 0)" % (sa, ka, st, kl.get("lokalnychJajek")))
            # ================================================================ P02 klasa
            czekaj_na(lambda: js(KOD["wybor_klasy"], "Client").get("ekran"), 30, 1.0)
            wk = js(KOD["wybor_klasy"], "Client")
            for _ in range(10):                               # jak próba dymna: Enter, aż ekran wyboru zniknie
                if not wk.get("ekran") and wk.get("klasa") and wk.get("hud"):
                    break
                nacisnij("Return")
                time.sleep(1.5)
                wk = js(KOD["wybor_klasy"], "Client")
            if not wk.get("klasa"):
                luau(KOD["zmien_klase"] % "Warrior", "Client")
                time.sleep(2)
                wk = js(KOD["wybor_klasy"], "Client")
            punkt("P02", bool(wk.get("klasa")) and not wk.get("ekran"), "wybór klasy: %s" % wk)
            if tylko_okno:
                proba_okna()
            elif tylko_litosc:
                proba_litosci()
            elif tylko_bagno:
                proba_bagna()
            elif tylko_zagroda:
                proba_zagrody()
            else:
                # ================================================================ P03 brak Złota
                luau(KOD["ustaw_atr"] % ("Gold", "0"), "Server")
                do_inkubatora()                                   # leśne jajko ze scenką — w mieście, bez przelotu
                kamera(*oko_inkubatora())
                przed = atr("Gold", "PetyLiczba", "PetAktywny")
                nacisnij("E")                                     # podpowiedź jajka Pawła: bez przytrzymania
                time.sleep(1.2)
                kl = klient('"stan"')
                po = atr("Gold", "PetyLiczba", "PetAktywny")
                odm = kont("PetyProba", ["OstatniaOdmowa", "LicznikOdmow"])
                zrzut("01_brak_zlota")
                zapisz("P03", {"przed": przed, "po": po, "klient": kl, "odmowa": odm})
                punkt("P03", odm.get("OstatniaOdmowa") == "za_malo" and "You need" in str(kl.get("komunikat"))
                      and po.get("Gold") == 0 and not po.get("PetyLiczba"), "komunikat %r, Gold %s, pety %s"
                      % (kl.get("komunikat"), po.get("Gold"), po.get("PetyLiczba")))
                # ================================================================ P04 kupno prawdziwym E + wyklucie
                luau(KOD["ustaw_atr"] % ("Gold", "2000"), "Server")
                time.sleep(0.6)
                nacisnij("E")
                time.sleep(1.2)
                zrzut("02_scenka_jajka")
                po4 = atr("Gold", "PetyLiczba", "PetAktywny", JL["atrybuty"]["cena"])
                zak = kont("PetyProba", ["OstatniZakup", "LicznikZakupow"])
                kl4 = klient('"stan"')
                cena0 = LP.cena(D, JL, 0)
                koniec4 = otworz_scenke()
                zapisz("P04", {"po": po4, "zakup": zak, "klient": kl4, "scenka_zamknieta": bool(koniec4)})
                punkt("P04", po4.get("Gold") == 2000 - cena0 and po4.get("PetyLiczba") == 1 and bool(po4.get("PetAktywny"))
                      and ":%s:" % JL["id"] in str(zak.get("OstatniZakup")) and kl4.get("czekaNaScenke") is True
                      and bool(koniec4),
                      "E → Gold %s, pet %s, zakup %s, klient czeka na scenkę %s, scenka zamknięta %s, następna cena %s" % (
                          po4.get("Gold"), po4.get("PetAktywny"), zak.get("OstatniZakup"), kl4.get("czekaNaScenke"),
                          bool(koniec4), po4.get(JL["atrybuty"]["cena"])))
                # ================================================================ P05 drugi zakup w czasie blokady
                serwer('"zwolnij"')
                w5a = serwer('"kup", nil, "%s"' % JL["id"])
                w5b = serwer('"kup", nil, "%s"' % JL["id"])
                serwer('"zwolnij"')
                g5 = atr("Gold").get("Gold")
                punkt("P05", w5a.get("ok") is True and w5b.get("powod") == "trwa_wyklucie"
                      and isinstance(g5, (int, float)) and 0 <= g5 - (2000 - 2 * cena0) <= 5,
                      "pierwszy %s, drugi %s, Gold %s" % (w5a.get("ok"), w5b.get("powod"), g5))
                kamera_zwykla()
                # ================================================================ P06 pet za graczem
                czekaj_na(lambda: klient('"stan"').get("mojPet"), 10, 0.5)
                przestaw(stoi_las, polana)                         # marsz na otwartej Polanie Przybycia lasu
                # pierwsze wejście do lasu: przelot kamery — czekamy na koniec
                czekaj_na(lambda: luau(KOD["przelot"] % "LasPasGra", "Client") == "true", 6, 0.4)
                czekaj_na(lambda: luau(KOD["przelot"] % "LasPasGra", "Client") == "false", 40, 1.0)
                przestaw(stoi_las, polana)
                time.sleep(1.0)
                start = js(KOD["pozycja"], "Server")
                cel = (start[0] + 40.0, start[1], start[2] - 6.0)
                call("character_navigation", {"datamodel_type": "Client", "x": cel[0], "y": cel[1], "z": cel[2]}, timeout=60)
                probki = []
                t1 = time.time()
                while time.time() - t1 < 5.0:
                    k6 = klient('"stan"')
                    probki.append((round(time.time() - t1, 1), k6.get("odleglosc"), k6.get("klip")))
                    time.sleep(0.4)
                time.sleep(2.0)
                za_graczem(11.0, 5.0, 4.0)
                koniec = klient('"stan"')
                zrzut("06_pet_za_graczem")
                kamera_zwykla()
                odl = [p[1] for p in probki if isinstance(p[1], (int, float))]
                zapisz("P06", {"probki": probki, "koniec": koniec})
                # 7.12.2026: od 1.12 (D-201, Dziennik zmian „pety większe”) pety w świecie są większe o mnożnik
                # rozmiar_w_swiecie (1,3) i o tyle samo rośnie odstęp za graczem — progi 12 / 6 st skalujemy tym mnożnikiem
                mn6 = float(((D.get("rozmiar_w_swiecie") or {}).get("mnoznik")) or 1.0)
                punkt("P06", bool(odl) and max(odl) <= 12 * mn6 and isinstance(koniec.get("odleglosc"), (int, float))
                      and koniec["odleglosc"] <= 6 * mn6 and "chod" in [p[2] for p in probki],
                      "odległość w marszu maks. %s (próg %.1f), po zatrzymaniu %s (próg %.1f), klipy %s" % (
                          max(odl) if odl else None, 12 * mn6, koniec.get("odleglosc"), 6 * mn6,
                          sorted({p[2] for p in probki if p[2]})))
                # ================================================================ zakupy: komplet pięciu petów (haczyk)
                pety = list(JL["pula"])
                luau(KOD["ustaw_atr"] % ("Gold", "20000"), "Server")
                for r in (0.1, 0.6, 0.8, 0.9, 0.995):             # wymuszony los: każdy pet raz (test, nie gra)
                    serwer('"zwolnij"')
                    serwer('"kup", nil, "jajko_lesne", %f' % r)
                    time.sleep(0.6)                               # bez animacji inkubatora — sam napis
                serwer('"zwolnij"')
                zapisz("zakupy", serwer('"stan"'))
                # ================================================================ P07 każdy pet w świecie
                baza = (gniazdo[0] + kier[0] * 9.0, gniazdo[1] + 0.5, gniazdo[2] + kier[1] * 9.0)
                bok = (-kier[1], kier[0])
                miejsca = {}
                for i, pid in enumerate(pety):
                    o = (i - 2) * 3.6
                    miejsca[pid] = (baza[0] + bok[0] * o, baza[1], baza[2] + bok[1] * o)
                    klient('"pokaz", "%s", Vector3.new(%f, %f, %f)' % (pid, miejsca[pid][0], miejsca[pid][1], miejsca[pid][2]))
                time.sleep(1.0)
                kamera((baza[0] + kier[0] * 11.0, baza[1] + 4.0, baza[2] + kier[1] * 11.0), (baza[0], baza[1] + 1.2, baza[2]))
                zrzut("07_piec_petow")
                for pid in pety:
                    m = miejsca[pid]
                    kamera((m[0] + kier[0] * 4.6 + bok[0] * 1.2, m[1] + 2.0, m[2] + kier[1] * 4.6 + bok[1] * 1.2),
                           (m[0], m[1] + 1.0, m[2]))
                    time.sleep(0.4)
                    zrzut("08_pet_%s" % pid)
                klient('"pokaz_usun"')
                punkt("P07", None, "pięć petów w świecie — zrzuty 07_piec_petow i 08_pet_<id> do obejrzenia")
                # ================================================================ P07b każdy pet idzie za graczem
                kamera_zwykla()
                idzie = {}
                for i, pid in enumerate(pety):
                    serwer('"wybierz", nil, "%s", true' % pid)    # haczyk: wybór bez podchodzenia do zagrody
                    przestaw((stoi_las[0] + 4, stoi_las[1], stoi_las[2] - 14 + i * 0.5), (stoi_las[0] + 60, 0, stoi_las[2] - 14))
                    time.sleep(1.5)
                    p0 = js(KOD["pozycja"], "Server")
                    call("character_navigation", {"datamodel_type": "Client", "x": p0[0] + 26, "y": p0[1], "z": p0[2]},
                         timeout=60)
                    time.sleep(0.5)
                    za_graczem()
                    k7 = klient('"stan"')
                    zrzut("08b_idzie_za_graczem_%s" % pid)
                    kamera_zwykla()
                    idzie[pid] = {"mojPet": k7.get("mojPet"), "odleglosc": k7.get("odleglosc"), "klip": k7.get("klip")}
                zapisz("P07b", idzie)
                punkt("P07b", all(v["mojPet"] == k for k, v in idzie.items()),
                      "za graczem (pet wymuszony haczykiem): %s" % ", ".join("%s %s st %s" % (k, v["odleglosc"] and round(v["odleglosc"], 1),
                                                                                          v["klip"]) for k, v in idzie.items()))
                # ================================================================ P08 napis wyklucia każdego peta
                napisy8 = {}
                for pid in pety:
                    klient('"wyklucie", "%s", true' % pid)
                    time.sleep(0.4)
                    napisy8[pid] = klient('"stan"').get("komunikat")
                zapisz("P08", napisy8)
                punkt("P08", all(LP.pet(D, k)["nazwa"] in str(v) for k, v in napisy8.items()),
                      "napisy: %s" % ", ".join("%s → %r" % (k, v) for k, v in napisy8.items()))
                # ================================================================ P09 zagroda
                serwer('"wybierz", nil, "zoledziak", true')
                ez = G["zagroda_e"]
                kz = G["zagroda_kier"]
                stoi_z = stoisko_zagrody(G)
                przestaw(stoi_z, (ez[0] - kz[0] * 5, 0, ez[2] - kz[2] * 5))
                k9 = czekaj_na(lambda: (lambda k: k if k.get("petyWZagrodzie") else None)(klient('"stan"')), 15, 0.5) or {}
                kamera((ez[0] + kz[0] * 14.0, ez[1] + 9.0, ez[2] + kz[2] * 14.0), (ez[0] - kz[0] * 3.0, ez[1], ez[2] - kz[2] * 3.0))
                zrzut("10_zagroda")
                tb = G["zagroda_tablica"]
                kamera((tb[0] + kz[0] * 7.0, tb[1] + 3.6, tb[2] + kz[2] * 7.0), (tb[0], tb[1] + 3.4, tb[2]))
                zrzut("11_tablica_zagrody")
                kamera_zwykla()
                przestaw(stoi_z, (ez[0] - kz[0] * 5, 0, ez[2] - kz[2] * 5))
                time.sleep(1.0)
                przytrzymaj_e()                                   # E opiekunki (MiasteczkoBazarGra) → OknoMiejsca
                okno = czekaj_na(lambda: luau(KOD["okno_otwarte"], "Client") == "true", 5, 0.4)
                time.sleep(0.8)
                zrzut("12_okno_proba")
                zapisz("P09", {"klient": k9, "okno": bool(okno)})
                # od 25.11 (zagroda daje Rybki) na miejscach stoją tylko pety W ZAGRODZIE: tyle, ile miejsc ma poziom (na
                # starcie 2), a nie wszystkie posiadane poza aktywnym (wcześniej warunek ≥ 3)
                n9 = len((k9.get("zagroda") or {}).get("stoja") or [])
                punkt("P09", bool(okno) == OKNO and n9 >= 1 and k9.get("petyWZagrodzie") == min(n9, k9.get("miejscNaMapie") or 0)
                      and (k9.get("wiersze") or 0) >= 4,
                      "pety na miejscach %s (w zagrodzie %s), wierszy %s, okno po E %s" % (
                          k9.get("petyWZagrodzie"), n9, k9.get("wiersze"), bool(okno)))
                # ================================================================ P10 wybór z okna
                # pet z premią do Złota i statystyką (D-101): Jelonek Gaju — Kryształ, +20% Siły, +5% Złota i dośw.
                PET10 = "jelonek_gaju"
                klient('"wybierz", "%s"' % PET10)
                time.sleep(1.5)
                a10 = atr("PetAktywny")
                zrzut("13_okno_po_wyborze")
                klient('"zamknij"')
                time.sleep(1.5)
                k10 = klient('"stan"')
                punkt("P10", a10.get("PetAktywny") == PET10 and k10.get("mojPet") == PET10,
                      "aktywny %s, za graczem %s" % (a10.get("PetAktywny"), k10.get("mojPet")))
                # ================================================================ P11 premia przy łupie
                przed, t11 = atr("Gold"), time.time()
                w11 = js(KOD["przyznaj"] % (100, 40), "Server")
                time.sleep(0.4)
                k11 = klient('"stan"')
                zrzut("14_premia_przy_lupie")
                po = atr("Gold")
                premia = int(math.floor(100 * LP.premia_peta(D, PET10)["zloto"] + 0.5))
                # od 25.11 zagroda nalicza Rybki także w trakcie punktu (26.11: raz +106 zamiast +105) — dopuszczalne tiki
                s11 = ((serwer('"zagroda"') or {}).get("stan") or {}).get("stawka_s") or 0
                zapas11 = int(s11 * (time.time() - t11 + D["zagroda"]["tik_s"])) + 1
                roznica11 = (po.get("Gold") or 0) - (przed.get("Gold") or 0) - 100 - premia
                # skill peta w stanie gracza (Sygnaly/Modyfikatory, źródło "pety") — gdy stan gracza ma ten sygnał
                mod11 = (serwer('"stan"') or {}).get("modyfikatory") or {}
                oczek = LP.mod_peta(D, PET10)
                # 16.12.2026: od pustego startu (15.12) szczęście początkującego trwa do pierwszej broni, a gracz próby
                # broni nie ma — „procent” stanu to suma źródeł, więc odejmujemy szczęście (od 22.12.2026 osobno na
                # statystykę: SZCZESCIE_STATYSTYK w swiat/stan_gracza/dane.py) i porównujemy resztę z petem
                proc11 = dict(mod11.get("procent") or {})
                if "szczescie_poczatkujacego" in (mod11.get("zrodla") or []):
                    with open(os.path.join(REPO, "swiat", "stan_gracza", "dane.py"), encoding="utf-8") as f11:
                        m11 = re.search(r"^SZCZESCIE_STATYSTYK\s*=\s*(\{.*?\})", f11.read(), re.M)
                    sp11 = json.loads(m11.group(1)) if m11 else {}
                    proc11 = {k: round(v - sp11.get(k, 0), 6) for k, v in proc11.items() if abs(v - sp11.get(k, 0)) > 1e-6}
                proc_ok = proc11 == {k: round(v, 6) for k, v in (oczek.get("procent") or {}).items()}
                mod_ok = (not mod11) or ("pety" in (mod11.get("zrodla") or []) and proc_ok
                                         and list(mod11.get("pasywki") or []) == oczek.get("pasywki"))
                zapisz("P11", {"wynik": w11, "przed": przed, "po": po, "klient": k11, "modyfikatory": mod11})
                punkt("P11", 0 <= roznica11 <= zapas11 and "from pet" in str(k11.get("komunikat"))
                      and mod_ok,
                      "Gold %s → %s (łup 100 + premia %d + zagroda 0…%d), napis %r, modyfikator %s" % (
                          przed.get("Gold"), po.get("Gold"), premia, zapas11, k11.get("komunikat"),
                          {k: mod11.get(k) for k in ("zrodla", "procent", "pasywki", "lup")} if mod11 else "brak sygnału"))
                # ================================================================ P11b łączenie w gwiazdki (D-286)
                PET11 = "mchowy_slimak"
                luau(KOD["ustaw_atr"] % ("Gold", 10 ** 6), "Server")
                time.sleep(0.3)
                s11b = serwer('"stan"') or {}
                kopie_przed = dict(((s11b.get("pety") or {}).get("kopie")) or {})
                gw_przed = dict(s11b.get("gwiazdki") or {})
                for _ in range(3):
                    serwer('"zwolnij"')
                    # r = 0.6 → Mchowy Ślimak; bez bezPokazu: klient pokazuje sam napis (z bezPokazu czekałby 45 s
                    # na scenkę jajka w świecie i P12 zastałby „wylegaSie”)
                    serwer('"kup", nil, "%s", 0.6' % JL["id"])
                    time.sleep(0.3)
                serwer('"zwolnij"')
                s11b = serwer('"stan"') or {}
                kopie = dict(((s11b.get("pety") or {}).get("kopie")) or {})
                oczek11b = LP.polaczenie(D, kopie, gw_przed, PET11)
                zl11b = atr("Gold").get("Gold")
                w11b = serwer('"polacz", nil, "%s"' % PET11) or {}
                time.sleep(0.4)
                s11b2 = serwer('"stan"') or {}
                kopie_po = dict(((s11b2.get("pety") or {}).get("kopie")) or {})
                k11b = klient('"stan"')
                luau('game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("Pets") return "ok"', "Client")
                time.sleep(1.2)
                zrzut("14b_gwiazdki_w_oknie")
                luau('game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("Pets") return "ok"', "Client")
                zapisz("P11b", {"przed": kopie_przed, "kopie": kopie, "wynik": w11b, "po": kopie_po,
                                "gwiazdki": s11b2.get("gwiazdki"), "oczek": oczek11b, "klient": k11b})
                punkt("P11b", kopie.get(PET11, 0) >= 3 and w11b.get("ok") is True and w11b.get("gwiazdki") == oczek11b["gwiazdki"]
                      and kopie_po.get(PET11) == kopie.get(PET11, 0) - oczek11b["zabrac"]
                      and (s11b2.get("gwiazdki") or {}).get(PET11) == oczek11b["gwiazdki"]
                      # D-292 (Karol 16.12): łączenie kosztuje Rybki (cena z LogikaPetow.polaczenie) — spadek o cenę,
                      # zagroda dolicza w tym czasie najwyżej kilka Rybek
                      and 0 <= atr("Gold").get("Gold", 0) - ((zl11b or 0) - oczek11b.get("cena", 0)) <= 50,
                      "kopie %s → %s, gwiazdki %s, cena %s Rybek, napis %r" % (kopie.get(PET11), kopie_po.get(PET11),
                                                                s11b2.get("gwiazdki"), oczek11b.get("cena"), w11b.get("tekst")))
                # ================================================================ P11c dochód poza grą (D-286)
                O11 = D["zagroda"]["offline"]
                st11c = ((serwer('"zagroda"') or {}).get("stan") or {})
                stawka11c = st11c.get("stawka_s") or 0
                w11c = serwer('"offline", nil, { widziany = os.time() - 3600 }') or {}
                time.sleep(0.5)
                k11c = klient('"stan"')
                zrzut("14c_dochod_poza_gra")
                # Karol 23.12 (zadanie: regresja): po dłuższej przerwie zamiast napisu „While you were away” przychodzi raport
                # do okna WELCOME BACK (atrybut RaportZagrody = znacznik|wypłata|przerwa s|…, Paweł 22.12)
                raport11c = str(atr("RaportZagrody").get("RaportZagrody") or "").split("|")
                w11c2 = serwer('"offline", nil, { widziany = os.time() - 36000 }') or {}
                ile11c = int(math.floor((w11c.get("sek") or 0) * stawka11c * O11["ulamek"] + 1e-9))
                zapisz("P11c", {"stawka_s": stawka11c, "wynik_1h": w11c, "wynik_10h": w11c2, "klient": k11c})
                punkt("P11c", stawka11c > 0 and 3600 <= (w11c.get("sek") or 0) <= 3602 and w11c.get("ile") == ile11c
                      and w11c2.get("sek") == O11["maks_h"] * 3600 and ("While you were away" in str(k11c.get("komunikat"))
                                                                            or (len(raport11c) > 2 and raport11c[1] == str(ile11c))),
                      "1 h → +%s Rybek (stawka %.3f/s), 10 h → %s s, napis %r, raport %s" % (
                          w11c.get("ile"), stawka11c, w11c2.get("sek"), k11c.get("komunikat"), raport11c[1:5]))
                # ================================================================ P12 reset w trakcie wyklucia
                przed = atr("Gold", "PetyLiczba")
                serwer('"zwolnij"')
                serwer('"kup", nil, "%s"' % JL["id"])
                serwer('"zwolnij"')
                luau(KOD["reset"], "Server")
                time.sleep(9.0)
                czekaj_na(lambda: luau(KOD["gotowy_klient"], "Client") == "true", 20, 1.0)
                time.sleep(3.0)
                po = atr("Gold", "PetyLiczba", "PetAktywny")
                k12 = klient('"stan"')
                zapisz("P12", {"przed": przed, "po": po, "klient": k12})
                punkt("P12", po.get("PetyLiczba") == (przed.get("PetyLiczba") or 0) + 1 and not k12.get("wylegaSie")
                      and k12.get("mojPet") == po.get("PetAktywny"),
                      "pety %s → %s, wyklucie skończone %s, za graczem %s" % (przed.get("PetyLiczba"), po.get("PetyLiczba"),
                                                                             not k12.get("wylegaSie"), k12.get("mojPet")))
                # ================================================================ P13 walka z petem przy boku
                if not bez_walki:
                    luau(KOD["test_kamera"] % "false", "Client")    # walka: pet ma zniknąć jak u gracza
                    luau(KOD["test_bohater"] % ("LasPasGra", "false"), "Server")
                    pot = js(KOD["potwor_w_strefie"] % "s1", "Server")
                    if pot.get("id"):
                        p = pot["p"]
                        przestaw((p[0] - 4.0, p[1] + 3.2, p[2]), p)
                        time.sleep(1.0)
                        przed = atr("Gold")
                        luau(KOD["walcz"] % pot["id"], "Client")
                        w = czekaj_na(lambda: (lambda k: k if k.get("ukryte") else None)(klient('"stan"')), 10, 0.3) or {}
                        czeka = atr(D["atrybuty_gracza"]["czeka"])
                        time.sleep(1.5)
                        zrzut("15_walka_bez_peta")
                        czekaj_na(lambda: js(KOD["odtw"] % '"stan"', "Client").get("faza") == "odtwarzanie", 10, 0.4)
                        js(KOD["odtw"] % '"przewinDo", 1000', "Client")
                        time.sleep(2.5)
                        js(KOD["odtw"] % '"zamknij"', "Client")
                        czekaj_na(lambda: not js(KOD["klient_potworow"], "Client").get("walka"), 30, 1.0)
                        time.sleep(2.0)
                        kamera_zwykla()
                        k13 = czekaj_na(lambda: (lambda k: k if k.get("mojPet") else None)(klient('"stan"')), 10, 0.5) or {}
                        po = atr("Gold", D["atrybuty_gracza"]["czeka"])
                        zrzut("16_po_walce_pet_wraca")
                        zapisz("P13", {"w_walce": w, "czeka": czeka, "po": po, "klient_po": k13, "przed": przed})
                        punkt("P13", w.get("towarzysze") == 0 and czeka.get(D["atrybuty_gracza"]["czeka"]) is True
                              and bool(k13.get("mojPet")) and not po.get(D["atrybuty_gracza"]["czeka"]),
                              "w walce: petów %s, PetCzeka %s; po walce za graczem %s, Gold %s → %s"
                              % (w.get("towarzysze"), czeka, k13.get("mojPet"), przed.get("Gold"), po.get("Gold")))
                    else:
                        punkt("P13", None, "brak wolnego slime'a w s1 — pominięte")
                # ================================================================ P14 bez sygnału StanGracza
                luau(KOD["przemianuj"] % ("Pety", "PetyWylaczone"), "Server")
                time.sleep(0.3)
                przed = atr("Gold")
                serwer('"zwolnij"')
                serwer('"kup", nil, "%s", { bezPokazu = true }' % JL["id"])   # jak scenka jajka Pawła
                time.sleep(0.8)
                k14 = klient('"stan"')
                odm = kont("PetyProba", ["OstatniaOdmowa"])
                po = atr("Gold")
                luau(KOD["przemianuj"] % ("PetyWylaczone", "Pety"), "Server")
                zrzut("17_bez_stanu_gracza")
                # 7.12.2026: napisy petów po angielsku od 29.11 (Dziennik zmian „napisy po angielsku”, swiat/pety_proba)
                punkt("P14", odm.get("OstatniaOdmowa") == "brak_stanu" and po.get("Gold") == przed.get("Gold")
                      and "not available" in str(k14.get("komunikat")), "odmowa %s, napis %r" % (odm, k14.get("komunikat")))
            # ================================================================ P15 konsola
            out = call("get_console_output")["text"]
            zle = [l for l in out.splitlines() if ("PetyProba" in l and ("Error" in l or "error" in l or "Script '" in l))
                   and not any(z in l for z in ZNANE_W_KONSOLI)]
            ostrz = [l for l in out.splitlines() if "[PetyProba]" in l]
            zapisz("P15", {"bledy": zle[:40], "nasze": ostrz[:40]})
            punkt("P15", not zle, "błędów naszych skryptów: %d, wierszy [PetyProba]: %d" % (len(zle), len(ostrz)))
        finally:
            try:
                kamera_zwykla()
            except Exception:  # noqa: BLE001
                pass
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:60])
    zle = [x for x in LISTA if x[1] == "BŁĄD"]
    log("KONIEC: %d punktów, błędów %d — %s" % (len(LISTA), len(zle), os.path.join(wyj, "lista.txt")))
    return 1 if zle else 0


if __name__ == "__main__":
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    sys.exit(main() or 0)
