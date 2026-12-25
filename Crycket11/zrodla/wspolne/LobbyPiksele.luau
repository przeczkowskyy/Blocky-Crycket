--!optimize 2
-- PLAC W PIXEL ARCIE: ten sam plac co Lobby.luau (miejsca i kolizje z LobbyDane), złożony z prostych sześcianów z teksturą z pikseli.
-- Wersja na próbę, obok klockowej i cukierkowej; bryły i tekstury robi Piksele.luau, placami przełącza Plac.luau.
--   Te same funkcje co w Lobby: nowe(rodzic), s:ustaw(t, dt, { gracz }), s:mojaZagroda(nr), s:pokaz(tak), s:tabliczka(nr, tekst), s:usun(), BARWY_ZAGROD
local Stary = require(script.Parent:WaitForChild("Lobby")) -- sprzedawcy zostają ci sami i chodzą tym samym kodem
local D = require(script.Parent.LobbyDane)
local Swiat = require(script.Parent.Swiat)
local Pi = require(script.Parent:WaitForChild("Piksele"))
local Strefy = script.Parent:WaitForChild("Strefy")
local B = require(Strefy:WaitForChild("Bryly"))
local K = require(Strefy:WaitForChild("Korytarz"))
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, pi, abs, max, min, floor, sqrt = math.sin, math.pi, math.abs, math.max, math.min, math.floor, math.sqrt
local TAU, los, NEON = 2 * pi, Pi.los, B.NEON
local BIEL, ATRAMENT, SWIATLO = RGB(255, 252, 244), RGB(62, 40, 120), RGB(255, 214, 110)
local ZIEMIA = RGB(112, 200, 84) -- trawa łąki obok; to samo ma tło kafelka trawy w atlasie
local M = {}
M.__index = M
M.BARWY_ZAGROD = Stary.BARWY_ZAGROD
-- co klatkę, krąg ulepszania i sprzedawcy: dokładnie ten sam kod co na starym placu
for _, n in { "ustaw", "pokaz", "mojaZagroda", "_sprzedawcy", "_kot", "_ruchy" } do M[n] = Stary[n] end

local WEJSCIE = D.Z[1] + D.OD -- tu zaczyna się łąka
local ZP = WEJSCIE + 4 -- przed pierwszym polem zostaje pasek gładkiej trawy z łąki
local HX = 76 -- płyta sięga trochę pod ściany (D.HX = 73)
local Y0 = -0.05 -- ziemia; linie i brzegi ścieżek leżą na y = 0

---------------------------------------------------------------- ziemia
local BO = { x = 48, z0 = -16, z1 = 28 } -- boisko do treningu
local cienie = {} -- { cf, pół x, pół z, rozmycie, siła }: punktowany cień w polach ziemi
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
local function rodzaj(x, z) -- co leży w tym miejscu (środek kratki 2 × 2 study)
	for _, g in D.ZAGRODY do
		local p = g.cf:PointToObjectSpace(V3(x, 0, z))
		if abs(p.X) < g.szer / 2 and abs(p.Z) < g.gl / 2 then return nil end -- pod zagrodami leży ich własna podłoga
		if abs(p.X) < D.WEJSCIE / 2 and p.Z < 0 and p.Z > -g.gl / 2 - 8 then return "bruk" end
	end
	if abs(x) < BO.x and z > BO.z0 and z < BO.z1 then return if floor((z - BO.z0) / 4) % 2 == 0 then "pasA" else "pasB" end
	if abs(x) < 14 and z < BO.z0 then return "bruk" end
	if z > -24 and z < -18 and abs(x) < 60 then return "bruk" end
	for _, s in D.SKLEPY do
		local p = s.cf:PointToObjectSpace(V3(x, 0, z))
		if ((V3(x, 0, z) - s.p) * V3(1, 0, 1)).Magnitude < 7.4 or (abs(p.X) < 7 and p.Z < 0 and p.Z > -11) then return "bruk" end
	end
	if ((V3(x, 0, z) - D.POMNIK.Position) * V3(1, 0, 1)).Magnitude < 10.5 then return "bruk" end
	return "trawa"
end
local function naKratce(x, z) return rodzaj(floor(x / 2) * 2 + 1, floor(z / 2) * 2 + 1) end
local function ziemia(z)
	for a = -HX, HX - 4, 4 do
		for b = ZP, D.TYL, 4 do
			local kw = los(a, b, 9) > 0.93 and "laka" .. (if los(b, a, 2) > 0.5 then 1 else 2) or nil
			local odm = { trawa = 1 + floor(los(a, b, 1) * 3), bruk = 1 + floor(los(a, b, 2) * 2), pas = 1 + floor(los(a, b, 3) * 2) }
			local pole, caly = {}, true
			for q = 0, 3 do
				for i = 0, 3 do
					local x, w = a + i + 0.5, b + q + 0.5
					local r = naKratce(x, w)
					if r == "pasA" or r == "pasB" then r ..= odm.pas
					elseif r then
						local s = math.clamp(math.round((1 - cien(x, w)) / 0.42 * 4), 0, 4)
						r = if r == "trawa" and kw and s == 0 then kw else r .. odm[r] .. "_" .. s
					end
					pole[i + q * 4] = r
					if r ~= pole[0] then caly = false end
				end
			end
			if caly then
				if pole[0] then z:sciana("y", 1, Y0, a, a + 4, b, b + 4, pole[0]) end
			else -- na styku cienia albo ścieżki pole dzieli się na mniejsze
				for q = 0, 3 do
					for i = 0, 3 do
						local r = pole[i + q * 4]
						if r then
							local e, g = 1, 1
							while i + e < 4 and pole[i + e + q * 4] == r do e += 1 end
							while q + g < 4 do
								local ok = true
								for m = 0, e - 1 do if pole[i + m + (q + g) * 4] ~= r then ok = false end end
								if not ok then break end
								g += 1
							end
							for m = 0, e - 1 do for n = 0, g - 1 do pole[i + m + (q + n) * 4] = nil end end
							z:sciana("y", 1, Y0, a + i, a + i + e, b + q, b + q + g, r)
						end
					end
				end
			end
		end
	end
end
local function linie(z) -- białe linie boiska, koła do treningu, trawa zachodząca na ścieżki
	local L = 0.75
	local function pas(x0, x1, z0, z1) z:sciana("y", 1, 0, x0, x1, z0, z1, "m_biel") end
	pas(-BO.x, BO.x, BO.z0, BO.z0 + L)
	pas(-BO.x, BO.x, BO.z1 - L, BO.z1)
	for _, x in { -BO.x, BO.x - L } do pas(x, x + L, BO.z0 + L, BO.z1 - L) end
	local S = D.START
	for _, q in { { 0, 8 }, { -27, 4.5 }, { 27, 4.5 } } do -- środek: gracz, boki: goście
		z:naZiemi("m_biel", function(x, w)
			local r = sqrt((x - q[1]) ^ 2 + (w - S.Z) ^ 2)
			return r < q[2] and r > q[2] - L
		end, q[1] - 8, q[1] + 8, S.Z - 8, S.Z + 8, 0)
	end
	for _, x in { -1, 1 } do pas(min(x * 8, x * 22.5), max(x * 8, x * 22.5), S.Z - L / 2, S.Z + L / 2) pas(min(x * 31.5, x * BO.x), max(x * 31.5, x * BO.x), S.Z - L / 2, S.Z + L / 2) end
	-- brzegi ścieżek: na bruk wchodzą źdźbła z sąsiedniej kratki
	for a = -HX, HX - 2, 2 do
		for b = ZP, D.TYL, 2 do
			if rodzaj(a + 1, b + 1) == "bruk" then
				for i, s in { { 0, -1, pi }, { 0, 1, 0 }, { -1, 0, -pi / 2 }, { 1, 0, pi / 2 } } do
					if rodzaj(a + 1 + 2 * s[1], b + 1 + 2 * s[2]) == "trawa" then
						local od = if los(a, b, i) > 0.5 then 8 else 0
						-- górny rząd wycinanki leży na granicy kratek, reszta idzie w głąb bruku
						z:obraz(if los(b, a, i) > 0.5 then "fred1" else "fred2", CF(a + 1 + s[1], 0, b + 1 + s[2]) * KAT(0, s[3], 0) * KAT(pi / 2, 0, 0) * CF(0, -1, 0), { x0 = od, x1 = od + 8, n = V3(0, 1, 0) })
					end
				end
			end
		end
	end
end

---------------------------------------------------------------- ściany i zieleń
local ZYWOPLOT = { "lisc1", "lisc2", "lisc3", "lisc1", "lisc2", "lisc4" }
local KAMIEN, LISC, SAD, IGLA = { "kamien1", "kamien1", "kamien2" }, { "lisc1", "lisc2" }, { "sad1", "sad2", "sad3" }, { "igla1", "igla2" }
local function mur(z, w) -- 20 studów, przód w −Z: żywopłot na kamiennym murku
	local GARBY = { { 0, 1, 1, 0, 0, 1, 1, 1, 0, 0 }, { 1, 1, 0, 0, 1, 0, 0, 1, 1, 0 } }
	z:szesc(KAMIEN, -10, 10, 0, 2, 0, 5, { bez = "dol tyl lewo prawo" })
	z:bryla(function(x, y, q)
		if y > 8 then return if GARBY[w][floor((x + 10) / 2) + 1] == 1 and q < 3 then LISC else nil end
		return ZYWOPLOT
	end, -10, 10, 2, 10, 0.5, 4.5, 2)
end
local function wieza(z) -- narożna baszta
	z:szesc(KAMIEN, -4, 4, 0, 4, -4, 4)
	z:szesc("cegla", -3.5, 3.5, 4, 12, -3.5, 3.5, { u = 0.5 })
	z:szesc("d_biel", -4, 4, 12, 13, -4, 4, { bez = "" })
	for i = 0, 3 do z:szesc("dach", -4.5 + i, 4.5 - i, 13 + 1.5 * i, 14.5 + 1.5 * i, -4.5 + i, 4.5 - i, { bez = if i == 0 then "" else "dol" }) end
	z:szesc("m_biel", -0.25, 0.25, 19, 24, -0.25, 0.25)
	z:wytlocz("flaga", CF(-2.2, 21.5, 0), 0.25)
end
local function drzewo(z, w) -- w: 1 zwykłe, 2 jasne z owocami, 3 choinka
	z:szesc({ bok = "kora", gora = "sloje" }, -1, 1, 0, 6, -1, 1)
	if w == 3 then
		for i, q in { { 5, 4, 7 }, { 4, 7, 10 }, { 3, 10, 13 }, { 2, 13, 16 }, { 1, 16, 18.5 } } do
			z:szesc(IGLA, -q[1], q[1], q[2], q[3], -q[1], q[1], { bez = "", v = i }) -- piętro
			z:szesc(IGLA, -q[1] + 0.5, q[1] - 0.5, q[2] - 0.75, q[2], -q[1] + 0.5, q[1] - 0.5, { bez = "gora", v = i })
		end
		return
	end
	z:bryla(function(x, y, q)
		local e = (x / 5.9) ^ 2 + (q / 5.9) ^ 2 + ((y - 9.6) / 6.1) ^ 2
		return if e < 1 then (if w == 2 then SAD else LISC) else nil
	end, -6, 6, 4, 16, -6, 6, 2)
end
local function krzak(z)
	z:szesc(ZYWOPLOT, -2.5, 2.5, 0, 2.5, -2.5, 2.5, { u = 1.5 }):szesc(LISC, -1.5, 1.5, 2.5, 3.75, -1.5, 1.5)
	z:krzyz("kepa1", -1.9, 2.4, -1.2, 0.4):krzyz("kepa2", 1.8, 2.4, 1.4, 1.1)
	z:krzyz("kw_roz", 0.4, 3.0, -0.4, 0.5, 0.7):krzyz("kw_biel", -1.4, 1.9, 1.2, 0.9, 0.7)
end
local GRZADKI = { { "kw_biel", "kw_roz" }, { "kw_roz", "kw_zloto" }, { "kw_zloto", "kw_fiolet" }, { "kw_fiolet", "kw_biel" } }
local function kwiaty(z, i)
	local g = GRZADKI[i]
	z:krzyz(g[1], -0.9, 0, 0.5, 0.3):krzyz(g[2], 1.1, 0, -0.5, 0.9):krzyz(g[1], 0.3, 0, 1.7, 1.3, 0.75):krzyz("kepa1", -1.2, 0, -1.2, 0.2):krzyz("kepa2", 1.6, 0, 1.2, 0.8)
end
local CZAPKI = { "m_czerw", "m_blekit", "d_zloto", "m_ziel", "m_fiolet", "m_pomar" }
local function lampa(z, i) -- latarnia, wys. ok. 11
	z:szesc("kamien1", -1.25, 1.25, 0, 0.75, -1.25, 1.25)
	z:szesc("m_grafit", -0.5, 0.5, 0.75, 8, -0.5, 0.5):szesc("m_biel", -0.625, 0.625, 3.5, 5.5, -0.625, 0.625, { bez = "" })
	z:szesc("m_grafit", -1.25, 1.25, 8, 8.5, -1.25, 1.25, { bez = "" })
	for _, x in { -1.25, 1 } do for _, q in { -1.25, 1 } do z:szesc("m_grafit", x, x + 0.25, 8.5, 10.5, q, q + 0.25, { bez = "dol gora" }) end end
	z:szesc(CZAPKI[i], -1.75, 1.75, 10.5, 11.25, -1.75, 1.75, { bez = "" }):szesc(CZAPKI[i], -1, 1, 11.25, 11.75, -1, 1)
	z.w = "swiatlo"
	z:szesc("m_biel", -0.95, 0.95, 8.5, 10.5, -0.95, 0.95, { bez = "dol gora" })
end

---------------------------------------------------------------- sklepy (x −10…10, z −6…6, przód w −Z)
local function sklep(z, st)
	z:szesc("deski", -10, 10, 0, 0.5, -4, 6)
	z:szesc(st.mur, -10, 10, 0.5, 10.5, 4, 6, { u = 2, bez = "dol gora" })
	for _, x in { -10, 8 } do -- boki z oknem
		z:szesc(st.mur, x, x + 2, 0.5, 3.5, -4, 4, { bez = "dol tyl" }):szesc(st.mur, x, x + 2, 8.5, 10.5, -4, 4, { bez = "tyl gora" }):szesc(st.mur, x, x + 2, 3.5, 8.5, -4, -2, { bez = "dol gora" })
	end
	for x = -8, 4, 4 do z:obszar(st.towar, CF(x + 2, 3.75, 3.94)) end
	for _, x in { -9, 9 } do
		z:szesc("kamien1", x - 1.25, x + 1.25, 0, 1, -7.25, -4.75, { u = x })
		for i = 0, 3 do z:szesc(if i % 2 == 0 then st.kol else "m_biel", x - 1, x + 1, 1 + 2.25 * i, 3.25 + 2.25 * i, -7, -5, { bez = "dol gora", u = x }) end
	end
	-- lada
	z:szesc(st.deska, -6, 6, 0, 3, -6, -4):szesc("d_biel", -6.25, 6.25, 3, 3.5, -6.25, -3.75, { bez = "", v = 3.5 })
	-- dach, daszek w pasy, falbana
	z:szesc({ bok = st.podest, gora = st.podest }, -10, 10, 10.5, 13, -6, 6, { bez = "", v = 1 }):szesc("d_biel", -10.25, 10.25, 13, 13.5, -6.25, 6.25, { bez = "", v = 1.5 })
	z:szesc(st.pasy, -10, 10, 9.75, 10.5, -8, -6, { bez = "tyl", u = 2 }):szesc(st.pasy, -10, 10, 9, 9.75, -10, -8, { bez = "tyl", u = 2 })
	for x = -8, 8, 4 do z:obraz(st.falbana, CF(x, 7.5, -9.98), { dwa = true }) end
	for _, x in { -10, 10 } do z:sciana("x", if x < 0 then -1 else 1, x, -10, -8, 8.25, 9, "m_biel") end
	-- szyld
	z:szesc("tablica", -8.5, 8.5, 10.5, 14, -8.5, -7.75, { bez = "" }):obszar(st.szyld, CF(0, 10.5, -8.53))
end
local function but(z) z:wytlocz("but", CF(0, 0, 0), 5) end
local function bramka(z)
	for _, x in { -8, 7 } do
		z:szesc("m_biel", x, x + 1, 0, 9, -3, -2):szesc("m_biel", x, x + 1, 0, 1, -2, 4)
		for i = 0, 3 do z:szesc("m_biel", x + 0.25, x + 0.75, 6.75 - 2.25 * i, 9 - 2.25 * i, -1.5 + 1.4 * i, -0.75 + 1.4 * i, { bez = "" }) end
	end
	z:szesc("m_biel", -8, 8, 9, 10, -3, -2, { bez = "" })
	for i = 0, 3 do z:szesc("siatka", -7, 7, 6.75 - 2.25 * i, 9 - 2.25 * i, -1 + 1.4 * i, 0.4 + 1.4 * i, { u = 1, v = 1 }) end -- siatka schodzi schodkami do tyłu
end
local function notatnik(z)
	z:szesc("d_blekit", -3.5, 3.5, 0, 10, 1, 1.5, { bez = "" }):szesc("kartki", -3, 3.25, 0.5, 9.5, -0.75, 1, { bez = "" }):szesc("m_blekit", -3.5, 3.5, 0, 10, -1.25, -0.75, { bez = "" })
	z:obszar("okladka", CF(0, 0, -1.28))
	for i = 0, 4 do z:szesc("d_zloto", 3, 4, 1 + 1.9 * i, 1.75 + 1.9 * i, -1.6, 1.85, { bez = "" }) end
	for i, c in { "m_czerw", "d_zloto", "m_ziel" } do z:szesc(c, -4.5, -3, 8.75 - 2.25 * i, 10.25 - 2.25 * i, 0, 0.5, { bez = "" }) end
end
local function olowek(z) z:wytlocz("olowek", CF(0, 0, 0), 2) end
local function pilka(z, r) -- piłka z małych sześcianów, promień r
	local LATY = {} -- sześć dużych łat na osiach i osiem małych w rogach: przy tak małych sześcianach prawdziwe pięciokąty robią szum
	for _, o in { V3(1, 0, 0), V3(0, 1, 0), V3(0, 0, 1) } do table.insert(LATY, { o, 0.905 }) table.insert(LATY, { -o, 0.905 }) end
	for _, a in { -1, 1 } do for _, b in { -1, 1 } do for _, c in { -1, 1 } do table.insert(LATY, { V3(a, b, c).Unit, 0.975 }) end end end
	local n = math.ceil(r * 2) / 2
	z:bryla(function(x, y, q)
		local p = V3(x, y, q)
		if p.Magnitude > r then return nil end
		for _, l in LATY do if l[1]:Dot(p.Unit) > l[2] then return "m_grafit" end end
		return "m_biel"
	end, -n, n, -n, n, -n, n, 0.5)
end

---------------------------------------------------------------- pomnik: złoty kotek z łapą na piłce, przód w −Z
local function pomnik(z)
	z:szesc(KAMIEN, -7, 7, 0, 1.5, -7, 7):szesc("d_fiolet", -5.5, 5.5, 1.5, 4, -5.5, 5.5, { v = 0 }):szesc("d_biel", -6, 6, 4, 4.5, -6, 6, { bez = "", v = 0.5 })
	z:obraz("lapa", CF(0, 1.6, -5.53), { skala = 0.75 })
	local BOK = { bok = "futro_pregi", gora = "futro", dol = "futro" }
	z:szesc(BOK, -3, 3, 4.5, 11, -1.5, 4):szesc("futro_jasne", -1.75, 1.75, 4.5, 10, -1.75, -1.5)
	for _, x in { -1, 1 } do z:szesc("futro_pregi", min(x * 3, x * 4.5), max(x * 3, x * 4.5), 4.5, 8, 0, 4) z:szesc("futro_jasne", min(x * 2.5, x * 4.75), max(x * 2.5, x * 4.75), 4.5, 5.5, -2.5, 0) end
	z:szesc("futro", -3, -1.25, 5.5, 10, -3.25, -1.5):szesc("futro_jasne", -3.25, -1, 4.5, 5.5, -3.75, -1.5) -- prawa łapa stoi
	z:szesc("futro", 1.25, 3, 7.75, 9.5, -4.5, -1.5, { bez = "" }):szesc("futro_jasne", 1, 3.25, 7.5, 9.75, -5.5, -4.5, { bez = "" }) -- lewa sięga na piłkę
	z:szesc("futro_pregi", -4.5, -3, 4.5, 6, 4, 7):szesc("futro_pregi", -4.5, -3, 6, 12, 5.5, 7):szesc("futro_jasne", -4.5, -3, 12, 13.5, 5.5, 7) -- ogon
	z:szesc(BOK, -6, 6, 11, 21, -5, 3, { bez = "przod" }):obszar("buzia", CF(0, 11, -5))
	for _, x in { -1, 1 } do -- uszy schodkami
		for i, q in { { 2.5, 6 }, { 3.5, 6 }, { 4.5, 6 } } do z:szesc("futro_pregi", min(x * q[1], x * q[2]), max(x * q[1], x * q[2]), 19.75 + 1.25 * i, 21 + 1.25 * i, -2.5, 0) end
		z:sciana("z", -1, -2.53, min(x * 3.5, x * 5.25), max(x * 3.5, x * 5.25), 21, 23, "p6")
	end
end

---------------------------------------------------------------- zagroda (układ zagrody: wejście w −Z na z = 0), wymiary z LobbyDane
local ZG = D.ZAGRODY[1]
local ZA, ZB, ZW = ZG.szer / 2, ZG.gl, D.WEJSCIE / 2
local function zagroda(z, i)
	local deska = "z" .. i
	z:sciana("y", 1, 0, -ZA, ZA, 0, ZB, "p" .. i)
	local function slupek(x, q) z:szesc("d_biel", x - 0.5, x + 0.5, 0, 3.5, q - 0.5, q + 0.5, { u = x - 0.5 }):szesc(deska, x - 0.625, x + 0.625, 3.5, 4, q - 0.625, q + 0.625, { bez = "" }) end
	local function zerdzie(x0, x1, q0, q1) for _, y in { 0.75, 2.25 } do z:szesc(deska, x0, x1, y, y + 1, q0, q1, { bez = "", v = y }) end end
	for _, x in { -1, 1 } do
		local bx = x * (ZA - 0.5)
		zerdzie(bx - 0.25, bx + 0.25, 0.5, ZB - 0.5)
		for q = 0, 6 do slupek(bx, 0.5 + (ZB - 1) * q / 6) end
		if ZA - ZW > 2.5 then
			zerdzie(min(x * (ZW + 2), bx), max(x * (ZW + 2), bx), 0.25, 0.75)
			-- słup bramy
			z:szesc("kamien1", min(x * (ZW - 0.25), x * (ZW + 2.25)), max(x * (ZW - 0.25), x * (ZW + 2.25)), 0, 1, -1.25, 1.25, { u = 1 })
			z:szesc(deska, min(x * ZW, x * (ZW + 2)), max(x * ZW, x * (ZW + 2)), 1, 8.5, -1, 1)
		end
	end
	zerdzie(-ZA + 0.5, ZA - 0.5, ZB - 0.75, ZB - 0.25)
	for q = 1, 4 do slupek(-ZA + 0.5 + (2 * ZA - 1) * q / 5, ZB - 0.5) end
end
local function brama(z, i) -- szyld z kocimi uszami; napis dokłada M.nowe
	local deska, n = "z" .. i, ZW + 2
	z:szesc(deska, -n, n, 8.5, 13.5, -0.75, 0.75, { bez = "", v = 0.5 })
	for _, q in { -1, 1 } do z:sciana("z", q, q * 0.78, -4.75, 4.75, 9, 13, "m_atrament") end
	for _, x in { -1, 1 } do
		for e = 0, 2 do z:szesc(deska, min(x * (n - 3 + e), x * n), max(x * (n - 3 + e), x * n), 13.5 + 0.75 * e, 14.25 + 0.75 * e, -0.75, 0.75) end
	end
	z:szesc(deska, -2.25, 2.25, 13.5, 16.75, -0.75, 0.75, { v = 1.5 })
	z:obraz("lapa", CF(0, 13.6, -0.78), { n = V3(0, 1, 0) }):obraz("lapa", CF(0, 13.6, 0.78) * KAT(0, pi, 0)) -- przód bramy jest w cieniu: światło z góry zostawia łapkę białą
end

---------------------------------------------------------------- kręgi na ziemi
local RK = 4.9
local function krag(z, tex, znak)
	z:naZiemi(tex, function(x, q) return x * x + q * q < 4.2 ^ 2 end, -5, 5, -5, 5, 0.03)
	local lapa = znak == "lapa2" -- odcisk palcami ku ladzie, strzałka w −Z
	z:obraz(znak, CF(0, 0.06, 0) * KAT(0, if lapa then 0 else pi, 0) * KAT(pi / 2, 0, 0) * CF(0, if lapa then -3.25 else -2.75, 0), { n = V3(0, 1, 0), skala = if lapa then 1 else 1.7 })
	z.w = "obrecz"
	z:naZiemi("m_biel", function(x, q) local r = x * x + q * q return r < RK ^ 2 and r > 4.2 ^ 2 end, -5, 5, -5, 5, 0.03)
end
local function zaslona(w) -- ściana światła nad brzegiem kręgu: schodki w planie i cztery stopnie jasności
	local cw, o = { { 5, 2 }, { 4, 2 }, { 4, 3 }, { 3, 3 }, { 3, 4 }, { 2, 4 }, { 2, 5 } }, {}
	for q = 0, 3 do
		local c, s = ({ 1, 0, -1, 0 })[q + 1], ({ 0, 1, 0, -1 })[q + 1]
		for _, p in cw do table.insert(o, V3((p[1] * c - p[2] * s) * 0.96, 0, (p[1] * s + p[2] * c) * 0.96)) end
	end
	table.insert(o, o[1])
	local s = w("swiatlo", SWIATLO, NEON, 0.02)
	for i, a in { 0.52, 0.34, 0.18, 0.07 } do
		local d, g = {}, {}
		for e, p in o do d[e], g[e] = p + V3(0, 0.05 + 0.75 * (i - 1), 0), p + V3(0, 0.05 + 0.75 * i, 0) end
		s:krycie(a, a):plachta(CF(), { d, g })
	end
end

---------------------------------------------------------------- dookoła placu: pagórki, chmury, balony
local SKARPA, GRUNT = { gora = { "trawa1_0", "trawa2_0", "trawa3_0", "laka1" }, bok = "skarpa" }, { gora = "trawa1_0", bok = "zbocze" }
local function pagorek(z, w)
	local function h(x, q)
		local r = sqrt(x * x + q * q * 1.25) * (1 + 0.10 * sin(math.atan2(q, x) * 3 + w))
		return 4 * floor(6.4 * max(0, 1 - (r / 28) ^ 1.7) + 0.5)
	end
	z:bryla(function(x, y, q)
		local g = h(x, q)
		return if y > g then nil elseif y > g - 4 then SKARPA else GRUNT
	end, -28, 28, 4, 28, -24, 24, 4)
end
local function chmura(z)
	local PUCH = { bok = "chmura", gora = "m_biel", dol = "chmura_dol" }
	z:bryla(function(x, y, q)
		for _, c in { { 0, 3, 0, 4.4, 3.4 }, { -4, 2, 0.4, 3.2, 2.2 }, { 4.2, 2, -0.3, 3.4, 2.6 } } do
			if ((x / 2 - c[1]) / c[4]) ^ 2 + ((y / 2 - c[2]) / c[5]) ^ 2 + ((q / 2 - c[3]) / (c[4] * 0.8)) ^ 2 < 1 then return PUCH end
		end
		return nil
	end, -16, 16, 0, 12, -8, 8, 4)
end
local function balon(z)
	z:bryla(function(x, y, q)
		local r = if y > 10 then 9 * sqrt(max(0, 1 - ((y - 10) / 10.5) ^ 2)) else 3 + 6 * max(0, y / 10) ^ 0.7
		if sqrt(x * x + q * q) > r then return nil end
		if y < 2 then return "d_zloto" end
		if y > 8 and y < 12 then return "d_zloto" end
		return ({ "m_czerw", "m_biel", "m_blekit", "m_biel" })[floor((math.atan2(q, x) / TAU + 1) * 8 + 0.5) % 4 + 1]
	end, -10, 10, 0, 22, -10, 10, 2)
	for _, x in { -1.75, 1.5 } do for _, q in { -1.75, 1.5 } do z:szesc("deski", x, x + 0.25, -5, 0, q, q + 0.25, { bez = "dol gora" }) end end
	z:szesc({ bok = "kosz", gora = "deski", dol = "kosz" }, -2, 2, -8.5, -5, -2, 2, { bez = "" })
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
	buty = { kol = "m_czerw", deska = "d_czerw", mur = "d_morski", podest = "d_zloto", pasy = "pasy_czerw", falbana = "falbana_czerw", towar = "towar_buty", szyld = "sz_buty" },
	bramki = { kol = "m_ziel", deska = "d_ziel", mur = "d_krem", podest = "d_krem", pasy = "pasy_ziel", falbana = "falbana_ziel", towar = "towar_bramki", szyld = "sz_bramki" },
	notatniki = { kol = "m_blekit", deska = "d_blekit", mur = "d_fiolet", podest = "d_fiolet", pasy = "pasy_blekit", falbana = "falbana_blekit", towar = "towar_notatniki", szyld = "sz_notatniki" },
}
local function czcionka(t) t.Font = Enum.Font.Arcade return t end
function M.nowe(rodzic)
	local dom = Instance.new("Folder")
	dom.Name = "LobbyPiksele"
	Swiat.postaw(rodzic)
	local s = setmetatable({ dom = dom, rodzic = rodzic, ruch = {}, koty = {}, tabl = {}, neony = {}, odlacz = {}, czesci = {}, gui = {}, wzory = {} }, M)
	local k = B.klocki(dom, nil, Swiat.lobby, nil, s.wzory)
	s.kl = k
	table.insert(s.odlacz, Swiat.dodaj({ cz = k.cz, cf = k.cf, uklad = Swiat.lobby })) -- od razu, bo świat może się przesunąć w trakcie budowy
	local daj, wz = k.daj, Pi.budowa(s.wzory)
	local function rusza(o, f) table.insert(s.ruch, { cz = o.cz, f = f }) end -- f(t) → CFrame w układzie lobby

	-- co stoi na ziemi, zostawia na niej cień; cień jest w polach ziemi, więc najpierw lista rzeczy
	local ROSLINY = {} -- { wzór, x, z, obrót w ćwiartkach, cień }
	local function posadz(n, x, z, obr, r) table.insert(ROSLINY, { n, x, z, obr or 0, r }) end
	local przodZ, tylZ = ZG.cf.Z - ZG.gl / 2, ZG.cf.Z + ZG.gl / 2
	for i = 1, #D.ZAGRODY - 1 do -- w przerwach między zagrodami
		local x = (D.ZAGRODY[i].cf.X + D.ZAGRODY[i + 1].cf.X) / 2
		posadz("lampa" .. (i % 6 + 1), x, przodZ + 1, 0, 1.8)
		posadz("krzak", x, przodZ + 7, i, 3)
		posadz("kwiaty" .. (i % 4 + 1), x, przodZ + 13, i, 2)
		posadz(if i % 2 == 0 then "choinka" else "drzewo", x, tylZ + 1, i, 3.6)
	end
	for _, x in { -1, 1 } do
		for i, z in { -14, 4, 22, 38 } do
			posadz("lampa" .. ((i + (if x > 0 then 3 else 0)) % 6 + 1), x * 70.5, z, 0, 1.8)
			if i < 4 then
				posadz(if i % 2 == 0 then "krzak" else "kwiaty" .. (i % 4 + 1), x * 70.5, z + 6, i, 2.6)
				posadz(if i % 2 == 0 then "kwiaty" .. ((i + 1) % 4 + 1) else "krzak", x * 70.5, z + 12, i + 1, 2.6)
			end
		end
		-- za sklepami i przy wejściu na łąkę: tu nikt nie wchodzi
		for i, q in { { 31, -42, "sad" }, { 70, -42, "choinka" }, { 50, -45, "drzewo" } } do posadz(q[3], x * q[1], q[2], i, 5) end
		posadz("krzak", x * 27.6, -38, 1, 3)
		posadz(if x < 0 then "kwiaty2" else "kwiaty4", x * 25.6, -34.4, 0, 2)
		posadz(if x < 0 then "lampa1" else "lampa2", x * 17, -36, 0, 1.8)
	end
	table.clear(cienie)
	for _, q in D.SKLEPY do table.insert(cienie, { q.cf * CF(0, 0, -1), 10, 7, 5, 0.42 }) end
	table.insert(cienie, { D.POMNIK, 5, 5, 5, 0.42 })
	for _, q in ROSLINY do table.insert(cienie, { CF(q[2], 0, q[3]), q[5] * 0.35, q[5] * 0.35, q[5], 0.36 }) end
	for _, g in D.ZAGRODY do table.insert(cienie, { g.cf, g.szer / 2, g.gl / 2, 2.6, 0.24 }) end
	for _, x in { -1, 1 } do table.insert(cienie, { CF(x * (D.HX + 10), 0, 10), 10, 90, 4, 0.34 }) end

	-- wzory
	local PLASKO = { cien = { 1, 1, 1 } }
	wz("ziemia", ziemia, PLASKO)
	wz("linie", linie, PLASKO)
	for i = 1, 2 do wz("mur" .. i, function(z) mur(z, i) end, { cien = { 0.80, 1, 6 } }) end
	wz("baszta", wieza)
	for i, n in { "drzewo", "sad", "choinka" } do wz(n, function(z) drzewo(z, i) end, { cien = { 0.78, 1, 14 } }) end
	wz("krzak", krzak, { cien = { 0.78, 1, 3.4 } })
	for i = 1, 4 do wz("kwiaty" .. i, function(z) kwiaty(z, i) end, { cien = { 0.85, 1, 2 } }) end
	for i = 1, 6 do wz("lampa" .. i, function(z) lampa(z, i) end, { barwy = { swiatlo = { RGB(255, 226, 150), NEON } } }) end
	for id, st in STROJE do wz("sklep_" .. id, function(z) sklep(z, st) end, { cien = { 0.80, 1, 5 } }) end
	for n, f in { but = but, bramka = bramka, notatnik = notatnik, olowek = olowek } do wz(n, f, { cien = { 0.90, 1, 4 } }) end
	wz("pomnik", pomnik, { cien = { 0.82, 1, 6 } })
	wz("pilka", function(z) pilka(z, 2.35) end, PLASKO)
	for i = 1, #D.ZAGRODY do
		wz("zagroda" .. i, function(z) zagroda(z, i) end, { cien = { 0.88, 1, 2.5 } })
		wz("brama" .. i, function(z) brama(z, i) end, PLASKO)
	end
	local OBRECZ = { cien = { 1, 1, 1 }, barwy = { obrecz = { SWIATLO, NEON } } }
	for id, st in STROJE do wz("krag_" .. id, function(z) krag(z, st.kol, "lapa2") end, OBRECZ) end
	wz("ulepsz", function(z) krag(z, "m_pomar", "strzalka") end, OBRECZ)
	k.wzor("zaslona", zaslona)
	for i = 1, 2 do wz("pagorek" .. i, function(z) pagorek(z, i * 2) end, { cien = { 0.86, 1, 14 } }) end
	wz("chmura", chmura, { cien = { 0.95, 1, 6 }, spod = 1, zGory = true })
	wz("balon", balon, { cien = { 0.88, 1, 10 }, spod = 0.85 })
	for n, f in { czapka = czapka, opaska = opaska, biret = biret } do k.wzor(n, f) end
	-- kępy trawy i pojedyncze kwiaty w wolnych miejscach, jedną siatką
	wz("kepy", function(z)
		local ile = 0
		for i = 1, 900 do
			local x, w = (los(i, 1, 5) * 2 - 1) * 70, ZP + 2 + los(i, 2, 7) * (D.TYL - ZP - 6)
			local ok = ile < 95
			if ok then for _, d in { { 0, 0 }, { 1.6, 0 }, { -1.6, 0 }, { 0, 1.6 }, { 0, -1.6 } } do if rodzaj(x + d[1], w + d[2]) ~= "trawa" then ok = false end end end
			if ok then for _, q in ROSLINY do if (q[2] - x) ^ 2 + (q[3] - w) ^ 2 < 8 then ok = false end end end
			if ok then for _, q in D.SKLEPY do local p = q.cf:PointToObjectSpace(V3(x, 0, w)) if abs(p.X) < 12 and abs(p.Z) < 9 then ok = false end end end
			if ok then
				ile += 1
				local r = los(i, 3, 3)
				z:krzyz(if r > 0.9 then "kw_biel" elseif r > 0.82 then "kw_roz" elseif r > 0.74 then "kw_zloto" elseif r > 0.4 then "kepa1" else "kepa2", x, Y0, w, los(i, 4, 1) * pi, if r > 0.74 then 0.7 else 1)
			end
		end
	end, { cien = { 0.92, 1, 1.5 } })

	-- ziemia pod spodem, pasek trawy na styku z łąką, płyta z pól
	local TYL = D.TYL + 8
	k.b(V3(230, 3, TYL - WEJSCIE), ZIEMIA, CF(0, -1.9, (TYL + WEJSCIE) / 2))
	k.b(V3(2 * D.HX, 0.4, ZP - WEJSCIE), ZIEMIA, CF(0, Y0 - 0.2, (ZP + WEJSCIE) / 2))
	daj("ziemia", CF())
	daj("linie", CF())
	daj("kepy", CF())
	wz("start", function(z) z:obraz("lapa2", CF(D.START) * KAT(0, pi, 0) * KAT(pi / 2, 0, 0) * CF(0, -3.25, 0), { n = V3(0, 1, 0) }) end, PLASKO)
	daj("start", CF())
	-- ściany: odcinki po 20 studów; gdy kamera wyjdzie za ścianę, odcinek na linii do kotka robi się przezroczysty
	local function sciana(x, z, kat, i, wzdluzX)
		local cz = daj("mur" .. (i % 2 + 1), CF(x, 0, z) * KAT(0, kat, 0)).cz
		local p = (CF(x, 0, z) * KAT(0, kat, 0) * CF(0, 0, 1.4)).Position
		local r = V3(if wzdluzX then 13 else 1.8, 0, if wzdluzX then 1.8 else 13)
		Swiat.zaslona(cz, { { p - r - V3(0, 1, 0), p + r + V3(0, 9, 0) } })
	end
	for _, x in { -1, 1 } do
		for i = 0, 5 do sciana(x * D.HX, WEJSCIE + 10 + 20 * i, x * pi / 2, i + (if x > 0 then 1 else 0), false) end
		daj("baszta", CF(x * (D.HX + 1), 0, D.TYL + 1))
	end
	for i = 0, 6 do sciana(-60 + 20 * i, D.TYL, 0, i, true) end

	-- sklepy: cały robi się przezroczysty, gdy zasłania kotka
	local RZEZBY = {
		buty = function(b) daj("but", b) end,
		bramki = function(b)
			daj("bramka", b)
			local pc = b * CF(-3.0, 2.4, -4.0)
			rusza(daj("pilka", pc), function(t) return pc * CF(0, 1.5 * abs(sin(t * 2.2)), 0) * KAT(t * 0.8, 0, t * 0.5) end)
		end,
		notatniki = function(b)
			daj("notatnik", b * CF(1.4, 0, 0))
			local oc = b * CF(-6.6, 0.2, -1.2) * KAT(0, 0.3, 0.14)
			rusza(daj("olowek", oc), function(t) return oc * CF(0, 0.35 * abs(sin(t * 1.6)), 0) * KAT(0, 0.3 * sin(t * 0.8), 0) end)
		end,
	}
	for id in STROJE do
		local q = D.SKLEPY[id]
		s.gui[id] = {}
		s.czesci[id] = k.zbierz(function()
			daj("sklep_" .. id, q.cf)
			RZEZBY[id](q.cf * CF(0, 13.5, 0))
		end)
		local p = q.cf.Position
		local function r(x, y, z) return p + V3(x, y, z) end
		Swiat.zaslona(s.czesci[id], { { r(-11, 0, -8), r(11, 13.5, 8) }, { r(-9, 13.5, -5), r(9, 25, 5) } })
		local kc = CF(q.p) * q.cf.Rotation
		local kr = daj("krag_" .. id, kc)
		daj("zaslona", kc)
		table.insert(s.neony, { p = kr.obrecz, f = q.p.X })
	end
	K.zaslona(daj("pomnik", D.POMNIK).cz, D.POMNIK.Position, 6, 23, 6)
	K.zaslona(daj("pilka", D.POMNIK * CF(3.2, 4.5 + 2.35, -4.0) * KAT(0, 0.6, 0)).cz, D.POMNIK.Position, 6, 23, 6)

	-- zagrody
	for i, z in D.ZAGRODY do
		local przod = z.cf * CF(0, 0, -z.gl / 2)
		daj("zagroda" .. i, przod)
		local cz = daj("brama" .. i, przod).cz
		local t = k.b(V3(9, 3.75, 1.6), ATRAMENT, przod * CF(0, 11, 0), nil, nil, 1) -- niewidoczna, niesie tylko napis
		s.tabl[i] = { czcionka(B.napis(t, Enum.NormalId.Front, "", BIEL, 0.92)), czcionka(B.napis(t, Enum.NormalId.Back, "", BIEL, 0.92)) }
		K.zaslona(cz, z.tabliczka.Position + V3(0, 8, 1), 6, 6.5, 1, { s.tabl[i][1].Parent, s.tabl[i][2].Parent })
		s:tabliczka(i, nil)
	end
	local WYSOKIE = { drzewo = { 5.4, 16 }, sad = { 5.4, 16 }, choinka = { 5.4, 19 } }
	for _, q in ROSLINY do
		local mala = WYSOKIE[q[1]] and abs(q[2]) < 60 and q[3] > 0 -- między zagrodami jest ciasno
		local sk = if mala then 0.62 else 1
		local cz = daj(q[1], CF(q[2], Y0, q[3]) * KAT(0, q[4] * pi / 2, 0), if mala then sk else nil).cz
		local w = WYSOKIE[q[1]]
		if w then K.zaslona(cz, V3(q[2], 0, q[3]), w[1] * sk, w[2], w[1] * sk) end
	end

	-- krąg ulepszania: jeden, przestawiany pod zagrodę gracza
	s.krag = { od = #k.cz + 1, o = daj("ulepsz", CF(0, -50, 0)) }
	for _, p in daj("zaslona", CF(0, -50, 0)).cz do table.insert(s.krag.o.cz, p) end
	for _, p in s.krag.o.cz do p.Parent = nil end
	table.insert(s.neony, { p = s.krag.o.obrecz, f = 0 })

	-- dookoła: pagórki z drzewami za ścianami, chmury, balony
	for i, q in { { -116, 34, 1 }, { -120, -22, 2 }, { 114, 20, 2 }, { 120, -34, 1 }, { -66, 122, 2 }, { 22, 130, 1 }, { 88, 116, 2 } } do
		local cf = CF(q[1], -8 + 4 * (i % 2), q[2]) * KAT(0, i * pi / 2, 0)
		daj("pagorek" .. q[3], cf)
		daj(({ "drzewo", "choinka", "sad" })[i % 3 + 1], cf * CF(if i % 2 == 0 then 2 else -2, 24, 2))
		daj(({ "choinka", "sad", "drzewo" })[i % 3 + 1], cf * CF(if i % 2 == 0 then -14 else 14, 16, -2))
	end
	for i, q in { { -130, 40, 70, 2 }, { 136, 46, 30, 2 }, { -60, 52, 170, 2.5 }, { 66, 44, 176, 2.5 }, { -168, 62, -20, 2.5 }, { 172, 66, -60, 2.5 }, { 4, 70, 210, 3 } } do
		daj("chmura", CF(q[1], q[2], q[3]) * KAT(0, floor(i % 4) * pi / 2, 0), q[4])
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
function M:tabliczka(nr, tekst) -- wolna zagroda: dwa krótkie wiersze, żeby litery miały piksele wielkości tych w teksturach
	for _, n in self.tabl[nr] do
		n.Text = tekst or "FREE\nSPOT"
		n.TextTransparency = if tekst then 0 else 0.2
	end
end
function M:usun()
	Stary.usun(self)
	Pi.zwolnij(self.wzory)
end
return M
