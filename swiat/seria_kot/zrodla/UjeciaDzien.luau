--!strict
-- UjeciaDzien: film z wieloma widzami naraz (klient, tryb Play w miejscu filmowym).
--   python -B swiat/zapowiedz_film/nagraj.py 1-3 --modul UjeciaDzien …
-- Obsada: szablony Awatar_d01, Awatar_d02, … (wdroz.py --osoby <plik poza repo>); nick, kolory kota i gag siedzą
-- w atrybutach szablonu, więc nowy dzień = nowy plik z osobami, bez zmian w kodzie i bez nicków w repo.
-- 1–2 „po głowach”: gracze stoją w rzędzie, mały Crycket skacze im po głowach jak po trampolinach; każde lądowanie
--   to obłok i nowy kot z własnym gagiem. Jedno ciągłe ujęcie, nagrywane w dwóch częściach (Studio nagrywa 30 s).
-- 3 „zdjęcie klasowe”: wszystkie koty na trybunie. Muzyka 100 uderzeń na minutę: lądowania leżą na siatce 0,3 s.
local RS = game:GetService("ReplicatedStorage")
local F = RS:WaitForChild("FilmZapowiedz")
local Film = require(F:WaitForChild("Film")) :: any
local A = require(F:WaitForChild("Aktorzy")) :: any
local Plany = require(F:WaitForChild("Plany")) :: any
local UF = require(F:WaitForChild("Ujecia")) :: any
local Z = require(F:WaitForChild("Zmiana")) :: any
local UK = require(F:WaitForChild("UjeciaKot")) :: any
local H, K = UF.pomoc, UK.pomoc
local P = Plany.P

local U = {}
-- chwile lądowań na kolejnych głowach (czas całego filmu) i podział ujęcia na dwie części
U.lad = { 1.5, 3.0, 4.5, 5.7, 6.9, 8.1, 9.3, 10.5, 11.7, 12.9 }
U.podzial, U.koniec = 6.3, 14.1
-- Day 4: pierwsza osoba z polem `poprawka` to kot z poprzedniego filmu (reklamacja z komentarza): zaczyna jako smutny kot
-- w złej koszulce, Crycket spada mu na głowę i kot wychodzi z obłoku w dobrej; potem normalna kolejka
local pierwszy = Z.postac("d01")
U.poprawka = pierwszy ~= nil and pierwszy.poprawka == true
if U.poprawka then
	U.lad = { 2.1, 3.9, 5.1, 6.3, 7.5, 8.7, 9.9, 11.1, 12.3, 13.5, 14.7 }
	U.podzial, U.koniec = 8.1, 15.9
	U.odst = 4.1 -- szersze awatary (rozłożone ręce) nie stykają się dłońmi
end
-- wspólne zdjęcie wszystkich dotychczasowych kotów (szablony Awatar_w01, … = osoby z poprzednich dni, wdroz.py --dawni):
-- tłum potrzebuje dłuższego ujęcia, żeby każdy znalazł swojego
U.tlum = RS.FilmAktorzy:FindFirstChild("Awatar_w01") ~= nil
-- 11 osób bez poprawki (Day 5): jedno lądowanie więcej
if not U.poprawka and RS.FilmAktorzy:FindFirstChild("Awatar_d11") then
	table.insert(U.lad, 14.1)
	U.koniec = 15.3
end
-- „100 miejsc” (D-379): ponad 60 kotów = wielkie schody, na których wszyscy śpią; 3 = zakończenie, 4 = okładka, 5 = początek
U.plac = RS.FilmAktorzy:FindFirstChild("Awatar_w61") ~= nil
U.czasy = { U.podzial, U.koniec - U.podzial, if U.plac then 8.8 elseif U.tlum then 6.0 else 4.2, 1.6, 3.9 }

local sin, cos, rad, clamp, floor = math.sin, math.cos, math.rad, math.clamp, math.floor
local V, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local g, przedz, wyj, wej, back, imp = H.g, H.przedz, H.wyj, H.wej, H.back, H.imp
local m = K.m

local zrob: { [number]: () -> any } = {}
local GLEBIA: { [number]: { number } } = { { 12, 6, 0.4 }, { 12, 6, 0.4 }, { 18, 10, 0.4 } }
local ZOLTY = Color3.fromRGB(255, 214, 92)

U.p = { x0 = -1.5, odst = U.odst or 3.85, z = -0.6, przod = V(-0.06, 0, 1), skala = 0.8, luk = 0.72, -- rząd graczy; skala Crycketa; wysokość łuku
	dal = 12.2, oko = 4.8, cel = 4.3, fov = 42, podpisY = 0.55, podpisZ = 1.5, podpis = 3.0,
	trybuna = { odst = 3.35, stopien = 2.75, glab = 2.5, z = -1.4 } }

local function osoby(litera: string?): { string }
	local l = {}
	for i = 1, 90 do
		local id = string.format("%s%02d", litera or "d", i)
		if not RS.FilmAktorzy:FindFirstChild("Awatar_" .. id) then
			break
		end
		table.insert(l, id)
	end
	return l
end
local function nick(id: string): string
	return tostring(RS.FilmAktorzy:FindFirstChild("Awatar_" .. id):GetAttribute("Nick") or "you")
end

-- latarnie, maszty i chorągiewki między kamerą a rzędem (oraz sznur w poprzek ścieżki) znikają na czas ujęcia
local schowane: { BasePart } = {}
local function chowaj(srodek: Vector3, roz: Vector3, prog: number)
	local film = workspace:FindFirstChild("FilmZapowiedz") :: Instance
	for _, b in workspace:GetPartBoundsInBox(CF(srodek), roz) do
		if not b:IsDescendantOf(film) and b.Position.Y + b.Size.Y / 2 - P.walka.Y > prog and b.Size.Magnitude < 24 then
			b.LocalTransparencyModifier = 1
			table.insert(schowane, b)
		end
	end
end
local function odslon(x0: number, x1: number)
	local W = P.walka
	chowaj(W + V((x0 + x1) / 2, 2, 1), V(x1 - x0, 4.5, 7), 0.4) -- kwiatki tam, gdzie stoją koty
	chowaj(W + V((x0 + x1) / 2, 5, 8), V(x1 - x0, 9, 12), 1.4)
	chowaj(W + V((x0 + x1) / 2, 8, 0), V(x1 - x0, 7, 8), 4)
end

-- mały Crycket: szablon na chwilę mniejszy, więc podparcia i bryły liczą się już dla małego kota
local function malyKot(poz: Vector3, patrz: Vector3, skala: number): any
	local w = RS.FilmAktorzy:FindFirstChild("Kot") :: Model
	local s0 = w:GetScale()
	w:ScaleTo(s0 * skala)
	local k = H.kot(poz, patrz, "brak")
	w:ScaleTo(s0)
	return k
end

-- ===== gagi po zamianie: d = czas od lądowania na głowie; zwraca pozę, podskok, oczy (zamknięte, skala), buzię (o, język) =====
-- `w` = lista rzeczy z głowy kota (Z.wlosy); `przes(cf, ktora)` odsuwa je na chwilę w układzie głowy
type Stan = { k: any, w: any, przes: (CFrame, ((any, number) -> boolean)?) -> (), obrot: number, lezy: number }
local GAGI: { [string]: (Stan, number) -> (any, number, number, number, number, number) } = {}

-- czarny kot bez twarzy: najpierw nic, potem otwierają się wielkie oczy
function GAGI.oczy(_s, d)
	local otw = back(clamp((d - 0.62) / 0.16, 0, 1), 1.2)
	return { Head = { 6 * otw, 0, 6 * imp(d, 0.62, 0.5) }, LeftEar = { 0, 0, -20 * imp(d, 0.6, 0.4) }, RightEar = { 0, 0, 20 * imp(d, 0.6, 0.4) } },
		0.18 * sin(math.pi * przedz(d, 0.62, 0.86)), math.max(1 - otw, H.mruganie(d, { 1.0, 1.16 })), 1 + 0.38 * otw, 0.6 * otw, 0
end
-- miecz nie zmalał razem z kotem: chwieje się i leci na plecy, łapy w górze
function GAGI.miecz(s, d)
	local chw = g(przedz(d, 0.4, 0.55)) * (1 - przedz(d, 0.78, 0.9))
	local u = wej(przedz(d, 0.74, 1.02))
	local odb = 0.1 * sin(math.pi * przedz(d, 1.02, 1.2)) - 0.0
	s.lezy = u - odb
	local mach = sin(d * 38) * (chw + (1 - przedz(d, 0.95, 1.1)) * u)
	local nogi = g(przedz(d, 0.8, 1.05))
	return { UpperTorso = { 10 * chw * sin(d * 20), 0, 7 * chw * sin(d * 16) }, Head = { 14 * u, 0, 0 },
		RightUpperArm = { -20 * u, 0, 78 * chw + 62 * u + 22 * mach }, LeftUpperArm = { -20 * u, 0, -78 * chw - 62 * u + 22 * mach },
		RightUpperLeg = { 62 * nogi + 9 * sin(d * 24) * nogi, 0, 5 * nogi }, LeftUpperLeg = { 62 * nogi - 9 * sin(d * 24) * nogi, 0, -5 * nogi },
		RightLowerLeg = { -34 * nogi, 0, 0 }, LeftLowerLeg = { -34 * nogi, 0, 0 }, Tail = { 78 * u, 0, 0 } },
		0, H.mruganie(d, { 1.02 }), 1 + 0.3 * chw + 0.3 * u, 0.7 * math.max(chw, u), 0
end
-- spokojne kiwnięcie: „no, może być”
function GAGI.kiwa(_s, d)
	local k = imp(d, 0.55, 0.34) + imp(d, 0.95, 0.34)
	return { Head = { -13 * k, 14 * g(przedz(d, 0.4, 0.6)), 0 }, UpperTorso = { -2 * k, 6, 0 } }, 0,
		math.max(0.42 * g(przedz(d, 0.45, 0.6)), H.mruganie(d, { 1.25 })), 1, 0, 0
end
-- wszystko z głowy podskakuje i spada z powrotem, każda rzecz po kolei
function GAGI.czapki(s, d)
	s.przes(CF(), nil)
	for i in s.w do
		local u = przedz(d, 0.42 + 0.05 * i, 0.92 + 0.05 * i)
		s.przes(CF(0, (0.75 + 0.3 * i) * 4 * u * (1 - u), 0) * ANG(0, rad(360) * g(u), 0), function(_, j)
			return j == i
		end)
	end
	local pat = g(przedz(d, 0.42, 0.55)) * (1 - g(przedz(d, 0.95, 1.05)))
	local st = imp(d, 0.98 + 0.05 * #s.w, 0.2)
	return A.dodaj(H.ugiecie(16 * st), { Head = { 22 * pat - 10 * st, 0, 0 }, RightUpperArm = { 0, 0, 40 * pat }, LeftUpperArm = { 0, 0, -40 * pat } }),
		0, 0.9 * st, 1 + 0.25 * pat, 0.6 * pat, 0
end
-- włosy i gogle zjeżdżają na oczy; potrząsa głową, wracają
function GAGI.gogle(s, d)
	local dol = wyj(przedz(d, 0.44, 0.56)) * (1 - back(clamp((d - 1.02) / 0.16, 0, 1), 1.4))
	s.przes(CF(0, -0.5 * dol, -0.12 * dol) * ANG(rad(-9 * dol), 0, rad(5 * dol)), nil)
	local trz = sin(d * 40) * g(przedz(d, 0.72, 0.8)) * (1 - g(przedz(d, 0.98, 1.06)))
	return { Head = { 0, 17 * trz, 0 }, LeftUpperArm = { 0, 0, -30 * dol }, RightUpperArm = { 0, 0, 30 * dol } }, 0.14 * imp(d, 1.02, 0.2),
		H.mruganie(d, { 1.2 }), 1.12, 0.55 * dol, 0
end
-- filtr pieska: kot dyszy i merda ogonem jak pies
function GAGI.pies(_s, d)
	local u = g(przedz(d, 0.42, 0.55))
	return { Head = { 3 * sin(d * 34) * u, 0, 9 * u }, Tail = { 24 * u, 46 * sin(d * 30) * u, 0 }, TailTip = { 0, 30 * sin(d * 30 - 0.8) * u, 0 },
		RightUpperArm = { 34 * u, 0, -10 * u }, LeftUpperArm = { 34 * u, 0, 10 * u }, RightLowerArm = { 46 * u, 0, 0 }, LeftLowerArm = { 46 * u, 0, 0 },
		RightHand = { -40 * u, 0, 0 }, LeftHand = { -40 * u, 0, 0 } }, 0.05 * math.abs(sin(d * 17)) * u, H.mruganie(d, { 1.1 }), 1.1, 0.34 * u, 0.9 * u
end
-- królicze uszy: kica
function GAGI.krolik(_s, d)
	local t0, T = 0.42, 0.3
	local i = floor((d - t0) / T)
	local u = if d >= t0 and i < 3 then ((d - t0) % T) / T else 0
	local ziem = if d >= t0 and i < 3 then imp(u, 0.86, 0.3) else 0
	return A.dodaj(H.ugiecie(22 * ziem), { Head = { 8 * u, 0, 0 }, RightUpperArm = { 40, 0, -8 }, LeftUpperArm = { 40, 0, 8 },
		RightLowerArm = { 60, 0, 0 }, LeftLowerArm = { 60, 0, 0 }, RightHand = { -50, 0, 0 }, LeftHand = { -50, 0, 0 } }),
		0.62 * 4 * u * (1 - u), H.mruganie(d, { 0.72, 1.28 }), 1.1, 0, 0
end
-- hełm kręci się na głowie dookoła, kot dostaje zawrotu
function GAGI.helm(s, d)
	local u = g(przedz(d, 0.42, 0.96))
	s.przes(ANG(0, rad(720) * u, 0) * CF(0, 0.07 * sin(math.pi * u), 0), nil)
	local zaw = g(przedz(d, 0.5, 0.7)) * (1 - g(przedz(d, 1.2, 1.4)))
	return { Head = { 5 * sin(d * 13) * zaw, 0, 9 * cos(d * 13) * zaw }, UpperTorso = { 0, 0, 5 * sin(d * 13) * zaw } }, 0, 0.35 * zaw + H.mruganie(d, { 1.3 }) * (1 - zaw), 1.15, 0.45 * zaw, 0
end
-- otrzepuje się i bujna czupryna robi się jeszcze większa
function GAGI.fryzura(s, d)
	local trz = sin(d * 44) * g(przedz(d, 0.4, 0.5)) * (1 - g(przedz(d, 0.8, 0.92)))
	s.przes(ANG(0, rad(-10 * sin(d * 44 - 0.9) * (1 - g(przedz(d, 0.8, 0.95)))) * (if d > 0.4 then 1 else 0), 0) * CF(0, 0.1 * imp(d, 0.9, 0.3), 0), nil)
	return { Head = { -4 * math.abs(trz), 26 * trz, 6 * trz }, LeftEar = { 0, 0, -20 * trz }, RightEar = { 0, 0, -20 * trz },
		Tail = { 10, 30 * trz, 0 } }, 0.16 * imp(d, 0.92, 0.26), math.max(0.95 * g(przedz(d, 0.4, 0.48)) * (1 - g(przedz(d, 0.86, 0.94))), H.mruganie(d, { 1.3 })), 1.15, 0, 0
end
-- obrót na pięcie i rozłożone łapy: „ta-da”
function GAGI.taniec(s, d)
	s.obrot = 360 * g(przedz(d, 0.42, 0.9))
	local lec = sin(math.pi * przedz(d, 0.42, 0.9))
	local tada = back(clamp((d - 0.88) / 0.16, 0, 1), 1.3)
	return { UpperTorso = { -5 * tada, 0, 0 }, Head = { 6 * tada, 0, 8 * tada }, RightUpperArm = { 0, 0, 40 * lec + 72 * tada }, LeftUpperArm = { 0, 0, -40 * lec - 72 * tada },
		Tail = { 24 * tada, 0, 0 } }, 0.7 * lec, H.mruganie(d, { 1.15 }), 1.15, 0.5 * tada, 0
end

-- „Evil Larry”: kamienna twarz, powoli nachyla się prosto do kamery i patrzy bez mrugnięcia
function GAGI.larry(s, d)
	local u = g(przedz(d, 0.42, 1.0))
	s.naprzod = 2.1 * u
	return { UpperTorso = { -13 * u, 0, 0 }, Head = { 9 * u, 0, 5 * u }, RightUpperArm = { -16 * u, 0, 4 }, LeftUpperArm = { -16 * u, 0, -4 },
		LeftEar = { 0, 0, 12 * u }, RightEar = { 0, 0, -12 * u }, Tail = { 30 * u, 0, 0 } }, 0, 0.34 * u, 1.22, 0, 0
end

-- poprawiona koszulka: spojrzenie na pierś i dumne „ta-da” z łapami na boki, żeby było widać nadruk
function GAGI.bluza(_s, d)
	local patrzy = g(przedz(d, 0.4, 0.52)) * (1 - g(przedz(d, 0.74, 0.84)))
	local tada = back(clamp((d - 0.8) / 0.16, 0, 1), 1.3)
	return { Head = { -15 * patrzy + 5 * tada, 0, 7 * tada }, UpperTorso = { 5 * tada, 0, 0 }, RightUpperArm = { 0, 0, 22 * patrzy + 74 * tada },
		LeftUpperArm = { 0, 0, -22 * patrzy - 74 * tada }, Tail = { 26 * tada, 20 * sin(d * 16) * tada, 0 } },
		0.34 * sin(math.pi * przedz(d, 0.8, 1.06)) + 0.22 * sin(math.pi * przedz(d, 1.12, 1.34)), H.mruganie(d, { 1.5 }), 1.12 + 0.24 * patrzy + 0.1 * tada, 0.55 * math.max(patrzy * 0.6, tada), 0
end
-- uchyla kapelusza i kłania się
function GAGI.kapelusz(s, d)
	local u = g(przedz(d, 0.42, 0.66)) * (1 - g(przedz(d, 1.08, 1.3)))
	s.przes(CF(0.42 * u, 0.62 * u, 0) * ANG(0, 0, rad(-24 * u)), function(x)
		return string.find(x.rzecz, "Hat", 1, true) ~= nil or string.find(x.rzecz, "Cowboy", 1, true) ~= nil
	end)
	return { UpperTorso = { -15 * u, 0, 0 }, Head = { -9 * u, 0, -7 * u }, RightUpperArm = { 0, 0, 104 * u }, Tail = { 22 * u, 0, 0 } },
		0, math.max(0.85 * g(przedz(d, 0.6, 0.7)) * (1 - g(przedz(d, 1.02, 1.12))), 0), 1.05, 0, 0
end
-- model: powolne spojrzenie przez ramię, zarzut grzywką
function GAGI.moda(s, d)
	local bok = g(przedz(d, 0.4, 0.6)) * (1 - g(przedz(d, 0.84, 0.98)))
	local zarz = imp(d, 0.86, 0.3)
	s.obrot = -42 * bok
	s.przes(ANG(rad(-9 * zarz), rad(12 * zarz), 0) * CF(0, 0.06 * zarz, 0), nil)
	return { Head = { 12 * zarz - 4 * bok, 30 * bok, -8 * bok }, UpperTorso = { 4 * zarz, 0, 0 }, LeftUpperArm = { 0, 0, -36 * bok }, Tail = { 20, 26 * sin(d * 9), 0 } },
		0, math.max(0.48 * bok, H.mruganie(d, { 1.3 })), 1.08, 0, 0
end
-- anielskie skrzydła: kot unosi się i macha łapami
function GAGI.skrzydla(_s, d)
	local u = g(przedz(d, 0.42, 0.72)) * (1 - wej(przedz(d, 1.5, 1.75)))
	local mach = sin(d * 26) * u
	return { RightUpperArm = { 0, 0, 62 * u + 24 * mach }, LeftUpperArm = { 0, 0, -62 * u - 24 * mach }, Head = { 9 * u, 0, 4 * sin(d * 5) },
		RightUpperLeg = { -12 * u + 7 * sin(d * 12) * u, 0, 0 }, LeftUpperLeg = { -12 * u - 7 * sin(d * 12) * u, 0, 0 }, Tail = { -12 * u, 0, 0 } },
		1.05 * u + 0.07 * sin(d * 13) * u, 0.9 * g(przedz(d, 0.7, 0.8)) * (1 - g(przedz(d, 1.2, 1.3))), 1.1, 0.35 * u, 0
end
-- pierwsza rzecz po zamianie: mycie łapy; potem przyłapany zerka na widza
function GAGI.myje(_s, d)
	local u = g(przedz(d, 0.42, 0.56))
	local liz = math.max(0, sin((d - 0.5) * 21)) * u * (1 - g(przedz(d, 1.0, 1.06)))
	local zerk = g(przedz(d, 1.02, 1.1))
	return { RightUpperArm = { 31 * u, 0, -26 * u }, RightLowerArm = { 50 * u, 0, 0 }, RightHand = { 14 * u, 0, 0 },
		Head = { -5 * u + 7 * liz + 5 * zerk, -13 * u * (1 - zerk), 6 * u * (1 - zerk) }, Tail = { 14, 22 * sin(d * 8), 0 } }, 0,
		math.max(0.7 * u * (1 - zerk), 0), 1 + 0.3 * zerk, 0, 0.95 * liz
end
-- za ciężka głowa: nogi się uginają i drżą, aż wszystko zjeżdża na oczy
function GAGI.ciezka(s, d)
	local u = g(przedz(d, 0.42, 0.7))
	local plop = wyj(przedz(d, 0.96, 1.06))
	local drz = sin(d * 46) * u * (1 - plop)
	s.przes(CF(0, -0.34 * plop, -0.04 * plop) * ANG(0, 0, rad(9 * sin(d * 12) * u * (1 - plop))), nil)
	return A.dodaj(H.ugiecie(30 * u - 12 * plop), { Head = { -6 * u, 0, 5 * sin(d * 12) * u * (1 - plop) }, UpperTorso = { 0, 0, 1.6 * drz },
		RightUpperArm = { 0, 0, (44 + 7 * drz) * u }, LeftUpperArm = { 0, 0, -(44 - 7 * drz) * u } }), 0, 0, 1.15 + 0.2 * u, 0.5 * u * (1 - plop), 0
end
-- przewraca się na bok i od razu śpi (na boku widać twarz)
function GAGI.drzemka(s, d)
	local u = wej(przedz(d, 0.38, 0.66)) - 0.05 * sin(math.pi * przedz(d, 0.66, 0.84))
	s.bokiem = u
	if s.zetki then
		s.zetki(d - 0.66)
	end
	local nogi = g(przedz(d, 0.55, 0.9))
	return { Head = { -4 * u, 0, 3 * sin(d * 3.5) * u }, RightUpperArm = { 30 * u, 0, -6 * u }, LeftUpperArm = { 24 * u, 0, 8 * u },
		RightUpperLeg = { 26 * nogi, 0, 0 }, LeftUpperLeg = { 12 * nogi, 0, 0 }, RightLowerLeg = { -20 * nogi, 0, 0 }, LeftLowerLeg = { -12 * nogi, 0, 0 },
		Tail = { 20 * u, 24 * u, 0 } }, 0, g(przedz(d, 0.34, 0.5)), 1, (0.3 + 0.14 * sin(d * 7)) * g(przedz(d, 0.72, 0.84)), 0
end
-- wiecznie głodny: ryba spada prosto do buzi, chrup, chrup, oblizuje się
function GAGI.glodny(s, d)
	local pat = g(przedz(d, 0.1, 0.3)) * (1 - g(przedz(d, 0.66, 0.72)))
	local gl = H.fk(s.k, "Head") :: CFrame
	local pysk = gl * CF(0, -0.3, -0.95)
	local u = przedz(d, 0.3, 0.64)
	local zj = przedz(d, 0.62, 0.74)
	if s.ryba then
		s.ryba(if d < 0.3 or d > 0.74 then nil else CF(pysk.Position + V(0, 4.6 * (1 - wej(u)), 0.15 * (1 - zj))) * ANG(0, 0, rad(90 + 14 * sin(d * 30) * (1 - zj))), 1 - 0.75 * zj)
	end
	local zuje = g(przedz(d, 0.74, 0.78)) * (1 - g(przedz(d, 1.06, 1.1)))
	local liz = imp(d, 1.08, 0.5)
	return { Head = { 20 * pat + 5 * sin(d * 40) * zuje, 0, 5 * zuje * sin(d * 20) }, UpperTorso = { 3 * pat, 0, 0 }, RightUpperArm = { 0, 0, 34 * pat + 12 * zuje }, LeftUpperArm = { 0, 0, -34 * pat - 12 * zuje },
		Tail = { 22 * (1 - pat), 34 * sin(d * 18) * (1 - pat), 0 } }, 0.16 * imp(d, 0.64, 0.2), math.max(0.85 * zuje, 0), 1.1 + 0.3 * pat,
		if d < 0.74 then pat else 0.3 * math.max(0, sin(d * 40)) * zuje, 0.9 * liz
end

-- ryba z kilku brył: tułów, ogon, oko; nil = schowana
local function ryba(): (CFrame?, number?) -> ()
	local cz = {
		{ b = H.blok(A.scena(), "Ryba", V(1, 1, 1), Z.SCHOWEK, "5FA8E6", Enum.Material.SmoothPlastic), r = V(1.05, 0.5, 0.34), c = CF(), m = Enum.MeshType.Sphere },
		{ b = H.blok(A.scena(), "Ryba", V(1, 1, 1), Z.SCHOWEK, "3F83C4", Enum.Material.SmoothPlastic), r = V(0.34, 0.34, 0.1), c = CF(0.56, 0, 0) * ANG(0, 0, rad(45)), m = Enum.MeshType.Brick },
		{ b = H.blok(A.scena(), "Ryba", V(1, 1, 1), Z.SCHOWEK, "FFFFFF", Enum.Material.SmoothPlastic), r = V(0.14, 0.14, 0.08), c = CF(-0.3, 0.08, 0.16), m = Enum.MeshType.Sphere },
		{ b = H.blok(A.scena(), "Ryba", V(1, 1, 1), Z.SCHOWEK, "1B1B22", Enum.Material.SmoothPlastic), r = V(0.07, 0.07, 0.06), c = CF(-0.31, 0.08, 0.19), m = Enum.MeshType.Sphere },
	}
	for _, q in cz do
		q.b.CastShadow = false
		local m = Instance.new("SpecialMesh")
		m.MeshType, m.Parent = q.m, q.b
	end
	return function(cf: CFrame?, skala: number?)
		local sk = skala or 1
		for _, q in cz do
			if cf then
				q.b.Size = q.r * sk
				q.b.CFrame = cf * CF(q.c.Position * sk) * q.c.Rotation
			else
				q.b.CFrame = Z.SCHOWEK
			end
		end
	end
end

-- kot leży na plecach: obrót wokół pięt (u 0..1)
-- to samo na bok (w stronę już zamienionych kotów), twarz zostaje do widza
local function naBoku(k: any, u: number)
	if u > 0.001 then
		k.korzen.CFrame = k.baza * CF(-1.35 * u, -k.wys + 0.9 * u, 0) * ANG(0, 0, rad(-86 * u)) * CF(0, k.wys, 0)
	end
end
local function polozony(k: any, u: number)
	if u > 0.001 then
		k.korzen.CFrame = k.baza * CF(0, -k.wys + 0.8 * u, 0.5) * ANG(rad(80 * u), 0, 0) * CF(0, k.wys, -0.5)
	end
end

-- jedna osoba w rzędzie: gracz, kot, obłok, podpis
local function osoba(id: string, i: number, poz: Vector3): any
	local q = U.p
	local vp = H.grunt(poz)
	local s: any = { id = id, vp = vp, L = U.lad[i], i = i }
	s.aw = Z.awatar(id, vp, vp + q.przod)
	s.aw:poza({})
	local gl = s.aw:czesc("Head") :: BasePart
	s.szczyt = (H.fk(s.aw, "Head") :: CFrame).Position.Y + gl.Size.Y / 2
	if U.poprawka and i == 1 then
		-- poprawka: przed obłokiem stoi kot z poprzedniego filmu, a nie awatar
		Z.schowaj(s.aw)
		s.szczyt = vp.Y + 2.62
		s.przed = Z.kot(id, vp, vp + q.przod, true)
		s.oczyP, s.buziaP = H.oczyKota(s.przed), Z.buzia(s.przed)
	end
	s.kb = Z.kot(id, vp, vp + q.przod)
	s.oczy, s.buzia = H.oczyKota(s.kb), Z.buzia(s.kb)
	s.obl = Z.oblok(vp + V(0, 0.4, 0.45), s.szczyt - vp.Y - 0.5, 1.14, 30 + i, 28)
	s.gw = H.gwiazdka(1.0, "FFE08A")
	s.st = { k = s.kb, w = Z.wlosy(s.kb), obrot = 0, lezy = 0 } :: any
	local gag = Z.postac(id).gag
	if gag == "glodny" then
		s.st.ryba = ryba()
	elseif gag == "drzemka" then
		local z = H.zetki(s.kb:czesc("Head"), 0.9, V(0.5, 0, 0.4), 1.5)
		local litery = table.move(H.tabliczki, #H.tabliczki - 2, #H.tabliczki, 1, {})
		s.st.zetki = function(czas: number)
			if czas > 0 then
				z(czas)
			end
			for _, l in litery do -- obrys litery ma własną przezroczystość: bez tego widać puste „Z” przed zaśnięciem
				local ob = l.lab:FindFirstChildOfClass("UIStroke")
				if ob then
					ob.Transparency = l.lab.TextTransparency
				end
			end
		end
		s.st.zetki(0)
	end
	s.st.przes = function(cf: CFrame, ktora: any)
		for j, x in s.st.w do
			if not ktora or ktora(x, j) then
				x.w.C0 = cf * x.c0
			end
		end
	end
	local kotw = H.blok(A.scena(), "Blysk", V(0.1, 0.1, 0.1), CF(vp + V(0, q.podpisY, q.podpisZ)), "FFFFFF")
	kotw.Transparency = 1
	s.lab = H.tabliczka(kotw, nick(id), Color3.new(1, 1, 1), 0, q.podpis)
	return s
end

local function klatkaOsoby(s: any, t: number)
	local q = U.p
	local d = t - s.L
	if d < 0.05 and s.przed then
		-- smutny kot w złej koszulce: patrzy na pierś, na widza, na końcu w górę na spadającego kota
		local naPiers = g(przedz(t, 0.05, 0.3)) * (1 - g(przedz(t, 0.78, 0.98)))
		local gora = g(przedz(d, -0.42, -0.12))
		local ug = wyj(przedz(d, -0.02, 0.05))
		local sm = 1 - gora
		s.przed:ustaw(s.vp, s.vp + q.przod, 0)
		s.przed:poza(A.dodaj(H.zycieKota(t, 0.2), H.ugiecie(22 * ug), {
			Head = { -15 * naPiers - 3 * sm + 24 * gora - 12 * ug, 3.5 * sin(t * 9) * naPiers, -7 * sm * (1 - naPiers) },
			LeftEar = { 0, 0, 34 * sm }, RightEar = { 0, 0, -34 * sm }, Tail = { -14 * sm, 0, 0 },
			RightUpperArm = { 0, 0, 20 * naPiers + 30 * gora }, LeftUpperArm = { 0, 0, -20 * naPiers - 30 * gora },
		}))
		s.oczyP(H.mruganie(t, { 0.9, 1.22 }), 1.16 + 0.3 * g(przedz(t, 0.96, 1.12)))
		s.buziaP(0.16 * sm + 0.7 * gora)
		Z.schowaj(s.kb)
		s.lab.TextColor3 = Color3.new(1, 1, 1)
	elseif d < 0.05 then
		-- czeka w kolejce: patrzy na skaczącego kota, przed samym lądowaniem w górę, macha albo podskakuje
		local pat = g(przedz(d, -2.2, -1.7))
		local gora = g(przedz(d, -0.6, -0.25))
		local ug = wyj(przedz(d, -0.02, 0.05))
		local mach = (1 - gora) * (if s.i % 3 == 0 and not Z.postac(s.id).spokojny then 1 else 0)
		local rad1 = (1 - gora) * (if s.i % 3 == 2 then math.abs(sin(t * 7 + s.i)) else 0)
		s.aw:ustaw(s.vp, s.vp + q.przod, 0)
		s.aw:poza(A.dodaj(H.ugiecie(5 * rad1 + 20 * ug), {
			Head = { 26 * gora - 10 * ug, -30 * pat * (1 - 0.7 * gora), 4 * sin(t * 2.4 + s.i) },
			UpperTorso = { sin(t * 2.6 + s.i) * 1.5, -6 * pat, 0 },
			-- macha ręką dalszą od nadlatującego kota
			LeftUpperArm = { 0, 0, -3 - 134 * mach - 16 * sin(t * 13) * mach - 12 * rad1 }, RightUpperArm = { 0, 0, 3 + 12 * rad1 },
		}))
		Z.schowaj(s.kb)
		s.lab.TextColor3 = Color3.new(1, 1, 1)
	else
		Z.schowaj(s.przed or s.aw)
		s.lab.TextColor3 = ZOLTY
		local st = s.st
		st.obrot, st.lezy, st.bokiem, st.naprzod = 0, 0, 0, 0
		local p = Z.postac(s.id)
		local pz, h, zam, sk, o, j = (GAGI[p.gag or "kiwa"] or GAGI.kiwa)(st, d)
		local h0, pp = K.podskok(d, 0.05, 0.42)
		local kat = rad(st.obrot)
		local pr = CFrame.Angles(0, kat, 0) * q.przod
		s.kb.podpora = st.lezy <= 0.001 and math.abs(st.bokiem) <= 0.001 and h0 + h <= 0.001
		local pn = s.vp + q.przod * st.naprzod
		s.kb:ustaw(pn, pn + pr, h0 + h)
		s.kb:poza(A.dodaj(H.zycieKota(t + s.i * 0.7, 1 - st.lezy), pp, pz))
		polozony(s.kb, st.lezy)
		naBoku(s.kb, st.bokiem)
		s.oczy(zam, sk)
		s.buzia(o, j)
	end
	s.obl(d + 0.13)
	s.gw((d + 0.02) / 0.4, V(s.vp.X, s.szczyt + 0.4, s.vp.Z + 1.2))
	-- podpis pojawia się, gdy przychodzi kolej, i drga przy zamianie
	local wid = back(clamp((d + (if s.przed then s.L + 0.2 else math.min(2.4, s.L - 0.75))) / 0.16, 0, 1), 1)
	s.lab.TextTransparency = 1 - clamp(wid, 0, 1)
	local ob = s.lab:FindFirstChildOfClass("UIStroke")
	if ob then
		ob.Transparency = 1 - clamp(wid, 0, 1)
	end
	s.lab.Rotation = -90 + 5 * sin(d * 30) * imp(d, 0.02, 0.5)
end

-- ===== 1–2 · po głowach =====
local LOT: any = { UpperTorso = { -6, 0, 0 }, Head = { 8, 0, 0 }, RightUpperArm = { -14, 0, 74 }, LeftUpperArm = { -14, 0, -74 },
	RightUpperLeg = { 48, 0, 6 }, LeftUpperLeg = { 12, 0, -6 }, RightLowerLeg = { -66, 0, 0 }, LeftLowerLeg = { -44, 0, 0 }, Tail = { 34, 0, 0 } }
local SPADA: any = { UpperTorso = { 4, 0, 0 }, Head = { -12, 0, 0 }, RightUpperArm = { 0, 0, 96 }, LeftUpperArm = { 0, 0, -96 },
	RightUpperLeg = { 12, 0, 4 }, LeftUpperLeg = { 12, 0, -4 }, RightLowerLeg = { -14, 0, 0 }, LeftLowerLeg = { -14, 0, 0 }, Tail = { 46, 0, 0 },
	LeftEar = { 0, 0, -10 }, RightEar = { 0, 0, 10 } }

local function poGlowach(od: number, czas: number): any
	local q = U.p
	local W = P.walka
	local ids = osoby()
	local n = #ids
	local L = U.lad
	local function x(i: number): number
		return q.x0 + (i - 1) * q.odst - (if U.poprawka and i == 1 then 1.1 else 0) -- poprawiany kot stoi sam, z boku
	end
	local lista = {}
	for i = 1, n do
		-- tylko ci, których widać w tej części (z zapasem na pierwszy szeroki kadr)
		if L[i] > od - 1.6 then
			table.insert(lista, osoba(ids[i], i, W + V(x(i), 0, q.z)))
		end
	end
	local szczyt: { [number]: Vector3 } = {}
	for i = 1, n do
		local s
		for _, o in lista do
			if o.i == i then
				s = o
			end
		end
		local gr = H.grunt(W + V(x(i), 0, q.z))
		szczyt[i] = if s then V(gr.X, s.szczyt + (Z.postac(ids[i]).wys or 0.2), gr.Z) else V(gr.X, gr.Y + 5, gr.Z)
	end
	odslon(x(1) - 9, x(n) + 7)
	local start = H.grunt(W + V(x(1) - 0.7, 0, q.z + 3.9))
	local meta = H.grunt(W + V(x(n) + 3.1, 0, q.z + 0.9))
	local cr = malyKot(start, start + V(1, 0, 0.8), q.skala)
	local oczyC, buziaC = H.oczyKota(cr), Z.buzia(cr)
	-- kolejne odbicia: {czas, punkt}
	-- przy poprawce spada z góry zza kadru, żeby na początku widać było samego smutnego kota
	local odb = { if U.poprawka then { t = L[1] - 0.72, p = szczyt[1] + V(-1.6, 7.5, 1.2) } else { t = L[1] - 0.6, p = start } }
	for i = 1, n do
		table.insert(odb, { t = L[i], p = szczyt[i] })
	end
	table.insert(odb, { t = L[n] + 0.72, p = meta })

	local kam = {}
	local function klucz(t: number, xk: number, dx: number?, dal: number?, oko: number?, celX: number?, celY: number?)
		table.insert(kam, { t = t - od, poz = W + V(xk + (dx or 0), oko or q.oko, q.z + (dal or q.dal)), cel = W + V(celX or xk, celY or q.cel, q.z), fov = q.fov })
	end
	if U.poprawka then
		klucz(0, x(1), 0.55, 6.9, 3.4, x(1), 2.36) -- z bliska na smutnego kota, powolny najazd
		klucz(1.4, x(1), 0.3, 6.5, 3.2, x(1), 2.3)
		klucz(L[1] - 0.05, x(1), 0.25, 8.8, 3.8, x(1), 2.6) -- odjazd, żeby zmieścił się lądujący kot
		klucz(L[1] + 0.5, x(1), 0.2, 7.2, 3.2, x(1), 2.15) -- i znów blisko na nową bluzę
		klucz(L[1] + 0.95, x(1), 0.3, 7.1, 3.2, x(1) + 0.1, 2.15)
	else
	klucz(0, x(1) - 6.6, 0, 5.4, 5.5, x(1) + 6.2, 0.95) -- najpierw wzdłuż kolejki: widać, ilu ich czeka, a kot jest nad opisem TikToka
	klucz(0.4, x(1) - 6.0, 0, 6.8, 5.4, x(1) + 3.2, 1.7) -- skręt równy, ok. 35 stopni na sekundę: szybszy przejazd na tle jasnych drzew miga
	klucz(0.95, x(1) - 3.7, 0, 9.6, 5.1, x(1) + 2.8, 3.4)
	klucz(L[1], x(1) - 2.0, 0, 12, nil, x(1) + 1.1)
	end
	for i = 1, n do
		if i > 1 then
			klucz(L[i], x(i) + 0.15)
		end
		local T = (L[i + 1] or U.koniec) - L[i]
		if i < n and not (U.poprawka and i == 1) then
			klucz(L[i] + 0.55 * T, x(i) + 0.75)
		end
	end
	if Z.postac(ids[n]).gag == "drzemka" then
		klucz(L[n] + 0.7, x(n) + 0.85, 0, q.dal + 0.2) -- śpiący kot leży w poprzek kadru, więc szerzej i mniej w prawo
		klucz(U.koniec, x(n) + 0.95, 0, q.dal + 0.1)
	else
		klucz(L[n] + 0.7, x(n) + 1.3)
		klucz(U.koniec, x(n) + 1.45, 0, q.dal - 0.6)
	end

	return {
		czas = czas,
		gladko = true,
		kamera = kam,
		klatka = function(tl: number)
			local t = tl + od
			for _, s in lista do
				klatkaOsoby(s, t)
			end
			-- Crycket: odcinek lotu, w którym jest
			local a, b = nil, nil
			for i = 1, #odb - 1 do
				if t >= odb[i].t and t < odb[i + 1].t then
					a, b = odb[i], odb[i + 1]
				end
			end
			local pz: any
			local zam, o = H.mruganie(t, { 0.42, 2.2, 4.0, 6.4, 8.6, 11.0, 13.8 }), 0
			cr.podpora = false
			if a and b then
				local i = table.find(odb, a) :: number
				local T = b.t - a.t
				local u = (t - a.t) / T
				local luk = if U.poprawka and i == 1 then 0 else q.luk + (if i == 1 or i == #odb - 1 then 0.5 elseif i % 4 == 0 then 1.35 else 0) -- salto wyżej, żeby głowa nie zahaczyła o uszy
				local p = a.p:Lerp(b.p, u)
				local h = luk * 4 * u * (1 - u)
				local ku = V(0.94, 0, 0.35):Lerp(V(0.8, 0, 0.62), if i == 1 then g(u) else 1):Lerp(V(-0.1, 0, 1), if i == #odb - 1 then g(u) else 0)
				cr:ustaw(V(p.X, 0, p.Z), V(p.X, 0, p.Z) + ku, p.Y + h)
				pz = m(K.PRZYSIAD, LOT, g(przedz(u, 0, 0.26)))
				pz = m(pz, SPADA, g(przedz(u, 0.45, 0.8)))
				pz = m(pz, K.PRZYSIAD, g(przedz(u, 0.93, 1)))
				-- co czwarty skok salto
				if i > 1 and i < #odb - 1 and i % 4 == 0 then
					cr:przesun(ANG(rad(-360) * g(przedz(u, 0.1, 0.86)), 0, 0))
				end
				o = 0.5 * g(przedz(u, 0.15, 0.3)) * (1 - g(przedz(u, 0.75, 0.9)))
				pz = A.dodaj(pz, { Head = { 0, -22 * sin(math.pi * u), 0 } })
			elseif t < odb[1].t and U.poprawka then
				pz = LOT -- czeka wysoko nad kadrem
				cr:ustaw(odb[1].p, odb[1].p + V(0.94, 0, 0.35), 0)
				cr.korzen.CFrame = Z.SCHOWEK
			elseif t < odb[1].t then
				-- przed startem: macha do widza, odwraca się podskokiem do kolejki, przysiad i skok
				cr.podpora = true
				local ob = g(przedz(t, 0.34, 0.6))
				local na = 1 - ob
				local kat = math.atan2(1.4, -5.9) * na + math.atan2(0.35, 0.94) * ob -- przez przód, ku kamerze
				cr:ustaw(start, start + V(cos(kat), 0, sin(kat)), 0.3 * sin(math.pi * przedz(t, 0.34, 0.6)))
				pz = m(K.STOI, K.PRZYSIAD, g(przedz(t, odb[1].t - 0.34, odb[1].t - 0.06)))
				pz = A.dodaj(pz, H.zycieKota(t), { Head = { 12 * na, 0, 7 * na }, LeftUpperArm = { 0, 0, (-112 - 20 * sin(t * 24)) * na } })
			else
				-- wylądował za ostatnim: ugięcie, dumny do widza
				cr.podpora = true
				local te = t - odb[#odb].t
				cr:ustaw(meta, meta + V(-0.1, 0, 1), 0)
				pz = m(K.PRZYSIAD, K.STOI, g(przedz(te, 0.02, 0.26)))
				pz = A.dodaj(pz, H.zycieKota(t, 1.2), { Head = { 0, 0, 8 * g(przedz(te, 0.1, 0.3)) } })
			end
			cr:poza(pz)
			if U.poprawka and t < odb[1].t then
				Z.schowaj(cr)
			end
			oczyC(zam, 1.08)
			buziaC(o)
		end,
		wstrzasy = (function()
			local w = {}
			for i = 1, n do
				table.insert(w, { L[i] - od, 0.07, 0.2 })
			end
			table.insert(w, { L[n] + 0.72 - od, 0.05, 0.14 })
			return w
		end)(),
	}
end
zrob[1] = function()
	return poGlowach(0, U.czasy[1])
end
zrob[2] = function()
	return poGlowach(U.podzial, U.czasy[2])
end

-- ===== schody ze śpiącymi kotami (ponad 60 osób) =====
U.s = { kolumn = 7, odst = 2.76, stopien = 1.9, glab = 2.15, podpis = 2.6, z = -3.2, ja = 1.95, kolega = -0.95, przod = 3.6 }
-- zamknięte powieki: kreska w miejscu oka, na ciemnym futrze jasna; zwraca przełącznik (true = śpi)
local function powieki(k: any): (boolean) -> ()
	local gl = k:czesc("Head") :: BasePart
	local c = gl.Color
	local kolor = if c.R * 0.3 + c.G * 0.59 + c.B * 0.11 < 0.36 then "E9E4F0" else "2B1B14"
	local kreski, oczy = {}, {}
	for _, d in k.model:GetDescendants() do
		if d:IsA("BasePart") and (string.sub(d.Name, 1, 3) == "Oko" or string.sub(d.Name, 1, 5) == "Blysk" or string.sub(d.Name, 1, 7) == "Zrenica"
			or string.sub(d.Name, 1, 8) == "Teczowka") then
			table.insert(oczy, { d = d, t = d.Transparency })
			if string.sub(d.Name, 1, 9) == "Oko obrys" then
				-- bryła oka jest obrócona, więc kreskę mierzę w układzie głowy
				local w0 = gl.CFrame:ToObjectSpace(d.CFrame)
				local function os(x: number, y: number, z: number): number
					return math.abs(x) * d.Size.X + math.abs(y) * d.Size.Y + math.abs(z) * d.Size.Z
				end
				local szer = os(w0.XVector.X, w0.YVector.X, w0.ZVector.X)
				local gl2 = os(w0.XVector.Z, w0.YVector.Z, w0.ZVector.Z)
				local b = H.blok(k.model, "Powieka", V(szer * 1.05, 0.09, gl2 + 0.03), gl.CFrame * CF(w0.Position - V(0, 0.06, 0)), kolor, Enum.Material.SmoothPlastic)
				b.Anchored, b.Massless, b.CastShadow = false, true, false
				local w = Instance.new("Weld")
				w.Part0, w.Part1, w.C0 = gl, b, gl.CFrame:ToObjectSpace(b.CFrame)
				w.Parent = b
				table.insert(kreski, b)
			end
		end
	end
	return function(spi: boolean)
		for _, o in oczy do
			o.d.Transparency = if spi then 1 else o.t
		end
		for _, b in kreski do
			b.Transparency = if spi then 0 else 1
		end
	end
end
-- karton osoby z kolejki: wystaje czubek głowy i uszy w kolorze jej futra, nick jest na przodzie pudła. Kota z bliska widać dopiero
-- po skoku Crycketa (Karol 2.01: „nikt z tych osób nie zobaczy swojego kota z bliska jak na niego skoczę”)
local function karton(id: string, poz: Vector3): any
	local kol = Z.postac(id).kolory
	local m = H.model("Karton")
	local o: any = { cz = {}, baza = CF(poz) }
	local function b(nazwa: string, roz: Vector3, cf: CFrame, kolor: string): Part
		local p = H.blok(m, nazwa, roz, o.baza * cf, kolor, Enum.Material.SmoothPlastic)
		table.insert(o.cz, { p = p, cf = cf })
		return p
	end
	local pudlo = b("Pudlo", V(1.75, 1.25, 1.5), CF(0, 0.625, 0), "C99A5F")
	b("Wnetrze", V(1.58, 0.04, 1.33), CF(0, 1.255, 0), "6B4A2A")
	b("Klapa", V(0.5, 0.06, 1.46), CF(-0.87, 1.27, 0) * ANG(0, 0, rad(-32)) * CF(-0.24, 0, 0), "DDB47C")
	b("Klapa", V(0.5, 0.06, 1.46), CF(0.87, 1.27, 0) * ANG(0, 0, rad(32)) * CF(0.24, 0, 0), "DDB47C")
	b("Klapa", V(1.7, 0.06, 0.5), CF(0, 1.27, -0.75) * ANG(rad(52), 0, 0) * CF(0, 0, -0.24), "D2A76E")
	b("Tasma", V(0.34, 1.27, 1.52), CF(0, 0.625, 0), "F1DDB0")
	b("Glowa", V(1.2, 0.8, 0.9), CF(0, 1.45, 0.04), kol.futro)
	for _, s in { -1, 1 } do
		b("Ucho", V(0.44, 0.44, 0.2), CF(s * 0.38, 1.9, 0.02) * ANG(0, 0, rad(45)), kol.futro)
		b("Ucho", V(0.25, 0.25, 0.04), CF(s * 0.38, 1.92, 0.13) * ANG(0, 0, rad(45)), kol.ucho)
	end
	H.tabliczka(pudlo, nick(id), Color3.new(1, 1, 1), 0.33, U.s.podpis)
	-- od czasu do czasu karton się zakołysze: ktoś w środku czeka
	function o.ruch(t0: number)
		local u = (t0 % 3.1) / 0.42
		if u > 1 and not o.ruszony then
			return
		end
		o.ruszony = u <= 1
		local k = if u <= 1 then sin(u * 3 * math.pi) * (1 - u) else 0
		local cf = o.baza * CF(0, 0.1 * math.abs(k), 0) * ANG(0, 0, rad(7 * k))
		for _, c in o.cz do
			c.p.CFrame = cf * c.cf
		end
	end
	return o
end

local function schody(): any
	local q = U.s
	local gr = H.grunt(P.walka + V(0, 0, q.z))
	-- dzisiejsze koty na dole z przodu (dopiero co je było widać), wyżej wszyscy poprzedni i kolejka
	local wszyscy, zrobione = {}, {}
	for _, id in osoby("w") do
		if Z.postac(id).czeka then
			table.insert(wszyscy, 1, id) -- najdłużej czekający stoją najniżej, tuż nad kotami
		else
			table.insert(zrobione, id)
		end
	end
	for _, l in { zrobione, osoby() } do
		table.move(l, 1, #l, #wszyscy + 1, wszyscy)
	end
	local N = #wszyscy
	local rzedow = math.ceil(N / q.kolumn)
	local szer = q.kolumn * q.odst + 0.5
	-- drzewa, płoty i kwiatki w bryle schodów i między nimi a kamerą
	chowaj(gr + V(0, 13, -rzedow * q.glab / 2), V(szer + 5, 30, rzedow * q.glab + 5), 0.25)
	chowaj(gr + V(0, 14, 18), V(szer + 8, 30, 34), 0.9)
	chowaj(gr + V(0, 2, 5), V(14, 5, 8), 0.25)
	chowaj(gr + V(0, 6, -3), V(szer + 11, 13, 15), 0.1) -- latarnie, lampiony i trawa przy samych schodach
	-- kartony stoją o cały stopień wyżej niż koty, żeby żółte nicki ostatniego rzędu kotów ich nie zasłaniały
	local kotow = 0
	for _, id in wszyscy do
		kotow += if Z.postac(id).czeka then 0 else 1
	end
	local rzKotow = math.ceil(kotow / q.kolumn)
	local function podest(rz: number): number
		return rz * q.stopien + (if rz > rzKotow then 1.9 else 0)
	end
	for rz = 1, rzedow do
		local wys = podest(rz)
		local z = -(rz - 1) * q.glab
		-- jasny błękit: brązowe kartony i futra odcinają się od schodów
		H.blok(A.scena(), "Trybuna", V(szer, wys - 0.3, q.glab), CF(gr + V(0, (wys - 0.3) / 2, z)), if rz % 2 == 0 then "7FB6E6" else "6FA6DA", Enum.Material.SmoothPlastic)
		H.blok(A.scena(), "Trybuna", V(szer + 0.3, 0.3, q.glab + 0.14), CF(gr + V(0, wys - 0.15, z + 0.07)), "DDF1FF", Enum.Material.SmoothPlastic)
	end
	local koty, kartony = {}, {}
	for i, id in wszyscy do
		local rz = rzedow - (i - 1) // q.kolumn
		local wRzedzie = if rz == 1 then N - (rzedow - 1) * q.kolumn else q.kolumn
		local k = (i - 1) % q.kolumn + 1
		local poz = V(gr.X + (k - (wRzedzie + 1) / 2) * q.odst, gr.Y + podest(rz), gr.Z - (rz - 1) * q.glab)
		if Z.postac(id).czeka then
			if rz <= rzKotow then
				-- w rzędzie z ostatnimi kotami karton stoi na drugim: inaczej chowa się za czapkami i nick wisi nad pustym miejscem
				H.blok(A.scena(), "Karton dolny", V(1.9, 1.4, 1.62), CF(poz + V(0, 0.7, 0)), "B5854C", Enum.Material.SmoothPlastic)
				H.blok(A.scena(), "Karton dolny", V(0.34, 1.42, 1.64), CF(poz + V(0, 0.7, 0)), "E3CB99", Enum.Material.SmoothPlastic)
				poz += V(0, 1.4, 0)
			end
			table.insert(kartony, karton(id, poz))
			continue
		end
		local kb = Z.kot(id, poz, poz + V(0, 0, 1))
		-- w tłumie bez skrzydeł i rzeczy na plecach: wchodziłyby w sąsiada
		for _, x in kb.model:GetChildren() do
			local w = x.Name == "Dodatek" and x:FindFirstChildOfClass("Weld")
			if w and w.Part0 ~= kb:czesc("Head") then
				x:Destroy()
			end
		end
		powieki(kb)(true)
		local o: any = { k = kb, p = poz, i = i, rz = rz, kol = k, buzia = Z.buzia(kb) }
		H.tabliczka(kb:czesc("Head"), nick(id), ZOLTY, 1.3, q.podpis)
		-- „Z” tylko nad co którymś kotem, żeby nie zasłaniały imion (i nie w dwóch górnych rzędach, bo wlatują na kartony)
		if rz < rzKotow - 1 and (k + rz * 3) % 7 == 0 then
			o.zetki = H.zetki(kb:czesc("Head"), 1.5, V(0.6, 0, 0.3), 1.25)
		end
		kb.podpora = true
		kb:ustaw(poz, poz + V(-0.02 * (poz.X - gr.X), 0, 1), 0)
		table.insert(koty, o)
	end
	-- śpią na stojąco: głowa w dół, wszyscy oddychają razem, każdy trochę inaczej się kiwa
	-- (na zmianę co drugi kot: nagranie jest w zwolnieniu, więc każdy i tak rusza się w każdej klatce filmu)
	local pol = -1
	local function spia(t: number)
		local od = sin(t * 2 * math.pi / 1.7)
		pol += 1
		for i, o in kartony do
			o.ruch(t + (i * 0.83) % 3.1)
		end
		for _, o in koty do
			if pol > 1 and (pol + o.i) % 2 == 0 then
				continue
			end
			local bok = if (o.i * 7) % 3 == 0 then -1 elseif (o.i * 7) % 3 == 1 then 1 else 0.3
			local wl = sin(t * 1.9 + o.i * 1.3)
			o.k:poza({ Head = { -5 + 3.5 * od, 0, 8 * bok + 2 * wl }, UpperTorso = { -2 + 2.2 * od, 0, 1.2 * wl }, LeftEar = { 0, 0, 13 }, RightEar = { 0, 0, -13 },
				RightUpperArm = { 3, 0, 3 + 2 * od }, LeftUpperArm = { 3, 0, -3 - 2 * od }, Tail = { -10, 6 * wl, 0 } })
			o.buzia(0.1 + 0.26 * math.max(0, od))
			if o.zetki then
				o.zetki(t + o.i * 0.37 + 3)
			end
		end
	end
	return { gr = gr, rzedow = rzedow, szer = szer, koty = koty, spia = spia, N = N }
end
-- dwa koty, które nie śpią: rudy („me”) i szary kolega („my friend”)
local function dwaNaNogach(s: any): (any, any)
	local q = U.s
	local pj, pk = H.grunt(s.gr + V(q.ja, 0, q.przod)), H.grunt(s.gr + V(q.kolega, 0, q.przod))
	local ja, kolega = H.kot(pj, pj + V(0, 0, 1), "brak"), Z.kot("szary", pk, pk + V(0, 0, 1))
	local function aktor(k: any, poz: Vector3): any
		return { k = k, p = poz, oczy = H.oczyKota(k), buzia = Z.buzia(k) }
	end
	return aktor(ja, pj), aktor(kolega, pk)
end
U.Tf = 2.95 -- chwila, w której kolega pada (głos kończy „and my friend” w 2.5)

-- 3 · zakończenie: „Only two of us are awake. Me. And my friend.” — kolega zasypia i pada; odjazd na wszystkich
local function koniecPlacu(): any
	local s = schody()
	local ja, kolega = dwaNaNogach(s)
	local gr = s.gr
	local Tf = U.Tf
	local w = Tf - 2.55 -- cała scenka przesuwa się razem z upadkiem
	local zk = H.zetki(kolega.k:czesc("Head"), 1.1, V(0.5, 0, 0.5), 1.7)
	local litery = table.move(H.tabliczki, #H.tabliczki - 2, #H.tabliczki, 1, {})
	local pod1 = H.tabliczka(ja.k:czesc("Head"), "me", Color3.new(1, 1, 1), 1.4, 2.4)
	local pod2 = H.tabliczka(kolega.k:czesc("Head"), "my friend", Color3.new(1, 1, 1), 1.4, 3.2)
	local function przezr(l: TextLabel, w: number)
		l.TextTransparency = w
		local ob = l:FindFirstChildOfClass("UIStroke")
		if ob then
			ob.Transparency = w
		end
	end
	local przodZ = U.s.przod
	local spij, zasnal = powieki(kolega.k), false
	spij(false)
	return {
		czas = U.czasy[3],
		gladko = true,
		kamera = {
			{ t = 0, poz = gr + V(0.5, 4.4, przodZ + 10.4), cel = gr + V(0.3, 3.1, przodZ), fov = 42 },
			{ t = 2.4 + w, poz = gr + V(0.1, 4.2, przodZ + 9.8), cel = gr + V(0, 3.0, przodZ), fov = 42 },
			{ t = 3.5 + w, poz = gr + V(-0.2, 4.6, przodZ + 12.2), cel = gr + V(-0.2, 3.1, przodZ), fov = 42 },
			{ t = 5.3 + w, poz = gr + V(0, 20.6, 32.6), cel = gr + V(0, 12.5, -9), fov = 44 },
			{ t = U.czasy[3], poz = gr + V(0, 20.4, 31.6), cel = gr + V(0, 12.5, -9), fov = 44 },
		},
		klatka = function(t: number)
			s.spia(t)
			-- rudy: macha łapą do widza, patrzy na kolegę, po upadku wytrzeszcza oczy, rozkłada łapy, wskazuje widza
			local mach = g(przedz(t, 1.12, 1.3)) * (1 - g(przedz(t, 1.62, 1.8)))
			local na = g(przedz(t, 1.7, 1.95)) * (1 - g(przedz(t, 3.0 + w, 3.25 + w)))
			local rozk = g(przedz(t, 3.0 + w, 3.25 + w)) * (1 - g(przedz(t, 3.95 + w, 4.2 + w)))
			local wsk = g(przedz(t, 4.2 + w, 4.5 + w))
			local skok = imp(t, Tf + 0.1, 0.3)
			ja.k.podpora = skok < 0.01
			ja.k:ustaw(ja.p, ja.p + V(0, 0, 1), 0.35 * skok)
			ja.k:poza(A.dodaj(H.zycieKota(t, 1.1), {
				Head = { 4 * mach - 9 * na, -42 * na, 7 * mach - 9 * rozk }, UpperTorso = { 0, -12 * na, 0 },
				RightUpperArm = { 84 * wsk + 5 * sin(t * 9) * wsk, 0, 130 * mach + 16 * sin(t * 24) * mach + 58 * rozk },
				LeftUpperArm = { 0, 0, -58 * rozk }, RightLowerArm = { 30 * rozk, 0, 0 }, LeftLowerArm = { 30 * rozk, 0, 0 },
			}))
			ja.oczy(H.mruganie(t, { 0.5, 1.8, 4.1, 5.9, 7.4 }), 1.06 + 0.34 * g(przedz(t, Tf, Tf + 0.12)) * (1 - g(przedz(t, 3.5 + w, 3.9 + w))))
			ja.buzia(0.5 * math.max(mach, skok) + 0.18 * rozk)
			-- kolega: dumny, potem oczy się kleją, kiwnięcie, drugie kiwnięcie i upada na bok
			local senny = g(przedz(t, 1.55 + w, 2.2 + w))
			local kiw = imp(t, 1.72 + w, 0.34) + 1.3 * imp(t, 2.1 + w, 0.36)
			local u = wej(przedz(t, Tf - 0.28, Tf)) - 0.07 * sin(math.pi * przedz(t, Tf, Tf + 0.2)) - 0.02 * sin(math.pi * przedz(t, Tf + 0.2, Tf + 0.32))
			local nogi = g(przedz(t, Tf - 0.1, Tf + 0.3))
			kolega.k.podpora = u < 0.001
			kolega.k:ustaw(kolega.p, kolega.p + V(0, 0, 1), 0)
			kolega.k:poza(A.dodaj(H.zycieKota(t + 0.6, 1 - 0.8 * senny), {
				Head = { -13 * kiw + 5 * (1 - senny), 0, 6 * (1 - senny) }, UpperTorso = { -3 * kiw, 0, 3 * sin(t * 6) * senny * (1 - u) },
				RightUpperArm = { 26 * nogi, 0, 24 * (1 - senny) }, LeftUpperArm = { 22 * nogi, 0, -24 * (1 - senny) },
				RightUpperLeg = { 24 * nogi, 0, 0 }, LeftUpperLeg = { 12 * nogi, 0, 0 }, RightLowerLeg = { -18 * nogi, 0, 0 }, LeftLowerLeg = { -12 * nogi, 0, 0 },
			}))
			naBoku(kolega.k, u)
			kolega.oczy(math.clamp(0.62 * senny + 0.38 * g(przedz(t, 2.05 + w, 2.25 + w)), 0, 1), 1.05)
			kolega.buzia(if t > Tf then 0.24 + 0.16 * sin(t * 3.7) else 0.3 * imp(t, 1.55, 0.5))
			if (t > 2.24 + w) ~= zasnal then
				zasnal = t > 2.24 + w
				spij(zasnal)
			end
			zk(math.max(0, t - Tf))
			for _, l in litery do
				if t < Tf + 0.05 then
					l.lab.TextTransparency = 1
				end
				local ob = l.lab:FindFirstChildOfClass("UIStroke")
				if ob then
					ob.Transparency = l.lab.TextTransparency
				end
			end
			przezr(pod1, 1 - back(clamp((t - 1.2) / 0.14, 0, 1), 1) * (1 - g(przedz(t, 3.5 + w, 3.8 + w))))
			przezr(pod2, 1 - back(clamp((t - 1.74) / 0.14, 0, 1), 1) * (1 - g(przedz(t, Tf - 0.3, Tf - 0.1))))
		end,
		wstrzasy = { { Tf, 0.09, 0.22 } },
	}
end
-- 5 · początek: z bliska twarze i nicki, kamera odjeżdża, aż widać wszystkich
zrob[5] = function()
	local s = schody()
	local ja, kolega = dwaNaNogach(s)
	local gr = s.gr
	return {
		czas = U.czasy[5],
		gladko = true,
		kamera = {
			{ t = 0, poz = gr + V(-0.8, 9.4, 7.2), cel = gr + V(-0.4, 6.3, -4.6), fov = 44 },
			{ t = 0.9, poz = gr + V(-0.7, 9.8, 8.8), cel = gr + V(-0.3, 6.5, -4.6), fov = 44 },
			{ t = 2.7, poz = gr + V(0, 19.9, 28.3), cel = gr + V(0, 11.8, -9), fov = 44 },
			{ t = U.czasy[5], poz = gr + V(0, 20, 29), cel = gr + V(0, 11.8, -9), fov = 44 },
		},
		klatka = function(t: number)
			s.spia(t)
			for i, o in { ja, kolega } do
				o.k.podpora = true
				o.k:ustaw(o.p, o.p + V(0, 0, 1), 0)
				-- rozglądają się: jedyni, którzy nie śpią
				o.k:poza(A.dodaj(H.zycieKota(t + i, 1.2), { Head = { 6, 24 * sin(t * 2.6 + i * 2), 0 } }))
				o.oczy(H.mruganie(t, { 0.8 + 0.4 * i, 2.6 }), 1.12)
				o.buzia(0.1)
			end
		end,
		wstrzasy = {},
	}
end

-- ===== 3 · zdjęcie klasowe: trybuna, wszystkie koty, Crycket z przodu =====
-- rzędy od dołu: 1 kot i Crycket, potem po trzy (ostatni rząd ma to, co zostało)
-- na samej górze z tyłu stoi kot, który na końcu spada z trybuny: ten z mieczem albo z polem `spada`
local function spadaZ(id: string): boolean
	local p = Z.postac(id)
	return p.gag == "miecz" or p.spada == true
end
zrob[3] = function()
	if U.plac then
		return koniecPlacu()
	end
	local q = U.p
	local r = q.trybuna
	local W = P.walka
	local gr = H.grunt(W + V(0, 0, r.z))
	local ids = osoby()
	local n = #ids
	local miejsca = {}
	-- kot z mieczem stoi na samej górze z tyłu: na końcu spada z trybuny na plecy
	local kolej = {}
	for _, id in ids do
		if not spadaZ(id) then
			table.insert(kolej, id)
		end
	end
	for _, id in ids do
		if spadaZ(id) then
			table.insert(kolej, 1, id)
		end
	end
	if U.poprawka then
		-- kot w poprawionej bluzie stoi w pierwszym rzędzie
		table.insert(kolej, table.remove(kolej, table.find(kolej, "d01") :: number) :: string)
	end
	-- na dole jeden kot obok Crycketa albo (gdy trzema nie da się podzielić) dwa po jego bokach
	local dwa = (n - 1) % 3 == 1
	local rzedow = if dwa then (n - 2) // 3 + 1 else math.ceil((n - 1) / 3) + 1
	local nr = 1
	for rz = rzedow, 1, -1 do
		local ile = math.min(3, n - nr + 1)
		if dwa then
			ile = if rz == 1 then 2 else 3
		elseif rz == rzedow then
			ile = n - (rzedow - 2) * 3 - 1 -- górny rząd bierze resztę, żeby na dole był jeden kot i Crycket
		elseif rz == 1 then
			ile = 1
		end
		for k = 1, ile do
			local x = (k - (ile + 1) / 2) * r.odst
			if rz == 1 then
				x = if dwa then (k * 2 - 3) * r.odst * 0.92 else r.odst * 0.62
			end
			local id = kolej[nr]
			if id then
				table.insert(miejsca, { id = id, rz = rz, k = k, p = V(gr.X + x, gr.Y + (rz - 1) * r.stopien, gr.Z - (rz - 1) * r.glab) })
			end
			nr += 1
		end
	end
	-- tłum: siatka kolumn i rzędów dobrana do pionowego kadru, Crycket na samym przodzie pośrodku
	local stopien, glab, szer, kolumn, podpis = r.stopien, r.glab, 3 * r.odst + 0.5, 3, 3.2
	local pierwszy0 = 2 -- rząd, od którego zaczynają się stopnie
	if U.tlum then
		local wszyscy = osoby("w")
		for _, id in kolej do
			table.insert(wszyscy, id)
		end
		for i, id in wszyscy do
			if spadaZ(id) then -- spadający stoi w lewym górnym rogu, z tyłu
				table.insert(wszyscy, 1, table.remove(wszyscy, i) :: string)
			end
		end
		local N = #wszyscy
		kolumn = math.ceil(math.sqrt(N * 0.8))
		rzedow = math.ceil(N / kolumn)
		stopien, glab, podpis = 2.4, 1.9, 2.65
		local odst = 2.76
		szer = kolumn * odst + 0.4
		miejsca = {}
		for i, id in wszyscy do
			local rz = rzedow - (i - 1) // kolumn
			local wRzedzie = if rz == 1 then N - (rzedow - 1) * kolumn else kolumn
			local k = (i - 1) % kolumn + 1
			table.insert(miejsca, { id = id, rz = rz, k = k, p = V(gr.X + (k - (wRzedzie + 1) / 2) * odst, gr.Y + (rz - 1) * stopien, gr.Z - (rz - 1) * glab) })
		end
	end
	chowaj(gr + V(0, 3, -4), V(13, 6.4, 11), 0.25) -- kwiatki pod trybuną
	if U.tlum then
		chowaj(gr + V(0, 7, 12), V(16, 14, 20), 1.2) -- i wszystko między kamerą a trybuną
	end
	for rz = pierwszy0, rzedow do
		local wys = (rz - 1) * stopien
		local sz = szer
		H.blok(A.scena(), "Trybuna", V(sz, wys - 0.3, glab), CF(gr + V(0, (wys - 0.3) / 2, -(rz - 1) * glab)), if rz % 2 == 0 then "C98A50" else "B97A44", Enum.Material.SmoothPlastic)
		H.blok(A.scena(), "Trybuna", V(sz + 0.3, 0.3, glab + 0.14), CF(gr + V(0, wys - 0.15, -(rz - 1) * glab + 0.07)), "F0C489", Enum.Material.SmoothPlastic)
	end
	local koty = {}
	for i, s in miejsca do
		local kb = Z.kot(s.id, s.p, s.p + V(0, 0, 1))
		local o: any = { k = kb, p = s.p, i = i, rz = s.rz, x = s.p.X - gr.X, spada = spadaZ(s.id), oczy = H.oczyKota(kb), buzia = Z.buzia(kb) }
		o.lab = H.tabliczka(kb:czesc("Head"), nick(s.id), ZOLTY, if U.tlum then 1.35 else 1.5, podpis)
		table.insert(koty, o)
	end
	local pc = V(gr.X - (if dwa or U.tlum then 0 else r.odst * 0.62), gr.Y, gr.Z + (if U.tlum then 1.9 else 0.3))
	local Ts = U.czasy[3] - 1.2 -- chwila upadku z trybuny
	local cr = malyKot(pc, pc + V(0.15, 0, 1), q.skala)
	local oczyC, buziaC = H.oczyKota(cr), Z.buzia(cr)
	local srod = V(gr.X, gr.Y, gr.Z)
	return {
		czas = U.czasy[3],
		gladko = true,
		kamera = if U.tlum then {
			{ t = 0, poz = srod + V(-0.5, 9.6, 15.2), cel = srod + V(0, 5.9, -3), fov = 52 },
			{ t = 1.6, poz = srod + V(-0.2, 9.4, 14.7), cel = srod + V(0, 5.9, -3), fov = 52 },
			{ t = 6.0, poz = srod + V(0.3, 9.3, 14.1), cel = srod + V(0, 5.9, -3), fov = 52 },
		} else {
			{ t = 0, poz = srod + V(-0.5, 8.6, 14.6), cel = srod + V(0, 6.4, -2), fov = 42 },
			{ t = 1.2, poz = srod + V(-0.2, 8.2, 13.6), cel = srod + V(0, 6.2, -2), fov = 42 },
			{ t = 4.2, poz = srod + V(0.2, 8.0, 12.9), cel = srod + V(0, 6.1, -2), fov = 42 },
		},
		klatka = function(t: number)
			local takt = 0.6
			for _, o in koty do
				-- fala: skok przechodzi od lewej do prawej na każde uderzenie, potem wszyscy naraz
				local op = if t < 2.4 then (o.x / r.odst + 1) * 0.1 + (o.rz - 1) * 0.05 else 0
				local u = ((t - op) % takt) / takt
				local gra = t - op > 0 and (t < 2.4 or t > 2.4)
				local sila = if t < 2.4 then 0.55 else 0.8
				local h = if gra then sila * math.max(0, 4 * u * 1.6 * (1 - u * 1.6)) else 0
				local lec = clamp(h / sila, 0, 1)
				local spada = if o.spada then wej(przedz(t, Ts, Ts + 0.42)) else 0
				local zerka = if not o.spada and o.rz >= 3 then g(przedz(t, Ts + 0.3, Ts + 0.5)) else 0
				o.k.podpora = h <= 0.001 and spada <= 0.001
				o.k:ustaw(o.p, o.p + V(-0.08 * o.x, 0, 1), h * (1 - spada))
				o.k:poza(A.dodaj(H.zycieKota(t + o.i * 0.37), H.ugiecie(16 * (1 - lec) * (if gra then 1 else 0)), {
					RightUpperArm = { 0, 0, 14 + 62 * lec }, LeftUpperArm = { 0, 0, -14 - 62 * lec },
					Head = { 7 * lec, -30 * zerka * math.sign(o.x + 0.01), 5 * sin(t * 5.2 + o.i) },
				}))
				local zn = if spada > 0.1 then 1 else 0
				o.lab.TextTransparency = zn
				local ob = o.lab:FindFirstChildOfClass("UIStroke")
				if ob then
					ob.Transparency = zn
				end
				if spada > 0 then
					o.k.korzen.CFrame = CF(0, 1.2 * sin(math.pi * math.min(1, spada * 0.8)) - 9 * spada * spada, -3.4 * spada) * o.k.baza * ANG(rad(150 * spada), 0, 0)
				end
				o.oczy(H.mruganie(t, { 0.5 + 0.23 * (o.i % 5), 2.1 + 0.17 * (o.i % 4) }), 1.05 + 0.3 * spada)
				o.buzia(math.max(0.5 * lec, spada))
			end
			local lapa = g(przedz(t, 0.9, 1.15))
			cr.podpora = true
			cr:ustaw(pc, pc + V(0.15, 0, 1), 0)
			cr:poza(A.dodaj(H.zycieKota(t, 1.2), {
				-- wskazuje widza łapą
				RightUpperArm = { 84 * lapa + 5 * sin(t * 10) * lapa, 0, 4 * lapa }, Head = { 4, 0, 7 * sin(t * 5.2) }, UpperTorso = { 0, 10 * lapa, 0 },
			}))
			oczyC(H.mruganie(t, { 0.7, 2.6 }), 1.1)
			buziaC(0.4 * imp(t, 1.0, 0.5))
		end,
		wstrzasy = { { 0.02, 0.05, 0.16 } },
	}
end

-- ===== 4 · to samo zdjęcie na okładkę: kamera wyżej celuje, żeby tytuł nie zasłaniał nicków =====
zrob[4] = function()
	if U.plac then
		-- okładka: wszyscy naraz; siatka profilu obcina kadr do 3:4, więc schody i oba koty mieszczą się w y = 440–1650
		local u = zrob[5]()
		u.czas = U.czasy[4]
		local gr = H.grunt(P.walka + V(0, 0, U.s.z))
		u.kamera = { { t = 0, poz = gr + V(0, 20.4, 31.6), cel = gr + V(0, 12.5, -9), fov = 44 }, { t = U.czasy[4], poz = gr + V(0, 20.4, 31.6), cel = gr + V(0, 12.5, -9), fov = 44 } }
		return u
	end
	local u = zrob[3]()
	u.czas = U.czasy[4]
	for _, k in u.kamera do
		k.cel += V(0, 1.75, 0)
		k.poz += V(0, 0.2, 1.0)
	end
	return u
end

function U.zrob(n: number): any
	A.wyczysc()
	table.clear(H.tabliczki)
	H.warstwaNapisow():ClearAllChildren()
	H.odkryj()
	for _, b in schowane do
		b.LocalTransparencyModifier = 0
	end
	table.clear(schowane)
	UF.swiatlo("seria_las")
	Z.glebia(if U.plac and n >= 3 then { 30, 40, 0.25 } elseif U.tlum and n >= 3 then { 17, 13, 0.4 } else GLEBIA[n] or GLEBIA[3])
	local u = zrob[n]()
	u.numer = n
	Z.zgasLampki()
	local k = u.klatka
	u.klatka = function(t: number)
		k(t)
		H.ustawTabliczki()
		if U.plac and n >= 3 then
			-- prawie sto nicków: obrys i wielkość skokami, inaczej czcionka co klatkę rysuje się od nowa i wypadają litery
			for _, tb in H.tabliczki do
				local ob = tb.lab:FindFirstChildOfClass("UIStroke")
				if ob then
					ob.Thickness = math.max(1.5, math.round(ob.Thickness))
				end
				local px = tb.lab.Size.X.Offset
				if px > 1 then
					px = math.round(1.05 ^ math.round(math.log(px, 1.05)))
					tb.lab.Size = UDim2.fromOffset(px, px * (tb.aspekt or 0.38))
				end
			end
		end
	end
	return u
end

function U.graj(n: number, skala: number?, przed: number?)
	Film.stop()
	Film.przesuniecie = 0
	local u = U.zrob(n)
	Film.graj(u, skala, przed)
	return u.czas
end

function U.stopklatka(n: number, t: number)
	Film.stop()
	local u = U.zrob(n)
	Film.przesuniecie = t
	Film.graj(u, 1e-6, 0)
	return u
end

return U
