#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba poradnika v2 w Play — cały przebieg krok po kroku, zrzut każdego kroku (wyniki POZA repo).

    python -B swiat/poradnik/testy/proba_play.py <folder wyników POZA repo> [--studio <id>] [--do <krok>]
                                                  [--ponownie] [--samo] [--bez-zakladania]

Play przez tools/studio_mcp.py (znacznik próby: stan gracza bez prawdziwego zapisu, świeży gracz). Przed Play próba
ustawia na kontenerze Workspace/Poradnik atrybut PoradnikWProbie = true (poradnik ruszy mimo znacznika próby), po Stop
go zdejmuje. Gracz idzie za strzałkami poradnika: w oknach klika dokładnie przycisk, który wskazuje strzałka (środek
z haczyka klienta). Do celów kroków poradnik sam przenosi postać (druga runda 14.12.2026) — próba to sprawdza i nie
przestawia gracza (poza slime'em, do którego gracz idzie sam). Nazwy kont w zapisanych wynikach są maskowane.
Punkty: P01 start (linijka celu, krok krol, wskazówki gry schowane) · P01b przeniesienie przed króla (30.12: ok. 16 st, poza zasięgiem scenki), scenka nie
rusza sama (D-292) · P02 scenka króla ze zdaniem o kotce, brama (gracz podchodzi) · P02b dar Rybek na kroki (D-292) ·
P03 slime (walka, +6 składników) · P03b obwódka na slime'ie · P04 kowal (przeniesienie, wykucie za pełną cenę, pierwsza broń w ręku) ·
P04b blokada poradnika (wydatek spoza kroku odrzucony, dymek odmowy) · P05 ulepszenie oceny (rolki po 15) · P06 mag
(przeniesienie, pełna cena) · P07 biżuteria (cena sakwy) · P08 jajko (przeniesienie, cena jajka) · P09 zagroda
(strzałka na PETS, kursor w oknie petów — Karol 17.12) · P10 drzewko (dar Diamentów, SKILL SLOT I i pierwsza umiejętność klasy — D-297, slot 1) · P11 karczmarz (przeniesienie,
quest) · P12 mistrz gier (przeniesienie, rzut) · P13 pożegnanie, profil (koniec), wskazówki wracają · P14 konsola bez
błędów poradnika · P09b pet nie zakłada się sam,
zakłada go gracz (Karol, 22.12) · P21 życie bohatera nie spada w poradniku ani po nim · P19 król przy gnieździe portalu po zdobyciu Forest Gem (D-292).
Po --do <krok> (D-280, 15.12.2026): --ponownie — P15 ponowne wejście w połowie (haczyk "ponownie": pamięć serwera od zera,
krok i dary z profilu; ten sam krok, bez drugiego daru składników) · --samo (D-282: poradnik obowiązkowy, bez SKIP
TUTORIAL) — P16–P16c ciche zabezpieczenie kroków kowala, biżuterii i jajka (czas kroku haczykiem „czas”, dar kroku),
P17 ponowne wejście po nim (bez drugiego daru), P18 profil „pominiety” z wersji 1365 — poradnik nie wraca.
Telefon: testy/proba_telefon.py (Device Simulator; tam kliknięcia z narzędzi Studio nie trafiają w ekran telefonu, a
VirtualInputManager z execute_luau nie ma uprawnień — próba telefonu ustawia kroki haczykiem i sprawdza geometrię).
"""
import io
import json
import math
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
for _s in (os.path.join(REPO, "swiat", "test_walki_roblox"), os.path.join(REPO, "tools")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

H = 'local H = game:GetService("HttpService") '
GR = 'local gracz = game:GetService("Players"):GetPlayers()[1] '
PK = 'local P = workspace:FindFirstChild("Poradnik") '
KOD = {
    # dziennik zmian typu kamery u klienta z widocznymi w tej chwili ekranami (DisplayOrder ≥ 1) — szukanie, kto zostawia
    # kamerę Scriptable (15.12.2026: w próbie po kuźni kamera została Scriptable i poradnik czekał na koniec „scenki”)
    # Paweł 22.12.2026 (uwagi Karola: „na tutorialu miałem więcej HP”, „czemu mam 210 diamentów”): dziennik życia bohatera
    # (PodgladBohatera = życie z silnika walki), poziomu i Diamentów — wpis przy każdej zmianie, z krokiem poradnika
    "dziennik_zycia": (
        'if _G.PoradnikZycie then return "juz" end local d = {} _G.PoradnikZycie = d local gracz = game:GetService("Players").LocalPlayer '
        'local P = workspace:WaitForChild("Poradnik") local rf = game:GetService("ReplicatedStorage"):WaitForChild("PodgladBohatera", 20) '
        'task.spawn(function() local ost = "" while true do local ok, w = pcall(rf.InvokeServer, rf) '
        'if ok and type(w) == "table" and w.zycie then local z = P.Sygnaly.SterowanieProbyKlienta:Invoke("stan") or {} '
        'local t = string.format("zycie %s, cios %s-%s, poz. %s, Diamenty %s, pet %s", tostring(w.zycie), tostring(w.ciosOd), tostring(w.ciosDo), tostring(gracz:GetAttribute("Level")), '
        'tostring(gracz:GetAttribute("Gems")), tostring(gracz:GetAttribute("PetAktywny"))) '
        'if t ~= ost then ost = t table.insert(d, { krok = z.krok, zycie = w.zycie, gemy = gracz:GetAttribute("Gems"), t = t }) end end '
        'task.wait(1.5) end end) return "ok"'
    ),
    "peta_i_slot": H + ('local o = game:GetService("Players").LocalPlayer.PlayerGui.OknoPetow local pan = o:FindFirstChild("Panel", true) '
                        'local function s(x) local a, b = x.AbsolutePosition, x.AbsoluteSize return { a.X + b.X / 2, a.Y + b.Y / 2 } end '
                        'return H:JSONEncode({ pet = s(pan.Backpack.Pet01), slot = s(pan.EquippedStrip.Slot1) })'),
    "pet_gracza": GR + 'return tostring(gracz:GetAttribute("PetAktywny"))',
    "diag_kamery": (
        'if _G.PoradnikDiagKamery then return "juz" end local d = {} _G.PoradnikDiagKamery = d '
        'local t0 = os.clock() local kam = workspace.CurrentCamera '
        'local function ekrany() local pg = game:GetService("Players").LocalPlayer:FindFirstChild("PlayerGui") local e = {} '
        'if pg then for _, g in pg:GetChildren() do if g:IsA("ScreenGui") and g.Enabled and g.DisplayOrder >= 1 then '
        'table.insert(e, g.Name) end end end table.sort(e) return table.concat(e, ",") end '
        'local function zapis() if #d < 60 then table.insert(d, string.format("%.1f %s [%s]", os.clock() - t0, '
        'kam.CameraType.Name, ekrany())) end end zapis() '
        'kam:GetPropertyChangedSignal("CameraType"):Connect(zapis) return "ok"'
    ),
    "serwer": H + GR + PK + ('if not (gracz and P) then return H:JSONEncode({ brak = true }) end '
                             'local w = P.Sygnaly.SterowanieProby:Invoke("stan", gracz) or {} '
                             'w.zgodnosc = P:GetAttribute("ZgodnoscLogiki") w.trwa = gracz:GetAttribute("PoradnikTrwa") '
                             'w.zloto = gracz:GetAttribute("Gold") w.gemy = gracz:GetAttribute("Gems") '
                             'w.otwarta = gracz:GetAttribute("BramaOtwarta") w.pety = gracz:GetAttribute("PetyLiczba") '
                             'w.zdarzenie = P:GetAttribute("OstatnieZdarzenie") w.uwaga = P:GetAttribute("UwagaUlepszenia") '
                             'local SG = workspace:FindFirstChild("StanGracza") w.bonow = SG and SG:GetAttribute("LicznikBonow") '
                             'w.wydatek = SG and SG:GetAttribute("OstatniWydatek") return H:JSONEncode(w)'),
    "klient": H + PK + 'return H:JSONEncode(P and P.Sygnaly.SterowanieProbyKlienta:Invoke("stan") or { brak = true })',
    # D-297 (Karol 17.12): drzewko gracza po kroku drzewka — SKILL SLOT I, pierwsza umiejętność klasy, slot 1, Diamenty
    "drzewko_gracza": H + GR + ('local D = require(game:GetService("ReplicatedStorage").Shared.SkillTreeData) '
                                'local t = H:JSONDecode(gracz:GetAttribute("SkillTree") or "{}") '
                                'local l = H:JSONDecode(gracz:GetAttribute("SkillLoadout") or "[]") '
                                'local k = gracz:GetAttribute("Class") local u = D.FIRST_CLASS_SKILL[k] '
                                'return H:JSONEncode({ klasa = k, umiejetnosc = u, slot = t[D.TUTORIAL_NODE] or 0, '
                                'poziom = u and t[u] or 0, wybrane = l, gemy = gracz:GetAttribute("Gems"), '
                                'koszt = D.TUTORIAL_COST, wezlow = (function() local n = 0 for _, v in t do if v > 0 then '
                                'n += 1 end end return n end)(), trwa = gracz:GetAttribute("PoradnikTrwa") })'),
    # D-330: questy, jak widzi je okno gracza (o_poziom* pokazują poziom gracza, więc osobno)
    "questy": H + ('local w = game:GetService("ReplicatedStorage").Questy:InvokeServer("stan") '
                   'local r = { ile = 0, gotowe = 0, odebrane = 0, zPostepem = 0, poziomy = "" } '
                   'for _, l in { w.dzienne or {}, w.osiagniecia or {} } do for _, q in l do r.ile += 1 '
                   'if q.odebrane then r.odebrane += 1 elseif q.gotowe then r.gotowe += 1 end '
                   'if string.sub(q.id, 1, 8) == "o_poziom" then r.poziomy ..= q.postep .. "/" .. q.cel .. " " '
                   'elseif q.postep > 0 then r.zPostepem += 1 end end end return H:JSONEncode(r)'),
    # D-292: wydatek spoza bieżącego kroku (zaklęcie w kroku kowala) — blokada poradnika ma go odrzucić
    "wydatek_obcy": H + GR + ('local SG = workspace:FindFirstChild("StanGracza") '
                              'local r = SG.Sygnaly.WydajZloto:Invoke(gracz, { ile = 150, zrodlo = "Kuznia", cel = "zaklecie" }) or {} '
                              'return H:JSONEncode({ ok = r.ok, powod = r.powod, odmowa = gracz:GetAttribute("PoradnikOdmowa"), '
                              'zloto = gracz:GetAttribute("Gold") })'),
    "wskazowki": H + ('local W = workspace:FindFirstChild("WskazowkiGry") local ok, s = pcall(function() '
                      'return W.Sygnaly.SterowanieKlienta:Invoke("stan") end) '
                      'return H:JSONEncode(if ok and s then { widoczne = s.widoczne, ukryte = s.ukryte } else { brak = true })'),
    "wybor_stan": (H + 'local lp = game:GetService("Players").LocalPlayer local g = lp.PlayerGui:FindFirstChild("ClassSelect") '
                   'return H:JSONEncode({ ekran = g ~= nil and g.Enabled, klasa = lp:GetAttribute("Class") or false, '
                   'rasa = lp:GetAttribute("Race") or false, kamera = workspace.CurrentCamera.CameraType.Name })'),
    "wybor": ('local RS = game:GetService("ReplicatedStorage") RS:WaitForChild("ChooseClass"):FireServer("Warrior") '
              'task.wait(0.8) RS:WaitForChild("ChooseRace"):FireServer("Elf") return "ok"'),
    "zamknij_wybor": ('local lp = game:GetService("Players").LocalPlayer local g = lp.PlayerGui:FindFirstChild("ClassSelect") '
                      'if g then g.Enabled = false end local hud = lp.PlayerGui:FindFirstChild("HUD") if hud then hud.Enabled = true end '
                      'return "ok"'),
    "ukryj": ('local SG = game:GetService("StarterGui") pcall(function() SG:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList, false) '
              'SG:SetCoreGuiEnabled(Enum.CoreGuiType.Chat, false) end) '
              'local h = game:GetService("Players").LocalPlayer.Character:FindFirstChildOfClass("Humanoid") '
              'if h then h.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end return "ok"'),
    "krol": H + ('local K = workspace:FindFirstChild("BramaKlodka") local kr = K and K.Sygnaly.SterowanieKlienta:Invoke("krol") '
                 'return H:JSONEncode(kr or {})'),
    "etap": 'local K = workspace:FindFirstChild("BramaKlodka") return tostring(K and K:GetAttribute("KrolScena"))',
    # dziennik etapów scenki króla (klient): przeniesienie do króla zaczyna scenkę od razu, zanim próba zacznie ją śledzić
    "etapy_log": ('local K = workspace:WaitForChild("BramaKlodka", 20) if not K then return "brak" end local log = {} '
                  'K:GetAttributeChangedSignal("KrolScena"):Connect(function() table.insert(log, tostring(K:GetAttribute("KrolScena"))) '
                  'K:SetAttribute("KrolScenaLog", table.concat(log, ">")) end) return "ok"'),
    "etapy_czytaj": 'local K = workspace:FindFirstChild("BramaKlodka") return tostring(K and K:GetAttribute("KrolScenaLog") or "")',
    # gracz w punkcie p, przodem do q (serwer przenosi postać)
    "ustaw": GR + ('local p = Vector3.new(%f, %f, %f) local q = Vector3.new(%f, p.Y, %f) '
                   'gracz.Character:PivotTo(CFrame.lookAt(p, q)) gracz.Character.HumanoidRootPart.AssemblyLinearVelocity = Vector3.zero '
                   'return "ok"'),
    # kamera postaci za plecami gracza
    "kamera_za": ('local lp = game:GetService("Players").LocalPlayer local cam = workspace.CurrentCamera '
                  'local h = lp.Character.HumanoidRootPart cam.CameraType = Enum.CameraType.Custom '
                  'cam.CFrame = CFrame.lookAt(h.Position - h.CFrame.LookVector * 14 + Vector3.new(0, 6, 0), h.Position + h.CFrame.LookVector * 6) '
                  'return "ok"'),
    "kamera": H + 'local c = workspace.CurrentCamera return H:JSONEncode({ typ = c.CameraType.Name })',
    "hud": 'game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("%s") return "ok"',
    "slime": H + ('local k = workspace.LasPasGra local p = Vector3.new(%f, %f, %f) local naj, d0 = nil, math.huge '
                  'for _, c in k.Stan:GetChildren() do local q = c:GetAttribute("Pozycja") '
                  'if c:GetAttribute("Gatunek") == "lesny_slime" and typeof(q) == "Vector3" and c:GetAttribute("Stan") ~= "zajety" then '
                  'local d = (q - p).Magnitude if d < d0 then naj, d0 = c, d end end end '
                  'if not naj then return H:JSONEncode({}) end local q = naj:GetAttribute("Pozycja") '
                  'return H:JSONEncode({ id = naj.Name, p = { q.X, q.Y, q.Z }, lv = naj:GetAttribute("Poziom") })'),
    "walcz": 'return tostring(workspace.LasPasGra.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s"))',
    "walka_trwa": H + 'return H:JSONEncode({ w = workspace.LasPasGra.Sygnaly.SterowanieKlienta:Invoke("stan").walka })',
    "odtw": H + 'return H:JSONEncode(workspace.TestWalki2.Sygnaly.Sterowanie:Invoke(%s) or {})',
    # przycisk OK karty wyniku (kucie, zaklęcie, sakwa) — szukamy po napisie
    "ok": H + ('local pg = game:GetService("Players").LocalPlayer.PlayerGui '
               'local function wid(o) while o and not o:IsA("LayerCollector") do if o:IsA("GuiObject") and not o.Visible then return false end o = o.Parent end return o and o.Enabled end '
               'for _, n in { "OknoKuzni", "OknoEnchantera" } do local g = pg:FindFirstChild(n) if g and g.Enabled then '
               'for _, d in g:GetDescendants() do if d:IsA("TextLabel") and (d.Text == "OK" or d.Text == "CONTINUE") and d.Parent:IsA("GuiButton") and wid(d.Parent) then '
               'local a, s = d.Parent.AbsolutePosition, d.Parent.AbsoluteSize '
               'return H:JSONEncode({ math.floor(a.X + s.X / 2), math.floor(a.Y + s.Y / 2) }) end end end end return H:JSONEncode({})'),
    "jajko_e": ('local m = workspace:FindFirstChild("JajkoKorowePodglad") local pp = m and m:FindFirstChild("PodpowiedzJajka", true) '
                'if not pp then return "brak" end pp:InputHoldBegin() task.wait(0.2) pp:InputHoldEnd() return "ok"'),
    # przycisk zamknięcia otwartego okna (CloseButton / LeaveButton) — gdy strzałka poradnika wskazuje co innego
    "zamknij_x": H + ('local pg = game:GetService("Players").LocalPlayer.PlayerGui '
                      'local function wid(o) while o and not o:IsA("LayerCollector") do if o:IsA("GuiObject") and not o.Visible then return false end o = o.Parent end return o and o.Enabled end '
                      'for _, n in { "OknoKuzni", "OknoEnchantera", "OknoPetow", "SkillTree", "OknoQuestow", "MistrzGier3D" } do '
                      'local g = pg:FindFirstChild(n) if g and g.Enabled then for _, z in { "CloseButton", "LeaveButton" } do '
                      'local x = g:FindFirstChild(z, true) if x and x:IsA("GuiObject") and wid(x) then local a, s = x.AbsolutePosition, x.AbsoluteSize '
                      'return H:JSONEncode({ math.floor(a.X + s.X / 2), math.floor(a.Y + s.Y / 2) }) end end end end return H:JSONEncode({})'),
    "okna": H + ('local pg = game:GetService("Players").LocalPlayer.PlayerGui local w = {} '
                 'for _, n in { "OknoKuzni", "OknoEnchantera", "OknoPetow", "SkillTree", "OknoQuestow", "MistrzGier3D" } do '
                 'local g = pg:FindFirstChild(n) local h = g and g:FindFirstChild("Holder") '
                 'w[n] = g ~= nil and g.Enabled and (h == nil or not h:IsA("GuiObject") or h.Visible) end '
                 'return H:JSONEncode(w)'),
    "konsola_bez": GR + 'return "ok"',
    # położenie postaci gracza (serwer)
    "poz": H + GR + ('local r = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart") '
                     'return H:JSONEncode(if r then { r.Position.X, r.Position.Y, r.Position.Z } else {})'),
    "skok_klienta": PK + 'return tostring(P and P:GetAttribute("KlientSkok"))',
    # kuźnia: założona broń i wykute egzemplarze (haczyk serwera kuźni, tylko odczyt), składniki z wydawalnego sygnału
    # Sygnaly/Poradnik "stan"; samo = ile razy kuźnia sama założyła pierwszą broń (D-280)
    "kuznia": H + GR + ('local K = workspace:FindFirstChild("Kuznia") local s = K and K.Sygnaly.SterowanieSerwera:Invoke("stan", gracz) '
                        'local d = type(s) == "table" and s.dane or {} local e = {} '
                        'for _, x in d.egzemplarze or {} do table.insert(e, x.id) end '
                        'local ps = K and K.Sygnaly:FindFirstChild("Poradnik") and K.Sygnaly.Poradnik:Invoke("stan", gracz) or {} '
                        'local P = workspace:FindFirstChild("Poradnik") '
                        'return H:JSONEncode({ bron = (d.zalozone or {}).Weapon or false, egzemplarze = e, skladniki = ps.skladniki, '
                        'tokeny = ps.tokeny, samo = K and K:GetAttribute("LicznikPierwszychBroni") or 0, '
                        'pierwsza = P and P:GetAttribute("PierwszaBron") or false })'),
    "proby_serwer": H + GR + PK + 'return H:JSONEncode(P.Sygnaly.SterowanieProby:Invoke("%s", gracz) or {})',
    "krok_haczyk": H + GR + PK + 'return H:JSONEncode(P.Sygnaly.SterowanieProby:Invoke("krok", gracz, "%s") or {})',
    "czas": H + GR + PK + 'return H:JSONEncode(P.Sygnaly.SterowanieProby:Invoke("czas", gracz, %d) or {})',
    "bizuteria": H + ('local B = workspace:FindFirstChild("Bizuteria") '
                      'return H:JSONEncode({ darow = B and B:GetAttribute("LicznikDarow") or 0, ostatni = B and B:GetAttribute("OstatniDar") })'),
    "atrybuty_poradnika": H + PK + ('return H:JSONEncode({ koniec = P:GetAttribute("KlientKoniec"), '
                                    'pominietych = P:GetAttribute("Pominietych"), odmowa = P:GetAttribute("OstatniaOdmowa"), '
                                    'start = P:GetAttribute("OstatniStart") })'),
    "okno_miejsca": 'game:GetService("ReplicatedStorage"):WaitForChild("OknoMiejsca"):Fire("%s") return "ok"',
}
# D-292 (Karol 16.12.2026: „nic za darmo”): ceny kroków = Rybki na start z dane.py (rybki.na_start), rolka koła ocen
if PAKIET not in sys.path:
    sys.path.insert(0, PAKIET)
import dane as _DANE  # noqa: E402
_R = _DANE.USTAWIENIA["rybki"]
PROBY_ULEPSZENIA = _R["proby_ulepszenia"]
CENY = dict(_R["na_start"], rolka=_R["na_start"]["ulepszenie"] // PROBY_ULEPSZENIA)
RYBKI = sum(_R["na_start"].values())
CEL_KROKOW = ["krol", "slime", "kowal", "ulepszenie", "mag", "bizuteria", "jajko", "zagroda", "drzewko", "karczmarz", "mistrz",
              "koniec", "gotowe"]


class Dosc(Exception):
    """Koniec przebiegu na kroku z --do (dalej ewentualnie --ponownie / --samo)."""


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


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
    bez_zakladania = "--bez-zakladania" in argv  # 22.12.2026: gracz nie zakłada peta — po maks_s robi to serwer
    do_kroku = argv[argv.index("--do") + 1] if "--do" in argv else "gotowe"
    ponownie, samo = "--ponownie" in argv, "--samo" in argv
    kroki_do = ("krol", "slime", "kowal", "ulepszenie", "bizuteria", "zagroda", "drzewko", "gotowe")
    if do_kroku not in kroki_do:  # 23.12.2026: nieznany krok szedł do końca poradnika, a P15–P18 oblewały po nim
        sys.exit("--do %s: próba zatrzymuje się tylko po: %s" % (do_kroku, ", ".join(kroki_do)))
    if (ponownie or samo) and do_kroku == "gotowe":
        sys.exit("--ponownie / --samo sprawdzają poradnik w połowie — dodaj --do <krok>, np. --do slime")
    os.makedirs(wyj, exist_ok=True)
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402

    WYNIKI, LISTA = {}, []
    maski = []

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
        log("%s %s — %s" % (kod, LISTA[-1][1], LISTA[-1][2]))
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

        def zrzut(nazwa, limit=90):
            try:
                from PIL import Image
                r = call("screen_capture", {"capture_id": nazwa}, timeout=limit)
                if r["is_error"] or not r.get("images"):
                    log("zrzut %s: %s" % (nazwa, (r.get("text") or "brak obrazu")[:120]))
                    return None
                cel = os.path.join(wyj, nazwa + ".jpg")
                Image.open(io.BytesIO(r["images"][0])).convert("RGB").save(cel, quality=88)
                return cel
            except Exception as e:  # noqa: BLE001
                log("zrzut %s: %s" % (nazwa, e))
                return None

        def czekaj(f, limit, krok=0.4):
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

        def serwer():
            return js(KOD["serwer"], "Server")

        def klient():
            return js(KOD["klient"], "Client")

        def krok_serwera():
            return (serwer() or {}).get("krok")

        def ustaw(p, q):
            luau(KOD["ustaw"] % (p[0], p[1] + 3.5, p[2], q[0], q[2]), "Server")
            time.sleep(0.4)
            luau(KOD["kamera_za"], "Client")

        def klik(xy):
            call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                {"action": "moveTo", "x": xy[0], "y": xy[1]}, {"action": "wait", "wait_time_ms": 120},
                {"action": "mouseButtonClick", "mouse_button": "left"}]})

        def przytrzymaj(xy, ms):
            call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                {"action": "moveTo", "x": xy[0], "y": xy[1]}, {"action": "wait", "wait_time_ms": 150},
                {"action": "mouseButtonDown", "mouse_button": "left"}, {"action": "wait", "wait_time_ms": ms},
                {"action": "mouseButtonUp", "mouse_button": "left"}]})

        def klawisz(k):
            call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": k}]})

        zrobione = set()

        def czekaj_rade(nazwa, limit=40, rady=None):
            """Rada po kroku pokazuje się, gdy skończy się scenka okna — po drodze klikamy OK karty wyniku."""
            t0 = time.time()
            rady = rady or [nazwa.split("_")[-1]]
            while time.time() - t0 < limit:
                ostatni = luau(PK + 'return tostring(P:GetAttribute("OstatniWyskok"))', "Client").strip('"')
                if klient().get("nagroda") and ostatni in rady:
                    time.sleep(0.5)
                    zrzut(nazwa)
                    return ostatni
                if ostatni in rady:
                    return ostatni  # wyskok już był (np. w trakcie przytrzymania heksa drzewka)
                ok = js(KOD["ok"], "Client")
                if isinstance(ok, list) and len(ok) == 2:
                    time.sleep(1.0)
                    klik(ok)
                time.sleep(0.5)
            return False

        def poz():
            v = js(KOD["poz"], "Server")
            return v if isinstance(v, list) and len(v) == 3 else None

        def odl(a, b):
            if not a or not b:
                return 1e9
            return math.hypot(a[0] - b[0], a[2] - b[2])

        def czekaj_skok(krok, limit=30):
            """Przeniesienie po kroku: klient wpisuje KlientSkok = "<krok>:ok" (albo powód). → (napis, położenie)"""
            w = czekaj(lambda: (lambda t: t if t.strip('"').startswith(krok + ":") else None)(luau(KOD["skok_klienta"], "Client")),
                       limit, 0.3)
            time.sleep(1.0)  # zasłona się rozjaśnia
            return (w or "").strip('"'), poz()

        def zrzut_raz(nazwa, czekaj_s=0.6):
            if nazwa in zrobione:
                return
            zrobione.add(nazwa)
            time.sleep(czekaj_s)
            zrzut(nazwa)

        def idz_za_strzalka(krok_az, limit, nazwy, pomin=()):
            """Klika to, co wskazuje strzałka poradnika w oknach, aż serwer przejdzie dalej niż krok_az. nazwy: podpis →
            nazwa zrzutu (pierwszy raz). Karty wyniku (OK) klika sama. → lista (podpis, sekunda)."""
            t0 = time.time()
            slad = []
            while time.time() - t0 < limit:
                k = krok_serwera()
                if k != krok_az:
                    return slad, k
                kl = klient()
                tekst = kl.get("oknoTekst")
                if tekst and kl.get("oknoSrodek"):
                    baza = re.sub(r" \d+/\d+$", "", tekst)
                    if not slad or slad[-1][0] != tekst:
                        slad.append((tekst, round(time.time() - t0, 1)))
                    if baza in nazwy:
                        zrzut_raz(nazwy[baza])
                    if baza in pomin:
                        return slad, k
                    if "HOLD" in baza:
                        przytrzymaj(kl["oknoSrodek"], 4500)
                    else:
                        klik(kl["oknoSrodek"])
                    time.sleep(0.9)
                    continue
                ok = js(KOD["ok"], "Client")
                if isinstance(ok, list) and len(ok) == 2:
                    time.sleep(1.2)
                    klik(ok)
                    time.sleep(1.0)
                    continue
                time.sleep(0.7)
            return slad, krok_serwera()

        def zamknij_okna(nazwa, limit=25):
            """Klika strzałkę CLOSE poradnika, aż żadne okno nie jest otwarte (karty wyniku — OK)."""
            t0 = time.time()
            while time.time() - t0 < limit:
                if not any(js(KOD["okna"], "Client").values()):
                    return True
                kl = klient()
                if kl.get("oknoTekst") == "CLOSE" and kl.get("oknoSrodek"):
                    zrzut_raz(nazwa)
                    klik(kl["oknoSrodek"])
                    time.sleep(1.0)
                    continue
                ok = js(KOD["ok"], "Client")
                if isinstance(ok, list) and len(ok) == 2:
                    klik(ok)
                    time.sleep(1.0)
                    continue
                if time.time() - t0 > 4:
                    x = js(KOD["zamknij_x"], "Client")  # strzałka wskazuje co innego (krok w trakcie): X okna jak gracz
                    if isinstance(x, list) and len(x) == 2:
                        zrzut_raz(nazwa)
                        klik(x)
                        time.sleep(1.0)
                        continue
                time.sleep(0.5)
            return False

        def otworz(okno, miejsce):
            """E przy celu jak gracz; gdy okno się nie otworzy — zdarzenie miejsca (ReplicatedStorage.OknoMiejsca)."""
            klawisz("E")
            if czekaj(lambda: js(KOD["okna"], "Client").get(okno), 4):
                return "E"
            luau(KOD["okno_miejsca"] % miejsce, "Client")
            return "zdarzenie" if czekaj(lambda: js(KOD["okna"], "Client").get(okno), 6) else None

        def test_ponownie():
            """P15: ponowne wejście w połowie poradnika — ten sam krok z profilu, linijka celu, bez drugiego daru."""
            zamknij_okna("50_przed_ponownym_wejsciem")
            time.sleep(1.0)
            sv0, kz0 = serwer(), js(KOD["kuznia"], "Server")
            r = js(KOD["proby_serwer"] % "ponownie", "Server")
            time.sleep(1.0)
            sv = czekaj(lambda: (lambda w: w if w.get("aktywny") else None)(serwer()), 40) or serwer()
            kl = czekaj(lambda: (lambda w: w if w.get("pasek") and w.get("krok") == sv0.get("krok") else None)(klient()), 25) or klient()
            time.sleep(1.5)
            zrzut("51_po_ponownym_wejsciu")
            kz, at = js(KOD["kuznia"], "Server"), js(KOD["atrybuty_poradnika"], "Client")
            zapisz("ponownie", {"przed": sv0, "po": sv, "klient": kl, "kuznia_przed": kz0, "kuznia_po": kz, "haczyk": r, "atrybuty": at})
            punkt("P15", bool(sv.get("aktywny")) and sv.get("krok") == sv0.get("krok") and (sv.get("dary") or {}).get("skladniki") is True
                  and (sv.get("dary") or {}).get("od_zera") is True  # D-330: zerowanie na końcu też po powrocie
                  and bool(kl.get("pasek")) and kl.get("krok") == sv0.get("krok") and kz.get("skladniki") == kz0.get("skladniki")
                  and kz.get("egzemplarze") == kz0.get("egzemplarze") and sv.get("zloto") == sv0.get("zloto"),
                  "krok przed %s, po %s (start %s); linijka „%s” %s; dary %s; składniki przed %s, po %s; Rybki %s → %s"
                  % (sv0.get("krok"), sv.get("krok"), at.get("start"), kl.get("tekst"), kl.get("numer"), sv.get("dary"),
                     kz0.get("skladniki"), kz.get("skladniki"), sv0.get("zloto"), sv.get("zloto")))

        def test_samo():
            """D-282 ciche zabezpieczenie: czas kroku przez haczyk „czas” (limit − 2 s), krok kończy się sam z darem.
            P16 kowal (broń klasy w ręku, za 0 Rybek, wyskok WEAPON EQUIPPED!) · P16b biżuteria (sztuka) · P16c jajko (pet) ·
            P17 ponowne wejście po zabezpieczeniu (krok i „samo” z profilu, bez drugiego daru; kowal drugi raz — broń
            już w ręku, nic nowego) · P18 profil „pominiety” jak po SKIP z wersji 1365 — poradnik nie wraca."""
            def czas_do_limitu():
                sv = serwer()
                lim = int(sv.get("limit") or 330)
                return js(KOD["czas"] % max(0, lim - 2), "Server")

            def czekaj_krok(k, limit=25):
                return czekaj(lambda: (lambda w: w if w.get("krok") == k else None)(serwer()), limit, 0.4)

            def ustaw_krok(k):
                r = js(KOD["krok_haczyk"] % k, "Server")
                czekaj_skok(k, 20)
                zamknij_okna("6x_" + k)
                return r

            zamknij_okna("60_przed_zabezpieczeniem")
            sv0, kz0 = serwer(), js(KOD["kuznia"], "Server")
            if sv0.get("krok") != "kowal":
                ustaw_krok("kowal")
                sv0, kz0 = serwer(), js(KOD["kuznia"], "Server")
            time.sleep(1.0)
            zrzut("61_kowal_przed_zabezpieczeniem")
            cz = czas_do_limitu()
            t0 = time.time()
            sv = czekaj_krok("ulepszenie", 30) or serwer()
            po_s = round(time.time() - t0, 1)
            kz = czekaj(lambda: (lambda w: w if w.get("bron") else None)(js(KOD["kuznia"], "Server")), 15) or js(KOD["kuznia"], "Server")
            rada_b = czekaj_rade("62_samo_rada_pierwsza_bron", 25, ["pierwsza_bron"])
            prof = sv.get("profil") or {}
            zapisz("samo_kowal", {"przed": sv0, "po": sv, "czas": cz, "kuznia_przed": kz0, "kuznia_po": kz})
            punkt("P16", sv.get("krok") == "ulepszenie" and bool(kz.get("bron")) and not kz0.get("bron")
                  and len(kz.get("egzemplarze") or []) == len(kz0.get("egzemplarze") or []) + 1
                  and (sv0.get("zloto") or 0) - (sv.get("zloto") or 0) in (0, CENY["kowal"])
                  and (prof.get("samo") or {}).get("kowal") is True and sv.get("samoAtr") == "kowal" and bool(rada_b),
                  "kowal: czas %s/%s s, krok po %.1f s → %s (%s); broń w ręku %s → %s; przedmioty %s → %s; Rybki %s → %s; "
                  "profil samo %s; atrybut %s; wyskok %s" % (
                      cz.get("sek"), cz.get("limit"), po_s, sv.get("krok"), sv.get("samoOstatnie"), bool(kz0.get("bron")),
                      kz.get("bron"), kz0.get("egzemplarze"), kz.get("egzemplarze"), sv0.get("zloto"), sv.get("zloto"),
                      prof.get("samo"), sv.get("samoAtr"), rada_b))
            # P16b biżuteria
            ustaw_krok("bizuteria")
            bz0, sv0 = js(KOD["bizuteria"], "Server"), serwer()
            cz = czas_do_limitu()
            sv = czekaj_krok("jajko", 30) or serwer()
            bz = js(KOD["bizuteria"], "Server")
            rada = czekaj_rade("63_samo_rada_bizuteria", 25, ["bizuteria"])
            prof = sv.get("profil") or {}
            zapisz("samo_bizuteria", {"przed": sv0, "po": sv, "biz_przed": bz0, "biz_po": bz})
            punkt("P16b", sv.get("krok") == "jajko" and (bz.get("darow") or 0) == (bz0.get("darow") or 0) + 1
                  and (prof.get("dary") or {}).get("sztuka") is True and (prof.get("samo") or {}).get("bizuteria") is True
                  and sv.get("zloto") == sv0.get("zloto"),
                  "biżuteria: krok → %s (%s); darów biżuterii %s → %s (%s); dary %s; rada %s; Rybki %s → %s" % (
                      sv.get("krok"), sv.get("samoOstatnie"), bz0.get("darow"), bz.get("darow"), bz.get("ostatni"),
                      prof.get("dary"), bool(rada), sv0.get("zloto"), sv.get("zloto")))
            # P16c jajko
            czekaj_skok("jajko", 20)
            zamknij_okna("64_jajko_przed")
            sv0 = serwer()
            cz = czas_do_limitu()
            sv = czekaj_krok("zagroda", 30) or serwer()
            time.sleep(2.0)
            zrzut("65_samo_jajko_pet")
            sv = serwer()
            prof = sv.get("profil") or {}
            zapisz("samo_jajko", {"przed": sv0, "po": sv})
            punkt("P16c", sv.get("krok") == "zagroda" and (sv.get("pety") or 0) == (sv0.get("pety") or 0) + 1
                  and (prof.get("dary") or {}).get("jajko") is True and (prof.get("samo") or {}).get("jajko") is True
                  and (sv0.get("zloto") or 0) - (sv.get("zloto") or 0) == CENY["jajko"],
                  "jajko: krok → %s (%s); pety %s → %s; dary %s; samo %s; Rybki %s → %s" % (
                      sv.get("krok"), sv.get("samoOstatnie"), sv0.get("pety"), sv.get("pety"), prof.get("dary"),
                      prof.get("samo"), sv0.get("zloto"), sv.get("zloto")))
            # P17 ponowne wejście po zabezpieczeniu: krok z profilu, bez drugiego daru; kowal drugi raz — broń już w ręku
            zamknij_okna("66_przed_ponownym")
            sv0, kz0, bz0 = serwer(), js(KOD["kuznia"], "Server"), js(KOD["bizuteria"], "Server")
            js(KOD["proby_serwer"] % "ponownie", "Server")
            time.sleep(1.0)
            sv = czekaj(lambda: (lambda w: w if w.get("aktywny") else None)(serwer()), 40) or serwer()
            kl = czekaj(lambda: (lambda w: w if w.get("pasek") and w.get("krok") == sv0.get("krok") else None)(klient()), 25) or klient()
            zrzut("67_po_ponownym_wejsciu")
            ustaw_krok("kowal")
            czas_do_limitu()
            sv2 = czekaj_krok("ulepszenie", 30) or serwer()
            kz, bz = js(KOD["kuznia"], "Server"), js(KOD["bizuteria"], "Server")
            zapisz("samo_ponownie", {"przed": sv0, "po": sv, "klient": kl, "kowal_drugi": sv2, "kuznia_przed": kz0, "kuznia_po": kz})
            punkt("P17", bool(sv.get("aktywny")) and sv.get("krok") == sv0.get("krok") and set(sv.get("samo") or {}) >= {"kowal", "bizuteria", "jajko"}
                  and (sv.get("dary") or {}).get("jajko") is True and (sv.get("dary") or {}).get("sztuka") is True
                  and sv.get("pety") == sv0.get("pety") and bz.get("darow") == bz0.get("darow")
                  and sv2.get("krok") == "ulepszenie" and str(sv2.get("samoOstatnie")) == "kowal:juz"
                  and kz.get("egzemplarze") == kz0.get("egzemplarze") and kz.get("bron") == kz0.get("bron"),
                  "krok przed %s, po ponownym wejściu %s (linijka „%s”); samo %s; dary %s; pety %s → %s; darów biżuterii %s → %s; "
                  "kowal drugi raz: %s, przedmioty %s → %s" % (
                      sv0.get("krok"), sv.get("krok"), kl.get("tekst"), sv.get("samo"), sv.get("dary"), sv0.get("pety"), sv.get("pety"),
                      bz0.get("darow"), bz.get("darow"), sv2.get("samoOstatnie"), len(kz0.get("egzemplarze") or []),
                      len(kz.get("egzemplarze") or [])))
            # P18 profil „pominiety” (SKIP z wersji 1365): poradnik nie wraca
            zamknij_okna("68_przed_pominietym")
            luau(PK + 'P:SetAttribute("OstatniaOdmowa", nil) return "ok"', "Server")
            js(KOD["proby_serwer"] % "pomin", "Server")
            time.sleep(1.0)
            js(KOD["proby_serwer"] % "ponownie", "Server")
            # serwer czeka na wczytanie profilu (w próbie bez atrybutu wczytania: SG.czekaj_s = 6 s), więc do 20 s
            czekaj(lambda: js(KOD["atrybuty_poradnika"], "Client").get("odmowa"), 20, 0.5)
            sv2, at2 = serwer(), js(KOD["atrybuty_poradnika"], "Client")
            zapisz("pominiety_1365", {"serwer": sv2, "atrybuty": at2})
            # profil „pominiety” ma też koniec = true — logika odmawia już na „ukonczony”
            punkt("P18", not sv2.get("aktywny") and at2.get("odmowa") in ("ukonczony", "pominiety") and not sv2.get("trwa")
                  and (sv2.get("profil") or {}).get("pominiety") is True,
                  "profil „pominiety” (SKIP z 1365) → po ponownym wejściu: aktywny %s, odmowa %s, PoradnikTrwa %s"
                  % (sv2.get("aktywny"), at2.get("odmowa"), sv2.get("trwa")))

        stan = call("get_studio_state")["text"]
        if "Current Studio Mode: Edit" not in stan:
            sys.exit("Studio nie jest w trybie Edit — nie zaczynam (może to czyjś Play)")
        log("PoradnikWProbie:", luau(PK + 'if not P then return "brak kontenera" end '
                                         'game:GetService("ChangeHistoryService"):SetWaypoint("Poradnik: przed próbą") '
                                         'P:SetAttribute("PoradnikWProbie", true) P:SetAttribute("ZrzutyBezNaWierzchu", true) return "ok"', "Edit"))
        log("Play:", call("start_stop_play", {"is_start": True})["text"][:80])
        try:
            try:
                czekaj(lambda: "true" == luau('local p = game:GetService("Players").LocalPlayer return tostring(p ~= nil and p.Character ~= nil)', "Client"), 60)
                poz0 = poz()  # miejsce startu (przed wyborem klasy — poradnik jeszcze nie przenosi)
                log("dziennik scenki króla:", luau(KOD["etapy_log"], "Client"))
                nazwa = luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server").strip('"')
                maski.extend([nazwa, luau('return tostring(game:GetService("Players"):GetPlayers()[1].UserId)', "Server").strip('"')])
                # wybór klasy i rasy jak gracz (Enter), w razie czego zdalne zdarzenia
                for _ in range(12):
                    w = js(KOD["wybor_stan"], "Client")
                    if w.get("klasa") and w.get("rasa") and not w.get("ekran") and w.get("kamera") == "Custom":
                        break
                    klawisz("Return")
                    time.sleep(1.6)
                w = js(KOD["wybor_stan"], "Client")
                if not (w.get("klasa") and w.get("rasa")) or w.get("ekran"):
                    luau(KOD["wybor"], "Client")
                    time.sleep(1.0)
                    luau(KOD["zamknij_wybor"], "Client")
                luau(KOD["ukryj"], "Client")
                luau(KOD["dziennik_zycia"], "Client")
                luau(KOD["diag_kamery"], "Client")  # dziennik zmian kamery (kto trzyma Scriptable: ekrany w tej chwili)
                # P01 start
                sv = czekaj(lambda: (lambda w: w if w.get("aktywny") else None)(serwer()), 60)
                kl = czekaj(lambda: (lambda w: w if w.get("pasek") else None)(klient()), 10) or klient()
                zl_start = sv.get("zloto") if sv else None
                sk_krol, pz_krol = czekaj_skok("krol", 25)
                # D-292: scenka NIE może ruszyć sama, zanim gracz podejdzie (30.12.2026, Karol: gracz staje ok. 16 st przed królem)
                scena_sama = bool(czekaj(lambda: luau(KOD["etapy_czytaj"], "Client").strip('"') or None, 6, 0.3))
                zrzut("02_krol_po_obrocie")
                wsk = js(KOD["wskazowki"], "Client")
                zapisz("start", {"serwer": sv, "klient": kl, "wskazowki": wsk})
                zrzut("01_start_linijka_celu")
                # krok „slime”: przeniesienie do króla i jego scenka mogły się skończyć, zanim próba odpytała serwer
                punkt("P01", bool(sv and str(sv.get("zgodnosc", "")).startswith("OK") and sv.get("krok") in ("krol", "slime") and sv.get("trwa")
                                  # linijka celu bywa już schowana: przeniesienie stawia gracza przed królem i jego scenka
                                  # (pasy kinowe) rusza, zanim próba odpyta klienta — napis i numer kroku zostają
                                  and (kl.get("pasek") or kl.get("kino")) and kl.get("tekst") == "TALK TO THE KING"
                                  and kl.get("numer") == "STEP 1/11" and not wsk.get("widoczne")),
                      "logika %s, krok %s, linijka „%s” %s, wskazówki gry widoczne: %s" % (
                          sv and sv.get("zgodnosc"), sv and sv.get("krok"), kl.get("tekst"), kl.get("numer"), wsk.get("widoczne")))
                # P01b przeniesienie do króla (gdy stał dalej niż D.skok.krol_min od miejsca startu)
                kr = czekaj(lambda: (lambda w: w if w.get("jest") else None)(js(KOD["krol"], "Client")), 20) or {}
                m = kr.get("miejsce") or [1047, 0.5, -706]
                if isinstance(m, dict):
                    m = [m.get("X", 0), m.get("Y", 0), m.get("Z", 0)]
                zapisz("krol_przeniesienie", {"start": poz0, "skok": sk_krol, "po": pz_krol, "krol": m, "scena_sama": scena_sama})
                daleko = odl(poz0, m) > 25
                punkt("P01b", ((sk_krol == "krol:ok" and 12 < odl(pz_krol, m) < 20) if daleko else not sk_krol.endswith(":ok"))
                      and not scena_sama,
                      "start %.0f st od króla; przeniesienie %s; po nim %.1f st od króla; scenka ruszyła sama: %s"
                      % (odl(poz0, m), sk_krol or "brak", odl(pz_krol, m), scena_sama))
                # P02 król: scenka ze zdaniem o kotce, brama (po przeniesieniu gracz stoi przed królem)
                if not czekaj(lambda: luau(KOD["etapy_czytaj"], "Client").strip('"') or None, 6, 0.3):
                    ustaw((m[0] - 9, m[1], m[2] + 1.5), m)
                etapy, t0 = [], time.time()
                while time.time() - t0 < 110:
                    e = luau(KOD["etap"], "Client").strip('"')
                    if e != "nil" and (not etapy or etapy[-1] != e):
                        etapy.append(e)
                        log("  scenka:", e)
                        if e == "kotka":
                            zrzut_raz("03_krol_zdanie_o_kotce", 1.6)
                        if e == "rzut":
                            zrzut_raz("04_krol_klucz", 0.6)
                    if e in ("koniec", "przerwana"):
                        break
                    time.sleep(0.15)
                czekaj(lambda: js(KOD["kamera"], "Client").get("typ") == "Custom", 30)
                time.sleep(1.5)
                # pełna lista etapów z dziennika klienta (próba mogła zacząć śledzenie w trakcie scenki)
                dz = [x for x in luau(KOD["etapy_czytaj"], "Client").strip('"').split(">") if x and x != "nil"]
                if dz:
                    etapy = dz
                sv = serwer()
                punkt("P02", "kotka" in etapy and etapy[-1:] == ["koniec"] and sv.get("otwarta") and sv.get("krok") == "slime",
                      "etapy scenki: %s; brama otwarta %s; krok %s" % (" → ".join(etapy), sv.get("otwarta"), sv.get("krok")))
                # P02b dar Rybek na kroki poradnika (D-292), raz — po rozmowie z królem
                ryb = czekaj(lambda: (lambda w: w if (w.get("zloto") or 0) - (zl_start or 0) >= RYBKI else None)(serwer()), 10) or serwer()
                wysk = czekaj(lambda: luau(PK + 'return tostring(P:GetAttribute("OstatniWyskok"))', "Client").strip('"') == "rybki", 8, 0.3)
                if wysk:
                    zrzut_raz("04b_dar_rybek", 0.3)
                punkt("P02b", (ryb.get("zloto") or 0) - (zl_start or 0) == RYBKI and (ryb.get("dary") or {}).get("rybki") is True and bool(wysk),
                      "Rybki %s → %s (dar %d), dary %s, wyskok %s" % (zl_start, ryb.get("zloto"), RYBKI, ryb.get("dary"), bool(wysk)))
                if do_kroku == "krol":
                    raise Dosc()
                # P03 slime
                luau(KOD["kamera_za"], "Client")
                time.sleep(1.0)
                zrzut("05_slime_strzalka_przy_krawedzi")
                kl = klient()
                zapisz("slime_cel", kl)
                wygrana, proby = False, []
                for proba in range(4):
                    cel = kl.get("celSwiata") or [1175, 0, -700]
                    sl = js(KOD["slime"] % tuple(cel), "Server")
                    if not sl.get("id"):
                        time.sleep(2)
                        continue
                    p = sl["p"]
                    ustaw((p[0] - 9, p[1], p[2]), p)
                    time.sleep(1.2)
                    if proba == 0:
                        zrzut("06_slime_blisko")
                        obrys_slime = klient()
                        zapisz("slime_blisko", obrys_slime)
                    luau(KOD["walcz"] % sl["id"], "Client")
                    trwa = czekaj(lambda: js(KOD["walka_trwa"], "Client").get("w"), 12)
                    if trwa:
                        time.sleep(3)
                        if proba == 0:
                            zrzut("07_walka_poradnik_schowany")
                            zapisz("w_walce", klient())
                        js(KOD["odtw"] % '"przewinDo", 1000', "Client")
                        time.sleep(2.5)
                        js(KOD["odtw"] % '"zamknij"', "Client")
                    czekaj(lambda: not js(KOD["walka_trwa"], "Client").get("w"), 30, 1.0)
                    time.sleep(1.5)
                    k = krok_serwera()
                    proby.append((sl.get("lv"), k))
                    if k != "slime":
                        wygrana = True
                        break
                    kl = klient()
                nag = czekaj(lambda: (lambda w: w if w.get("nagroda") else None)(klient()), 12, 0.3)
                if nag:
                    time.sleep(0.6)
                    zrzut("08_nagroda_6_skladnikow")
                sv = serwer()
                # P03b (Karol 17.12.2026): migająca żółta obwódka na slime'ie zamiast strzałki
                ob = locals().get("obrys_slime") or {}
                punkt("P03b", ob.get("podpis") == "obrys" and "Widoki" in str(ob.get("obrys")) and not ob.get("znacznik"),
                      "znak %s, obwódka na %s" % (ob.get("podpis"), ob.get("obrys")))
                punkt("P03", wygrana and bool(nag) and sv.get("krok") == "kowal",
                      "walki (poziom slime'a, krok po walce): %s; wyskok nagrody %s; krok %s" % (proby, bool(nag), sv.get("krok")))
                if do_kroku == "slime":
                    raise Dosc()
                # P04 kowal: przeniesienie do kuźni po wygranej, król, okno i strzałki w oknie, pierwsza broń w ręku
                sk, pz = czekaj_skok("kowal", 45)
                kl = klient()
                c = kl.get("cel") or [1044.5, 3.7, -727.7]
                zapisz("kowal_przeniesienie", {"skok": sk, "poz": pz, "klient": kl})
                skok_kowal = sk == "kowal:ok" and odl(pz, c) < 10
                zrzut("09_kowal_po_przeniesieniu")
                time.sleep(1.5)
                zrzut("10_kowal_dymek_krola")
                zloto0 = serwer().get("zloto")
                luau(KOD["hud"] % "Forge", "Client")
                time.sleep(1.5)
                slad, k = idz_za_strzalka("kowal", 120, {"TAP SLIME GOO": "11_kuznia_strzalka_skladnik",
                                                         "PRESS FORGE!": "12_kuznia_strzalka_forge"})
                sv = serwer()
                kz = czekaj(lambda: (lambda w: w if w.get("pierwsza") and w.get("bron") else None)(js(KOD["kuznia"], "Server")), 20) or {}
                rada_b = czekaj_rade("12b_rada_pierwsza_bron", 30, ["pierwsza_bron"])
                zapisz("kowal", {"slad": slad, "serwer": sv, "kuznia": kz})
                punkt("P04", skok_kowal and k == "ulepszenie" and (zloto0 or 0) - (sv.get("zloto") or 0) == CENY["kowal"]
                      and bool(kz.get("bron")) and bool(rada_b),
                      "przejście %s (%.1f st od E); strzałki w oknie: %s; krok %s; Rybki przed %s, po %s (wydatek %s); pierwsza broń: "
                      "%s, założona %s (kuźnia sama: %s), wykute %s, wyskok %s" % (
                          sk, odl(pz, c), slad, k, zloto0, sv.get("zloto"), sv.get("wydatek"), kz.get("pierwsza"), bool(kz.get("bron")),
                          kz.get("samo"), kz.get("egzemplarze"), rada_b))
                # P04b blokada poradnika: wydatek spoza kroku (zaklęcie w kroku ulepszenia) odrzucony, dymek odmowy u gracza
                ob = js(KOD["wydatek_obcy"], "Server")
                dym_o = czekaj(lambda: (lambda w: w if w.get("odmowa") else None)(klient()), 4, 0.2)
                if dym_o:
                    zrzut_raz("12c_dymek_odmowy", 0.2)
                zapisz("blokada", {"wydatek": ob, "klient": dym_o})
                punkt("P04b", ob.get("ok") is False and ob.get("powod") == "poradnik" and str(ob.get("odmowa", "")).startswith("wydatek")
                      and bool(dym_o),
                      "wydatek spoza kroku: ok %s, powód %s, atrybut %s; dymek %s" % (ob.get("ok"), ob.get("powod"), ob.get("odmowa"), bool(dym_o)))
                if do_kroku == "kowal":
                    raise Dosc()
                # P05 ulepszenie oceny
                zloto0 = serwer().get("zloto")
                slad, k = idz_za_strzalka("ulepszenie", 150, {"OPEN UPGRADE": "13_ulepszenie_zakladka",
                                                              "TAP YOUR ITEM": "14_ulepszenie_przedmiot",
                                                              "PRESS UPGRADE!": "15_ulepszenie_przycisk"})
                sv = serwer()
                zapisz("ulepszenie", {"slad": slad, "serwer": sv})
                # rolka po 15 Rybek; po 3 pudłach krok i tak idzie dalej (rybki.proby_ulepszenia)
                wydane = (zloto0 or 0) - (sv.get("zloto") or 0)
                punkt("P05", k == "mag" and wydane in [CENY["rolka"] * i for i in range(1, PROBY_ULEPSZENIA + 1)],
                      "strzałki: %s; krok %s; Rybki przed %s, po %s (rolki po %d); uwaga %s"
                      % (slad, k, zloto0, sv.get("zloto"), CENY["rolka"], sv.get("uwaga")))
                if do_kroku == "ulepszenie":
                    raise Dosc()
                # P06 mag
                zamknij_okna("16_kuznia_zamknij")
                sk, pz = czekaj_skok("mag", 30)
                kl = klient()
                c = kl.get("cel") or [1022.9, 5.1, -737.0]
                skok_mag = sk == "mag:ok" and odl(pz, c) < 10
                zrzut("17_mag_po_przeniesieniu")
                slad0 = []
                zloto0 = serwer().get("zloto")
                luau(KOD["hud"] % "Enchanter", "Client")
                time.sleep(1.5)
                slad, k = idz_za_strzalka("mag", 120, {"TAP YOUR WEAPON": "18_mag_strzalka_bron",
                                                       "PRESS ENCHANT!": "19_mag_strzalka_enchant"})
                sv = serwer()
                zapisz("mag", {"slad": slad0 + slad, "serwer": sv})
                punkt("P06", skok_mag and k == "bizuteria" and (zloto0 or 0) - (sv.get("zloto") or 0) == CENY["mag"],
                      "przejście %s (%.1f st od E); strzałki: %s; krok %s; Rybki przed %s, po %s"
                      % (sk, odl(pz, c), slad, k, zloto0, sv.get("zloto")))
                # P07 biżuteria
                zloto0 = sv.get("zloto")
                slad, k = idz_za_strzalka("bizuteria", 150, {"OPEN JEWELRY": "20_bizuteria_zakladka",
                                                             "OPEN ONE!": "21_bizuteria_sakwa"})
                rada = czekaj_rade("22_rada_bizuteria")
                sv = serwer()
                zapisz("bizuteria", {"slad": slad, "serwer": sv, "klient": klient()})
                punkt("P07", k == "jajko" and (zloto0 or 0) - (sv.get("zloto") or 0) == CENY["bizuteria"] and bool(rada),
                      "strzałki: %s; krok %s; rada %s; Rybki przed %s, po %s" % (slad, k, bool(rada), zloto0, sv.get("zloto")))
                if do_kroku == "bizuteria":
                    raise Dosc()
                # P08 jajko
                zamknij_okna("23_mag_zamknij")
                sk, pz = czekaj_skok("jajko", 30)
                kl = klient()
                c = kl.get("cel") or [1127.3, 1.1, -680]
                skok_jajko = sk == "jajko:ok" and odl(pz, c) < 9
                zrzut("24_jajko_po_przeniesieniu")
                sv0 = serwer()
                log("jajko E:", luau(KOD["jajko_e"], "Client"))
                time.sleep(2.0)
                for _ in range(8):
                    klawisz("Space")
                    time.sleep(0.7)
                czekaj(lambda: js(KOD["kamera"], "Client").get("typ") == "Custom", 40, 1.0)
                time.sleep(2.0)
                sv = serwer()
                punkt("P08", skok_jajko and sv.get("krok") == "zagroda" and (sv.get("pety") or 0) > (sv0.get("pety") or 0)
                      and 0 <= CENY["jajko"] - (sv0.get("zloto") or 0) + (sv.get("zloto") or 0) <= 3,  # pet w zagrodzie już zarabia
                      "przejście %s (%.1f st od jajka); pety %s → %s; krok %s; Rybki przed %s, po %s"
                      % (sk, odl(pz, c), sv0.get("pety"), sv.get("pety"), sv.get("krok"), sv0.get("zloto"), sv.get("zloto")))
                # P09 zagroda (Karol 17.12.2026: „pokaż, jak się zakłada, i tyle… ruch muszką”): bez przeniesienia i bez
                # planszy kart — strzałka na PETS, w oknie petów kursor przeciąga peta na EQUIPPED, krok idzie dalej sam
                time.sleep(1.5)
                zrzut("26_zagroda_start")
                t_pl = time.time()
                slad, pokaz0, pokaz_max = [], None, 0.0
                pet_przed, pet_po = luau(KOD["pet_gracza"], "Server").strip('"'), None
                while time.time() - t_pl < 60:
                    kl = klient()
                    pk = kl.get("pokaz") or {}
                    if kl.get("krok") == "drzewko" or krok_serwera() == "drzewko":
                        break
                    if pk.get("kursor"):
                        pokaz0 = pokaz0 or pk
                        pokaz_max = max(pokaz_max, pk.get("czas") or 0)
                        zrzut_raz("28_okno_petow_kursor_chwyt", 0.0)
                        if (pk.get("czas") or 0) > 1.1:
                            zrzut_raz("29_okno_petow_kursor_przeciaga", 0.0)
                        # Paweł 22.12.2026: pet nie jest założony i krok czeka, aż gracz go założy (dłużej niż dwie pętle)
                        if (pk.get("czas") or 0) > 6 and pet_po is None and not bez_zakladania:
                            m = js(KOD["peta_i_slot"], "Client")
                            (x0, y0), (x1, y1) = m["pet"], m["slot"]
                            ruch = [{"action": "moveTo", "x": x0, "y": y0}, {"action": "mouseButtonDown", "mouse_button": "left"}]
                            for i in range(1, 6):
                                ruch.append({"action": "moveTo", "x": x0 + (x1 - x0) * i / 5, "y": y0 + (y1 - y0) * i / 5})
                            call("user_mouse_input", {"datamodel_type": "Client", "actions": ruch + [
                                {"action": "wait", "wait_time_ms": 100}, {"action": "mouseButtonUp", "mouse_button": "left"}]})
                            time.sleep(0.5)
                            pet_po = luau(KOD["pet_gracza"], "Server").strip('"')
                            zrzut_raz("29b_pet_zalozony", 0.0)
                    elif kl.get("oknoTekst") == "OPEN PETS" and kl.get("oknoSrodek"):
                        if not slad or slad[-1] != "OPEN PETS":
                            slad.append("OPEN PETS")
                        zrzut_raz("27_strzalka_pets")
                        klik(kl["oknoSrodek"])
                        time.sleep(1.0)
                    time.sleep(0.2)
                t_pl = time.time() - t_pl
                sv = serwer()
                zapisz("zagroda", {"slad": slad, "serwer": sv, "pokaz": pokaz0, "czas_s": round(t_pl, 1)})
                if bez_zakladania:
                    pet_po = czekaj(lambda: (lambda w: w if w != "nil" else None)(luau(KOD["pet_gracza"], "Server").strip('"')), 8)
                punkt("P09b", pet_przed == "nil" and pet_po not in (None, "nil"),
                      "pet za graczem przed założeniem: %s, po %s: %s" % (
                          pet_przed, "kroku bez założenia (serwer)" if bez_zakladania else "przeciągnięciu", pet_po))
                punkt("P09", sv.get("krok") == "drzewko" and slad == ["OPEN PETS"] and bool(pokaz0)
                      and bool((pokaz0 or {}).get("podpis")) and "Pet01" in str((pokaz0 or {}).get("zDo")),
                      "strzałki: %s; kursor %s (z → do: %s), pokaz do %.1f s; krok %s po %.0f s"
                      % (slad, bool(pokaz0), (pokaz0 or {}).get("zDo"), pokaz_max, sv.get("krok"), t_pl))
                if do_kroku == "zagroda":
                    raise Dosc()
                # P10 drzewko
                gemy0 = sv.get("gemy")
                time.sleep(1.0)
                dg0 = js(KOD["drzewko_gracza"], "Server")
                zapisz("drzewko_start", {"klient": klient(), "drzewko": dg0})
                slad, k = idz_za_strzalka("drzewko", 120, {"CLOSE": "31_okno_petow_zamknij", "OPEN SKILLS": "32_drzewko_strzalka_hud",
                                                           "HOLD TO UNLOCK A SLOT": "33_drzewko_strzalka_slot",
                                                           "HOLD TO UNLOCK A SKILL": "33b_drzewko_strzalka_umiejetnosc"})
                rada = czekaj_rade("34_rada_drzewko")
                sv = serwer()
                time.sleep(1.0)  # SkillSloty wkłada umiejętność do slotu 1 (task.defer po zmianie SkillTree)
                dg = js(KOD["drzewko_gracza"], "Server")
                zapisz("drzewko", {"slad": slad, "serwer": sv, "drzewko": dg})
                teksty = [t for t, _ in slad]
                punkt("P10", k == "karczmarz" and bool(rada) and dg.get("slot") == 1 and dg.get("poziom") == 1
                      and (dg.get("wybrane") or [None])[0] == dg.get("umiejetnosc")
                      # dar przychodzi przy wejściu w krok (zwykle przed gemy0): po zakupie obu węzłów zostaje tyle co przed darem
                      and dg.get("koszt") == 35 and dg.get("gemy") in (gemy0 - dg.get("koszt"), gemy0)
                      and "HOLD TO UNLOCK A SLOT" in teksty and "HOLD TO UNLOCK A SKILL" in teksty
                      and teksty.index("HOLD TO UNLOCK A SLOT") < teksty.index("HOLD TO UNLOCK A SKILL"),
                      "klasa %s: strzałki %s; krok %s; rada %s; SKILL SLOT I %s, %s %s, slot 1 = %s; Diamenty %s → %s "
                      "(dar %s przy wejściu w krok i zakup tyle samo); węzłów %s"
                      % (dg.get("klasa"), teksty, k, bool(rada), dg.get("slot"), dg.get("umiejetnosc"), dg.get("poziom"),
                         (dg.get("wybrane") or [None])[0], gemy0, dg.get("gemy"), dg.get("koszt"), dg.get("wezlow")))
                if do_kroku == "drzewko":
                    raise Dosc()
                # P11 karczmarz: przeniesienie do karczmy, E, strzałka na TRACK, rada o questach
                zamknij_okna("35_drzewko_zamknij")
                sk, pz = czekaj_skok("karczmarz", 30)
                kl = klient()
                c = kl.get("cel") or [957.1, 5.1, -738.1]
                zapisz("karczmarz_start", {"skok": sk, "poz": pz, "klient": kl})
                skok_k = sk == "karczmarz:ok" and odl(pz, c) < 10
                zrzut("36_karczma_po_przeniesieniu")
                jak = otworz("OknoQuestow", "tablica")
                time.sleep(1.0)
                slad, k = idz_za_strzalka("karczmarz", 60, {"TRACK A QUEST": "37_questy_track", "OPEN GOALS": "37_questy_goals"})
                rada = czekaj_rade("38_rada_questy", 30, ["questy"])
                sv = serwer()
                zapisz("karczmarz", {"slad": slad, "serwer": sv, "otwarcie": jak})
                punkt("P11", skok_k and k == "mistrz" and bool(rada),
                      "przejście %s (%.1f st od E); okno przez %s; strzałki: %s; krok %s; rada %s; profil questów %s"
                      % (sk, odl(pz, c), jak, slad, k, bool(rada), ((sv.get("profil") or {}) and "jest") or "-"))
                # P12 mistrz gier: przeniesienie, E, ROLL za darmo
                zamknij_okna("39_questy_zamknij")
                sk, pz = czekaj_skok("mistrz", 30)
                kl = klient()
                c = kl.get("cel") or [967.6, 4.9, -738.0]
                skok_m = sk == "mistrz:ok" and odl(pz, c) < 11
                zrzut("40_mistrz_po_przeniesieniu")
                zloto0 = serwer().get("zloto") or 0
                jak = otworz("MistrzGier3D", "mistrz_gier")
                time.sleep(2.0)
                slad, k = idz_za_strzalka("mistrz", 60, {"ROLL THE DICE!": "41_mistrz_roll"})
                time.sleep(3.0)
                zrzut("42_mistrz_po_rzucie")
                sv = serwer()
                zapisz("mistrz", {"slad": slad, "serwer": sv, "otwarcie": jak})
                punkt("P12", skok_m and k == "koniec" and (sv.get("zloto") or 0) >= zloto0,
                      "przejście %s (%.1f st od E); plansza przez %s; strzałki: %s; krok %s; Rybki przed %s, po %s"
                      % (sk, odl(pz, c), jak, slad, k, zloto0, sv.get("zloto")))
                # P13 pożegnanie
                # okno mistrza gier: strzałka na LEAVE — zamykamy (pożegnanie czeka na spokój)
                t0 = time.time()
                while time.time() - t0 < 20:
                    kl = klient()
                    if kl.get("oknoTekst") and kl.get("oknoSrodek"):
                        zrzut_raz("43_mistrz_wyjdz")
                        klik(kl["oknoSrodek"])
                        time.sleep(1.0)
                        continue
                    if not any(js(KOD["okna"], "Client").values()):
                        break
                    time.sleep(0.5)
                dym = czekaj(lambda: (lambda w: w if w.get("krolDymek") else None)(klient()), 15, 0.3)
                if dym:
                    time.sleep(0.8)
                    zrzut("44_pozegnanie_krola")
                ban = czekaj(lambda: (lambda w: w if w.get("baner") else None)(klient()), 15, 0.3)
                if ban:
                    time.sleep(0.5)
                    zrzut("45_tutorial_complete")
                koniec = czekaj(lambda: (lambda w: w if w.get("krok") == "gotowe" else None)(serwer()), 20)
                time.sleep(1.5)
                wsk = js(KOD["wskazowki"], "Client")
                zapisz("koniec", {"serwer": koniec, "wskazowki": wsk})
                prof = (koniec or {}).get("profil") or {}
                punkt("P13", bool(koniec) and prof.get("koniec") is True and not (koniec or {}).get("trwa") and bool(dym) and bool(ban),
                      "dymek %s, baner %s, profil %s, PoradnikTrwa %s, wskazówki gry %s" % (bool(dym), bool(ban), prof, (koniec or {}).get("trwa"), wsk))
                # P13b D-330 (Karol 23.12.2026): po poradniku 0 Rybek, 0 Diamentów i żaden quest nie ma postępu ani nagrody
                q = js(KOD["questy"], "Client")
                po = serwer()
                zer = luau('return tostring(workspace.Poradnik:GetAttribute("OstatnieZerowanie"))', "Server").strip('"')
                zapisz("po_poradniku", {"questy": q, "serwer": po, "zerowanie": zer})
                zrzut("45b_po_poradniku")
                punkt("P13b", po.get("zloto") == 0 and po.get("gemy") == 0 and q.get("ile", 0) > 20 and q.get("gotowe") == 0
                      and q.get("odebrane") == 0 and q.get("zPostepem") == 0,
                      "Rybki %s, Diamenty %s (%s); questów %s, do odebrania %s, odebranych %s, z postępem %s (poziom: %s)"
                      % (po.get("zloto"), po.get("gemy"), zer, q.get("ile"), q.get("gotowe"), q.get("odebrane"), q.get("zPostepem"),
                         q.get("poziomy")))
                # P19 król przy gnieździe portalu (D-292): Forest Gem ustawiony atrybutem w próbie (zapis próby, nie prawdziwy)
                kp_stan = lambda: luau(PK + 'return tostring(P:GetAttribute("KrolPortalu"))', "Client").strip('"')
                kp_dymek = ('local f = workspace:FindFirstChild("KrolPortaluLokalne") local m = f and f:FindFirstChild("KrolPortalu") '
                            'local d = m and m:FindFirstChild("KrolPortaluDymek") return tostring(d ~= nil and d.Enabled)')
                luau(GR + 'gracz:SetAttribute("GemLasu", true) return "ok"', "Server")
                kp = czekaj(lambda: kp_stan() == "czeka", 10, 0.3)
                g = (1009.5, 0.5, -728.0)
                ustaw((g[0] + 3, g[1] + 3, g[2] + 14), (g[0] + 3, g[1], g[2]))
                time.sleep(1.5)
                luau(KOD["kamera_za"], "Client")
                kp_d = czekaj(lambda: luau(kp_dymek, "Client").strip('"') == "true", 8, 0.3)
                time.sleep(0.6)
                zrzut("46_krol_przy_portalu")
                luau(GR + 'gracz:SetAttribute("TeleportOdblokowany", true) return "ok"', "Server")
                kp_g = czekaj(lambda: kp_stan() == "gotowe", 8, 0.2)
                if kp_g:
                    zrzut_raz("47_krol_portal_otwarty", 0.8)
                kp_z = czekaj(lambda: kp_stan() == "zniknal", 12, 0.3)
                punkt("P19", bool(kp) and bool(kp_d) and bool(kp_g) and bool(kp_z),
                      "król przy gnieździe: stoi %s, dymek %s, po włożeniu gemu mówi %s, znika %s" % (bool(kp), bool(kp_d), bool(kp_g), bool(kp_z)))
            except Dosc:
                pass
            if ponownie:
                test_ponownie()
            if samo:
                test_samo()
        finally:
            try:
                zy = js('return game:GetService("HttpService"):JSONEncode(_G.PoradnikZycie or {})', "Client")
                zapisz("zycie", zy)
                for w in zy:
                    log("  %-10s %s" % (w.get("krok"), w.get("t")))
                spadki = [(a, b) for a, b in zip(zy, zy[1:]) if b["zycie"] < a["zycie"]]
                punkt("P21", bool(zy) and not spadki, "życie bohatera nie spada w poradniku ani po nim: %s" % (spadki or "%d wpisów" % len(zy)))
            except Exception as e:  # noqa: BLE001
                log("dziennik życia:", e)
            try:
                zapisz("kamera", js('return game:GetService("HttpService"):JSONEncode(_G.PoradnikDiagKamery or {})', "Client"))
            except Exception:  # noqa: BLE001
                pass
            kons = ""
            try:
                kons = call("get_console_output")["text"] or ""
            except Exception:  # noqa: BLE001
                pass
            zle = [l for l in kons.splitlines() if ("Poradnik" in l or "KrolBramy" in l)
                   and any(x in l.lower() for x in ("error", "błąd", "stack", "nie wyszedł", "nie wszedł"))]
            zapisz("konsola", zle[:40])
            punkt("P14", not zle, "konsola: %d wpisów poradnika z błędem" % len(zle))
            log("Stop:", call("start_stop_play", {"is_start": False})["text"][:80])
            czekaj(lambda: "Current Studio Mode: Edit" in call("get_studio_state")["text"], 40, 0.5)
            try:
                luau(PK + 'if P then P:SetAttribute("PoradnikWProbie", nil) P:SetAttribute("ZrzutyBezNaWierzchu", nil) end return "ok"', "Edit")
            except Exception as e:  # noqa: BLE001
                log("zdjęcie PoradnikWProbie:", e)
    bledy = [x for x in LISTA if x[1] != "OK"]
    log("WYNIK: %d/%d OK" % (len(LISTA) - len(bledy), len(LISTA)))
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()
