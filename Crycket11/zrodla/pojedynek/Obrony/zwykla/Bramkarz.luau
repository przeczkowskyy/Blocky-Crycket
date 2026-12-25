--!native
-- Bramkarz nowicjusz: ten sam rudy kot w błękitnej bluzie i zwykłych rękawicach (DaneBramkarza.luau). Nie ma mocy, broni sam: zasłania piłkę
-- rękawicami, a po wygranej wyrywa ją i pada z nią na bok (robinsonada). Po golu zostaje odepchnięty, a piłka mija go obok.
-- Kości, ręce, nogi i portret bierze z Kot.luau, ma własne pozy.
-- Układ: `ox` w prawo na ekranie wzdłuż bramki, `oz` z bramki ku strzelcowi. Prawa łapa kota jest po lewej stronie ekranu.
local L = require(script.Parent.Klocki)
local Kot = require(script.Parent.Kot)
local Dane = require(script.Parent.DaneBramkarza)
local Czas = require(script.Parent.Czas)
local gladko, klucze, mix, udzial = L.gladko, L.klucze, L.mix, L.udzial
local V3, CF = Vector3.new, CFrame.new
local sin, cos, rad, max, min = math.sin, math.cos, math.rad, math.max, math.min
local P = setmetatable({}, { __index = Kot })
P.__index = P

-- czas, w bok, w przód, wysokość bioder, obrót, pochylenie, przechył w bok, skręt barków, prawa ręka (przód, bok, łokieć), lewa ręka, głowa: obrót, pochylenie; uszy
local CIALO
-- czas, w bok, wysokość kostki, w przód, obrót stopy, wolna (idzie za miednicą) 0–1, siad 0–1
local STOPY -- prawa, lewa
local SKOKI = {} -- podskoki z radości: początek, koniec, wysokość
local WYD -- o ile wyciągają się ręce
local OCZY -- przymknięcie: ile, od, do, koniec od, do; mrugnięcie
local function dodaj(tab, nowe) for _, w in nowe do table.insert(tab, w) end end
if Czas.SZYBKO then -- zwykły strzał: od razu parada, bez siłowania
	CIALO = {
		{ 0.00, 2.00, 1.30, 0.98, 0, 12, 0, 0, 24, 46, 34, 24, 46, 34, 0, 4, 0 },
		{ 0.36, 2.00, 1.30, 1.06, 0, 2, 0, 0, 50, 86, 6, 50, 86, 6, 0, 8, -4 }, -- rozkłada rękawice
		{ 0.62, 2.00, 1.30, 0.95, 0, 11, 0, 0, 88, -30, 14, 88, -30, 14, 0, 0, -12 }, -- klaśnięcie
		{ 0.80, 2.02, 1.32, 1.02, 0, 9, 0, 0, 66, 14, 30, 66, 14, 30, 0, 2, -4 },
		{ 1.06, 2.15, 1.40, 0.88, 0, 16, 4, 0, 34, 62, 26, 34, 62, 26, 0, 0, 0 },
		{ 1.34, 1.72, 1.45, 0.98, 0, 12, -4, 0, 36, 60, 24, 36, 60, 24, 0, 2, 0 }, -- drobny krok w stronę strzału
		{ 1.62, 1.30, 1.50, 0.84, -4, 16, -7, 0, 42, 60, 30, 42, 60, 30, -4, 2, -4 },
		{ 1.86, 1.02, 1.60, 0.70, -8, 20, -16, 0, 8, 40, 44, 8, 40, 44, -8, 8, -8 }, -- przysiad
		{ 2.04, 0.45, 1.65, 1.30, -10, 2, -38, 0, 134, 2, 10, 134, 2, 10, -8, 10, -14 }, -- wybicie
	}
	STOPY = {
		{ { 0, 1.22, 0.29, 1.55, -22, 0, 0 }, { 1.10, 1.22, 0.29, 1.55, -22, 0, 0 }, { 1.21, 0.90, 0.52, 1.55, -22, 0, 0 }, { 1.32, 0.55, 0.29, 1.55, -22, 0, 0 }, { 1.98, 0.55, 0.29, 1.55, -22, 0, 0 }, { 2.12, 0.1, 0.7, 1.55, -22, 1, 0 } },
		{ { 0, 2.78, 0.29, 1.45, 22, 0, 0 }, { 1.34, 2.78, 0.29, 1.45, 22, 0, 0 }, { 1.45, 2.35, 0.52, 1.45, 22, 0, 0 }, { 1.56, 1.90, 0.29, 1.45, 22, 0, 0 }, { 1.92, 1.90, 0.29, 1.45, 22, 0, 0 }, { 2.08, 1.5, 0.8, 1.5, 10, 1, 0 } },
	}
	if Czas.GOL then -- rozciąga się, jak może, ale piłka mija końce rękawic
		dodaj(CIALO, {
			{ 2.35, 0.45, 1.60, 2.80, -8, -4, -72, 0, 158, -4, 2, 158, -4, 2, 0, 6, -18 },
			{ 2.52, -0.25, 1.58, 2.62, -6, -2, -84, 0, 156, -4, 4, 156, -4, 4, 6, 8, -16 },
			{ 2.78, -0.90, 1.55, 1.56, -4, 2, -88, 0, 150, 0, 8, 150, 0, 8, 14, 6, -12 }, -- upadek na bok
			{ 3.00, -1.20, 1.55, 1.52, -4, 2, -86, 0, 140, 4, 16, 140, 4, 16, 22, 8, -10 }, -- ogląda się na siatkę
			{ 3.28, -1.25, 1.55, 1.50, -2, 6, -80, 0, 110, 8, 30, 110, 8, 30, 22, 0, -14 },
			{ 3.58, -1.20, 1.60, 0.98, 0, 22, -26, 0, 50, 20, 30, 50, 20, 30, 0, -8, -20 },
			{ 3.86, -1.15, 1.65, 0.88, 0, 24, 0, 0, 24, 18, 26, 24, 18, 26, -14, -14, -26 }, -- wstaje i kręci głową
			{ 4.12, -1.15, 1.65, 0.92, 0, 20, 0, 0, 18, 18, 24, 18, 18, 24, 14, -14, -26 },
			{ 4.40, -1.15, 1.65, 0.96, 0, 16, 0, 0, 20, 26, 28, 20, 26, 28, -6, -8, -18 },
			{ 4.80, -1.00, 1.60, 0.98, 0, 12, 0, 0, 24, 40, 32, 24, 40, 32, 0, 0, -6 },
		})
		dodaj(STOPY[1], { { 3.42, -1.80, 0.4, 1.6, -10, 1, 0 }, { 3.62, -1.85, 0.29, 1.85, -18, 0, 0 } })
		dodaj(STOPY[2], { { 3.42, -0.40, 0.4, 1.6, 10, 1, 0 }, { 3.66, -0.45, 0.29, 1.65, 18, 0, 0 } })
		WYD = { { 1.88, 0 }, { 2.06, 0.35 }, { 2.35, 0.75 }, { 2.62, 0.65 }, { 2.95, 0.30 }, { 3.25, 0 } }
		OCZY = { 0.5, 3.05, 3.25, 9, 10, 1.20 }
	else -- łapie w locie, pada, podnosi piłkę nad głowę i odrzuca ją
		dodaj(CIALO, {
			{ 2.35, 0.55, 1.60, 2.55, -8, -4, -80, 0, 156, -4, 2, 156, -4, 2, 0, 6, -18 },
			{ 2.50, 0.10, 1.60, 2.35, -6, -2, -88, 0, 154, -4, 4, 154, -4, 4, 0, 6, -14 },
			{ 2.74, -0.45, 1.60, 1.56, -4, 2, -86, 0, 152, -4, 6, 152, -4, 6, 0, 6, -8 },
			{ 2.94, -0.78, 1.62, 1.52, -4, 2, -84, 0, 146, -4, 8, 146, -4, 8, 0, 8, 0 },
			{ 3.18, -0.82, 1.70, 0.98, 0, 18, -26, 0, 72, -4, 10, 72, -4, 10, 0, -2, 0 },
			{ 3.34, -0.80, 1.75, 0.82, 0, 14, 0, 0, 60, -4, 10, 60, -4, 10, 0, 0, 0 },
			{ 3.52, -0.80, 1.75, 1.14, 0, -8, 0, 0, 176, 0, 0, 176, 0, 0, 0, 14, 6 }, -- skok z piłką nad głową
			{ 3.72, -0.80, 1.75, 0.94, 0, 0, 0, 0, 174, 0, 6, 174, 0, 6, 0, 10, 2 },
			{ 3.84, -0.75, 1.65, 1.02, 0, -16, 0, 0, 204, -4, 30, 204, -4, 30, 0, 8, 0 },
			{ 4.00, -0.70, 2.00, 1.04, 0, 14, 0, 0, 132, -4, 4, 132, -4, 4, 0, 2, -8 }, -- wyrzut
			{ 4.18, -0.65, 2.05, 0.98, 0, 20, 0, 0, 66, 6, 10, 66, 6, 10, 0, 4, -2 },
			{ 4.46, -0.60, 1.85, 1.05, 0, 8, 3, 0, 26, 30, 26, 26, 30, 26, 0, 4, 0 },
			{ 4.90, -0.60, 1.80, 0.98, 0, 12, 0, 0, 24, 46, 34, 24, 46, 34, 0, 4, 0 },
		})
		dodaj(STOPY[1], { { 3.00, -1.40, 0.4, 1.6, -10, 1, 0 }, { 3.16, -1.50, 0.29, 1.85, -18, 0, 0 } })
		dodaj(STOPY[2], { { 3.00, 0.10, 0.4, 1.6, 10, 1, 0 }, { 3.20, -0.12, 0.29, 1.65, 18, 0, 0 } })
		SKOKI = { { 3.40, 3.74, 0.95 } }
		WYD = { { 1.88, 0 }, { 2.06, 0.35 }, { 2.35, 0.75 }, { 2.74, 0.65 }, { 2.94, 0.50 }, { 3.20, 0.22 }, { 3.34, 0.15 }, { 3.52, 0.80 }, { 3.80, 0.75 }, { 4.00, 0.40 }, { 4.18, 0 } }
		OCZY = { 1, 3.16, 3.30, 3.78, 3.88, 1.20 }
	end
else -- strzał ze skillem: zasłania piłkę wyciągniętymi rękawicami i siłuje się z nią
	CIALO = {
		{ 0.00, 2.00, 1.30, 0.98, 0, 12, 0, 0, 24, 46, 34, 24, 46, 34, 0, 4, 0 },
		{ 0.50, 2.28, 1.30, 0.92, 2, 14, 5, 2, 30, 52, 28, 18, 44, 40, 3, 4, 0 },
		{ 1.00, 1.72, 1.30, 0.97, -2, 12, -5, -2, 18, 44, 40, 30, 52, 28, -3, 4, 0 },
		{ 1.50, 2.25, 1.30, 0.91, 2, 14, 4, 2, 30, 54, 26, 20, 46, 38, 3, 4, 0 },
		{ 1.95, 2.00, 1.30, 0.97, 0, 10, 0, 0, 30, 62, 16, 30, 62, 16, 0, 4, 0 },
		{ 2.22, 2.00, 1.30, 1.07, 0, 0, 0, 0, 50, 86, 6, 50, 86, 6, 0, 8, -4 }, -- rozkłada rękawice
		{ 2.45, 2.00, 1.30, 0.98, 0, 10, 0, 0, 88, -30, 14, 88, -30, 14, 0, 0, -12 }, -- klaśnięcie
		{ 2.64, 2.00, 1.30, 1.02, 0, 7, 0, 0, 84, -26, 20, 84, -26, 20, 0, 2, -4 },
		{ 3.00, 2.25, 1.40, 0.86, 2, 17, 5, 0, 36, 62, 26, 36, 62, 26, 2, 0, 0 }, -- podryguje na nogach
		{ 3.35, 1.80, 1.50, 0.97, -2, 12, -5, 0, 30, 58, 30, 30, 58, 30, -2, 4, 0 },
		{ 3.70, 2.20, 1.65, 0.86, 2, 17, 5, 0, 38, 62, 24, 38, 62, 24, 2, 0, 0 },
		{ 4.10, 2.05, 2.05, 0.96, -8, 12, -3, 0, 40, 50, 40, 40, 50, 40, 0, 2, -2 },
		{ 4.45, 2.49, 2.90, 0.84, -34, 20, 0, 0, 56, 26, 60, 56, 26, 60, 0, 0, -8 }, -- wychodzi piłce naprzeciw
		{ 4.84, 2.88, 3.55, 0.90, -53, 15, 0, 0, 116, 4, 6, 116, 4, 6, 0, 0, -12 }, -- obie rękawice naprzód
		{ 5.00, 2.90, 3.60, 0.92, -53, 13, 0, 0, 116, 3, 5, 116, 3, 5, 0, 0, -12 },
		{ 5.13, 3.08, 3.46, 0.84, -53, 5, 0, 0, 110, 9, 24, 110, 9, 24, 0, 2, -20 },
		{ 5.55, 2.94, 3.57, 0.88, -53, 13, 0, 0, 115, 4, 9, 115, 4, 9, 0, 0, -18 },
		{ 10.30, 3.00, 3.52, 0.86, -53, 13, 0, 0, 115, 4, 9, 115, 4, 9, 0, 0, -18 },
	}
	STOPY = {
		{ { 0, 1.22, 0.29, 1.55, -22, 0, 0 }, { 4.02, 1.22, 0.29, 1.55, -22, 0, 0 }, { 4.18, 1.52, 0.60, 2.40, -30, 0, 0 }, { 4.34, 1.92, 0.29, 3.30, -48, 0, 0 }, { 10.8, 2.22, 0.29, 3.30, -48, 0, 0 } },
		{ { 0, 2.78, 0.29, 1.45, 22, 0, 0 }, { 4.38, 3.01, 0.29, 1.45, 22, 0, 0 }, { 4.55, 3.38, 0.60, 2.60, -10, 0, 0 }, { 4.72, 3.70, 0.29, 3.70, -36, 0, 0 }, { 10.8, 3.70, 0.29, 3.70, -36, 0, 0 } },
	}
	WYD = { { 4.40, 0 }, { 4.86, 0.70 }, { 5.0, 0.70 } }
	if Czas.GOL then -- piłka przepycha się obok niego, a on siada z rozpędu
		dodaj(CIALO, {
			{ 10.62, 3.10, 3.42, 0.86, -53, 6, 0, 0, 110, 8, 20, 110, 8, 20, 0, 4, -22 },
			{ 10.90, 3.22, 3.32, 0.82, -50, 0, 4, 0, 106, 14, 32, 106, 14, 32, 0, 6, -26 },
			{ 11.04, 3.65, 3.20, 1.30, -34, -18, 14, 0, 136, 48, 10, 136, 48, 10, 0, 4, -28 }, -- odrzut w bok
			{ 11.24, 4.55, 3.05, 1.95, -12, -46, 16, 0, 126, 54, 0, 126, 54, 0, 0, -6, -26 },
			{ 11.50, 5.08, 3.00, 0.76, 4, -28, 0, 0, 66, 58, 10, 66, 58, 10, 0, -4, -20 },
			{ 11.66, 5.01, 3.00, 0.62, 4, -18, 0, 0, 36, 50, 16, 36, 50, 16, 0, -8, -20 },
			{ 12.10, 4.70, 3.00, 0.62, 2, -4, 0, 0, -30, 30, 8, -30, 30, 8, 0, -12, -28 }, -- siedzi
			{ 12.45, 4.70, 3.00, 0.62, 0, -2, 0, 0, -30, 30, 8, -30, 30, 8, 24, -12, -28 }, -- kręci głową
			{ 12.72, 4.70, 3.00, 0.62, 0, -2, 0, 0, -30, 30, 8, -30, 30, 8, -24, -12, -28 },
			{ 12.99, 4.70, 3.00, 0.62, 0, -2, 0, 0, -26, 30, 8, -30, 30, 8, 12, -10, -26 },
			{ 13.30, 4.70, 3.00, 0.62, 0, 4, 0, 0, 128, 20, 112, -26, 30, 8, -10, -6, -24 }, -- drapie się po głowie
			{ 13.48, 4.70, 3.00, 0.62, 0, 4, 0, 0, 138, 26, 118, -26, 30, 8, -12, -8, -24 },
			{ 13.66, 4.70, 3.00, 0.62, 0, 4, 0, 0, 128, 20, 112, -26, 30, 8, -10, -6, -24 },
			{ 13.90, 4.70, 3.00, 0.63, 0, 10, 0, 0, 50, 20, 40, -10, 26, 14, 0, -10, -22 },
			{ 14.30, 4.55, 2.80, 0.84, 0, 26, 0, 0, 30, 28, 30, 30, 28, 30, 0, -10, -16 },
			{ 14.70, 4.10, 2.45, 1.06, 0, 8, 0, 0, 10, 22, 24, 10, 22, 24, 0, 0, -8 },
			{ 15.25, 2.85, 1.75, 1.05, 0, 8, -3, 0, 16, 34, 30, 20, 30, 34, 0, 2, -2 },
			{ 16.00, 2.00, 1.30, 0.98, 0, 12, 0, 0, 24, 46, 34, 24, 46, 34, 0, 4, 0 },
		})
		dodaj(STOPY[1], { { 10.88, 2.22, 0.29, 3.30, -48, 0, 0 }, { 11.06, 2.90, 0.8, 3.6, -20, 1, 0 }, { 11.46, 4.36, 0.29, 4.5, 0, 1, 1 }, { 13.90, 3.9, 0.29, 4.5, 0, 1, 1 }, { 14.24, 3.85, 0.29, 3.25, -10, 0, 0 },
			{ 14.56, 3.85, 0.29, 3.25, -10, 0, 0 }, { 14.76, 3.1, 0.58, 2.7, -14, 0, 0 }, { 14.96, 2.2, 0.29, 2.2, -16, 0, 0 }, { 15.24, 2.2, 0.29, 2.2, -16, 0, 0 }, { 15.42, 1.7, 0.5, 1.85, -20, 0, 0 }, { 15.60, 1.22, 0.29, 1.55, -22, 0, 0 }, { 16, 1.22, 0.29, 1.55, -22, 0, 0 } })
		dodaj(STOPY[2], { { 10.88, 3.70, 0.29, 3.70, -36, 0, 0 }, { 11.06, 4.10, 0.8, 3.6, -10, 1, 0 }, { 11.46, 5.86, 0.29, 4.5, 0, 1, 1 }, { 13.90, 5.4, 0.29, 4.5, 0, 1, 1 }, { 14.24, 5.30, 0.29, 3.15, 10, 0, 0 },
			{ 14.80, 5.30, 0.29, 3.15, 10, 0, 0 }, { 15.02, 4.4, 0.60, 2.5, 14, 0, 0 }, { 15.24, 3.5, 0.29, 1.9, 18, 0, 0 }, { 15.62, 3.5, 0.29, 1.9, 18, 0, 0 }, { 15.79, 3.1, 0.45, 1.65, 20, 0, 0 }, { 15.95, 2.78, 0.29, 1.45, 22, 0, 0 }, { 16, 2.78, 0.29, 1.45, 22, 0, 0 } })
		dodaj(WYD, { { 10.7, 0.70 }, { 10.92, 0.45 }, { 11.10, 0 } })
		OCZY = { 0.5, 11.9, 12.15, 14.2, 14.5, 0.78 }
	else -- wyrywa piłkę i pada z nią na bok
		dodaj(CIALO, {
			{ 10.66, 2.96, 3.60, 0.89, -53, 16, 0, 0, 116, 4, 7, 116, 4, 7, 0, 0, -14 },
			{ 11.00, 2.86, 3.66, 0.94, -52, 15, 0, 0, 116, 4, 5, 116, 4, 5, 0, 4, -12 },
			{ 11.18, 2.70, 3.40, 0.76, -40, 12, -8, 0, 66, 2, 34, 66, 2, 34, -8, 10, -6 }, -- przyciąga piłkę
			{ 11.36, 2.02, 3.10, 1.30, -20, 2, -34, 0, 134, -2, 12, 134, -2, 12, -10, 10, -12 }, -- wybicie
			{ 11.70, -0.11, 2.70, 3.05, -8, -4, -80, 0, 156, -4, 2, 156, -4, 2, 0, 6, -18 }, -- parada
			{ 11.88, -0.94, 2.60, 2.58, -6, -2, -88, 0, 154, -4, 4, 154, -4, 4, 0, 6, -14 },
			{ 12.12, -1.70, 2.45, 1.56, -4, 2, -86, 0, 152, -4, 6, 152, -4, 6, 0, 6, -8 },
			{ 12.36, -2.05, 2.35, 1.52, -4, 2, -84, 0, 146, -4, 8, 146, -4, 8, 0, 8, 0 },
			{ 12.70, -2.12, 2.10, 0.96, 0, 18, -26, 0, 72, -4, 10, 72, -4, 10, 0, -2, 0 },
			{ 12.94, -2.10, 1.95, 0.82, 0, 14, 0, 0, 60, -4, 10, 60, -4, 10, 0, 0, 0 },
			{ 13.20, -2.10, 1.85, 1.14, 0, -8, 0, 0, 176, 0, 0, 176, 0, 0, 0, 14, 6 }, -- skok z piłką nad głową
			{ 13.52, -2.10, 1.80, 0.92, 0, 2, 0, 0, 172, 0, 8, 172, 0, 8, 0, 8, 2 },
			{ 13.80, -2.10, 1.75, 1.12, 0, -6, 0, 0, 176, 0, 2, 176, 0, 2, 0, 12, 4 },
			{ 14.14, -2.05, 1.65, 1.02, 0, -16, 0, 0, 204, -4, 30, 204, -4, 30, 0, 8, 0 },
			{ 14.35, -2.00, 2.00, 1.04, 0, 14, 0, 0, 132, -4, 4, 132, -4, 4, 0, 2, -8 }, -- wyrzut
			{ 14.56, -1.95, 2.05, 0.98, 0, 20, 0, 0, 66, 6, 10, 66, 6, 10, 0, 4, -2 },
			{ 14.86, -1.60, 1.80, 1.06, 0, 8, 4, 0, 26, 30, 26, 26, 30, 26, 0, 4, 0 },
			{ 15.20, -0.20, 1.50, 0.99, 6, 10, 7, 0, 24, 44, 30, 20, 40, 36, -4, 4, 0 },
			{ 15.60, 1.45, 1.35, 1.01, 5, 10, 5, 0, 24, 46, 32, 22, 44, 34, -3, 4, 0 },
			{ 16.00, 2.00, 1.30, 0.98, 0, 12, 0, 0, 24, 46, 34, 24, 46, 34, 0, 4, 0 },
		})
		dodaj(STOPY[1], { { 11.24, 2.22, 0.29, 3.30, -48, 0, 0 }, { 11.44, 1.37, 0.9, 3.0, -30, 1, 0 }, { 12.44, -2.7, 0.4, 2.2, -10, 1, 0 }, { 12.68, -2.80, 0.29, 1.95, -18, 0, 0 },
			{ 14.80, -2.80, 0.29, 1.95, -18, 0, 0 }, { 15.00, -1.9, 0.55, 1.75, -12, 0, 0 }, { 15.18, -0.95, 0.29, 1.6, -14, 0, 0 }, { 15.40, -0.95, 0.29, 1.6, -14, 0, 0 }, { 15.58, 0.3, 0.55, 1.58, -14, 0, 0 }, { 15.76, 1.22, 0.29, 1.55, -22, 0, 0 }, { 16, 1.22, 0.29, 1.55, -22, 0, 0 } })
		dodaj(STOPY[2], { { 11.28, 3.70, 0.29, 3.70, -36, 0, 0 }, { 11.50, 2.63, 0.9, 3.2, 0, 1, 0 }, { 12.44, -1.2, 0.4, 2.2, 10, 1, 0 }, { 12.72, -1.42, 0.29, 1.75, 18, 0, 0 },
			{ 14.62, -1.42, 0.29, 1.75, 18, 0, 0 }, { 14.82, -0.5, 0.55, 1.65, 14, 0, 0 }, { 15.00, 0.75, 0.29, 1.5, 16, 0, 0 }, { 15.22, 0.75, 0.29, 1.5, 16, 0, 0 }, { 15.40, 1.9, 0.55, 1.47, 18, 0, 0 }, { 15.58, 2.78, 0.29, 1.45, 22, 0, 0 }, { 16, 2.78, 0.29, 1.45, 22, 0, 0 } })
		SKOKI = { { 13.02, 13.46, 1.05 } }
		dodaj(WYD, { { 10.98, 0.70 }, { 11.18, 0.15 }, { 11.45, 0.60 }, { 11.70, 1.10 }, { 12.12, 0.95 }, { 12.40, 0.75 }, { 12.74, 0.22 }, { 12.94, 0.15 }, { 13.18, 0.85 }, { 14.05, 0.85 }, { 14.35, 0.40 }, { 14.60, 0 } })
		OCZY = { 1, 12.86, 13.0, 14.0, 14.12, 0.78 }
	end
end
local PCHA = if Czas.GOL then Czas.KR else Czas.SM
local function SILUJE(t) -- 0–1: teraz siłuje się z piłką
	if Czas.SZYBKO then return 0 end
	return gladko(Czas.KON + 0.1, Czas.KON + 0.5, t) * (1 - gladko(PCHA - 0.25, PCHA - 0.02, t))
end

function P.nowy(dom, skala, wzor)
	local s = setmetatable(Kot.nowy(dom, skala, wzor, Dane), P)
	s.rekawy = {}
	for i = 1, if wzor then 0 else 2 do -- rękaw widoczny tylko przy wyciągniętych rękach
		local p = Instance.new("Part")
		p.Name, p.Material, p.Color, p.Transparency = "Rekaw", Enum.Material.SmoothPlastic, Color3.fromHex("46A6EE"), 1
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Parent = dom
		s.rekawy[i] = p
	end
	return s
end
function P:ustaw_miejsce(cf) self.baza = cf * CF(-0.5, 0, 0) end -- klucze stoją przy x = 2, wspólne miejsce bramkarza jest pół studa dalej; X: w prawo na ekranie, Z: ku strzelcowi

-- cała poza w chwili t (bez ruszania części)
function P:_poza(t)
	t %= Czas.D
	local k = {}
	for i = 2, 17 do k[i] = klucze(CIALO, t, i) end
	local K, ox, oz, O = self.k, self.baza.XVector, self.baza.ZVector, self.baza.Position
	local sk = 0
	for _, s in SKOKI do
		local x = udzial(s[1], s[2], t)
		sk += s[3] * 4 * x * (1 - x)
	end
	local W = 2 * math.pi / Czas.D
	local od = sin(t * W * 9) * 0.02
	do -- w siłowaniu cały się trzęsie i podryguje na nogach
		local w = SILUJE(t)
		k[2] += 0.025 * w * sin(t * 39)
		k[4] += 0.03 * w * sin(t * 13)
		k[6] += 1.6 * w * sin(t * 13 + 1)
		k[15] += 3 * w * sin(t * 5)
	end
	local alfa = rad(k[5])
	local przod = oz * cos(alfa) + ox * sin(alfa)
	local R = {}
	R.LowerTorso = CFrame.lookAlong(O + ox * k[2] + oz * k[3] + V3(0, k[4] + sk + od, 0), przod) * CFrame.Angles(0, 0, rad(k[7])) * CFrame.Angles(rad(-k[6] * 0.35), 0, 0)
	R.UpperTorso = R.LowerTorso * self:_od("LowerTorso", "UpperTorso") * CFrame.Angles(rad(-k[6] * 0.75), rad(k[8]), 0)
	R.Head = R.UpperTorso * self:_od("UpperTorso", "Head") * CFrame.Angles(0, rad(-k[8] * 0.8 + k[15]), 0) * CFrame.Angles(rad(k[6] * 0.85 + k[16]), 0, 0)
	local wyd = klucze(WYD, t, 2)
	self:_reka(R, "Right", k[9], k[10], k[11], wyd)
	self:_reka(R, "Left", k[12], k[13], k[14], wyd)
	return R, k, przod, sk, wyd
end
-- piłka między rękawicami w chwili t
function P:pilka(t)
	local R = self:_poza(t)
	local K = self.k
	local a, b = R.RightHand, R.LeftHand
	return (a.Position + b.Position) / 2 - (a.YVector + b.YVector) * (0.24 * K)
end

function P:ustaw(t)
	t %= Czas.D
	local K = self.k
	local R, k, przod, sk, wyd = self:_poza(t)
	for i, n in { "Right", "Left" } do
		local a, b, p = R[n .. "UpperArm"].Position, R[n .. "Hand"].Position, self.rekawy[i]
		p.Transparency = if wyd < 0.05 then 1 else 0
		if wyd >= 0.05 then
			p.Size = V3(0.34 * K, (b - a).Magnitude, 0.34 * K)
			local y = (a - b).Unit
			p.CFrame = CFrame.fromMatrix((a + b) / 2, y:Cross(R.UpperTorso.LookVector).Unit, y)
		end
	end
	self:_dodatki(R, t * 2 * Kot.DLUGOSC / Czas.D, k[17], 0) -- dwa pełne przebiegi na pętlę, żeby ogon i uszy nie skoczyły na szwie
	do -- oczy: radość po obronie, przygaszone po golu
		local q = OCZY
		local z = q[1] * gladko(q[2], q[3], t) * (1 - gladko(q[4], q[5], t))
		z = max(z, 0.42 * SILUJE(t)) -- mruży oczy z wysiłku
		z = max(z, if math.abs(t - q[6]) < 0.07 or (not Czas.SZYBKO and math.abs(t - 15.3) < 0.07) then 0.5 else 0)
		for _, o in self.oczy do
			local h = 0.52 * z
			for _, p in { o.lid, o.a, o.b } do p.Transparency = if z < 0.03 then 1 else 0 end
			o.lid.Size = V3(0.42, max(0.02, h), 0.05) * K
			o.lid.CFrame = R.Head * CF(V3(o.x, 1.13 - h / 2, -0.825) * K)
			for q, p in { o.a, o.b } do
				local zn = if q == 1 then -1 else 1
				p.CFrame = R.Head * CF(V3(o.x + zn * 0.095, 1.13 - h * 0.56 - 0.01, -0.852) * K) * CFrame.Angles(0, 0, rad(-zn * 32 * gladko(0.75, 1, z)))
			end
		end
	end
	local ox, oz, O = self.baza.XVector, self.baza.ZVector, self.baza.Position
	local mied = R.LowerTorso
	for i, n in { "Right", "Left" } do
		local z = if i == 1 then 1 else -1
		local tor = STOPY[i]
		local wol, siad = klucze(tor, t, 6), klucze(tor, t, 7)
		local plan = O + ox * klucze(tor, t, 2) + oz * klucze(tor, t, 4) + V3(0, klucze(tor, t, 3) + sk * 0.95, 0)
		local wisi = mied * (V3(0.33 * z, -0.47 - 0.05 * z, 0.10 + 0.12 * z) * K):Lerp(V3(0.40 * z, -0.06, -0.52) * K, siad)
		local st, kol = self:_noga(R, n, plan:Lerp(wisi, wol))
		local as = rad(klucze(tor, t, 5))
		local A = CFrame.lookAlong(st, oz * cos(as) + ox * sin(as)) * CFrame.Angles(rad(-26 * min(1, sk * 1.4 + 1.6 * max(0, klucze(tor, t, 3) - 0.29) * (1 - wol))), 0, 0)
		local y = (kol - st).Unit
		local look = mied.LookVector:Lerp(mied.UpVector, siad)
		local x = look:Cross(y)
		local B = if x.Magnitude > 0.05 then CFrame.fromMatrix(st, x.Unit, y) else A
		R[n .. "Foot"] = A:Lerp(B, wol)
	end
	self:_poloz(R)
end
return P
