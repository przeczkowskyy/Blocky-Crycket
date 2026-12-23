#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Krótkie filmy POJEDYNCZYCH umiejętności z walki w Play (do porównania „przed / po” efektów).

    python -B swiat/test_walki2/testy/film_umiejetnosci.py <folder poza repo> pilot            # zestaw z ZESTAWY
    python -B swiat/test_walki2/testy/film_umiejetnosci.py <folder> wojownik:lesny_troll:5:1:ciecie [...]
    ... --biom las --tempo 1 --znak przed
    ... --goraco --znak proba        # wersja z dysku bez wdrożenia do miejsca (kopia modułów tylko w tej sesji Play)

Wpis: klasa:przeciwnik:poziom:ziarno:umiejętność[:kto]; zamiast umiejętności @atak, @blok, @unik, @krytyk, @wskrzeszenie.
Umiejętność#2 = jej drugie użycie w walce (np. cios, który kończy walkę); bez numeru pierwsze.
Potwory Bagna, Dżungli, Pustyni i Gór też działają: próba stawia w Play własny kontener ProbaWalka z kopią silnika. Chwilę umiejętności podaje silnik Pythona (ten sam dziennik co
w Studio), scena stoi w czasie ręcznym do 0,6 s przed nią, a potem jedzie w PRAWDZIWYM tempie klatek (zwolnienia jak
w grze), nagrywana narzędziem video_capture. Cząstki żyją w czasie rzeczywistym, więc tylko tak wyglądają jak u gracza.
Wynik: <znak>_<umiejętność>.mp4 i arkusz klatek <znak>_<umiejętność>.jpg. Play włącza i wyłącza SesjaPlay (zapis gracza
nietknięty); kolejkę do Play (praca.py, id play-*) zgłasza uruchamiający. Konsola: błędy wypisane na końcu.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (TU, os.path.join(REPO, "tools", "walka")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import silnik as S  # noqa: E402
sys.path.insert(0, os.path.dirname(TU))
import zestawy as ZES  # noqa: E402
import scenki as SC  # noqa: E402
import wzorcowe as WZ  # noqa: E402
from sesja_play import SesjaPlay, log  # noqa: E402

# krainy spoza Lasu: skąd wziąć przeciwników (Python), kontener z danymi aktorów w ReplicatedStorage i arena walki
KRAINY = {
    "las": (None, None, "las"),
    "bagno": ("swiat/bagno_pas_gra/przeciwnicy.py", None, "bagno"),
    "dzungla": ("swiat/dzungla_pas_gra/przeciwnicy.py", None, "dzungla"),
    "pustynia": ("swiat/pustynia_potwory/do_gry/walka.py", "PustyniaPotwory", "pustynia"),
    "gory": ("swiat/gory_potwory/do_gry/walka.py", "GoryPotwory", "gory"),
}


def przeciwnicy_krain():
    """id -> (opis przeciwnika dla silnika, kraina); dopisuje ich też do silnika Pythona."""
    import importlib.util
    w = {}
    for kraina, (plik, _, _) in KRAINY.items():
        if not plik:
            continue
        spec = importlib.util.spec_from_file_location("krainy_" + kraina, os.path.join(REPO, *plik.split("/")))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        lista = m.przeciwnicy() if hasattr(m, "przeciwnicy") else [
            m.przeciwnik(i, m.dane_silnika()) for i in m.POTWORY if m.POTWORY[i].setdefault("nazwa", i)]
        for p in lista:
            w[p["id"]] = (p, kraina)
            S.PRZECIWNICY.setdefault(p["id"], p)
    return w


ZESTAWY = {
    "pasywki_osobno": ["%s:lesny_troll:10:%d:@pasywki-%s" % (k, z, i) for k, z, lista in (
        ("wojownik", 1, "kolos mur_tarczy rozdzieracz furia bitewny_rytm"), ("zwiadowca", 3, "zwinnosc oko_lowcy przyplyw_adrenaliny seria wskrzeszenie"),
        ("mag", 1, "przeplyw_many kumulowanie_trucizny skupiona_magia magiczny_pocisk")) for i in lista.split()],
    "stany": ["mag:lesny_troll:10:2:@stan-podpalenie:wrog", "mag:piaskowir:56:1:@stan-podpalenie:gracz", "zwiadowca:lesny_troll:10:9:@stan-trucizna:wrog",
              "mag:muchomornik:10:3:@stan-trucizna:gracz", "wojownik:cierniowy_wilk:10:1:@stan-krwawienie:gracz", "mag:lesny_troll:10:1:@stan-spowolnienie:wrog",
              "wojownik:lesny_troll:10:9:@stan-ogluszenie:wrog", "wojownik:lesny_troll:10:1:@stan-ogluszenie:gracz",
              "wojownik:lesny_troll:10:5:@stan-zdarcie_pancerza:wrog", "wojownik:lesny_troll:10:4:@stan-kamienna_skora:gracz",
              "zwiadowca:lesny_troll:10:9:@stan-skupienie:gracz", "mag:lesny_troll:10:1845:@stan-bariera:gracz"],
    "rzadkie": ["wojownik:lesny_troll:10:3:@wskrzeszenie", "zwiadowca:lesny_troll:10:5:@leczenie", "mag:lesny_troll:10:1:@tarcza"],
    "pasywki": ["wojownik:lesny_troll:10:1:@pasywki-kolos+mur_tarczy+rozdzieracz", "wojownik:lesny_troll:10:1:@pasywki-furia+bitewny_rytm",
                "zwiadowca:lesny_troll:10:3:@pasywki-zwinnosc+oko_lowcy+przyplyw_adrenaliny", "zwiadowca:lesny_troll:10:3:@pasywki-seria+wskrzeszenie",
                "mag:lesny_troll:10:1:@pasywki-przeplyw_many+kumulowanie_trucizny+skupiona_magia", "mag:lesny_troll:10:1:@pasywki-magiczny_pocisk"],
    "bagno": [
            "wojownik:rechotek:15:1:uderzenie_z_gory:wrog",
            "wojownik:bulgotnik:15:1:bariera:wrog",
            "wojownik:bulgotnik:15:3:chmura_zarodnikow:wrog",
            "wojownik:klodoklap:15:1:miazdzacy_cios:wrog",
            "wojownik:ropucha_z_chatka:15:1:chmura_zarodnikow:wrog",
            "wojownik:ropucha_z_chatka:15:4:uderzenie_z_gory:wrog",
            "wojownik:straznik_topieli:15:1:ogluszajace_uderzenie:wrog",
    ],
    "dzungla": [
            "wojownik:zwijogon:35:1:skupienie:wrog",
            "wojownik:zwijogon:35:11:rozszarpanie:wrog",
            "wojownik:gebokwiat:35:1:lodowy_pocisk:wrog",
            "wojownik:kokosowy_silacz:35:1:ciecie:wrog",
            "wojownik:pancernik_ruin:35:1:kamienna_skora:wrog",
            "wojownik:waz_stu_lian:35:1:zatruta_strzala:wrog",
            "wojownik:waz_stu_lian:35:1:rozszarpanie:wrog",
    ],
    "pustynia": [
            "wojownik:skarabeusz_kulacz:56:1:miazdzacy_cios:wrog",
            "wojownik:skarabeusz_kulacz:56:1:kamienna_skora:wrog",
            "wojownik:piaskowir:56:1:kula_ognia:wrog",
            "wojownik:piaskowir:56:1:bariera:wrog",
            "wojownik:skorpion_cierniogon:56:1:zatruta_strzala:wrog",
            "wojownik:skorpion_cierniogon:56:5:ogluszajace_uderzenie:wrog",
            "wojownik:kamienny_sfinks:56:1:uderzenie_z_gory:wrog",
            "wojownik:kamienny_sfinks:56:1:skupienie:wrog",
            "wojownik:straznik_klepsydry:56:2:miazdzacy_cios:wrog",
            "wojownik:straznik_klepsydry:56:3:kula_ognia:wrog",
            "wojownik:straznik_klepsydry:56:1:kamienna_skora:wrog",
    ],
    "gory": [
            "wojownik:baran_dzwonnik:78:1:miazdzacy_cios:wrog",
            "wojownik:baran_dzwonnik:78:2:ogluszajace_uderzenie:wrog",
            "wojownik:swistak_skalnik:78:1:rozszarpanie:wrog",
            "wojownik:swistak_skalnik:78:3:skupienie:wrog",
            "wojownik:orzel_wichroskrzydly:78:1:lodowy_pocisk:wrog",
            "wojownik:orzel_wichroskrzydly:78:9:uscisk_korzeni:wrog",
            "wojownik:yeti_szronobrody:78:1:lodowy_pocisk:wrog",
            "wojownik:yeti_szronobrody:78:1:miazdzacy_cios:wrog",
            "wojownik:kamienny_pasterz:78:1:ogluszajace_uderzenie:wrog",
            "wojownik:kamienny_pasterz:78:4:miazdzacy_cios:wrog",
            "wojownik:kamienny_pasterz:78:4:lodowy_pocisk:wrog",
    ],
    # Karol 22.12 (D-325): czwarte i super-umiejętności ścieżek klas
    "drzewko": ["wojownik:lesny_troll:10:1:dzikie_pazury", "wojownik:lesny_troll:10:1:cios_tarcza", "wojownik:lesny_troll:10:6:ostrze_niebios",
                "wojownik:lesny_troll:10:6:mlot_swiatla", "zwiadowca:lesny_troll:10:4:krok_cienia", "zwiadowca:lesny_troll:10:1:sidla",
                "zwiadowca:lesny_troll:10:2:taniec_cieni", "zwiadowca:lesny_troll:10:1:ulewa_strzal", "mag:lesny_troll:10:1:klatwa",
                "mag:lesny_troll:10:1:lancuch_blyskawic", "mag:lesny_troll:10:6:czarna_dziura", "mag:lesny_troll:10:6:spadajaca_gwiazda"],
    "zwykle": ["mag:lesny_troll:10:1:@atak", "wojownik:lesny_troll:10:1:@cios", "wojownik:lesny_troll:10:5:@blok", "wojownik:cierniowy_wilk:10:1:@unik",
               "wojownik:lesny_troll:10:1:@krytyk", "wojownik:lesny_troll:10:1:@blok:wrog", "zwiadowca:lesny_troll:10:1:@unik:wrog"],
    "las": ["wojownik:lesny_slime:3:5:kwasny_plusk:wrog", "wojownik:cierniowy_wilk:5:1:rozszarpanie:wrog", "wojownik:muchomornik:6:1:chmura_zarodnikow:wrog",
            "wojownik:lesny_troll:8:1:ogluszajace_uderzenie:wrog", "wojownik:straznik_lasu:10:1:uscisk_korzeni:wrog"],
    # druga seria (22.12.2026): reszta umiejętności gracza i statusy; rozszarpanie = krwawienie na bohaterze
    "druga": ["wojownik:lesny_troll:10:9:miazdzacy_cios", "wojownik:lesny_troll:10:93:kamienna_skora", "zwiadowca:lesny_troll:10:3:uderzenie_z_gory",
              "zwiadowca:lesny_troll:10:968:skupienie", "mag:lesny_troll:10:1:lodowy_pocisk", "mag:lesny_troll:10:1845:bariera",
              "wojownik:cierniowy_wilk:10:1:rozszarpanie:wrog"],
    "krytyki": ["wojownik:lesny_troll:5:2:ciecie", "zwiadowca:lesny_troll:5:73:zatruta_strzala", "mag:lesny_troll:5:4:kula_ognia"],
    "uniki": ["wojownik:lesny_troll:5:19:ciecie", "zwiadowca:lesny_troll:5:11:zatruta_strzala", "mag:lesny_troll:5:31:kula_ognia"],
    "pilot": ["wojownik:lesny_troll:5:1:ciecie", "zwiadowca:lesny_troll:5:5:zatruta_strzala", "mag:lesny_troll:5:3:kula_ognia"],
}

# scena w prawdziwym tempie: co klatkę „przewin” o czas klatki; zwraca chwile startu i końca (ms) oraz liczbę klatek
JEDZ = r'''
local RS = game:GetService("RunService")
local sg = workspace.TestWalki2.Sygnaly
local st = sg:FindFirstChild("SterowanieProba") or sg.Sterowanie
local od, do_ = %f, %f
st:Invoke("przewinDo", od)
local h = os.clock()
while os.clock() - h < 1.0 do RS.RenderStepped:Wait() st:Invoke("przewin", 0) end
local a, n, start, grane, lista = DateTime.now().UnixTimestampMillis, 0, os.clock(), {}, {}
while true do
	local dt = RS.RenderStepped:Wait()
	local s = st:Invoke("przewin", math.min(dt, 0.05))
	n += 1
	local um = tostring(s.kto) .. ":" .. tostring(s.umiejetnosc)
	if not grane[um] then grane[um] = true table.insert(lista, um) end
	if s.faza ~= "odtwarzanie" or (s.tau or 0) >= do_ or os.clock() - start > 14 then break end
end
return string.format("%%d %%d %%d %%s", a, DateTime.now().UnixTimestampMillis, n, table.concat(lista, ","))
'''


GORACO = r'''
-- wersja próbna modułów walki tylko w tej sesji Play: kopia Moduly z plików z dysku, sterowana przez SterowanieProba
local k = workspace.TestWalki2
local stare = k:FindFirstChild("ModulyProba") if stare then stare:Destroy() end
local m = k.Moduly:Clone() m.Name = "ModulyProba"
for n, t in __ZRODLA__ do
	local o = m:FindFirstChild(n)
	if not o then o = Instance.new("ModuleScript") o.Name = n o.Parent = m end
	o.Source = t
end
m.Parent = k
local BRON = "__BRON__" -- broń w łapie bohatera na filmie (id przedmiotu, tylko wygląd); puste = to, co nosi postać
if BRON ~= "" then
	local Ak = require(m.Aktorzy)
	local dawny = Ak.model
	Ak.model = function(klucz, o)
		if klucz == "wojownik" or klucz == "zwiadowca" or klucz == "mag" then
			o = table.clone(o or {})
			o.stroj = { BRON }
		end
		return dawny(klucz, o)
	end
end
local O = require(m.OdtwarzaczWalki2)
local b = k.Sygnaly:FindFirstChild("SterowanieProba") if b then b:Destroy() end
b = Instance.new("BindableFunction") b.Name = "SterowanieProba"
b.OnInvoke = function(p, x, y)
	if p == "start" then return O.uruchom(workspace:FindFirstChild(k:GetAttribute("ProbaKontener") or "") or k, x, y) elseif p == "zamknij" then O.zamknij() return true
	elseif p == "przewin" then O.przewin(x) return O.stan() elseif p == "przewinDo" then O.przewinDo(x) return O.stan()
	elseif p == "koszt" then return true end
	return O.stan()
end
b.Parent = k.Sygnaly
return "ok"
'''
# próbna walka z dowolnym przeciwnikiem (tylko ta sesja Play): kopia silnika z dopisanymi potworami, bez łupu i zapisu
SERWER_PROBY = r'''
local HS = game:GetService("HttpService")
local test = workspace.TestWalki2
local moduly = test.Moduly
local stary = workspace:FindFirstChild("ProbaWalka") if stary then stary:Destroy() end
local kopia = moduly.Walka:Clone() kopia.Name = "WalkaProbna" kopia.Parent = game:GetService("ServerStorage")
local Dane = require(kopia.Dane)
for _, p in HS:JSONDecode(__POTWORY__) do table.insert(Dane.przeciwnicy, p) end
local Silnik, Wz = require(kopia.Silnik), require(moduly.Wzorcowe)
local k = Instance.new("Folder") k.Name = "ProbaWalka"
local z = Instance.new("Folder") z.Name = "Zdalne" z.Parent = k
local f = Instance.new("RemoteFunction") f.Name = "RozpocznijWalke2" f.Parent = z
f.OnServerInvoke = function(gracz, w)
	local poziom = k:GetAttribute("Poziom")
	local postac = k:GetAttribute("Postac") -- bohater spoza zestawów wzorcowych (JSON), np. z umiejętnością ze ścieżki
	local ok, walka = pcall(Silnik.symuluj, if postac and postac ~= "" then HS:JSONDecode(postac) else Wz.zestaw(k:GetAttribute("Zestaw") or "wzorcowa", w.klasa, poziom), { potwor = w.przeciwnik, poziom = poziom }, k:GetAttribute("Ziarno"))
	if not ok then warn("[ProbaWalka] " .. tostring(walka)) return { ok = false, powod = "blad_silnika" } end
	pcall(function() gracz:RequestStreamAroundAsync(test.Aktorzy[w.klasa]:GetPivot().Position, 5) end)
	for n, v in walka.lup do if type(v) == "number" then walka.lup[n] = 0 end end
	return { ok = true, walka = walka, nastepnaOd = 0, pomijanie = true,
		umiejetnosciGracza = string.split(k:GetAttribute("Pasywki") or "", "+") }
end
k.Parent = workspace
return "ok"
'''
# klient: aktorzy Pustyni i Gór w tabelach modułów próbnych (jak WalkaKlient tych krain)
KLIENT_KRAINY = r'''
local HS = game:GetService("HttpService")
local m = workspace.TestWalki2:WaitForChild("ModulyProba")
local baza = game:GetService("ReplicatedStorage"):WaitForChild("__BAZA__", 20)
local D = require(baza.DaneWalki)
local Efekty, Ch, Tab, UI = require(m.Efekty3D), require(m.Choreografie), require(m.TabelaAktorow), require(m.InterfejsWalki2)
local modul = baza:FindFirstChild("EfektyPustyni") or baza:FindFirstChild("EfektyGor")
require(modul:Clone()).zarejestruj(Efekty)
for id, wpis in D.aktorzy do
	Tab.aktorzy[id] = wpis
	UI.NAZWY_AKTOROW[id] = D.nazwy[id]
	Ch.UMIEJETNOSCI_AKTORA[id] = {}
	for um, zmiany in D.wyglad[id] do
		local w = table.clone(Ch.UMIEJETNOSCI[um])
		for a, b in zmiany do w[a] = b end
		Ch.UMIEJETNOSCI_AKTORA[id][um] = w
	end
	if not m.DaneAktorow:FindFirstChild(id) then baza.Dane[id]:Clone().Parent = m.DaneAktorow end
	if not workspace.TestWalki2.Aktorzy:FindFirstChild(id) then return "brak szablonu " .. id end
end
return "ok"
'''
MODULY_PROBY = ["Efekty3D", "ScenkiWalki", "ScenkiDrzewka", *SC.nazwy(), "Choreografie", "CandyWalki", "InterfejsWalki2", "OdtwarzaczWalki2"]


def lua_tekst(t):
    r = "=" * 3
    while "]%s]" % r in t:
        r += "="
    return "[%s[\n%s]%s]" % (r, t, r)


PIERWSZA = {"wojownik": "ciecie", "zwiadowca": "uderzenie_z_gory", "mag": "kula_ognia"}
# wpisy, które potrzebują innego bohatera niż wzorcowy (zestawy Wzorcowe.zestaw): legendarna pasywka i premia Ankh
ZESTAW_BOHATERA = {"@wskrzeszenie": "wskrzeszenie", "@leczenie": "bizuteria"}


def ze_sciezki(p):
    """Umiejętność gracza spoza wzorcowego bohatera (ze ścieżki klasy)."""
    return p[4] in S.UMIEJETNOSCI and (len(p) < 6 or p[5] == "gracz") and p[4] not in WZ.postac(p[0], int(p[2]))["umiejetnosci"]


def bohater(p):
    # Karol 22.12 (D-325): umiejętność z drzewka spoza wzorca — bohater z pierwszą umiejętnością klasy i tą jedną
    if ze_sciezki(p):
        return WZ.postac(p[0], int(p[2]), umiejetnosci=[PIERWSZA[p[0]], p[4]])
    return ZES.postac(ZESTAW_BOHATERA.get(p[4], "wzorcowa"), p[0], int(p[2]))


def zrodla_proby():
    w = []
    for n in MODULY_PROBY:
        with open(os.path.join(os.path.dirname(TU), "zrodla", n + ".luau"), encoding="utf-8") as f:
            w.append('["%s"] = %s' % (n, lua_tekst(f.read())))
    return "{ %s }" % ", ".join(w)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("wpisy", nargs="+")
    ap.add_argument("--biom", default="", help="arena; domyślnie arena krainy przeciwnika")
    ap.add_argument("--znak", default="film")
    ap.add_argument("--tempo", type=int, default=1)
    ap.add_argument("--przed", type=float, default=0.6)
    ap.add_argument("--po", type=float, default=1.6)
    ap.add_argument("--goraco", action="store_true", help="moduły efektów z plików na dysku, tylko w tej sesji Play (bez wdrożenia)")
    ap.add_argument("--bron", default="", help="z --goraco: id broni w łapie bohatera (np. łuk zamiast procy startowej)")
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    if os.path.abspath(a.folder).startswith(REPO):
        sys.exit("folder musi być poza repozytorium")
    os.makedirs(a.folder, exist_ok=True)
    plan = []
    krainy = przeciwnicy_krain()
    uzyte = {}
    wpisy = [x for y in a.wpisy for x in ZESTAWY.get(y, [y])]
    if not a.goraco and any(ze_sciezki(w.split(":")) for w in wpisy):   # serwer walk zna tylko bohaterów wzorcowych
        a.goraco = True
        log("umiejętność ze ścieżki klasy: włączam --goraco (moduły z dysku; po wdrożeniu dają ten sam obraz)")
    for w in wpisy:
        p = w.split(":")
        p[4], _, ktore = p[4].partition("#")
        ktore = int(ktore or 1)
        kto = p[5] if len(p) > 5 else "gracz"
        walka = S.symuluj(bohater(p), {"potwor": p[1], "poziom": int(p[2])}, int(p[3]))
        if p[4].startswith("@pasywki-"):            # krótkie efekty pasywek na starcie walki, najwyżej trzy: @pasywki-kolos+furia
            zd = [{"t": 0.3, "trwa": 1.6, "krytyk": False}]
        elif p[4].startswith("@stan-"):             # stan na postaci (kto = na kim): od nałożenia do pierwszego działania, najwyżej 5 s
            zd = []
            for i, z in enumerate(walka["dziennik"]):
                if z["typ"] == "efekt_nalozony" and z["efekt"] == p[4][6:] and z["cel"] == kto:
                    tik = [x["t"] - z["t"] + 1.0 for x in walka["dziennik"][i + 1:] if x["typ"] == "efekt_tick" and x["efekt"] == z["efekt"]]
                    zd.append({"t": z["t"], "trwa": min(5.0, max(2.6, tik[0] if tik else 0)), "krytyk": False})
        elif p[4] == "@tarcza":                     # pierwszy cios, który tarcza bohatera częściowo zatrzymuje
            zd = [z for z in walka["dziennik"] if z.get("pochloniete", 0) > 0 and z["cel"] == "gracz"]
        elif p[4].startswith("@"):
            t = p[4][1:]
            typy = {"atak": "cios", "wskrzeszenie": "wskrzeszenie"}.get(t, t)
            zd = [z for z in walka["dziennik"] if z["typ"] == typy and z["kto"] == kto and not z["umiejetnosc"]]
        else:
            zd = [z for z in walka["dziennik"] if z["umiejetnosc"] == p[4] and z["kto"] == kto and z["typ"] != "efekt_nalozony"]
        if a.goraco:                                # Las też (dowolny poziom, nie tylko 5 i 10 z listy serwera)
            uzyte[p[1]] = krainy.get(p[1], (None, "las"))
        elif p[1] in krainy:
            sys.exit("potwory innych krain: tylko z --goraco (moduły z dysku) — po wdrożeniu dają ten sam obraz")
        if len(zd) < ktore:
            sys.exit("w walce %s nie ma umiejętności %s (%s), użycie %d" % (w, p[4], kto, ktore))
        z = zd[ktore - 1]
        plan.append((p, z))
        log("%s: t=%.2f s, trwa %.2f, krytyk %s" % (w, z["t"], z["trwa"], z["krytyk"]))
    with SesjaPlay(a.studio, timeout=300) as s:
        time.sleep(4)
        s.przy_tablicy()
        s.luau('workspace.TestWalki2:SetAttribute("TestBezSesji", true) workspace.TestWalki2:SetAttribute("BiomAreny", "%s") return "ok"' % (a.biom or "las"), "Server")
        if uzyte:
            s.luau(SERWER_PROBY.replace("__POTWORY__", lua_tekst(json.dumps([x[0] for x in uzyte.values() if x[0]], ensure_ascii=False))), "Server")
        if a.goraco:
            log("wersja próbna z dysku:", s.luau(GORACO.replace("__BRON__", a.bron).replace("__ZRODLA__", zrodla_proby())))
            s.steruj = lambda arg: s.luau('return game:GetService("HttpService"):JSONEncode(workspace.TestWalki2.Sygnaly.SterowanieProba:Invoke(%s))' % arg)
        for kr in sorted({x[1] for x in uzyte.values()}):
            if KRAINY[kr][1]:
                log("aktorzy", kr + ":", s.luau(KLIENT_KRAINY.replace("__BAZA__", KRAINY[kr][1])))
        grane, nazwy = 0, []
        for p, z in plan:
            s.steruj('"zamknij"')
            time.sleep(1.5)
            if p[1] in uzyte:
                biom = a.biom or KRAINY[uzyte[p[1]][1]][2] or "Gory_" + p[1]
                s.luau('local k = workspace.ProbaWalka k:SetAttribute("Poziom", %s) k:SetAttribute("Ziarno", %s) k:SetAttribute("BiomAreny", "%s") k:SetAttribute("Pasywki", "%s") k:SetAttribute("Zestaw", "%s") k:SetAttribute("Postac", %s) return "ok"'
                       % (p[2], p[3], biom, p[4].partition("@pasywki-")[2], ZESTAW_BOHATERA.get(p[4], "wzorcowa"),
                          lua_tekst(json.dumps(bohater(p), ensure_ascii=False))), "Server")
                time.sleep(0.5)
                s.luau('workspace.TestWalki2:SetAttribute("ProbaKontener", "ProbaWalka") return "ok"')
            else:
                s.luau('workspace.TestWalki2:SetAttribute("ProbaKontener", nil) return "ok"')
                s.ziarno(int(p[3]))
            s.steruj('"start", { klasa = "%s", przeciwnik = "%s", poziom = "%s", zestaw = "%s" }, { reczny = true, tempo = %d }'
                     % (p[0], p[1], p[2], ZESTAW_BOHATERA.get(p[4], "wzorcowa"), a.tempo))
            kont = "ProbaWalka" if p[1] in uzyte else "TestWalki2"
            for _ in range(60):
                st = json.loads(s.luau('return game:GetService("HttpService"):JSONEncode(workspace.%s:GetAttributes())' % kont))
                if st.get("OstatniStan") == "odtwarzanie":
                    break
                time.sleep(0.4)
            else:
                log("BŁĄD: walka nie ruszyła:", p, st.get("OstatniStan"), st.get("OstatniaOdmowa"))
                continue
            time.sleep(5 if grane else 14)          # pierwsza walka po starcie Play: arena musi się doczytać (streaming)
            grane += 1
            r = s.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            t0 = time.time() * 1000
            if r["is_error"]:
                log("BŁĄD video_capture:", r["text"][:200])
                continue
            jazda = s.luau(JEDZ % (max(0.05, z["t"] - a.przed), z["t"] + z["trwa"] + a.po)).split()
            ms, grane_um = [int(x) for x in jazda[:3]], "".join(jazda[3:]).split(",")
            if not p[4].startswith("@") and "%s:%s" % (p[5] if len(p) > 5 else "gracz", p[4]) not in grane_um:
                log("BŁĄD: na filmie nie ma „%s”, zagrało: %s" % (p[4], ", ".join(grane_um)))
            zapis = json.loads(s.call("video_capture", {"is_start": False, "datamodel_type": "Client"}, timeout=300)["text"])
            film = zapis["artifacts"]["video"]
            nazwa = os.path.join(a.folder, "%s_%s%s" % (a.znak, p[4].replace("@", ""), "_" + p[1] if len(p) > 5 and p[5] == "wrog" else ""))
            nazwy.append(nazwa)
            if nazwy.count(nazwa) > 1:                      # ta sama umiejętność z innym ziarnem albo klasą: _2, _3…
                nazwa += "_%d" % nazwy.count(nazwa)
            json.dump({"start_ms": t0, "jazda_ms": ms, "capture": zapis}, open(nazwa + ".json", "w", encoding="utf-8"), indent=1)
            od = max(0.0, (ms[0] - t0) / 1000.0)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", film, "-ss", "%.2f" % od, "-t", "%.2f" % ((ms[1] - ms[0]) / 1000.0),
                            "-vf", "scale='min(1280,iw)':-2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-an", nazwa + ".mp4"], check=False)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", nazwa + ".mp4", "-vf", "fps=10,scale=420:-2,tile=5x8", "-frames:v", "1",
                            nazwa + ".jpg"], check=False)
            log("%s: %.2f s, %.0f kl./s sceny, arena %s" % (os.path.basename(nazwa), (ms[1] - ms[0]) / 1000.0,
                                                           ms[2] / max(0.1, (ms[1] - ms[0]) / 1000.0), st.get("OstatniaArena")))
        s.steruj('"zamknij"')
        zle = [w for w in s.konsola().splitlines() if re.search(r"TestWalki2|ProbaWalka|ModulyProba|Efekt", w) and re.search(r"rror|Zdarzenie|Efekt:", w)]
        log("konsola, błędy walki:", zle[:20] or "brak")


if __name__ == "__main__":
    main()
