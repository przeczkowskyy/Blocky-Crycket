# -*- coding: utf-8 -*-
"""Próba „Pustyni w grze” w Roblox Studio (tryb Play) — jedna zbiorcza sesja. Sama włącza i wyłącza Play, niczego nie
zapisuje w miejscu i niczego nie publikuje. Skrót przebiegu Dżungli (swiat/dzungla_pas_gra/testy/proba_play.py),
17.12.2026 (agent Karola, zadanie „Pustynia”). Od 18.12.2026 (zadanie: braki Pustyni) z przelotem pierwszego wejścia (P11,
swiat/cutscenka_biomu); do P10 wszystkie biomy są oznaczone jako „widziane”, żeby przelot nie przeszkadzał walkom.
Od 18.12.2026 (Karol 18.12, zadanie: otwarcie Pustyni, D-302) bez „przełącznika”: mapa nazywa się PustyniaPas, więc Dżungla
od startu Play zdejmuje „Desert coming soon”, a brama otwiera się po Strażniku Dżungli (stan gracza jak po wygranej).

    python -B swiat/pustynia_pas_gra/testy/proba_play.py <folder wyników POZA repo> [--studio <id>] [--bez-zrzutow]
    python -B swiat/pustynia_pas_gra/testy/proba_play.py <folder> --tylko-jajko    # tylko P07+P08 (brama Dżungli otwarta, bez walk)
    python -B swiat/pustynia_pas_gra/testy/proba_play.py <folder> --tylko-teleport # tylko P10+P08 (płytka DESERT w teleporcie)
    python -B swiat/pustynia_pas_gra/testy/proba_play.py --sprawdz     # bez Studio: parsuje każdy kawałek Luau

Warunki (Edit): Workspace/PustyniaPas z Wygenerowane (mapa Pawła; nie ma już PustyniaPasSzkic), Workspace/PustyniaPasGra
(zbuduj.py), DzunglaPasGra, StanGracza, TestWalki2, PetyProba, TeleportChmury, ReplicatedStorage/PustyniaPotwory, jedno
„Jajko Pustyni” w JajkaBiomowPodglad.
Gracz = bohater wzorcowy (TestBohater) poza punktem P05; zapisy chroni znacznik próby start_stop_play (ZapisProbaDo).

Punkty:
  P00 Edit: mapa PustyniaPas (bez szkicu), kontener, aktorzy w ReplicatedStorage, jedno jajko Pustyni
  P01 gotowość: StanMapy/StanBiomu ok, szablony, aktorzy Pustyni (serwer i klient), klient w trybie „aktorzy”;
      Dżungla już bez „Desert coming soon” (ZaBrama zdjęta, NastepnyBiomJest) — sama, bez przełącznika
  P02 brama Pustyni bez przełącznika: mapa bez atrybutu ProbaPustyni, ZaBrama nie wraca (zrzut bramy po P03)
  P03 prawo wejścia: bez PokonalStraznikaDzungli gracz w Pustyni wraca przed bramę, a Teleport ma DESERT zamkniętą;
      po Strażniku Dżungli (ten sam stan) — zostaje, a DESERT otwarta
  P04 walki sr1/sw1/ts1/t1 (aktorzy z rigów Pustyni, efekty EfektyPustyni), P05 łup z danych gracza (Level 50)
  P06 Strażnik Klepsydry: przegrana (wojownik 30), wygrana (zwiadowca 78) → PokonalStraznikaPustyni, baner,
      rozpad Strażnika (OstatniaPorazkaPustyni), brama Szczytów nadal „wkrótce”
  P07 jajko Pustyni: Gold 5000, E przy „Punkt Jajko Pustyni” → −2700, PetyKupioneJajkaPustyni +1, scenka się zamyka
  P08 konsola: błędy z PustyniaPasGra / Pustyni / jajek
  P09 Index: zakładka DESERT (ITEMS: kafle, zrzut) i wiersz jajka Pustyni w PETS (jajo, 5 petów z ikonami, zrzut)
  P10 Teleport z miasteczka: płytka DESERT otwarta (zrzut makiety), wybór DESERT → (punkty krainy: Start) → lądowanie
      w Oazie Przybycia (x 2374), bez cofnięcia przez bramę; zrzut punktów albo lądowania
  P11 przelot pierwszego wejścia (Karol 18.12, zadanie: braki Pustyni): „zapomnij” Pustynię, wejście z Dżungli → CutscenkaBiomu
      przejmuje biom (nie stary przelot pasa), fazy trwa → brak, lot ok. 8,2 s, ryk Strażnika Klepsydry, kamera wraca na Custom,
      WidzialPrzelotPustyni (atrybut gracza), licznik cutscenek +1; quest DESERT EXPLORER gotowy (przed: nie); zrzuty 09–10
"""
import io
import json
import os
import re
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "tools", "walka"),
           os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "swiat", "test_walki2", "testy")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

KLATKI = os.path.join(PAKIET, "klatki")
KONT = "PustyniaPasGra"
GATUNKI = {"sr1": "skarabeusz_kulacz", "sw1": "piaskowir", "ts1": "skorpion_cierniogon", "t1": "kamienny_sfinks",
           "straznik": "straznik_klepsydry"}
AKTORZY = list(GATUNKI.values())
NASZE = ("PustyniaPasGra", "Pustyni", "CutscenkaBiomu", "JajkoKorowe", "WyklucieCandy", "IkonyPetow", "OknoIndeksu", "Indeks")
CENA_JAJKA = 2700

# 18.12.2026 (swiat/cutscenka_biomu): punkt P11 sprawdza przelot pierwszego wejścia przez wspólną pomoc prób biomów
import importlib.util as _ilu  # noqa: E402
_sp = _ilu.spec_from_file_location("cutscenka_pomoc_prob", os.path.join(REPO, "swiat", "cutscenka_biomu", "pomoc_prob.py"))
PP = _ilu.module_from_spec(_sp)
_sp.loader.exec_module(PP)

KB = 'local k = workspace:FindFirstChild("PustyniaPasGra") local H = game:GetService("HttpService") '
GR = 'local gracz = game:GetService("Players"):GetPlayers()[1] '
HRP = 'local hrp = game:GetService("Players"):GetPlayers()[1].Character.HumanoidRootPart '
J = ('local H = game:GetService("HttpService") local function J(v) local t = typeof(v) if t == "Vector3" then return { v.X, v.Y, v.Z } '
     'elseif t == "table" then local o = {} if #v > 0 then for i, b in ipairs(v) do o[i] = J(b) end '
     'else for a, b in v do o[tostring(a)] = J(b) end end return o '
     'elseif t == "number" and (v ~= v or v == math.huge or v == -math.huge) then return tostring(v) '
     'elseif t == "Instance" then return v:GetFullName() end return v end ')

KOD = {
    "edit": ('local H = game:GetService("HttpService") local function jest(n) local o = workspace:FindFirstChild(n) '
             'return o ~= nil and o:GetAttribute("Wygenerowane") == true end '
             'local a = game:GetService("ReplicatedStorage"):FindFirstChild("PustyniaPotwory") a = a and a:FindFirstChild("Aktorzy") '
             'local akt = {} for _, n in { %s } do akt[n] = a ~= nil and a:FindFirstChild(n) ~= nil end '
             'local jaja = 0 local jb = workspace:FindFirstChild("JajkaBiomowPodglad") if jb then for _, m in jb:GetChildren() do '
             'if m:GetAttribute("JajkoId") == "jajko_pustyni" then jaja += 1 end end end '
             'return H:JSONEncode({ mapa = jest("PustyniaPas"), gra = jest("PustyniaPasGra"), '
             'szkic = workspace:FindFirstChild("PustyniaPasSzkic") ~= nil, dzungla = jest("DzunglaPasGra"), stan = jest("StanGracza"), '
             'pety = workspace:FindFirstChild("PetyProba") ~= nil, teleport = jest("TeleportChmury"), aktorzy = akt, jajaPustyni = jaja })'),
    "kont_atr": 'local o = {} local f = workspace:FindFirstChild("%s") if not f then return H:JSONEncode({ brak = true }) end '
                'for _, n in { %s } do o[n] = J(f:GetAttribute(n)) end return H:JSONEncode(o)',
    "gracz_atr": GR + 'local o = {} for _, n in { %s } do o[n] = J(gracz:GetAttribute(n)) end return H:JSONEncode(o)',
    "ustaw_atr": 'local k = workspace:FindFirstChild("%s") if k then k:SetAttribute("%s", %s) end return "ok"',
    "gracz_ustaw": GR + 'gracz:SetAttribute("%s", %s) return "ok"',
    "hak": 'local k = workspace:FindFirstChild("%s") return H:JSONEncode(J(k.Sygnaly.%s:Invoke("%s"%s)))',
    "uchwyt": KB + GR + 'return H:JSONEncode(J(k.Sygnaly.PrzeniesDoPustyni:Invoke(gracz, { punkt = "przybycie" })))',
    "za_brama": ('local k = workspace:FindFirstChild("%s") '
                 'return H:JSONEncode({ nastepny = k ~= nil and k:GetAttribute("NastepnyBiomJest") == true, '
                 'zaBrama = k ~= nil and k:FindFirstChild("ZaBrama") ~= nil })'),
    # 18.12 (D-302): bez przełącznika — mapa w Play to ta z Edit (Wygenerowane, bez atrybutu próby)
    "mapa_play": ('local H = game:GetService("HttpService") local f = workspace:FindFirstChild("PustyniaPas") '
                  'local n = 0 for _, d in workspace:GetChildren() do if d.Name == "PustyniaPas" then n += 1 end end '
                  'return H:JSONEncode({ jest = f ~= nil, wygenerowane = f ~= nil and f:GetAttribute("Wygenerowane") == true, '
                  'proba = f ~= nil and f:GetAttribute("ProbaPustyni") ~= nil, ile = n, czesci = f ~= nil and #f:GetDescendants() or 0 })'),
    "cutscenki_zapomnij": ('local c = workspace:FindFirstChild("CutscenkaBiomu") local g = game:GetService("Players"):GetPlayers()[1] '
                           'return tostring(c ~= nil and c.Sygnaly.SterowanieCutscenki:Invoke("zapomnij", g.Name, "pustynia"))'),
    "quest_pustynia": ('local w = game:GetService("ReplicatedStorage"):WaitForChild("Questy"):InvokeServer("stan") local r = {} '
                       'for _, l in { w.dzienne or {}, w.osiagniecia or {} } do for _, q in l do if q.id == "o_pustynia" then '
                       'r = { nazwa = q.nazwa, p = q.postep, c = q.cel, g = q.gotowe, o = q.odebrane, n = q.nagroda, w = q.waluta } end end end '
                       'return H:JSONEncode({ ok = w.ok, q = r })'),
    "cutscenki_oznacz": ('local c = workspace:FindFirstChild("CutscenkaBiomu") local g = game:GetService("Players"):GetPlayers()[1] '
                         'return tostring(c ~= nil and c.Sygnaly.SterowanieCutscenki:Invoke("oznacz", g.Name))'),
    "kamera_brama": ('local cam = workspace.CurrentCamera local h = game:GetService("Players").LocalPlayer.Character.HumanoidRootPart '
                     'cam.CameraType = Enum.CameraType.Scriptable cam.CFrame = CFrame.lookAt(h.Position + Vector3.new(-12, 6, 0), '
                     'h.Position + Vector3.new(30, 2, 0)) return "ok"'),
    # Teleport (swiat/teleport_chmury): haczyki serwera i klienta
    "tp_serwer": ('local k = workspace:FindFirstChild("TeleportChmury") if not k then return H:JSONEncode({ brak = true }) end '
                  'return H:JSONEncode(J(k.Sygnaly.SterowanieSerwera:Invoke(%s)))'),
    "tp_klient": ('local k = workspace:FindFirstChild("TeleportChmury") if not k then return H:JSONEncode({ brak = true }) end '
                  'return H:JSONEncode(J(k.Sygnaly.SterowanieKlienta:Invoke(%s)))'),
    "poz": HRP + 'return H:JSONEncode(J(hrp.Position))',
    "przestaw": HRP + 'local p = Vector3.new(%f, %f, %f) hrp.Parent:PivotTo(CFrame.lookAt(p, p + Vector3.new(%f, 0, 0))) '
                      'hrp.AssemblyLinearVelocity = Vector3.zero return "ok"',
    "potwor_w_strefie": KB + ('local naj for _, c in k.Stan:GetChildren() do if c:GetAttribute("Strefa") == "%s" '
                              'and c:GetAttribute("Stan") ~= "zajety" then naj = c break end end '
                              'if not naj then return H:JSONEncode({}) end '
                              'return H:JSONEncode({ id = naj.Name, p = J(naj:GetAttribute("Pozycja")), '
                              'poziom = naj:GetAttribute("Poziom"), gatunek = naj:GetAttribute("Gatunek") })'),
    "pozycja_potwora": KB + 'local c = k.Stan:FindFirstChild("%s") return H:JSONEncode(J(c and c:GetAttribute("Pozycja") or false))',
    "klient_potworow": KB + 'return H:JSONEncode(J(k.Sygnaly.SterowanieKlienta:Invoke("stan")))',
    "walcz": KB + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s"))',
    "bohater_t1": KB + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("bohater", "%s", "%s"))',
    "odtw": 'return H:JSONEncode(J(workspace.TestWalki2.Sygnaly.Sterowanie:Invoke(%s)))',
    "kamera_zwykla": ('local c = workspace.CurrentCamera local p = game:GetService("Players").LocalPlayer '
                      'local h = p.Character and p.Character:FindFirstChildOfClass("Humanoid") c.CameraType = Enum.CameraType.Custom '
                      'if h then c.CameraSubject = h end return "ok"'),
    "kamera_za": ('local cam = workspace.CurrentCamera local p = game:GetService("Players").LocalPlayer '
                  'local h = p.Character and p.Character:FindFirstChild("HumanoidRootPart") if not h then return "brak" end '
                  'local f = h.CFrame.LookVector cam.CameraType = Enum.CameraType.Scriptable '
                  'cam.CFrame = CFrame.lookAt(h.Position - f * 10 + Vector3.new(0, 4, 0), h.Position + f * 6) return "ok"'),
    "podpowiedz": KB + ('local st = k.Sygnaly.SterowanieKlienta:Invoke("stan") return H:JSONEncode({ podpowiedz = st.podpowiedz, '
                        'najblizszy = st.najblizszy, walka = st.walka })'),
    "wybor_klasy": ('local H = game:GetService("HttpService") local p = game:GetService("Players").LocalPlayer '
                    'local g = p.PlayerGui:FindFirstChild("ClassSelect") local c = workspace.CurrentCamera '
                    'return H:JSONEncode({ ekran = g ~= nil and g.Enabled, kamera = c.CameraType.Name, '
                    'podpowiedzi = game:GetService("ProximityPromptService").Enabled and p:GetAttribute("Class") ~= nil and p:GetAttribute("Race") ~= nil })'),
    "bez_nazwy": ('local SG = game:GetService("StarterGui") for _, t in { Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Chat } do '
                  'pcall(function() SG:SetCoreGuiEnabled(t, false) end) end return "ok"'),
    "gotowy_klient": 'local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)',
    "imie": 'return game:GetService("Players"):GetPlayers()[1].Name',
    "sledz_banery": (KB + 'local pg = game:GetService("Players").LocalPlayer.PlayerGui k:SetAttribute("ProbaBanery", "") '
                     'pg.DescendantAdded:Connect(function(d) if d:IsA("TextLabel") and not d:FindFirstAncestor("BramaDymek") then task.wait(0.1) '
                     'local t = d.Text if string.find(t, "DEFEATED!", 1, true) or string.find(t, "OPEN!", 1, true) then '
                     'k:SetAttribute("ProbaBanery", (k:GetAttribute("ProbaBanery") or "") .. t .. "|") end end end) return "ok"'),
    "scena": KB + ('local s = k:FindFirstChild("ScenaLokalna") local n = {} if s then for _, d in s:GetDescendants() do '
                   'if d:IsA("Model") and d:GetAttribute("Lokalny") then table.insert(n, d.Name) end end end '
                   'return H:JSONEncode(n)'),
    "punkt_jajka": ('local jb = workspace:FindFirstChild("JajkaBiomowPodglad") local p = jb and jb:FindFirstChild("Punkt Jajko Pustyni") '
                    'return H:JSONEncode(J(p and p.Position or false))'),
    "kamera_na": ('local cam = workspace.CurrentCamera local p = game:GetService("Players").LocalPlayer '
                  'local h = p.Character and p.Character:FindFirstChild("HumanoidRootPart") if not h then return "brak" end '
                  'cam.CameraType = Enum.CameraType.Scriptable local c = Vector3.new(%f, %f, %f) '
                  'cam.CFrame = CFrame.lookAt(h.Position + (h.Position - c).Unit * 8 + Vector3.new(0, 4, 0), c) return "ok"'),
    # zdarzenia jajek u klienta (wyklucie / odmowa z tekstem) — do atrybutu gracza ProbaJajka
    "sluchaj_jajek": ('local p = game:GetService("Players").LocalPlayer p:SetAttribute("ProbaJajka", "") '
                      'local e = game:GetService("ReplicatedStorage"):WaitForChild("JajkoKoroweZdarzenia", 5) '
                      'if not e then return "brak" end e.OnClientEvent:Connect(function(rodzaj, a, b) '
                      'p:SetAttribute("ProbaJajka", (p:GetAttribute("ProbaJajka") or "") .. tostring(rodzaj) .. ":" '
                      '.. (if type(a) == "string" then a else typeof(a)) .. "|") end) return "ok"'),
    # zapas, gdy prawdziwe E nie doszło do podpowiedzi (okno Studio bez fokusu): przytrzymanie podpowiedzi z klienta
    "przytrzymaj": ('local jb = workspace:FindFirstChild("JajkaBiomowPodglad") local p = jb and jb:FindFirstChild("Punkt Jajko Pustyni") '
                    'local pp = p and p:FindFirstChild("PodpowiedzJajka") if not pp then return "brak" end '
                    'pp:InputHoldBegin() task.wait(0.1) pp:InputHoldEnd() return "ok"'),
    # scenka klucza bramy krain (swiat/bramy_krain): po otworzBrame w Dżungli kot otwiera bramę Pustyni, gdy wokół spokój —
    # trzyma kamerę i postać, więc E przy jajku nie działa, póki nie skończy (pierwsza próba 17.12, P07)
    "brama_krain": ('local b = workspace:FindFirstChild("BramyKrain") if not b then return H:JSONEncode({ brak = true }) end '
                    'local s = b.Sygnaly.SterowanieKlienta:Invoke("stan") local x = s and s.pustynia '
                    'return H:JSONEncode({ stan = x and x.stan, etap = x and x.etap, kamera = workspace.CurrentCamera.CameraType.Name })'),
    # diagnoza stanowiska jajka (serwer i klient): punkt, podpowiedź, odległość gracza, atrybuty modelu
    "diag_jajka": ('local H = game:GetService("HttpService") local jb = workspace:FindFirstChild("JajkaBiomowPodglad") '
                   'local p = jb and jb:FindFirstChild("Punkt Jajko Pustyni") local pp = p and p:FindFirstChild("PodpowiedzJajka") '
                   'local m = jb and jb:FindFirstChild("Jajko Pustyni") local g = game:GetService("Players"):GetPlayers()[1] '
                   'local h = g and g.Character and g.Character:FindFirstChild("HumanoidRootPart") '
                   'local pps = game:GetService("ProximityPromptService") '
                   'return H:JSONEncode({ kontener = jb ~= nil, punkt = p ~= nil, pp = pp ~= nil, '
                   'ppEnabled = pp and pp.Enabled, ppText = pp and pp.ObjectText, ppAkcja = pp and pp.ActionText, '
                   'ppDystans = pp and pp.MaxActivationDistance, model = m ~= nil, jajkoId = m and m:GetAttribute("JajkoId"), '
                   'zajety = m and m:GetAttribute("Zajety"), '
                   'odleglosc = (h and p) and (h.Position - p.Position).Magnitude, odlModel = (h and m) and (h.Position - m:GetPivot().Position).Magnitude, '
                   'pozycja = h and { h.Position.X, h.Position.Y, h.Position.Z }, ppsEnabled = pps.Enabled, dzieci = jb and #jb:GetChildren() })'),
    # P09 okno Index (18.12.2026, zakładka DESERT): otwarcie, odczyt zakładek krain / kafli / wiersza jajka, zamknięcie
    "index_otworz": ('local p = game:GetService("Players").LocalPlayer local g = p.PlayerGui:WaitForChild("OknoIndeksu", 10) '
                     'if not g then return "brak" end if not g.Enabled then game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("Index") '
                     'task.wait(1) end return tostring(g.Enabled)'),
    "index_zamknij": ('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("OknoIndeksu") '
                      'if g and g.Enabled then game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("Index") end return "ok"'),
    "index_items": ('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("OknoIndeksu") '
                    'local w = g and g.Holder.Panel.Wnetrze local rt = w and w:FindFirstChild("RealmTabs") '
                    'local pu = rt and rt:FindFirstChild("Realm_pustynia") local hint = rt and rt:FindFirstChild("Hint") '
                    'local ostatnia = nil for _, d in rt:GetChildren() do if d.Name:find("^Realm_") and d.Visible then '
                    'if not ostatnia or d.AbsolutePosition.X > ostatnia.AbsolutePosition.X then ostatnia = d end end end '
                    'local n, grupy = 0, {} for _, d in w.List:GetDescendants() do if d.Name:find("^Item_") then n += 1 end end '
                    'for _, d in w.List:GetChildren() do if d:IsA("GuiObject") then table.insert(grupy, d.Name) end end '
                    'return H:JSONEncode({ zakladka = pu ~= nil, widoczna = pu and pu.Visible, licznik = pu and pu.Count.Text, '
                    'etykieta = pu and pu.Label.Text, prawyKrawedz = ostatnia and (ostatnia.AbsolutePosition.X + ostatnia.AbsoluteSize.X), '
                    'tekstLewy = hint and (hint.AbsolutePosition.X + hint.AbsoluteSize.X - hint.TextBounds.X), kafle = n, grupy = grupy })'),
    "index_pety": ('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("OknoIndeksu") '
                   'local l = g.Holder.Panel.Wnetrze.List local egg = l:FindFirstChild("Egg_pustynia") '
                   'local n, ikony = 0, 0 if egg then for _, d in egg:GetChildren() do if d.Name:find("^Pet_") then n += 1 '
                   'local ic = d:FindFirstChild("Icon") if ic and ic.Image ~= "" then ikony += 1 end end end end '
                   'local jajo = egg and egg:FindFirstChild("Egg") local licznik = egg and egg:FindFirstChild("Count") '
                   'local wiersze = {} for _, d in l:GetChildren() do if d.Name:find("^Egg_") then table.insert(wiersze, d.Name) end end '
                   'return H:JSONEncode({ wiersz = egg ~= nil, jajo = jajo and jajo.Image, licznik = licznik and licznik.Text, '
                   'pety = n, ikony = ikony, wiersze = wiersze, canvas = l.CanvasSize.Y.Offset })'),
    "index_do_dolu": ('local l = game:GetService("Players").LocalPlayer.PlayerGui.OknoIndeksu.Holder.Panel.Wnetrze.List '
                      'l.CanvasPosition = Vector2.new(0, 99999) return "ok"'),
    "proba_jajka": 'return tostring(game:GetService("Players").LocalPlayer:GetAttribute("ProbaJajka") or "")',
    "prompty": ('local H = game:GetService("HttpService") local n = {} for _, d in workspace:GetDescendants() do '
                'if d:IsA("ProximityPrompt") and d.Enabled then local b = d.Parent '
                'if b and b:IsA("BasePart") and string.find(b.Name, "Pustyni", 1, true) then '
                'table.insert(n, b.Name .. ":" .. d.ActionText .. ":" .. d.ObjectText) end end end return H:JSONEncode(n)'),
}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def sprawdz_kod():
    import luau_mini as LM
    bledy = []
    for nazwa, szablon in KOD.items():
        kod = re.sub(r"%[df]", "0", re.sub(r"%s", "x0", szablon.replace('"%s"%s', '"x0", x0')))
        if "J(" in kod and "local function J" not in kod:
            kod = J + kod
        if "H:" in kod and "local H" not in kod:
            kod = 'local H = game:GetService("HttpService") ' + kod
        try:
            LM.Parser(kod, nazwa, LM.Interpreter()).program()
        except LM.BladSkladni as e:
            bledy.append("%s: %s" % (nazwa, e))
    print("sprawdz: %d kawałków Luau, %s" % (len(KOD), "OK" if not bledy else "BŁĘDY:\n  " + "\n  ".join(bledy)))
    return 0 if not bledy else 1


def ostatni_lup(tekst):
    m = re.search(r":(\w+):(\w+):(\d+)z:(\d+)xp$", tekst or "")
    return (m.group(1), m.group(2), int(m.group(3)), int(m.group(4))) if m else None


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
    tylko_jajko = "--tylko-jajko" in argv  # 18.12: tylko P07+P08 (z otwarciem bramy Dżungli, bez walk)
    tylko_tp = "--tylko-teleport" in argv  # 18.12: tylko P10+P08 (płytka DESERT w teleporcie, np. po zmianie miniatury)
    os.makedirs(wyj, exist_ok=True)
    os.makedirs(KLATKI, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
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
                except Exception as e:  # noqa: BLE001
                    if i == proby - 1:
                        raise
                    log("luau: ponawiam po błędzie:", str(e)[:200])
                    time.sleep(8)

        def js(kod, dm):
            if "local H" not in kod:
                kod = 'local H = game:GetService("HttpService") ' + kod
            w = json.loads(luau(J + kod, dm))
            return {} if w == [] else w

        def stan_studio():
            return call("get_studio_state")["text"]

        def zrzut(nazwa):
            if bez_zrzutow:
                return
            r = call("screen_capture", {"capture_id": "pustynia_" + nazwa}, timeout=150)
            if r["is_error"] or not r.get("images"):
                log("zrzut %s: BŁĄD %s" % (nazwa, r["text"][:120]))
                return
            if Image is not None:
                im = Image.open(io.BytesIO(r["images"][0])).convert("RGB")
                if im.width > 1280:
                    im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
                im.save(os.path.join(KLATKI, nazwa + ".jpg"), "JPEG", quality=85)
            log("zrzut", nazwa)

        def lista(nazwy):
            return ", ".join('"%s"' % n for n in nazwy)

        def kont(nazwa, atrybuty, dm="Server"):
            return js(KOD["kont_atr"] % (nazwa, lista(atrybuty)), dm)

        def gracz(atrybuty):
            return js(KOD["gracz_atr"] % lista(atrybuty), "Server")

        def ustaw(kontener, atrybut, wartosc, dm="Server"):
            luau(KOD["ustaw_atr"] % (kontener, atrybut, wartosc), dm)

        def hak(kontener, sygnal, polecenie, *argi, dm="Server"):
            a = "".join(", " + ("nil" if x is None else json.dumps(x)) for x in argi)
            return js(KOD["hak"] % (kontener, sygnal, polecenie, a), dm)

        def pas(kontener, polecenie, *argi):
            return hak(kontener, "SterowaniePasa", polecenie, *argi)

        def poz():
            return js(KOD["poz"], "Server")

        def przestaw(x, y, z, kier=1.0):
            luau(KOD["przestaw"] % (x, y, z, kier), "Server")

        def nacisnij(klawisz):
            call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": klawisz}]})

        def klik(sciezka):
            r = call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                {"action": "moveTo", "instance_path": "LocalPlayer.PlayerGui." + sciezka},
                {"action": "mouseButtonClick", "mouse_button": "left"}]})
            return not r["is_error"]

        def czekaj_na(warunek, limit, co=0.5):
            t0 = time.time()
            while time.time() - t0 < limit:
                w = warunek()
                if w:
                    return w
                time.sleep(co)
            return None

        def klient_potworow():
            return js(KOD["klient_potworow"], "Client")

        def odtw(polecenie):
            return js(KOD["odtw"] % polecenie, "Client")

        def walka_trwa():
            return klient_potworow().get("walka")

        def dokoncz_walke():
            czekaj_na(lambda: odtw('"stan"').get("faza") == "odtwarzanie", 10, 0.4)
            odtw('"przewinDo", 1000')
            time.sleep(3.0)
            odtw('"zamknij"')
            czekaj_na(lambda: not walka_trwa(), 30, 1.0)
            time.sleep(1.0)
            luau(KOD["kamera_zwykla"], "Client")

        def zacznij_walke(strefa):
            for _ in range(25 if strefa == "straznik" else 4):
                cel = js(KOD["potwor_w_strefie"] % strefa, "Server")
                if not cel.get("id"):
                    time.sleep(3)
                    continue
                jak = None
                for _ in range(6):
                    p = js(KOD["pozycja_potwora"] % cel["id"], "Server")
                    if not p:
                        break
                    przestaw(p[0] - 5, p[1] + 3.2, p[2], 1.0)
                    luau(KOD["kamera_za"], "Client")
                    time.sleep(0.6)
                    pp = js(KOD["podpowiedz"], "Client")
                    if pp.get("podpowiedz") and pp.get("najblizszy") == cel["id"]:
                        nacisnij("E")
                        jak = "E"
                        break
                if not czekaj_na(walka_trwa, 5, 0.4):
                    luau(KOD["walcz"] % cel["id"], "Client")
                    jak = "haczyk walcz (E nie zadziałało)"
                if czekaj_na(walka_trwa, 8, 0.4):
                    cel["jak"] = jak
                    return cel
                luau(KOD["kamera_zwykla"], "Client")
            return None

        def walka(strefa, zrzut_nazwa=None):
            przed = kont(KONT, ["SerwerOstatniaWalka", "SerwerLicznikWalk"])
            cel = zacznij_walke(strefa)
            if not cel:
                return {"blad": "walka nie ruszyła", "strefa": strefa}
            time.sleep(2.5)
            scena = js(KOD["scena"], "Client")
            if zrzut_nazwa:
                zrzut(zrzut_nazwa)
            dokoncz_walke()
            time.sleep(1.5)
            po = kont(KONT, ["SerwerOstatniaWalka", "SerwerLicznikWalk"])
            return {"cel": cel, "przed": przed, "po": po, "scena": scena}

        def p07_p09():
            """P07 (kupno jajka) i P09 (Index) — też osobno: --tylko-jajko (z P08)."""
            # ================================================================ P07 jajko Pustyni
            pj = js(KOD["punkt_jajka"], "Server")
            # scenka klucza bramy startuje dopiero, gdy gracz jest w krainie bramy (za Dżunglą, tam stoi jajko) i panuje spokój
            # (2,5 s) — po walkach gracz stoi na arenie Pustyni, więc najpierw stajemy przy jajku, potem czekamy, aż scenka
            # się skończy (stan „otwarta”, kamera Custom, podpowiedzi E znów włączone); E w jej trakcie nic nie robi
            # (18.12: tak wyglądał „błąd P07” — to nie błąd gry)
            if pj:
                przestaw(pj[0] - 5, pj[1], pj[2], 1.0)
            bk = js(KOD["brama_krain"], "Client")
            if not bk.get("brak"):
                bk = czekaj_na(lambda: (lambda x: x if (x.get("stan") == "otwarta" and x.get("kamera") == "Custom") else None)(
                    js(KOD["brama_krain"], "Client")), 120, 1.0) or js(KOD["brama_krain"], "Client")
                time.sleep(1.5)
            zapisz("P07_brama_krain", bk)
            prompty = js(KOD["prompty"], "Client")
            luau(KOD["gracz_ustaw"] % ("Gold", "5000"), "Server")
            time.sleep(1.0)
            e0 = gracz(["Gold", "PetyKupioneJajkaPustyni"])
            sl = luau(KOD["sluchaj_jajek"], "Client")
            jak = None
            if pj:
                przestaw(pj[0] - 5, pj[1], pj[2], 1.0)
                time.sleep(1.0)
                luau(KOD["kamera_na"] % (pj[0], pj[1], pj[2]), "Client")
                time.sleep(1.0)
                diag = {"serwer": js(KOD["diag_jajka"], "Server"), "klient": js(KOD["diag_jajka"], "Client")}
                zapisz("P07_diag", diag)
                log("diag jajka:", json.dumps(diag, ensure_ascii=False))
                nacisnij("E")
                jak = "E"
                if not czekaj_na(lambda: luau(KOD["proba_jajka"], "Client"), 4, 0.5):
                    luau(KOD["przytrzymaj"], "Client")
                    jak = "przytrzymanie podpowiedzi z klienta (E nie doszło)"
                time.sleep(4.0)
                zrzut("03_jajko_pustyni")
            kupione = czekaj_na(lambda: (lambda a: a if (a.get("Gold") or 0) < (e0.get("Gold") or 0) else None)(
                gracz(["Gold", "PetyKupioneJajkaPustyni"])), 20, 1.0) or gracz(["Gold", "PetyKupioneJajkaPustyni"])
            kam = czekaj_na(lambda: (lambda w: w if w.get("kamera") == "Custom" else None)(js(KOD["wybor_klasy"], "Client")), 40, 1.5) \
                or js(KOD["wybor_klasy"], "Client")
            luau(KOD["kamera_zwykla"], "Client")
            zdarz = luau(KOD["proba_jajka"], "Client")
            zapisz("P07", {"punkt": pj, "prompty": prompty, "przed": e0, "po": kupione, "kamera_po": kam, "jak": jak,
                           "sluchacz": sl, "zdarzenia": zdarz})
            punkt("P07", (e0.get("Gold") or 0) - (kupione.get("Gold") or 0) == CENA_JAJKA
                  and (kupione.get("PetyKupioneJajkaPustyni") or 0) > (e0.get("PetyKupioneJajkaPustyni") or 0)
                  and kam.get("kamera") == "Custom",
                  "Gold %s→%s, kupione %s→%s, %s, zdarzenia %s, prompty %s, kamera po scence %s" % (
                      e0.get("Gold"), kupione.get("Gold"), e0.get("PetyKupioneJajkaPustyni"),
                      kupione.get("PetyKupioneJajkaPustyni"), jak, zdarz, prompty, kam.get("kamera")))

            # ================================================================ P09 Index: zakładka DESERT i wiersz jajka (18.12.2026)
            luau(KOD["kamera_zwykla"], "Client")
            ok_o = luau(KOD["index_otworz"], "Client")
            time.sleep(1.0)
            rt = "OknoIndeksu.Holder.Panel.Wnetrze.RealmTabs.Realm_pustynia"
            klik("OknoIndeksu.Holder.Panel.TabItems")
            time.sleep(1.0)
            klik(rt)
            time.sleep(1.5)
            it = js(KOD["index_items"], "Client")
            zrzut("04_index_desert_items")
            klik("OknoIndeksu.Holder.Panel.TabPets")
            time.sleep(2.0)
            luau(KOD["index_do_dolu"], "Client")
            time.sleep(0.8)
            pt = js(KOD["index_pety"], "Client")
            zrzut("05_index_desert_pets")
            luau(KOD["index_zamknij"], "Client")
            zapisz("P09", {"otwarte": ok_o, "items": it, "pety": pt})
            bez_nakladki = it.get("tekstLewy") is None or it.get("prawyKrawedz") is None or it["tekstLewy"] >= it["prawyKrawedz"] - 2
            punkt("P09_items", it.get("zakladka") is True and it.get("widoczna") is True and it.get("etykieta") == "DESERT"
                  and (it.get("kafle") or 0) > 0 and bez_nakladki,
                  "okno %s, zakładka DESERT %s, licznik %s, kafli %s, grupy %s, podpowiedź bez nakładki: %s" % (
                      ok_o, it.get("widoczna"), it.get("licznik"), it.get("kafle"), it.get("grupy"), bez_nakladki))
            punkt("P09_pety", pt.get("wiersz") is True and str(pt.get("jajo") or "").startswith("rbxassetid://")
                  and (pt.get("pety") or 0) >= 5 and pt.get("ikony") == pt.get("pety"),
                  "wiersz Egg_pustynia %s, jajo %s, licznik %s, pety %s (ikony %s), wiersze %s" % (
                      pt.get("wiersz"), pt.get("jajo"), pt.get("licznik"), pt.get("pety"), pt.get("ikony"), pt.get("wiersze")))

        def p10():
            """P10: Teleport z miasteczka do Pustyni (Karol 18.12, zadanie: otwarcie Pustyni, D-302)."""
            # ================================================================ P10 teleport: płytka DESERT
            luau(KOD["kamera_zwykla"], "Client")
            portal = js(KOD["tp_serwer"] % '"portal", "ustaw", "odblokowany"', "Server")  # D-205, bez zapisu
            do_miasta = js(KOD["tp_serwer"] % '"przenies", "miasteczko"', "Server")
            time.sleep(3.0)
            st_s = js(KOD["tp_serwer"] % '"stan"', "Server")
            cof0 = kont(KONT, ["LicznikCofniec"]).get("LicznikCofniec") or 0
            o = {}
            for _ in range(5):
                o = js(KOD["tp_klient"] % '"otworz"', "Client")
                if o.get("ok"):
                    break
                time.sleep(2.0)

            def tp_stan():
                return js(KOD["tp_klient"] % '"stan"', "Client")

            wyb = czekaj_na(lambda: (lambda s: s if (s.get("biezacy") or {}).get("faza") == "wybor" else None)(tp_stan()),
                            15, 0.3) or tp_stan()
            js(KOD["tp_klient"] % '"kursor", "pustynia"', "Client")
            time.sleep(0.8)
            zrzut("07_teleport_desert")
            w = js(KOD["tp_klient"] % '"wybierz", "pustynia"', "Client")
            st1 = czekaj_na(lambda: (lambda s: s if ((s.get("biezacy") or {}).get("faza") == "wybor_punktu" or not s.get("trwa"))
                                     else None)(tp_stan()), 15, 0.3) or tp_stan()
            punkty = (st1.get("biezacy") or {}).get("faza") == "wybor_punktu"
            pk = None
            if punkty:
                time.sleep(1.2)
                zrzut("08_teleport_punkty_pustyni")
                pk = js(KOD["tp_klient"] % '"punkt", "start"', "Client")
            kon = czekaj_na(lambda: (lambda s: s if not s.get("trwa") else None)(tp_stan()), 30, 0.4) or tp_stan()
            time.sleep(3.0)
            luau(KOD["kamera_zwykla"], "Client")
            p_po = poz()
            if not punkty:
                time.sleep(1.0)
                zrzut("08_po_teleporcie_pustynia")
            cof1 = kont(KONT, ["LicznikCofniec"]).get("LicznikCofniec") or 0
            st_s2 = js(KOD["tp_serwer"] % '"stan"', "Server")
            odl = ((p_po[0] - 2374) ** 2 + (p_po[2] + 700) ** 2) ** 0.5 if p_po else 1e9
            zapisz("P10", {"portal": portal, "do_miasta": do_miasta, "odblokowane": st_s.get("odblokowane"),
                           "otworz": o, "wybor": {"faza": (wyb.get("biezacy") or {}).get("faza"), "zamkniete": wyb.get("zamkniete")},
                           "wybierz": w, "punkty": punkty, "punkt_start": pk, "koniec": {"trwa": kon.get("trwa"),
                           "ostatnie": kon.get("ostatnie")}, "poz": p_po, "odl_od_oazy": odl, "cofniecia": [cof0, cof1],
                           "serwer_ostatni": st_s2.get("ostatni")})
            punkt("P10", "pustynia" in (st_s.get("odblokowane") or []) and o.get("ok") is True
                  and (wyb.get("biezacy") or {}).get("faza") == "wybor" and "pustynia" not in (wyb.get("zamkniete") or [])
                  and w.get("ok") is True and w.get("zamknieta") is not True and (not punkty or (pk or {}).get("ok") is True)
                  and kon.get("trwa") is False and odl < 12 and cof1 == cof0,
                  "DESERT odblokowana %s, otworz %s, zamknięte w oknie %s, wybierz %s, punkty krainy %s (Start %s), "
                  "lądowanie x %.0f z %.0f (od Oazy %.1f st), cofnięć %s→%s" % (
                      "pustynia" in (st_s.get("odblokowane") or []), o, wyb.get("zamkniete"), w, punkty, pk,
                      (p_po or [0, 0, 0])[0], (p_po or [0, 0, 0])[2], odl, cof0, cof1))

        def p11():
            """P11: przelot pierwszego wejścia w Pustyni i quest DESERT EXPLORER (Karol 18.12, zadanie: braki Pustyni)."""
            # ================================================================ P11 przelot pierwszego wejścia
            luau(KOD["kamera_zwykla"], "Client")
            G11 = {"przelot": None, "zatrzymanie": None}
            nowa = PP.dopasuj(luau, "pustynia", G11)            # False = Pustynia gra stary przelot pasa (brak wpisu cutscenki)
            przestaw(2330, 3.2, -700)                             # Dżungla tuż przed Pustynią (prostokąt Pustyni od x 2356)
            time.sleep(1.5)
            luau(KOD["cutscenki_zapomnij"], "Server")
            time.sleep(0.8)
            a0 = gracz(["WidzialPrzelotPustyni"]).get("WidzialPrzelotPustyni")
            q0 = js(KOD["quest_pustynia"], "Client").get("q") or {}      # po „zapomnij” atrybut jest false → quest nie jest gotowy
            licz0 = PP.licznik(luau, "pustynia", 0)
            przestaw(2380, 3.2, -700)                             # wejście do Oazy Przybycia
            fazy, t_trwa, t0 = [], None, time.time()
            plan = [(1.4, "09_przelot_wydmy"), (6.9, "10_przelot_straznik")]   # plansza „DESERT” + podpis przystanku; arena ze Strażnikiem
            while time.time() - t0 < 40:
                gs = PP.scal_gracza(luau, "pustynia", {})
                if not fazy or fazy[-1][0] != gs.get("faza"):
                    fazy.append((gs.get("faza"), round(time.time() - t0, 1)))
                if gs.get("faza") == "trwa" and t_trwa is None:
                    t_trwa = time.time()
                if plan and PP.pora_na_zrzut(luau, "pustynia", plan, t_trwa, time.time()):
                    zrzut(plan.pop(0)[1])
                    continue
                if gs.get("faza") == "brak" and len(fazy) > 1:
                    break
                time.sleep(0.3)
            time.sleep(1.5)
            gs = PP.scal_gracza(luau, "pustynia", {})
            kp = PP.scal_klienta(luau, "pustynia", {})
            ost = kp.get("ostatniPrzelot") or {}
            a1 = gracz(["WidzialPrzelotPustyni"]).get("WidzialPrzelotPustyni")
            licz1 = PP.licznik(luau, "pustynia", 0)
            time.sleep(1.5)
            q1 = js(KOD["quest_pustynia"], "Client").get("q") or {}
            nazwy = [f[0] for f in fazy]
            zapisz("P11", {"cutscenka_przejela": nowa, "fazy": fazy, "ostatni": ost, "kamera": kp.get("kamera"), "atrybut": [a0, a1],
                           "pamiec": (gs.get("pamiec") or {}), "liczniki": [licz0, licz1], "quest": [q0, q1]})
            punkt("P11", nowa and "trwa" in nazwy and nazwy[-1] == "brak" and ost.get("ok") is True and ost.get("ryk") is True
                  and abs((ost.get("czas") or 0) - (G11["przelot"] + 0.5)) < 1.5 and kp.get("kamera") == "Custom"
                  and a0 is not True and a1 is True and (gs.get("pamiec") or {}).get("widzialPrzelotPustyni") is True
                  and licz1 == licz0 + 1,
                  "przejęła cutscenka %s, fazy %s, lot %s s, ryk %s, napis %s, kamera %s, WidzialPrzelotPustyni %s→%s, "
                  "licznik %s→%s" % (nowa, nazwy, ost.get("czas"), ost.get("ryk"), ost.get("napisStraznika"), kp.get("kamera"),
                                     a0, a1, licz0, licz1))
            punkt("P11_quest", bool(q1.get("g")) and not q0.get("g") and q1.get("nazwa") == "DESERT EXPLORER",
                  "DESERT EXPLORER przed %s, po %s (nagroda %s %s)" % (q0, q1, q1.get("n"), q1.get("w")))

        def p08():
            # ================================================================ P08 konsola
            kons = call("get_console_output", {}, timeout=60)["text"]
            linie = [x.strip()[:240] for x in kons.splitlines() if any(n in x for n in NASZE)]
            bledy = [x for x in linie if "rror" in x or "błąd" in x.lower() or "Stack" in x]
            wszystkie = [x.strip()[:200] for x in kons.splitlines() if "rror" in x or "Stack Begin" in x]
            zapisz("P08", {"nasze": linie[-80:], "bledy_wszystkie": wszystkie[-40:]})
            punkt("P08", not bledy, "%d wierszy Pustyni/jajek, błędów naszych: %d %s; błędów w całej konsoli: %d" % (
                len(linie), len(bledy), bledy[:3], len(wszystkie)))

        # ================================================================ P00 Edit
        if "Current Studio Mode: Edit" not in stan_studio():
            sys.exit("Studio nie jest w trybie Edit — ta próba sama włącza Play")
        edit = json.loads(luau(KOD["edit"] % lista(AKTORZY), "Edit"))
        zapisz("P00", edit)
        punkt("P00", edit["mapa"] and edit["gra"] and not edit["szkic"] and edit["dzungla"] and edit["stan"] and edit["pety"]
              and edit["teleport"] and all(edit["aktorzy"].values()) and edit["jajaPustyni"] == 1, "w Edit: %s" % edit)
        if not (edit["mapa"] and edit["gra"]):
            sys.exit(2)

        log("Play:", call("start_stop_play", {"is_start": True})["text"][:60])
        imie = None
        try:
            czekaj_na(lambda: "Client" in stan_studio() and luau(KOD["gotowy_klient"], "Client") == "true", 90, 1.0)
            imie = luau(KOD["imie"], "Server")
            luau(KOD["bez_nazwy"], "Client")
            for n in (KONT, "DzunglaPasGra"):
                ustaw(n, "TestBohater", "true")
            ustaw(KONT, "TestBezSesji", "true")
            luau(KOD["gracz_ustaw"] % ("SkipPass", "true"), "Server")
            luau(KOD["gracz_ustaw"] % ("ST_BattleSpeed", "3"), "Server")
            time.sleep(3)
            for n in ("LasPasGra", "BagnoPasGra"):
                pas(n, "otworzBrame")
            pas(KONT, "zapomnijPrzelot")      # stary przelot pasa nie przeszkadza (przejmuje go CutscenkaBiomu)
            # 18.12 (zadanie: braki Pustyni): przelot pierwszego wejścia (CutscenkaBiomu) sprawdza dopiero P11 — wcześniej
            # wszystkie biomy „widziane”, bo przelot trzyma kamerę i blokuje walki (także po scence bramy Dżungli: „zamów”)
            PP.oznacz(luau, ["las", "bagno", "dzungla", "pustynia"])
            if tylko_jajko or tylko_tp:       # sama próba kupna jajka / teleportu: bez walk
                for _ in range(20):
                    w = js(KOD["wybor_klasy"], "Client")
                    if not w["ekran"] and w["kamera"] == "Custom" and w["podpowiedzi"]:
                        break
                    nacisnij("Return")
                    time.sleep(1.5)
                # 18.12 (D-302): bez przełącznika — Dżungla zdejmuje ZaBrama sama (mapa PustyniaPas)
                czekaj_na(lambda: not js(KOD["za_brama"] % "DzunglaPasGra", "Server").get("zaBrama"), 15, 0.5)
                # jajko stoi za bramą Dżungli (cofnięcie do x 2344 bez PokonalStraznikaDzungli) — jak P03 otwieramy ją,
                # co uruchamia scenkę klucza; P07 czeka, aż się skończy (stan „otwarta”, kamera Custom)
                pas("DzunglaPasGra", "otworzBrame")
                if tylko_tp:                  # po scence klucza (stan „otwarta”, kamera Custom) — jak P07 przed P10
                    czekaj_na(lambda: (lambda x: x if (x.get("brak") or (x.get("stan") == "otwarta" and x.get("kamera") == "Custom"))
                                        else None)(js(KOD["brama_krain"], "Client")), 60, 1.0)
                    time.sleep(3.0)
                    p10()
                    p08()
                    return 0
                p07_p09()
                p08()
                return 0

            # ================================================================ P01 gotowość
            g = czekaj_na(lambda: (lambda a: a if a.get("SerwerGotowy") and a.get("SerwerPasaGotowy") else None)(
                kont(KONT, ["SerwerGotowy", "SerwerPasaGotowy", "StanMapy", "StanBiomu", "SzablonyGotowe", "Potworow",
                            "ZgodnoscLogiki", "ZgodnoscLogikiPasa", "AktorzyPustyniSerwer"])), 60, 1.0) or {}
            kl = czekaj_na(lambda: (lambda a: a if a.get("KlientGotowy") and a.get("KlientPasaGotowy") else None)(
                kont(KONT, ["KlientGotowy", "KlientTryb", "KlientPasaGotowy", "AktorzyPustyniKlient"], "Client")), 60, 1.0) or {}
            dz = js(KOD["za_brama"] % "DzunglaPasGra", "Server")
            zapisz("P01", {"serwer": g, "klient": kl, "dzungla": dz})
            punkt("P01", g.get("StanMapy") == "ok" and g.get("StanBiomu") == "ok" and g.get("SzablonyGotowe") is True
                  and g.get("AktorzyPustyniSerwer") == "ok" and kl.get("AktorzyPustyniKlient") == "ok"
                  and kl.get("KlientTryb") == "aktorzy" and dz.get("zaBrama") is False and dz.get("nastepny") is True,
                  "serwer %s | klient %s | Dżungla %s" % (g, kl, dz))
            for _ in range(20):
                w = js(KOD["wybor_klasy"], "Client")
                if not w["ekran"] and w["kamera"] == "Custom" and w["podpowiedzi"]:
                    break
                nacisnij("Return")
                time.sleep(1.5)

            # ================================================================ P02 brama Pustyni bez przełącznika (18.12, D-302)
            mp = js(KOD["mapa_play"], "Server")
            dz2 = js(KOD["za_brama"] % "DzunglaPasGra", "Server")
            zapisz("P02", {"mapa": mp, "dzungla": dz2})
            punkt("P02", mp.get("jest") is True and mp.get("wygenerowane") is True and mp.get("proba") is False
                  and mp.get("ile") == 1 and (mp.get("czesci") or 0) > 1000
                  and dz2.get("zaBrama") is False and dz2.get("nastepny") is True,
                  "mapa w Play %s | Dżungla bez przełącznika %s" % (mp, dz2))

            # ================================================================ P03 prawo wejścia
            pas("DzunglaPasGra", "zamknijBrame")
            tp0 = js(KOD["tp_serwer"] % '"stan"', "Server").get("odblokowane") or []
            u0 = js(KOD["uchwyt"], "Server")
            cof0 = kont(KONT, ["LicznikCofniec"]).get("LicznikCofniec") or 0
            przestaw(2600, 3.2, -700)
            time.sleep(3.0)
            cof1 = kont(KONT, ["LicznikCofniec"]).get("LicznikCofniec") or 0
            p_bez = poz()
            pas("DzunglaPasGra", "otworzBrame")
            tp1 = js(KOD["tp_serwer"] % '"stan"', "Server").get("odblokowane") or []
            u1 = js(KOD["uchwyt"], "Server")
            time.sleep(2.0)
            przestaw(2600, 3.2, -700)
            time.sleep(3.0)
            cof2 = kont(KONT, ["LicznikCofniec"]).get("LicznikCofniec") or 0
            p_z = poz()
            zapisz("P03", {"uchwyt_bez": u0, "uchwyt_z": u1, "cofniecia": [cof0, cof1, cof2], "poz": [p_bez, p_z],
                           "teleport_bez": tp0, "teleport_z": tp1})
            punkt("P03_teleport", "pustynia" not in tp0 and "pustynia" in tp1,
                  "Teleport: bez Strażnika Dżungli %s, po nim %s" % (tp0, tp1))
            # zrzut bramy Dżungli → Pustyni (18.12): bez przelotów kamery (cutscenka biomu, przelot Dżungli), po scence klucza
            luau(KOD["cutscenki_oznacz"], "Server")
            pas("DzunglaPasGra", "zapomnijPrzelot")
            przestaw(2330, 3.2, -700)
            time.sleep(4.0)
            czekaj_na(lambda: (lambda x: x if (x.get("brak") or (x.get("stan") == "otwarta" and x.get("kamera") == "Custom"))
                                else None)(js(KOD["brama_krain"], "Client")), 60, 1.0)
            przestaw(2330, 3.2, -700)
            time.sleep(1.5)
            luau(KOD["kamera_brama"], "Client")
            time.sleep(1.5)
            zrzut("06_brama_pustyni_otwarta")
            luau(KOD["kamera_zwykla"], "Client")
            punkt("P03", cof1 > cof0 and p_bez[0] < 2560 and cof2 == cof1 and p_z[0] > 2560,
                  "bez klucza cofnięć %s→%s (x %.0f), z kluczem %s (x %.0f), uchwyt %s / %s" % (
                      cof0, cof1, p_bez[0], cof2, p_z[0], u0, u1))

            # ================================================================ P04 walki z każdym gatunkiem
            luau(KOD["bohater_t1"] % ("wojownik", "auto"), "Client")
            walki = {}
            for strefa in ("sr1", "sw1", "ts1", "t1"):
                walki[strefa] = walka(strefa, "01_walka_skarabeusz" if strefa == "sr1" else None)
            # 23.12.2026: efekty gatunków to teraz scenki Pawła (swiat/test_walki2/zrodla/Scenka*.luau, D-326), a nie moduł
            # EfektyPustyni z atrybutem OstatnieEfektyPustyni — sprawdzają je próby w swiat/test_walki2/testy
            zapisz("P04", {"walki": walki})
            for strefa, w in walki.items():
                ow = str((w.get("po") or {}).get("SerwerOstatniaWalka") or "")
                licz = ((w.get("po") or {}).get("SerwerLicznikWalk") or 0) > ((w.get("przed") or {}).get("SerwerLicznikWalk") or 0)
                aktor = any(str(n).startswith(GATUNKI[strefa]) for n in w.get("scena") or [])
                punkt("P04_" + strefa, licz and aktor,
                      "%s: %s | aktorzy w scenie %s" % (GATUNKI[strefa], ow, w.get("scena")))

            # ================================================================ P05 łup z danych gracza
            ustaw(KONT, "TestBohater", "nil")
            luau(KOD["gracz_ustaw"] % ("Level", "50"), "Server")
            time.sleep(1.5)
            a0 = gracz(["Level", "XP", "Gold"])
            l0 = kont("StanGracza", ["LicznikLupow", "OstatniLup"])
            w5 = walka("sr1")
            a1 = gracz(["Level", "XP", "Gold"])
            l1 = kont("StanGracza", ["LicznikLupow", "OstatniLup"])
            lup = ostatni_lup(l1.get("OstatniLup"))
            zapisz("P05", {"przed": a0, "po": a1, "lup": lup, "walka": (w5.get("po") or {}).get("SerwerOstatniaWalka")})
            ok5 = (l1.get("LicznikLupow") or 0) > (l0.get("LicznikLupow") or 0) and bool(lup) and lup[0] == KONT
            if ok5 and lup[1] == "wygrana":
                ok5 = (a1.get("Gold") or 0) == (a0.get("Gold") or 0) + lup[2]
            punkt("P05", ok5, "łup %s, Gold %s→%s, XP %s→%s, Level %s→%s" % (
                lup, a0.get("Gold"), a1.get("Gold"), a0.get("XP"), a1.get("XP"), a0.get("Level"), a1.get("Level")))
            ustaw(KONT, "TestBohater", "true")

            # ================================================================ P06 Strażnik Klepsydry
            luau(KOD["sledz_banery"], "Client")
            luau(KOD["bohater_t1"] % ("wojownik", "30"), "Client")
            w_prz = walka("straznik")
            po_prz = gracz(["PokonalStraznikaPustyni"]).get("PokonalStraznikaPustyni")
            luau(KOD["bohater_t1"] % ("zwiadowca", "78"), "Client")
            proby, wygrana = [], False
            for ziarno in (11, 23, 37, 41):
                ustaw(KONT, "ZiarnoTestowe", str(ziarno))
                w = walka("straznik", "02_straznik_klepsydry" if not proby else None)
                proby.append((ziarno, (w.get("po") or {}).get("SerwerOstatniaWalka")))
                wygrana = gracz(["PokonalStraznikaPustyni"]).get("PokonalStraznikaPustyni") is True
                if wygrana:
                    break
            ustaw(KONT, "ZiarnoTestowe", "nil")
            time.sleep(3.0)
            banery = kont(KONT, ["ProbaBanery", "OstatniaPorazkaPustyni"], "Client")
            gory = js(KOD["za_brama"] % KONT, "Server")
            zapisz("P06", {"przegrana": (w_prz.get("po") or {}).get("SerwerOstatniaWalka"), "po_przegranej": po_prz,
                           "proby": proby, "banery": banery, "gory": gory})
            punkt("P06", po_prz is not True and wygrana and "HOURGLASS GUARDIAN DEFEATED!" in (banery.get("ProbaBanery") or "")
                  and "straznik_klepsydry" in str(banery.get("OstatniaPorazkaPustyni"))
                  # 23.12.2026: za bramą stoją Góry (D-328) — tabliczka „wkrótce” (ZaBrama) jest tylko bez następnej krainy
                  and gory.get("zaBrama") is not gory.get("nastepny"),
                  "przegrana → %s, próby %s, banery %s, brama Szczytów %s" % (po_prz, proby, banery, gory))

            p07_p09()
            p10()
            p11()
            p08()
        finally:
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:60])
            for _ in range(60):
                time.sleep(0.5)
                if "Current Studio Mode: Edit" in stan_studio():
                    break
            if imie:
                WYNIKI["_konto"] = imie  # tylko w folderze wyników poza repo
                zapisz("_koniec", time.strftime("%Y-%m-%d %H:%M:%S"))
            print("\nLISTA KONTROLNA:")
            for x in LISTA:
                print("  %s %-4s %s" % x)
            print("\nwyniki: %s | zrzuty: %s" % (wyj, os.path.relpath(KLATKI, REPO)))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
