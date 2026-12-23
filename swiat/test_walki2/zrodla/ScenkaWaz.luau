--[[
	ScenkaWaz — dwie umiejętności Węża Stu Lian według arkuszy z assets/refs/vfx_umiejetnosci (D-326).

	Plunięcie jadem (dzungla_venom_spit.jpg): przed paszczą dwa kły na tle płatków, między nimi puchnie kropla jadu → lecą dwie
	skręcone strugi zakończone jedną tłustą kroplą → na kota spada pierścień zacieków jak lukier, z ziemi wyskakuje pięć pętli
	jadu jak mostki, między nimi limonkowe bańki → zostaje kałuża zwinięta jak wąż, a przy kocie więdnie kwiat, z którego kapie
	(trucizna). Przy uniku struga rozlewa się za kotem.

	Ukąszenie (dzungla_bite.jpg): ściśnięta sprężyna z pąkiem → po ziemi biegnie fala segmentów w kształcie S → owija kota jak
	sprężyna, a z góry spadają dwa wielkie kły i zamykają się po jego bokach → wieniec płatków i łusek, na ziemi zygzak śladu z dwiema
	dziurami, na głowie kota pętla z pnącza z dwoma kłami (krwawienie). Przy uniku kły gryzą puste miejsce za kotem.

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Kamera jest tu daleko, więc k.s = 1,5.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	waz_stu_lian = {
		zatruta_strzala = { styl = "pocisk", pocisk = "skrecony_jad", predkosc = 16, stronaKamery = -1, grot = 1.4, zamach = 0.4, dojazd = 0.6, wstrzas = 0.35, scenka = "jad_z_klow", stop = 0.06, nazwa = "Plunięcie jadem", wyglady = { trucizna = "zwiedly_kwiat" }, dzwiekUderzenia = "galareta", dzwiekWypuszczenia = "rzut", dzwiekWbudowany = "plusk" },
		rozszarpanie = { styl = "wrecz", wybuch = "ukaszenie", wstrzas = 0.5, kamera = "boczny", dojazd = 0.55, scenka = "kly_i_sprezyna", stop = 0.08, nazwa = "Ukąszenie", wyglady = { krwawienie = "petla_z_klami" } },
	},
}
local rad = math.rad
local V = Vector3.new

local KOSC, KOSC_C = "#FFF1D2", "#E2CDA2"
local KORAL, KORAL_J, KORAL_C = "#EE4A3A", "#FF7E62", "#BE2E3E"

-- wygięty kieł czubkiem w dół, nasada w (0, 0): prosty kawałek i jeden klin, którego skos jest na zewnątrz, więc czubek
-- ucieka do środka; dl = długość, bok = 1 (czubek w prawo) albo -1
local function kiel(K, dl: number, szer: number, bok: number)
	return K.razem({ { { "blok", szer, dl * 0.48, szer * 0.84, 0, dl * -0.22, 0, KOSC } }, 0, 0, 0, 0, 0, -8 * bok },
		{ { { "klin", szer * 0.8, dl * 0.62, szer * 0.98, 0, dl * 0.31, 0, KOSC_C, 0, -90 * bok, 0 } }, -0.062 * bok * dl, dl * -0.42, 0, 0, 0, 180 + 10 * bok })
end
-- kanciasty płatek: podstawa w zerze, rośnie w +Y
local function platek(K, dl: number, szer: number, gr: number, ciemny: boolean)
	return K.razem({ { { "blok", szer, dl * 0.7, gr, 0, dl * 0.35, 0, if ciemny then KORAL_C else KORAL } } }, { K.zab(dl * 0.32, szer, gr, KORAL_J, if ciemny then KORAL else KORAL_J), 0, dl * 0.69, 0 })
end

------------------------------------------------------------------ VENOM SPIT
local function jad(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local JAD, JAD_J, JAD_C, JAD_B = "#D236C2", "#EE6ADB", "#A23CCB", "#FFD9F8"
	local LIM, LIM_J = "#97DB2C", "#E2FAA6"
	local LODYGA, LODYGA_C = "#3F9C3E", "#2B7442"

	local KROPLA = K.przedmiot("kropla_jadu", { { "kula", 1.7, 1.7, 1.7, 0, 0, 0, JAD }, { "elipsa", 1.36, 1.7, 1.36, 0, 0.42, 0, JAD }, { "elipsa", 0.8, 1.7, 0.8, 0, 0.95, 0, JAD }, { "elipsa", 0.5, 0.4, 0.2, -0.36, 0.3, 0.66, JAD_B, 0, 0, 30 } })
	local KROPELKA = K.przedmiot("kropelka_jadu", { { "kula", 0.62, 0.62, 0.62, 0, 0, 0, JAD }, { "elipsa", 0.34, 0.8, 0.34, 0, 0.36, 0, JAD_J } })
	local BANKA = K.przedmiot("limonkowa_banka", { { "kula", 1, 1, 1, 0, 0, 0, LIM }, { "elipsa", 0.34, 0.24, 0.14, -0.14, 0.2, 0.4, LIM_J, 0, 0, 30 } })
	local PLATEK = K.przedmiot("platek_weza", platek(K, 1.5, 0.9, 0.24, false))
	local KIELEK = K.przedmiot("kielek", K.razem({ kiel(K, 1.3, 0.46, 1), 0, 0.6, 0 }))

	-- paszcza kwiatu: pięć płatków, dziąsło z jadu i dwa kły
	local wieniec = {}
	for i = 1, 5 do
		local a = -84 + (i - 1) * 42
		table.insert(wieniec, { platek(K, 2.5, 1.35, 0.36, i % 2 == 0), math.sin(rad(-a)) * 0.7, math.cos(rad(a)) * 0.5, -0.3, 0, 0, a })
	end
	local PASZCZA = K.przedmiot("kwiat_z_klami", K.razem({ K.razem(table.unpack(wieniec)) }, { { { "elipsa", 2.9, 1.3, 1.3, 0, 0, 0, JAD_C }, { "elipsa", 1.1, 1.1, 1.2, -0.95, -0.1, 0.1, JAD }, { "elipsa", 1.1, 1.1, 1.2, 0.95, -0.1, 0.1, JAD } } }, { kiel(K, 2.7, 0.78, 1), -1, -0.3, 0.3 }, { kiel(K, 2.7, 0.78, -1), 1, -0.3, 0.3 }))

	-- pierścień zacieków: od przodu krótkie (widać pyszczek), z boków i z tyłu długie
	local zaslona = {}
	for i = 1, 11 do
		local a = i * 360 / 11
		table.insert(zaslona, { "elipsa", 2, 0.84 + 0.14 * (i % 2), 0.95, math.cos(rad(a)) * 2.35, 0, math.sin(rad(a)) * 2.35, if math.sin(rad(a)) > 0.2 then JAD_J else JAD, 0, 90 - a, 0 })
	end
	for i, q in { { 8, 2.5 }, { 52, 1.3 }, { 98, 0.75 }, { 146, 1.5 }, { 186, 2.7 }, { 232, 1.9 }, { 280, 2.3 }, { 326, 1.8 } } do
		local x, z = math.cos(rad(q[1])) * 2.4, math.sin(rad(q[1])) * 2.4
		table.insert(zaslona, { "elipsa", 0.56, q[2] * 1.25, 0.56, x, q[2] * -0.45, z, if i % 2 == 0 then JAD_J else JAD })
		table.insert(zaslona, { "kula", 0.8, 0.8, 0.8, x, -q[2], z, if i % 2 == 0 then JAD else JAD_C })
	end
	local ZASLONA = K.przedmiot("zaslona_zaciekow", zaslona)

	-- pętla jadu: mostek o dwóch grubych nogach
	local luk = {}
	for i = 0, 6 do
		local a = math.pi * i / 6
		luk[i + 1] = { math.cos(a) * -1.05, math.sin(a) * 2.3, 0.62 + 0.16 * math.abs(i - 3) / 3 }
	end
	local PETLA = K.przedmiot("petla_jadu", K.sznur(luk, 0.66, 0.66, 0, { JAD, JAD, JAD_J, JAD_J, JAD, JAD_C }, 2.5))

	-- kałuża zwinięta jak wąż bez głowy
	local kaluza = { { "walec", 0.14, 4.7, 4.7, 0, 0, 0, JAD_C, 0, 0, 90 } }
	for i = 1, 8 do
		local a = i * 45 + 12
		local d = ({ 1.7, 1.1, 1.5, 1, 1.8, 1.2, 1.4, 1.05 })[i]
		table.insert(kaluza, { "elipsa", d * 1.3, 0.14, d * 0.9, math.cos(rad(a)) * 2.5, -0.004 * i, math.sin(rad(a)) * 2.5, JAD_C, 0, -a, 0 })
	end
	local tor, krok = K.spirala(13, 0.35, 2.05, 1.7, 30)
	for i, q in tor do
		table.insert(kaluza, { "elipsa", krok * 1.9, 0.56, 0.5 + 0.42 * q[4], q[1], 0.05, q[2], if i % 3 == 0 then JAD_J else JAD, 0, -q[3], 0 })
	end
	for _, q in { { 2.3, 1.3, 0.95 }, { -2.2, 1.5, 0.75 }, { 1.2, 2.3, 0.55 }, { -1.9, -1.6, 0.8 } } do
		table.insert(kaluza, { "kula", q[3], q[3], q[3], q[1], 0.12, q[2], LIM })
	end
	local KALUZA = K.przedmiot("kaluza_jak_waz", kaluza)

	-- stan: zwiędły kwiat na zgiętej łodydze, z płatków kapie jad
	local kwiat = K.sznur({ { 0.86, -1.7, 0.36 }, { 0.94, -0.9, 0.34 }, { 0.92, -0.1, 0.32 }, { 0.7, 0.62, 0.32 }, { 0.2, 0.98, 0.32 }, { -0.34, 0.8, 0.36 } }, 0.36, 0.34, 0, { LODYGA_C, LODYGA })
	local plat = {}
	for _, q in { { -60, KORAL_C, -0.16 }, { 58, KORAL_C, -0.16 }, { -29, KORAL, 0.05 }, { 31, KORAL, 0.05 }, { 2, KORAL_J, 0.2 } } do
		local l = { { "blok", 0.66, 0.95, 0.2, 0, -0.5, 0, q[2] } }
		if q[3] > 0 then
			-- przednie płatki mają szpic, tylne są tylko tłem
			table.insert(l, { "klin", 0.2, 0.36, 0.33, -0.165, -1.15, 0, q[2], 0, 90, 180 })
			table.insert(l, { "klin", 0.2, 0.36, 0.33, 0.165, -1.15, 0, q[2], 0, -90, 180 })
		end
		table.insert(plat, { l, -0.62, 0.42, q[3], 0, 0, q[1] })
	end
	local KWIAT = K.przedmiot("zwiedly_kwiat", K.razem({ kwiat }, { K.razem(table.unpack(plat)) }, { { { "elipsa", 0.86, 0.6, 0.7, -0.6, 0.42, 0.06, LODYGA }, { "elipsa", 0.26, 0.86, 0.26, -1.3, -0.5, 0.1, JAD }, { "elipsa", 0.26, 0.8, 0.26, -0.04, -0.6, 0.16, JAD } } }))
	local KAP, BABEL = K.przedmiot("kap_z_kwiatu", { { "elipsa", 0.4, 0.62, 0.4, 0, 0, 0, JAD } }), K.przedmiot("babel_z_kwiatu", { { "kula", 1, 1, 1, 0, 0, 0, LIM } })

	-- dwie strugi skręcone jak lina, z przodu jedna tłusta kropla (+X)
	local GLOWA = K.przedmiot("glowa_jadu", { { "kula", 2, 2, 2, 0, 0, 0, JAD }, { "elipsa", 2.3, 1.5, 1.5, -0.75, 0, 0, JAD }, { "elipsa", 0.8, 0.5, 0.36, 0.2, 0.62, 0.66, JAD_B, 0, 0, -20 } })
	local STRUGA = { K.przedmiot("struga_jasna", { { "elipsa", 1.5, 1, 1, 0, 0, 0, JAD_J } }), K.przedmiot("struga_ciemna", { { "elipsa", 1.5, 1, 1, 0, 0, 0, JAD_C } }) }
	Efekty.POCISKI.skrecony_jad = K.pocisk(function(b)
		local S = 1.35
		local glowa = K.bryly(b, GLOWA)
		local strugi, krople = {}, {}
		for n = 1, 2 do
			for j = 1, 7 do
				table.insert(strugi, { rys = K.bryly(b, STRUGA[n]), j = j, f = (n - 1) * math.pi })
			end
		end
		for i = 1, 3 do
			krople[i] = K.bryly(b, KROPELKA)
		end
		return function(c, wiek)
			local g = math.min(1, wiek * 14) * S
			glowa(c, g)
			for _, q in strugi do
				local x = -1.2 - 0.78 * q.j
				local a = q.j * 0.95 - wiek * 13 + q.f
				local R = 0.62 * (1 - q.j / 11)
				local jest = math.clamp(wiek * 24 - q.j, 0, 1)
				q.rys(c * CFrame.new(x * S, math.cos(a) * R * S, math.sin(a) * R * S) * CFrame.Angles(0, math.cos(a) * 0.5, math.sin(a) * -0.5), g * jest * (1.12 - 0.11 * q.j))
			end
			for i, rys in krople do
				local a = wiek * 9 + i * 2.1
				rys(c * CFrame.new((-5.6 - 1.2 * i) * S, math.sin(a) * 0.7, math.cos(a) * 0.7) * CFrame.Angles(0, 0, 1.57), g * math.clamp(wiek * 10 - i, 0, 1) * (1 - 0.18 * i))
			end
		end
	end)

	-- pętle wyskakują z ziemi, między nimi bańki; ile = liczba pętli
	local function petle(fx, z: Vector3, s: number, R: number, ile: number, czas: number)
		K.krag(fx, z, PETLA, { ile = ile, R = R, czas = czas, w = s, kolejno = 0.12, rosnie = 0.13, znika = 0.16, od = 54, przed = 0.62, pochyl = 10, ruch = function(wiek, i, u)
			return 1 + 0.12 * u, -0.5 * gladko((u - 0.75) / 0.25), CFrame.Angles(0, 0, 0.1 * math.sin(wiek * 16 + i)), 1 + 0.14 * math.sin(math.pi * math.min(1, wiek / 0.3))
		end })
		K.krag(fx, z, BANKA, { ile = ile, R = R * 1.04, czas = czas + 0.1, w = 0.92 * s, kolejno = 0.1, rosnie = 0.16, znika = 0.12, od = 54 + 180 / ile, losowo = 0.3, doWidza = true, ruch = function(wiek, i)
			return 1, 0.35 + 0.9 * wiek + 0.12 * math.sin(wiek * 9 + i)
		end })
	end

	Scenki.jad_z_klow = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.24, k.czas)
			local function pysk(): CFrame
				return K.kuKamerze(K.punktA(A, "Pocisk", 0.86) + k.kier * 1.6) * CFrame.new(0, 0.6, 2)
			end
			K.pokaz(fx, PASZCZA, { czas = T + 0.34, w = 1.2, rosnie = 0, znika = 0.16, ruch = function(wiek)
				local t = math.max(0, wiek - T)
				local plunie = math.exp(t * -9) * (if wiek > T then 1 else 0)
				return pysk() * CFrame.new(0, 0.5 * plunie, 0), sprezyscie(wiek / 0.15) * (1 + 0.22 * plunie), 1 + 0.12 * math.sin(wiek * 26) * (wiek / T) * (if wiek < T then 1 else 0)
			end })
			K.pokaz(fx, KROPLA, { czas = T, w = 1.25, rosnie = 0, znika = 0, ruch = function(wiek)
				local u = math.min(1, wiek / T)
				return pysk() * CFrame.new(0, -1.5 - 1.5 * u, 0.6), 0.15 + 0.95 * u * u, 1 + 0.2 * math.sin(wiek * 34) * u
			end })
		end,
		wypuszczenie = function(fx, k)
			K.wachlarz(fx, KROPELKA, { p = k.od, ile = 7, R0 = 0.6, R1 = 3.2, czas = 0.36, w = 1.5, blizej = 1 })
			if k.unik then
				-- pudło: jad rozlewa się za kotem
				local za = k.D:cfZiemi().Position + k.kier * 5
				po(fx, k.czas * 1.08, function()
					petle(fx, za, 0.78 * k.s, 1.5 * k.s, 4, 0.62)
				end)
				po(fx, k.czas * 1.08 + 0.2, function()
					K.pokaz(fx, KALUZA, { czas = 1, w = 0.6 * k.s, rosnie = 0.18, znika = 0.26, cf = K.kuKamerze(za) * CFrame.new(0, 0.07, 0) })
				end)
			end
		end,
		trafienie = function(fx, k)
			local D, s, p, z = k.D, k.s, k.punkt, k.ziemia
			local h = K.wzrostCelu(D)
			local R = K.cialo(D) + 1.5
			K.blysk(fx, D, K.hex(JAD_J), 0.09)
			-- zacieki spływają z góry dookoła kota
			K.pokaz(fx, ZASLONA, { czas = 0.52, w = R / 2.35, rosnie = 0.07, znika = 0, ruch = function(wiek, u)
				local opada = gladko((u - 0.55) / 0.45)
				return K.kuKamerze(D:cfZiemi().Position) * CFrame.new(0, (h + 1.3) * (1 - opada) + 0.3 * opada, 0) * CFrame.Angles(rad(8), 0, 0), 1 + 0.12 * opada, 0.3 + 0.95 * wybicie(wiek / 0.24) - 0.95 * opada
			end })
			-- pętle jak mostki i bańki
			po(fx, if k.krytyk then 0.24 else 0.14, function()
				petle(fx, z, 0.86 * s, R + 0.7 * s, 5, 0.62)
			end)
			po(fx, 0.1, function()
				K.rozrzut(fx, { KROPELKA, BANKA, PLATEK, KROPELKA, KIELEK, BANKA }, { p = V(p.X, z.Y + h * 0.8, p.Z), ile = if k.krytyk then 3 else 7, sila = 11, gora = 14, czas = 0.95, podloga = z.Y, w = 0.86 * s })
			end)
			po(fx, 0.46, function()
				K.pokaz(fx, KALUZA, { czas = 1.15, w = 0.86 * s, rosnie = 0.2, znika = 0.28, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.07, 0) * CFrame.Angles(0, 0.8 * wybicie(wiek / 0.5), 0), 1
				end })
			end)
		end,
	}

	Efekty.WYGLADY.zwiedly_kwiat = K.stan(KWIAT, {
		puls = 0.6, w = 0.98, plecy = 1.75, y = -0.4, kiwa = 0.07, prosto = true, szczyt = 0.9, odpryski = { KROPELKA, BANKA }, ile = 4,
		dodatki = function(b, q)
			local krople, banki = { K.bryly(b, KAP), K.bryly(b, KAP) }, { K.bryly(b, BABEL), K.bryly(b, BABEL) }
			return function(baza, wiek, puls, _, g)
				for i, rys in krople do
					local t = (wiek * 1.1 + i * 0.5) % 1
					rys(baza * CFrame.new((if i == 1 then -1.3 else -0.04) * g, (-0.9 - 1.5 * t * t) * g, 0.14), 0.9 * g * math.min(1, t * 5) * math.min(1, (1 - t) * 7) * (1 + 0.5 * puls))
				end
				for i, rys in banki do
					rys(baza * CFrame.new((0.3 + 0.62 * i) * g, (-1.78 + 0.08 * math.sin(wiek * 4 + i * 2)) * g, 0.4), (0.86 - 0.3 * i) * g * (1 + 0.4 * puls))
				end
			end
		end,
	})
end

------------------------------------------------------------------ BITE
local function ukaszenie(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local ZIEL, ZIEL_J, ZIEL_C, PAS = "#2F9F50", "#58C467", "#1E6B48", "#FFB429"
	local KREW, KREW_J = "#D3203A", "#FF6B7A"

	-- segment ciała: +X wzdłuż węża, na końcu żółty pas
	local SEGMENT = K.przedmiot("segment_weza", { { "blok", 1.6, 1.25, 1.35, 0, 0, 0, ZIEL_J }, { "blok", 0.42, 1.38, 1.48, 0.5, 0, 0, PAS } })

	-- luźna sprężyna wokół kota: segmenty z żółtym pasem, między zwojami szpary, żeby było widać kota
	local NS, RS, sprezyna = 14, 2.3, {}
	local pasy = {}
	for i = 1, NS do
		local u = (i - 0.5) / NS
		local a = 150 + 360 * 1.6 * u
		local x, y, z = math.cos(rad(a)) * RS, 0.3 + 2.7 * u, math.sin(rad(a)) * RS
		sprezyna[i] = { "blok", 1.86, 0.84, 0.94, x, y, z, if i % 2 == 0 then ZIEL_J else ZIEL, 0, 90 - a, -7 }
		if i % 2 == 0 then
			table.insert(pasy, { "blok", 0.4, 0.96, 1.06, x, y, z, PAS, 0, 90 - a, -7 })
		end
	end
	for _, q in pasy do
		table.insert(sprezyna, q)
	end
	local SPREZYNA = K.przedmiot("sprezyna_z_weza", sprezyna)

	-- ściśnięta sprężyna z zamkniętym pąkiem
	local ciasna = {}
	for i = 1, 8 do
		local a = i * 45
		table.insert(ciasna, { "blok", 2, 0.84, 1.25, math.cos(rad(a)) * 2.15, 0.42, math.sin(rad(a)) * 2.15, if i % 2 == 0 then ZIEL_J else ZIEL, 0, 90 - a, 0 })
	end
	for i = 1, 5 do
		local a = i * 72 + 20
		table.insert(ciasna, { "blok", 1.55, 0.8, 1.05, math.cos(rad(a)) * 1.1, 1.05, math.sin(rad(a)) * 1.1, if i % 2 == 0 then ZIEL else ZIEL_J, 0, 90 - a, 0 })
	end
	for _, q in { { "elipsa", 1.9, 0.8, 1.9, 0, 1.6, 0, ZIEL_C }, { "elipsa", 1.65, 2.5, 1.65, 0, 2.7, 0, KORAL }, { "elipsa", 0.95, 2.4, 0.8, -0.42, 2.72, 0.44, KORAL_J, 0, 0, -8 }, { "elipsa", 0.95, 2.3, 0.8, 0.44, 2.7, 0.4, KORAL_C, 0, 0, 8 } } do
		table.insert(ciasna, q)
	end
	local CIASNA = K.przedmiot("scisnieta_sprezyna", ciasna)

	-- wielkie kły z góry: dziąsło, kołnierz z płatków; środek dziąsła w (0, 0, 0)
	local kolnierz = {}
	for i = 1, 5 do
		local a = -76 + (i - 1) * 38
		table.insert(kolnierz, { platek(K, 2.3, 1.55, 0.4, i % 2 == 0), math.sin(rad(-a)) * 1.35, math.cos(rad(a)) * 0.35, -0.35, 0, 0, a })
	end
	local KLY = K.przedmiot("kly_z_gory", K.razem({ K.razem(table.unpack(kolnierz)) }, { { { "elipsa", 4.3, 1.7, 1.7, 0, 0.1, 0, KORAL }, { "elipsa", 1.7, 1.5, 1.6, -1.45, -0.35, 0.12, KORAL_J }, { "elipsa", 1.7, 1.5, 1.6, 1.45, -0.35, 0.12, KORAL_J } } }, { kiel(K, 4.2, 1.16, 1), -1.5, -0.6, 0.2 }, { kiel(K, 4.2, 1.16, -1), 1.5, -0.6, 0.2 }))

	-- drobiazgi
	local PLATEK = K.przedmiot("czerwony_platek", platek(K, 1.6, 1, 0.3, false))
	local LUSKA = K.przedmiot("zielona_luska", K.razem({ K.szrama(1.7, 0.72, 0.22, ZIEL_J), 0, 0, 0, 0, 0, 90 }))
	local KULKA = K.przedmiot("kulka_segmentu", { { "kula", 0.95, 0.95, 0.95, 0, 0, 0, ZIEL }, { "elipsa", 0.6, 0.5, 0.4, -0.12, 0.22, 0.3, PAS } })
	local KROPLA = K.przedmiot("czerwona_kropla", { { "kula", 0.4, 0.4, 0.4, 0, 0, 0, KREW }, { "elipsa", 0.22, 0.52, 0.22, 0, 0.24, 0, KREW } })
	local KIELEK = K.przedmiot("maly_kiel", K.razem({ kiel(K, 1.6, 0.56, 1), 0, 0.75, 0 }))

	-- ślad: ciemny zygzakowaty wąż w spirali i dwie dziury po kłach
	local slad = {}
	local tor, krok = K.spirala(16, 1.35, 3.3, 1.35, 60)
	for i, q in tor do
		local gr = 0.95 - 0.62 * math.max(0, q[4] - 0.55) / 0.45
		table.insert(slad, { "blok", krok * 1.28, 0.14, gr, q[1], 0.002 * i, q[2], if i % 2 == 0 then ZIEL_C else ZIEL, 0, -q[3], 0 })
		if i % 2 == 1 then
			table.insert(slad, { "blok", 0.62 * gr, 0.2, 0.62 * gr, q[1], 0.01, q[2], PAS, 0, 45 - q[3], 0 })
		end
	end
	for i = -1, 1, 2 do
		table.insert(slad, { "walec", 0.14, 1.5, 1.5, i * 0.95, 0.03, 1.9, "#6E5A48", 0, 0, 90 })
		table.insert(slad, { "walec", 0.2, 1.08, 1.08, i * 0.95, 0.03, 1.9, "#2A2238", 0, 0, 90 })
	end
	local SLAD = K.przedmiot("slad_weza", slad)

	-- stan: luźna pętla pnącza na głowie, z przodu wiszą dwa kły
	local petla = {}
	for i = 1, 9 do
		local a = i * 40 + 10
		table.insert(petla, { "elipsa", 1.1, 0.42, 0.42, math.cos(rad(a)) * 1.25, 0.12 * math.sin(rad(a * 2)), math.sin(rad(a)) * 1.1, if i % 2 == 0 then ZIEL_J else ZIEL, 0, 90 - a, if i % 2 == 0 then 7 else -7 })
	end
	table.insert(petla, { "elipsa", 1.2, 0.32, 0.32, 1.5, 0.4, 0.4, ZIEL, 0, -20, 40 })
	local PETLA = K.przedmiot("petla_z_klami", K.razem({ petla }, { kiel(K, 0.95, 0.4, 1), -0.62, -0.06, 1.12 }, { kiel(K, 0.95, 0.4, -1), 0.62, -0.06, 1.12 }))
	local KAPKA = K.przedmiot("kapka", { { "elipsa", 0.34, 0.5, 0.34, 0, 0, 0, KREW } })

	-- sprężyna owija się wokół miejsca, które podaje gdzie(); w = wielkość, stoi = kiedy zaczyna się luzować
	local function owija(fx, gdzie: () -> Vector3, w: number, stoi: number)
		K.pokaz(fx, SPREZYNA, { czas = stoi + 0.24, w = w, rosnie = 0, znika = 0, ruch = function(wiek)
			local ile = wybicie(wiek / 0.16) * (NS + 1)
			local zacisk = 1 + 0.22 * math.exp(wiek * -12) - 0.05 * math.sin(math.min(1, wiek / 0.4) * math.pi)
			local luz = gladko((wiek - stoi) / 0.24)
			return K.kuKamerze(gdzie()) * CFrame.Angles(0, -1.1 * math.exp(wiek * -9) - 1.5 * luz, 0), zacisk * (1 + 0.3 * luz), 1 - 0.55 * luz, function(i)
				local n = if i > NS then (i - NS) * 2 else i
				return math.clamp(ile - n, 0, 1) * math.clamp((1 - luz) * (NS + 1) * 1.3 - n * 0.3, 0, 1) * (if luz > 0.75 then (1 - luz) * 4 else 1)
			end
		end })
	end

	Scenki.kly_i_sprezyna = {
		start = function(fx, k)
			local A, D, T, s = k.A, k.D, math.max(0.5, k.czas), k.s
			local z0 = A:cfZiemi().Position
			local droga = D:cfZiemi().Position - z0
			local start = z0 + k.kier * math.min(4.4, droga.Magnitude * 0.5)
			local PRZED = 0.36
			-- sprężyna ściska się coraz mocniej, a potem strzela w górę
			K.pokaz(fx, CIASNA, { czas = T - PRZED + 0.14, w = 1.12, rosnie = 0, znika = 0, ruch = function(wiek)
				local u = math.min(1, wiek / (T - PRZED))
				local t = math.max(0, wiek - (T - PRZED)) / 0.14
				local drzy = 0.05 * u * math.sin(wiek * 60)
				return K.kuKamerze(start) * CFrame.new(drzy, 2.2 * t, 0), sprezyscie(wiek / 0.18) * (1 - gladko((t - 0.35) / 0.65)), (1.12 - 0.5 * gladko(u)) + 1.1 * t
			end })
			po(fx, T - PRZED, function()
				K.wachlarz(fx, PLATEK, { p = start + V(0, 2.6, 0), ile = 6, R0 = 0.8, R1 = 3.2, czas = 0.36, w = 0.9, blizej = 0.8, od = 10, do_ = 170 })
			end)
			-- fala segmentów w kształcie S biegnie po ziemi do kota
			po(fx, T - PRZED + 0.02, function()
				ruch(fx, PRZED, function(b)
					local N, l = 9, {}
					for i = 1, N do
						l[i] = K.bryly(b, SEGMENT)
					end
					local bok = k.kier:Cross(Vector3.yAxis).Unit
					local meta = if k.unik then droga.Magnitude + 4.6 else droga.Magnitude
					local function tor(x: number): Vector3
						local u = math.clamp(x, 0, 1)
						return z0 + k.kier * (2 + (meta - 2) * u) + bok * (2.1 * math.sin(u * 6.6) * math.sin(math.pi * math.min(1, u * 1.1))) + V(0, 0.7 + 1.1 * math.abs(math.sin(u * 7.4)) * (1 - u), 0)
					end
					return function(_, u)
						for i, rys in l do
							local x = 1.45 * gladko(u * 0.86) - 0.085 * (i - 1)
							local p, q = tor(x), tor(x + 0.03)
							local d = q - p
							local jest = (if x > 0 then 1 else 0) * (1 - gladko((x - 0.94) / 0.06))
							rys((if d.Magnitude > 0.01 then CFrame.lookAt(p, q) else CFrame.new(p)) * CFrame.Angles(0, math.pi / 2, 0), (1.18 - 0.075 * i) * jest)
						end
					end
				end)
			end)
			-- wielkie kły spadają na kota (przy uniku za niego)
			local h = K.wzrostCelu(D)
			local w = math.max(1.2, (K.cialo(D) + 0.5) / 1.5)
			local z = D:cfZiemi().Position
			local za = z + k.kier * 4.6
			local cel = if k.unik then za + V(0, 3.5 * w, 0) else z + V(0, math.max(h * 0.32 + 4.4 * w, h + 1), 0)
			K.spada(fx, KLY, { przed = T, cel = cel, wys = 6.5, lot = 0.2, stoi = if k.unik then 0.5 else 0.3, znika = 0.16, w = w, zgniot = 0.24 })
			if k.unik then
				po(fx, T - 0.04, function()
					owija(fx, function()
						return za
					end, 0.8, 0.34)
					K.kurz(fx, za, k.kier, 5, 1.1, 10)
				end)
				po(fx, T + 0.24, function()
					K.pokaz(fx, SLAD, { czas = 0.9, w = 0.8, rosnie = 0.16, znika = 0.24, cf = K.kuKamerze(za) * CFrame.new(0, 0.07, 0) })
				end)
			else
				po(fx, T - 0.1, function()
					owija(fx, function()
						return D:cfZiemi().Position
					end, (K.cialo(D) + 0.62) / RS, 0.6)
				end)
			end
		end,
		trafienie = function(fx, k)
			local D, s, p, z = k.D, k.s, k.punkt, k.ziemia
			local h = K.wzrostCelu(D)
			K.blysk(fx, D, K.hex(KORAL_J), 0.08)
			-- wieniec płatków i łusek dookoła, środek pusty
			po(fx, if k.krytyk then 0.12 else 0.02, function()
				K.wachlarz(fx, { PLATEK, LUSKA }, { p = V(p.X, z.Y + h * 0.5, p.Z), ile = if k.krytyk then 6 else 12, R0 = 1.7 * s, R1 = 3.5 * s, czas = 0.5, w = 0.92 * s, blizej = 0.4, losowo = 0.1 })
			end)
			K.kurz(fx, z, k.kier, 5, 1.1, 11)
			po(fx, if k.krytyk then 0.42 else 0.2, function()
				K.rozrzut(fx, { LUSKA, KROPLA, KULKA, PLATEK, KIELEK, KROPLA, KULKA }, { p = V(p.X, z.Y + h * 0.7, p.Z), ile = if k.krytyk then 5 else 7, sila = 11, gora = 14, czas = 1, podloga = z.Y, w = 0.86 * s })
			end)
			po(fx, 0.5, function()
				K.pokaz(fx, SLAD, { czas = 1.1, w = 0.84 * s, rosnie = 0.2, znika = 0.28, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.07, 0) * CFrame.Angles(0, -0.8 * (1 - wybicie(wiek / 0.4)), 0), 1
				end })
			end)
		end,
	}

	Efekty.WYGLADY.petla_z_klami = K.naGlowieAlboPiersi(PETLA, {
		puls = 0.5, w = 0.96, gora = 0.92, tyl = 0.1, kiwa = 0.05, pochyl = 6, szczyt = 1, odpryski = { KROPLA }, ile = 4,
		dodatki = function(b)
			local krople = { K.bryly(b, KAPKA), K.bryly(b, KAPKA) }
			return function(baza, wiek, puls, _, g)
				for i, rys in krople do
					local t = (wiek * 1.2 + i * 0.5) % 1
					rys(baza * CFrame.new((if i == 1 then -0.5 else 0.5) * g, (-1 - 1.3 * t * t) * g, 1.14 * g), 0.9 * g * math.min(1, t * 5) * math.min(1, (1 - t) * 7) * (1 + 0.5 * puls))
				end
			end
		end,
	}, { w = 0.86, x = 0 })
end

function M.zarejestruj(Efekty, ScenkiWalki)
	jad(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
	ukaszenie(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
