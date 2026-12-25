#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: ruch ataku według rodzaju broni (D-222) i miecze Wojownika na kocie (D-207 etap 3), 2.12.2026.

    python -B swiat/test_walki2/testy/proba_broni_play.py [--studio <id>] [--wyj <folder>] [--tylko B1,B5]
    python -B swiat/test_walki2/testy/proba_broni_play.py --partia bagno     # bronie setów Bagna (3.12.2026)

Jak proba_kotow_play.py (ten sam próbnik walki, znacznik próby — prawdziwy zapis gracza nietknięty; cudzy Play: czekamy
co 2 min, najwyżej 12 min, i nie zatrzymujemy), ale gracz dostaje broń od kowala atrybutem StrojProba_<klasa> (ten sam,
który pisze kowal; po próbie wraca poprzednia wartość). Walki w Lesie z Leśnym Slime'em (rasa Human):
  B1 Wojownik, broń startowa (kij z kamieniem)  → rodzaj mlot,  klip atak_mlot (uderzenie z góry), doskok do celu
  B2 Wojownik, Miecz Giermka                    → miecz, atak (cięcie)
  B3 Wojownik, Tasak Rzeźnika Bolka             → topor, atak_topor (rąbnięcie)
  B4 Wojownik, Pogrzebacz z Kominka             → dzida, atak_pchniecie (pchnięcie)
  B5 Zwiadowca, broń startowa (proca)           → proca, atak_proca: strzał z miejsca, kamyk leci i znika
  B6 Zwiadowca, Łuk z Wieszaka (lewa łapa)       → luk, atak_luk + idle_luk: strzał z miejsca, strzała leci i znika
  B7 Zwiadowca, Proca z Gałęzi (od kowala)       → proca, chwyt walki procy startowej
Dla każdej: aktor gracza jest kotem, atrybut RodzajBroni, broń w łapie (spaw do StaffPivot, łuk do LeftHand), zagrany
klip rodzaju (dziennik ZagraneKlipy), pociski w scenie (Kamyk / Strzala: były i zniknęły), przesunięcie aktora gracza
(broń strzelana: bez doskoku), wynik klienta = wynik serwera, bez niezgodności many i pasków i bez błędów obsługi.
  B8 konsola bez błędów naszych pakietów
Partia „bagno” (3.12.2026, bronie setów — swiat/postacie/bronie_bagna.py; nowe rodzaje grają ruch podobnej broni):
  S1 Wojownik, Zębata Szabla Kłodokłapa → szabla (ruch miecza), atak (cięcie)
  S2 Wojownik, Komarza Szpada          → dzida, atak_pchniecie
  S3 Zwiadowca, Łuk Rechotka (lewa łapa) → luk, atak_luk + idle_luk, strzała
  S4 Zwiadowca, Proca z Wyrzuconego Drewna → proca, atak_proca, kamyk
  S5 Mag, Wędka Czarodzieja             → wedka (ruch kostura), atak: iskra z broni
  S6 Mag, Kostur Bulgotnika (epicki)    → kostur, atak: iskra z broni
  S7 konsola bez błędów naszych pakietów
Partia „dzungla” (3.12.2026, swiat/postacie/bronie_dzungli.py): D1 Maczeta Turysty (maczeta = cięcie), D2 Ostrze
Słonecznego Kamienia (miecz), D3 Bananowy Łuk, D4 Łuk Jaguara, D5 Kij do Selfie (Mag: rodzaj kij_do_selfie, czar),
D6 Wędka Czarodzieja (rodzaj u Maga po poprawce Aktorzy.rodzajBroni), D7 konsola.
Partia „gladkie” (3.12.2026, swiat/postacie/bronie_gladkie.py): G1 Miecz z Huby, G2 Łuk Rechotka, G3 Kostur
Zarodników — nowe modele, G4 konsola.
Partia „gladkie_bagno” (3.12.2026, swiat/postacie/bronie_gladkie_bagno.py): H1–H10 pozostałe bronie Bagna i Łuk
Rechotka z poprawionym wygięciem, H11 konsola.
Partia „gladkie_dzungla” (3.12.2026, bronie_gladkie_dzungla.py i bronie_gladkie_dzungla_mag.py): I1–I12 wszystkie
12 broni Dżungli (4 Wojownika, 4 Zwiadowcy, 4 Maga), I13 konsola.
Partia „poprawki7” (3.12.2026): P1–P7 siedem poprawionych sztuk (Ostrze Słonecznego Kamienia, Łuk z Mapą Skarbów, Kij do
Selfie, Papuzi Kostur, Proca z Wyrzuconego Drewna, tarcze Zwinięty Pancernik i Skrzydło Smoka Burzy), P8 konsola.
Partia „lucznik” (3.12.2026, postawa łucznika — kot_zwiadowca.py: idle_luk, chod_luk, atak_luk): L1 Łuk z Wieszaka
(pula Lv 1–10), L2 Łuk Rechotka (Bagno), L3 Bananowy Łuk, L4 Tęczowy Łuk (Dżungla), L5 Proca z Wyrzuconego Drewna (3.12, gumka za łapą),
L6 proca startowa (gumka Guma_* w walce), L7 Proca z Gałęzi (pula, gumka poza siatką), L8 konsola; kierunek: strzała
na cięciwie i kieszonka procy w lewej łapie ≤ 12° od przodu aktora i od kierunku na przeciwnika, pierwszy odcinek lotu
pocisku ≤ 12° od kierunku z miejsca startu na przeciwnika, kamyk startuje przy widełkach trzymanej procy; dla łuków dodatkowo
start strzały: punkt PociskLuk 0,5 studa od uchwytu łuku (środek chwytu + 0,5 do celu) i na wysokości barku (±0,6 studa
od środka lewego ramienia), strzała widziana tuż po starcie (do 4 st od punktu, wyżej niż punkt — lot po łuku).
Wynik: <wyj>/wynik.json. Kod 0 = wszystko OK, 1 = błąd, 2 = brak warunków.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from sesja_play import SesjaPlay, log, StudioMCP, wybierz_studio  # noqa: E402
import proba_kotow_play as PK  # noqa: E402

# (kod, klasa, id broni od kowala albo None = startowa, rodzaj, klip zwykłego ataku, strzelana)
WALKI = (
    ("B1", "wojownik", None, "mlot", "atak_mlot", False),
    ("B2", "wojownik", "kot_rycerz_giermek_miecz", "miecz", "atak", False),
    ("B3", "wojownik", "kot_rycerz_targowy_miecz", "topor", "atak_topor", False),
    ("B4", "wojownik", "kot_rycerz_kuchenny_miecz", "dzida", "atak_pchniecie", False),
    ("B5", "zwiadowca", None, "proca", "atak_proca", True),
    ("B6", "zwiadowca", "zwiad_luk_z_wieszaka", "luk", "atak_luk", True),
    ("B7", "zwiadowca", "zwiad_proca_z_galezi", "proca", "atak_proca", True),
)
PARTIE = {
    # Karol 22.12 (zadanie: przedmioty Gór i trzy nowe Unique, D-319): Unique z tarczą, legendy i po jednej zwykłej na klasę
    "gory": (
        ("Y1", "wojownik", "unique_kapitan+tarcza_ster_okretu", "miecz", "atak", False),
        ("Y2", "zwiadowca", "unique_kosmokot", "luk", "atak_luk", True),
        ("Y3", "mag", "unique_szef", "kostur", "atak", True),
        ("Y4", "wojownik", "gory_legenda_pasterz+tarcza_mur_kopczykow", "mlot", "atak_mlot", False),
        ("Y5", "zwiadowca", "gory_legenda_yeti", "luk", "atak_luk", True),
        ("Y6", "mag", "gory_legenda_burza", "kostur", "atak", True),
        ("Y7", "wojownik", "gory_zwykly_baca+tarcza_krazek_sera", "topor", "atak_topor", False),
        ("Y8", "zwiadowca", "gory_zwykly_jodlujacy", "luk", "atak_luk", True),
        ("Y9", "mag", "gory_zwykly_kakao", "kostur", "atak", True),
    ),
    # 3.12.2026: tarcze Wojownika (swiat/postacie/tarcze_gra.py) w lewej łapie kota obok miecza zestawu: zwykła, epicka,
    # dwie legendy ze świeceniem (Bagno, Dżungla) i Unique z łukami elektrycznymi — jedna sesja Play
    "tarcze": (
        ("T1", "wojownik", "bagno_miecz_z_wiosla+tarcza_kolo_ratunkowe", "miecz", "atak", False),
        ("T2", "wojownik", "bagno_zebata_szabla+tarcza_pancerz_klodoklapa", "szabla", "atak", False),
        ("T3", "wojownik", "legenda_krol_topieli+tarcza_muszla_przyplywu", "szabla", "atak", False),
        ("T4", "wojownik", "dzungla_ananasowy_miecz+tarcza_plaster_ananasa", "miecz", "atak", False),
        ("T5", "wojownik", "legenda_pancernik+tarcza_zwiniety_pancernik", "mlot", "atak_mlot", False),
        ("T6", "wojownik", "unique_smok+tarcza_skrzydlo_smoka", "miecz", "atak", False),
    ),
    "bagno": (
        ("S1", "wojownik", "bagno_zebata_szabla", "szabla", "atak", False),
        ("S2", "wojownik", "bagno_komarza_szpada", "dzida", "atak_pchniecie", False),
        ("S3", "zwiadowca", "bagno_luk_rechotka", "luk", "atak_luk", True),
        ("S4", "zwiadowca", "bagno_proca_z_drewna", "proca", "atak_proca", True),
        ("S5", "mag", "bagno_wedka_czarodzieja", "wedka", "atak", True),
        ("S6", "mag", "bagno_kostur_bulgotnika", "kostur", "atak", True),
    ),
    "dzungla": (
        ("D1", "wojownik", "dzungla_maczeta_turysty", "maczeta", "atak", False),
        ("D2", "wojownik", "dzungla_ostrze_slonca", "miecz", "atak", False),
        ("D3", "zwiadowca", "dzungla_bananowy_luk", "luk", "atak_luk", True),
        ("D4", "zwiadowca", "dzungla_luk_jaguara", "luk", "atak_luk", True),
        ("D5", "mag", "dzungla_kij_do_selfie", "kij_do_selfie", "atak", True),
        ("D6", "mag", "bagno_wedka_czarodzieja", "wedka", "atak", True),   # poprawka rodzaju u Maga (S5 Bagna)
    ),
    # 3.12.2026: bronie gładkie (swiat/postacie/bronie_gladkie.py) — nowe modele w BronieKlas, Miecz z Huby z własnym
    # chwytem i spoczynkiem idle_miecz (rodzaj miecz)
    "gladkie": (
        ("G1", "wojownik", "bagno_miecz_z_huby", "miecz", "atak", False),
        ("G2", "zwiadowca", "bagno_luk_rechotka", "luk", "atak_luk", True),
        ("G3", "mag", "bagno_kostur_zarodnikow", "kostur", "atak", True),
    ),
    # 3.12.2026: pozostałe bronie Bagna metodą gładką (swiat/postacie/bronie_gladkie_bagno.py) i Łuk Rechotka
    # z poprawionym wygięciem — jedna sesja Play na wszystkie
    "gladkie_bagno": (
        ("H1", "wojownik", "bagno_miecz_z_wiosla", "miecz", "atak", False),
        ("H2", "wojownik", "bagno_komarza_szpada", "dzida", "atak_pchniecie", False),
        ("H3", "wojownik", "bagno_zebata_szabla", "szabla", "atak", False),
        ("H4", "zwiadowca", "bagno_proca_z_drewna", "proca", "atak_proca", True),
        ("H5", "zwiadowca", "bagno_trzcinowy_luk", "luk", "atak_luk", True),
        ("H6", "zwiadowca", "bagno_luk_wazki", "luk", "atak_luk", True),
        ("H7", "zwiadowca", "bagno_luk_rechotka", "luk", "atak_luk", True),
        ("H8", "mag", "bagno_wedka_czarodzieja", "wedka", "atak", True),
        ("H9", "mag", "bagno_kostur_swietlikow", "kostur", "atak", True),
        ("H10", "mag", "bagno_kostur_bulgotnika", "kostur", "atak", True),
    ),
    # 3.12.2026: 12 broni Dżungli metodą gładką (bronie_gladkie_dzungla.py i _mag.py) — jedna sesja Play na wszystkie
    "gladkie_dzungla": (
        ("I1", "wojownik", "dzungla_maczeta_turysty", "maczeta", "atak", False),
        ("I2", "wojownik", "dzungla_ananasowy_miecz", "miecz", "atak", False),
        ("I3", "wojownik", "dzungla_pierzasta_szabla", "szabla", "atak", False),
        ("I4", "wojownik", "dzungla_ostrze_slonca", "miecz", "atak", False),
        ("I5", "zwiadowca", "dzungla_luk_z_mapa", "luk", "atak_luk", True),
        ("I6", "zwiadowca", "dzungla_bananowy_luk", "luk", "atak_luk", True),
        ("I7", "zwiadowca", "dzungla_teczowy_luk", "luk", "atak_luk", True),
        ("I8", "zwiadowca", "dzungla_luk_jaguara", "luk", "atak_luk", True),
        ("I9", "mag", "dzungla_kij_do_selfie", "kij_do_selfie", "atak", True),
        ("I10", "mag", "dzungla_kokosowa_laska", "kostur", "atak", True),
        ("I11", "mag", "dzungla_papuzi_kostur", "kostur", "atak", True),
        ("I12", "mag", "dzungla_kostur_slonca", "kostur", "atak", True),
    ),
    # 3.12.2026: postawa łucznika (kot_zwiadowca.py) — łuki puli, Bagna i Dżungli z różnym pochyleniem w łapie
    "lucznik": (
        ("L1", "zwiadowca", "zwiad_luk_z_wieszaka", "luk", "atak_luk", True),
        ("L2", "zwiadowca", "bagno_luk_rechotka", "luk", "atak_luk", True),
        ("L3", "zwiadowca", "dzungla_bananowy_luk", "luk", "atak_luk", True),
        ("L4", "zwiadowca", "dzungla_teczowy_luk", "luk", "atak_luk", True),
        # 3.12.2026: cięciwa za łapą i postawa v2 — proca z gumką (kieszonka z kamykiem za lewą łapą)
        ("L5", "zwiadowca", "bagno_proca_z_drewna", "proca", "atak_proca", True),
        # 3.12.2026, runda 2: gumka procy startowej (Aktorzy.gumaProcyStartowej) i Procy z Gałęzi (pula, nowy model)
        ("L6", "zwiadowca", None, "proca", "atak_proca", True),
        ("L7", "zwiadowca", "zwiad_proca_z_galezi", "proca", "atak_proca", True),
    ),
    # 3.12.2026: poprawki 7 najsłabszych sztuk (nowe modele: kryształowa klinga, zwinięta mapa, telefon z ekranem,
    # kremowa tarcza w obręczy, gruba proca, pancernik z okrągłą głową, większe Skrzydło Smoka Burzy)
    # Paweł 24.12.2026 (D-333): sety za Robuxy — LIONHEART, KITSUNE, PRISM ARCHMAGE
    "premium": (
        ("S1", "wojownik", "lionheart_bron+lionheart_tarcza", "miecz", "atak", False),
        ("S2", "zwiadowca", "kitsune_bron", "luk", "atak_luk", True),
        ("S3", "mag", "prism_bron", "kostur", "atak", True),
    ),
    "poprawki7": (
        ("P1", "wojownik", "dzungla_ostrze_slonca", "miecz", "atak", False),
        ("P2", "zwiadowca", "dzungla_luk_z_mapa", "luk", "atak_luk", True),
        ("P3", "mag", "dzungla_kij_do_selfie", "kij_do_selfie", "atak", True),
        ("P4", "mag", "dzungla_papuzi_kostur", "kostur", "atak", True),
        ("P5", "zwiadowca", "bagno_proca_z_drewna", "proca", "atak_proca", True),
        ("P6", "wojownik", "legenda_pancernik+tarcza_zwiniety_pancernik", "mlot", "atak_mlot", False),
        ("P7", "wojownik", "unique_smok+tarcza_skrzydlo_smoka", "miecz", "atak", False),
    ),
    # Karol 18.12 (zadanie: stare bronie zestawów): dawne bronie zestawów jako przedmioty kuźni klasyk_* (gładkie modele,
    # bronie_stare_zestawy_sklep.py) — miecz z tarczą, topór, łuk z kołczanem na plecach, sztylet, kostur
    "klasyki": (
        ("K1", "wojownik", "klasyk_rycerz_las_miecz+klasyk_rycerz_las_tarcza", "miecz", "atak", False),
        ("K2", "wojownik", "klasyk_rycerz_bagno_miecz", "topor", "atak_topor", False),
        ("K3", "zwiadowca", "klasyk_zwiadowca_las_luk", "luk", "atak_luk", True),
        ("K4", "zwiadowca", "klasyk_zwiadowca_dzungla_sztylet", "sztylet", "atak", False),   # Zwiadowca: sztylet = domyślny „atak”
        ("K5", "mag", "klasyk_kot_mag_bagno_kostur", "kostur", "atak", True),
        ("K6", "zwiadowca", "klasyk_zwiadowca_dzungla_luk", "luk", "atak_luk", True),
    ),
}

# próbnik z proba_kotow_play + pociski w scenie, przesunięcie aktora gracza i rodzaj broni
PROBNIK = PK.PROBNIK.replace(
    '''local zagrane = ""''',
    '''local zagrane = ""
local pociskiMax, probekZPociskiem, pociskiNaKoniec, przes, start0 = 0, 0, 0, 0, nil
local nazwyPociskow, stylZwyklego, zwykly = {}, {}, false
-- postawa łucznika (3.12.2026): gdzie pojawia się strzała względem punktu PociskLuk, uchwytu łuku i barku
local strzalaStart = nil
local katStrzalyMax, katAktoraMax, kamykZnikal = 0, 0, false
local katProcyMax, katProcyWrogMax, probekProcy, katLotuMax, lotPociskow, kamykStart = 0, 0, 0, 0, {}, nil
-- runda 2 (po pierwszej próbie): każda próbka osobno — maksimum łapało chwile przejść (trafienie w czasie naciągu,
-- wejście klipu), a „lot” — strzałę wbitą w cel, która jedzie z nim, i chybienia przy uniku
local katyStrzaly, katyProcy, katyLotu = {}, {}, {}
local podlaczenieStrzaly = model.Parent and model.Parent.ChildAdded:Connect(function(c)
	if c.Name ~= "Strzala" or strzalaStart then return end
	task.defer(function()
		local pk = model:FindFirstChild("Punkt_PociskLuk", true)
		local bark = model:FindFirstChild("LeftUpperArm")
		local uchwyt
		for _, g in model:GetChildren() do
			if g:IsA("Model") and g.Name:sub(1, 5) == "Bron_" then
				for _, d in g:GetDescendants() do
					if d:IsA("Attachment") and d.Name == "LeftGripAttachment" then uchwyt = d end
				end
			end
		end
		local p = pk and pk.WorldPosition
		strzalaStart = { odPunktu = p and (c.Position - p).Magnitude, punktOdUchwytu = (p and uchwyt) and (p - uchwyt.WorldPosition).Magnitude,
			punktNadBarkiem = (p and bark) and (p.Y - bark.Position.Y), strzalaNadBarkiem = bark and (c.Position.Y - bark.Position.Y) }
	end)
end)''').replace(
    '''	stan = ster:Invoke("stan")''',
    '''	stan = ster:Invoke("stan")
	-- zwykły cios gracza (bez umiejętności): styl choreografii i przesunięcie aktora tylko w tym czasie
	zwykly = stan.kto == "gracz" and (stan.typ == "cios" or stan.typ == "krytyk" or stan.typ == "blok" or stan.typ == "unik")
		and (stan.umiejetnosc == nil or stan.umiejetnosc == "")
	if zwykly then stylZwyklego[tostring(stan.styl)] = true end''').replace(
    '''	if model.Parent then
		zagrane = model:GetAttribute("ZagraneKlipy") or zagrane''',
    '''	if model.Parent then
		zagrane = model:GetAttribute("ZagraneKlipy") or zagrane
		-- kierunek: aktor gracza → przeciwnik (płasko) i strzała na cięciwie → pierś przeciwnika
		local wrog
		for _, c in model.Parent:GetChildren() do
			if c ~= model and c:IsA("Model") and c:GetAttribute("Lokalny") then wrog = c end
		end
		local hrpG, hrpW = model:FindFirstChild("HumanoidRootPart"), wrog and wrog:FindFirstChild("HumanoidRootPart")
		if hrpG and hrpW then
			-- tylko gdy strzała leży na cięciwie (naciąg) — w finale zwycięzca obraca się do kamery (próba 3.12: 47°)
			local sz = model:FindFirstChild("StrzalaNaCieciwie", true)
			local drz = sz and sz:FindFirstChild("StrzalaNaCieciwie")
			if drz and drz:IsA("BasePart") and drz.Transparency < 0.5 then
				local d = (hrpW.Position - hrpG.Position) * Vector3.new(1, 0, 1)
				local lv = hrpG.CFrame.LookVector * Vector3.new(1, 0, 1)
				if d.Magnitude > 0.1 and lv.Magnitude > 0.1 then
					katAktoraMax = math.max(katAktoraMax, math.deg(math.acos(math.clamp(d.Unit:Dot(lv.Unit), -1, 1))))
				end
				-- strzała na cięciwie względem przodu aktora (kierunek na cel daje scena: aktorzy stoją przodem do siebie)
				local lk = drz.CFrame.LookVector * Vector3.new(1, 0, 1)
				if lk.Magnitude > 0.1 and lv.Magnitude > 0.1 then
					local kS = math.deg(math.acos(math.clamp(lv.Unit:Dot(lk.Unit), -1, 1)))
					katStrzalyMax = math.max(katStrzalyMax, kS)
					table.insert(katyStrzaly, math.floor(kS * 10 + 0.5) / 10)
				end
			end
			local km = model:FindFirstChild("Guma_Kamyk", true)
			if km and km:IsA("BasePart") and km.Transparency > 0.5 then kamykZnikal = true end
			-- proca (3.12.2026, runda 2): kierunek kieszonka → środek widełek, gdy kieszonkę trzyma lewa łapa,
			-- względem przodu aktora i kierunku na przeciwnika
			local gg, gd, gn = model:FindFirstChild("Guma_Gora", true), model:FindFirstChild("Guma_Dol", true),
				model:FindFirstChild("Guma_Naciag", true)
			local lg = model:FindFirstChild("LeftHand") and model.LeftHand:FindFirstChild("LeftGripAttachment")
			if gg and gd and gn and lg and (gn.WorldPosition - lg.WorldPosition).Magnitude < 0.08 then
				local widly = (gg.WorldPosition + gd.WorldPosition) / 2
				local k = (widly - gn.WorldPosition) * Vector3.new(1, 0, 1)
				local lv = hrpG.CFrame.LookVector * Vector3.new(1, 0, 1)
				local d = (hrpW.Position - hrpG.Position) * Vector3.new(1, 0, 1)
				if k.Magnitude > 0.1 then
					katProcyMax = math.max(katProcyMax, math.deg(math.acos(math.clamp(k.Unit:Dot(lv.Unit), -1, 1))))
					katProcyWrogMax = math.max(katProcyWrogMax, math.deg(math.acos(math.clamp(k.Unit:Dot(d.Unit), -1, 1))))
					probekProcy += 1
					table.insert(katyProcy, math.floor(math.deg(math.acos(math.clamp(k.Unit:Dot(lv.Unit), -1, 1))) * 10 + 0.5) / 10)
				end
			end
			-- pocisk w locie: kierunek pierwszego odcinka lotu względem kierunku z miejsca startu na przeciwnika
			-- i start kamyka względem środka widełek trzymanej procy
			for _, c in model.Parent:GetChildren() do
				if c:IsA("BasePart") and (c.Name == "Kamyk" or c.Name == "Strzala") then
					local z = lotPociskow[c]
					if not z then
						z = { p0 = c.Position, swiezy = (c.Position - hrpG.Position).Magnitude <= 6 } -- świeżo wypuszczony, nie wbity w cel
						lotPociskow[c] = z
						if c.Name == "Kamyk" and gg and gd and not kamykStart then
							local widly = (gg.WorldPosition + gd.WorldPosition) / 2
							local pp = model:FindFirstChild("Punkt_Pocisk", true)
							kamykStart = { odWidel = (c.Position - widly).Magnitude,
								odPunktuSzablonu = pp and (c.Position - pp.WorldPosition).Magnitude,
								widlyOdPunktuSzablonu = pp and (widly - pp.WorldPosition).Magnitude }
						end
					elseif z.swiezy and not z.kat and (c.Position - z.p0).Magnitude > 0.8 then
						local l = (c.Position - z.p0) * Vector3.new(1, 0, 1)
						local w = (hrpW.Position - z.p0) * Vector3.new(1, 0, 1)
						if l.Magnitude > 0.1 and w.Magnitude > 0.1 then
							z.kat = math.deg(math.acos(math.clamp(l.Unit:Dot(w.Unit), -1, 1)))
							katLotuMax = math.max(katLotuMax, z.kat)
							table.insert(katyLotu, math.floor(z.kat * 10 + 0.5) / 10)
						end
					end
				end
			end
		end
		local np = 0
		for _, c in model.Parent:GetChildren() do
			if c:IsA("BasePart") and (c.Name == "Kamyk" or c.Name == "Strzala" or c.Name == "PociskIskra" or c.Name == "IskraMaga") then
				np += 1
				nazwyPociskow[c.Name] = true
			end
		end
		pociskiMax = math.max(pociskiMax, np)
		if np > 0 then probekZPociskiem += 1 end
		pociskiNaKoniec = np
		local hrp = model:FindFirstChild("HumanoidRootPart")
		if hrp then
			if not start0 then start0 = hrp.Position end
			if zwykly then
				przes = math.max(przes, ((hrp.Position - start0) * Vector3.new(1, 0, 1)).Magnitude)
			end
		end''').replace(
    '''w.zagrane = zagrane''',
    '''w.zagrane = zagrane
w.rodzajBroni = model:GetAttribute("RodzajBroni")
-- cięciwa łuku / gumka procy (3.12.2026, CieciwaLuku): Beam w uchwycie, naciąg za łapą, strzała na cięciwie,
-- kierunek strzały na cięciwie i aktora do przeciwnika
local beamy = 0
for _, d in model:GetDescendants() do
	if d:IsA("Beam") and (d.Name:sub(1, 8) == "Cieciwa_" or d.Name:sub(1, 5) == "Guma_") then beamy += 1 end
end
w.cieciwa = { beamy = beamy, naciagMax = model:GetAttribute("CieciwaNaciagMax"), odLapy = model:GetAttribute("CieciwaOdLapy"),
	strzaly = model:GetAttribute("CieciwaStrzaly"), katStrzaly = katStrzalyMax, katAktora = katAktoraMax,
	kamykZnikal = kamykZnikal, katProcy = katProcyMax, katProcyWrog = katProcyWrogMax, probekProcy = probekProcy,
	katLotu = katLotuMax, kamykStart = kamykStart, gumaStartowej = model:GetAttribute("GumaProcyStartowej"),
	katyStrzaly = katyStrzaly, katyProcy = katyProcy, katyLotu = katyLotu }
if podlaczenieStrzaly then podlaczenieStrzaly:Disconnect() end
w.strzalaStart = strzalaStart
w.pociskiMax, w.probekZPociskiem, w.pociskiNaKoniec, w.przesuniecie = pociskiMax, probekZPociskiem, pociskiNaKoniec, przes
local np = {}
for x in nazwyPociskow do table.insert(np, x) end
w.nazwyPociskow = np
local sz = {}
for x in stylZwyklego do table.insert(sz, x) end
w.stylZwyklego = sz''')


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--wyj", default=os.path.join(TU, "..", "klatki", "proba_broni"))
    ap.add_argument("--tylko", default="")
    ap.add_argument("--partia", default="", choices=[""] + sorted(PARTIE))
    a = ap.parse_args()
    walki = PARTIE[a.partia] if a.partia else WALKI
    kod_konsoli = (walki[0][0][0] + str(len(walki) + 1)) if a.partia else "B8"
    if a.partia and a.wyj == os.path.join(TU, "..", "klatki", "proba_broni"):
        a.wyj = os.path.join(TU, "..", "klatki", "proba_broni_" + a.partia)
    tylko = {x for x in a.tylko.split(",") if x}
    assert "pociskiMax" in PROBNIK and "rodzajBroni" in PROBNIK, "próbnik: podmiana nie weszła"
    os.makedirs(a.wyj, exist_ok=True)
    wynik = {"czas": time.strftime("%Y-%m-%d %H:%M:%S"), "punkty": {}}
    sciezka = os.path.join(a.wyj, "wynik.json")

    def zapisz():
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)

    def punkt(kod, ok, opis, dane=None):
        wynik["punkty"][kod] = {"ok": ok, "opis": opis, "dane": dane}
        zapisz()
        log("%-4s %s  %s" % (kod, {True: "OK", False: "BŁĄD", None: "?"}[ok], opis))

    with StudioMCP(timeout=60) as s:
        sid = wybierz_studio(s, a.studio)
        for i in range(7):
            st = s.call("get_studio_state", {"studio_id": sid})["text"]
            if "Current Studio Mode: Edit" in st:
                break
            log("Studio nie w Edit (ktoś gra?) — czekam 2 min (%d/6)" % (i + 1))
            if i == 6:
                wynik["przerwane"] = "Studio nie wróciło do Edit w 12 min"
                zapisz()
                return 2
            time.sleep(120)

    with SesjaPlay(a.studio, timeout=240) as sp:
        js = lambda kod, dm="Client", t=200: json.loads(sp.luau(kod, dm, timeout=t))  # noqa: E731
        KP, J, GRACZ = PK.KP, PK.J, PK.GRACZ
        fps = js('local n = 0 local c = game:GetService("RunService").RenderStepped:Connect(function() n += 1 end) '
                 'task.wait(2) c:Disconnect() return tostring(n / 2)')
        pchaj = float(fps) < 1.0
        wynik["fps"] = fps
        log("widok rysuje %s kl./s%s" % (fps, " — scena pchana haczykiem „przewin”" if pchaj else ""))
        stare = js(GRACZ + 'return game:GetService("HttpService"):JSONEncode({ w = g:GetAttribute("StrojProba_wojownik"), '
                   'z = g:GetAttribute("StrojProba_zwiadowca"), m = g:GetAttribute("StrojProba_mag"), '
                   'r = g:GetAttribute("Race") })', "Server")
        wynik["atrybuty_przed"] = stare
        sp.luau(KP + 'k:SetAttribute("TestBohater", true) k:SetAttribute("TestBezSesji", true) return "ok"', "Server")
        gotowy = js(KP + 'local t0 = os.clock() while os.clock() - t0 < 40 and not k:GetAttribute("SerwerGotowy") do task.wait(0.5) end '
                    'return H:JSONEncode({ serwer = k:GetAttribute("SerwerGotowy"), potworow = #k.Stan:GetChildren() })', "Server", 60)
        log("las:", gotowy)
        sp.luau(GRACZ + 'g:SetAttribute("Race", "Human") return "ok"', "Server")
        for kod, klasa, bron, rodzaj, klip, strzelana in walki:
            if tylko and kod not in tylko:
                continue
            # 3.12.2026 (partia „tarcze”): „broń+tarcza” = miecz zestawu w prawej łapie i tarcza w lewej (OffHand)
            elementy = bron.split("+") if bron else []
            tarcza = elementy[1] if len(elementy) > 1 else None
            bron_napis = ",".join(elementy) if elementy else None
            bron = elementy[0] if elementy else None
            try:
                atr = "StrojProba_" + klasa
                bo = sp.luau(KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("bohater", "%s", "auto"))' % klasa)
                time.sleep(1.5)
                # broń od kowala PO wyborze bohatera: kowal zdejmuje ze stroju przedmioty, których gracz nie ma
                # (L.strojDoUstawienia), więc najpierw haczyk kowala „daj” (zapis próby wyłączony — prawdziwy profil
                # nietknięty), potem atrybut stroju jak po założeniu u kowala
                niedane = []
                for przedmiot in elementy:
                    daj = sp.luau(GRACZ + 'local r = workspace.KowalProba.Sygnaly.SterowanieSerwera:Invoke("daj", g, "%s") '
                                  'return tostring(r and r.ok)' % przedmiot, "Server")
                    log("kowal daj %s: %s" % (przedmiot, daj))
                    if daj != "true":
                        niedane.append(przedmiot)
                sp.luau(GRACZ + ('g:SetAttribute("%s", %s) return "ok"' % (atr, '"%s"' % bron_napis if bron_napis else "nil")),
                        "Server")
                if niedane:
                    # Unique nie ma w katalogu kowala (nie są sprzedawane) — kowal zdejmuje je ze stroju; podgląd w świecie
                    # i w walce czyta atrybut u KLIENTA, więc strój ustawiamy tam (jak swiat/efekty_broni/testy/proba_play.py)
                    time.sleep(1.0)
                    sp.luau('game:GetService("Players").LocalPlayer:SetAttribute("%s", "%s") return "ok"' % (atr, bron_napis),
                            "Client")
                time.sleep(0.5)
                atr_po = sp.luau(GRACZ + 'return tostring(g:GetAttribute("%s"))' % atr, "Server")
                proby, start = [], False
                for _ in range(4):
                    cel = js(KP + J + 'for _, c in k.Stan:GetChildren() do if c:GetAttribute("Gatunek") == "lesny_slime" '
                             'and c:GetAttribute("Stan") ~= "zajety" then return H:JSONEncode({ id = c.Name, p = J(c:GetAttribute("Pozycja")) }) end end '
                             'return H:JSONEncode({})', "Server")
                    if not cel:
                        proby.append("brak slime'a")
                        time.sleep(3)
                        continue
                    p = cel["p"]
                    sp.luau(GRACZ + 'local hrp = g.Character.HumanoidRootPart local p = Vector3.new(%f, %f, %f) '
                            'hrp.Parent:PivotTo(CFrame.lookAt(p, p + Vector3.new(1, 0, 0))) hrp.AssemblyLinearVelocity = Vector3.zero '
                            'return "ok"' % (p[0] - 4, p[1] + 3.2, p[2]), "Server")
                    time.sleep(0.8)
                    r = sp.luau(KP + 'k:SetAttribute("OstatniaOdmowa", nil) return tostring(k.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s"))' % cel["id"])
                    time.sleep(2.0)
                    trwa = js('return game:GetService("HttpService"):JSONEncode(workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("stan"))')
                    odm = sp.luau(KP + 'return tostring(k:GetAttribute("OstatniaOdmowa"))')
                    proby.append({"id": cel["id"], "walcz": r, "faza": trwa.get("faza"), "odmowa": odm})
                    if trwa.get("faza") in ("prosba", "odtwarzanie"):
                        start = True
                        break
                    time.sleep(4)
                if not start:
                    punkt(kod, False, "%s/%s: walka nie ruszyła: %s" % (klasa, bron, proby), {"bohater": bo, "proby": proby})
                    continue
                w = js(PROBNIK.replace("__KLUCZ__", klasa).replace("__PCHAJ__", "true" if pchaj else "false"), "Client", 240)
                serwer = js(KP + J + 'return H:JSONEncode(J({ ostatnia = k:GetAttribute("SerwerOstatniaWalka"), '
                            'licznik = k:GetAttribute("SerwerLicznikWalk") }))', "Server")
                zagrane = [x.split("@")[0] for x in (w.get("zagrane") or "").split(",") if x]
                nazwy = sorted({x.split(":")[0] for x in zagrane})
                kosci = w.get("kosci") or []
                grupy = w.get("grupy") or {}
                bronie = [n for n in grupy if n.startswith("BronStartowa_") or n.startswith("Bron_")]
                spaw = grupy.get(bronie[0], {}).get("spaw") if bronie else None
                if spaw:                                  # kieszonka i kamyk procy: spaw RuchEfektu do uchwytu (3.12)
                    spaw = [x for x in spaw if x in kosci]
                oczek_spaw = ["LeftHand"] if rodzaj == "luk" else ["StaffPivot"]
                if rodzaj == "luk" and (bron or "").startswith("klasyk_"):
                    # Karol 18.12 (zadanie: stare bronie zestawów): łuk klasyk_* ma w tej samej grupie kołczan
                    # przyspawany do UpperTorso (plecy kota)
                    oczek_spaw = ["LeftHand", "UpperTorso"]
                    spaw = sorted(spaw or [])
                oczek_grupa = ("Bron_" + bron) if bron else None
                kl = w.get("klient") or {}
                atak_zagrany = klip in nazwy
                pociski_ok = (not strzelana) or (w.get("pociskiMax", 0) >= 1 and w.get("pociskiNaKoniec", 1) == 0)
                style = w.get("stylZwyklego") or []
                ruch_ok = (w.get("przesuniecie", 0) < 2.0 and style == ["pocisk"]) if strzelana else ("wrecz" in style)
                ss = w.get("strzalaStart") or {}
                start_ok = True
                if a.partia == "lucznik":
                    # strzała jest widziana dopiero po 1–2 klatkach lotu (widok w Play ok. 15 kl./s, 22 st/s), więc
                    # „odPunktu” to droga już przebyta (próba 3.12.2026: 0,85–3,0) — warunek: do 4 st i nad punktem
                    # (lot po łuku w górę), punkt 0,5 od uchwytu łuku i na wysokości barku
                    start_ok = (bool(ss) and (ss.get("odPunktu") or 9) <= 4.0
                                and (ss.get("strzalaNadBarkiem") or -9) >= (ss.get("punktNadBarkiem") or 9) - 0.05
                                and abs((ss.get("punktOdUchwytu") or 9) - 0.5) <= 0.06
                                and abs(ss.get("punktNadBarkiem") or 9) <= 0.6)
                cw = w.get("cieciwa") or {}
                cieciwa_ok = True
                if a.partia == "lucznik":
                    # cięciwa / gumka: 2 Beam w uchwycie, naciąg za łapą (≥ 0,8 studa od spoczynku, łapa ≤ 0,05 od
                    # naciągu), strzała założona i równoległa do kierunku na przeciwnika (≤ 12°), aktor patrzy na
                    # przeciwnika (≤ 12°); proca: kamyk znika przy puszczeniu
                    # runda 2 (3.12.2026): proca — kieszonka w lewej łapie celuje w przeciwnika (≤ 12° od przodu aktora
                    # i od kierunku na przeciwnika), lot pocisku ≤ 12° od kierunku z miejsca startu na przeciwnika,
                    # kamyk startuje przy widełkach TRZYMANEJ procy (pierwsze ujęcie ≤ 4 st, bliżej widełek niż punktu
                    # procy startowej szablonu, gdy te dwa punkty się różnią); proca startowa z gumką Guma_*
                    # po pierwszej próbie rundy 2: mediana próbek (maksimum łapało przejścia klipów), lot — mediana
                    # pocisków świeżo wypuszczonych (chybienia przy uniku lecą obok celu z założenia)
                    ks = cw.get("kamykStart") or {}

                    def mediana(xs):
                        xs = sorted(xs or [])
                        return xs[len(xs) // 2] if xs else 99
                    cw["katStrzalyMediana"] = mediana(cw.get("katyStrzaly"))
                    cw["katProcyMediana"] = mediana(cw.get("katyProcy"))
                    cw["katLotuMediana"] = mediana(cw.get("katyLotu"))
                    cieciwa_ok = (cw.get("beamy") == 2 and (cw.get("naciagMax") or 0) >= 0.8
                                  and (rodzaj != "luk" or (cw.get("katAktora") or 99) <= 12)
                                  and (rodzaj != "luk" or ((cw.get("strzaly") or 0) >= 1 and (cw.get("odLapy") or 9) <= 0.05
                                                           and cw["katStrzalyMediana"] <= 12))
                                  and cw["katLotuMediana"] <= 12
                                  and (rodzaj != "proca" or (cw.get("kamykZnikal") and (cw.get("probekProcy") or 0) >= 1
                                                             and cw["katProcyMediana"] <= 12
                                                             and (ks.get("odWidel") or 9) <= 5.0
                                                             and ((ks.get("widlyOdPunktuSzablonu") or 0) < 0.1
                                                                  or (ks.get("odWidel") or 9)
                                                                  < (ks.get("odPunktuSzablonu") or 0))))
                                  and (bron is not None or rodzaj != "proca" or cw.get("gumaStartowej")))
                    if rodzaj == "proca":
                        start_ok = True
                # tarcza (3.12.2026): dokładnie jedna grupa Tarcza_<id>, spawana do lewej dłoni (Handle z częściami Swiec_ idzie
                # za nią własnym spawem), widoczna; kot nosi ją w klipach walki razem z mieczem
                grupy_tarcz = [n for n in grupy if n.startswith("Tarcza_")]
                spaw_tarczy = [x for x in (grupy.get("Tarcza_" + tarcza, {}).get("spaw") or []) if x in kosci] if tarcza else []
                tarcza_ok = (tarcza is None) or (grupy_tarcz == ["Tarcza_" + tarcza] and spaw_tarczy == ["LeftHand"]
                                                 and w.get("widoczne", 0) > 0)
                ok = (tarcza_ok and cieciwa_ok and start_ok and not w.get("brak") and "Tail" in kosci and "StaffPivot" in kosci
                      and w.get("rodzajBroni") == rodzaj and len(bronie) == 1 and spaw == oczek_spaw
                      and (oczek_grupa is None or bronie[0] == oczek_grupa)
                      and (rodzaj != "luk" or "idle_luk" in nazwy)
                      and atak_zagrany and pociski_ok and ruch_ok and w.get("koniecFazy")
                      and kl.get("wynik") not in (None, "") and not kl.get("many") and not kl.get("paski")
                      and not kl.get("bledy"))
                punkt(kod, bool(ok), "%s z %s: rodzaj %s (oczek. %s), broń %s → %s; klip ataku %s %s; klipy %s; pociski: "
                      "najwięcej %s naraz (%s), próbek z pociskiem %s, na koniec %s; zwykły cios: styl %s, przesunięcie aktora %.2f st; "
                      "wynik klienta %s, serwer %s; many/paski/błędy %s/%s/%s%s" % (
                          klasa, bron or "broń startowa", w.get("rodzajBroni"), rodzaj, bronie, spaw, klip,
                          "ZAGRANY" if atak_zagrany else "NIE ZAGRANY", nazwy, w.get("pociskiMax"), w.get("nazwyPociskow"),
                          w.get("probekZPociskiem"), w.get("pociskiNaKoniec"), style, w.get("przesuniecie") or 0,
                          kl.get("wynik"), serwer.get("ostatnia"), kl.get("many"), kl.get("paski"), kl.get("bledy"),
                          (("; start strzały %s; cięciwa %s" % (ss, cw)) if a.partia == "lucznik" else "")
                          + (("; tarcza %s: grupy %s, spaw %s" % (tarcza, grupy_tarcz, spaw_tarczy)) if tarcza else "")),
                      {"probnik": {k: v for k, v in w.items() if k not in ("katy", "odBroni")}, "serwer": serwer,
                       "proby": proby, "zagrane": zagrane, "atrybut_przed_walka": atr_po})
            except Exception as e:  # noqa: BLE001
                punkt(kod, False, "%s/%s: wyjątek %s" % (klasa, bron, str(e)[:300]))
            try:
                sp.luau('workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("zamknij") return "ok"')
            except Exception:  # noqa: BLE001
                pass
            time.sleep(3)
        if a.partia == "tarcze" and not tylko:
            # TS: kot w ŚWIECIE (KotRasySwiatClient, kopia kota w workspace.KotyRasSwiatLokalne) nosi tarczę na lewej łapie —
            # strój jak po założeniu u kowala, klient przebudowuje kota sam (zmiana atrybutu StrojProba_wojownik)
            try:
                sp.luau(GRACZ + 'g:SetAttribute("StrojProba_wojownik", "bagno_miecz_z_wiosla,tarcza_kolo_ratunkowe") '
                        'return "ok"', "Server")
                sw = {}
                for _ in range(8):
                    time.sleep(1.5)
                    sw = js('local H = game:GetService("HttpService") local f = workspace:FindFirstChild("KotyRasSwiatLokalne") '
                            'local w = { folder = f ~= nil, modele = f and #f:GetChildren() or 0 } '
                            'local m = f and f:FindFirstChildOfClass("Model") local t = m and m:FindFirstChild("Tarcza") '
                            'w.tarcza = t ~= nil if t then local s = t:FindFirstChild("SpawTarczy") '
                            'w.spaw = s and s.Part0 and s.Part0.Name w.widoczna = t.Transparency < 1 '
                            'w.rozmiar = { t.Size.X, t.Size.Y, t.Size.Z } end return H:JSONEncode(w)')
                    if sw.get("tarcza"):
                        break
                # od 14.12 tarcza w świecie jest spawana do przedramienia (LeftLowerArm), od 18.12 przylega do niego
                punkt("TS", bool(sw.get("tarcza")) and sw.get("spaw") == "LeftLowerArm" and bool(sw.get("widoczna")),
                      "świat: kot gracza z tarczą Koło Ratunkowe na lewym przedramieniu: %s" % sw, sw)
            except Exception as e:  # noqa: BLE001
                punkt("TS", False, "świat: wyjątek %s" % str(e)[:300])
        # przywrócenie atrybutów gracza (broń od kowala, rasa) i znaczników lasu
        def lua(v):
            return '"%s"' % v if isinstance(v, str) else "nil"
        sp.luau(GRACZ + 'g:SetAttribute("StrojProba_wojownik", %s) g:SetAttribute("StrojProba_zwiadowca", %s) '
                'g:SetAttribute("StrojProba_mag", %s) g:SetAttribute("Race", %s) return "ok"' % (
                    lua(stare.get("w")), lua(stare.get("z")), lua(stare.get("m")), lua(stare.get("r"))), "Server")
        sp.luau(KP + 'k:SetAttribute("TestBezSesji", nil) return "ok"', "Server")
        kons = sp.konsola()
        nasze = [x for x in kons.splitlines() if any(t in x for t in ("TestWalki2", "Aktorzy", "Klipy", "Odtwarzacz", "LasPasGra",
                                                                       "StrojeProba", "KlientPotworow", "Efekty"))
                 and any(t in x.lower() for t in ("error", "błąd", "blad", "warn", "stack", "nil"))]
        wynik["konsola_ogon"] = kons.splitlines()[-80:]
        punkt(kod_konsoli, not nasze, "konsola: %d wierszy z naszych pakietów z błędem/ostrzeżeniem%s" % (
            len(nasze), (": %s" % nasze[:6]) if nasze else ""), nasze[:30])
    wynik["edit_po"] = getattr(sp, "edit_po", None)
    zapisz()
    zle = [k for k, v in wynik["punkty"].items() if v["ok"] is False]
    log("WYNIK:", "OK" if not zle else "błędy w %s" % zle, "| Studio w Edit po próbie:", wynik["edit_po"])
    return 0 if not zle else 1


if __name__ == "__main__":
    sys.exit(main())
