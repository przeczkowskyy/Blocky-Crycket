--[[
	ScenkaSkorpion — umiejętności Skorpiona Cierniogona (Thorntail Scorpion) według arkuszy
	assets/refs/vfx_umiejetnosci/pustynia_cactus_sting.jpg i pustynia_claw_slam.jpg (D-326). Jedna umiejętność = jedna funkcja niżej.

	  zatruta_strzala        Cactus Sting  na ogonie rozkwita wielki kwiat i wystrzeliwuje gruby kolec; wokół celu wbijają się
	                                       kolce, a po chwili wyrasta kaktusowy ogródek; trucizna = kaktus z kwiatkiem na głowie
	  ogluszajace_uderzenie  Claw Slam     dwie bruzdy w piasku okrążają kota, z ziemi wyskakują dwa wielkie kleszcze i zatrzaskują
	                                       się nad nim; ogłuszenie = cztery małe szczypce gonią się w kółko

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	skorpion_cierniogon = {
		zatruta_strzala = { styl = "pocisk", pocisk = "kolec_z_kwiatem", predkosc = 16, stronaKamery = -1, grot = 1.7, wstrzas = 0.45, scenka = "kaktusowy_ogrodek", stop = 0.07, nazwa = "Cactus Sting", wyglady = { trucizna = "kaktus_na_glowie" } },
		ogluszajace_uderzenie = { styl = "wrecz", smuga = false, wstrzas = 0.9, kamera = "boczny", scenka = "wielkie_kleszcze", stop = 0.09, nazwa = "Claw Slam", wyglady = { ogluszenie = "szczypce_w_kolku" } },
	},
}
local rad = math.rad
local V = Vector3.new

-- ostrosłup czubkiem w górę, podstawa w y = 0 (2b × 2b): gruby kolec
local function ostroslup(b: number, wys: number, barwy)
	local l = {}
	for i = 1, 4 do
		local a = i * 90
		l[i] = { "rog", b, wys, b, math.cos(rad(a + 135)) * b * 0.707, wys / 2, math.sin(rad(a + 135)) * b * 0.707, barwy[(i - 1) % #barwy + 1], 0, -a, 0 }
	end
	return l
end

------------------------------------------------------------------ CACTUS STING
local function kaktusy(K, Scenki, Efekty)
	local ruch, po, gladko, sprezyscie = K.ruch, K.po, K.gladko, K.sprezyscie
	local KAK, KAK_J, KAK_C = "#4F9A42", "#7CC257", "#2B6E58"
	local KOLEC, KOLEC_C = "#F2CC94", "#CE9A62"
	local ROZ, ROZ_J, ROZ_C = "#EE3D86", "#FF7DAE", "#9E2258"
	local JAD, JAD_J = "#A94FDC", "#D49BF6"
	local ZIEM, ZIEM_C, ZOLTY = "#A8603E", "#7C432F", "#FFC23A"
	local BARWY_KOLCA = { KOLEC, KOLEC_C, KOLEC_C, KOLEC }

	-- pocisk: gruby kolec czubkiem w +X, z tyłu płatki odchylone pędem
	local lecacy = K.razem({ ostroslup(0.6, 3.6, BARWY_KOLCA), -1.7, 0, 0, 0, 0, -90 }, { { { "elipsa", 1, 0.96, 0.96, -1.86, 0, 0, KAK } } })
	for i = 1, 6 do
		local a = rad(i * 60)
		table.insert(lecacy, { "elipsa", 0.36, 1.6, 0.92, -1.86, math.cos(a) * 0.84, math.sin(a) * 0.84, if i % 2 == 0 then ROZ else ROZ_J, rot = CFrame.Angles(a, 0, 0) * CFrame.Angles(0, 0, rad(34)) })
	end
	local LECACY = K.przedmiot("kolec_z_kwiatem", lecacy)
	local KROPLA = K.przedmiot("fioletowa_kropla", { { "elipsa", 0.62, 0.46, 0.46, 0, 0, 0, JAD }, { "elipsa", 0.6, 0.2, 0.2, -0.36, 0, 0, JAD }, { "kula", 0.17, 0.17, 0.17, 0.08, 0.12, 0.17, JAD_J } })

	-- wielki kwiat na końcu ogona: płatki osobno, żeby się rozchylały
	local PLATEK_D = K.przedmiot("duzy_platek", K.razem({ K.romb(1.9, 1.06, 0.26, ROZ_J, ROZ, 0.42) }))
	local PLATEK_C = K.przedmiot("ciemny_platek", K.razem({ K.romb(1.9, 1.06, 0.24, ROZ_C, "#7E1B49", 0.42) }))
	local SRODEK = K.przedmiot("srodek_kwiatu", K.razem({ { { "kula", 0.8, 0.8, 0.8, 0, 0, 0, "#6B1740" }, { "kula", 0.32, 0.32, 0.32, 0.2, 0.18, 0.34, ZOLTY }, { "kula", 0.32, 0.32, 0.32, -0.22, 0.1, 0.34, ZOLTY }, { "kula", 0.32, 0.32, 0.32, 0.02, -0.22, 0.36, ZOLTY } } }))

	-- kolec wbity w kępkę ziemi, kaktusik, drobiazgi
	local WBITY = K.przedmiot("wbity_kolec", K.razem({ ostroslup(0.36, 2.7, BARWY_KOLCA), 0, 0.05, 0 }, { { { "elipsa", 1.3, 0.42, 1.1, 0, 0.06, 0, ZIEM } } }))
	local KAKTUSIK = K.przedmiot("kaktusik", {
		{ "elipsa", 1.4, 1.42, 1.36, 0, 0.8, 0, KAK }, { "elipsa", 0.52, 1.46, 1.42, 0, 0.8, 0, KAK_J }, { "elipsa", 1.8, 0.42, 1.5, 0, 0.08, 0, ZIEM },
		{ "elipsa", 0.17, 0.66, 0.17, -0.72, 1.14, 0.1, KOLEC, 0, 0, 62 }, { "elipsa", 0.17, 0.66, 0.17, 0.72, 1.14, 0.1, KOLEC, 0, 0, -62 }, { "elipsa", 0.17, 0.62, 0.17, 0.42, 0.66, 0.66, KOLEC, 70, 0, -20 },
		{ "elipsa", 1.06, 0.3, 0.4, 0, 1.56, 0, ROZ, 0, 40, 0 }, { "elipsa", 1.06, 0.3, 0.4, 0, 1.56, 0, ROZ_J, 0, -40, 0 }, { "kula", 0.3, 0.3, 0.3, 0, 1.7, 0, ZOLTY },
	})
	local PLATEK = K.przedmiot("platek", { { "elipsa", 0.62, 0.86, 0.16, 0, 0, 0, ROZ }, { "elipsa", 0.26, 0.66, 0.2, 0, 0.04, 0, ROZ_J } })
	local PLATEK_L = K.przedmiot("lecacy_platek", { { "elipsa", 1, 1.5, 0.24, 0, 0, 0, ROZ_J }, { "elipsa", 0.62, 0.9, 0.3, 0, -0.36, 0, ROZ } })
	local KOLCZYK = K.przedmiot("maly_kolec", K.razem({ ostroslup(0.24, 1.5, BARWY_KOLCA), 0, -0.75, 0 }))
	local KAWALEK = K.przedmiot("kawalek_kaktusa", { { "blok", 0.8, 0.72, 0.7, 0, 0, 0, KAK, 18, 24, 12 }, { "blok", 0.6, 0.78, 0.5, 0.06, 0.04, 0, KAK_J, -14, 50, 30 }, { "elipsa", 0.15, 0.6, 0.15, 0.3, 0.42, 0, KOLEC, 0, 0, -30 } })

	-- plaster kaktusa na ziemi: jasny miąższ, dziurki po kolcach, fioletowa kałuża
	local plaster = { { "walec", 0.2, 5, 5, 0, -0.03, 0, KAK, 0, 0, 90 }, { "walec", 0.24, 4.5, 4.5, 0, 0, 0, KAK_J, 0, 0, 90 }, { "walec", 0.28, 2.2, 2.2, 0.1, 0, 0.1, JAD, 0, 0, 90 }, { "walec", 0.27, 1.5, 1.5, -0.86, 0, 0.36, JAD, 0, 0, 90 }, { "walec", 0.27, 1.3, 1.3, 0.8, 0, -0.44, JAD, 0, 0, 90 }, { "walec", 0.3, 0.7, 0.7, -0.3, 0, -0.2, JAD_J, 0, 0, 90 } }
	for i = 1, 8 do
		local a = rad(i * 45 + 20)
		table.insert(plaster, { "walec", 0.26, 0.4, 0.4, math.cos(a) * 1.86, 0, math.sin(a) * 1.86, KAK_C, 0, 0, 90 })
	end
	local PLASTER = K.przedmiot("plaster_kaktusa", plaster)

	Efekty.POCISKI.kolec_z_kwiatem = K.pocisk(function(b)
		local glowa, krople, platki = K.bryly(b, LECACY), {}, {}
		for i = 1, 5 do
			krople[i] = K.bryly(b, KROPLA)
		end
		for i = 1, 3 do
			platki[i] = K.bryly(b, PLATEK)
		end
		return function(c, wiek, u)
			local w = (0.55 + 0.5 * gladko(u / 0.5)) * math.min(1, wiek * 14)
			glowa(c * CFrame.Angles(wiek * 15, 0, 0), w)
			for i, rys in krople do
				local a = wiek * 11 + i * 2.4
				rys(c * CFrame.new((-2.5 - 0.85 * i) * w, math.sin(a) * 0.95 * w, math.cos(a) * 0.95 * w), w * (1.25 - 0.13 * i))
			end
			for i, rys in platki do
				local a = wiek * 8 + i * 2.1
				rys(c * CFrame.new((-2.9 - 1.3 * i) * w, (0.4 + math.sin(a)) * 0.8 * w, math.cos(a) * w) * CFrame.Angles(a, a * 1.4, a), w * (1 - 0.12 * i))
			end
		end
	end)

	local function ogrodek(fx, z: Vector3, R: number, s: number, ile: number, czas: number)
		K.krag(fx, z, KAKTUSIK, { ile = ile, R = R, od = -35, do_ = 325, czas = czas, w = s, pochyl = 8, kolejno = 0.16, rosnie = 0.15, znika = 0.12, losowo = 0.12, przed = 0.74, ruch = function(wiek, i)
			return 1, 0.9 * math.exp(wiek * -9) * math.abs(math.sin(wiek * 13)), CFrame.Angles(0, i, 0.2 * math.exp(wiek * -4) * math.sin(wiek * 24 + i)), 1
		end })
	end

	Scenki.kaktusowy_ogrodek = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local function zadlo(): Vector3
				return K.punktA(A, "Pocisk", 0.95)
			end
			ruch(fx, T + 0.1, function(b)
				local l, srodek, kolce = {}, K.bryly(b, SRODEK), {}
				for i = 1, 10 do
					l[i] = K.bryly(b, if i <= 5 then PLATEK_D else PLATEK_C)
				end
				for i = 1, 3 do
					kolce[i] = K.bryly(b, KOLCZYK)
				end
				return function(wiek)
					local u = wiek / T
					local c, zn = K.ukladCiosu(zadlo(), k.kier)
					c = c * CFrame.new(0, 0, 0.9) * CFrame.Angles(0, 0.5 * zn, 0) * CFrame.Angles(0, 0, 0.5 * gladko(u) + 0.05 * math.sin(wiek * 40) * u)
					local g = sprezyscie(u / 0.25) * (1 - gladko((wiek - T) / 0.1))
					for i, rys in l do
						local otw = sprezyscie((u - 0.12 - (if i <= 5 then 0.14 else 0)) / 0.5)
						local a = (i - 1) * 1.2566 + (if i <= 5 then 0 else 0.6283)
						rys(c * CFrame.Angles(0, 0, a) * CFrame.Angles(rad(80 - 68 * otw), 0, 0) * CFrame.new(0, 1.05 * g, if i <= 5 then 0.1 else -0.12), g * (if i <= 5 then 1.06 else 1.2))
					end
					srodek(c, g)
					for i, rys in kolce do
						local a = i * 2.094 + 0.5
						rys(c * CFrame.new(math.cos(a) * 0.24, math.sin(a) * 0.24, 0.3 + 0.75 * gladko((u - 0.4) / 0.5)) * CFrame.Angles(rad(90), 0, 0) * CFrame.Angles(math.sin(a) * -0.2, 0, math.cos(a) * -0.2), 1.05 * gladko((u - 0.38) / 0.2) * (if wiek > T then 0 else 1))
					end
				end
			end)
			K.zlatuja(fx, { KROPLA, PLATEK }, zadlo, { ile = 7, R = 3.3, czas = T, w = 0.9, z = 1.1 })
		end,
		wypuszczenie = function(fx, k)
			local _, zn = K.ukladCiosu(k.od, k.kier)
			K.wachlarz(fx, { PLATEK_D, KROPLA }, { p = k.od, katy = if zn > 0 then { 55, 95, 135, 180, 225, 265, 305 } else { 125, 85, 45, 0, -45, -85, -125 }, R0 = 0.7, R1 = 2.8, czas = 0.4, w = 0.72, blizej = 0.4, obrot = 60 })
			if k.unik then
				-- pudło: kolec wbija się za kotem i ogródek wyrasta tam
				local za = V(k.punkt.X, k.ziemia.Y, k.punkt.Z) + k.kier * 5
				po(fx, k.czas * 1.03, function()
					K.pokaz(fx, WBITY, { czas = 0.95, w = 1.25, rosnie = 0.08, znika = 0.2, cf = K.kuKamerze(za) * CFrame.Angles(0, 0, rad(24 * zn * -1)) })
					K.pokaz(fx, PLASTER, { czas = 1, w = 0.62, rosnie = 0.14, znika = 0.24, cf = K.kuKamerze(za) * CFrame.new(0, 0.08, 0) })
					ogrodek(fx, za, 1.75, 0.8, 5, 0.9)
					K.rozrzut(fx, { PLATEK, KROPLA, PLATEK }, { p = za + V(0, 1, 0), ile = 5, sila = 7, gora = 11, czas = 0.8, podloga = za.Y, w = 0.9 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 0.95), k.punkt, k.ziemia
			local R = math.max(2.1 * s, K.cialo(k.D) + 0.7)
			K.blysk(fx, k.D, K.hex(ROZ_J), 0.08)
			-- płatki strzelają na boki, dookoła wbijają się kolce odchylone na zewnątrz
			K.wachlarz(fx, PLATEK_L, { p = p, ile = if k.krytyk then 6 else 10, R0 = 1.2 * s, R1 = 3.9 * s, czas = 0.46, w = 0.95 * s, blizej = 0.9, losowo = 0.16, obrot = 40 })
			K.krag(fx, z, WBITY, { ile = if k.krytyk then 5 else 7, R = R, od = -20, do_ = 340, czas = 0.4, w = 1.12 * s, pochyl = 30, kolejno = 0.05, rosnie = 0.09, znika = 0.12, losowo = 0.16, przed = 0.8, ruch = function(wiek, i)
				return 1, -1.2 * math.exp(wiek * -34), CFrame.Angles(0.12 * math.exp(wiek * -8) * math.sin(wiek * 50 + i), 0, 0), 1
			end })
			po(fx, if k.konczy then 0.2 else 0.3, function()
				K.pokaz(fx, PLASTER, { czas = 1.35, w = (R + 0.5) / 2.5, rosnie = 0.16, znika = 0.26, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0) })
			end)
			po(fx, if k.konczy then 0.24 else 0.4, function()
				ogrodek(fx, z, R, 1.05 * s, 6, if k.konczy then 0.7 else 0.85)
			end)
			po(fx, if k.krytyk then 0.3 else 0.12, function()
				K.rozrzut(fx, { KAWALEK, PLATEK, KOLCZYK, KROPLA }, { p = p, ile = if k.krytyk then 3 else 5, sila = 10, gora = 13, czas = 0.9, podloga = z.Y, w = s })
			end)
			-- kaktusiki pękają: płatki i krople w górę
			po(fx, if k.konczy then 0.92 else 1.22, function()
				K.krag(fx, z, { PLATEK, KROPLA }, { ile = 8, R = R, czas = 0.5, w = 1.05 * s, wys = 0.8, rosnie = 0.05, znika = 0.2, doWidza = true, ruch = function(wiek, i)
					return 1 + 0.5 * wiek, 6 * wiek - 9 * wiek * wiek, CFrame.Angles(0, 0, wiek * 9 + i), 1
				end })
			end)
		end,
	}

	-- stan: trucizna = kaktus w kępce ziemi na głowie, z czubka lecą fioletowe bąble
	local naGlowie = { { "elipsa", 2.3, 0.62, 1.9, 0, 0.12, 0, ZIEM }, { "elipsa", 1.2, 0.5, 1.2, -0.6, 0.16, 0.42, ZIEM_C }, { "elipsa", 1.7, 1.72, 1.66, 0, 1.12, 0, KAK }, { "elipsa", 0.5, 1.76, 1.72, 0.08, 1.12, 0, KAK_J }, { "elipsa", 1.5, 1.62, 0.5, 0, 1.12, 0.4, KAK } , { "elipsa", 0.34, 1.6, 0.44, 0.08, 1.12, 0.56, KAK_J } }
	for _, q in { { -0.86, 1.5, 0.1, 0, 60 }, { 0.88, 1.5, 0.1, 0, -60 }, { -0.88, 0.86, 0.1, 0, 100 }, { 0.9, 0.86, 0.1, 0, -100 }, { -0.42, 1.24, 0.74, 60, 24 }, { 0.5, 1.02, 0.74, 74, -24 } } do
		table.insert(naGlowie, { "elipsa", 0.17, 0.66, 0.17, q[1], q[2], q[3], KOLEC, q[4], 0, q[5] })
	end
	for i = 1, 5 do
		table.insert(naGlowie, { "elipsa", 0.44, 0.86, 0.24, math.cos(rad(i * 72 + 18)) * 0.42, 2.02 + math.sin(rad(i * 72 + 18)) * 0.16, math.sin(rad(i * 72 + 18)) * 0.3, if i % 2 == 0 then ROZ_J else ROZ, math.sin(rad(i * 72 + 18)) * 50, 0, math.cos(rad(i * 72 + 18)) * -58 })
	end
	table.insert(naGlowie, { "kula", 0.4, 0.4, 0.4, 0, 2.08, 0.1, ZOLTY })
	local KAKTUS = K.przedmiot("kaktus_na_glowie", naGlowie)
	local BABEL = K.przedmiot("fioletowy_babel", { { "kula", 0.56, 0.56, 0.56, 0, 0, 0, JAD }, { "kula", 0.2, 0.2, 0.2, -0.1, 0.12, 0.2, JAD_J } })
	Efekty.WYGLADY.kaktus_na_glowie = K.stan(KAKTUS, {
		puls = 0.55, w = 0.72, gora = 0.7, tyl = 0.12, kiwa = 0.08, szczyt = 2.7, odpryski = { PLATEK, KROPLA, KAWALEK }, ile = 5,
		dodatki = function(b)
			local l = { K.bryly(b, BABEL), K.bryly(b, BABEL), K.bryly(b, BABEL) }
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local u = (wiek * (0.55 + 0.9 * puls) + i * 0.33) % 1
					rys(baza * CFrame.new(((i - 2) * 0.5 + 0.22 * math.sin(wiek * 5 + i * 2)) * g, (2.3 + 1.7 * u) * g, 0.4 * g), g * (0.7 + 0.5 * u) * math.min(1, u * 6) * (if u > 0.9 then (1 - u) * 10 else 1))
				end
			end
		end,
	})
end

------------------------------------------------------------------ CLAW SLAM
local function kleszcze(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local POM, POM_J, KASZ, KASZ_C = "#CF5E26", "#F08B45", "#7E3428", "#5A2326"
	local KREM, PIA, PIA_J, PIA_C, KAM = "#F2AE6E", "#C87440", "#E6924E", "#864C2C", "#B0866A"

	-- wielki kleszcz: rozwarty w +X, wyrasta z y = 0; prawy = ten sam obrócony o 180° wokół pionu
	local KLESZCZ = K.przedmiot("wielki_kleszcz", K.razem({ {
		{ "blok", 1.2, 1.4, 1.1, -0.1, 0.4, 0, POM, 0, 0, 8 }, { "elipsa", 2.2, 1.3, 1.8, -0.3, 1.36, 0, KASZ, 0, 0, 8 },
		{ "elipsa", 2.7, 2.8, 2, -0.4, 2.8, 0, POM }, { "elipsa", 1.7, 1.5, 0.9, -0.7, 3.2, 0.64, POM_J, 0, 0, 24 }, { "elipsa", 1.7, 1.5, 0.9, -0.7, 3.2, -0.64, POM_J, 0, 0, 24 },
		{ "blok", 1.3, 1.8, 1.3, -1.4, 4.5, 0, KASZ, 0, 0, 3 }, { "blok", 1.2, 1.7, 1.2, -1.1, 5.85, 0, KASZ, 0, 0, -30 },
		{ "blok", 0.56, 1.6, 0.8, -0.76, 4.6, 0, KREM, 0, 0, 3 }, { "blok", 0.5, 1.2, 0.76, -0.56, 5.6, 0, KREM, 0, 0, -30 }, { "blok", 0.5, 0.5, 0.7, -0.46, 4.4, 0, KREM, 0, 0, 45 }, { "blok", 0.46, 0.46, 0.68, -0.3, 5.2, 0, KREM, 0, 0, 20 },
		{ "blok", 1.2, 1.4, 1.1, 1, 3.75, 0, KASZ, 0, 0, -40 }, { "blok", 0.5, 0.9, 0.76, 0.82, 4.2, 0, KREM, 0, 0, -22 },
	} }, { K.zab(2.4, 1.16, 1, KASZ, KREM), -0.66, 6.4, 0, 0, 0, -80 }, { K.zab(1.6, 1, 0.94, KREM, KASZ), 1.3, 4.1, 0, 0, 0, 4 }))
	local KOPIEC = K.przedmiot("kopiec_piasku", { { "elipsa", 3.5, 1.3, 2.8, 0, 0.05, 0, PIA }, { "elipsa", 1.7, 1.2, 1.5, -0.95, 0.2, 0.5, PIA_J }, { "elipsa", 1.4, 1, 1.3, 1, 0.14, 0.5, PIA_J }, { "blok", 0.8, 0.7, 0.7, 0.1, 0.56, 1, PIA_C, 20, 30, 14 } })
	-- bruzda: grudy piasku, na czele czubek szczypiec jak płetwa rekina
	local GRUDA_B = K.przedmiot("gruda_bruzdy", { { "elipsa", 1.7, 1, 1.4, 0, 0.1, 0, PIA }, { "elipsa", 1.1, 0.66, 0.9, 0.1, 0.42, 0, PIA_J } })
	local PLETWA = K.przedmiot("pletwa_szczypiec", { { "klin", 0.62, 2.1, 1.7, 0, 1.05, 0, KASZ, 0, -90, 0 }, { "klin", 0.7, 1.2, 1.1, 0.34, 0.6, 0, KREM, 0, -90, 0 }, { "blok", 0.66, 1.2, 0.72, -0.7, 0.6, 0, POM, 0, 0, 14 } })
	-- półksiężyce piasku po obu stronach
	local function polksiezyc(R: number, gr: number, ile: number, zakres: number, z: number, barwa: string)
		local l = {}
		for i = 1, ile do
			local u = (i - 1) / (ile - 1)
			local a = rad(180 - zakres / 2 + zakres * u)
			l[i] = { math.cos(a) * R, math.sin(a) * R, 0.24 + gr * math.sin(math.pi * u) ^ 0.8 }
		end
		return K.sznur(l, 0.8, 0.8, z, { barwa }, 2.7)
	end
	local fala = K.razem({ polksiezyc(2.7, 1.1, 8, 150, 0, PIA) }, { polksiezyc(2.86, 0.42, 5, 104, 0.3, PIA_J) }, { { { "blok", 0.5, 0.36, 0.4, -2.5, 0.3, 0.36, KAM, 0, 0, 30 }, { "blok", 0.4, 0.3, 0.4, -2.5, -0.9, 0.36, KAM, 0, 0, -20 } } })
	local FALA, FALA_P = K.przedmiot("polksiezyc_piasku", fala), K.przedmiot("polksiezyc_piasku_prawy", K.lustro(fala))
	-- drobiazgi
	local SKORUPA = K.przedmiot("kawalek_skorupy", { { "blok", 0.92, 0.86, 0.3, 0, 0, 0, POM, 0, 0, 14 }, { "blok", 0.66, 0.8, 0.36, -0.16, 0.12, 0, POM_J, 0, 0, 40 }, { "blok", 0.8, 0.16, 0.36, 0.06, -0.42, 0, KREM, 0, 0, 14 } })
	local CZUBEK = K.przedmiot("czubek_szczypiec", K.razem({ K.zab(0.9, 0.56, 0.44, KASZ, KREM), 0, -0.4, 0 }))
	local GRUDA = K.przedmiot("gruda_piasku", { { "blok", 0.86, 0.7, 0.72, 0, 0, 0, PIA, 14, 24, 18 }, { "blok", 0.6, 0.74, 0.62, 0.1, 0.08, 0, PIA_J, -18, 50, -24 } })
	local PLYTKA = K.przedmiot("kamienna_plytka", { { "blok", 1.1, 0.26, 0.86, 0, 0, 0, KAM }, { "blok", 0.7, 0.3, 0.5, 0.1, 0.02, 0.05, "#CDB898" } })
	-- ślad: dwie głębokie bruzdy naprzeciw siebie, usypane brzegi, pęknięcia
	local slad = {}
	for _, zn in { 1, -1 } do
		for i = 1, 5 do
			local a = rad((i - 3) * 27)
			table.insert(slad, { "blok", 0.8, 0.12, 1.12, zn * math.cos(a) * 1.72, 0, math.sin(a) * 1.72, PIA_C, 0, zn * (i - 3) * -27, 0 })
			table.insert(slad, { "blok", 0.74, 0.62, 1.02, zn * math.cos(a) * 2.46, 0.06, math.sin(a) * 2.46, if i % 2 == 0 then PIA_J else PIA, 10 * zn, zn * (i - 3) * -27 + 14, 12 })
		end
	end
	for _, q in { { 0, 0, 1.5, 24 }, { 0.42, 0.56, 0.9, -40 }, { -0.46, -0.5, 0.9, -52 }, { 0.3, -0.7, 0.8, 62 } } do
		table.insert(slad, { "blok", q[3], 0.12, 0.2, q[1], 0.01, q[2], PIA_C, 0, q[4], 0 })
	end
	local SLAD = K.przedmiot("slad_kleszczy", slad)

	--[[ dwa kleszcze wyskakują z ziemi po bokach miejsca i zatrzaskują się w chwili `zanim`; trzyma = ile stoją zamknięte ]]
	local function zatrzask(fx, z: Vector3, Rb: number, w: number, zanim: number, trzyma: number)
		local WYL, CHOWA = 0.13, 0.2
		ruch(fx, zanim + trzyma + CHOWA, function(b)
			local lewy, prawy, k1, k2 = K.bryly(b, KLESZCZ), K.bryly(b, KLESZCZ), K.bryly(b, KOPIEC), K.bryly(b, KOPIEC)
			local uklad = K.kuKamerze(z)
			return function(wiek)
				local t = wiek - zanim
				local gora = wybicie(wiek / WYL) * (1 - gladko((t - trzyma - 0.02) / (CHOWA - 0.02)))
				-- rozwarte → trzask → drganie → rozchylają się przy chowaniu
				local kat = if t < 0 then 30 + 6 * math.min(1, wiek / WYL) - 48 * math.clamp((t + 0.07) / 0.07, 0, 1) ^ 2 else -12 + 7 * math.exp(t * -11) * math.sin(t * 52) + 26 * gladko((t - trzyma) / CHOWA)
				local kopiec = sprezyscie(wiek / 0.12) * (1 - gladko((t - trzyma - 0.06) / (CHOWA - 0.06)))
				for i, rys in { lewy, prawy } do
					local zn = if i == 1 then -1 else 1
					local baza = uklad * CFrame.new(zn * Rb, 0, 0)
					rys(baza * CFrame.new(0, -7 * w * (1 - gora), 0) * CFrame.Angles(0, 0, rad(kat) * zn * -1) * CFrame.Angles(0, if zn > 0 then math.pi else 0, 0), if gora > 0.02 then w else 0)
					local kop = if i == 1 then k1 else k2
					kop(baza * CFrame.new(zn * 0.2, 0, 0), w * kopiec)
				end
			end
		end)
	end

	Scenki.wielkie_kleszcze = {
		start = function(fx, k)
			local A, D, T = k.A, k.D, math.max(0.4, k.czas)
			local s = math.max(k.s, 1)
			local Rb = math.max(2.9 * s, K.cialo(D) + 2)
			local z = D:cfZiemi().Position
			-- pudło: kleszcze zamykają się w pustym miejscu za kotem (dalej od kamery)
			local function cel(): Vector3
				return if k.unik then z - K.przodKamery(z) * (K.cialo(D) + 3) else z
			end
			local PRZED, JEDZIE = 0.24, 0.5
			-- dwie bruzdy z płetwami okrążają kota i kończą tam, skąd wyskoczą kleszcze
			po(fx, math.max(0, T - PRZED - JEDZIE), function()
				ruch(fx, JEDZIE + 0.28, function(b)
					local N, l, pletwy = 8, {}, { K.bryly(b, PLETWA), K.bryly(b, PLETWA) }
					for i = 1, 2 * N do
						l[i] = K.bryly(b, GRUDA_B)
					end
					local z0 = A:cfZiemi().Position + k.kier * 2.2
					local dal = K.cialo(D) + 1.6
					return function(wiek)
						-- jedna bruzda omija kota z przodu, druga z tyłu; kończą po jego bokach
						local uklad, zn0 = K.ukladCiosu(cel(), k.kier)
						local function tor(x: number, zn: number): Vector3
							local daleki = zn == zn0 -- ten bok, do którego trzeba objechać kota
							local kon = uklad * V(zn * Rb, 0, if daleki then 0.4 else -0.4)
							local wys = uklad * V(if daleki then zn * 0.4 else zn * (Rb + 1.6), 0, if daleki then dal * 2 else dal * -1.5)
							return z0 * ((1 - x) * (1 - x)) + wys * (2 * x * (1 - x)) + kon * (x * x)
						end
						local czolo = wiek / JEDZIE
						local gasnie = 1 - gladko((wiek - JEDZIE) / 0.28)
						for i, rys in l do
							local zn = if i <= N then -1 else 1
							local x = ((i - 1) % N + 0.7) / N
							local od = czolo - x
							local p, q = tor(x, zn), tor(x + 0.03, zn)
							rys(CFrame.lookAt(p, q) * CFrame.Angles(0, math.pi / 2, 0), s * sprezyscie(od / 0.14) * (0.72 + 0.36 * x) * gasnie * (1 - 0.35 * gladko((od - 0.3) / 0.4)))
						end
						for i, rys in pletwy do
							local zn = if i == 1 then -1 else 1
							local x = math.min(czolo, 1)
							local p, q = tor(x, zn), tor(x + 0.03, zn)
							rys(CFrame.lookAt(p, q) * CFrame.Angles(0, math.pi / 2, 0) * CFrame.new(0.2, 0.3, 0) * CFrame.Angles(0, 0, 0.12 * math.sin(wiek * 26)), 1.2 * s * math.min(1, wiek * 10) * (1 - gladko((czolo - 1) / 0.12)))
						end
					end
				end)
			end)
			po(fx, math.max(0, T - PRZED), function()
				local tu = cel()
				zatrzask(fx, tu, Rb, s * math.clamp(K.wzrostCelu(D) / 5.4, 0.88, 1.2), math.min(PRZED, T), if k.konczy then 0.28 else 0.46)
				if k.unik then
					po(fx, PRZED, function()
						K.rozrzut(fx, { GRUDA, SKORUPA, GRUDA }, { p = tu + V(0, 1.4, 0), ile = 8, sila = 9, gora = 11, czas = 0.8, podloga = z.Y, w = 0.95 })
					end)
				end
			end)
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 1), k.punkt, k.ziemia
			local R = math.max(2.1 * s, K.cialo(k.D) + 0.9)
			K.blysk(fx, k.D, K.hex(PIA_J), 0.09)
			-- trzask: dwa półksiężyce piasku odlatują na boki, dookoła podskakują kamienne płytki
			local c = K.kuKamerze(p) * CFrame.new(0, 0.2, 0.3)
			for _, q in { { FALA, -1 }, { FALA_P, 1 } } do
				K.pokaz(fx, q[1], { czas = 0.42, w = s, rosnie = 0.05, znika = 0.2, ruch = function(wiek)
					local x = wybicie(wiek / 0.34)
					return c * CFrame.new(q[2] * (0.7 + 1.9 * x) * s, 0, 0) * CFrame.Angles(0, 0, q[2] * -0.14 * x), 0.8 + 0.42 * x
				end })
			end
			K.krag(fx, z, PLYTKA, { ile = if k.krytyk then 5 else 8, R = R + 0.6, od = 0, do_ = 360, czas = 0.62, w = 0.92 * s, rosnie = 0.05, znika = 0.16, losowo = 0.24, ruch = function(wiek, i)
				local t = math.min(wiek, 0.44)
				return 1 + 0.5 * wybicie(wiek / 0.4), (6.6 + (i % 3)) * t - 16 * t * t + 0.2, CFrame.Angles(t * (7 + i % 3), i, t * 5), 1
			end })
			po(fx, if k.krytyk then 0.34 else 0.08, function()
				K.rozrzut(fx, { SKORUPA, GRUDA, CZUBEK, GRUDA }, { p = p, ile = if k.krytyk then 4 else 7, sila = 11, gora = 13, czas = 0.95, podloga = z.Y, w = s })
			end)
			po(fx, if k.konczy then 0.3 else 0.42, function()
				K.pokaz(fx, SLAD, { czas = 1.3, w = 1.05 * math.max(s, R / 2.1), rosnie = 0.16, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0) })
			end)
		end,
	}

	-- stan: ogłuszenie = cztery małe szczypce gonią się wokół głowy, za każdym pas ruchu
	local SZCZYPCE = K.przedmiot("male_szczypce", { { "elipsa", 0.5, 0.48, 0.46, -0.62, -0.02, 0, KASZ }, { "elipsa", 1, 0.86, 0.64, -0.12, 0, 0, POM }, { "elipsa", 0.96, 0.42, 0.42, 0.5, 0.42, 0, POM, 0, 0, 12 }, { "elipsa", 0.66, 0.28, 0.34, 1.04, 0.2, 0, KASZ, 0, 0, -50 }, { "elipsa", 0.8, 0.32, 0.38, 0.46, -0.36, 0, KASZ, 0, 0, -4 }, { "elipsa", 0.62, 0.16, 0.46, 0.48, 0.2, 0, KREM, 0, 0, 10 } })
	local PAS = K.przedmiot("pas_ruchu", { { "elipsa", 1.1, 0.3, 0.24, 0, 0, 0, "#FF9E2C", neon = true } })
	Efekty.WYGLADY.szczypce_w_kolku = K.stan(K.przedmiot("puste", {}), {
		puls = 0.5, w = 1, gora = 1.4, tyl = 0, kiwa = 0.05, pochyl = 6, szczyt = 1.4, odpryski = { CZUBEK, SKORUPA }, ile = 4,
		dodatki = function(b, q)
			local l, pasy = {}, {}
			for i = 1, 4 do
				l[i], pasy[i] = K.bryly(b, SZCZYPCE), K.bryly(b, PAS)
			end
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local a = wiek * (4.2 + 3 * puls) + i * 1.571
					-- krąg pochylony ku widzowi, żeby każde szczypce było widać z boku
					local R, c = 1.5 * q, baza * CFrame.Angles(rad(-48), 0, 0)
					rys(c * CFrame.new(math.cos(a) * R, math.sin(a) * R, 0) * CFrame.Angles(0, 0, a + math.pi / 2), 0.8 * g, 1 + 0.12 * math.sin(wiek * 22 + i * 1.6))
					local e = a - 0.8
					pasy[i](c * CFrame.new(math.cos(e) * R, math.sin(e) * R, 0) * CFrame.Angles(0, 0, e + math.pi / 2), 0.8 * g)
				end
			end
		end,
	})
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	local K, Scenki = ScenkiWalki.narzedzia, ScenkiWalki.SCENKI
	kaktusy(K, Scenki, Efekty3D)
	kleszcze(K, Scenki, Efekty3D)
end

return M
