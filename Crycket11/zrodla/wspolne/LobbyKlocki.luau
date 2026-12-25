--!optimize 2
-- PLAC Z KLOCKÓW: ten sam plac co Lobby.luau (miejsca i kolizje z LobbyDane), tylko zbudowany z zabawkowych klocków i zielony jak łąka obok.
-- To strefa na próbę: gracz ma zobaczyć styl, zanim zmieni się reszta gry. Klocki robi Klocki.luau, placami przełącza Plac.luau.
--   Te same funkcje co w Lobby: nowe(rodzic), s:ustaw(t, dt, { gracz }), s:mojaZagroda(nr), s:pokaz(tak), s:tabliczka(nr, tekst), s:usun(), BARWY_ZAGROD
local Stary = require(script.Parent:WaitForChild("Lobby")) -- sprzedawcy zostają ci sami i chodzą tym samym kodem
local D = require(script.Parent.LobbyDane)
local Swiat = require(script.Parent.Swiat)
local Kl = require(script.Parent:WaitForChild("Klocki"))
local Strefy = script.Parent:WaitForChild("Strefy")
local B = require(Strefy:WaitForChild("Bryly"))
local K = require(Strefy:WaitForChild("Korytarz"))
local O = require(Strefy:WaitForChild("Ozdoby")) -- stąd tylko piłka: w zestawach klocków piłka też jest jedną gładką kulą
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi, abs, max, min, floor, sqrt = math.sin, math.cos, math.pi, math.abs, math.max, math.min, math.floor, math.sqrt
local TAU, P, W, los = 2 * pi, Kl.P, Kl.W, Kl.los
local NEON, GLAD = B.NEON, B.GLAD
-- łąka obok ma dokładnie te zielenie (Strefy/trawa.luau)
local ZIEMIA, JASNA, BRZEG = RGB(112, 200, 84), RGB(136, 218, 98), RGB(150, 226, 104)
local CIEMNA2 = RGB(98, 188, 78) -- drugi pas boiska: wypustki same robią cień, więc różnica musi być większa niż na łące
local BIEL, KREM, ATRAMENT, ZLOTO = RGB(255, 252, 244), RGB(250, 230, 196), RGB(62, 40, 120), RGB(255, 190, 58)
local CZERW, BLEKIT, FIOLET, ROZ = RGB(238, 66, 58), RGB(48, 132, 240), RGB(138, 92, 232), RGB(255, 122, 176)
local PIASEK, PIASEK2, DREWNO, SZARY, GRAFIT = RGB(246, 212, 150), RGB(236, 196, 130), RGB(164, 102, 60), RGB(196, 192, 200), RGB(66, 62, 82)
local LISC, LISC2, LISC3 = RGB(62, 160, 66), RGB(84, 180, 72), RGB(122, 206, 84)
local KWIATY = { BIEL, RGB(255, 128, 150), RGB(255, 206, 76), RGB(150, 160, 255) }
local WESOLE = { CZERW, BLEKIT, ZLOTO, RGB(70, 190, 90), FIOLET, RGB(255, 140, 50) }
local M = {}
M.__index = M
M.BARWY_ZAGROD = Stary.BARWY_ZAGROD
-- co klatkę, tabliczki, krąg ulepszania i sprzątanie: dokładnie ten sam kod co na starym placu
for _, n in { "ustaw", "pokaz", "tabliczka", "mojaZagroda", "usun", "_sprzedawcy", "_kot", "_ruchy" } do M[n] = Stary[n] end

local WEJSCIE = D.Z[1] + D.OD -- tu zaczyna się łąka
local PLYTA0 = floor(WEJSCIE / P) + 2 -- pierwszy rząd płyty z wypustkami; przed nim zostaje pasek gładkiej trawy z łąki

---------------------------------------------------------------- ziemia
local BO = { i0 = -23, i1 = 22, q0 = -7, q1 = 14 } -- boisko do treningu w polach siatki
local cienie = {} -- { cf, pół x, pół z, rozmycie, siła }: wypalone w barwach płyty
local function cien(x, z)
	local j = 1
	for _, c in cienie do
		local p = c[1]:PointToObjectSpace(V3(x, 0, z))
		local a, b = max(0, abs(p.X) - c[2]), max(0, abs(p.Z) - c[3])
		local d = sqrt(a * a + b * b) / c[4]
		if d < 1 then j *= 1 - c[5] * (1 - d * d * (3 - 2 * d)) end
	end
	return j
end
local function ziemia(i, q) -- → barwa, rodzaj pola (Klocki.plyta)
	local x, z = (i + 0.5) * P, (q + 0.5) * P
	-- pod zagrodami leży ich własna podłoga
	for _, g in D.ZAGRODY do
		local p = g.cf:PointToObjectSpace(V3(x, 0, z))
		if abs(p.X) < g.szer / 2 and abs(p.Z) < g.gl / 2 then return nil end
	end
	if i >= BO.i0 and i <= BO.i1 and q >= BO.q0 and q <= BO.q1 then
		if i == BO.i0 or i == BO.i1 or q == BO.q0 or q == BO.q1 then return BIEL, "g" end
		local w = q + 0.5 - D.START.Z / P
		local r = sqrt((i + 0.5) ^ 2 + w * w)
		if r < 3 then return RGB(78, 178, 78), "g" elseif r < 4 then return BIEL, "g" end
		local m = sqrt((abs(i + 0.5) - 13) ^ 2 + w * w) -- małe koła: tu ćwiczą goście
		if m > 1.6 and m < 2.6 then return BIEL, "g" end
		return if floor((q - BO.q0 - 1) / 4) % 2 == 0 then JASNA else CIEMNA2
	end
	-- aleja na łąkę, ulica przed sklepami, place przed ladami i pod pomnikiem
	local function piasek() return if (floor(i / 2) + floor(q / 2)) % 2 == 0 then PIASEK else PIASEK2, "g" end
	if abs(x) < 14 and q < BO.q0 then return piasek() end
	local naPlacu = z > -23 and z < -17 and abs(x) < 60
	for _, s in D.SKLEPY do
		local p = s.cf:PointToObjectSpace(V3(x, 0, z))
		if ((V3(x, 0, z) - s.p) * V3(1, 0, 1)).Magnitude < 7.2 or (abs(p.X) < 7 and p.Z < 0 and p.Z > -11) then naPlacu = true end
	end
	if ((V3(x, 0, z) - D.POMNIK.Position) * V3(1, 0, 1)).Magnitude < 10.5 then naPlacu = true end
	if naPlacu then return piasek() end
	-- przed zagrodami chodnik z pojedynczych płyt, od koła ulepszania do bramki
	for _, g in D.ZAGRODY do
		local p = g.cf:PointToObjectSpace(V3(x, 0, z))
		if abs(p.X) < D.WEJSCIE / 2 and p.Z < 0 and p.Z > -g.gl / 2 - 8 then return piasek() end
	end
	-- trawa z płyt o trochę różnych odcieniach
	local rz = floor(q / 4)
	local c = Kl.razy(ZIEMIA, 0.955 + 0.10 * los(floor((i + 4 * (rz % 2)) / 8), rz, 3))
	if los(i, q, 9) > 0.985 and abs(x) > 50 then return KWIATY[1 + floor(los(q, i, 4) * 4)] end
	return c
end

---------------------------------------------------------------- ściany i zieleń
local function mur(z) -- 10 pól, przód w −Z: żywopłot na kamiennym murku, jak na łące
	z:bryla(function(x, y)
		if y < 3 then return if los(floor((x + (if y < 3 then 0 else 1)) / 2), 1, 5) > 0.5 then SZARY else RGB(214, 208, 208) end
		if y < 9 then return if los(floor((x + (if y > 6 then 1 else 0)) / 2), floor(y / 3), 6) > 0.45 then LISC else LISC2 end
		return if y < 9 + ({ 1, 1, 3, 3, 1, 1, 1, 3, 1, 1 })[floor(x) + 6] then LISC3 else nil
	end, -5, 5, 0, 12, 0, 2, { wzdluz = "x" })
	for i, q in { { -8.6, 4.2 }, { -5.2, 6.0 }, { -2.0, 3.6 }, { 1.2, 5.6 }, { 4.6, 3.8 }, { 8.2, 5.9 } } do
		local p = V3(q[1], q[2], 0)
		z:tarcza(KWIATY[i % 4 + 1], p, V3(0, 0, -1), 0.78, 0.22, 8):tarcza(if i % 4 == 2 then BIEL else ZLOTO, p, V3(0, 0, -1), 0.34, 0.42, 8)
	end
end
local function wieza(z) -- narożna baszta, 4 × 4 pola
	z:bryla(function(x, y, w)
		local r = max(abs(x), abs(w))
		if y < 3 then return SZARY end
		if y < 15 then return if r < 2 then (if y > 6 and y < 9 then CZERW else KREM) else nil end
		if y < 16 then return CZERW end
		return if (floor(x) + floor(w)) % 2 == 0 and r > 1 then CZERW else nil
	end, -2, 2, 0, 19, -2, 2)
	z:pret(BIEL, V3(0, 16.2, 0), V3(0.35, 8, 0.35))
	z:pret(ZLOTO, V3(1.7, 18.6, 0), V3(3.2, 2.2, 0.25))
end
local function drzewo(z, w) -- w: 1 zwykłe, 2 jasne z owocami, 3 choinka
	z:bryla(function(x, y, q) return if abs(x) < 1 and abs(q) < 1 then DREWNO else nil end, -1, 1, 0, 6, -1, 1)
	if w == 3 then
		z:bryla(function(x, y, q)
			local r = ({ 3, 3, 2, 3, 2, 2, 1 })[floor((y - 4) / 3) + 1]
			if y > 25 then r = 0 end
			return if max(abs(x), abs(q)) < r and not (r > 1 and abs(x) > r - 1 and abs(q) > r - 1) then (if r % 2 == 1 then RGB(44, 142, 84) else RGB(66, 166, 92)) else nil
		end, -3, 3, 4, 25, -3, 3)
	else
		local a, b = if w == 2 then RGB(130, 206, 78) else LISC2, if w == 2 then RGB(154, 220, 88) else RGB(100, 194, 76)
		z:bryla(function(x, y, q)
			local e = (x / 3.15) ^ 2 + (q / 3.15) ^ 2 + ((y - 11.5) / 7.2) ^ 2
			if e > 1 then return nil end
			local l = los(floor(x), floor(y / 3), floor(q))
			if w == 2 and e > 0.55 and l > 0.93 then return CZERW end
			return if los(floor(x / 2), floor(y / 3) + 7, floor(q / 2)) > 0.5 then a else b
		end, -3, 3, 5, 20, -3, 3)
	end
end
local function krzak(z)
	z:bryla(function(x, y, q)
		if (x / 2.3) ^ 2 + (q / 2.3) ^ 2 + (y / 5) ^ 2 > 1 then return nil end
		return if los(floor(x), floor(y / 3), floor(q)) > 0.5 then "lisc" else "lisc:1.12"
	end, -2, 2, 0, 5, -2, 2)
	for i, q in { { -1.1, 3.1, -1.1 }, { 1.4, 2.2, -1.9 }, { -2.2, 1.6, -0.6 } } do z:tarcza(KWIATY[i], V3(q[1], q[2], q[3]), V3(q[1] * 0.3, 0.9, -1), 0.5, 0.3, 7) end
end
local function kwiaty(z) -- trzy kwiatki na jednej płytce
	z:klocek(LISC, -1, 0, -1, 2, 1, 2)
	for i, q in { { -0.5, 4.0, 0.4 }, { 0.8, 3.0, -0.5 }, { -0.9, 2.3, -0.9 } } do
		local p = V3(q[1], q[2], q[3])
		z:pret(LISC, V3(q[1], q[2] / 2, q[3]), V3(0.3, q[2], 0.3))
		local g = V3(0, 1, -0.7).Unit
		local bok, dal = V3(1, 0, 0), V3(1, 0, 0):Cross(g)
		for j = 1, 5 do z:tarcza("platki", p + (bok * cos(j / 5 * TAU) + dal * sin(j / 5 * TAU)) * 0.62, g, 0.42, 0.3, 8) end
		z:tarcza(ZLOTO, p, g, 0.42, 0.5, 8)
	end
end
local function lampa(z) -- latarnia, wys. ok. 10
	z:klocek(GRAFIT, -1, 0, -1, 2, 1, 2, true)
	for i = 0, 2 do z:walec(if i == 1 then BIEL else GRAFIT, -0.5, 1 + 3 * i, -0.5, 3, 0.62, true) end
	z:klocek("czapka", -1, 10, -1, 2, 1, 2, true)
	z:klocek("swiatlo", -0.5, 11, -0.5, 1, 2, 1, true)
	z:klocek("czapka", -1, 13, -1, 2, 1, 2)
end

---------------------------------------------------------------- sklepy (pola: x −5…5, z −3…3, przód w −Z)
local function sklep(z, st)
	z:klocek(KREM, -5, 0, -2, 10, 1, 5, true)
	z:bryla(function(x, y, q) -- tył i boki; w bokach okna
		if q < 2 and abs(x) < 4 then return nil end
		if q < 2 and q > 0 and y > 4 and y < 10 then return nil end
		return if y < 4 or y > 10 then st.mur else st.mur2
	end, -5, 5, 1, 13, -1, 3)
	for _, x in { -5, 4 } do for i = 0, 3 do z:walec(if i % 2 == 0 then st.kol else BIEL, x, 1 + 3 * i, -3, 3, 0.95) end z:klocek(SZARY, x, 0, -3, 1, 1, 1, true) end
	-- lada i półki z towarem
	z:klocek(st.kol, -3, 0, -3, 3, 3, 1):klocek(st.kol, 0, 0, -3, 3, 3, 1):klocek(BIEL, -3, 3, -3, 6, 1, 1, true)
	for j, y in { 4, 8 } do
		z:klocek(BIEL, -4, y, 1, 8, 1, 1, true)
		for i = 0, 7 do st.towar(z, -4 + i, y + 1, 1, i + 3 * j) end
	end
	-- dach i daszek w pasy, schodkami ku graczowi
	z:klocek(st.dach, -5, 13, -3, 5, 1, 6):klocek(st.dach, 0, 13, -3, 5, 1, 6)
	for i = -5, 4 do
		local kol = if i % 2 == 0 then st.kol else BIEL
		z:klocek(kol, i, 12, -4, 1, 1, 1):klocek(kol, i, 11, -5, 1, 1, 1)
		z:pret(kol, V3((i + 0.5) * P, 10.5 * W, -9.7), V3(1.8, 0.9, 0.5))
	end
	-- szyld: tablica z klocków, napis dokłada M.nowe
	local n = st.pol
	z:klocek(st.kol, -n, 13, -4, 2 * n, 4, 1)
	z:klocek(BIEL, -n, 13, -5, 2 * n, 0.4, 0.4, true)
	-- podest pod rzeźbę
	z:klocek(st.podest, -5, 14, -2, 5, 3, 4):klocek(st.podest, 0, 14, -2, 5, 3, 4)
end
local function pudelko(z, x, y, q, i) -- pudełko na buty z pokrywką
	local kol = WESOLE[i % 6 + 1]
	z:klocek(BIEL, x + 0.1, y, q + 0.1, 0.8, 1, 0.8, true):klocek(kol, x + 0.05, y + 1, q + 0.05, 0.9, 0.6, 0.9, true)
end
local function pilkaMala(z, x, y, q, i) z:walec(BIEL, x, y, q, 2, 0.8, true) z:tarcza(if i % 2 == 0 then GRAFIT else CZERW, V3((x + 0.5) * P, (y + 1) * W, q * P + 0.25), V3(0, 0, -1), 0.4, 0.16) end
local function ksiazka(z, x, y, q, i)
	local kol = WESOLE[(i * 5) % 6 + 1]
	z:klocek(kol, x + 0.12, y, q + 0.1, 0.3, 2, 0.8, true):klocek(WESOLE[(i * 5 + 2) % 6 + 1], x + 0.5, y, q + 0.1, 0.36, 2 - i % 2, 0.8, true)
end
local BUT = { -- bok trampka, nosek z lewej; pola 2 × 0.8 studa
	"......WWWW",
	"......RRRR",
	".....RRRRR",
	"....RRRRRR",
	"....RRRRRR",
	"...RRRRRRR",
	"..RRRRRRRR",
	".WWRRRRRRW",
	"WWWRRRRRRW",
	"WWWRRRRRRW",
	"WWWWWWWWWW",
	"BBBBBBBBBB",
	"WWWWWWWWWW",
}
local function but(z)
	local h = #BUT
	local kol = { W = BIEL, R = CZERW, B = BLEKIT }
	z:bryla(function(x, y, q)
		local i, rz = floor(x) + 6, h - floor(y)
		local c = string.sub(BUT[rz], i, i)
		if c == "." then return nil end
		if (i == 1 or i == 10) and abs(q) > 1 and rz < 11 then return nil end -- zaokrąglony nosek i pięta
		if i >= 8 and i <= 9 and abs(q) < 1 then -- wnętrze
			if rz <= 2 then return nil elseif rz == 3 then return ATRAMENT end
		end
		return kol[c]
	end, -5, 5, 0, h, -2, 2)
	for i, q in { { -2.6, 6 }, { -1.6, 7 }, { -0.6, 9.2 }, { 0.4, 10.2 } } do z:pret(ZLOTO, V3(q[1] * P + 0.8, q[2] * W + 0.35, 0), V3(0.9, 0.5, 6.4)) end -- sznurówki
	for _, q in { -1, 1 } do z:lapa(BIEL, V3(5, 6.6 * W, q * 2 * P), V3(0, 0, q), V3(0, 1, 0), 1.7, 0.3) end
end
local function bramka(z) -- 9 pól szerokości, otwarta w −Z; słupki z okrągłych klocków
	local X = 4 * P -- słupki przy |x| = X
	for _, x in { -4.5, 3.5 } do
		for i = 0, 3 do z:walec(BIEL, x, 3 * i, -2, 3, 0.7, true) end
		z:pret(BIEL, V3((x + 0.5) * P, 0.3, 1.6), V3(0.7, 0.6, 5)):pret(BIEL, V3((x + 0.5) * P, 9.3, -1.4), V3(0.7, 0.6, 2.6)):pret(BIEL, V3((x + 0.5) * P, 4.8, 1.9), V3(0.6, 9.9, 0.6), KAT(0.40, 0, 0))
	end
	z:klocek(BIEL, -4.5, 12, -2, 5, 1, 1):klocek(BIEL, 0.5, 12, -2, 4, 1, 1)
	z:pret(BIEL, V3(0, 0.3, 4), V3(2 * X, 0.6, 0.7)):pret(BIEL, V3(0, 9.3, 0), V3(2 * X, 0.6, 0.6))
	z:pret(RGB(44, 84, 176), V3(0, 4.8, 2.1), V3(2 * X - 0.8, 9.6, 0.2), KAT(0.40, 0, 0)) -- ciemne płótno, żeby białe oczka było widać z daleka
	for i = -4, 4 do z:pret(BIEL, V3(i * 1.68, 4.8, 1.85), V3(0.26, 9.6, 0.16), KAT(0.40, 0, 0)) end
	for i = 0, 5 do z:pret(BIEL, V3(0, 0.9 + 1.55 * i, 3.5 - 0.655 * i), V3(2 * X - 0.8, 0.26, 0.16), KAT(0.40, 0, 0)) end
end
local function notatnik(z) -- 5 pól szer., 12 płytek wys.; okładka w −Z
	z:bryla(function(x, y, q)
		if q < 0 or q > 1 or x > 2 then return BLEKIT end
		return if y > 1 and y < 14 then BIEL else nil
	end, -3, 3, 0, 15, -1, 2, { wzdluz = "x" })
	z:lapa(BIEL, V3(0.6, 6.0, -2), V3(0, 0, -1), V3(0, 1, 0), 2.5, 0.35)
	for i = 0, 4 do z:pret(ZLOTO, V3(-6.1, 1.3 + 2.35 * i, 0.6), V3(1.0, 0.7, 6.4)) end
	for i, c in { CZERW, ZLOTO, RGB(70, 190, 90) } do z:klocek(c, 3, 12 - 4 * i + 2, 0, 1, 2, 1) end
end
local function olowek(z) -- rysik w −Y, dł. ok. 10
	z:walec(ATRAMENT, -0.5, 0, -0.5, 1, 0.42, true):walec(RGB(255, 214, 160), -0.5, 1, -0.5, 2, 0.95, true)
	for i = 0, 2 do z:walec(ZLOTO, -0.5, 3 + 3 * i, -0.5, 3, 0.95, true) end
	z:walec(SZARY, -0.5, 12, -0.5, 1, 1.0, true):walec(ROZ, -0.5, 13, -0.5, 2, 0.92)
end

---------------------------------------------------------------- pomnik: kotek z klocków z łapą na piłce, przód w −Z
local function pomnik(z)
	local Z1, Z2, Z3, CI = RGB(255, 184, 62), RGB(242, 146, 40), RGB(255, 230, 168), RGB(74, 44, 24)
	z:bryla(function(x, y, q)
		local r = abs(x) + abs(q)
		if y < 2 then return if r < 5 then SZARY else nil end
		return if r < 4.5 and max(abs(x), abs(q)) < 3 then (if y < 4 then FIOLET else BIEL) else nil
	end, -3, 3, 0, 5, -3, 3)
	z:lapa(ZLOTO, V3(0, 2.7, -6), V3(0, 0, -1), V3(0, 1, 0), 1.1, 0.25)
	-- tułów, łapy, ogon
	z:bryla(function(x, y, q)
		if y < 14 then
			if abs(x) < 2 and q > -1 and q < 2 then return if abs(x) < 1 and q < 0 and y < 12 then Z3 else Z1 end
			if y < 7 and q < -1 and q > -2 and x > 1 and x < 2 then return if y < 6 then Z3 else Z1 end -- prawa przednia łapa stoi
			if q > 2 and x > 1 and x < 2 then return if y > 11 then Z3 elseif floor(y / 3) % 2 == 0 then Z2 else Z1 end -- ogon
			if y < 7 and abs(x) > 2 and q > 0 and q < 2 then return Z2 end -- uda
			return nil
		end
		-- głowa 6 × 4 pola
		if y < 24 then
			if q > 1 or abs(x) > 3 then return nil end
			local rog = (abs(x) > 2 and (q > 0 or q < -2))
			if rog and (y < 15 or y > 23) then return nil end
			if q < -2 then
				if abs(x) > 1 and abs(x) < 2 and y > 17 and y < 20 then return CI end
				if abs(x) < 1 and y < 17 then return Z3 end
				if abs(x) < 1 and y > 21 then return Z2 end
			elseif abs(x) > 2 and y > 17 and y < 20 and q < 0 then
				return Z2
			end
			return Z1
		end
		-- uszy
		if q < -1 or q > 0 or abs(x) < 1 then return nil end
		return if y < 26 or (y < 28 and abs(x) > 2) then Z2 else nil
	end, -3, 3, 5, 28, -3, 3)
	z:tarcza(ROZ, V3(0, 16.2 * W, -6), V3(0, 0, -1), 0.5, 0.3, 8)
	for _, x in { -1, 1 } do
		z:tarcza(BIEL, V3(x * 3 - 0.4, 19.2 * W, -6), V3(0, 0, -1), 0.4, 0.1, 8):tarcza(ROZ, V3(x * 4.7, 15.9 * W, -6), V3(0, 0, -1), 0.62, 0.14, 10)
		z:pret(CI, V3(x * 0.55, 15.1 * W, -6.08), V3(1.0, 0.24, 0.16), KAT(0, 0, x * 0.35))
	end
	-- lewa łapa sięga na piłkę
	z:klocek(Z1, -2, 9, -2, 1, 2, 1, true):klocek(Z3, -2, 9, -3, 1, 2, 1)
end

---------------------------------------------------------------- zagroda (układ zagrody: wejście w −Z), wymiary z LobbyDane
local function polZagrody()
	local z = D.ZAGRODY[1]
	local a, b = math.round(z.szer / P / 2), math.round(z.gl / P)
	return a, b, V3(z.szer / (2 * a * P), 1, z.gl / (b * P)), math.round(D.WEJSCIE / P / 2)
end
local function podloga(z)
	local a, b = polZagrody()
	z:bryla(function(x, _, q)
		if abs(x) > a - 1 or q < 1 or q > b - 1 then return "ziemia:0.86" end
		return if (floor(x / 2) + floor(q / 2)) % 2 == 0 then "ziemia" else "ziemia:0.94"
	end, -a, a, -1, 0, 0, b, { gladki = true, maks = 2 })
end
local function plot(z) -- słupki co drugie pole, na nich listwa z wypustkami w barwie zagrody
	local a, b, _, w = polZagrody()
	local function slupek(x, q) z:klocek(BIEL, x, 0, q, 1, 3, 1, true) end
	local function listwa(x, q, dx, dz, n)
		local i = 0
		while i < n do
			local d = min(4, n - i)
			z:klocek("listwy", x + dx * i, 3, q + dz * i, if dx > 0 then d else 1, 1, if dz > 0 then d else 1)
			i += d
		end
	end
	for q = 0, b - 1 do if q % 2 == 0 or q == b - 1 then slupek(-a, q) slupek(a - 1, q) end end
	for x = -a + 2, a - 3, 2 do slupek(x, b - 1) end
	listwa(-a, 1, 0, 1, b - 1)
	listwa(a - 1, 1, 0, 1, b - 1)
	listwa(-a + 1, b - 1, 1, 0, 2 * a - 2)
	for _, x in { -a, w + 1 } do
		local n = a - w - 1 -- od rogu do słupa bramy
		if n > 0 then listwa(x, 0, 1, 0, n) end
		for i = 0, n - 1, 2 do slupek(if x < 0 then x + i else x + n - 1 - i, 0) end
	end
	for _, x in { -w - 1, w } do -- słupy bramy
		z:klocek(SZARY, x, 0, 0, 1, 1, 1, true)
		for i = 0, 2 do z:walec(if i % 2 == 0 then "listwy" else BIEL, x, 1 + 3 * i, 0, 3, 0.95) end
	end
end
local function brama(z) -- szyld z kocimi uszami; napis dokłada M.nowe
	local _, _, _, w = polZagrody()
	local n = w + 1
	z:klocek("rama", -n, 10, 0, 2 * n, 1, 1, true)
	z:klocek("rama", -n, 11, 0, 1, 3, 1):klocek("rama", n - 1, 11, 0, 1, 3, 1)
	z:klocek(ATRAMENT, -n + 1, 11, 0, 2 * n - 2, 3, 1, true)
	z:klocek("rama", -n, 14, 0, n, 1, 1):klocek("rama", 0, 14, 0, n, 1, 1)
	for _, x in { -1, 1 } do
		z:klocek("rama", if x < 0 then -n else n - 2, 15, 0, 2, 1, 1):klocek("rama", if x < 0 then -n else n - 1, 16, 0, 1, 2, 1)
	end
	for _, q in { 0, 1 } do z:lapa(BIEL, V3(0, 16.2 * W, q * P), V3(0, 0, q * 2 - 1), V3(0, 1, 0), 1.0, 0.25) end
	z:klocek("rama", -1, 15, 0, 2, 3, 1)
end

---------------------------------------------------------------- kręgi: 5 × 5 pól bez rogów, leżą na wypustkach
local OBRYS = { { 1.5, 2.5 }, { 1.5, 1.5 }, { 2.5, 1.5 }, { 2.5, -1.5 }, { 1.5, -1.5 }, { 1.5, -2.5 }, { -1.5, -2.5 }, { -1.5, -1.5 }, { -2.5, -1.5 }, { -2.5, 1.5 }, { -1.5, 1.5 }, { -1.5, 2.5 } }
local STRZALKA = { "..X..", ".XXX.", "XXXXX", "..X..", "..X.." }
local function krag(z, strzalka)
	for i = 0, 4 do
		for q = 0, 4 do
			local a, b = abs(i - 2), abs(q - 2)
			if a + b < 4 then
				local brzeg = a == 2 or b == 2 or (a == 1 and b == 1 and false)
				local kol = if brzeg then "obrecz" else "tarcza"
				z:klocek(kol, i - 2.5, 0, q - 2.5, 1, 1, 1, true)
				if strzalka and string.sub(STRZALKA[q + 1], i + 1, i + 1) == "X" then z:pret(BIEL, V3((i - 2) * P, 0.16, (q - 2) * P) * 0.86, V3(1.72, 0.16, 1.72)) end
			end
		end
	end
	if not strzalka then z:lapa(BIEL, V3(0, 0.1, 0.2), V3(0, 1, 0), V3(0, 0, -1), 2.3, 0.12) end
end
local function zaslona(w) -- schodkowa ściana światła nad brzegiem kręgu
	local d, g = {}, {}
	for i = 0, #OBRYS do
		local q = OBRYS[i % #OBRYS + 1]
		d[i + 1], g[i + 1] = V3(q[1] * P * 0.97, 0.1, q[2] * P * 0.97), V3(q[1] * P * 0.97, 2.9, q[2] * P * 0.97)
	end
	w("swiatlo", RGB(255, 214, 110), NEON, 0.02):krycie(0.55, 0):plachta(CF(), { d, g })
end

---------------------------------------------------------------- dookoła placu: pagórki, chmury, balon
local function pagorek(z, w)
	z:bryla(function(x, y, q)
		local r = sqrt(x * x + q * q * 1.25) * (1 + 0.10 * sin(math.atan2(q, x) * 3 + w))
		local h = 3 * floor(8.6 * max(0, 1 - (r / 11.5) ^ 1.7) + 0.5)
		if y > h then return nil end
		return if y > 18 then "z:1.10" elseif floor(y / 3) % 2 == 0 then "z" else "z:0.95"
	end, -11, 11, 9, 27, -10, 10, { maks = 6 }) -- dołu i tak nie widać zza ściany
end
local function chmura(z)
	z:bryla(function(x, y, q)
		for _, c in { { 0, 3, 0, 4.4, 6 }, { -4, 2, 0.4, 3.2, 4 }, { 4.2, 2, -0.3, 3.4, 4.5 } } do
			if y > 0 and ((x - c[1]) / c[4]) ^ 2 + ((y - c[2]) / c[5]) ^ 2 + ((q - c[3]) / (c[4] * 0.8)) ^ 2 < 1 then return "puch" end
		end
		return nil
	end, -8, 8, 0, 10, -4, 4, { maks = 6, szer = 3, gladki = true })
end
local function balon(z) -- balon z klocków: kolorowe pasy, pod nim kosz
	z:bryla(function(x, y, q)
		local r = if y > 12 then 4.6 * sqrt(max(0, 1 - ((y - 12) / 13) ^ 2)) else 1.4 + 3.2 * max(0, y / 12) ^ 0.7
		if sqrt(x * x + q * q) > r then return nil end
		local i = floor((math.atan2(q, x) / TAU + 1) * 8 + 0.5) % 4
		return if y < 2 then ZLOTO else ({ CZERW, BIEL, BLEKIT, BIEL })[i + 1]
	end, -5, 5, 0, 25, -5, 5)
	for _, x in { -1, 1 } do for _, q in { -1, 1 } do z:pret(DREWNO, V3(x * 1.5, -3, q * 1.5), V3(0.25, 6.4, 0.25)) end end
	z:bryla(function() return DREWNO end, -1, 1, -11, -7, -1, 1)
end

---------------------------------------------------------------- nakrycia głowy sprzedawców: takie same jak w Lobby.luau
local function czapka(w) w("czapa", RGB(255, 88, 92)):cien(0.84, 1):kula(CF(0, 2.28, 0.05), V3(2.5, 1.5, 2.3), 14, 7):pudlo(CF(0, 2.24, -1.5) * KAT(-0.10, 0, 0), V3(1.9, 0.18, 1.3), 0.09, 2) w("guzik", RGB(255, 250, 250)):kula(CF(0, 3.02, 0.05), V3(0.4, 0.26, 0.4), 8, 4):lapa(CF(0, 2.62, -0.86) * KAT(0.5, 0, 0) * B.NA_PRZOD, 0.34, 0.12, 7) end
local function opaska(w)
	w("czapa", RGB(54, 178, 92)):cien(0.84, 1):placek(CF(), B.prost(1.40, 1.24, 0.5, 4), { { 0, 1.86 }, { 0.08, 1.92 }, { 0.08, 2.26 }, { 0, 2.32 } }, false)
	w("biel", RGB(255, 250, 250)):placek(CF(), B.prost(1.40, 1.24, 0.5, 4), { { 0.06, 2.0 }, { 0.12, 2.03 }, { 0.12, 2.14 }, { 0.06, 2.17 } }, false)
end
local function biret(w)
	w("czapa", ATRAMENT):cien(0.8, 1):walec(CF(0, 2.45, 0.05), 1.1, 0.7, 0.1, 14):pudlo(CF(0, 2.86, 0.05) * KAT(0, pi / 4, 0), V3(2.5, 0.2, 2.5), 0.09)
	w("zlote", RGB(255, 196, 72)):kula(CF(0, 3.0, 0.05), V3(0.36, 0.24, 0.36), 8, 4):rura({ V3(0, 3.0, 0.05), V3(0.9, 3.0, -0.5), V3(1.5, 2.8, -0.75), V3(1.6, 2.2, -0.8) }, 0.07, 5):walec(CF(1.6, 2.0, -0.8), 0.17, 0.6, 0.06, 8)
	for _, x in { -1, 1 } do w("zlote"):obrecz(CF(0.69 * x, 1.42, -1.36) * KAT(pi / 2, 0, 0), 0.52, 0.075, 18, 5) end
	w("zlote"):rura({ V3(-0.18, 1.45, -1.36), V3(0, 1.5, -1.38), V3(0.18, 1.45, -1.36) }, 0.07, 5)
end

---------------------------------------------------------------- budowa
local STROJE = {
	buty = { kol = CZERW, mur = RGB(60, 176, 196), mur2 = RGB(92, 200, 214), dach = BIEL, podest = ZLOTO, napis = "SHOES", pol = 3, towar = pudelko },
	bramki = { kol = RGB(46, 170, 84), mur = RGB(250, 226, 170), mur2 = RGB(255, 240, 204), dach = BIEL, podest = RGB(96, 200, 84), napis = "GOALS", pol = 3, towar = pilkaMala },
	notatniki = { kol = RGB(58, 118, 238), mur = RGB(154, 108, 236), mur2 = RGB(180, 142, 246), dach = BIEL, podest = RGB(118, 76, 214), napis = "NOTEBOOKS", pol = 4, towar = ksiazka },
}
function M.nowe(rodzic)
	local dom = Instance.new("Folder")
	dom.Name = "LobbyKlocki"
	Swiat.postaw(rodzic)
	local s = setmetatable({ dom = dom, rodzic = rodzic, ruch = {}, koty = {}, tabl = {}, neony = {}, odlacz = {}, czesci = {}, gui = {} }, M)
	local k = B.klocki(dom, nil, Swiat.lobby)
	s.kl = k
	table.insert(s.odlacz, Swiat.dodaj({ cz = k.cz, cf = k.cf, uklad = Swiat.lobby })) -- od razu, bo świat może się przesunąć w trakcie budowy
	local daj = k.daj
	local function rusza(o, f) table.insert(s.ruch, { cz = o.cz, f = f }) end -- f(t) → CFrame w układzie lobby
	local function wz(n, f, o, barwy) Kl.wzor(k, n, f, o, barwy) end

	-- co stoi na ziemi, zostawia na niej cień; cień jest w barwach płyty, więc najpierw lista rzeczy
	local ROSLINY = {} -- { wzór, x, z, obrót w ćwiartkach, barwy, cień }
	local function posadz(n, x, z, obr, kol, r) table.insert(ROSLINY, { n, x, z, obr or 0, kol, r }) end
	local G1 = D.ZAGRODY[1]
	local przodZ, tylZ = G1.cf.Z - G1.gl / 2, G1.cf.Z + G1.gl / 2
	for i = 1, #D.ZAGRODY - 1 do -- w przerwach między zagrodami
		local x = (D.ZAGRODY[i].cf.X + D.ZAGRODY[i + 1].cf.X) / 2
		posadz("lampa", x, przodZ + 1, 0, { czapka = WESOLE[i % 6 + 1] }, 1.6)
		posadz("krzak", x, przodZ + 7, i, nil, 2.6)
		posadz("kwiaty", x, przodZ + 13, i, { platki = KWIATY[i % 4 + 1] }, 1.8)
		posadz(if i % 2 == 0 then "choinka" else "drzewo", x, tylZ + 1, i, nil, 3.4)
	end
	for _, x in { -1, 1 } do
		for i, z in { -14, 4, 22, 38 } do
			posadz("lampa", x * 71, z, 0, { czapka = WESOLE[(i + (if x > 0 then 3 else 0)) % 6 + 1] }, 1.6)
			if i < 4 then
				posadz(if i % 2 == 0 then "krzak" else "kwiaty", x * 71, z + 6, i, if i % 2 == 0 then nil else { platki = KWIATY[i % 4 + 1] }, 2.4)
				posadz(if i % 2 == 0 then "kwiaty" else "krzak", x * 71, z + 12, i + 1, if i % 2 == 0 then { platki = KWIATY[(i + 1) % 4 + 1] } else nil, 2.4)
			end
		end
		-- za sklepami i przy wejściu na łąkę: tu nikt nie wchodzi
		for i, q in { { 31, -42, "sad" }, { 70, -42, "choinka" }, { 50, -45, "drzewo" } } do posadz(q[3], x * q[1], q[2], i, nil, 4.6) end
		posadz("krzak", x * 27.6, -38, 1, nil, 2.6)
		posadz("kwiaty", x * 25.6, -34.4, 0, { platki = KWIATY[if x < 0 then 2 else 4] }, 1.8)
		posadz("lampa", x * 17, -36, 0, { czapka = if x < 0 then CZERW else BLEKIT }, 1.6)
	end
	table.clear(cienie)
	for _, q in D.SKLEPY do table.insert(cienie, { q.cf * CF(0, 0, -1), 10, 7, 5, 0.42 }) end
	table.insert(cienie, { D.POMNIK, 3, 3, 6, 0.42 })
	for _, q in ROSLINY do table.insert(cienie, { CF(q[2], 0, q[3]), q[6] * 0.35, q[6] * 0.35, q[6], 0.36 }) end
	for _, g in D.ZAGRODY do table.insert(cienie, { g.cf, g.szer / 2, g.gl / 2, 2.6, 0.24 }) end
	for _, x in { -1, 1 } do table.insert(cienie, { CF(x * (D.HX + 10), 0, 10), 10, 90, 4, 0.34 }) end

	-- wzory
	local X0, X1 = -math.ceil(D.HX / P), math.ceil(D.HX / P)
	local plyty = Kl.plyta(k, "ziemia", X0, X1, PLYTA0, math.ceil(D.TYL / P), ziemia, cien)
	wz("mur", mur, { skala = V3(1.05, 1, 1), cien = { 0.78, 1, 6 } }) -- odcinek ściany ma w Korytarz.luau 21 studów
	wz("baszta", wieza)
	for i, n in { "drzewo", "sad", "choinka" } do wz(n, function(z) drzewo(z, i) end, { cien = { 0.72, 1, 14 }, boki = 8 }) end
	wz("krzak", krzak, { cien = { 0.72, 1, 3.4 }, boki = 8 }, { lisc = RGB(78, 178, 74) })
	wz("kwiaty", kwiaty, { cien = { 0.8, 1, 2 }, boki = 8 })
	wz("lampa", lampa, nil, { czapka = CZERW, swiatlo = { RGB(255, 222, 140), NEON } })
	for id, st in STROJE do wz("sklep_" .. id, function(z) sklep(z, st) end, { cien = { 0.76, 1, 5 } }) end
	wz("but", but, { cien = { 0.86, 1, 4 } })
	wz("bramka", bramka, { cien = { 0.86, 1, 4 } })
	wz("notatnik", notatnik, { cien = { 0.86, 1, 4 } })
	wz("olowek", olowek, { cien = { 0.9, 1, 4 }, dno = true })
	wz("pomnik", pomnik, { cien = { 0.8, 1, 5 } })
	local _, _, skala = polZagrody()
	wz("podloga", podloga, { w = Kl.WYS, skala = skala, cien = { 1, 1, 1 } })
	wz("plot", plot, { skala = skala, cien = { 0.8, 1, 2.4 } })
	wz("brama", brama, { cien = { 1, 1, 1 }, dno = true })
	wz("krag", function(z) krag(z, false) end, { w = 0.1, cien = { 1, 1, 1 } }, { obrecz = { RGB(255, 214, 110), NEON }, tarcza = ROZ })
	wz("ulepsz", function(z) krag(z, true) end, { w = 0.1, cien = { 1, 1, 1 } }, { obrecz = { RGB(255, 214, 110), NEON }, tarcza = RGB(255, 160, 50) })
	k.wzor("zaslona", zaslona)
	O.daj(k, { "pilka" })
	for i = 1, 2 do wz("pagorek" .. i, function(z) pagorek(z, i * 2) end, { boki = 6, cien = { 0.8, 1, 12 } }, { z = ZIEMIA }) end
	wz("chmura", chmura, { boki = 6, cien = { 0.9, 1, 6 }, rozrzut = 0.02, dno = true })
	wz("balon", balon, { boki = 8, cien = { 0.86, 1, 10 }, dno = true })
	for n, f in { czapka = czapka, opaska = opaska, biret = biret } do k.wzor(n, f) end

	-- ziemia pod spodem, pasek trawy na styku z łąką, płyta
	local TYL = D.TYL + 8
	k.b(V3(230, 3, TYL - WEJSCIE), ZIEMIA, CF(0, -1.52 - Kl.WYS, (TYL + WEJSCIE) / 2))
	k.b(V3(2 * D.HX, 0.4, PLYTA0 * P - WEJSCIE), ZIEMIA, CF(0, -0.27, (PLYTA0 * P + WEJSCIE) / 2))
	for _, n in plyty do daj(n, CF()) end
	wz("start", function(z) z:lapa(BIEL, V3(0, -0.06, 0.2), V3(0, 1, 0), V3(0, 0, -1), 3.3, 0.1) end, { cien = { 1, 1, 1 } })
	daj("start", CF(D.START))
	K.boki(k, "mur", WEJSCIE, D.TYL, 0)
	K.sciana(k, "mur", V3(-D.HX, 0, D.TYL), V3(D.HX, 0, D.TYL), 0, 0)
	for _, x in { -1, 1 } do daj("baszta", CF(x * (D.HX + 2), 0, D.TYL + 2)) end

	-- sklepy: cały robi się przezroczysty, gdy zasłania kotka
	local RZEZBY = {
		buty = function(b) daj("but", b) end,
		bramki = function(b)
			daj("bramka", b)
			local pc = b * CF(-3.0, 2.1, -3.2)
			rusza(daj("pilka", pc, 2.1), function(t) return pc * CF(0, 1.5 * abs(sin(t * 2.2)), 0) * KAT(t * 0.8, 0, t * 0.5) end)
		end,
		notatniki = function(b)
			daj("notatnik", b * CF(1.4, 0, 0))
			local oc = b * CF(-7.4, 0.2, -1.2) * KAT(0, 0.4, 0.14)
			rusza(daj("olowek", oc), function(t) return oc * CF(0, 0.35 * abs(sin(t * 1.6)), 0) * KAT(0, 0.3 * sin(t * 0.8), 0) end)
		end,
	}
	for id, st in STROJE do
		local q = D.SKLEPY[id]
		s.czesci[id] = k.zbierz(function()
			daj("sklep_" .. id, q.cf)
			RZEZBY[id](q.cf * CF(0, 17 * W, 0))
			local t = k.b(V3(2 * st.pol * P - 0.7, 2.5, 0.3), ATRAMENT, q.cf * CF(0, 15 * W, -8.05))
			s.gui[id] = { B.napis(t, Enum.NormalId.Front, st.napis, BIEL, 0.94).Parent }
		end)
		local p = q.cf.Position
		local function r(x, y, z) return p + V3(x, y, z) end
		Swiat.zaslona(s.czesci[id], { { r(-11, 0, -8), r(11, 13.5, 8) }, { r(-9, 13.5, -5), r(9, 25, 5) } }, s.gui[id])
		local kc = CF(q.p) * q.cf.Rotation
		local kr = daj("krag", kc, nil, { tarcza = st.kol })
		daj("zaslona", kc)
		table.insert(s.neony, { p = kr.obrecz, f = q.p.X })
	end
	K.zaslona(daj("pomnik", D.POMNIK).cz, D.POMNIK.Position, 6, 23, 6)
	K.zaslona(daj("pilka", D.POMNIK * CF(-3.0, 4 + 2.3, -4.4) * KAT(0.5, 0.6, 0), 2.3).cz, D.POMNIK.Position, 6, 23, 6)

	-- zagrody
	for i, z in D.ZAGRODY do
		local kol = M.BARWY_ZAGROD[i]
		local przod = z.cf * CF(0, 0, -z.gl / 2)
		daj("podloga", przod, nil, { ziemia = kol:Lerp(RGB(255, 246, 226), 0.36) })
		daj("plot", przod, nil, { listwy = kol })
		local cz = daj("brama", przod, nil, { rama = kol }).cz
		local t = k.b(V3(8.4, 2.3, P + 0.24), ATRAMENT, przod * CF(0, 12.5 * W, P / 2))
		table.insert(cz, t)
		s.tabl[i] = { B.napis(t, Enum.NormalId.Front, "", BIEL, 0.86), B.napis(t, Enum.NormalId.Back, "", BIEL, 0.86) }
		K.zaslona(cz, z.tabliczka.Position + V3(0, 8, 1), 6, 6.5, 1, { s.tabl[i][1].Parent, s.tabl[i][2].Parent })
		s:tabliczka(i, nil)
	end
	local WYSOKIE = { drzewo = { 5.4, 16 }, sad = { 5.4, 16 }, choinka = { 5.4, 20 } }
	for _, q in ROSLINY do
		local mala = WYSOKIE[q[1]] and abs(q[2]) < 60 and q[3] > 0 -- między zagrodami jest ciasno
		local cz = daj(q[1], CF(q[2], -0.05, q[3]) * KAT(0, q[4] * pi / 2, 0), if mala then 0.62 else nil, q[5]).cz
		local w = WYSOKIE[q[1]]
		if w then K.zaslona(cz, V3(q[2], 0, q[3]), w[1] * (if mala then 0.62 else 1), w[2], w[1] * (if mala then 0.62 else 1)) end
	end

	-- krąg ulepszania: jeden, przestawiany pod zagrodę gracza
	s.krag = { od = #k.cz + 1, o = daj("ulepsz", CF(0, -50, 0)) }
	for _, p in daj("zaslona", CF(0, -50, 0)).cz do table.insert(s.krag.o.cz, p) end
	for _, p in s.krag.o.cz do p.Parent = nil end
	table.insert(s.neony, { p = s.krag.o.obrecz, f = 0 })

	-- dookoła: pagórki z drzewami za ścianami, chmury, balony
	for i, q in { { -116, 34, 1, BRZEG }, { -120, -22, 2, ZIEMIA }, { 114, 20, 2, BRZEG }, { 120, -34, 1, ZIEMIA }, { -66, 122, 2, ZIEMIA }, { 22, 130, 1, BRZEG }, { 88, 116, 2, ZIEMIA } } do
		local cf = CF(q[1], -9 + 2 * (i % 3), q[2]) * KAT(0, i * pi / 2, 0)
		daj("pagorek" .. q[3], cf, if i > 4 then 1.35 else 1.2, { z = q[4] })
		local g = 24 * W * (if i > 4 then 1.35 else 1.2)
		daj(({ "drzewo", "choinka", "sad" })[i % 3 + 1], cf * CF(if i % 2 == 0 then 7 else -8, g * 0.78, 3), 0.95)
	end
	for i, q in { { -130, 40, 70, 2 }, { 136, 46, 30, 2.2 }, { -60, 52, 170, 2.6 }, { 66, 44, 176, 2.4 }, { -168, 62, -20, 2.6 }, { 172, 66, -60, 2.6 }, { 4, 70, 210, 3 } } do
		daj("chmura", CF(q[1], q[2], q[3]) * KAT(0, floor(i % 4) * pi / 2, 0), q[4], { puch = RGB(255, 255, 255) })
	end
	for i, q in { { -52, 34, 104 }, { 100, 40, 66 } } do
		local bc = CF(q[1], q[2], q[3])
		rusza(daj("balon", bc), function(t) return bc * CF(0, 1.6 * sin(t * 0.5 + i * 2), 0) * KAT(0, t * 0.08, 0) end)
	end

	table.insert(s.odlacz, Swiat.dodaj(function() if s.t then s:_ruchy() end end)) -- ruchome ozdoby w tej samej chwili ruchu, bez mrugnięcia
	s:_sprzedawcy()
	dom.Parent = rodzic
	s.jest = true
	return s
end
return M
