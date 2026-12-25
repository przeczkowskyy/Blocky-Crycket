--!optimize 2
-- PLAC Z KLOCKÓW W PIXEL ARCIE: ten sam plac co Lobby.luau (miejsca i kolizje z LobbyDane), zbudowany z klocków, a każda ścianka klocka ma skórę z pikseli.
-- Bryły, skóry i zasady barw są w Mieszanka.luau, obrazki w atlasie + MieszankaAtlas.luau (rysuje je narzedzia/mieszanka_atlas.py); placami przełącza Plac.luau.
--   Te same funkcje co w Lobby: nowe(rodzic), s:ustaw(t, dt, { gracz }), s:mojaZagroda(nr), s:pokaz(tak), s:tabliczka(nr, tekst), s:usun(), BARWY_ZAGROD
-- Siatka: pole 2 study = 8 pikseli, płytka 0.75 studa = 3 piksele. Ziemia jest płaska i spokojna, prawdziwe wypustki stoją tam, gdzie widać je z boku albo na tle nieba.
local Stary = require(script.Parent:WaitForChild("Lobby")) -- sprzedawcy zostają ci sami i chodzą tym samym kodem
local D = require(script.Parent.LobbyDane)
local Swiat = require(script.Parent.Swiat)
local Mi = require(script.Parent:WaitForChild("Mieszanka"))
local Strefy = script.Parent:WaitForChild("Strefy")
local B = require(Strefy:WaitForChild("Bryly"))
local K = require(Strefy:WaitForChild("Korytarz"))
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, pi, abs, max, min, floor, sqrt = math.sin, math.pi, math.abs, math.max, math.min, math.floor, math.sqrt
local TAU, los, NEON, P, W, S = 2 * pi, Mi.los, B.NEON, Mi.P, Mi.W, Mi.B -- S: barwy klocków ze skórą
local BIEL, ATRAMENT, SWIATLO = RGB(255, 252, 244), RGB(62, 40, 120), RGB(255, 214, 110)
local ZIEMIA = RGB(112, 200, 84) -- trawa łąki obok; to samo ma tło płyty w atlasie
local WESOLE = { S.czerw, S.blekit, S.zloto, S.ziel, S.fiolet, S.pomar }
local M = {}
M.__index = M
M.BARWY_ZAGROD = Stary.BARWY_ZAGROD
-- co klatkę, krąg ulepszania i sprzedawcy: dokładnie ten sam kod co na starym placu
for _, n in { "ustaw", "pokaz", "mojaZagroda", "_sprzedawcy", "_kot", "_ruchy" } do M[n] = Stary[n] end

local WEJSCIE = D.Z[1] + D.OD -- tu zaczyna się łąka
local ZP = WEJSCIE + 4 -- tu zaczynają się płytki placu; wcześniej kończą się schodkami na gładkiej trawie łąki
local HX = 76 -- płyta sięga trochę pod ściany (D.HX = 73)
local Y0 = -0.05 -- ziemia razem z liniami boiska

---------------------------------------------------------------- ziemia
local BO = { x0 = -46, x1 = 46, z0 = -14, z1 = 30 } -- boisko do treningu
local KOLA = { { 0, 8 }, { -27, 4.5 }, { 27, 4.5 } } -- { x, promień }: w środku zaczyna gracz, po bokach ćwiczą goście
local FURTKA = { x = D.PLOT.wejscie[1] + 0.6, z = D.Z[1] + D.PLOT.z1 } -- koniec płotu łąki przy wejściu z placu
local PRZERWA = D.ZAGRODY[2].cf.X - D.ZAGRODY[1].cf.X - D.ZAGRODY[1].szer -- między płotami dwóch zagród
local cienie = {} -- { cf, pół x, pół z, rozmycie, siła }: cień rzeczy na ziemi, schodkami po 1 studzie
local function cien(x, z, lista)
	local j = 1
	for _, c in lista do
		local p = c[1]:PointToObjectSpace(V3(x, 0, z))
		local a, b = max(0, abs(p.X) - c[2]), max(0, abs(p.Z) - c[3])
		local d = sqrt(a * a + b * b) / c[4]
		if d < 1 then j *= 1 - c[5] * (1 - d * d * (3 - 2 * d)) end
	end
	return j
end
local function rodzaj(x, z) -- co leży w tym miejscu (środek pola klocka)
	for _, g in D.ZAGRODY do
		local p = g.cf:PointToObjectSpace(V3(x, 0, z))
		if abs(p.X) < g.szer / 2 and abs(p.Z) < g.gl / 2 then return nil end -- pod zagrodami leży ich własna podłoga
		if abs(p.X) <= D.WEJSCIE / 2 and p.Z < 0 and p.Z > -g.gl / 2 - 6 then return "bruk" end
	end
	if x > BO.x0 and x < BO.x1 and z > BO.z0 and z < BO.z1 then return if math.clamp(floor((z - BO.z0 - 2) / 8), 0, 4) % 2 == 0 then "pasA" else "pasB" end -- pięć pasów, skrajne szersze o 2 study
	if abs(x) < 14 and z < BO.z0 then return "bruk" end
	if z > -24 and z < -16 and abs(x) < 60 then return "bruk" end
	for _, s in D.SKLEPY do
		local p = s.cf:PointToObjectSpace(V3(x, 0, z))
		if ((V3(x, 0, z) - s.p) * V3(1, 0, 1)).Magnitude < 7.4 or (abs(p.X) < 7 and p.Z < 0 and p.Z > -11) then return "bruk" end
	end
	if ((V3(x, 0, z) - D.POMNIK.Position) * V3(1, 0, 1)).Magnitude < 10.5 then return "bruk" end
	return "trawa"
end
local function linia(x, z) -- co jest namalowane na murawie: linie szerokie na 1 stud, łuki schodkami po pół studa
	if x < BO.x0 or x > BO.x1 or z < BO.z0 or z > BO.z1 then return nil end
	if min(x - BO.x0, BO.x1 - x, z - BO.z0, BO.z1 - z) < 1 then return "linia" end
	local w = z - D.START.Z
	for i, k in KOLA do
		local r = sqrt((x - k[1]) ^ 2 + w * w)
		if r < k[2] then return if r > k[2] - 1 then "linia" elseif i == 1 then "srodek" else nil end
	end
	return if abs(w) < 0.5 then "linia" else nil
end
local BIALA, SRODEK = RGB(255, 255, 255), RGB(172, 214, 205) -- SRODEK: przyciemnia pas murawy w kole
local namalowane = {} -- prostokąty linii: ziemia zostawia pod nimi puste miejsca, więc linie leżą w jej płaszczyźnie i nic się nie nakłada
local function linie(z)
	for _, q in namalowane do z:gladz(BIALA, q[1], q[2], q[3], q[4], Y0) end
end
local function ziemia(z)
	table.clear(namalowane)
	-- pola co 4 study (tyle ma obrazek); tam, gdzie biegnie linia, dzielą się na kratki 0.5 studa, a na styku cienia albo ścieżki na kratki 1 stud
	local WKOLE = { "pasB", SRODEK }
	local spis = {} -- ten sam obrazek i jasność to ten sam wpis, więc kratki sklejają się po wpisie
	local function wpis(tex, j, s)
		local n = tex .. s .. "|" .. j
		local w = spis[n]
		if not w then
			w = { tex, if s == 0 then j else RGB(255 * j * (1 - 0.075 * s), 255 * j * (1 - 0.06 * s), 255 * j * (1 - 0.04 * s)) } -- cień idzie w stronę fioletu
			spis[n] = w
		end
		return w
	end
	local function kladz(r, x0, x1, z0, z1)
		if r == "linia" then table.insert(namalowane, { x0, x1, z0, z1 }) else z:sciana("y", 1, Y0, x0, x1, z0, z1, r[1], 0, 0, r[2]) end
	end
	for a = -HX, HX - 4, 4 do
		for b = ZP, D.TYL - 1, 4 do
			Mi.oddech()
			local kwiat = los(a, b, 9) > 0.97 and "laka" .. (if los(b, a, 2) > 0.5 then 1 else 2) or nil
			local odm = { trawa = if los(a, b, 1) > 0.90 then "trawa3" elseif los(a, b, 1) > 0.76 then "trawa2" else "trawa1", bruk = "bruk" .. 1 + floor(los(a, b, 2) * 2) }
			local jas = 0.96 + 0.04 * floor(los(floor((a + 8 * (floor(b / 8) % 2)) / 16), floor(b / 8), 3) * 3) / 2 -- płyty 8 × 4 pola, każda w trochę innym odcieniu
			local cieniePola = {} -- tylko te, które sięgają tego pola
			for _, q in cienie do
				local dx, dz = abs(q[1].X - a - 2), abs(q[1].Z - b - 2)
				local zas = max(q[2], q[3]) * 1.5 + q[4] + 3
				if dx < zas and dz < zas then table.insert(cieniePola, q) end
			end
			local n, znaki = 4, {}
			if a < BO.x1 and a + 4 > BO.x0 and b < BO.z1 and b + 4 > BO.z0 then
				for q = 0, 7 do for i = 0, 7 do
					local l = linia(a + (i + 0.5) / 2, b + (q + 0.5) / 2)
					if l then n, znaki[i + q * 8] = 8, l end
				end end
			end
			local c = 4 / n
			local rp, pole, caly = {}, {}, true
			for q = 0, 1 do for i = 0, 1 do rp[i + q * 2] = rodzaj(a + 1 + 2 * i, b + 1 + 2 * q) or false end end
			for q = 0, n - 1 do
				for i = 0, n - 1 do
					local r = znaki[i + q * n]
					if r == "srodek" then r = WKOLE
					elseif not r then
						r = rp[floor(i * c / 2) + floor(q * c / 2) * 2]
						if r == "pasA" or r == "pasB" then r = wpis(r, 1, 0)
						elseif r then
							local s = if #cieniePola == 0 then 0 else math.clamp(math.round((1 - cien(a + (i + 0.5) * c, b + (q + 0.5) * c, cieniePola)) / 0.42 * 4), 0, 4)
							r = wpis(if r == "trawa" and kwiat and s == 0 then kwiat else odm[r], jas, s)
						end
					end
					pole[i + q * n] = r or nil
					if r ~= pole[0] then caly = false end
				end
			end
			if caly then
				if pole[0] then kladz(pole[0], a, a + 4, b, b + 4) end
			else
				for q = 0, n - 1 do
					for i = 0, n - 1 do
						local r = pole[i + q * n]
						if r then
							local e, g = 1, 1
							while i + e < n and pole[i + e + q * n] == r do e += 1 end
							while q + g < n do
								local ok = true
								for m = 0, e - 1 do if pole[i + m + (q + g) * n] ~= r then ok = false break end end
								if not ok then break end
								g += 1
							end
							for m = 0, e - 1 do for w = 0, g - 1 do pole[i + m + (q + w) * n] = nil end end
							kladz(r, a + i * c, a + (i + e) * c, b + q * c, b + (q + g) * c)
						end
					end
				end
			end
		end
	end
	-- przejście w łąkę: płytki kończą się schodkami, a między nimi leży gładka trawa w barwie łąki. Wszystko w jednej płaszczyźnie, tuż nad falistym
	-- brzegiem łąki i bez ścianek od przodu, więc nic nie rzuca kreski i nic się nie mieni.
	local y, od, dl0, tex0 = Y0 + 0.04, -HX, nil, nil
	for i = -HX / P, HX / P do
		local x = (i + 0.5) * P
		local dl, tex
		if x < HX then
			if abs(x) < 14 then dl, tex = if abs(x) < 6 then 4 elseif abs(x) < 10 then 3 else 1, "bruk1"
			else dl, tex = 2 * floor(los(floor(i / 2), 5, 1) * 3), if los(floor(i / 2), 3, 8) > 0.6 then "trawa3" else "trawa1" end
		end
		if dl ~= dl0 or tex ~= tex0 then
			local x1 = i * P
			if dl0 and x1 > od then
				if dl0 > 0 then z:sciana("y", 1, y, od, x1, ZP - dl0, ZP, tex0, 0, 0) end
				z.w = "laka"
				z:gladz(BIALA, od, x1, WEJSCIE - 1.4, ZP - dl0, y)
				z.w = ""
			end
			od, dl0, tex0 = x1, dl, tex
		end
	end
end

---------------------------------------------------------------- ściany i zieleń
local KWIATEK = { ".FF.", "FYYF", "FYYF", ".FF." } -- kwiat z małych klocków, 2 × 2 study
local PLATKI = { RGB(255, 252, 244), RGB(255, 128, 176), RGB(255, 206, 76), RGB(150, 112, 244) }
local function kwiatek(z, i, cf, sk)
	i = (i - 1) % 4 + 1
	z:mozaika(KWIATEK, { F = PLATKI[i], Y = if i == 3 then RGB(255, 138, 60) else RGB(255, 200, 64) }, cf, { gr = 0.5, wyp = "Y", m = sk })
end
local function mur(z, w) -- 10 pól = 20 studów, przód w −Z: żywopłot z klocków na kamiennym murku; ciemny dół, jasny wierzch
	local GARBY = { { 0, 1, 1, 0, 0, 0, 1, 1, 0, 0 }, { 1, 1, 0, 0, 0, 1, 0, 0, 1, 1 } }
	z:bryla(function(x, y)
		if y < 3 then return S.kamien end
		if y < 9 then return S.lisc end
		return if y < 9 + (if GARBY[w][floor(x) + 6] == 1 then 3 else 1) then S.lisc2 else nil
	end, -5, 5, 0, 12, 0, 2, { wzdluz = "x" })
	for i, q in { { -8, 3.0 }, { -4, 4.75 }, { 1, 3.0 }, { 5, 4.75 }, { 8.5, 2.75 } } do kwiatek(z, i + w, CF(q[1], q[2], 0)) end
end
local function wieza(z) -- narożna baszta, 4 × 4 pola
	z:bryla(function(x, y, w)
		local r = max(abs(x), abs(w))
		if y < 3 then return S.kamien end
		if y < 15 then return if r < 2 then (if y > 6 and y < 9 then S.czerw else S.krem) else nil end
		if y < 16 then return S.czerw end
		return if (floor(x) + floor(w)) % 2 == 0 and r > 1 then S.czerw else nil
	end, -2, 2, 0, 19, -2, 2)
	z:pret(S.biel, V3(0, 15.2, 0), V3(0.5, 7, 0.5)):wytlocz("flaga", CF(-2.2, 16.2, 0), 0.25)
end
local KORONA, KORONA_K = { 5, 9, 9, 5, 1 }, { 5, 9, 7, 5, 1 } -- kwadrat promienia korony w polach, warstwa po warstwie; K: kwitnące, okrąglejsze u góry
local function drzewo(z, w) -- w: 1 zwykłe, 2 jasne z owocami, 3 choinka, 4 kwitnące; ciemny dół, jasny czubek
	z:klocek(S.drewno, -1, 0, -1, 2, 1, 2, true) -- pień wchodzi w koronę, więc od spodu nie widać jego końca
	local d = if w == 4 then 3 else 0 -- kwitnące jest małe, więc dostaje pień o klocek dłuższy: z daleka widać drzewo, a nie różową beczkę
	for e = 0, 2 + d / 3 do z:klocek(S.drewno, -0.75, 1 + 3 * e, -0.75, 1.5, 3, 1.5, true) end
	if w == 3 then
		z:bryla(function(x, y, q)
			local r = ({ 3, 3, 2, 3, 2, 2, 1 })[floor((y - 8) / 3) + 1]
			return if max(abs(x), abs(q)) < r and not (r > 1 and abs(x) > r - 1 and abs(q) > r - 1) then S.igla else nil
		end, -3, 3, 8, 27, -3, 3)
		return
	end
	z:bryla(function(x, y, q)
		if x * x + q * q > (if w == 4 then KORONA_K else KORONA)[floor((y - 8 - d) / 3) + 1] then return nil end
		return if w == 2 then S.sad elseif w == 4 then (if y > 14 + d then S.wisnia2 else S.wisnia) elseif y > 17 then S.lisc2 else S.lisc
	end, -3, 3, 8 + d, 21 + d, -3, 3)
	if w == 2 then for _, p in { { -2.4, 9.4, -6 }, { 2.4, 11.4, -6 }, { 0.4, 14, -4 }, { -2, 11.2, 6 }, { 2.2, 9.2, 6 }, { -6, 11, 1 }, { 6, 9.4, -1.5 }, { -4, 14, 0 } } do z:pret(S.czerw, V3(p[1], p[2], p[3]), V3(1.25, 1.25, 1.25)) end end
	if w == 4 then -- białe kwiaty z małych klocków na czterech bokach korony, w jej dwóch najszerszych warstwach
		for _, q in { { 0, -2.6, 8.4 }, { 0, 0.6, 10.7 }, { 1, 2.4, 8.4 }, { 1, -0.5, 10.7 }, { 2, -2.2, 8.4 }, { 2, 0.6, 10.7 }, { 3, 1.9, 8.4 }, { 3, -0.6, 10.7 } } do
			z:mozaika(KWIATEK, { F = BIEL, Y = RGB(255, 206, 76) }, CF() * KAT(0, q[1] * pi / 2, 0) * CF(q[2], q[3] + d * W, -3 * P), { gr = 0.4, wyp = "Y" })
		end
	end
end
local function krzak(z, n) -- n: pół szerokości w polach; 2 pod ścianą, 1 między płotami zagród
	z:bryla(function(x, y, q)
		if n > 1 and abs(x) > 1 and abs(q) > 1 then return nil end
		return if y < 3 then S.lisc elseif max(abs(x), abs(q)) < max(1, n - 1) then S.lisc2 else nil
	end, -n, n, 0, if n > 1 then 6 else 4, -n, n)
	for e = 0, 3 do kwiatek(z, e + n, CF() * KAT(0, e * pi / 2, 0) * CF(if e % 2 == 0 then 0.5 else -0.5, 0.25, -n * P), if n == 1 then 0.375 else nil) end
end
local GRZADKI = { { "kw_biel", "kw_roz" }, { "kw_roz", "kw_zloto" }, { "kw_zloto", "kw_fiolet" }, { "kw_fiolet", "kw_biel" } }
local function kwiaty(z, i) -- kwiaty z pikseli na klocku z liśćmi
	local g = GRZADKI[i]
	z:klocek(S.lisc2, -1, 0, -1, 2, 1, 2)
	z:krzyz(g[1], -0.9, 0.7, 0.6, 0.3):krzyz(g[2], 1.0, 0.7, -0.6, 0.9):krzyz(g[1], 0.9, 0.7, 1.1, 1.3, 0.75)
end
local function rabaty(z) -- luźne kwiaty i kępy trawy bez podstawek (kotek może przez nie przejść): pod latarniami przed zagrodami i przy ścianach
	local KW = { "kw_biel", "kw_roz", "kw_zloto", "kw_fiolet" }
	for i = 1, #D.ZAGRODY - 1 do
		Mi.oddech()
		local x, q = (D.ZAGRODY[i].cf.X + D.ZAGRODY[i + 1].cf.X) / 2, D.ZAGRODY[i].cf.Z - D.ZAGRODY[i].gl / 2
		for e, r in { { -3.4, -0.9, 0.8 }, { -1.5, -1.5, 0.62 }, { 1.9, -1.3, 0.74 } } do z:krzyz(KW[(i + e) % 4 + 1], x + r[1], Y0, q + r[2], i + 2 * e, r[3]) end
		z:krzyz("kepa2", x + 3.7, Y0, q - 0.8, i, 0.9):krzyz("kepa1", x - 0.1, Y0, q - 1.2, i + 1, 0.7)
	end
	for i, g in D.ZAGRODY do -- na trawie między linią boiska a płotem, poza ścieżką do wejścia
		Mi.oddech()
		for e, r in { { -g.szer / 2 + 1.4, -4.4, 0.95 }, { D.WEJSCIE / 2 + 3.4, -3.2, 0.8 }, { g.szer / 2 - 0.6, -6.6, 1 }, { -D.WEJSCIE / 2 - 2.4, -7.6, 0.8 } } do
			z:krzyz(if (e + i) % 3 == 0 then KW[(i + e) % 4 + 1] elseif e % 2 == 0 then "kepa1" else "kepa2", g.cf.X + r[1], Y0, g.cf.Z - g.gl / 2 + r[2], i + e, r[3])
		end
	end
	for _, s in { -1, 1 } do
		Mi.oddech()
		for e, r in { { 27.2, -33.2 }, { 25.4, -35.6 }, { 26.8, -37.8 }, { 25.2, -40.2 } } do -- między sklepem a drogą na łąkę
			z:krzyz(KW[(e + s) % 4 + 1], s * r[1], Y0, r[2], e, 0.9):krzyz(if e % 2 == 0 then "kepa1" else "kepa2", s * (r[1] - 1.4), Y0, r[2] + 1, e, 0.9)
		end
		for e, r in { { 66.5, -16.6 }, { 65.4, -13.2 }, { 66.8, -3.6 }, { 66.2, 10.4 }, { 66.9, 28.8 } } do
			z:krzyz(KW[(e + s) % 4 + 1], s * r[1], Y0, r[2], e, 0.76):krzyz(if e % 2 == 0 then "kepa1" else "kepa2", s * (r[1] + 1.5), Y0, r[2] + 1.6, e, 0.9)
		end
	end
end
local function lampa(z, i, b) -- latarnia, wys. ok. 12.5: kaptur zwęża się ku górze stopniami; b: bok stopy w polach
	local c = WESOLE[i]
	b = b or min(2, 0.92 * PRZERWA / P) -- stopa mieści się między płotami, kaptur jest już nad nimi
	z:klocek(S.grafit, -b / 2, 0, -b / 2, b, 1, b, true)
	for e = 0, 2 do z:walec(if e == 1 then S.biel else S.grafit, -0.5, 1 + 3 * e, -0.5, 3, 0.7, true) end
	z:klocek(S.grafit, -0.75, 10, -0.75, 1.5, 1, 1.5, true)
	for _, x in { -0.625, 0.5 } do for _, q in { -0.625, 0.5 } do z:klocek(S.grafit, x, 11, q, 0.125, 3, 0.125, true) end end
	z:klocek(c, -1, 14, -1, 2, 1, 2, true):klocek(c, -0.625, 15, -0.625, 1.25, 1, 1.25, true):walec(c, -0.5, 16, -0.5, 1, 0.6, true)
	z.w = "swiatlo"
	z:klocek(S.biel, -0.55, 11, -0.55, 1.1, 3, 1.1, true)
	z.w = ""
end

---------------------------------------------------------------- sklepy (pola: x −5…5, z −3…3, przód w −Z)
-- znaki i towar: jeden znak to jeden mały klocek 0.5 studa
local NOC, GORA = RGB(44, 26, 92), V3(0, 1, 0) -- GORA jako normalna: obrazek dostaje pełne światło z góry
local LITERY = { -- duże: kreska 2 klocki; małe: kreska 1, na długi napis
	S = { ".####", "##...", "##...", ".###.", "...##", "...##", "####." },
	H = { "##.##", "##.##", "##.##", "#####", "##.##", "##.##", "##.##" },
	O = { ".###.", "##.##", "##.##", "##.##", "##.##", "##.##", ".###." },
	E = { "####", "##..", "##..", "###.", "##..", "##..", "####" },
	G = { ".#####", "##....", "##....", "##.###", "##..##", "##..##", ".#####" },
	Q = { ".####.", "##..##", "##..##", "##..##", "##..##", "##..##", ".####." }, -- O w szerszym napisie
	A = { ".####.", "##..##", "##..##", "######", "##..##", "##..##", "##..##" },
	L = { "##...", "##...", "##...", "##...", "##...", "##...", "#####" },
	n = { "#..#", "##.#", "##.#", "#.##", "#.##", "#..#", "#..#" },
	o = { "###", "#.#", "#.#", "#.#", "#.#", "#.#", "###" },
	t = { "###", ".#.", ".#.", ".#.", ".#.", ".#.", ".#." },
	e = { "###", "#..", "#..", "##.", "#..", "#..", "###" },
	b = { "##.", "#.#", "#.#", "##.", "#.#", "#.#", "##." },
	k = { "#.#", "#.#", "#.#", "##.", "#.#", "#.#", "#.#" },
	s = { "###", "#..", "#..", "###", "..#", "..#", "###" },
}
local function napis(t) -- → wiersze mozaiki
	local w = { "", "", "", "", "", "", "" }
	for i = 1, #t do for j = 1, 7 do w[j] ..= (if i > 1 then "." else "") .. LITERY[string.sub(t, i, i)][j] end end
	return w
end
local LAPA = {
	"..WW...WW..",
	"..WWW.WWW..",
	"..WWW.WWW..",
	"W..W...W..W",
	"WW.......WW",
	"WW..WWW..WW",
	"...WWWWW...",
	"..WWWWWWW..",
	"..WWWWWWW..",
	"...WW.WW...",
}
local MALA_LAPA = { ".W.W.", "W...W", ".WWW.", ".WWW." }
local TOWAR = { -- a: barwa sztuki
	but = { "....aaa", "...aaaa", ".aaWaaa", "WWaaaaa", "WWWWWWW" },
	pilka = { ".WKKW.", "WWWWWW", "KWKKWK", "KWKKWK", "WWWWWW", ".WKKW." }, -- łata w środku i kawałki łat na brzegu
	bramka = { "WWWWWWW", "WaaaaaW", "WaaWaaW", "WaWKWaW", "WaaWaaW" }, -- z piłką w środku
	zeszyt = { "Kaaaa", "KaWWa", "KaWWa", "Kaaaa", "Kaaaa", "Kaaaa" },
}
local function sklep(z, st)
	z:klocek(S.drewno, -5, 0, -2, 5, 1, 5, true):klocek(S.drewno, 0, 0, -2, 5, 1, 5, true)
	z:bryla(function(x, y, q) -- tył i boki; w bokach okna
		if q < 2 and abs(x) < 4 then return nil end
		if q < 2 and q > 0 and y > 4 and y < 10 then return nil end
		return st.mur
	end, -5, 5, 1, 13, -1, 3)
	for _, x in { -5, 4 } do for i = 0, 3 do z:walec(if i % 2 == 0 then st.kol else S.biel, x, 1 + 3 * i, -3, 3, 0.95, true) end z:klocek(S.kamien, x, 0, -3, 1, 1, 1, true) end
	-- lada z klocków co pole; za sprzedawcą półka z towarem, na końcu łapki na ladzie (bliższe obrazki po dalszych)
	for x = -4, 3 do z:klocek(st.kol, x, 0, -3, 1, 3, 1, true) end
	z:klocek(S.biel, -4, 3, -3, 4, 1, 1, true):klocek(S.biel, 0, 3, -3, 4, 1, 1, true)
	z:pret(S.drewno, V3(0, 2.15, 2.9), V3(15.9, 0.5, 2.1))
	for i, kol in st.barwy do
		local krok = 16 / #st.barwy
		z:mozaika(TOWAR[st.towar[i % #st.towar + 1]], { a = kol, W = BIEL, K = RGB(66, 62, 82) }, CF(8 - krok * (i - 0.5), 2.4, 3.2), { gr = 0.75, n = GORA })
	end
	for x = -5, 5, 5 do z:mozaika(MALA_LAPA, { W = BIEL }, CF(x, 0.12, -5.95), { gr = 0.3 }) end
	-- dach i daszek w pasy, schodkami ku graczowi, na brzegu falbana
	z:klocek(st.kol, -5, 13, -3, 5, 1, 6):klocek(st.kol, 0, 13, -3, 5, 1, 6)
	for i = -5, if st.bok then 5 else 4 do -- pod butem na rogu daszek jest o pole dłuższy
		local kol, x = if i % 2 == 0 then st.pas else S.t_biel, (i + 0.5) * P
		local but = st.bok ~= nil and x > 6
		if not but then z:klocek(kol, i, 12, -4, 1, 1, 1, abs(x - (st.bok or 0)) < st.pol * P) end
		z:klocek(kol, i, 11, -5, 1, 1, if but then 2 else 1, but)
		z:pret(kol, V3(x, 8.0625, -9.75), V3(2, 0.375, 0.5)):pret(kol, V3(x, 7.6875, -9.75), V3(1.1, 0.375, 0.5))
	end
	-- podest pod rzeźbę
	z:klocek(st.podest, -5, 14, -2, 5, 2, 4):klocek(st.podest, 0, 14, -2, 5, 2, 4)
end
-- szyld to osobna część o środku w tablicy: gdy sklep robi się przezroczysty, rzeźba z tyłu nie wchodzi na litery
local SZYLD = CF(0, 11.75, -7.9)
local function szyld(z, st) -- 5 studów wys.: rama w barwie sklepu, gładkie ciemne tło, litery z małych klocków
	local x = st.pol * P
	local ile = math.ceil(2 * st.pol) - 1 -- wypustki u góry, zawsze na środku
	z:klocek(st.kol, -st.pol, -2.5 / W, -0.125, 2 * st.pol, 5 / W, 1.1, true):klocek(st.kol, -ile / 2, 2.55 / W - 1, -0.075, ile, 1, 1)
	for _, s in { -1, 1 } do z:pret(st.kol, V3(0, s * 2.3125, -0.425), V3(2 * x, 0.375, 0.35)):pret(st.kol, V3(s * (x - 0.1875), 0, -0.425), V3(0.375, 4.25, 0.35)) end
	z:obszar("mp", CF(0, -2.125, -0.3), 2 * x - 0.75, 4.25, NOC)
	z:mozaika(st.napis, { ["#"] = RGB(98, 82, 158) }, CF(0, -1.75, -0.3), { gr = 0.5 }) -- boki liter ciemne: jasne robiły z ukosa drugi, przesunięty napis
	z:mozaika(st.napis, { ["#"] = BIEL }, CF(0, -1.75, -0.35), { gr = 0.5, wyp = true, boki = false, n = GORA })
end
local BUT = { -- trampek, nosek z lewej
	"........RRRRRR.",
	".......YRRRRRRB",
	"......YRRWRWRRB",
	"......YRWRRRWRB",
	"....RYRRRWWWRRB",
	".RRRYRRRRWWWRRB",
	"WWWRRRRRRRRRRRB",
	"WWWWDDDDDDDDDDB",
	"BBBBBBBBBBBBBBB",
	"WWWWWWWWWWWWWWW",
}
local NA_ROGU = CF(8.7, 12 * W + 0.05, -8.5) -- but stoi na rogu daszku obok szyldu: na dachu wychodziłby poza kadr
local function but(z) -- 7.5 × 5 studów, gruby na 4.8
	z:mozaika(BUT, { W = BIEL, R = S.czerw, D = RGB(196, 42, 60), B = S.blekit, Y = S.zloto }, CF(0, 0, 2.4), { gr = 4.8, tyl = true, wyp = "RW" })
	for i, q in { { 0.25, 4.36 }, { 0.75, 3.75 }, { 0.75, 3.1 }, { 1.25, 2.6 } } do z:pret(S.zloto, V3(q[1], q[2], 0), V3(0.5, 0.4, 5.3)) end -- sznurówki
	z:pret(S.atrament, V3(-1.6, 5, 0), V3(2.2, 0.12, 3.2)) -- wnętrze
end
local function bramka(z) -- słupki z okrągłych klocków, siatka schodkami do tyłu; otwarta w −Z
	for _, x in { -4.5, 3.5 } do
		for i = 0, 2 do z:walec(S.biel, x, 3 * i, -2, 3, 0.75, true) end
		z:pret(S.biel, V3((x + 0.5) * P, 0.375, 1), V3(1, 0.75, 6))
		for i = 0, 2 do z:pret(S.biel, V3((x + 0.5) * P, 5.625 - 2.25 * i, -1.1 + 1.4 * i), V3(0.75, 2.35, 0.75)) end
	end
	z:klocek(S.biel, -4.5, 9, -2, 5, 1, 1):klocek(S.biel, 0.5, 9, -2, 4, 1, 1)
	for i = 0, 2 do z:szesc("siatka", -8, 8, 4.5 - 2.25 * i, 6.75 - 2.25 * i, -1 + 1.4 * i, 0.4 + 1.4 * i, { u = 2, v = 1 }) end
end
local LAPKA_Z = { "..W..W..", "W.W..W.W", "W......W", "...WW...", "..WWWW..", ".WWWWWW.", ".WWWWWW." } -- mała, bo dół okładki zakrywa szyld: ucięta łapa wyglądała jak smutna buzia
local function notatnik(z) -- 4 pola szer., 10 płytek wys.; okładka w −Z, na niej łapa z małych klocków
	z:bryla(function(x, y, q)
		if q < 0 or q > 1 or x > 1 then return S.blekit end
		return if y > 1 and y < 9 then S.biel else nil
	end, -2, 2, 0, 10, -1, 2, { wzdluz = "x" })
	z:mozaika(LAPKA_Z, { W = BIEL }, CF(-0.4, 3.35, -2), { gr = 0.5, wyp = true, n = GORA })
	for i = 0, 2 do z:pret(S.zloto, V3(4, 1.5 + 2.25 * i, 1), V3(1, 0.75, 6.5)) end
	for i, c in { S.czerw, S.zloto, S.ziel } do z:klocek(c, -3, 10 - 3 * i, 0, 1, 2, 1) end
end
local function olowek(z) -- rysik w −Y, dł. ok. 8
	z:walec(S.atrament, -0.5, 0, -0.5, 1, 0.5, true):walec(S.jasne, -0.5, 1, -0.5, 2, 0.8, true)
	for i = 0, 1 do z:walec(S.zloto, -0.5, 3 + 2 * i, -0.5, 2, 1, true) end
	z:walec(S.biel, -0.5, 7, -0.5, 1, 1, true):walec(S.roz, -0.5, 8, -0.5, 2, 0.95)
end
local function pilka(z, r) -- piłka z małych sześcianów, promień r
	local LATY = {} -- sześć dużych łat na osiach i osiem małych w rogach: przy tak małych sześcianach prawdziwe pięciokąty robią szum
	for _, o in { V3(1, 0, 0), V3(0, 1, 0), V3(0, 0, 1) } do table.insert(LATY, { o, 0.905 }) table.insert(LATY, { -o, 0.905 }) end
	for _, a in { -1, 1 } do for _, b in { -1, 1 } do for _, c in { -1, 1 } do table.insert(LATY, { V3(a, b, c).Unit, 0.975 }) end end end
	local n = math.ceil(r * 2) / 2
	z:kostki(function(x, y, q)
		local p = V3(x, y, q)
		if p.Magnitude > r then return nil end
		for _, l in LATY do if l[1]:Dot(p.Unit) > l[2] then return "m_grafit" end end
		return "m_biel"
	end, -n, n, -n, n, -n, n, 0.5)
end

---------------------------------------------------------------- pomnik: złoty kotek z klocków z łapą na piłce, przód w −Z
local BUZIA = { -- twarz pomnika, 22 × 16 małych klocków na klockach głowy: dwa błyski w oku, nos, pyszczek, policzki, pręgi
	"......DD..DD..DD......",
	"......DD..DD..DD......",
	"..........DD..........",
	"....KKK........KKK....",
	"...KWWKK......KWWKK...",
	"DD.KWWKK......KWWKK.DD",
	"...KWKKK......KWKKK...",
	"DD.KKKKK......KKKKK.DD",
	"...KKKWK......KKKWK...",
	"....KKK...PP...KKK....",
	".PPP....CCPPCC....PPP.",
	".PPP...CCCKKCCC...PPP.",
	"......CKCCKKCCKC......",
	"......CCKKCCKKCC......",
	".......CCCCCCCC.......",
	"......................",
}
local LAPKA = { ".WW.WW.", ".WW.WW.", "W.....W", "W.WWW.W", ".WWWWW.", ".WWWWW.", "..WWW.." } -- mała łapka na cokole
local FUTRO = { D = RGB(236, 124, 44), C = RGB(255, 242, 206), K = RGB(58, 34, 32), W = BIEL, P = RGB(255, 128, 172) }
local function pomnik(z)
	z:bryla(function(x, y, q) -- cokół ma ścięte rogi, żeby mieścił się w okrągłej kolizji
		return if max(abs(x), abs(q)) < 3 and abs(x) + abs(q) < 5 then (if y < 2 then S.kamien elseif y < 5 then S.fiolet else S.biel) else nil
	end, -3, 3, 0, 6, -3, 3)
	for i, q in { V3(12.7, 1.5, 8.5), V3(8.5, 1.38, 12.7) } do z:pret(S.kamien, V3(0, q.Y / 2 + 0.04 * (i - 1), 0), q) end -- stopień na krzyż; spody i wierzchy na różnych wysokościach
	z:mozaika(LAPKA, { W = S.zloto }, CF(0, 1.58, -5.95), { m = 0.3, gr = 0.3, wyp = true })
	-- tułów, łapy, ogon, uszy; potem różowe środki uszu i na końcu głowa: w tej kolejności rysują się dobrze także w przezroczystym pomniku
	z:bryla(function(x, y, q)
		if q > 2 then return if x > 1 and x < 2 and y < 16 then (if y > 13 then S.jasne else S.pregi) else nil end -- ogon
		if y < 12 then
			if abs(x) < 2 and q > -1 then return if abs(x) < 1 and q < 0 then S.jasne else S.pregi end
			if y < 8 and q < -1 and q > -2 and x > 1 and x < 2 then return if y < 7 then S.jasne else S.futro end -- prawa przednia łapa stoi
			return if y < 9 and abs(x) > 2 and q > 0 then S.pregi else nil -- uda
		end
		if y < 24 or q < -1 or q > 0 or abs(x) < 1 then return nil end -- uszy
		return if y < 26 or abs(x) > 2 then S.pregi else nil
	end, -3, 3, 6, 29, -3, 3)
	for _, x in { -1, 1 } do for e = 1, 4 do z:pret(S.roz, V3(x * (5.25 - e / 4), 24 * W + 2.55 - e / 2, -2.1), V3(e / 2, 0.5, 0.3)) end end
	z:bryla(function(_, _, q) return if q > -2 then S.pregi else S.futro end, -3, 3, 12, 24, -3, 1) -- głowa 6 × 4 pola, nisko: kamera gracza widzi całą twarz
	z:mozaika(BUZIA, FUTRO, CF(0, 12 * W + 0.5, -5.9), { gr = 0.4, wyp = "DCPW" })
	-- lewa łapa sięga na piłkę
	z:klocek(S.futro, -2, 10, -2, 1, 2, 1, true) -- zostaje za nią: łapa na wierzchu wycinała z piłki dwa rogi
end

---------------------------------------------------------------- zagroda (układ zagrody: wejście w −Z), wymiary z LobbyDane
local ZG = D.ZAGRODY[1]
local LAPA_Z = { ".WW.WW.", ".WW.WW.", ".WW.WW.", "W.....W", "W..W..W", "W.WWW.W", ".WWWWW.", ".WWWWW.", ".WWWWW.", "..WWW.." } -- łapka na podłodze: pola 2 × 2 studa, wydłużona, bo widać ją z ukosa
local function podloga(z, i) -- jedna płaszczyzna: łapka to te same płytki w jaśniejszej barwie
	local c, a, dl = M.BARWY_ZAGROD[i], ZG.szer / 2, ZG.gl
	local tlo, jas = c:Lerp(RGB(255, 246, 228), 0.44), c:Lerp(RGB(255, 252, 244), 0.66)
	local n = #LAPA_Z
	local z0 = math.round((dl - 2 * n) / 2)
	local function pas(x0, x1, q0, q1, barwa) z:sciana("y", 1, 0, x0, x1, q0, q1, "posadzka", 1, z0 % 2, barwa) end
	pas(-a, a, 0, z0, tlo)
	pas(-a, a, z0 + 2 * n, dl, tlo)
	for j = 1, n do
		local q, x = z0 + 2 * (n - j), -a -- palce dalej od wejścia
		local w, e = LAPA_Z[j], 1
		while e <= 7 do
			local b = e
			while e <= 7 and string.sub(w, e, e) == string.sub(w, b, b) do e += 1 end
			local x1 = if e > 7 and string.sub(w, b, b) == "." then a else 2 * e - 9
			if string.sub(w, b, b) == "W" and x < 2 * b - 9 then pas(x, 2 * b - 9, q, q + 2, tlo) x = 2 * b - 9 end
			pas(x, x1, q, q + 2, if string.sub(w, b, b) == "W" then jas else tlo)
			x = x1
		end
		if x < a then pas(x, a, q, q + 2, tlo) end
	end
end
local function zagroda(z, i) -- w studach co do joty z LobbyDane: płot kończy się na szer/2 i gl, ma 1 stud grubości (zwierzaki podchodzą na 0.9)
	local a, dl, we = ZG.szer / 2, ZG.gl, D.WEJSCIE / 2
	local kol = S["z" .. i]
	podloga(z, i)
	local function slupek(x, q, h) z:klocek(S.biel, x / P, 0, q / P, 0.5, h or 2, 0.5, true) end
	local function listwa(x, q, dx, dz) -- róg i długość w studach: klocki po 4 study, ostatni taki, żeby wyszło co do studa; wypustka co 3 study
		local dl2 = max(dx, dz)
		local ux, uz = if dx > dz then 1 else 0, if dx > dz then 0 else 1
		local e = 0
		while e < dl2 do
			local d = if dl2 - e < 6 then dl2 - e else 4
			z:klocek(kol, (x + ux * e) / P, 2, (q + uz * e) / P, if ux > 0 then d / P else 0.5, 1, if uz > 0 then d / P else 0.5, true)
			e += d
		end
		local n = max(1, math.round(dl2 / 3))
		for w = 1, n do
			local m = dl2 * (w - 0.5) / n
			z:walec(kol, (x + 0.5 + ux * (m - 0.5)) / P - 0.5, 3, (q + 0.5 + uz * (m - 0.5)) / P - 0.5, 0.5, 0.42, true)
		end
	end
	for _, s in { -1, 1 } do
		local x = if s < 0 then -a else a - 1
		listwa(x, 1, 1, dl - 2)
		for e = 1, 4 do slupek(x, 1 + (dl - 3) * e / 5) end
		for _, q in { 0, dl - 1 } do -- narożniki wyższe
			z:klocek(S.biel, x / P, 0, q / P, 0.5, 3, 0.5, true):klocek(kol, (x - 0.15) / P, 3, (q - 0.15) / P, 0.65, 1, 0.65, true)
		end
		listwa(if s < 0 then -a + 1 else we + 2, 0, a - we - 3, 1) -- przód: od rogu do słupa bramy
		slupek(s * (a + we + 1) / 2 - 0.5, 0)
	end
	listwa(-a + 1, dl - 1, 2 * a - 2, 1)
	for e = 1, 3 do slupek(-a + (2 * a - 1) * e / 4, dl - 1) end
end
local POL_SZYLDU = D.WEJSCIE / 2 + 4 -- pół szerokości szyldu: 2 study poza słupy
local UCHO_L = { "KK.....", "KKK....", "KPKK...", "KPPKK..", "KPPPKK.", "KPPPPKK" } -- kocie ucho z lewej strony szyldu (dla patrzącego)
local ODZNAKA = { -- łapka na żywszym tle; dolny rząd zachodzi na ramę szyldu
	"...BBBBBBB...",
	".BBBWWBWWBBB.",
	"BBBBWWBWWBBBB",
	"BBWWBBBBBWWBB",
	"BBWWBWWWBWWBB",
	"BBBBWWWWWBBBB",
	"BBBWWWWWWWBBB",
	"BBBBWWBWWBBBB",
}
local UCHO_P = {}
for i, w in UCHO_L do UCHO_P[i] = string.reverse(w) end
local NAPIS = V3(2 * POL_SZYLDU - 1.5, 4 * W, 0) -- ciemne pole szyldu
local function brama(z, i) -- słupy i szyld na całą nazwę gracza, na końcach kocie uszy, w środku łapka; napis dokłada M.nowe
	local kol, n, we = S["z" .. i], POL_SZYLDU / P, D.WEJSCIE / 2
	for _, p in { -we / P - 1, we / P } do
		z:klocek(S.kamien, p, 0, 0, 1, 1, 1, true)
		for e = 0, 2 do z:klocek(if e == 1 then S.biel else kol, p, 1 + 3 * e, 0, 1, 3, 1, true) end
	end
	z:klocek(kol, -n, 10, 0, n, 1, 1, true):klocek(kol, 0, 10, 0, n, 1, 1, true)
	z:klocek(kol, -n, 11, 0, 0.375, 4, 1, true):klocek(kol, n - 0.375, 11, 0, 0.375, 4, 1, true)
	for _, q in { 0, pi } do z:obszar("mp", CF(0, 11 * W, 1) * KAT(0, q, 0) * CF(0, 0, -0.75), 2 * POL_SZYLDU - 1.5, 4 * W, NOC) end -- pole pod nazwę: gładkie, jak na szyldach sklepów
	z:klocek(kol, -n, 15, 0, n, 1, 1, true):klocek(kol, 0, 15, 0, n, 1, 1, true)
	local maly, ucho = Mi.razy(kol, 0.9), kol:Lerp(BIEL, 0.7)
	local tlo = Color3.new(0.95 * kol.R ^ 1.6, 0.95 * kol.G ^ 1.6, 0.95 * kol.B ^ 1.6) -- ta sama barwa, bardziej nasycona
	for _, q in { 0, pi } do -- z obu stron to samo; tył bez wypustek
		local cf, w = CF(0, 16 * W, 1) * KAT(0, q, 0), q == 0
		for _, s in { -1, 1 } do z:mozaika(if s > 0 then UCHO_L else UCHO_P, { K = maly, P = ucho }, cf * CF(s * (POL_SZYLDU - 1.75), 0, 0), { gr = 0.75, wyp = if w then "K" else nil }) end
		z:mozaika(ODZNAKA, { B = tlo, W = BIEL }, cf * CF(0, -0.5, 0), { gr = 1.2, wyp = if w then "W" else nil })
	end
end
local LEZY = KAT(pi / 2, 0, 0) -- obrazek leży przodem do góry
local LAPA_START = { -- duża łapka pod kotkiem na starcie
	"...WW...WW...",
	"..WWWW.WWWW..",
	"..WWWW.WWWW..",
	"WW.WW...WW.WW",
	"WWW..WWW..WWW",
	"WWW.WWWWW.WWW",
	".W.WWWWWWW.W.",
	"..WWWWWWWWW..",
	"..WWWWWWWWW..",
	"..WWWWWWWWW..",
	"...WWW.WWW...",
}
local function kafle(z, w, h, mx, mz, cf, f) -- gładki obrazek na ziemi, górą w −Z: w × h płytek po mx × mz studa, f(kolumna od lewej, rząd od góry) → barwa; co druga para płytek ma ton jaśniejszy
	cf *= KAT(0, pi, 0) * LEZY
	for j = 0, h - 1 do
		local i = 0
		while i < w do
			local c, e = f(i, j), i + 1
			while e < w and f(e, j) == c and (not c or e % 4 ~= 0) do e += 1 end
			if c then z:obszar("mp", cf * CF((w / 2 - (i + e) / 2) * mx, (h / 2 - j - 1) * mz, 0), (e - i) * mx, mz, Mi.razy(c, if (i // 4 + j // 2) % 2 == 0 then 1 else 0.96)) end
			i = e
		end
	end
end
local function start(z) -- y = 0: 0.05 nad murawą i 0.07 pod wierzchem cienia kotka (walec 0.03–0.07)
	local function w(i, j) return j < #LAPA_START and string.sub(LAPA_START[j + 1], i + 1, i + 1) == "W" end
	kafle(z, 13, #LAPA_START, 0.875, 0.875, CF(D.START), function(i, j) return if not w(i, j) then nil elseif w(i, j + 1) then RGB(196, 240, 160) else RGB(128, 206, 108) end) -- nie biała: na białej ginęła koszulka kotka
end
local STRZALA = { [0] = 0, 1, 2, 3, 4, 5, 6, 7, 8, 3, 3, 3, 3, 3, 0 } -- pół szerokości kolejnych rzędów w studach, od czubka
local function kierunek(z) -- drogowskaz na łąkę: biała strzałka w zielonej obwódce, czubkiem w −Z; rząd ma 1.5 studa, bo z kamery gracza droga jest mocno skrócona
	kafle(z, 20, 15, 1, 1.5, CF(0, 0, -27.25), function(i, j)
		local d, a = abs(i - 9.5), STRZALA[j]
		if d < a then return BIEL end
		return if d < max(if a > 0 then a + 2 else 0, (STRZALA[j - 1] or 0) + 1, (STRZALA[j + 1] or 0) + 1) then RGB(74, 172, 78) else nil
	end)
end

---------------------------------------------------------------- kręgi na ziemi: jasny pierścień i znak z małych klocków
-- wysokości: ziemia −0.05, tarcza i pierścień −0.01, znak 0.03, wierzch cienia kotka 0.07 (Postac): co 0.04, więc nic nie migocze, a cień leży na znaku
local STRZALKA = {
	".....W.....",
	"....WWW....",
	"...WWWWW...",
	"..WWWWWWW..",
	".WWWWWWWWW.",
	"WWWWWWWWWWW",
	"...WWWWW...",
	"...WWWWW...",
	"...WWWWW...",
	"...WWWWW...",
}
local function krag(z, kol, znak, r, obr) -- r: zasięg z LobbyDane, pierścień biegnie tuż za nim; znak górą w +Z, obr = pi odwraca
	local n = math.round((r + 0.6) / 0.5)
	local lezy = CF(0, -0.01, 0) * KAT(0, obr or 0, 0) * KAT(pi / 2, 0, 0)
	for j = -n, n do -- tarcza gładka, rzędami
		local x = 0
		while sqrt((x + 1) ^ 2 + j * j) < n - 0.5 do x += 1 end
		if abs(j) < n - 0.5 then z:obszar("mp", lezy * CF(0, 0.5 * j - 0.25, 0), x + 0.5, 0.5, kol) end
	end
	z:mozaika(znak, { W = BIEL }, lezy * CF(0, -#znak / 4, 0), { gr = 0.04, boki = false, n = GORA })
	z.w = "obrecz"
	z:mozaika(function(i, j) -- szeroki na 1 stud: węższy ze startu ginie
		local d = sqrt((i - n - 1) ^ 2 + (j - n - 1) ^ 2) - n
		return if d >= -0.5 and d <= 1.4 then S.biel else nil
	end, nil, lezy * CF(0, -n / 2 - 0.75, 0), { w = 2 * n + 3, h = 2 * n + 3, gr = 0, boki = false, n = GORA })
	z.w = ""
end
local function zaslona(w) -- spokojna poświata nad pierścieniem (promień 4, dla r = 3.4): trzy niskie stopnie
	local s = w("swiatlo", SWIATLO, NEON, 0.02)
	for i, a in { 0.46, 0.28, 0.13 } do
		local d, g = {}, {}
		for e = 0, 20 do
			local x, q = 4 * math.cos(e / 20 * TAU), 4 * sin(e / 20 * TAU)
			d[e + 1], g[e + 1] = V3(x, 0.1 + 0.5 * (i - 1), q), V3(x, 0.1 + 0.5 * i, q)
		end
		s:krycie(a, a):plachta(CF(), { d, g })
	end
end

---------------------------------------------------------------- dookoła placu: pagórki, chmury, balony
local function pagorek(z, w) -- z daleka wypustki tylko narysowane
	local JAS, CIE = RGB(122, 206, 90), RGB(104, 190, 80)
	z:bryla(function(x, y, q)
		local r = sqrt(x * x + q * q * 1.25) * (1 + 0.10 * sin(math.atan2(q, x) * 3 + w))
		local h = 3 * floor(10.6 * max(0, 1 - (r / 14) ^ 1.7) + 0.5)
		if y > h then return nil end
		return if floor(y / 3) % 2 == 0 then JAS else CIE
	end, -14, 14, 6, 33, -12, 12, { maks = 4 })
end
local function chmura(z)
	z:bryla(function(x, y, q)
		for _, c in { { 0, 3, 0, 4.4, 6 }, { -4, 2, 0.4, 3.2, 4 }, { 4.2, 2, -0.3, 3.4, 4.5 } } do
			if y > 0 and ((x - c[1]) / c[4]) ^ 2 + ((y - c[2]) / c[5]) ^ 2 + ((q - c[3]) / (c[4] * 0.8)) ^ 2 < 1 then return RGB(255, 255, 255) end
		end
		return nil
	end, -8, 8, 0, 10, -4, 4, { maks = 6, szer = 3, gladki = true })
end
local function balon(z) -- balon z klocków: kolorowe pasy, pod nim kosz
	z:bryla(function(x, y, q)
		local r = if y > 12 then 4.6 * sqrt(max(0, 1 - ((y - 12) / 13) ^ 2)) else 1.4 + 3.2 * max(0, y / 12) ^ 0.7
		if sqrt(x * x + q * q) > r then return nil end
		local i = floor((math.atan2(q, x) / TAU + 1) * 8 + 0.5) % 4
		return if y < 2 then S.zloto else ({ S.czerw, S.biel, S.blekit, S.biel })[i + 1]
	end, -5, 5, 0, 25, -5, 5)
	for _, x in { -1, 1 } do for _, q in { -1, 1 } do z:pret(S.drewno, V3(x * 1.5, -3, q * 1.5), V3(0.25, 6.4, 0.25)) end end
	z:bryla(function() return S.drewno end, -1, 1, -11, -7, -1, 1)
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
-- zasłona rzeczy szerszej u góry (latarnia, drzewo, pomnik): do wysokości h1 pół szerokości r1, wyżej do h2 pół szerokości r2
local function wysokie(cz, p, r1, h1, r2, h2) Swiat.zaslona(cz, { { p - V3(r1, 0, r1), p + V3(r1, h1, r1) }, { p + V3(-r2, h1, -r2), p + V3(r2, h2, r2) } }) end
local STROJE = { -- pol: pół szerokości szyldu w polach; bok: szyld przesunięty, bo na rogu stoi but
	buty = { kol = S.czerw, pas = S.t_czerw, mur = S.morski, podest = S.zloto, pol = 3.875, bok = -2.9, napis = napis("SHOES"), towar = { "but" }, barwy = { S.czerw, S.blekit, S.zloto, S.fiolet } },
	bramki = { kol = S.ziel, pas = S.t_ziel, mur = S.krem, podest = S.ziel, pol = 4.375, napis = napis("GQALS"), towar = { "pilka", "bramka" }, barwy = table.create(4, RGB(96, 156, 226)) },
	notatniki = { kol = S.blekit, pas = S.t_blekit, mur = S.lila, podest = S.fiolet, pol = 4.95, napis = napis("notebooks"), towar = { "zeszyt" }, barwy = { S.ziel, S.czerw, S.roz, S.zloto, S.blekit } },
}
local function czcionka(t) t.Font = Enum.Font.Arcade return t end
function M.nowe(rodzic)
	local dom = Instance.new("Folder")
	dom.Name = "LobbyMieszany"
	Swiat.postaw(rodzic)
	local s = setmetatable({ dom = dom, rodzic = rodzic, ruch = {}, koty = {}, tabl = {}, neony = {}, odlacz = {}, czesci = {}, gui = {}, wzory = {} }, M)
	local k = B.klocki(dom, nil, Swiat.lobby, nil, s.wzory)
	s.kl = k
	table.insert(s.odlacz, Swiat.dodaj({ cz = k.cz, cf = k.cf, uklad = Swiat.lobby })) -- od razu, bo świat może się przesunąć w trakcie budowy
	local daj, wz = k.daj, Mi.budowa(s.wzory)
	local function rusza(o, f) table.insert(s.ruch, { cz = o.cz, f = f }) end -- f(t) → CFrame w układzie lobby

	-- co stoi na ziemi, zostawia na niej cień; cień jest w polach ziemi, więc najpierw lista rzeczy
	local ROSLINY = {} -- { wzór, x, z, obrót w ćwiartkach, cień, skala }
	local function posadz(n, x, z, obr, r, sk) table.insert(ROSLINY, { n, x, z, obr or 0, r, sk or 1 }) end
	local przodZ, tylZ = ZG.cf.Z - ZG.gl / 2, ZG.cf.Z + ZG.gl / 2
	local waska = min(1, 0.92 * PRZERWA / 4) -- krzaczek i kwiaty mają po 4 study: tyle razy maleją, żeby nie przebijały płotów
	for i = 1, #D.ZAGRODY - 1 do -- w przerwach między zagrodami
		local x = (D.ZAGRODY[i].cf.X + D.ZAGRODY[i + 1].cf.X) / 2
		posadz("lampa" .. (i % 6 + 1), x, przodZ + 2, 0, 1.8)
		local n = floor((ZG.gl - 5) / 5)
		for e = 1, n do
			if (e + i) % 2 == 0 then posadz("krzaczek", x, przodZ + 2 + 5 * e, i + e, 1.6, waska) else posadz("kwiaty" .. ((i + e) % 4 + 1), x, przodZ + 2 + 5 * e, i, 1.6, waska) end
		end
		posadz(if i % 2 == 0 then "choinka" else "drzewo", x, tylZ + 1, i, 3.6, 0.58)
	end
	for _, x in { -1, 1 } do
		for i, z in { -14, 4, 22, 38 } do
			-- dosunięte do muru, bo kotek dochodzi do x = 70; krzaki chowają w nim tył
			posadz("lampa" .. ((i + (if x > 0 then 3 else 0)) % 6 + 1), x * 71.9, if i == 1 then z + 1.6 else z + 0.1, 0, 1.8) -- pierwsza dalej od buta na daszku
			if i < 4 then
				local a, b = "krzak", "kwiaty" .. ((if i % 2 == 0 then i + 1 else i) % 4 + 1)
				if i % 2 == 1 then a, b = b, a end
				posadz(a, x * (if a == "krzak" then 74.3 else 72), z + 6.15, i, 2.6)
				posadz(b, x * (if b == "krzak" then 74.3 else 72), z + 12.15, i + 1, 2.6)
			end
		end
		-- za sklepami: tu nikt nie wchodzi
		for i, q in { { 70, -42.2, "choinka" }, { 50, -45, "drzewo" } } do posadz(q[3], x * q[1], q[2], i, 5) end
		posadz("krzak", x * 73.2, -22.2, 1, 2.6) -- ten i następny stoją tam, gdzie LobbyDane ma kolizję: bez nich kotek odbijałby się od powietrza
		posadz("krzaczek", x * 29.6, -45.5, 0, 1.6, 0.7)
		-- furtka na łąkę: latarnie na końcach jej płotu, kwitnące drzewa w jego rogach. Bliżej drogi nic nie stoi, bo LobbyDane nie ma tam kolizji
		posadz(if x < 0 then "furtka1" else "furtka2", x * FURTKA.x, FURTKA.z, 0, 1.4, 1.15) -- stoją dalej od startu, więc są większe
		posadz("wisnia", x * (D.PLOT.x + 2.6), FURTKA.z + 2, 1, 4, 0.8)
		for i, q in { { 17.4, -40.6 }, { 21.8, -42.2 }, { 24.4, -40.2 }, { 30, -42.6 }, { 36.5, -41 }, { 45, -42.4 }, { 57, -41.6 } } do posadz("kepka" .. (i % 2 + 1), x * q[1], q[2], i, 0.1) end -- na schodkach przed łąką
	end
	table.clear(cienie)
	for _, q in D.SKLEPY do table.insert(cienie, { q.cf * CF(0, 0, -1), 10, 7, 5, 0.42 }) end
	table.insert(cienie, { D.POMNIK, 5, 5, 5, 0.42 })
	for _, q in ROSLINY do table.insert(cienie, { CF(q[2], 0, q[3]), q[5] * 0.35, q[5] * 0.35, q[5], 0.36 }) end
	for _, g in D.ZAGRODY do table.insert(cienie, { g.cf, g.szer / 2, g.gl / 2, 2.6, 0.24 }) end
	for _, x in { -1, 1 } do table.insert(cienie, { CF(x * (D.HX + 10), 0, 10), 10, 90, 4, 0.34 }) end

	-- wzory
	local PLASKO = { cien = { 1, 1, 1 } }
	Mi.oddech()
	wz("ziemia", ziemia, { cien = PLASKO.cien, barwy = { laka = { ZIEMIA } } })
	wz("linie", linie, PLASKO)
	for i = 1, 2 do wz("mur" .. i, function(z) mur(z, i) end, { cien = { 0.72, 1, 6.5 }, rozrzut = 0.03 }) end
	wz("baszta", wieza)
	for i, n in { "drzewo", "sad", "choinka", "wisnia" } do wz(n, function(z) drzewo(z, i) end, { cien = if n == "wisnia" then { 0.8, 1, 12 } else { 0.62, 1, 15 }, rozrzut = 0.03 }) end
	for n, r in { krzak = 2, krzaczek = 1 } do wz(n, function(z) krzak(z, r) end, { cien = { 0.72, 1, 2.6 }, rozrzut = 0.03 }) end
	for i = 1, 2 do wz("kepka" .. i, function(z) z:krzyz("kepa" .. i, 0, 0, 0, 0.5) end, { cien = { 1, 1, 1 } }) end
	for i = 1, 4 do wz("kwiaty" .. i, function(z) kwiaty(z, i) end, { cien = { 0.85, 1, 2 } }) end
	for i = 1, 6 do wz("lampa" .. i, function(z) lampa(z, i) end, { barwy = { swiatlo = { RGB(205, 150, 90), NEON } } }) end
	for i = 1, 2 do wz("furtka" .. i, function(z) lampa(z, i, 0.9) end, { barwy = { swiatlo = { RGB(205, 150, 90), NEON } } }) end
	for id, st in STROJE do
		wz("sklep_" .. id, function(z) sklep(z, st) end, { cien = { 0.80, 1, 5 } })
		wz("szyld_" .. id, function(z) szyld(z, st) end, PLASKO)
	end
	for n, f in { but = but, bramka = bramka, notatnik = notatnik, olowek = olowek } do wz(n, f, { cien = { 0.90, 1, 4 }, dno = n == "olowek" }) end
	wz("pomnik", pomnik, { cien = { 0.82, 1, 6 } })
	wz("pilka", function(z) pilka(z, 2.35) end, PLASKO)
	for i = 1, #D.ZAGRODY do
		wz("zagroda" .. i, function(z) zagroda(z, i) end, { cien = { 0.88, 1, 2.5 } })
		wz("brama" .. i, function(z) brama(z, i) end, { cien = { 1, 1, 1 }, dno = true })
	end
	local OBRECZ = { cien = { 1, 1, 1 }, barwy = { obrecz = { RGB(220, 165, 90), NEON } } }
	for id, st in STROJE do wz("krag_" .. id, function(z) krag(z, st.kol, LAPA, D.SKLEPY[id].r) end, OBRECZ) end -- łapa palcami ku ladzie
	wz("ulepsz", function(z) krag(z, S.pomar, STRZALKA, ZG.ulepsz.r, pi) end, OBRECZ) -- strzałka w −Z
	k.wzor("zaslona", zaslona)
	for i = 1, 2 do wz("pagorek" .. i, function(z) pagorek(z, i * 2) end, { cien = { 0.84, 1, 16 }, wyp = "rys" }) end
	wz("chmura", chmura, { cien = { 0.94, 1, 4 }, spod = 0.95, rozrzut = 0.02, zGory = true, dno = true })
	wz("balon", balon, { cien = { 0.84, 1, 12 }, spod = 0.85, dno = true })
	for n, f in { czapka = czapka, opaska = opaska, biret = biret } do
		Mi.oddech()
		k.wzor(n, f)
	end
	Mi.oddech()
	-- ziemia pod spodem, na niej płytki placu
	local TYL = D.TYL + 8
	k.b(V3(230, 3, TYL - WEJSCIE), ZIEMIA, CF(0, -1.9, (TYL + WEJSCIE) / 2))
	daj("ziemia", CF())
	daj("linie", CF())
	wz("start", start, PLASKO)
	daj("start", CF())
	wz("kierunek", kierunek, PLASKO)
	daj("kierunek", CF())
	wz("rabaty", rabaty, { cien = { 0.9, 1, 1.5 } })
	daj("rabaty", CF())
	-- ściany: odcinki po 20 studów; gdy kamera wyjdzie za ścianę, odcinek na linii do kotka robi się przezroczysty
	local function sciana(x, z, kat, i, wzdluzX)
		local cz = daj("mur" .. (i % 2 + 1), CF(x, 0, z) * KAT(0, kat, 0)).cz
		local p = (CF(x, 0, z) * KAT(0, kat, 0) * CF(0, 0, 1.4)).Position
		local r = V3(if wzdluzX then 13 else 1.8, 0, if wzdluzX then 1.8 else 13)
		Swiat.zaslona(cz, { { p - r - V3(0, 1, 0), p + r + V3(0, 9.7, 0) } })
	end
	for _, x in { -1, 1 } do
		for i = 0, 5 do sciana(x * D.HX, WEJSCIE + 10 + 20 * i, x * pi / 2, i + (if x > 0 then 1 else 0), false) end
		local bp = V3(x * (D.HX + 1), 0, D.TYL + 0.9) -- cofnięta o włos: inaczej jej ściana leży w płaszczyźnie kwiatka z muru
		K.zaslona(daj("baszta", CF(bp)).cz, bp, 4.3, 17, 4.3)
	end
	for i = 0, 6 do sciana(-60 + 20 * i, D.TYL, 0, i, true) end

	-- sklepy: cały robi się przezroczysty, gdy zasłania kotka
	local RZEZBY = { -- b: środek dachu, q: sklep
		buty = function(_, q) daj("but", q * NA_ROGU) end,
		bramki = function(b)
			daj("bramka", b)
			local pc = b * CF(-3.0, 2.9, -3.3) -- w podskoku mija poprzeczkę
			rusza(daj("pilka", pc), function(t) return pc * CF(0, 1.3 * abs(sin(t * 2.2)), 0) * KAT(t * 0.8, 0, t * 0.5) end)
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
			daj("sklep_" .. id, if id == "buty" then q.cf * CF(0, -0.045, 0) else q.cf) -- daszki obu sklepów stykają się rogami: jeden stoi o włos niżej
			daj("szyld_" .. id, q.cf * SZYLD * CF(STROJE[id].bok or 0, 0, 0))
			RZEZBY[id](q.cf * CF(0, 16 * W, 0), q.cf)
		end)
		local p = q.cf.Position
		local function r(x, y, z) return p + V3(x, y, z) end
		local g = (q.cf * NA_ROGU).Position + V3(0, 2.5, 0)
		-- pudełka zaczynają się nad głową kotka stojącego przy ladzie: niżej sklep znikałby za każdym razem, gdy ktoś do niego podchodzi
		Swiat.zaslona(s.czesci[id], { { r(-12, 5, -8), r(12, 14.8, 8) }, { r(-12.5, 6.5, 8), r(12.5, 14.8, 11) }, if id == "buty" then { g - V3(4.6, 2.5, 4.6), g + V3(4.6, 2.5, 4.6) } else { r(-9, 14.5, -5), r(9, 20, 5) } })
		local kc = CF(q.p) * q.cf.Rotation
		local kr = daj("krag_" .. id, kc)
		daj("zaslona", kc, q.r / 3.4)
		table.insert(s.neony, { p = kr.obrecz, f = q.p.X })
	end
	wysokie(daj("pomnik", D.POMNIK).cz, D.POMNIK.Position, 6, 5, 7.8, 21.5)
	wysokie(daj("pilka", D.POMNIK * CF(-3.0, 6 * W + 2.1, -4.2) * KAT(0, -0.185, 0), 2.1 / 2.35).cz, D.POMNIK.Position, 6, 5, 7.8, 21.5) -- mieści się pod brodą; obrócona jedną łatą do gracza, bo dwie obok siebie wyglądają jak oczy

	-- zagrody
	for i, z in D.ZAGRODY do
		local przod = z.cf * CF(0, 0, -z.gl / 2)
		daj("zagroda" .. i, przod)
		przod *= CF(0, 0, -1) -- brama stoi w osi płotu, więc słupy nie wystają do środka zagrody
		local cz = daj("brama" .. i, przod).cz
		local t = k.b(V3(NAPIS.X, NAPIS.Y, 0.8 * P), ATRAMENT, przod * CF(0, 13 * W, P / 2), nil, nil, 1) -- niewidoczna, niesie tylko napis
		s.tabl[i] = { czcionka(B.napis(t, Enum.NormalId.Front, "", BIEL, 0.92)), czcionka(B.napis(t, Enum.NormalId.Back, "", BIEL, 0.92)) }
		local tp, we = (przod * CF(0, 0, 1)).Position, D.WEJSCIE / 2
		local bryly = { { tp + V3(-POL_SZYLDU, 5, -1.8), tp + V3(POL_SZYLDU, 15.8, 1.8) } } -- od wysokości 5: tędy patrzy kamera na głowę kotka stojącego tuż przed bramą
		for _, x in { -we - 2, we } do table.insert(bryly, { tp + V3(x - 0.5, 0, -1.6), tp + V3(x + 2.5, 7.5, 1.6) }) end
		Swiat.zaslona(cz, bryly, { s.tabl[i][1].Parent, s.tabl[i][2].Parent })
		s:tabliczka(i, nil)
	end
	local WYSOKIE = { drzewo = { 1.6, 5.6, 6.4, 16 }, sad = { 1.6, 5.6, 6.4, 16 }, wisnia = { 1.6, 7.9, 6.6, 18.5 }, choinka = { 1.6, 5.6, 6.4, 20.8 } } -- r1, h1, r2, h2
	for i = 1, 6 do WYSOKIE["lampa" .. i] = { 0.9, 4, 2.1, 12.8 } end
	for i = 1, 2 do WYSOKIE["furtka" .. i] = WYSOKIE.lampa1 end
	for _, q in ROSLINY do
		Mi.oddech()
		local sk = q[6]
		local cz = daj(q[1], CF(q[2], Y0, q[3]) * KAT(0, q[4] * pi / 2, 0), if sk ~= 1 then sk else nil).cz
		local w = WYSOKIE[q[1]]
		if w then wysokie(cz, V3(q[2], 0, q[3]), w[1] * sk, w[2] * sk, w[3] * sk, w[4] * sk) end
	end

	-- krąg ulepszania: jeden, przestawiany pod zagrodę gracza
	s.krag = { od = #k.cz + 1, o = daj("ulepsz", CF(0, -50, 0)) }
	for _, p in daj("zaslona", CF(0, -50, 0), ZG.ulepsz.r / 3.4).cz do table.insert(s.krag.o.cz, p) end
	for _, p in s.krag.o.cz do p.Parent = nil end
	table.insert(s.neony, { p = s.krag.o.obrecz, f = 0 })

	-- dookoła: pagórki z drzewami za ścianami, chmury, balony
	for i, q in { { -116, 34, 1 }, { -120, -22, 2 }, { 114, 20, 2 }, { 120, -34, 1 }, { -66, 122, 2 }, { 22, 130, 1 }, { 88, 116, 2 } } do
		Mi.oddech()
		local cf = CF(q[1], -8 + 4 * (i % 2), q[2] + 0.1 * i) * KAT(0, i * pi / 2, 0) -- 0.1: ściana pagórka nie wypada w płaszczyźnie brzegu ziemi
		daj("pagorek" .. q[3], cf)
		daj(({ "drzewo", "choinka", "sad" })[i % 3 + 1], cf * CF(if i % 2 == 0 then 2.1 else -2.1, 23.9, 2.1))
		daj(({ "choinka", "sad", "drzewo" })[i % 3 + 1], cf * CF(if i % 2 == 0 then -13.9 else 13.9, 15.9, -1.9))
	end
	for i, q in { { -130, 40, 70, 2 }, { 136, 46, 30, 2 }, { -60, 52, 170, 2.5 }, { 66, 44, 176, 2.5 }, { -168, 62, -20, 2.5 }, { 172, 66, -60, 2.5 }, { 4, 70, 210, 3 } } do
		daj("chmura", CF(q[1], q[2], q[3]) * KAT(0, floor(i % 4) * pi / 2, 0), q[4])
	end
	for i, q in { { -52, 34, 104 }, { 100, 40, 66 } } do
		local bc = CF(q[1], q[2], q[3])
		rusza(daj("balon", bc), function(t) return bc * CF(0, 1.6 * sin(t * 0.5 + i * 2), 0) * KAT(0, t * 0.08, 0) end)
	end

	table.insert(s.odlacz, Swiat.dodaj(function() if s.t then s:_ruchy() end end)) -- ruchome ozdoby w tej samej chwili ruchu, bez mrugnięcia
	Mi.oddech()
	s:_sprzedawcy()
	dom.Parent = rodzic
	s.jest = true
	return s
end
function M:tabliczka(nr, tekst) -- nil: wolna zagroda
	-- litery są kwadratowe, więc długa nazwa dostaje niższe płótno rozciągnięte na całą tablicę: 20 znaków ma litery 0.70 × 1.1 studa zamiast 0.70 × 0.6
	local napis = tekst or "FREE SPOT"
	local ile = math.clamp((utf8.len(napis) or #napis) / 11, 1, 1.8)
	for _, n in self.tabl[nr] do
		local g = n.Parent
		g.SizingMode, g.CanvasSize = Enum.SurfaceGuiSizingMode.FixedSize, Vector2.new(40 * NAPIS.X, floor(40 * NAPIS.Y / ile + 0.5))
		n.Size, n.Text = UDim2.fromScale(0.97, 0.74), napis
		n.TextTransparency = if tekst then 0 else 0.45
	end
end
function M:usun()
	Stary.usun(self)
	Mi.zwolnij(self.wzory)
end
return M
