--[[
	ScenkaPiaskowir — umiejętności Piaskowira (Sandwhirl) według arkuszy assets/refs/vfx_umiejetnosci/pustynia_molten_glass.jpg
	i pustynia_sand_wall.jpg (D-326). Jedna umiejętność = jedna funkcja niżej.

	  kula_ognia  Molten Glass  wielka kropla roztopionego szkła rozchlapuje się na kocie i zastyga w sześć zawiniętych wstęg
	                            (dół świeci na pomarańczowo, czubek już turkusowy), wstęgi pękają; potem płomyk z dmuchanego szkła
	  bariera     Sand Wall     cztery strugi piasku wspinają się po spirali, z ziemi wyrasta zamek z piasku z chorągiewkami;
	                            potem krążą klocki blanków, a cios robi wgniecenie w kawałku muru

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	piaskowir = {
		kula_ognia = { styl = "pocisk", pocisk = "kropla_szkla", predkosc = 15, grot = 1.3, wstrzas = 0.6, scenka = "zastygle_szklo", stop = 0.08, nazwa = "Molten Glass", wyglady = { podpalenie = "szklany_plomyk" } },
		bariera = { styl = "na_siebie", aura = "wir_piasku", scenka = "zamek_z_piasku", wstrzas = 0.3, nazwa = "Sand Wall", wyglady = { bariera = "krazace_blanki" } },
	},
}
local rad = math.rad
local V = Vector3.new

------------------------------------------------------------------ MOLTEN GLASS
local function szklo(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local ZAR_J, ZAR, ZAR_C = "#FFD54A", "#FF8A22", "#E8481E"
	local SZKLO_J, SZKLO, SZKLO_C, STYGNIE = "#B4F2E8", "#4FC4B8", "#2B8C90", "#F0A070"
	local PIACH, PIACH_J = "#7E4632", "#A5664A"

	-- sznur, który stygnie: kolejne kawałki od żółtego przez pomarańcz do turkusu
	local function stygnacy(p, gl: number, gl2: number, z: number, ile: number)
		local l = K.sznur(p, gl, gl2, z, { SZKLO }, 2.5)
		for i, q in l do
			if i <= ile then
				q[8], q.neon = if i == 1 and ile > 1 then ZAR_J else ZAR, true
			elseif i == ile + 1 then
				q[8] = STYGNIE
			elseif i == ile + 3 then
				q[8] = SZKLO_J
			end
		end
		return l
	end

	-- taśma szkła zwinięta jak wstążka: płaskie bloki wzdłuż łamanej { x, y, grubość }, szerokie w głąb
	local function tasma(p, glab: number, barwy, zarow: number)
		local l = {}
		for i = 1, #p - 1 do
			local a, b = p[i], p[i + 1]
			local dx, dy = b[1] - a[1], b[2] - a[2]
			l[i] = { "blok", math.sqrt(dx * dx + dy * dy) + a[3] * 0.55, a[3], glab * (1 - 0.035 * i), (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, 0, barwy[i] or barwy[#barwy], 0, 0, math.deg(math.atan2(dy, dx)), neon = i <= zarow }
		end
		return l
	end

	-- pocisk: wielka kropla, za nią dwie skręcone nitki szkła
	local KROPLA = K.przedmiot("kropla_szkla", { { "elipsa", 2.9, 2.3, 2.3, 0, 0, 0, ZAR_C, neon = true }, { "elipsa", 2.2, 1.24, 1.3, -1.14, 0.04, 0, ZAR_C, neon = true }, { "elipsa", 2.5, 1.86, 2.46, 0.16, 0.04, 0, ZAR, neon = true },
		{ "elipsa", 1.7, 0.72, 1.4, -1.04, 0.06, 0, ZAR, neon = true }, { "elipsa", 1.42, 1.2, 2.6, 0.5, 0.08, 0, ZAR_J, neon = true } })
	local NIC_Z = K.przedmiot("goraca_nitka", { { "elipsa", 1.1, 0.42, 0.42, 0, 0, 0, ZAR, neon = true } })
	local NIC_S = K.przedmiot("zimna_nitka", { { "elipsa", 1.1, 0.42, 0.42, 0, 0, 0, SZKLO } })
	local PACIOREK_Z = K.przedmiot("goracy_paciorek", { { "kula", 0.6, 0.6, 0.6, 0, 0, 0, ZAR, neon = true }, { "elipsa", 0.3, 0.26, 0.64, -0.06, 0.08, 0, ZAR_J, neon = true } })
	local PACIOREK_S = K.przedmiot("zimny_paciorek", { { "kula", 0.56, 0.56, 0.56, 0, 0, 0, SZKLO }, { "elipsa", 0.26, 0.22, 0.6, -0.08, 0.1, 0, SZKLO_J } })

	-- zbieranie: rozżarzony paciorek w dwóch obręczach z grudek piachu
	local obrecz = K.luk({ R = 1.5, szer = 0.3, gr = 0.34, n = 10, barwy = { PIACH, PIACH_J } })
	for i = 1, 4 do
		local a = rad(i * 90 - 25)
		table.insert(obrecz, { "blok", 0.54, 0.54, 0.54, math.cos(a) * 1.5, math.sin(a) * 1.5, 0, if i % 2 == 0 then PIACH else PIACH_J, 20 * i, 30, 25 * i })
	end
	local OBRECZ = K.przedmiot("obrecz_z_grudek", obrecz)
	local JADRO = K.przedmiot("rozzarzony_paciorek", { { "kula", 1.4, 1.4, 1.4, 0, 0, 0, ZAR_C, neon = true }, { "elipsa", 1.16, 1.16, 1.5, 0.02, 0.04, 0, ZAR, neon = true }, { "elipsa", 0.6, 0.54, 1.6, -0.12, 0.16, 0, ZAR_J, neon = true } })

	-- zastygła wstęga: rośnie z ziemi, czubek zawija się na zewnątrz (w +X)
	local wstega = K.razem({ tasma({ { 0.34, 0, 0.5 }, { 0.02, 0.5, 0.48 }, { -0.16, 1.1, 0.44 }, { -0.04, 1.72, 0.4 }, { 0.36, 2.22, 0.36 }, { 0.94, 2.36, 0.34 }, { 1.36, 1.98, 0.32 }, { 1.24, 1.5, 0.3 }, { 0.8, 1.52, 0.28 } }, 1.16,
		{ ZAR_J, ZAR, STYGNIE, SZKLO, SZKLO_J, SZKLO, SZKLO_C, SZKLO_C }, 2), 0, 0, 0, 0, -26, 0 })
	local WSTEGA, WSTEGA_L = K.przedmiot("wstega_szkla", wstega), K.przedmiot("wstega_szkla_w_lewo", K.lustro(wstega))
	-- kawałek szkła z rozżarzonym brzegiem (−Y = do środka) i drobiazgi
	local TAFLA = K.przedmiot("tafla_z_zarem", { { "blok", 1.16, 1.3, 0.34, 0, 0.16, 0, SZKLO, 0, 0, 6 }, { "blok", 0.6, 1.62, 0.42, -0.2, 0.24, 0, SZKLO_J, 0, 0, -9 }, { "blok", 1.1, 0.3, 0.46, 0, -0.58, 0, ZAR, 0, 0, 6, neon = true } })
	local ODLAMEK = K.przedmiot("odlamek_szkla", { { "blok", 0.7, 0.8, 0.24, 0, 0.06, 0, SZKLO, 0, 0, 20 }, { "blok", 0.64, 0.18, 0.3, 0.1, -0.36, 0, ZAR, 0, 0, 20, neon = true } })
	local NITKA = K.przedmiot("skrecona_nitka", stygnacy({ { -0.6, -0.16, 0.34 }, { -0.32, 0.2, 0.34 }, { 0, 0, 0.34 }, { 0.32, -0.2, 0.34 }, { 0.6, 0.16, 0.34 } }, 0.34, 0.34, 0, 1))
	local GRUDA = K.przedmiot("gruda_piachu", { { "blok", 0.74, 0.6, 0.62, 0, 0, 0, PIACH, 14, 24, 18 }, { "blok", 0.5, 0.64, 0.54, 0.1, 0.08, 0, PIACH_J, -18, 50, -24 } })
	-- kałuża zastygłego szkła: falisty turkusowy brzeg, żar w środku, cztery pęknięcia
	local kaluza = { { "walec", 0.12, 4.3, 4.3, 0, 0, 0, SZKLO, 0, 0, 90 }, { "walec", 0.18, 2.9, 2.9, 0, 0, 0, STYGNIE, 0, 0, 90 }, { "walec", 0.22, 2.2, 2.2, 0, 0, 0, ZAR, 0, 0, 90, neon = true }, { "walec", 0.26, 1.2, 1.2, 0, 0, 0, ZAR_J, 0, 0, 90, neon = true } }
	for i = 1, 4 do
		local a = i * 90
		table.insert(kaluza, { "walec", 0.1, 2.3, 2.3, math.cos(rad(a)) * 1.36, 0, math.sin(rad(a)) * 1.36, if i % 2 == 0 then SZKLO_J else SZKLO, 0, 0, 90 })
		table.insert(kaluza, { "blok", 0.84, 0.24, 0.15, math.cos(rad(a + 45)) * 1.62, 0, math.sin(rad(a + 45)) * 1.62, SZKLO_C, 0, -a - 45, 0 })
	end
	local KALUZA = K.przedmiot("kaluza_szkla", kaluza)

	Efekty.POCISKI.kropla_szkla = K.pocisk(function(b)
		local glowa, nitki, paciorki = K.bryly(b, KROPLA), {}, {}
		for i = 1, 14 do
			nitki[i] = K.bryly(b, if i <= 8 then NIC_Z else NIC_S)
		end
		for i = 1, 4 do
			paciorki[i] = K.bryly(b, if i <= 2 then PACIOREK_Z else PACIOREK_S)
		end
		return function(c, wiek, u)
			local w = (0.5 + 0.55 * gladko(u / 0.6)) * math.min(1, wiek * 14)
			local drga = 0.1 * math.sin(wiek * 26)
			glowa(c * CFrame.Angles(0.3 * math.sin(wiek * 9), 0, 0), w * (1 + drga * 0.5), 1 - drga)
			for i, rys in nitki do
				local s = math.ceil(i / 2) / 7
				local a = wiek * 16 - s * 7 + (i % 2) * math.pi
				local r = (0.5 - 0.3 * s) * w
				rys(c * CFrame.new((-1.7 - 3.6 * s) * w, math.sin(a) * r, math.cos(a) * r) * CFrame.Angles(0, 0, -0.7 * math.cos(a)), w * (1.2 - 0.75 * s) * (if wiek * 14 > s * 5 then 1 else 0))
			end
			for i, rys in paciorki do
				rys(c * CFrame.new((-2.3 - 1.05 * i) * w, (0.95 + 0.16 * i) * math.sin(wiek * 7 + i * 1.9) * w, 0.6), w * (1.1 - 0.16 * i))
			end
		end
	end)

	-- wstęgi wokół miejsca, każda zawija się na zewnątrz ekranu
	local function wstegi(fx, z: Vector3, R: number, s: number, ile: number, czas: number)
		local l = {}
		for i = 1, ile do
			l[i] = if math.cos(rad(25 + 360 * (i - 1) / ile)) > 0 then WSTEGA else WSTEGA_L
		end
		K.krag(fx, z, l, { ile = ile, R = R, od = 25, do_ = 385, czas = czas, w = s, kolejno = 0.12, rosnie = 0.16, znika = 0.12, przed = 0.5, doWidza = true, ruch = function(wiek, i)
			return 1, 0, CFrame.Angles(0, 0, 0.16 * math.exp(wiek * -6) * math.sin(wiek * 28 + i)), 1
		end })
	end

	Scenki.zastygle_szklo = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local function dlon(): Vector3
				return K.punktA(A, "Pocisk", 0.8)
			end
			ruch(fx, T + 0.05, function(b)
				local o1, o2, jadro = K.bryly(b, OBRECZ), K.bryly(b, OBRECZ), K.bryly(b, JADRO)
				return function(wiek)
					local u = wiek / T
					local c = K.kuKamerze(dlon()) * CFrame.new(0, 0, 0.9)
					local g = 1.05 * sprezyscie(u / 0.3) * (1 - 0.4 * gladko((u - 0.45) / 0.5)) * (1 - gladko((u - 0.92) / 0.08))
					o1(c * CFrame.Angles(0, 0, 0.7) * CFrame.Angles(rad(62), 0, 0) * CFrame.Angles(0, 0, wiek * 6), g)
					o2(c * CFrame.Angles(0, 0, -0.7) * CFrame.Angles(rad(62), 0, 0) * CFrame.Angles(0, 0, wiek * -6), g)
					local puchnie = 1 + 0.08 * math.sin(wiek * 22)
					jadro(c, (0.35 + 0.95 * gladko(u)) * math.min(1, wiek * 10) * puchnie, 2 - puchnie)
				end
			end)
			K.zlatuja(fx, { GRUDA, PACIOREK_S, PACIOREK_Z }, dlon, { ile = 8, R = 3.4, czas = T, w = 0.85, z = 0.7 })
		end,
		wypuszczenie = function(fx, k)
			local _, zn = K.ukladCiosu(k.od, k.kier)
			K.wachlarz(fx, { GRUDA, PACIOREK_Z }, { p = k.od, katy = if zn > 0 then { 62, 104, 146, 188, 230, 272 } else { 118, 76, 34, -8, -50, -92 }, R0 = 0.8, R1 = 2.8, czas = 0.38, w = 0.95, blizej = 0.3, obrot = 90 })
			if k.unik then
				-- pudło: kropla rozlewa się za kotem i zastyga na ziemi
				local za = V(k.punkt.X, k.ziemia.Y, k.punkt.Z) + k.kier * 5
				po(fx, k.czas * 1.03, function()
					K.pokaz(fx, KALUZA, { czas = 1.05, w = 0.7, rosnie = 0.12, znika = 0.24, cf = K.kuKamerze(za) * CFrame.new(0, 0.08, 0) })
					wstegi(fx, za, 1.1, 0.6, 5, 0.85)
					K.rozrzut(fx, { PACIOREK_Z, NITKA, PACIOREK_S }, { p = za + V(0, 0.8, 0), ile = 5, sila = 8, gora = 11, czas = 0.8, podloga = za.Y, w = 0.9 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 0.95), k.punkt, k.ziemia
			local R = math.max(1.9 * s, K.cialo(k.D) + 0.4)
			K.blysk(fx, k.D, K.hex(ZAR), 0.09)
			-- chlust: tafle z rozżarzonym brzegiem rozlatują się w wieńcu, środek zostaje pusty
			K.wachlarz(fx, TAFLA, { p = p, ile = if k.krytyk then 6 else 9, R0 = 1.4 * s, R1 = 3.9 * s, czas = 0.46, w = 1.02 * s, blizej = 0.8, losowo = 0.14 })
			po(fx, if k.krytyk then 0.16 else 0.07, function()
				wstegi(fx, z, R, 1.02 * s, 6, if k.konczy then 0.5 else 0.74)
				K.pokaz(fx, KALUZA, { czas = 1.5, w = R / 2.1, rosnie = 0.14, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0) })
			end)
			po(fx, 0.14, function()
				K.rozrzut(fx, { PACIOREK_Z, GRUDA, PACIOREK_S, NITKA }, { p = p, ile = if k.krytyk then 3 else 5, sila = 10, gora = 13, czas = 0.9, podloga = z.Y, w = s })
			end)
			-- wstęgi stygną i pękają wszystkie naraz
			po(fx, if k.konczy then 0.5 elseif k.krytyk then 0.84 else 0.74, function()
				K.rozrzut(fx, { ODLAMEK, NITKA, ODLAMEK, PACIOREK_S }, { p = z + V(0, 1.4 * s, 0), ile = 8, sila = 9, gora = 9, czas = 0.75, podloga = z.Y, w = 0.95 * s })
			end)
		end,
	}

	-- stan: podpalenie = krzywy płomyk z dmuchanego szkła, z dołu kapią trzy krople
	local plomyk = { { "elipsa", 1.72, 1.7, 1.1, 0, 0.8, 0, ZAR, neon = true }, { "elipsa", 1.16, 1.06, 1.26, 0.04, 0.62, 0, ZAR_J, neon = true } }
	for _, q in stygnacy({ { 0.02, 1.5, 1.06 }, { -0.12, 2.1, 0.72 }, { 0.1, 2.62, 0.56 }, { 0.54, 2.86, 0.46 }, { 0.84, 2.58, 0.36 }, { 0.62, 2.34, 0.26 } }, 0.8, 0.4, 0, 1) do
		table.insert(plomyk, q)
	end
	for _, q in stygnacy({ { -0.62, 1.2, 0.5 }, { -0.9, 1.62, 0.36 }, { -0.7, 1.9, 0.26 } }, 0.5, 0.34, 0, 1) do
		table.insert(plomyk, q)
	end
	local PLOMYK = K.przedmiot("szklany_plomyk", plomyk)
	local KAPKA = K.przedmiot("kapka_szkla", { { "elipsa", 0.34, 0.5, 0.34, 0, 0, 0, ZAR, neon = true }, { "elipsa", 0.18, 0.4, 0.2, 0, 0.2, 0, ZAR_J, neon = true } })
	Efekty.WYGLADY.szklany_plomyk = K.stan(PLOMYK, {
		puls = 0.6, w = 0.66, gora = 0.66, tyl = 0.1, kiwa = 0.09, szczyt = 2.9, odpryski = { PACIOREK_Z, ODLAMEK }, ile = 4,
		ruch = function(wiek, puls)
			local x = 0.05 * math.sin(wiek * 9) + 0.16 * puls * math.sin(wiek * 30)
			return nil, 1 + x, 1 - x
		end,
		dodatki = function(b)
			local l = { K.bryly(b, KAPKA), K.bryly(b, KAPKA), K.bryly(b, KAPKA) }
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local u = (wiek * (0.8 + 0.9 * puls) + i * 0.33) % 1
					rys(baza * CFrame.new((i - 2) * 0.62 * g, (0.1 - 2.4 * u * u) * g, 0.5 * g), g * 1.1 * math.min(1, u * 6) * (1 - u ^ 5))
				end
			end
		end,
	})
end

------------------------------------------------------------------ SAND WALL
local function zamek(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local PIA, PIA_J, PIA_C = "#D07848", "#EE945C", "#914A30"
	local FLAGA, FLAGA_J, KREM, CZER, BRAZ = "#14A394", "#5FDCC8", "#FFE9CF", "#E2382C", "#6E4430"

	-- chorągiewka: patyk i turkusowy trójkąt
	local choragiewka = K.razem({ { { "walec", 1.3, 0.12, 0.12, 0, 0.65, 0, BRAZ, 0, 0, 90 } } }, { K.zab(0.9, 0.66, 0.12, FLAGA, FLAGA_J), 0.05, 0.96, 0, 0, 0, -90 })
	-- wieża z wiaderka: walec, szersza korona, cztery zęby, chorągiewka
	local wieza = { { "walec", 2.1, 1.5, 1.5, 0, 1.05, 0, PIA, 0, 0, 90 }, { "walec", 0.62, 1.86, 1.86, 0, 2.2, 0, PIA_J, 0, 0, 90 } }
	for i = 1, 4 do
		local a = rad(i * 90 - 45)
		table.insert(wieza, { "blok", 0.5, 0.42, 0.5, math.cos(a) * 0.68, 2.66, math.sin(a) * 0.68, PIA_J, 0, -i * 90 + 45, 0 })
	end
	local WIEZA = K.przedmiot("wieza_z_wiaderka", K.razem({ wieza }, { choragiewka, 0, 2.4, 0 }))
	local MUR = K.przedmiot("mur_z_piasku", { { "blok", 2.7, 1.3, 0.62, 0, 0.65, 0, PIA }, { "blok", 2.7, 0.22, 0.74, 0, 1.24, 0, PIA_J }, { "blok", 0.52, 0.42, 0.62, -0.86, 1.54, 0, PIA_J }, { "blok", 0.52, 0.42, 0.62, 0, 1.54, 0, PIA_J }, { "blok", 0.52, 0.42, 0.62, 0.86, 1.54, 0, PIA_J } })
	-- strugi piasku: kawałki spirali, coraz cieńsze ku górze; długie, żeby zachodziły na siebie
	local STRUGI, ILE = {}, 7
	for i = 1, ILE do
		local gr = 1.5 - 0.13 * i
		STRUGI[i] = K.przedmiot("struga_piasku_" .. i, { { "elipsa", 3.7, gr, gr * 0.8, 0, 0, 0, PIA }, { "elipsa", 3.1, gr * 0.42, gr * 0.86, 0, gr * 0.24, 0, PIA_J } })
	end

	-- grabiony piasek na ziemi: pięć krążków na przemian ciemniejszych i jaśniejszych, na nich muszle (promień 1)
	local kregi = {}
	for i = 1, 5 do
		local d = 3.1 - 0.42 * (i - 1)
		table.insert(kregi, { "walec", 0.05 + 0.016 * i, d, d, 0, 0, 0, if i % 2 == 0 then PIA_J else PIA, 0, 0, 90 })
	end
	local KREGI = K.przedmiot("grabiony_piasek", kregi)
	local MUSZLA = K.przedmiot("muszla", { { "elipsa", 1.06, 0.9, 0.3, 0, 0.46, 0, KREM }, { "blok", 0.46, 0.24, 0.22, 0, 0.06, 0, "#E9B48C" }, { "elipsa", 0.13, 0.78, 0.38, 0, 0.46, 0, "#E9B48C" }, { "elipsa", 0.13, 0.7, 0.36, -0.24, 0.45, 0, "#E9B48C", 0, 0, 24 }, { "elipsa", 0.13, 0.7, 0.36, 0.24, 0.45, 0, "#E9B48C", 0, 0, -24 } })
	local GRUDA = K.przedmiot("gruda_mokrego_piasku", { { "blok", 0.8, 0.66, 0.68, 0, 0, 0, PIA, 14, 24, 18 }, { "blok", 0.56, 0.7, 0.6, 0.1, 0.08, 0, PIA_J, -18, 50, -24 } })
	local LOPATKA = K.przedmiot("czerwona_lopatka", { { "blok", 0.18, 1, 0.18, 0, 0.44, 0, CZER }, { "blok", 0.64, 0.74, 0.16, 0, -0.36, 0, CZER }, { "blok", 0.54, 0.2, 0.2, 0, 0.98, 0, "#FF6A55" } })
	local CHORAGIEWKA = K.przedmiot("choragiewka", choragiewka)
	local BLANK = K.przedmiot("klocek_blanku", { { "blok", 0.66, 0.62, 0.66, 0, 0, 0, PIA }, { "blok", 0.68, 0.2, 0.68, 0, 0.24, 0, PIA_J } })
	-- kawałek muru po ciosie: dołek z pęknięciami
	local WGNIECIENIE = K.przedmiot("wgnieciony_mur", { { "blok", 2.5, 2, 0.7, 0, -0.2, 0, PIA }, { "blok", 0.56, 0.5, 0.7, -0.92, 1.02, 0, PIA_J }, { "blok", 0.56, 0.5, 0.7, 0, 1.02, 0, PIA_J }, { "blok", 0.56, 0.5, 0.7, 0.92, 1.02, 0, PIA_J },
		{ "blok", 1.06, 0.92, 0.1, 0.06, -0.1, 0.34, PIA_C, 0, 0, 12 }, { "blok", 0.86, 0.96, 0.12, 0.02, -0.12, 0.34, PIA_C, 0, 0, 52 }, { "blok", 0.66, 0.54, 0.16, 0.12, -0.16, 0.34, "#6B3B28", 0, 0, 24 },
		{ "blok", 0.62, 0.1, 0.1, -0.66, 0.3, 0.33, PIA_C, 0, 0, -34 }, { "blok", 0.44, 0.1, 0.1, 0.5, 0.5, 0.33, PIA_C, 0, 0, 58 }, { "blok", 0.56, 0.1, 0.1, 0.8, -0.3, 0.33, PIA_C, 0, 0, -14 }, { "blok", 0.5, 0.1, 0.1, -0.5, -0.72, 0.33, PIA_C, 0, 0, 48 } })

	Scenki.zamek_z_piasku = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local R, h = K.promienPostaci(A), K.wzrostCelu(A)
			-- trzy strugi wspinają się po spirali wokół ciała, a przed samym zaklęciem spływają z powrotem w ziemię
			ruch(fx, T, function(b)
				local l = {}
				for i = 1, 3 * ILE do
					l[i] = K.bryly(b, STRUGI[(i - 1) % ILE + 1])
				end
				return function(wiek, u)
					local uklad = K.kuKamerze(A:cfZiemi().Position)
					local splywa = gladko((u - 0.84) / 0.16)
					local w = (R + 0.3) / 4
					for i, rys in l do
						local s = ((i - 1) % ILE + 0.5) / ILE
						local kat = math.floor((i - 1) / ILE) * 2.094 + s * 2.7 + wiek * 4.4
						local Rs = (R + 0.3) * (1.1 - 0.3 * s)
						rys(uklad * CFrame.new(math.cos(kat) * Rs, 0.4 + s * h * 0.86 * (1 - splywa), math.sin(kat) * Rs * -1) * CFrame.Angles(0, kat + math.pi / 2, 0) * CFrame.Angles(0, 0, math.atan2(h * 0.86 * (1 - splywa), 2.7 * Rs)),
							w * sprezyscie((u - 0.56 * s) / 0.2) * (1 - 0.7 * splywa))
					end
				end
			end)
			K.pokaz(fx, KREGI, { czas = T + 1.3, w = R + 0.9, rosnie = T * 0.6, znika = 0.3, ruch = function()
				return K.kuKamerze(A:cfZiemi().Position) * CFrame.new(0, 0.05, 0), 1
			end })
		end,
		aura = function(fx, k)
			local A, z = k.A, k.ziemia
			local R = K.promienPostaci(A) + 0.6
			local w = R / 3.5
			local STOI = 1
			K.blysk(fx, A, K.hex(PIA_J), 0.12)
			-- zamek: pięć wież i mury między nimi wyrastają jeden po drugim i powoli krążą, na koniec zapadają się w piach
			ruch(fx, STOI + 0.22, function(b)
				local l = {}
				for i = 1, 10 do
					l[i] = K.bryly(b, if i % 2 == 1 then WIEZA else MUR)
				end
				return function(wiek)
					local uklad = K.kuKamerze(z)
					local tonie = gladko((wiek - STOI) / 0.22)
					for i, rys in l do
						local kat = i * 0.6283 + 0.3 + wiek * 0.5
						local t = (wiek - 0.028 * i) / 0.2
						local g = sprezyscie(t)
						rys(uklad * CFrame.new(math.cos(kat) * R, (-2.6 * (1 - math.min(g, 1)) - 3 * tonie) * w, math.sin(kat) * R * -1) * CFrame.Angles(0, kat + math.pi / 2, 0), w * (if t <= 0 or tonie >= 1 then 0 else 1), 0.7 + 0.3 * g)
					end
				end
			end)
			K.krag(fx, z, MUSZLA, { ile = 3, R = R * 1.32, czas = 1.5, w = 1.05, od = 200, do_ = 340, kolejno = 0.2, znika = 0.3, doWidza = true, pochyl = -30 })
			po(fx, 0.04, function()
				K.rozrzut(fx, { GRUDA, LOPATKA, GRUDA, CHORAGIEWKA }, { p = z + V(0, 1, 0), ile = 6, sila = 11, gora = 13, czas = 0.9, podloga = z.Y, w = 1.05 })
			end)
			po(fx, STOI, function()
				K.rozrzut(fx, { GRUDA, BLANK, CHORAGIEWKA, GRUDA, BLANK }, { p = z + V(0, 1.6, 0), ile = 7, sila = 9, gora = 7, czas = 0.75, podloga = z.Y, w = 1.05 })
			end)
		end,
	}

	-- stan: niski krąg klocków blanków nad ziemią; cios robi wgniecenie w kawałku muru i sypie klockami
	Efekty.WYGLADY.krazace_blanki = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.5)
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		local ILE = 12
		local l = {}
		for i = 1, ILE do
			l[i] = K.bryly(b, BLANK)
		end
		local R = K.promienPostaci(aktor) * 0.92 + 0.3
		local w = R * 6.283 / ILE / 1.24
		function o:rysuj(cf)
			local uklad = K.kuKamerze(cf.Position)
			local puls = self.pulsy / 0.5
			for i, rys in l do
				local kat = i / ILE * 6.283 + self.wiek * 0.55
				rys(uklad * CFrame.new(math.cos(kat) * R, 0.62 * w + 0.34 + 0.1 * math.sin(self.wiek * 2.6 + i * 1.7) + 0.5 * puls * math.max(0, math.sin(self.wiek * 16 + i)), math.sin(kat) * R * -1) * CFrame.Angles(0, kat + math.pi / 2, 0),
					w * sprezyscie((self.wiek - 0.35 - 0.02 * i) / 0.22))
			end
		end
		function o:trafiony(p: Vector3, kier: Vector3)
			local c = K.kuKamerze(p) * CFrame.new(0, 0, 1.4)
			local zn = if math.sign(kier:Dot(c.RightVector)) > 0 then -1 else 1 -- mur staje od strony ciosu
			K.pokaz(fx, WGNIECIENIE, { czas = 0.56, w = 1.05, rosnie = 0.07, znika = 0.16, ruch = function(wiek)
				return c * CFrame.new(-0.3 * zn * math.exp(wiek * -12), 0, 0) * CFrame.Angles(0, zn * 0.6, 0.06 * zn * math.exp(wiek * -6) * math.sin(wiek * 40)), 1
			end })
			K.rozrzut(fx, { BLANK, GRUDA, BLANK }, { p = p, ile = 4, sila = 6, gora = 8, czas = 0.75, podloga = aktor:cfZiemi().Position.Y, w = 0.85, kier = kier * -1 })
		end
		return o
	end
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	local K, Scenki = ScenkiWalki.narzedzia, ScenkiWalki.SCENKI
	szklo(K, Scenki, Efekty3D)
	zamek(K, Scenki, Efekty3D)
end

return M
