--[[
	ScenkaYeti — umiejętności Yeti Szronobrodego (Rimebeard Yeti, Góry) według arkuszy
	assets/refs/vfx_umiejetnosci/gory_frost_breath.jpg i gory_snow_boulder.jpg (D-326). Jedna umiejętność = jedna funkcja niżej.

	  lodowy_pocisk   Frost Breath  pod pyskiem rośnie broda z sopli, z niej wylatuje kula szronu i trzy zygzaki mrozu; kot zamarza
	                                w przezroczystej bryle lodu z czapą śniegu, bryła pęka na kostki; spowolnienie = zamarznięty szal
	  miazdzacy_cios  Snow Boulder  yeti zwija śnieg jak dywan w wielką kulę z butem, marchewką i choinką, ciska nią w kota, kula
	                                pęka na dwie skorupy; rozbita zbroja = tarcza z rozbitą na niej śnieżką

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
	Prędkość pocisku jest z wpisu krainy (swiat/gory_potwory/do_gry/walka.py), nie z wpisu ogólnego.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	yeti_szronobrody = {
		lodowy_pocisk = { styl = "pocisk", pocisk = "kula_szronu", predkosc = 12, grot = 1.2, wstrzas = 0.6, scenka = "bryla_lodu", stop = 0.07, nazwa = "Frost Breath", wyglady = { spowolnienie = "zamarzniety_szal" } },
		miazdzacy_cios = { styl = "wrecz", smuga = false, wstrzas = 0.95, kamera = "boczny", zamach = 2, dojazd = 0.3, scenka = "wielka_sniezka", stop = 0.1, nazwa = "Snow Boulder", wyglady = { zdarcie_pancerza = "tarcza_ze_sniezka" } },
	},
}
local rad = math.rad
local V = Vector3.new
local LOD, LOD_J, LOD_C, TURKUS = "#5AA2F0", "#A2CEFA", "#2A70D0", "#74DEDC"
local SNIEG = { "#EEF4FC", "#C2D2F4", "#E0C4EA" }

local function drobiazgi(K)
	return {
		BRYLA = K.przedmiot("sniegowa_bryla", { { "elipsa", 1, 0.92, 0.96, 0, 0, 0, SNIEG[1] }, { "elipsa", 0.66, 0.56, 0.7, 0.24, -0.2, 0.12, SNIEG[2] }, { "elipsa", 0.5, 0.46, 0.5, -0.3, -0.16, 0.16, SNIEG[3] } }),
		KOSTKA = K.przedmiot("kostka_lodu", { { "blok", 0.86, 0.86, 0.86, 0, 0, 0, LOD_J, 14, 26, 8 }, { "blok", 0.62, 0.62, 0.62, 0.16, 0.2, 0.2, LOD, 14, 26, 8 } }),
	}
end

------------------------------------------------------------------ FROST BREATH
local function oddech(K, Scenki, Efekty, R)
	local ruch, po, gladko, sprezyscie = K.ruch, K.po, K.gladko, K.sprezyscie

	-- bryła lodu dookoła kota (półszerokość 2,1, wysokość 5,4): krawędzie, przezroczyste ścianki, czapa śniegu, sople
	local bryla = { { "blok", 4.2, 5.2, 0.16, 0, 2.6, 2, "#C2DEFC", prz = 0.74 }, { "blok", 0.16, 5.2, 4.2, -2, 2.6, 0, LOD_J, prz = 0.7 }, { "elipsa", 5.3, 1.8, 5, 0, 5.5, 0, SNIEG[1] }, { "elipsa", 2.8, 1.5, 2.6, -0.9, 6, 0.6, SNIEG[1] }, { "elipsa", 2, 1.5, 1.6, 1.5, 5.1, 1.8, SNIEG[1] }, { "elipsa", 1.5, 1.3, 1.4, -1.7, 4.9, 1.9, SNIEG[2] } }
	for i = 1, 4 do
		local x, z = if i <= 2 then -2.1 else 2.1, if i % 2 == 0 then -2.1 else 2.1
		table.insert(bryla, { "blok", 0.62, 5.3, 0.62, x, 2.6, z, if i % 2 == 0 then LOD else LOD_J })
	end
	for _, y in { 0.2, 5.1 } do
		for i = 1, 2 do
			local b = if i == 1 then -2.1 else 2.1
			table.insert(bryla, { "blok", 4.4, 0.6, 0.56, 0, y, b, if i == 1 then LOD else LOD_J })
			table.insert(bryla, { "blok", 0.56, 0.6, 4.4, b, y, 0, if i == 1 then LOD_J else LOD })
		end
	end
	for i, q in { { -1.4, 1.5 }, { -0.7, 2.1 }, { 0.5, 1.2 }, { 1.2, 1.8 } } do
		table.insert(bryla, { "elipsa", 0.52, q[2] * 1.15, 0.52, q[1], 4.9 - q[2] * 0.4, 2.3, if i % 2 == 0 then LOD_J else TURKUS })
	end
	local BRYLA = K.przedmiot("bryla_lodu", bryla)

	-- broda z sopli: łuk u góry, z niego wiszą sople coraz dłuższe na bokach
	local broda = K.luk({ R = 2.1, szer = 0.7, gr = 0.8, n = 9, od = 8, do_ = 172, barwy = { LOD, LOD_J } })
	for i = 1, 7 do
		local a = rad(8 + 164 * (i - 0.5) / 7)
		local dl = 1.1 + 1.3 * math.abs(i - 4) / 3 + (if i % 2 == 0 then 0.35 else 0)
		table.insert(broda, { "elipsa", 0.46, dl * 1.3, 0.46, math.cos(a) * 2, math.sin(a) * 2 - dl * 0.55, 0.1, if i % 2 == 0 then LOD_C else LOD })
	end
	local BRODA = K.przedmiot("broda_z_sopli", broda)

	-- kula szronu: kłębki dookoła, za nią pięć sopli (lot w +X)
	local kula = { { "kula", 1.9, 1.9, 1.9, 0, 0, 0, LOD_J } }
	for i = 1, 8 do
		local a, h = i * 2.4, -0.75 + 0.214 * (i - 1)
		local r = math.sqrt(math.max(0, 1 - h * h)) * 0.84
		table.insert(kula, { "kula", 0.98, 0.98, 0.98, math.cos(a) * r, h * 0.84, math.sin(a) * r, if i % 3 == 0 then "#C2DEFC" elseif i % 3 == 1 then SNIEG[1] else LOD_J })
	end
	local KULA = K.przedmiot("kula_szronu", kula)
	local SOPEL = K.przedmiot("sopel_ogona", { { "elipsa", 1.9, 0.44, 0.44, -0.7, 0, 0, LOD } })
	local KLAB = K.przedmiot("klab_mrozu", { { "kula", 1.1, 1.1, 1.1, 0, 0, 0, SNIEG[1] }, { "kula", 0.8, 0.8, 0.8, 0.44, 0.24, 0.1, LOD_J } })

	-- wieniec z kanciastych brył lodu, drobiazgi i tafla
	local BLOK = K.przedmiot("lodowy_blok", { { "blok", 1.3, 1.5, 1.1, 0, 0.5, 0, LOD, 0, 12, 6 }, { "blok", 0.96, 1.24, 1, 0.1, 0.86, 0.12, LOD_J, 8, 30, -8 } })
	local KOLEC = K.przedmiot("lodowy_kolec", K.zab(2.6, 1, 0.8, LOD_J, LOD))
	local SOPELEK = K.przedmiot("maly_sopel", K.romb(1.5, 0.56, 0.44, LOD_J, LOD, 0.4))
	local tafla = { { "walec", 0.18, 5, 5, 0, 0, 0, LOD, 0, 0, 90 } }
	for i = 1, 6 do
		local a = i * 60 + 14
		table.insert(tafla, { "blok", 2.2, 0.2, 1.8, math.cos(rad(a)) * 2.3, 0, math.sin(rad(a)) * 2.3, if i % 2 == 0 then LOD else "#74B2F4", 0, -a + 20, 0 })
	end
	for _, q in { { -0.6, 0.6, 28 }, { -0.5, 0.7, -40 }, { 1.1, 1.2, 24 }, { 1, 1.3, -36 } } do
		table.insert(tafla, { "blok", 1.7, 0.26, 0.12, q[1], 0, q[2], "#EAF7FF", 0, q[3], 0 })
	end
	table.insert(tafla, { "elipsa", 1.7, 0.9, 1.3, -2.1, 0.1, -1.3, SNIEG[1] })
	table.insert(tafla, { "elipsa", 1.5, 0.8, 1.2, 2.2, 0.1, 0.9, SNIEG[1] })
	local TAFLA = K.przedmiot("tafla_lodu", tafla)

	Efekty.POCISKI.kula_szronu = K.pocisk(function(b)
		local rys, ogon = K.bryly(b, KULA), {}
		for i = 1, 5 do
			ogon[i] = K.bryly(b, SOPEL)
		end
		return function(c, wiek)
			local w = 1.1 * math.min(1, wiek * 12)
			rys(c * CFrame.Angles(0, 0, wiek * -9), w)
			for i, q in ogon do
				local a = i * 1.257
				q(c * CFrame.new(-0.9 * w, math.cos(a) * 0.72 * w, math.sin(a) * 0.72 * w) * CFrame.Angles(0, math.sin(a) * 0.26, math.cos(a) * -0.26), w * (0.86 + 0.26 * math.sin(wiek * 26 + i * 2)))
			end
		end
	end)

	Scenki.bryla_lodu = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.35, k.czas)
			local function pysk(): Vector3
				return K.punktA(A, "Pocisk", 0.6)
			end
			-- pod pyskiem narasta broda z sopli i drży przed wydechem
			ruch(fx, T + 0.3, function(b)
				local rys = K.bryly(b, BRODA)
				return function(wiek)
					local u = wiek / T
					rys(K.kuKamerze(pysk()) * CFrame.new(0, -1.2, 1.5) * CFrame.Angles(0, 0, 0.05 * math.sin(wiek * 44) * gladko(u)), 1.02 * (1 - gladko((wiek - T - 0.12) / 0.18)), nil, function(i)
						-- najpierw łuk od środka na boki, potem wyrastają sople
						return if i <= 9 then sprezyscie((u - 0.05 * math.abs(i - 5)) / 0.24) else sprezyscie((u - 0.3 - 0.05 * (i - 10)) / 0.22)
					end)
				end
			end)
			K.zlatuja(fx, { KLAB, SOPELEK }, pysk, { ile = 6, R = 4.4, czas = T * 0.94, w = 0.9, z = 1.2 })
		end,
		wypuszczenie = function(fx, k)
			local od, T = k.od, k.czas
			local cel = if k.unik then V(k.punkt.X, k.ziemia.Y + 0.8, k.punkt.Z) + k.kier * 4.6 else k.punkt
			-- trzy zygzaki mrozu biegną za kulą i po trafieniu kurczą się od strony pyska
			ruch(fx, T + 0.24, function(b)
				local l = {}
				for j = 1, 3 do
					l[j] = {}
					for i = 1, 5 do
						l[j][i] = b("blok", K.hex(if (i + j) % 2 == 0 then LOD_J else LOD), Enum.Material.SmoothPlastic)
					end
				end
				return function(wiek)
					local glowa, ogon = math.min(1, wiek / T), gladko((wiek - T * 0.8) / 0.3)
					local d = cel - od
					local os = d.Unit
					local bok = K.przodKamery(od):Cross(os)
					bok = if bok.Magnitude > 0.05 then bok.Unit else Vector3.yAxis
					for j, kawalki in l do
						local function pkt(i: number): Vector3
							local u = ogon + (glowa - ogon) * i / 5
							local zyg = (if i % 2 == 0 then 0.5 else -0.5) * (if i == 0 then 0.2 else 1)
							return od + d * u + bok * ((j - 2) * (0.6 + 1.9 * u) + zyg) + V(0, 0.1 * j, 0)
						end
						for i, czesc in kawalki do
							local p, q = pkt(i - 1), pkt(i)
							local dl = (q - p).Magnitude
							K.ust(czesc, if dl > 0.12 and glowa > ogon + 0.02 then V(0.2 + 0.07 * i, 0.2 + 0.07 * i, dl + 0.2) else Vector3.zero, if dl > 0.12 then CFrame.lookAt((p + q) / 2, q) else CFrame.new(p))
						end
					end
				end
			end)
			if k.unik then
				local za = V(k.punkt.X, k.ziemia.Y, k.punkt.Z) + k.kier * 4.6
				po(fx, T * 1.02, function()
					K.krag(fx, za, { BLOK, KOLEC }, { ile = 7, R = 1.5, czas = 0.8, w = 0.72, pochyl = 26, rosnie = 0.12, znika = 0.24, losowo = 0.16 })
					K.pokaz(fx, TAFLA, { czas = 1.05, w = 0.7, rosnie = 0.12, znika = 0.26, cf = K.kuKamerze(za) * CFrame.new(0, 0.07, 0) })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 0.95), k.punkt, k.ziemia
			local ciala = K.cialo(k.D)
			local w = math.max((ciala + 0.5) / 2.1, (K.wzrostCelu(k.D) + 0.4) / 5.6)
			local STOI = if k.konczy then 0.3 else 0.72
			K.blysk(fx, k.D, K.hex(LOD_J), 0.1)
			-- bryła lodu zatrzaskuje się na kocie od ziemi w górę, trzęsie się i pęka
			ruch(fx, STOI + 0.06, function(b)
				local rys = K.bryly(b, BRYLA)
				local c = K.kuKamerze(z) * CFrame.Angles(0, rad(-24), 0)
				return function(wiek)
					local drzy = gladko((wiek - STOI + 0.24) / 0.2)
					local sy = 0.24 + 0.76 * sprezyscie(wiek / 0.13)
					rys(c * CFrame.new(0.07 * drzy * math.sin(wiek * 90), 0, 0) * CFrame.Angles(0, 0, 0.03 * drzy * math.sin(wiek * 70)), w * (if wiek > STOI then 0 else 1), sy)
				end
			end)
			po(fx, STOI, function()
				K.rozrzut(fx, { R.KOSTKA, SOPELEK, R.KOSTKA, R.BRYLA }, { p = p + V(0, 0.8, 0), ile = if k.konczy then 6 else 11, sila = 12, gora = 11, czas = 0.9, podloga = z.Y, w = 1.05 * s })
			end)
			-- przy ziemi wybijają się kanciaste bryły lodu, z tyłu dwa wysokie kolce
			po(fx, if k.krytyk then 0.16 else 0.04, function()
				K.krag(fx, z, { BLOK }, { ile = 9, R = w * 2.1 + 0.9, czas = if k.konczy then 0.5 else 0.95, w = 1.05 * s, pochyl = 26, wys = -0.1, kolejno = 0.1, rosnie = 0.12, znika = 0.22, losowo = 0.2, przed = 0.45 })
				K.krag(fx, z, { KOLEC }, { ile = 4, R = w * 2.1 + 1.2, od = 20, do_ = 160, czas = if k.konczy then 0.5 else 0.95, w = 1.12 * s, pochyl = 24, wys = -0.1, kolejno = 0.12, rosnie = 0.14, znika = 0.22, losowo = 0.2 })
			end)
			po(fx, 0.3, function()
				K.pokaz(fx, TAFLA, { czas = 1.6, w = (w * 2.1 + 1) / 2.9, rosnie = 0.18, znika = 0.3, cf = K.kuKamerze(z) * CFrame.new(0, 0.07, 0) })
			end)
		end,
	}

	-- stan: spowolnienie = zamarznięty szal: gruby pierścień lodu na szyi, z niego wiszą sople, na wierzchu trochę śniegu
	local szal = {}
	for i = 1, 10 do
		local a = i * 36
		table.insert(szal, { "blok", 0.82, 0.86, 1.1, math.cos(rad(a)) * 1.72, 0, math.sin(rad(a)) * 1.72, if i % 3 == 0 then TURKUS elseif i % 3 == 1 then LOD_J else LOD, 0, -a, if i % 2 == 0 then 5 else -5 })
	end
	for i = 1, 7 do
		local a = 10 + i * 21
		-- krótkie, grube sople różnej długości (długie i równe wyglądały jak nogi stołka)
		local dl = 0.5 + 0.34 * ((i * 2) % 3)
		table.insert(szal, { "elipsa", 0.44, dl * 1.3, 0.44, math.cos(rad(a)) * 1.86, -0.36 - dl * 0.45, math.sin(rad(a)) * 1.86, if i % 2 == 0 then LOD_C else LOD })
	end
	table.insert(szal, { "elipsa", 1.7, 0.5, 0.9, -0.9, 0.5, 1.5, SNIEG[1], 0, 28, 0 })
	table.insert(szal, { "elipsa", 1.3, 0.46, 0.8, 1.4, 0.5, 0.9, SNIEG[1], 0, -50, 0 })
	local SZAL = K.przedmiot("zamarzniety_szal", szal)
	Efekty.WYGLADY.zamarzniety_szal = K.stan(SZAL, { puls = 0.5, w = 0.8, gora = -0.62, tyl = 0, kiwa = 0.04, szczyt = 0.6, odpryski = { R.KOSTKA, SOPELEK }, ile = 4 })
end

------------------------------------------------------------------ SNOW BOULDER
local function sniezka(K, Scenki, Efekty, R)
	local ruch, po, gladko, sprezyscie = K.ruch, K.po, K.gladko, K.sprezyscie
	local ZIEL, ZIEL_C, PIEN = "#3F9B4C", "#256C42", "#80442A"
	local SKALA, SKALA_J = "#5C5674", "#8A84A4"

	-- drobiazgi wetknięte w kulę: choinka, but, marchewka, kamień
	local choinka = { { "blok", 0.32, 0.6, 0.32, 0, -0.2, 0, PIEN } }
	for i = 1, 3 do
		for _, q in K.zab(1.15 - 0.1 * i, 1.9 - 0.42 * i, 1 - 0.22 * i, ZIEL, ZIEL_C) do
			table.insert(choinka, { q[1], q[2], q[3], q[4], q[5], q[6] + 0.62 * (i - 1) + 0.05, 0, q[8], q[9], q[10], q[11] })
		end
	end
	local but = { { "blok", 0.66, 1, 0.64, 0, 0.5, 0, "#74402A" }, { "blok", 1.2, 0.5, 0.66, 0.3, 0, 0, "#74402A" }, { "blok", 1.3, 0.16, 0.74, 0.3, -0.28, 0, "#3E2A22" }, { "blok", 0.76, 0.2, 0.74, 0, 0.94, 0, "#9C5A34" } }
	local marchewka = { { "elipsa", 0.74, 0.96, 0.7, 0, 0.34, 0, "#FF6614" }, { "elipsa", 0.54, 1.1, 0.52, 0, -0.1, 0, "#FF6614" }, { "elipsa", 0.3, 1, 0.3, 0, -0.52, 0, "#FF8630" }, { "elipsa", 0.2, 0.7, 0.2, -0.13, 1, 0, ZIEL, 0, 0, 20 }, { "elipsa", 0.2, 0.7, 0.2, 0.15, 0.98, 0, ZIEL, 0, 0, -24 } }
	local kamien = { { "blok", 1, 0.9, 0.9, 0, 0, 0, SKALA, 16, 24, 10 }, { "blok", 0.72, 0.8, 0.76, 0.06, 0.16, 0.12, SKALA_J, 34, 50, 22 } }
	local CHOINKA, BUT, MARCHEWKA, KAMIEN = K.przedmiot("choinka", choinka), K.przedmiot("but", but), K.przedmiot("marchewka", marchewka), K.przedmiot("kamien", kamien)
	-- wielka kula śniegu (promień 2,3)
	local KULA = K.przedmiot("wielka_sniezka", K.razem({ { { "kula", 4.6, 4.6, 4.6, 0, 0, 0, SNIEG[1] }, { "elipsa", 3.7, 2.3, 3.8, 0.2, -1.28, 0.2, SNIEG[3] }, { "elipsa", 2.5, 3, 3.4, 1.22, -0.5, 0.5, SNIEG[2] }, { "elipsa", 2.6, 2.1, 2.6, -1.05, 1.1, 0.8, "#FFFFFF" } } },
		{ choinka, -1.5, 1.5, 0.8, 0, 0, 44, 0.9 }, { but, -1, -1, 1.8, -20, 0, -20, 0.8 }, { marchewka, 1.8, -1.1, 1.1, 0, 0, 226, 0.9 }, { kamien, 1.3, 1.5, 1.1, 0, 0, 0, 0.9 }))
	-- dwie puste skorupy po pęknięciu (lewa; wnętrze w cieniu od strony środka)
	local pol = { { "elipsa", 2.9, 5, 4.4, -0.5, 0, 0, SNIEG[1] }, { "elipsa", 1.9, 3.9, 3.4, 0.42, 0, 0.36, "#AEBEE2" }, { "blok", 1, 1.1, 1.3, 0.3, 2, 0.6, SNIEG[1], 0, 0, 34 }, { "blok", 0.9, 1, 1.2, 0.3, -1.9, 0.7, SNIEG[2], 0, 0, 24 }, { "blok", 1.6, 1.8, 1.6, -1, 0.6, 0.9, SNIEG[2], 20, 30, 24 } }
	local SKORUPY = { K.przedmiot("lewa_skorupa", pol), K.przedmiot("prawa_skorupa", K.lustro(pol)) }
	-- śnieg zwijany jak rolada: krążek z rowkiem w spiralę i płat, który jeszcze leży
	local zwoj = { { "walec", 1.9, 3.8, 3.8, 0, 0, 0, SNIEG[1], 0, 90, 0 }, { "walec", 1.7, 4.06, 4.06, 0, 0, -0.16, SNIEG[2], 0, 90, 0 }, { "blok", 3.2, 0.46, 1.9, -1.6, -1.72, 0, SNIEG[1], 0, 0, -3 }, { "blok", 3, 0.22, 1.8, -1.6, -1.98, 0, SNIEG[2], 0, 0, -3 } }
	do
		local pkt, krok = K.spirala(11, 0.26, 1.5, 1.9, 250)
		for _, q in pkt do
			table.insert(zwoj, { "blok", krok * 1.24, 0.2, 0.2, q[1], q[2], 0.94, "#97AAD8", 0, 0, q[3] })
		end
	end
	local ZWOJ = K.przedmiot("zwijany_snieg", zwoj)
	local BRYLY2 = K.przedmiot("kopka_sniegu", { { "elipsa", 1.7, 1.5, 1.5, 0, 0.4, 0, SNIEG[1] }, { "elipsa", 1.1, 1, 1, 0.6, 0.2, 0.3, SNIEG[2] } })
	local GALAZKA = K.przedmiot("galazka", { { "blok", 0.16, 1.2, 0.16, 0, 0.2, 0, PIEN }, { "blok", 0.2, 0.7, 0.2, -0.22, 0.42, 0, ZIEL, 0, 0, 42 }, { "blok", 0.2, 0.7, 0.2, 0.22, 0.62, 0, ZIEL_C, 0, 0, -42 } })
	local PLAMA = K.przedmiot("sniezna_plama", { { "walec", 0.26, 4.6, 4.6, 0, 0, 0, SNIEG[1], 0, 0, 90 }, { "elipsa", 2.6, 0.5, 2, 2.3, 0, 0.4, SNIEG[1] }, { "elipsa", 2.4, 0.5, 2, -2.2, 0, 0.8, SNIEG[1] }, { "elipsa", 2, 0.5, 1.8, -1.2, 0, -2, SNIEG[2] }, { "elipsa", 2.2, 0.5, 1.8, 1.3, 0, -1.9, SNIEG[1] }, { "elipsa", 2, 0.5, 1.6, 0.4, 0, 2.3, SNIEG[2] },
		{ "elipsa", 1.7, 1.1, 1.3, 1.5, 0.2, -1.2, SNIEG[1] }, { "blok", 0.5, 0.4, 0.5, -1.6, 0.12, -0.6, SKALA, 0, 20, 0 }, { "blok", 0.42, 0.4, 0.4, 1.9, 0.12, 0.9, SKALA, 0, 50, 0 }, { "blok", 0.36, 0.36, 0.36, -0.7, 0.12, 1.6, SKALA_J, 0, 10, 0 } })

	Scenki.wielka_sniezka = {
		start = function(fx, k)
			local A, D, T = k.A, k.D, math.max(0.6, k.czas)
			local z = D:cfZiemi().Position
			local za = z + k.kier * 4.2 - K.przodKamery(z) * 3
			local LOT = math.min(0.26, T * 0.3)
			local function rece(): Vector3
				return K.punktA(A, "Bron", 0.9)
			end
			-- śnieg zwija się przed yeti jak dywan i rośnie
			local ZW = T * 0.42
			ruch(fx, ZW, function(b)
				local rys = K.bryly(b, ZWOJ)
				return function(wiek, u)
					local a = A:cfZiemi().Position
					local _, zn = K.ukladCiosu(a, k.kier)
					local g = (0.5 + 0.62 * gladko(u)) * sprezyscie(u / 0.16) * (1 - gladko((u - 0.86) / 0.14))
					local c = K.kuKamerze(a + k.kier * (4.6 - 1.6 * u)) * CFrame.new(0, 1.9 * g, 1.4)
					rys(c * CFrame.Angles(0, if zn > 0 then math.pi else 0, 0) * CFrame.Angles(0, 0, 1.2 * (1 - u)), g)
				end
			end)
			-- gotowa kula w łapach nad głową, potem lot łukiem prosto w kota
			local meta = if k.unik then za + V(0, 1.6, 0) else V(z.X, z.Y + 2.6, z.Z)
			po(fx, ZW * 0.9, function()
				ruch(fx, T - ZW * 0.9, function(b)
					local rys = K.bryly(b, KULA)
					local od: Vector3? = nil
					return function(wiek)
						local t = wiek - (T - ZW * 0.9 - LOT)
						local g = 0.92 * sprezyscie(wiek / 0.2)
						local p = rece() + V(0, 1.5, 0)
						if t > 0 then
							od = od or p
							local u = math.min(1, t / LOT)
							p = (od :: Vector3) + (meta - (od :: Vector3)) * u + V(0, 1.4 * math.sin(u * math.pi), 0)
						end
						local _, zn = K.ukladCiosu(p, k.kier)
						rys(K.kuKamerze(p) * CFrame.Angles(0, 0, (if t > 0 then t * 13 else 0.08 * math.sin(wiek * 30)) * zn * -1), g)
					end
				end)
			end)
			-- za kulą zostaje łuk ze śnieżnych brył i gałązek
			po(fx, T - LOT, function()
				local od = rece() + V(0, 1.5, 0)
				ruch(fx, LOT + 0.34, function(b)
					local l = {}
					for i = 1, 7 do
						l[i] = K.bryly(b, if i == 3 or i == 6 then GALAZKA else R.BRYLA)
					end
					return function(wiek)
						for i, rys in l do
							local u = 0.06 + 0.125 * (i - 1)
							local t = wiek - LOT * (u + 0.1)
							local p = od + (meta - od) * u + V(0, 1.4 * math.sin(u * math.pi) - 9 * math.max(t, 0) ^ 2, 0)
							rys(K.kuKamerze(p) * CFrame.Angles(0, 0, i + wiek * 5), if t > 0 then (0.4 + 0.12 * i) * math.min(1, t * 20) * (1 - gladko((t - 0.14) / 0.24)) else 0)
						end
					end
				end)
			end)
			if k.unik then
				po(fx, T, function()
					for i, bok in { -1, 1 } do
						K.pokaz(fx, SKORUPY[i], { czas = 0.7, w = 0.62, rosnie = 0.06, znika = 0.22, ruch = function(_, u)
							return K.kuKamerze(za + V(0, 1.5, 0)) * CFrame.new(bok * (0.9 + 1.4 * gladko(u * 1.6)), -0.5 * u, 0) * CFrame.Angles(0, 0, bok * -0.5 * gladko(u * 1.4))
						end })
					end
					K.rozrzut(fx, { R.BRYLA, BUT, R.BRYLA, MARCHEWKA, R.BRYLA, KAMIEN }, { p = za + V(0, 1.4, 0), ile = 6, sila = 9, gora = 11, czas = 0.9, podloga = z.Y, w = 0.9 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 1), k.punkt, k.ziemia
			local ciala = K.cialo(k.D)
			K.blysk(fx, k.D, K.hex(SNIEG[2]), 0.1)
			-- kula pęka: dwie skorupy rozchylają się na boki, kot zostaje pośrodku
			for i, bok in { -1, 1 } do
				ruch(fx, if k.konczy then 0.5 else 0.74, function(b)
					local rys = K.bryly(b, SKORUPY[i])
					local c = K.kuKamerze(V(p.X, z.Y + 2.5 * s, p.Z)) * CFrame.new(0, 0, -0.3)
					return function(wiek, u)
						local x = K.wybicie(u * 1.5)
						local pada = gladko((u - 0.3) / 0.5)
						rys(c * CFrame.new(bok * (ciala + 0.5 + 1.7 * s * x), -1 * s * pada, 0) * CFrame.Angles(0, 0, bok * (-0.12 - 0.7 * pada)), 0.96 * s * (1 - gladko((u - 0.76) / 0.24)), 1 + 0.12 * math.exp(wiek * -14))
					end
				end)
			end
			-- bryły śniegu wylatują niskim wieńcem, dalej lecą wszystkie graty z kuli
			po(fx, if k.krytyk then 0.16 else 0.02, function()
				K.krag(fx, z, { BRYLY2 }, { ile = 9, R = ciala + 1.6 * s, czas = if k.konczy then 0.5 else 0.8, w = 0.95 * s, kolejno = 0.05, rosnie = 0.1, znika = 0.26, losowo = 0.25, przed = 0.66, ruch = function(wiek, i)
					return 0.7 + 0.46 * K.wybicie(wiek / 0.4), 0.9 * math.sin(math.clamp(wiek / 0.34, 0, 1) * math.pi), CFrame.Angles(0, i, 0), 1
				end })
			end)
			po(fx, if k.krytyk then 0.36 else 0.04, function()
				K.rozrzut(fx, { BUT, R.BRYLA, MARCHEWKA, CHOINKA, KAMIEN, R.BRYLA, GALAZKA }, { p = p, ile = if k.krytyk then 5 else 8, sila = 12, gora = 15, czas = 1.05, podloga = z.Y, w = 0.98 * s })
			end)
			po(fx, if k.konczy then 0.36 else 0.5, function()
				K.pokaz(fx, PLAMA, { czas = 1.4, w = (ciala + 1.6) / 3.1, rosnie = 0.16, znika = 0.3, cf = K.kuKamerze(z) * CFrame.new(0, 0.07, 0) })
			end)
		end,
	}

	-- stan: zdarcie pancerza = pęknięta tarcza z rozbitą śnieżką na środku, nad nią krążą trzy śnieżki
	local tarcza = K.krazki({ { 1.62, "#4C485E" }, { 1.42, "#827E98" }, { 1.24, "#625E78" } }, 0.36, 0.1)
	for _, q in { { "kula", 1.5, 1.3, 1, 0, 0, 0.36, SNIEG[1] }, { "elipsa", 0.9, 0.7, 0.7, -0.62, 0.36, 0.34, SNIEG[2] }, { "elipsa", 0.8, 0.7, 0.7, 0.6, -0.34, 0.34, SNIEG[3] }, { "elipsa", 0.6, 0.5, 0.5, 0.52, 0.5, 0.34, SNIEG[1] },
		{ "blok", 0.2, 0.8, 0.66, 0.92, 1.16, 0, "#2C3440", 0, 0, -30 }, { "blok", 0.16, 0.6, 0.66, 0.7, 0.8, 0.02, "#2C3440", 0, 0, 26 }, { "blok", 0.2, 0.7, 0.66, -0.96, -1.1, 0, "#2C3440", 0, 0, -36 } } do
		table.insert(tarcza, q)
	end
	local TARCZA = K.przedmiot("tarcza_ze_sniezka", K.razem({ tarcza, 0, 1.6, 0, 0, 0, 10 }))
	local MALA = K.przedmiot("mala_sniezka", { { "kula", 0.62, 0.62, 0.62, 0, 0, 0, SNIEG[1] } })
	Efekty.WYGLADY.tarcza_ze_sniezka = K.stan(TARCZA, {
		puls = 0.5, w = 0.8, gora = 0.7, tyl = 0.1, kiwa = 0.05, szczyt = 3.5, odpryski = { R.BRYLA }, ile = 4,
		dodatki = function(b)
			local l = { K.bryly(b, MALA), K.bryly(b, MALA), K.bryly(b, MALA) }
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local a = wiek * (3 + 3 * puls) + i * 2.094
					rys(baza * CFrame.new(math.cos(a) * 1.9 * g, (3 + 0.16 * math.sin(a * 2)) * g, math.sin(a) * 1.1 * g), g)
				end
			end
		end,
	})
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	local K, Scenki = ScenkiWalki.narzedzia, ScenkiWalki.SCENKI
	local R = drobiazgi(K)
	oddech(K, Scenki, Efekty3D, R)
	sniezka(K, Scenki, Efekty3D, R)
end

return M
