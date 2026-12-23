--[[
	ScenkaMag — umiejętności Maga według arkuszy assets/refs/vfx_umiejetnosci/gracz_*.jpg (D-326).
	Jedna umiejętność = jedna funkcja niżej (przedmioty z arkusza, scenka, ozdoba stanu).

	  kula_ognia      Fireball   wielka kula z falującymi językami pęka w wieniec kłębów; potem pianka na patyku na głowie
	  lodowy_pocisk   Ice Bolt   lodowy świder wierci się we wroga, z ziemi wyrastają kryształy w śniegu; potem lodowe buty
	  bariera         Barrier    płytki wstają spiralą i zatrzaskują się w kopułę; potem obręcz z czterema płytkami
	  klatwa          Dark Curse przed wrogiem wyrasta zaklęte lustro i pęka zielonym ogniem; potem zatruty odłamek
	  lancuch_blyskawic  Chain Lightning  wielki piorun, potem prąd skacze między trzema kulami; na głowie czupryna
	  czarna_dziura   Black Hole czarna kula rośnie za wrogiem, pierścień wokół niego; wciąga, zwija się i pęka; potem planetka
	  spadajaca_gwiazda  Falling Star  z łapki-gwiazdozbioru leci gwiazda, rośnie i spada; korona gwiazd; potem skorupa ślimaka

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	mag = {
		kula_ognia = { styl = "pocisk", pocisk = "kula_z_jezykami", predkosc = 15, grot = 1.2, wstrzas = 0.6, scenka = "wielka_kula_ognia", stop = 0.09, wyglady = { podpalenie = "pianka_na_patyku" } },
		lodowy_pocisk = { styl = "pocisk", pocisk = "lodowy_swider", predkosc = 17, grot = 1.9, wstrzas = 0.5, scenka = "swider_i_krysztaly", stop = 0.08, wyglady = { spowolnienie = "lodowe_buty" } },
		bariera = { styl = "na_siebie", aura = "bariera", scenka = "kopula_z_plytek", odPrzodu = 45, wyglady = { bariera = "obrecz_z_plytkami" } },
		klatwa = { styl = "pocisk", pocisk = "zielona_klatwa", predkosc = 15, grot = 1, wstrzas = 0.45, scenka = "zaklete_lustro", dzwiekUderzenia = "lodowy_pocisk", stop = 0.07, wyglady = { trucizna = "zatruty_odlamek", podpalenie = "zielone_ogniki" } },
		lancuch_blyskawic = { styl = "pocisk", pocisk = "kula_z_zygzakami", predkosc = 20, grot = 0.8, wstrzas = 0.65, scenka = "lancuch_piorunow", dzwiekUderzenia = "lodowy_pocisk", stop = 0.08, wyglady = { ogluszenie = "naelektryzowana_czupryna" } },
		czarna_dziura = { styl = "pocisk", pocisk = "dziura_z_pierscieniem", predkosc = 13, luk = 3.5, grot = 0.9, wstrzas = 1, scenka = "wielka_dziura", dzwiekUderzenia = "kula_ognia", stop = 0.12, wyglady = { podpalenie = "plonaca_planeta" } },
		spadajaca_gwiazda = { styl = "pocisk", pocisk = "gwiazda_z_ogonem", predkosc = 13, luk = 5, grot = 1.1, wstrzas = 1, scenka = "wielka_gwiazda", dzwiekUderzenia = "kula_ognia", stop = 0.12, wyglady = { spowolnienie = "skorupa_slimaka" } },
	},
}
local rad = math.rad
local V = Vector3.new
local NEON, GLADKI = Enum.Material.Neon, Enum.Material.SmoothPlastic

-- ostrosłup z czterech rogów, podstawa w y = 0, czubek w górę; b = połowa boku
local function ostroslup(b: number, wys: number, barwy, neon: boolean?)
	local l = {}
	for i = 1, 4 do
		local a = i * 90
		l[i] = { "rog", b, wys, b, math.cos(rad(a + 135)) * b * 0.707, wys / 2, math.sin(rad(a + 135)) * b * 0.707, barwy[(i - 1) % #barwy + 1], 0, -a, 0, neon = neon }
	end
	return l
end

-- płomień: ciemny brzuch i zagięty czubek, w środku dwa jaśniejsze języczki (świecą, widać je z obu stron); podstawa w y = 0
local function plomien(K, szer: number, wys: number, gr: number, b, swieci: boolean?)
	local boczny = if swieci then K.zab(wys * 0.46, szer * 0.42, gr * 0.5, b[1], b[2], true) else {}
	return K.razem({ boczny, szer * -0.3, wys * 0.36, 0, 0, 0, 16 }, { { { "elipsa", szer, wys * 0.8, gr, 0, wys * 0.36, 0, b[1], neon = swieci }, { "elipsa", szer * 0.7, wys * 0.8, gr * 1.25, szer * -0.02, wys * 0.37, 0, b[3], 0, 0, -4, neon = true }, { "elipsa", szer * 0.44, wys * 0.46, gr * 1.5, szer * -0.04, wys * 0.24, 0, b[4], neon = true } } },
		{ K.zab(wys * 0.66, szer * 0.78, gr * 0.5, b[1], b[2], swieci), szer * 0.05, wys * 0.4, 0, 0, 0, -9 })
end

-- ognisty przecinek na okręgu o promieniu R (środek obiegu w zerze): gruba główka, zakrzywiony ogon, ciemniejsze albo jaśniejsze serce
local function przecinek(K, R: number, gr: number, zewn: string, wewn: string, serce: string)
	local a = {}
	for i, q in { { 194, 1.1 }, { 168, 0.9 }, { 143, 0.52 }, { 122, 0.2 } } do
		a[i] = { math.cos(rad(q[1])) * R, math.sin(rad(q[1])) * R, q[2] * gr }
	end
	local x, y = math.cos(rad(188)) * R, math.sin(rad(188)) * R
	return K.razem({ K.sznur(a, gr * 0.8, gr * 0.24, 0, { zewn }, 2.6, true) }, { { { "elipsa", gr * 0.62, gr * 0.96, gr, x, y, 0, wewn, 0, 0, 4, neon = true }, { "elipsa", gr * 0.36, gr * 0.5, gr * 1.3, x, y - gr * 0.1, 0, serce } } })
end

-- falujące języki ognia za pociskiem: Y = wysokości nasad, DL = długości, seg = ile odcinków w języku (przedmiot `odcinek` leży wzdłuż X)
local function jezyki(K, b, odcinek, Y, DL, seg: number)
	local l = {}
	for j = 1, #Y do
		for i = 1, seg do
			table.insert(l, { rys = K.bryly(b, odcinek), j = j, s = (i - 0.5) / seg })
		end
	end
	return function(c: CFrame, wiek: number, w: number)
		for _, q in l do
			local function pkt(s: number): (number, number)
				return -0.5 - DL[q.j] * s, Y[q.j] * (1 + 0.1 * s) + 0.5 * s * math.sin(wiek * 17 - s * 3.6 + q.j * 1.7)
			end
			local x, y = pkt(q.s)
			local xa, ya = pkt(q.s - 0.08)
			q.rys(c * CFrame.new(x * w, y * w, 0) * CFrame.Angles(0, 0, math.atan2(ya - y, xa - x)), w * (1.2 - 0.74 * q.s))
		end
	end
end

-- łamana z klocków przez punkty { x, y, szerokość? }: pęknięcie, piorun
local function lamana(p, szer: number, gl: number, barwa: string, neon: boolean?)
	local l = {}
	for i = 1, #p - 1 do
		local a, c = p[i], p[i + 1]
		local dx, dy = c[1] - a[1], c[2] - a[2]
		local w = ((a[3] or szer) + (c[3] or szer)) / 2
		l[i] = { "blok", math.sqrt(dx * dx + dy * dy) + w * 0.7, w, gl, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2, 0, barwa, 0, 0, math.deg(math.atan2(dy, dx)), neon = neon }
	end
	return l
end

------------------------------------------------------------------ FIREBALL
local function kulaOgnia(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local KREM, ZOLTY, POMARANCZ = "#FFF0B0", "#FFC94A", "#FF8A1E"
	local CZERWIEN, WINO = "#EE4A1C", "#A9253A"
	local SLIWKA, SLIWKA_J, SLIWKA_C = "#7E4A72", "#A0658F", "#5B3455"
	local WEGIEL, WEGIEL_J = "#33282E", "#4A3B42"
	local OGIEN = { CZERWIEN, WINO, POMARANCZ, KREM }

	-- wielka kula: coraz jaśniejsze krążki wysunięte do przodu (+X), wystają z obu stron, więc widać je z każdej kamery
	local KULA = K.przedmiot("kula_ognia", {
		{ "kula", 3.3, 3.3, 3.3, -0.1, 0, 0, "#FF6A1C", neon = true }, { "elipsa", 3.02, 3, 3.9, 0.12, 0.05, 0, POMARANCZ, neon = true },
		{ "elipsa", 2.5, 2.5, 4.3, 0.32, 0.05, 0, ZOLTY, neon = true }, { "elipsa", 2, 2, 4.6, 0.5, 0.05, 0, KREM, neon = true },
	})
	-- odcinek języka ognia ciągnącego się za kulą
	local JEZYK = K.przedmiot("odcinek_jezyka", { { "elipsa", 1.75, 0.8, 0.8, 0, 0, 0, CZERWIEN }, { "elipsa", 1.5, 0.44, 0.92, 0.08, 0.02, 0, POMARANCZ, neon = true } })
	local DYMEK = K.przedmiot("dymek", { { "kula", 0.72, 0.72, 0.72, 0, 0, 0, SLIWKA }, { "kula", 0.54, 0.54, 0.54, 0.36, 0.12, 0.05, SLIWKA_J }, { "kula", 0.5, 0.5, 0.5, -0.3, -0.16, 0.1, SLIWKA_C } })

	-- ognisty przecinek: gruba główka i zakrzywiony ogon na okręgu o promieniu 1,45 (środek obiegu w zerze)
	local czerw, zar = {}, {}
	for i, q in { { 200, 1.06 }, { 184, 1.1 }, { 167, 0.94 }, { 150, 0.74 }, { 134, 0.52 }, { 119, 0.32 }, { 106, 0.15 } } do
		local x, y = math.cos(rad(q[1])) * 1.45, math.sin(rad(q[1])) * 1.45
		czerw[i] = { x, y, q[2] }
		if i <= 5 then
			zar[i] = { x * 0.97, y * 0.97, q[2] * 0.58 }
		end
	end
	local PRZECINEK = K.przedmiot("ognisty_przecinek", K.razem({ K.sznur(czerw, 0.8, 0.24, 0, { CZERWIEN }, 2.7) }, { K.sznur(zar, 1, 0.5, 0, { POMARANCZ }, 2.5, true) },
		{ { { "kula", 0.6, 0.6, 1.2, math.cos(rad(190)) * 1.45, math.sin(rad(190)) * 1.45, 0, KREM, neon = true } } }))
	local ZARODEK = K.przedmiot("jasna_kula", { { "kula", 1.3, 1.3, 1.3, 0, 0, 0, ZOLTY, neon = true }, { "kula", 1.04, 1.04, 1.04, -0.06, 0.08, 0.26, KREM, neon = true } })

	-- korona: płatek ognia (+Z = na zewnątrz)
	local PLATEK_D = K.przedmiot("platek_ognia", plomien(K, 1.6, 2.9, 0.62, OGIEN))
	local PLATEK_M = K.przedmiot("platek_ognia_niski", plomien(K, 1.5, 2.2, 0.6, OGIEN))

	-- drobiazgi
	local PLOMYK = K.przedmiot("plomyk", K.razem({ { { "elipsa", 0.66, 0.8, 0.5, 0, 0.36, 0, POMARANCZ, neon = true }, { "elipsa", 0.38, 0.5, 0.64, -0.02, 0.28, 0, KREM, neon = true } } }, { K.zab(0.86, 0.54, 0.3, POMARANCZ, "#FF6E1A", true), 0.03, 0.42, 0, 0, 0, -8 }))
	local ISKRA = K.przedmiot("iskra", { { "blok", 0.3, 0.3, 0.16, 0, 0, 0, ZOLTY, 0, 0, 45, neon = true } })
	local WEGIELEK = K.przedmiot("wegielek", { { "blok", 0.8, 0.8, 0.8, 0, 0, 0, WEGIEL, 0, 20, 12 }, { "blok", 0.82, 0.82, 0.82, 0, 0, 0, WEGIEL_J, 45, 20, 45 },
		{ "blok", 0.14, 0.7, 1.12, -0.06, 0.1, 0, POMARANCZ, 0, 0, 34, neon = true }, { "blok", 0.13, 0.5, 1.12, 0.2, -0.16, 0, POMARANCZ, 0, 0, -48, neon = true } })

	-- wypalone koło z żarzącym się, falującym brzegiem
	local kolo = { { "walec", 0.14, 4.5, 4.5, 0, 0.03, 0, WEGIEL, 0, 0, 90 }, { "elipsa", 2.2, 0.12, 1.3, -0.7, 0.07, 0.5, WEGIEL_J, 0, 24, 0 }, { "elipsa", 1.7, 0.12, 1, 0.9, 0.07, -0.6, WEGIEL_J, 0, -30, 0 } }
	for i = 1, 14 do
		local a = i * 360 / 14
		local R = 2.28 + 0.12 * (i % 2)
		table.insert(kolo, { "elipsa", 1.25, 0.16, 0.5, math.cos(rad(a)) * R, 0, math.sin(rad(a)) * R, if i % 2 == 0 then POMARANCZ else ZOLTY, 0, 90 - a, 0, neon = true })
	end
	local KOLO = K.przedmiot("wypalone_kolo", kolo)

	-- stan: przypieczona pianka na patyku; ogień rysuje się osobno
	local PIANKA_B, PIANKA_C, PRZYPALONE, BRAZ = "#FFF3E2", "#F2D3B4", "#D98A4A", "#5A3426"
	local PIANKA = K.przedmiot("pianka_na_patyku", {
		{ "walec", 1.5, 0.26, 0.26, 0, 0.5, 0, "#9A5E34", 0, 0, 90 }, { "walec", 0.5, 0.18, 0.18, 0.2, 0.46, 0, "#7E4A2A", 0, 0, 42 },
		{ "walec", 1.2, 1.5, 1.5, 0, 1.75, 0, PIANKA_B, 0, 0, 90 }, { "elipsa", 1.54, 0.56, 1.54, 0, 2.34, 0, PRZYPALONE }, { "elipsa", 1.5, 0.5, 1.5, 0, 1.15, 0, PIANKA_C },
		{ "elipsa", 1.1, 0.9, 0.34, 0.3, 2.06, 0.56, PRZYPALONE, 0, 24, -10 }, { "elipsa", 0.5, 0.96, 0.3, -0.6, 1.86, 0.36, PRZYPALONE, 0, -58, 6 }, { "elipsa", 1.2, 0.34, 1.2, 0.04, 2.5, 0.04, BRAZ },
	})

	local OGIEN_PIANKI = K.przedmiot("ogien_na_piance", plomien(K, 1, 1.7, 0.6, OGIEN))

	Efekty.POCISKI.kula_z_jezykami = K.pocisk(function(b)
		local kula, ogon, dym = K.bryly(b, KULA), jezyki(K, b, JEZYK, { 1.14, 0.42, -0.38, -1.12 }, { 2.1, 3.1, 3.5, 2.2 }, 4), {}
		for i = 1, 4 do
			dym[i] = K.bryly(b, DYMEK)
		end
		return function(c, wiek, u)
			-- mała przy kosturze, w locie rośnie do olbrzyma
			local w = (0.56 + 0.46 * gladko(u / 0.6)) * math.min(1, wiek * 14)
			kula(c * CFrame.Angles(0, 0, 0.09 * math.sin(wiek * 26)), w * (1 + 0.05 * math.sin(wiek * 38)))
			ogon(c, wiek, w)
			for i, rys in dym do
				local t = (wiek * 1.7 + i * 0.25) % 1
				rys(c * CFrame.new(-2.2 - 3.4 * t, (0.5 + 0.5 * t) * (if i % 2 == 0 then 1 else -1), 0.4 * math.sin(i * 2)) * CFrame.Angles(0, 0, wiek * 4 + i), (0.5 + 0.8 * t) * (1 - t ^ 2) * math.min(1, wiek * 5))
			end
		end
	end)

	-- wieniec kłębów jak kalafior, środek pusty: kremowe gasną pierwsze, śliwkowe w rogach ostatnie
	local function wieniec(fx, p: Vector3, s: number, krytyk: boolean)
		local WARSTWY = {
			{ ile = 9, R = 1.7, r = 1.3, barwa = KREM, neon = true, z = 1.5, czas = 0.36, od = 0 },
			{ ile = 10, R = 2.5, r = 1.5, barwa = POMARANCZ, neon = true, z = 1.05, czas = 0.46, od = 18 },
			{ ile = if krytyk then 0 else 10, R = 3.25, r = 1.6, barwa = CZERWIEN, z = 0.6, czas = 0.54, od = 0 },
		}
		ruch(fx, 0.72, function(b)
			local l = {}
			for _, q in WARSTWY do
				for i = 1, q.ile do
					table.insert(l, { rys = b("kula", if q.neon then K.naNeon(q.barwa) else K.hex(q.barwa), if q.neon then NEON else GLADKI), a = rad(q.od + i * 360 / q.ile) + K.r(-0.1, 0.1), R = q.R * K.r(0.94, 1.06), r = q.r * K.r(0.85, 1.15), z = q.z, czas = q.czas * K.r(0.9, 1.1) })
				end
			end
			for i = 1, if krytyk then 0 else 12 do
				local rog = 45 + 90 * (i % 4)
				table.insert(l, { rys = b("kula", K.hex(if i % 3 == 0 then SLIWKA_J elseif i % 3 == 1 then SLIWKA else SLIWKA_C), GLADKI), a = rad(rog + (math.floor(i / 4) - 1) * 13), R = 3.95 + 0.4 * (i % 2), r = 1.35 - 0.2 * (i % 3), z = 0.3, czas = 0.72, dym = true })
			end
			local c = K.kuKamerze(p)
			return function(wiek)
				for _, q in l do
					local u = math.min(1, wiek / q.czas)
					local R = q.R * (0.42 + 0.58 * wybicie(wiek / 0.22)) * s
					local g = math.min(1, wiek / 0.07) * (1 - gladko((u - 0.55) / 0.45))
					K.ust(q.rys, V(1, 1, 1) * math.max(q.r * g * s, 0.05), c * CFrame.new(math.cos(q.a) * R, math.sin(q.a) * R + (if q.dym then 1.2 * u * u else 0), q.z))
				end
			end
		end)
	end

	-- korona płomieni wokół stóp i wypalone koło z czterema płomykami
	local function korona(fx, z: Vector3, R: number, s: number, ile: number, czas: number)
		K.krag(fx, z, { PLATEK_D, PLATEK_M }, { ile = ile, R = R, od = 90, do_ = 450, czas = czas, w = s, doWidza = true, kolejno = 0.05, rosnie = 0.15, znika = 0.24, przed = 0.6, ruch = function(wiek, i, _, kat)
			-- przodem do widza i na zewnątrz (z boku płatek byłby cienką kreską)
			return 1 + 0.08 * wybicie(wiek / 0.3), 0, CFrame.Angles(0, 0.45 * math.cos(kat), -0.52 * math.cos(kat) + 0.08 * math.sin(wiek * 24 + i * 2)), 1 + 0.09 * math.sin(wiek * 31 + i * 1.3)
		end })
	end
	local function wypal(fx, z: Vector3, s: number, stoi: number)
		K.pokaz(fx, KOLO, { czas = stoi, w = s, rosnie = 0.16, znika = 0.3, ruch = function(wiek)
			return K.kuKamerze(z) * CFrame.new(0, 0.07, 0), 1 + 0.025 * math.sin(wiek * 16)
		end })
		K.krag(fx, z, PLOMYK, { ile = 4, R = 1.5 * s, od = 30, czas = stoi, w = 0.95 * s, doWidza = true, wys = 0.1, rosnie = 0.2, znika = 0.24, ruch = function(wiek, i)
			return 1, 0, CFrame.Angles(0, 0, 0.12 * math.sin(wiek * 13 + i * 2)), 1 + 0.16 * math.sin(wiek * 22 + i * 1.6)
		end })
	end

	Scenki.wielka_kula_ognia = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local function kostur(): Vector3
				return K.punktA(A, "Pocisk", 0.75)
			end
			-- trzy ogniste przecinki krążą coraz ciaśniej wokół rosnącej jasnej kuli
			ruch(fx, T, function(b)
				local l, jadro = { K.bryly(b, PRZECINEK), K.bryly(b, PRZECINEK), K.bryly(b, PRZECINEK) }, K.bryly(b, ZARODEK)
				return function(wiek, u)
					local c = K.kuKamerze(kostur()) * CFrame.new(0, 0, 0.5)
					local g = gladko(u / 0.35)
					local obieg = wiek * 7 + 5 * u * u
					for i, rys in l do
						rys(c * CFrame.Angles(0, 0, obieg + i * 2.094), g * (1.04 - 0.42 * gladko((u - 0.4) / 0.6)) * (1 - gladko((u - 0.93) / 0.07)))
					end
					jadro(c, (0.3 + 0.85 * gladko(u)) * math.min(1, wiek * 10) * (1 + 0.07 * math.sin(wiek * 36)))
				end
			end)
			K.zlatuja(fx, { ISKRA, PLOMYK, ISKRA }, kostur, { ile = 9, R = 3.3, czas = T, w = 0.9, z = 0.8 })
		end,
		wypuszczenie = function(fx, k)
			local c, zn = K.ukladCiosu(k.od, k.kier)
			-- wieniec ognia otwiera się za kulą, dym zostaje przy kosturze
			K.wachlarz(fx, { PLATEK_M, PLOMYK }, { p = k.od - k.kier * 0.4, katy = if zn > 0 then { 96, 132, 166, 200, 234, 268 } else { 84, 48, 14, -20, -54, -88 }, R0 = 0.5, R1 = 2, czas = 0.34, w = 0.72, blizej = 0.3 })
			K.wachlarz(fx, DYMEK, { p = (c * CFrame.new(-0.7 * zn, 0, 0)).Position, ile = 5, R0 = 0.4, R1 = 1.9, czas = 0.5, w = 1, blizej = 0, obrot = 60 })
			if k.unik then
				-- pudło: kula leci dalej i wybucha na ziemi za wrogiem
				local za = V(k.punkt.X, k.ziemia.Y, k.punkt.Z) + k.kier * 5
				po(fx, k.czas * 1.03, function()
					korona(fx, za, 1.05, 0.72, 6, 0.6)
					K.wachlarz(fx, { DYMEK, ISKRA, WEGIELEK }, { p = za + V(0, 1, 0), ile = 7, od = 0, do_ = 180, R0 = 0.5, R1 = 2.8, czas = 0.5, w = 0.9, blizej = 0 })
				end)
				po(fx, k.czas * 1.03 + 0.14, function()
					K.pokaz(fx, KOLO, { czas = 0.95, w = 0.62, rosnie = 0.14, znika = 0.26, cf = K.kuKamerze(za) * CFrame.new(0, 0.07, 0) })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 0.95), k.punkt, k.ziemia
			local R = math.max(1.7 * s, K.cialo(k.D) + 0.35)
			K.blysk(fx, k.D, K.hex(POMARANCZ), 0.09)
			-- kula rozpłaszcza się na wrogu i pęka
			local c, zn = K.ukladCiosu(p, k.kier)
			K.pokaz(fx, KULA, { czas = 0.13, w = s, rosnie = 0, znika = 0.05, ruch = function(wiek)
				local u = wiek / 0.13
				return c * CFrame.new(-0.7 * zn, 0, 0.9) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0), 1 + 0.35 * u, 1 + 0.5 * u
			end })
			po(fx, 0.05, function()
				wieniec(fx, p, 0.98 * s, k.krytyk)
			end)
			po(fx, if k.krytyk then 0.3 else 0.16, function()
				korona(fx, z, R, 0.98 * s, if k.krytyk then 6 else 7, 0.82)
			end)
			po(fx, if k.krytyk then 0.42 else 0.24, function()
				K.rozrzut(fx, { WEGIELEK, PLOMYK, ISKRA, WEGIELEK, DYMEK, ISKRA, WEGIELEK, PLOMYK }, { p = p, ile = if k.krytyk then 4 else 8, sila = 12, gora = 15, czas = 0.95, podloga = z.Y, w = s })
			end)
			po(fx, 0.78, function()
				wypal(fx, z, 0.86 * math.max(s, R / 2.1), 1.3)
			end)
		end,
	}

	Efekty.WYGLADY.pianka_na_patyku = K.naGlowieAlboPiersi(PIANKA, {
		puls = 0.55, w = 0.74, gora = 0.95, tyl = 0.1, pochyl = -20, kiwa = 0.07, szczyt = 3.9, odpryski = { ISKRA, PLOMYK, ISKRA }, ile = 5,
		dodatki = function(b)
			local ogien, dym = K.bryly(b, OGIEN_PIANKI), K.bryly(b, DYMEK)
			return function(baza, wiek, puls, _, g)
				ogien(baza * CFrame.new(0.08 * g, 2.42 * g, 0) * CFrame.Angles(0, 0, 0.12 * math.sin(wiek * 9)), g * (1 + 0.12 * math.sin(wiek * 23) + 0.45 * puls), 1 + 0.14 * math.sin(wiek * 17))
				local t = (wiek * 0.7) % 1
				dym(baza * CFrame.new((0.2 + 0.4 * math.sin(t * 6)) * g, (3.9 + 1.1 * t) * g, -0.1), g * 0.66 * math.sin(math.pi * t))
			end
		end,
	}, { w = 0.6, x = 0 })
end

------------------------------------------------------------------ ICE BOLT
local function lodowyPocisk(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local LOD_J, LOD, LOD_C = "#A6F0FA", "#5ED2EC", "#3C9FD6"
	local SNIEG, SNIEG_C, FIOLET = "#FFFFFF", "#D6E6FF", "#8E93EC"

	-- świder: cztery coraz węższe, przekręcone plastry z białymi krawędziami i ostry czubek w +X
	local swider = {}
	for i, q in { { 1.42, -1.5 }, { 1.16, -0.66 }, { 0.88, 0.1 }, { 0.6, 0.78 } } do
		local r, x, a = q[1], q[2], i * 24
		for j, barwa in { LOD_J, LOD, if i == 1 then FIOLET else LOD_C } do
			table.insert(swider, { "blok", 0.94, r, r * 1.732, x, 0, 0, barwa, a + j * 60, 0, -15 })
		end
		table.insert(swider, { "walec", 0.2, r * 1.94, r * 1.94, x + 0.4, 0, 0, SNIEG, a, 0, -15 })
	end
	local SWIDER = K.przedmiot("lodowy_swider", K.razem({ swider }, { ostroslup(0.44, 1.6, { LOD_J, SNIEG, LOD, SNIEG_C }), 1.16, 0, 0, 0, 0, -90 }))
	local WSTEGA = K.przedmiot("wstega_szronu", { { "elipsa", 1.15, 0.66, 0.2, 0, 0, 0, SNIEG_C }, { "elipsa", 1.05, 0.26, 0.26, 0, 0.16, 0, SNIEG } })
	local KOSTKA = K.przedmiot("kostka_lodu", { { "blok", 0.62, 0.62, 0.62, 0, 0, 0, "#CDF5FD", 24, 36, 0 } })

	-- kryształ w śnieżnej czapie: graniastosłup z dwóch bloków, biały czubek
	local function krysztal(szer: number, wys: number)
		local r = szer / 2
		return K.razem({ { { "blok", r, wys, r * 1.732, 0, wys / 2, 0, LOD_J }, { "blok", r, wys, r * 1.732, 0, wys / 2, 0, LOD, 0, 60, 0 }, { "blok", r, wys, r * 1.732, 0, wys / 2, 0, LOD_C, 0, 120, 0 }, { "walec", wys * 0.16, szer * 1.04, szer * 1.04, 0, wys * 0.98, 0, SNIEG, 0, 0, 90 } } },
			{ ostroslup(szer * 0.42, wys * 0.4, { SNIEG, SNIEG_C }), 0, wys * 1.04, 0 })
	end
	local KRYSZTAL_D = K.przedmiot("krysztal_wysoki", krysztal(1.12, 2.5))
	local KRYSZTAL_M = K.przedmiot("krysztal_niski", krysztal(1, 1.75))

	-- zbieranie: dwie skrzyżowane obręcze lodu wokół kryształka
	local OBRECZ = K.przedmiot("obrecz_lodu", K.luk({ R = 1.6, szer = 0.2, gr = 0.2, n = 12, barwy = { LOD_J, LOD } }))
	local KRYSZTALIK = K.przedmiot("krysztalik", K.razem({ K.romb(1.5, 0.8, 0.5, LOD_J, LOD, 0.55) }, { K.romb(0.9, 0.44, 0.62, SNIEG, LOD_J, 0.6), -0.04, 0.1, 0 }))
	local SNIEZKA = K.przedmiot("sniezka", { { "kula", 0.66, 0.66, 0.66, 0, 0, 0, SNIEG }, { "kula", 0.42, 0.42, 0.42, 0.2, -0.14, 0.1, SNIEG_C }, { "kula", 0.4, 0.4, 0.4, -0.18, 0.16, 0.12, SNIEG } })

	-- trójkątna tafla ze śniegiem na szerokim brzegu, szpicem do środka (−Y)
	local function tafla(szer: number, wys: number)
		return K.razem({ K.zab(wys, szer, 0.24, LOD, LOD_J), 0, wys / 2, 0, 0, 0, 180 }, { { { "blok", szer * 0.94, 0.32, 0.34, 0, wys / 2 - 0.06, 0, SNIEG } } })
	end
	local TAFLA_D, TAFLA_M = K.przedmiot("tafla_duza", tafla(1.6, 1.9)), K.przedmiot("tafla_mala", tafla(0.86, 1.1))
	local ODLAMEK = K.przedmiot("odlamek_lodu", K.razem({ K.romb(0.9, 0.62, 0.3, LOD_J, LOD_C, 0.4) }))

	-- płatek śniegu: trzy belki i sześć grotów
	local function platek(R: number, gr: number, szer: number, barwa: string, cien: string)
		local l = {}
		for i = 1, 3 do
			table.insert(l, { "blok", R * 2, szer, gr, 0, 0, 0, barwa, 0, 0, i * 60 })
		end
		for i = 1, 6 do
			local a = i * 60
			for _, zn in { 1, -1 } do
				table.insert(l, { "blok", R * 0.42, szer * 0.86, gr * 0.96, math.cos(rad(a)) * R * 0.66 + math.cos(rad(a + 52 * zn)) * R * 0.2, math.sin(rad(a)) * R * 0.66 + math.sin(rad(a + 52 * zn)) * R * 0.2, 0, cien, 0, 0, a + 52 * zn })
			end
		end
		return l
	end
	local PLATEK_S = K.przedmiot("platek_sniegu", { { "blok", 1.3, 0.24, 0.22, 0, 0, 0, SNIEG }, { "blok", 1.3, 0.24, 0.22, 0, 0, 0, SNIEG_C, 0, 0, 60 }, { "blok", 1.3, 0.24, 0.22, 0, 0, 0, SNIEG, 0, 0, 120 }, { "blok", 0.46, 0.46, 0.3, 0, 0, 0, LOD_J, 0, 0, 45 } })
	-- tafla lodu na ziemi z wielkim płatkiem śniegu
	local TARCZA = K.przedmiot("tafla_na_ziemi", K.razem({ { { "walec", 0.2, 5, 5, 0, -0.04, 0, LOD_C, 0, 0, 90 }, { "walec", 0.24, 4.7, 4.7, 0, 0, 0, LOD_J, 0, 0, 90 } } }, { platek(1.95, 0.24, 0.44, SNIEG, "#EAF6FF"), 0, 0.1, 0, -90 }))

	-- stan: para wielkich lodowych butów, nosek w +X
	local BUT = K.przedmiot("lodowy_but", {
		{ "blok", 0.58, 1.4, 1, -0.3, 1.1, 0, LOD_J }, { "blok", 0.58, 1.4, 1, -0.3, 1.1, 0, LOD, 0, 60, 0 }, { "blok", 0.58, 1.4, 1, -0.3, 1.1, 0, LOD_C, 0, 120, 0 },
		{ "walec", 0.26, 1.3, 1.3, -0.3, 1.78, 0, SNIEG, 0, 0, 90 }, { "walec", 0.3, 0.84, 0.84, -0.3, 1.79, 0, LOD_C, 0, 0, 90 },
		{ "blok", 1, 0.66, 1.04, 0.1, 0.5, 0, LOD_J }, { "elipsa", 1.24, 0.98, 1.06, 0.66, 0.44, 0, LOD }, { "blok", 1.86, 0.2, 1.1, 0.14, 0.1, 0, LOD_C },
		{ "elipsa", 0.5, 0.62, 0.4, -0.52, 1.62, 0.52, SNIEG }, { "elipsa", 0.66, 0.26, 0.66, 0.66, 0.9, 0, SNIEG },
	})

	Efekty.POCISKI.lodowy_swider = K.pocisk(function(b)
		local glowa, wst, kostki = K.bryly(b, SWIDER), {}, {}
		for i = 1, 8 do
			wst[i] = K.bryly(b, WSTEGA)
		end
		for i = 1, 4 do
			kostki[i] = K.bryly(b, KOSTKA)
		end
		return function(c, wiek, u)
			local w = (0.5 + 0.5 * gladko(u / 0.75)) * math.min(1, wiek * 14)
			glowa(c * CFrame.Angles(wiek * 24, 0, 0), w)
			for i, rys in wst do
				local s = (i - 0.5) / 8
				local function y(x: number): number
					return (0.24 + 0.7 * x) * math.sin(wiek * 15 - x * 6.4)
				end
				local nachylenie = (y(s - 0.06) - y(s + 0.06)) / (0.12 * 5)
				rys(c * CFrame.new(-1.6 * w - 5 * s * w, y(s) * w, 0) * CFrame.Angles(0, 0, math.atan2(nachylenie, 1)), w * (1.18 - 0.8 * s) * (if wiek * 12 > s * 5 then 1 else 0))
			end
			for i, rys in kostki do
				local a = wiek * 9 + i * 1.571
				rys(c * CFrame.new((-1.4 - 0.95 * i) * w, math.sin(a) * 1.1 * w, math.cos(a) * 1.1 * w) * CFrame.Angles(a, a, 0), w * (1 - 0.1 * i))
			end
		end
	end)

	-- kryształy wyrastają z ziemi wokół miejsca, z przodu przerwa
	local function krysztaly(fx, z: Vector3, R: number, s: number, ile: number, czas: number)
		K.krag(fx, z, { KRYSZTAL_D, KRYSZTAL_M }, { ile = ile, R = R, od = -52, do_ = 232, czas = czas, w = s, pochyl = 27, wys = -0.25, kolejno = 0.16, rosnie = 0.15, znika = 0.22, losowo = 0.08, ruch = function(wiek, i)
			return 1, 0.12 * math.exp(wiek * -7) * math.sin(wiek * 30 + i), nil, 1
		end })
	end

	Scenki.swider_i_krysztaly = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local function kostur(): Vector3
				return K.punktA(A, "Pocisk", 0.75)
			end
			ruch(fx, T, function(b)
				local o1, o2, jadro = K.bryly(b, OBRECZ), K.bryly(b, OBRECZ), K.bryly(b, KRYSZTALIK)
				return function(wiek, u)
					local c = K.kuKamerze(kostur()) * CFrame.new(0, 0, 0.5)
					local g = sprezyscie(u / 0.35) * (1 - 0.35 * gladko((u - 0.5) / 0.5)) * (1 - gladko((u - 0.93) / 0.07))
					o1(c * CFrame.Angles(0, 0, 0.75) * CFrame.Angles(rad(64), 0, 0) * CFrame.Angles(0, 0, wiek * 9), g)
					o2(c * CFrame.Angles(0, 0, -0.75) * CFrame.Angles(rad(64), 0, 0) * CFrame.Angles(0, 0, wiek * -9), g)
					jadro(c * CFrame.Angles(0, 0.7 * math.sin(wiek * 9), 0), (0.5 + 0.8 * gladko(u)) * math.min(1, wiek * 10))
				end
			end)
			K.zlatuja(fx, { SNIEZKA, KOSTKA }, kostur, { ile = 8, R = 3.2, czas = T, w = 0.8, z = 0.7 })
		end,
		wypuszczenie = function(fx, k)
			local c, zn = K.ukladCiosu(k.od, k.kier)
			K.pokaz(fx, OBRECZ, { czas = 0.34, rosnie = 0, znika = 0.14, ruch = function(wiek)
				local x = wybicie(wiek / 0.26)
				return c * CFrame.new((0.2 + 0.7 * x) * zn, 0, 0) * CFrame.Angles(0, rad(-62 * zn), 0) * CFrame.Angles(0, 0, wiek * 6), 0.35 + 0.95 * x
			end })
			K.wachlarz(fx, { ODLAMEK, SNIEZKA }, { p = k.od, katy = if zn > 0 then { 62, 104, 146, 188, 230, 272 } else { 118, 76, 34, -8, -50, -92 }, R0 = 0.6, R1 = 2.5, czas = 0.38, w = 0.85, blizej = 0.3, obrot = 90 })
			if k.unik then
				-- pudło: świder wbija się w ziemię za wrogiem i tam wyrastają kryształy
				local za = V(k.punkt.X, k.ziemia.Y, k.punkt.Z) + k.kier * 5
				po(fx, k.czas * 1.03, function()
					K.pokaz(fx, TARCZA, { czas = 1.05, w = 0.6, rosnie = 0.12, znika = 0.24, cf = K.kuKamerze(za) * CFrame.new(0, 0.1, 0) })
					krysztaly(fx, za, 0.75, 0.72, 5, 0.85)
					K.wachlarz(fx, { ODLAMEK, SNIEZKA }, { p = za + V(0, 1, 0), ile = 6, od = 0, do_ = 180, R0 = 0.4, R1 = 2.4, czas = 0.42, w = 0.85, blizej = 0.2 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 0.95), k.punkt, k.ziemia
			local R = math.max(1.75 * s, K.cialo(k.D) + 0.3)
			local c, zn = K.ukladCiosu(p, k.kier)
			K.blysk(fx, k.D, K.hex(LOD_J), 0.08)
			-- świder jeszcze chwilę wierci się w celu, drży i kurczy się
			K.pokaz(fx, SWIDER, { czas = 0.36, w = s, rosnie = 0, znika = 0.14, ruch = function(wiek)
				return c * CFrame.new((-1.5 + 0.5 * math.min(1, wiek / 0.2)) * zn, 0.07 * math.sin(wiek * 90), 0.8) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0) * CFrame.Angles(wiek * 34, 0, 0), 1
			end })
			-- trójkątne tafle rozlatują się w wieńcu, środek zostaje pusty
			K.wachlarz(fx, { TAFLA_D, TAFLA_M }, { p = p, ile = if k.krytyk then 6 else 10, R0 = 1.3 * s, R1 = 4 * s, czas = 0.5, w = s, blizej = 1.7, losowo = 0.12 })
			po(fx, 0.36, function()
				K.pokaz(fx, TARCZA, { czas = 1.35, w = 0.9 * math.max(s, R / 2.1), rosnie = 0.16, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.1, 0) })
			end)
			po(fx, if k.krytyk then 0.26 else 0.14, function()
				krysztaly(fx, z, R, 1.02 * s, if k.krytyk then 6 else 7, 0.95)
			end)
			po(fx, if k.krytyk then 0.4 else 0.28, function()
				K.rozrzut(fx, { KOSTKA, SNIEZKA, ODLAMEK, PLATEK_S, KOSTKA, SNIEZKA, ODLAMEK, KOSTKA }, { p = p, ile = if k.krytyk then 3 else 7, sila = 11, gora = 14, czas = 0.95, podloga = z.Y, w = s })
			end)
		end,
	}

	-- stan: spowolnienie; buty spadają na stopy wroga, przy tyknięciu ciężko tupią na przemian
	Efekty.WYGLADY.lodowe_buty = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.6)
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		local buty = { K.bryly(b, BUT), K.bryly(b, BUT) }
		local R = K.cialo(aktor)
		local q = math.clamp(K.wzrostCelu(aktor) / 4.4, 0.9, 1.6)
		function o:rysuj(cf)
			local e = K.kuKamerze(cf.Position)
			local bok = if math.sign(cf.LookVector:Dot(e.RightVector)) < 0 then -1 else 1
			local puls = self.pulsy / 0.6
			for i, rys in buty do
				local t = self.wiek - 0.1 * (i - 1)
				local spada = math.max(0, 1 - t / 0.16)
				local krok = math.max(0, math.sin(puls * 12.57 + i * math.pi)) * (if puls > 0 then 1 else 0)
				local ladowanie = math.exp(math.max(0, t - 0.16) * -11) * math.cos(math.max(0, t - 0.16) * 30) * (if t > 0.16 then 1 else 0)
				local x = (if i == 1 then -0.62 else 0.72) * q
				rys(e * CFrame.new(x * bok, 4 * spada + 0.8 * q * krok, R * 0.62 + (if i == 1 then 0.1 else 0.5) * q) * CFrame.Angles(0, if bok < 0 then math.pi + 0.5 else -0.5, 0) * CFrame.Angles(0, 0, 0.3 * krok), if t > 0 then 0.98 * q else 0, 1 - 0.26 * ladowanie)
			end
		end
		function o:buch(cf)
			K.rozrzut(fx, { SNIEZKA, KOSTKA }, { p = cf.Position + V(0, 0.8 * q, 0), ile = 4, sila = 6, gora = 8, czas = 0.7, podloga = cf.Position.Y, w = 0.8 * q })
		end
		return o
	end
end

------------------------------------------------------------------ BARRIER
local function bariera(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local NIEB_J, NIEB, NIEB_C, FIOLET = "#7FC4FF", "#3F97F0", "#2B5FD2", "#6F62E0"
	local BIEL, CYJAN = "#F2FBFF", "#4FE0FF"

	-- płytka: sześciokąt przodem do widza; z przodu kopuły ma świecącą białą krawędź
	local PLYTKA = K.przedmiot("plytka", K.razem({ K.heks(1.1, 0.16, BIEL, true) }, { K.heks(0.98, 0.3, NIEB) }))
	local PLYTKA_T = K.przedmiot("plytka_tylna", K.heks(1.02, 0.26, NIEB_C))
	local PLYTKA_S = K.przedmiot("plytka_schodek", K.heks(0.98, 0.3, NIEB_J))

	-- plaster miodu na ziemi: siedem pustych sześciokątów (wspólne boki liczone raz), od środka na zewnątrz
	local plaster, byly = {}, {}
	local function szesciokat(x0: number, y0: number)
		for j = 1, 6 do
			local a = 30 + j * 60
			local x, y = x0 + math.cos(rad(a)) * 0.866, y0 + math.sin(rad(a)) * 0.866
			local klucz = math.floor(x * 20 + 0.5) .. "_" .. math.floor(y * 20 + 0.5)
			if not byly[klucz] then
				byly[klucz] = true
				table.insert(plaster, { "blok", 1.14, 0.2, 0.2, x, y, 0, if j % 2 == 0 then CYJAN else NIEB_J, 0, 0, a + 90, neon = true })
			end
		end
	end
	szesciokat(0, 0)
	for i = 1, 6 do
		szesciokat(math.cos(rad(30 + i * 60)) * 1.732, math.sin(rad(30 + i * 60)) * 1.732)
	end
	local PLASTER = K.przedmiot("plaster_na_ziemi", K.razem({ plaster, 0, 0, 0, -90 }))

	-- stan: płaska obręcz i cztery małe płytki, które na niej stoją
	local OBRECZ = K.przedmiot("obrecz", K.razem({ K.luk({ R = 2.6, szer = 0.52, gr = 0.24, n = 12, barwy = { NIEB } }), 0, 0, 0, -90 }))
	local PLYTKA_M = K.przedmiot("plytka_mala", K.razem({ K.heks(0.6, 0.24, NIEB) }, { { { "blok", 0.5, 0.5, 0.32, 0, 0, 0, NIEB_J, 0, 0, 45 } } }))

	-- cios w barierę: kwiat z sześciu płytek, w środku pęknięta, za nią biała tarcza błysku
	local kwiat = { { { { "walec", 0.2, 2.6, 2.6, 0, 0, 0.06, BIEL, 0, 90, 0, neon = true } } }, { K.heks(0.94, 0.3, NIEB_C), 0, 0, 0.12 }, { { { "blok", 1.15, 0.13, 0.4, 0, 0, 0.16, BIEL, 0, 0, 38, neon = true }, { "blok", 0.8, 0.12, 0.4, 0.1, 0, 0.16, BIEL, 0, 0, -52, neon = true } } } }
	for i = 1, 6 do
		local a = rad(30 + i * 60)
		table.insert(kwiat, { K.heks(0.86, 0.26, if i % 2 == 0 then NIEB else NIEB_J), math.cos(a) * 1.62, math.sin(a) * 1.62, -0.06 })
	end
	local KWIAT = K.przedmiot("kwiat_z_plytek", K.razem(table.unpack(kwiat)))

	-- drobiazgi: pęknięta płytka, cała mała płytka, kostki światła
	local PEKNIETA = K.przedmiot("peknieta_plytka", { { "blok", 0.66, 1.14, 0.26, 0, 0, 0, NIEB, 0, 0, 60 }, { "blok", 0.66, 1.14, 0.26, 0.06, 0, 0, NIEB_J, 0, 0, 120 } })
	local KAWALEK = K.przedmiot("kawalek_plytki", K.zab(0.7, 0.6, 0.24, NIEB_J, FIOLET))
	local KOSTKA = K.przedmiot("kostka_swiatla", { { "blok", 0.4, 0.4, 0.4, 0, 0, 0, CYJAN, 20, 40, 0, neon = true } })
	local ISKRA = K.przedmiot("biala_iskra", { { "blok", 0.24, 0.24, 0.2, 0, 0, 0, BIEL, 0, 0, 45, neon = true } })

	-- miejsca płytek na kopule { wysokość, kąt wokół } w stopniach; przód (kąt 0 = ku widzowi) zostaje otwarty: widać kota
	local MIEJSCA = { { 90, 0 } }
	for i = 1, 5 do
		table.insert(MIEJSCA, { 47, i * 60 })
	end
	for i = 1, 8 do
		table.insert(MIEJSCA, { 12, i * 40 })
	end
	local function wymiary(A): (number, number)
		return math.max(K.cialo(A) + 1.1, 2.7), K.wzrostCelu(A) + 0.7
	end
	local function naKopule(q, a: number, b: number): CFrame
		local fi, te = rad(q[1]), rad(q[2])
		return CFrame.new(a * math.cos(fi) * math.sin(te), b * math.sin(fi), a * math.cos(fi) * math.cos(te)) * CFrame.Angles(0, te, 0) * CFrame.Angles(-math.atan2(a * math.sin(fi), b * math.cos(fi)), 0, 0) * CFrame.Angles(0, 0, rad(30))
	end

	Scenki.kopula_z_plytek = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local a, b = wymiary(A)
			-- na ziemi rysuje się plaster miodu, od środka
			ruch(fx, T + 0.5, function(br)
				local rys = K.bryly(br, PLASTER)
				return function(wiek)
					rys(K.kuKamerze(A:cfZiemi().Position) * CFrame.new(0, 0.1, 0), a * 0.42 * (1 - gladko((wiek - T - 0.3) / 0.2)), 1, function(i)
						return sprezyscie((wiek - i * 0.011) / 0.14)
					end)
				end
			end)
			-- płytki wstają spiralą jak kręcone schody
			ruch(fx, T, function(br)
				local l = {}
				for i = 1, 6 do
					l[i] = K.bryly(br, PLYTKA_S)
				end
				return function(wiek, u)
					local c = K.kuKamerze(A:cfZiemi().Position)
					for i, rys in l do
						local t = math.clamp((u - 0.08 * i) / 0.4, 0, 1)
						local kat = -0.9 + i * 0.86 + wiek * 2.4
						local y = (0.3 + 0.78 * i) * wybicie(t) * b / 5
						rys(c * CFrame.new(math.cos(kat) * a * 0.92, y, math.sin(kat) * a * 0.92) * CFrame.Angles(0, -kat, 0) * CFrame.Angles(rad(-90 + 14), 0, 0), (0.62 + 0.05 * i) * sprezyscie(t / 0.5) * (1 - gladko((u - 0.9) / 0.1)))
					end
				end
			end)
		end,

		aura = function(fx, k)
			local A, z = k.A, k.ziemia
			local a, b = wymiary(A)
			local w = 2 * math.pi * a * 0.978 / (9 * 1.732)
			K.blysk(fx, A, K.hex(NIEB_J), 0.1)
			local LOT, ZATRZASK, STOI = 0.13, 0.4, 1.06
			ruch(fx, STOI, function(br)
				local l, ile = {}, #MIEJSCA
				for i, q in MIEJSCA do
					local kat = i / ile * 6.283
					l[i] = { rys = K.bryly(br, if q[1] < 80 and math.cos(rad(q[2])) < -0.1 then PLYTKA_T else PLYTKA), cel = naKopule(q, a, b), i = i,
						skad = CFrame.new(math.cos(kat) * a * 1.35, b * 0.52 + math.sin(kat) * a * 1.05, 0.6) * CFrame.Angles(math.sin(kat) * -0.9, math.cos(kat) * 0.9, 0) }
				end
				local c = K.kuKamerze(z)
				return function(wiek)
					-- krąg płytek → kopuła → zatrzaśnięcie (podskok wielkości) → płytki gasną od góry
					local blysk = math.exp(math.max(0, wiek - ZATRZASK) * -9) * (if wiek > ZATRZASK then 1 else 0)
					for _, q in l do
						local x = gladko((wiek - LOT - 0.008 * q.i) / 0.17)
						local g = sprezyscie((wiek - 0.006 * q.i) / 0.12) * (1 - gladko((wiek - STOI + 0.34 - 0.012 * q.i) / 0.18))
						q.rys(c * q.skad:Lerp(q.cel, x), w * g * (1 + 0.1 * blysk))
					end
				end
			end)
			-- biały błysk na szwach w chwili zatrzaśnięcia
			po(fx, ZATRZASK - 0.03, function()
				local sr = z + V(0, b * 0.52, 0)
				K.wachlarz(fx, { ISKRA, KOSTKA, KAWALEK }, { p = sr, ile = 12, R0 = a * 0.95, R1 = a * 1.7, czas = 0.42, w = 1, blizej = 0.8, obrot = 90 })
			end)
			po(fx, STOI - 0.26, function()
				K.rozrzut(fx, { KOSTKA, PEKNIETA, ISKRA }, { p = z + V(0, b * 0.8, 0), ile = 6, sila = 8, gora = 8, czas = 0.75, podloga = z.Y, w = 0.8 })
			end)
		end,
	}

	-- stan: obręcz w pasie i cztery płytki krążą tak długo, jak trwa bariera; cios trafia w kwiat płytek, koniec = pęka
	Efekty.WYGLADY.obrecz_z_plytkami = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.5)
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		local obrecz, plytki = K.bryly(b, OBRECZ), {}
		for i = 1, 4 do
			plytki[i] = K.bryly(b, PLYTKA_M)
		end
		local a, h = wymiary(aktor)
		local cios, strona = 9, Vector3.zero
		function o:rysuj(cf, d)
			cios += d or 0
			local puls = self.pulsy / 0.5
			local g = sprezyscie((self.wiek - 0.2) / 0.3)
			local ugina = math.exp(cios * -6) * math.cos(cios * 24)
			local c = K.kuKamerze(cf.Position + V(0, h * 0.34 + 0.08 * math.sin(self.wiek * 2.4), 0) + strona * (0.5 * ugina)) * CFrame.Angles(0.05 * math.sin(self.wiek * 1.7) + 0.2 * ugina, 0, 0.05 * math.cos(self.wiek * 1.7))
			obrecz(c * CFrame.Angles(0, self.wiek * -0.5, 0), a / 2.6 * g * (1 + 0.08 * puls * math.sin(puls * 13)))
			for i, rys in plytki do
				local kat = self.wiek * 0.9 + i * math.pi / 2
				rys(c * CFrame.new(math.cos(kat) * a, 0.62 + 0.4 * math.abs(math.sin(puls * 6.283)) * puls, math.sin(kat) * a) * CFrame.Angles(0, math.pi / 2 - kat, 0), g * 1.05)
			end
		end
		function o:trafiony(p: Vector3, kier: Vector3)
			cios, strona = 0, kier
			local sr = aktor:cfZiemi().Position + V(0, h * 0.5, 0)
			local q = sr - kier * (a * 0.92) + V(0, math.clamp(p.Y - sr.Y, h * -0.2, h * 0.25), 0)
			local cf = CFrame.lookAt(q, q + kier + K.kuKamerze(q).LookVector * 0.7)
			K.pokaz(fx, KWIAT, { czas = 0.5, w = a * 0.36, rosnie = 0, znika = 0.18, ruch = function(wiek)
				return cf * CFrame.new(0, 0, -0.5 * math.exp(wiek * -10)), 0.55 + 0.5 * sprezyscie(wiek / 0.16), nil, function(i)
					-- biała tarcza błysku rośnie szybciej i gaśnie pierwsza
					return if i == 1 then (0.7 + 0.9 * wybicie(wiek / 0.2)) * (1 - gladko((wiek - 0.16) / 0.12)) else 1
				end
			end })
			K.rozrzut(fx, { KAWALEK, KOSTKA }, { p = q, ile = 4, sila = 8, gora = 9, czas = 0.6, podloga = aktor:cfZiemi().Position.Y, w = 0.8, kier = kier * -1 })
		end
		function o:koniec()
			local c = aktor:cfZiemi().Position + V(0, h * 0.4, 0)
			K.wachlarz(fx, { PEKNIETA, KOSTKA }, { p = c, ile = 10, od = 20, do_ = 380, R0 = a * 0.9, R1 = a * 1.7, czas = 0.55, w = 1, blizej = 0.8, obrot = 80 })
		end
		return o
	end
end

------------------------------------------------------------------ DARK CURSE
local function klatwa(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	-- światło walki zabiera fioletowi czerwień (#63308F → granat na ekranie), więc rama jest tu brudnoróżowa, a w grze śliwkowa
	local RAMA, RAMA_J, RAMA_C = "#94608E", "#B680B0", "#6B3F66"
	local SZKLO, SZKLO_J, SZKLO_C = "#B9A6E2", "#E9E0FC", "#8C76C6"
	local ZIEL, ZIEL_J, ZIEL_C, ZIEL_CC, RDZEN = "#7CF024", "#DCFF8C", "#48C81C", "#34A81C", "#9A4CA8"
	local OGIEN_Z = { ZIEL_C, ZIEL_CC, ZIEL, ZIEL_J }

	-- rama lustra: owal z klocków i zawijasy (krążek z jaśniejszym środkiem) na górze, dole i po bokach
	local AX, BY = 1.95, 2.65
	local rama = {}
	for i = 1, 16 do
		local t0, t1 = rad((i - 1) * 22.5), rad(i * 22.5)
		local x0, y0, x1, y1 = math.cos(t0) * AX, math.sin(t0) * BY, math.cos(t1) * AX, math.sin(t1) * BY
		rama[i] = { "blok", math.sqrt((x1 - x0) ^ 2 + (y1 - y0) ^ 2) * 1.2, 0.46, 0.5, (x0 + x1) / 2, (y0 + y1) / 2, 0, RAMA, 0, 0, math.deg(math.atan2(y1 - y0, x1 - x0)) }
	end
	for _, q in { { -0.4, BY + 0.34 }, { 0.4, BY + 0.34 }, { -0.4, -BY - 0.34 }, { 0.4, -BY - 0.34 }, { -AX - 0.3, 0.38 }, { -AX - 0.3, -0.38 }, { AX + 0.3, 0.38 }, { AX + 0.3, -0.38 } } do
		table.insert(rama, { "walec", 0.52, 0.82, 0.82, q[1], q[2], 0, RAMA, 0, 90, 0 })
		table.insert(rama, { "walec", 0.62, 0.38, 0.38, q[1], q[2], 0, RAMA_J, 0, 90, 0 })
	end
	local RAMA_P = K.przedmiot("rama_lustra", rama)
	local TAFLA = K.przedmiot("tafla_lustra", { { "elipsa", 3.8, 5.2, 0.2, 0, 0, -0.06, SZKLO, prz = 0.4 }, { "blok", 0.52, 3.1, 0.2, -0.4, 0.24, 0, SZKLO_J, 0, 0, -34, prz = 0.25 }, { "blok", 0.22, 2.7, 0.2, 0.26, -0.14, 0, SZKLO_J, 0, 0, -34, prz = 0.25 } })
	local PEKNIECIE = K.przedmiot("pekniecie_lustra", K.razem({ lamana({ { -1.3, -1.7 }, { -0.62, -0.8 }, { -0.16, -1 }, { 0.3, 0.16 }, { 0.92, 0.74 }, { 1.12, 1.8 } }, 0.34, 0.3, ZIEL_J, true), 0, 0, 0.16 },
		{ lamana({ { -0.16, -1 }, { 0.5, -1.5 }, { 0.62, -2.1 } }, 0.24, 0.3, ZIEL, true), 0, 0, 0.16 }, { lamana({ { 0.3, 0.16 }, { -0.5, 0.8 }, { -0.7, 1.6 } }, 0.24, 0.3, ZIEL, true), 0, 0, 0.16 }))

	-- odłamki lustra
	local ODL_D = K.przedmiot("odlamek_lustra", K.romb(1.8, 1.02, 0.24, SZKLO_J, SZKLO, 0.38))
	local ODL_M = K.przedmiot("odlamek_lustra_maly", K.razem({ K.zab(0.8, 0.7, 0.22, SZKLO_J, SZKLO_C), 0, 0.02, 0 }, { K.zab(0.42, 0.7, 0.22, SZKLO_C, SZKLO), 0, 0.04, 0, 0, 0, 180 }))
	local PLOMYK_Z = K.przedmiot("zielony_plomyk", { { "elipsa", 0.62, 0.92, 0.5, 0, 0.36, 0, ZIEL, neon = true }, { "elipsa", 0.3, 0.7, 0.34, 0.06, 0.86, 0, ZIEL, 0, 0, -10, neon = true }, { "elipsa", 0.34, 0.44, 0.62, 0, 0.26, 0, RDZEN } })
	local ODL_O = K.przedmiot("odlamek_z_plomykiem", K.razem({ K.romb(1.5, 0.9, 0.24, SZKLO_J, SZKLO, 0.42) }, { { { "elipsa", 0.5, 0.86, 0.42, 0, 0.36, 0, ZIEL, neon = true }, { "elipsa", 0.26, 0.66, 0.3, 0.05, 0.86, 0, ZIEL_J, 0, 0, -10, neon = true } }, 0, 0.42, 0.1 }))
	local PLOMIEN_Z = K.przedmiot("zielony_plomien", plomien(K, 1.3, 2.4, 0.5, OGIEN_Z, true))
	local KROPLA = K.przedmiot("fioletowa_kropla", { { "elipsa", 0.4, 0.5, 0.4, 0, 0, 0, RDZEN }, { "elipsa", 0.22, 0.56, 0.22, 0, 0.28, 0, "#B070C8" } })
	-- kawałek ramy: łuk z zawijasem
	local KAWALEK_RAMY = K.przedmiot("kawalek_ramy", K.razem({ K.luk({ R = 1.5, szer = 0.42, gr = 0.46, n = 3, od = 45, do_ = 135, barwy = { RAMA, RAMA_J } }), 0, -1.3, 0 }, { { { "walec", 0.5, 0.66, 0.66, 0.1, 0.5, 0, RAMA, 0, 90, 0 }, { "walec", 0.6, 0.3, 0.3, 0.1, 0.5, 0, RAMA_J, 0, 90, 0 } } }))
	local OGNIK = K.przedmiot("zielony_przecinek", przecinek(K, 0.95, 0.62, ZIEL, ZIEL_J, RDZEN))

	-- zielona kula z fioletowym sercem
	local KULA_Z = K.przedmiot("zielona_kula", { { "kula", 2.3, 2.3, 2.3, 0, 0, 0, ZIEL, neon = true }, { "elipsa", 1.7, 1.7, 2.6, 0.24, 0, 0, ZIEL_J, neon = true }, { "elipsa", 1.6, 1.12, 3, 0.16, 0, 0, RDZEN } })
	local JEZYK_Z = K.przedmiot("zielony_jezyk", { { "elipsa", 1.45, 0.66, 0.66, 0, 0, 0, ZIEL_C, neon = true }, { "elipsa", 1.2, 0.34, 0.76, 0.06, 0, 0, ZIEL_J, neon = true } })

	-- rozbite lustro na ziemi: ciemny brzeg, kawałki szkła, w szczelinach zielone światło
	local slad = { { "walec", 0.2, 4.6, 4.6, 0, 0, 0, ZIEL, 0, 0, 90, neon = true } }
	for i = 1, 8 do
		local kat = i * 45
		table.insert(slad, { "blok", 1.62, 0.34, 0.62, math.cos(rad(kat)) * 2.1, 0.02, math.sin(rad(kat)) * 2.1, if i % 2 == 0 then RAMA else RAMA_C, 0, 90 - kat, 0 })
	end
	for i, q in { { 10, 1.1, 1.1 }, { 62, 1.05, 0.9 }, { 118, 1.1, 1.2 }, { 176, 1.05, 0.95 }, { 232, 1.1, 1.1 }, { 296, 1.05, 1.15 } } do
		table.insert(slad, { "blok", 1.12, 0.3, 0.86 * q[3], math.cos(rad(q[1])) * q[2], 0.03, math.sin(rad(q[1])) * q[2], if i % 3 == 0 then RAMA_C elseif i % 2 == 0 then SZKLO_J else SZKLO, 0, -q[1] + 8 * (i % 3), 0 })
	end
	local SLAD = K.przedmiot("rozbite_lustro", slad)

	Efekty.POCISKI.zielona_klatwa = K.pocisk(function(b)
		local kula, ogon, odl = K.bryly(b, KULA_Z), jezyki(K, b, JEZYK_Z, { 0.72, 0, -0.72 }, { 2.3, 3.2, 2.4 }, 4), {}
		for i = 1, 3 do
			odl[i] = K.bryly(b, ODL_M)
		end
		return function(c, wiek, u)
			local w = (0.62 + 0.4 * gladko(u / 0.6)) * math.min(1, wiek * 14)
			kula(c * CFrame.Angles(0, 0, 0.12 * math.sin(wiek * 22)), w * (1 + 0.06 * math.sin(wiek * 34)))
			ogon(c, wiek, w)
			for i, rys in odl do
				local a = wiek * 8 + i * 2.1
				rys(c * CFrame.new(-1.9 - 0.75 * i, math.sin(a) * 1.05, math.cos(a) * 0.8) * CFrame.Angles(a, a * 0.7, a), 0.95 * math.min(1, wiek * 6))
			end
		end
	end)

	-- lustro wyrasta z ziemi przed postacią (`blizej` = o ile ku widzowi, widać ją przez taflę), po `uderza` sekundach pęka
	local function lustro(fx, z: Vector3, blizej: number, w: number, uderza: number, krytyk: boolean?)
		local c = K.kuKamerze(z) * CFrame.new(0, 0, blizej)
		local STOI = 0.3
		ruch(fx, uderza + STOI, function(b)
			local r, t = K.bryly(b, RAMA_P), K.bryly(b, TAFLA)
			return function(wiek)
				local x = sprezyscie(wiek / math.max(uderza * 0.8, 0.1))
				local po_ = wiek - uderza
				local drga = if po_ > 0 then 0.09 * math.exp(po_ * -7) * math.sin(po_ * 60) else 0
				local cf = c * CFrame.new(0, (BY + 0.75) * w * (2 * math.min(x, 1.06) - 1), 0) * CFrame.Angles(0, 0, drga)
				r(cf, w * (1 - gladko((po_ - STOI + 0.1) / 0.1)))
				t(cf, if po_ > 0.09 then 0 else w)
			end
		end)
		po(fx, uderza, function()
			K.pokaz(fx, PEKNIECIE, { czas = 0.13, w = w, rosnie = 0.03, znika = 0.02, cf = c * CFrame.new(0, (BY + 0.75) * w, 0) })
		end)
		po(fx, uderza + STOI - 0.06, function()
			K.wachlarz(fx, KAWALEK_RAMY, { p = (c * CFrame.new(0, (BY + 0.75) * w, 0)).Position, ile = if krytyk then 2 else 4, od = 45, do_ = 405, R0 = 2.3 * w, R1 = 3.7 * w, czas = 0.5, w = w, blizej = 0, obrot = 60 })
		end)
	end
	local function skala(D): number
		return math.clamp((K.wzrostCelu(D) + 0.6) / 6.8, 0.78, 1.25)
	end

	Scenki.zaklete_lustro = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local function przed(): Vector3
				return K.punktA(A, "Pocisk", 0.75) + k.kier * 0.5 + V(0, 0.2, 0)
			end
			-- pusta rama lustra, w środku krążą cztery zielone płomyki i zlewają się w kulę
			K.pokaz(fx, RAMA_P, { czas = T + 0.12, w = 0.6, rosnie = 0, znika = 0, ruch = function(wiek)
				local koniec = gladko((wiek - T) / 0.12)
				return K.kuKamerze(przed()) * CFrame.new(0, 0, 0.5) * CFrame.Angles(0, 0, 0.05 * math.sin(wiek * 11)), sprezyscie(wiek / T / 0.4) * (1 + 0.25 * koniec), 1, function()
					return 1 - koniec
				end
			end })
			ruch(fx, T, function(b)
				local l, kula = {}, K.bryly(b, KULA_Z)
				for i = 1, 4 do
					l[i] = K.bryly(b, OGNIK)
				end
				return function(wiek, u)
					local c = K.kuKamerze(przed()) * CFrame.new(0, 0, 0.5)
					for i, rys in l do
						rys(c * CFrame.Angles(0, 0, wiek * -9 - i * 1.571), 0.9 * gladko((u - 0.1) / 0.25) * (1 - 0.8 * gladko((u - 0.5) / 0.45)))
					end
					kula(c * CFrame.Angles(0, if math.sign(k.kier:Dot(c.RightVector)) < 0 then math.pi else 0, 0), 0.6 * gladko((u - 0.45) / 0.5))
				end
			end)
		end,
		wypuszczenie = function(fx, k)
			local _, zn = K.ukladCiosu(k.od, k.kier)
			-- kula wylatuje przez taflę: szkło i zielony ogień pryskają do tyłu
			K.wachlarz(fx, { ODL_M, PLOMYK_Z }, { p = k.od, katy = if zn > 0 then { 58, 100, 142, 184, 226, 268, 310 } else { 122, 80, 38, -4, -46, -88, -130 }, R0 = 0.7, R1 = 2.6, czas = 0.4, w = 0.9, blizej = 0.3, obrot = 70 })
			local uderza = 0.26
			if k.unik then
				-- pudło: kula wpada w lustro, które stoi puste za wrogiem
				local za = V(k.punkt.X, k.ziemia.Y, k.punkt.Z) + k.kier * 5
				po(fx, math.max(0, k.czas * 1.08 - uderza), function()
					lustro(fx, za, 0, 0.72, uderza, true)
				end)
				po(fx, k.czas * 1.08, function()
					K.wachlarz(fx, { PLOMIEN_Z, ODL_D }, { p = za + V(0, 2.1, 0), ile = 8, R0 = 0.6, R1 = 2.5, czas = 0.45, w = 0.7, blizej = 0.4 })
				end)
				return
			end
			po(fx, math.max(0, k.czas - uderza), function()
				lustro(fx, k.D:cfZiemi().Position, K.cialo(k.D) * 0.8 + 0.9, skala(k.D), math.min(uderza, k.czas), k.krytyk)
			end)
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 0.95), k.punkt, k.ziemia
			local R = math.max(1.9 * s, K.cialo(k.D) + 0.6)
			K.blysk(fx, k.D, K.hex(ZIEL), 0.1)
			-- wieniec zielonego ognia i odłamków, środek pusty
			po(fx, 0.03, function()
				K.wachlarz(fx, { PLOMIEN_Z, ODL_D }, { p = p, ile = if k.krytyk then 6 else 10, R0 = 1.2 * s, R1 = 3.5 * s, czas = 0.46, w = 1.02 * s, blizej = 1.5, losowo = 0.1 })
			end)
			-- odłamki zostają w powietrzu i krążą wokół wroga, na co drugim płonie zielony płomyk
			po(fx, if k.krytyk then 0.42 else 0.3, function()
				K.krag(fx, z, { ODL_O, ODL_D }, { ile = if k.krytyk then 5 else 7, R = R, czas = 0.95, w = 0.92 * s, wys = 0.42 * K.wzrostCelu(k.D), doWidza = true, rosnie = 0.14, znika = 0.24, przed = 0.8, ruch = function(wiek, i, u)
					return 1 + 0.1 * math.sin(wiek * 5 + i), 0.5 * math.sin(wiek * 6 + i * 1.9) - 1.2 * u * u, CFrame.Angles(0, 0.7 * math.sin(wiek * 4 + i), 0.5 * math.sin(i * 2.3) + 0.3 * math.sin(wiek * 5 + i)), 1
				end })
			end)
			po(fx, if k.krytyk then 0.52 else 0.44, function()
				K.rozrzut(fx, { ODL_M, KROPLA, PLOMYK_Z, KAWALEK_RAMY, ODL_M, KROPLA }, { p = p, ile = if k.krytyk then 3 else 6, sila = 10, gora = 13, czas = 0.95, podloga = z.Y, w = 0.95 * s })
			end)
			po(fx, 0.66, function()
				K.pokaz(fx, SLAD, { czas = 1.25, w = 0.88 * math.max(s, R / 2.3), rosnie = 0.18, znika = 0.28, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.07, 0), 1 + 0.02 * math.sin(wiek * 14)
				end })
			end)
		end,
	}

	-- stan: trucizna = odłamek lustra z zielonym ogniem, z ostrza kapią fioletowe krople
	local KLIN = K.przedmiot("zatruty_odlamek", K.razem({ K.romb(2.9, 1.5, 0.44, SZKLO, SZKLO_C, 0.34), 0, 1.9, 0 }, { K.romb(2.1, 0.94, 0.56, SZKLO_J, SZKLO, 0.34), -0.05, 1.96, 0 }))
	local OGIEN_K = K.przedmiot("ogien_na_odlamku", plomien(K, 0.95, 1.6, 0.56, OGIEN_Z, true))
	Efekty.WYGLADY.zatruty_odlamek = K.naGlowieAlboPiersi(KLIN, {
		puls = 0.55, w = 0.74, gora = 0.95, tyl = 0.1, kiwa = 0.08, pochyl = 8, szczyt = 4.1, odpryski = { KROPLA, ODL_M }, ile = 4,
		dodatki = function(b, q)
			local ogien, krople = K.bryly(b, OGIEN_K), { K.bryly(b, KROPLA), K.bryly(b, KROPLA) }
			return function(baza, wiek, puls, _, g)
				ogien(baza * CFrame.new(0.02 * g, 2.62 * g, 0) * CFrame.Angles(0, 0, 0.1 * math.sin(wiek * 8)), g * (1 + 0.1 * math.sin(wiek * 21) + 0.4 * puls), 1 + 0.12 * math.sin(wiek * 16))
				for i, rys in krople do
					local t = (wiek * (0.7 + 0.5 * puls) + i * 0.5) % 1
					local spada = math.max(0, t - 0.4) / 0.6
					rys(baza * CFrame.new((i - 1.5) * 0.2 * g, -0.06 * g - 1.5 * spada * spada * q, 0.3 * g), g * 1.1 * math.min(1, t / 0.3) * (1 - spada ^ 3))
				end
			end
		end,
	}, { w = 0.62, x = 0 })

	-- stan: podpalenie od klątwy = trzy zielone przecinki krążą wokół postaci
	Efekty.WYGLADY.zielone_ogniki = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.5)
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		local l = { K.bryly(b, PLOMIEN_Z), K.bryly(b, PLOMIEN_Z), K.bryly(b, PLOMIEN_Z) }
		local R, h = K.cialo(aktor) + 0.5, K.wzrostCelu(aktor)
		local q = math.clamp(h / 4.4, 0.9, 1.5)
		function o:rysuj(cf)
			local c = K.kuKamerze(cf.Position)
			local puls = self.pulsy / 0.5
			for i, rys in l do
				local a = self.wiek * 2.6 + i * 2.094
				rys(c * CFrame.new(math.cos(a) * R, h * 0.36 + 0.3 * math.sin(self.wiek * 4 + i * 2), math.sin(a) * R) * CFrame.Angles(0, 0, 0.35 * math.sin(a)), 0.62 * q * sprezyscie((self.wiek - 0.08 * i) / 0.24) * (1 + 0.14 * math.sin(self.wiek * 19 + i) + 0.5 * puls))
			end
		end
		function o:buch(cf)
			K.rozrzut(fx, { PLOMYK_Z }, { p = cf.Position + V(0, h * 0.4, 0), ile = 4, sila = 7, gora = 9, czas = 0.6, podloga = cf.Position.Y, w = 0.8 * q })
		end
		return o
	end
end

------------------------------------------------------------------ CHAIN LIGHTNING
local function lancuch(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local ZOL, ZOL_J, BIEL, FIOL, FIOL_J, FIOL_C = "#FFDC1E", "#FFF38A", "#FFFFFF", "#A670FF", "#C79CFF", "#7B45E6"
	local MIEDZ, MIEDZ_J, MIEDZ_C = "#E87B3A", "#FFA263", "#A9481F"

	-- wielki piorun: trzy grube odcinki, każdy zaczyna się z boku poprzedniego; czubek w zerze, przyszedł z lewej góry
	local function warstwa(dw: number, barwa: string, x: number, y: number, z: number)
		return { K.razem({ lamana({ { -4, 6.3, 1.6 + dw }, { -2.35, 4.1, 1.6 + dw } }, 1, 0.4, barwa, true) }, { lamana({ { -3.2, 4.05, 1.35 + dw }, { -1.45, 1.95, 1.35 + dw } }, 1, 0.4, barwa, true) },
			{ K.zab(3.1 + dw * 0.6, 1.25 + dw, 0.4, barwa, barwa, true), -2.15, 2.1, 0, 0, 0, -135.6 }), x, y, z }
	end
	local piorun = K.razem(warstwa(0.42, FIOL_C, -0.14, -0.2, -0.24), warstwa(0, ZOL, 0, 0, 0), warstwa(-0.78, BIEL, 0.03, 0.06, 0.22))
	local PIORUN = K.przedmiot("wielki_piorun", piorun)
	local PIORUN_L = K.przedmiot("wielki_piorun_z_prawej", K.lustro(piorun))

	-- elektryczna kula: fioletowy spód, żółty i biały bok
	local KULA = K.przedmiot("elektryczna_kula", { { "kula", 1.7, 1.7, 1.7, 0, 0, 0, FIOL_C, neon = true }, { "elipsa", 1.6, 1.58, 2.1, -0.08, 0.1, 0, ZOL, neon = true }, { "elipsa", 1.12, 1.06, 2.3, -0.14, 0.2, 0, BIEL, neon = true } })
	-- zygzak: gruby u nasady, ostry na końcu; nasada w zerze, leci w +X
	local function zygzak(dl: number, w: number, gl: number)
		return lamana({ { 0, 0, w }, { dl * 0.38, w * 0.55, w * 0.9 }, { dl * 0.46, w * -0.75, w * 0.8 }, { dl, w * 0.35, w * 0.12 } }, w, gl, ZOL, true)
	end
	local ZYGZAK = K.przedmiot("zygzak", zygzak(2.2, 0.4, 0.34))
	local ZYG_M = K.przedmiot("kawalek_zygzaka", K.razem({ lamana({ { -0.2, 0.75, 0.4 }, { 0.16, 0.1, 0.42 } }, 0.4, 0.3, ZOL, true) }, { lamana({ { -0.2, -0.02, 0.4 }, { 0.24, -0.8, 0.26 } }, 0.4, 0.3, ZOL_J, true) }))
	local KOLKO = K.przedmiot("miedziane_kolko", K.luk({ R = 0.52, szer = 0.32, gr = 0.34, n = 6, barwy = { MIEDZ, MIEDZ_J } }))
	local ZAROWKA = K.przedmiot("zarowka", { { "kula", 1.02, 1.02, 1.02, 0, 0.4, 0, "#FFE58A", neon = true }, { "walec", 0.36, 0.5, 0.5, 0, -0.22, 0, "#D8D4E4", 0, 0, 90 }, { "walec", 0.2, 0.36, 0.36, 0, -0.46, 0, "#6E6690", 0, 0, 90 }, { "blok", 0.12, 0.4, 1.06, 0, 0.32, 0, "#FF9A2E", 0, 0, 0, neon = true } })
	local ISKRA_F = K.przedmiot("fioletowa_iskra", { { "kula", 0.4, 0.4, 0.4, 0, 0, 0, FIOL_C, neon = true }, { "elipsa", 0.22, 0.22, 0.46, 0, 0, 0, "#FFB8F2", neon = true } })

	-- cewka: miedziana wieża ze złotą kulą
	local cewka = { { "walec", 0.5, 2, 2, 0, 0.25, 0, "#7A3350", 0, 0, 90 }, { "walec", 2, 0.98, 0.98, 0, 1.3, 0, "#5A2A4C", 0, 0, 90 }, { "kula", 1.42, 1.42, 1.42, 0, 2.9, 0, "#FFC928", neon = true }, { "elipsa", 0.7, 0.6, 1.46, -0.16, 3.1, 0, ZOL_J, neon = true } }
	for i = 1, 4 do
		table.insert(cewka, { "walec", 0.32, 1.6, 1.6, 0, 0.3 + i * 0.44, 0, if i % 2 == 0 then MIEDZ_J else MIEDZ, 0, 0, 90 })
	end
	local CEWKA = K.przedmiot("cewka", cewka)

	-- niski wieniec na ziemi, z niego sześć zygzaków na zewnątrz (unoszą się, żeby było je widać z boku)
	local wieniec = { { K.luk({ R = 1.95, szer = 0.46, gr = 0.4, n = 10, barwy = { ZOL, "#FFB91F" }, neon = true }), 0, 0.2, 0, -90 } }
	for _, a in { 6, 58, 122, 174, 218, 322 } do
		table.insert(wieniec, { zygzak(2.5, 0.52, 0.34), math.cos(rad(a)) * 2, 0.3, math.sin(rad(a)) * -2, 0, a, 24 })
	end
	local WIENIEC = K.przedmiot("wieniec_zygzakow", K.razem(table.unpack(wieniec)))

	-- ślad: rozgałęzione zygzaki na ziemi, żółte na fioletowym
	local GALEZIE = { { { 0, 0, 0.66 }, { 1.3, 0.55, 0.5 }, { 1.7, 0, 0.42 }, { 3.5, 0.6, 0.1 } }, { { 0, 0, 0.6 }, { 0.6, 1.3, 0.5 }, { 1.3, 1.2, 0.4 }, { 2.1, 2.6, 0.1 } }, { { 0, 0, 0.6 }, { -0.9, 0.9, 0.5 }, { -0.6, 1.5, 0.4 }, { -1.9, 2.4, 0.1 } },
		{ { 0, 0, 0.66 }, { -1.2, -0.3, 0.5 }, { -1.7, 0.2, 0.4 }, { -3.4, -0.4, 0.1 } }, { { 0, 0, 0.6 }, { -0.6, -1.2, 0.5 }, { -1.2, -1.1, 0.4 }, { -1.9, -2.5, 0.1 } }, { { 0, 0, 0.6 }, { 0.9, -1, 0.5 }, { 0.7, -1.5, 0.4 }, { 2.3, -2.3, 0.1 } } }
	local slad = {}
	for _, g in GALEZIE do
		local szer = {}
		for i, q in g do
			szer[i] = { q[1] * 1.03, q[2] * 1.03, q[3] + 0.42 }
		end
		table.insert(slad, { lamana(szer, 1, 0.1, FIOL_C, true), 0, 0, 0 })
		table.insert(slad, { lamana(g, 1, 0.16, ZOL, true), 0, 0, 0.02 })
	end
	local SLAD = K.przedmiot("slad_po_piorunie", K.razem({ K.razem(table.unpack(slad)), 0, 0, 0, -90 }))

	-- żywy piorun między dwoma punktami: co chwilę układa się inaczej. n = ile odcinków, szer = grubość, rdzen = biały środek
	local function zywy(b, n: number, szer: number, rdzen: boolean?)
		local zol, bial, los = {}, {}, K.r(0, 50)
		for i = 1, n do
			zol[i] = b("blok", K.hex(ZOL), NEON)
			if rdzen then
				bial[i] = b("blok", K.hex(BIEL), NEON)
			end
		end
		return function(a: Vector3, c: Vector3, wiek: number, w: number)
			local uklad, d = K.kuKamerze(a), c - a
			local dx, dy, dz = math.clamp(d:Dot(uklad.RightVector), -60, 60), math.clamp(d.Y, -60, 60), math.clamp(d:Dot(uklad.LookVector), -60, 60)
			local poziom = math.sqrt(dx * dx + dz * dz)
			local dl = math.max(math.sqrt(poziom * poziom + dy * dy), 0.05)
			local baza = uklad * CFrame.Angles(0, math.atan2(dz, dx), 0)
			local skok = math.floor(wiek / 0.07)
			local ax, ay = 0, 0
			for i = 1, n do
				local bx, by = poziom, dy
				if i < n then
					local znak = if (i + skok) % 2 == 0 then 1 else -1
					local wych = znak * szer * (1.35 + 0.5 * math.sin(skok * 12.9 + i * 78.2 + los)) * math.min(1, dl / 2)
					local t = (i + 0.3 * znak) / n
					bx, by = poziom * t - dy / dl * wych, dy * t + poziom / dl * wych
				end
				local sx, sy = bx - ax, by - ay
				local cf = baza * CFrame.new((ax + bx) / 2, (ay + by) / 2, 0) * CFrame.Angles(0, 0, math.atan2(sy, sx))
				local gr = szer * w * (if i == 1 or i == n then 0.72 else 1)
				local odc = if w > 0.03 then math.sqrt(sx * sx + sy * sy) + gr * 0.6 else 0
				K.ust(zol[i], if odc > 0 then V(odc, gr, gr * 0.7) else Vector3.zero, cf)
				if rdzen then
					K.ust(bial[i], if odc > 0 then V(odc, gr * 0.42, gr * 0.9) else Vector3.zero, cf)
				end
				ax, ay = bx, by
			end
		end
	end

	Efekty.POCISKI.kula_z_zygzakami = K.pocisk(function(b)
		local kula, l = K.bryly(b, KULA), {}
		for i = 1, 3 do
			l[i] = K.bryly(b, ZYGZAK)
		end
		return function(c, wiek, u)
			local w = (0.72 + 0.4 * gladko(u / 0.5)) * math.min(1, wiek * 14)
			kula(c, w * (1 + 0.08 * math.sin(wiek * 46)))
			local skok = math.floor(wiek / 0.06)
			for i, rys in l do
				local y = (2 - i) * 0.95
				rys(c * CFrame.new((if i == 2 then -0.95 else -0.45) * w, y * w, 0) * CFrame.Angles(0, 0, math.pi - y * 0.12 + 0.1 * math.sin(skok * 9.1 + i * 4)) * CFrame.Angles(if (skok + i) % 2 == 0 then math.pi else 0, 0, 0), w * (if i == 2 then 1.25 else 0.9))
			end
		end
	end)

	Scenki.lancuch_piorunow = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local z = A:cfZiemi().Position
			local cewka = z - k.kier * 2 - K.przodKamery(z) * 1.6
			local function koniec(): Vector3
				return K.punktA(A, "Pocisk", 0.75) + k.kier * 0.4
			end
			-- obok kota wyrasta miedziana cewka i karmi kulę na końcu różdżki
			ruch(fx, T + 0.06, function(b)
				local wieza, kula, p1, p2 = K.bryly(b, CEWKA), K.bryly(b, KULA), zywy(b, 4, 0.34, true), zywy(b, 4, 0.26)
				return function(wiek)
					local u = math.min(1, wiek / T)
					local g = 1.02 * sprezyscie(u / 0.32) * (1 - gladko((wiek - T) / 0.06))
					wieza(K.kuKamerze(cewka) * CFrame.Angles(0, 0, 0.03 * math.sin(wiek * 40)), g, 1 + 0.06 * math.sin(wiek * 30))
					local a, c = cewka + V(0, 2.9 * g, 0), koniec()
					local prad = if u > 0.3 and wiek < T then 1 else 0
					p1(a, c, wiek, prad)
					p2(a + V(0, 0.4, 0), c, wiek + 3.1, prad * (if math.floor(wiek / 0.09) % 2 == 0 then 1 else 0))
					kula(K.kuKamerze(c), 0.78 * gladko((u - 0.32) / 0.6) * (if wiek > T then 0 else 1) * (1 + 0.08 * math.sin(wiek * 40)))
				end
			end)
		end,
		wypuszczenie = function(fx, k)
			local z = k.A:cfZiemi().Position
			-- cewka rozpada się na kółka
			K.rozrzut(fx, { KOLKO, KOLKO, ZAROWKA }, { p = z - k.kier * 2 - K.przodKamery(z) * 1.6 + V(0, 1.7, 0), ile = 4, sila = 6, gora = 11, czas = 0.8, podloga = z.Y, w = 0.95 })
			if k.unik then
				local za = V(k.punkt.X, k.ziemia.Y, k.punkt.Z) + k.kier * 5
				po(fx, k.czas * 1.08, function()
					K.pokaz(fx, WIENIEC, { czas = 0.5, w = 0.7, rosnie = 0, znika = 0.1, ruch = function(wiek)
						return K.kuKamerze(za) * CFrame.new(0, 0.05, 0), 0.4 + 0.6 * wybicie(wiek / 0.2), 1, function(i)
							return if i <= 10 or (math.floor(wiek / 0.06) + i // 3) % 3 ~= 0 then 1 else 0.3
						end
					end })
					K.rozrzut(fx, { ZYG_M, ISKRA_F }, { p = za + V(0, 0.8, 0), ile = 6, sila = 9, gora = 12, czas = 0.8, podloga = za.Y, w = 0.9 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 0.95), k.punkt, k.ziemia
			local _, zn = K.ukladCiosu(p, k.kier)
			local h = K.wzrostCelu(k.D)
			K.blysk(fx, k.D, K.hex(ZOL_J), 0.1)
			-- wielki piorun z góry: dwa błyski i gaśnie
			K.pokaz(fx, if zn > 0 then PIORUN else PIORUN_L, { czas = 0.32, w = 0.84 * s, rosnie = 0, znika = 0, ruch = function(wiek)
				local g = if wiek < 0.09 then 1.12 elseif wiek < 0.13 then 0 elseif wiek < 0.24 then 1 else 1 - gladko((wiek - 0.24) / 0.08)
				return K.kuKamerze(p) * CFrame.new(0, -0.3 * s, K.cialo(k.D) * 0.8 + 0.5), g
			end })
			-- wieniec na ziemi
			po(fx, 0.05, function()
				K.pokaz(fx, WIENIEC, { czas = if k.krytyk then 0.32 else 0.5, w = math.max(s, K.cialo(k.D) / 2.1), rosnie = 0, znika = 0.1, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.05, 0), 0.45 + 0.6 * wybicie(wiek / 0.24), 1, function(i)
						return if i <= 10 or (math.floor(wiek / 0.06) + i // 3) % 3 ~= 0 then 1 else 0.3
					end
				end })
			end)
			-- łańcuch: piorun skacze od kuli do kuli, na końcu cały trójkąt drga i gaśnie
			po(fx, if k.krytyk then 0.36 else 0.08, function()
				local R = math.clamp(K.cialo(k.D) + 0.9, 2.3 * s, 3.6) -- s sięga 1,5
				local sr = K.kuKamerze(z + V(0, math.min(h * 0.5, 2.9) + 0.2, 0)) * CFrame.new(0, 0, K.cialo(k.D) + 0.5)
				local KONIEC = 1.02
				ruch(fx, KONIEC, function(b)
					local kule, l = {}, {}
					for i = 1, 3 do
						kule[i] = K.bryly(b, KULA)
						l[i] = zywy(b, 5, 0.38, not k.krytyk)
					end
					return function(wiek)
						local pkt = {}
						for i = 1, 3 do
							local kat = rad(90 + (i - 1) * 120 * -zn) + 0.35 * math.sin(wiek * 1.6)
							local x = wybicie((wiek - 0.09 * (i - 1)) / 0.14)
							pkt[i] = (sr * CFrame.new(math.cos(kat) * R * x, math.sin(kat) * R * x, 0)).Position
						end
						local gasnie = 1 - gladko((wiek - KONIEC + 0.16) / 0.16)
						for i, rys in kule do
							rys(K.kuKamerze(pkt[i]), 0.72 * s * sprezyscie((wiek - 0.09 * (i - 1)) / 0.14) * (1 + 0.1 * math.sin(wiek * 38 + i * 2)) * gasnie)
							local x = gladko((wiek - 0.09 * i) / 0.08)
							l[i](pkt[i], pkt[i] + (pkt[i % 3 + 1] - pkt[i]) * x, wiek + i * 0.31, (if x > 0.02 then 1 else 0) * gasnie * s * (1 + 0.25 * math.sin(wiek * 31 + i * 2.4)))
						end
					end
				end)
				po(fx, KONIEC - 0.1, function()
					K.wachlarz(fx, { ISKRA_F, ZYG_M }, { p = sr.Position, ile = 6, od = 30, do_ = 390, R0 = R * 0.9, R1 = R * 1.5, czas = 0.35, w = 0.9 * s, blizej = 0, obrot = 60 })
				end)
			end)
			po(fx, 0.16, function()
				K.rozrzut(fx, { ZYG_M, ISKRA_F, ZAROWKA, ZYG_M, ISKRA_F, KOLKO }, { p = p, ile = if k.krytyk then 4 else 8, sila = 12, gora = 13, czas = 0.8, podloga = z.Y, w = 0.95 * s })
			end)
			po(fx, 0.56, function()
				K.pokaz(fx, SLAD, { czas = 1.3, w = 0.84 * math.max(s, K.cialo(k.D) / 2), rosnie = 0.1, znika = 0.3, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.07, 0), 1, 1, function(i)
						-- żółte żyły migoczą, fioletowy brzeg zostaje
						return if (i - 1) % 6 < 3 then 1 else 0.86 + 0.24 * math.sin(wiek * 27 + i)
					end
				end })
			end)
		end,
	}

	-- stan: ogłuszenie = włosy stają dęba: puszysta fioletowa czupryna, wokół niej skaczą małe zygzaki
	local KEDZIORY = { { 0, 1.1, 0, 1.9 }, { -0.86, 0.72, 0.2, 1.06 }, { 0.86, 0.76, 0.16, 1.1 }, { -0.62, 1.62, 0.12, 1.14 }, { 0.66, 1.66, 0.1, 1.06 }, { 0.02, 2.02, 0, 1.12 }, { -1.14, 1.24, -0.1, 0.9 }, { 1.16, 1.28, -0.1, 0.92 }, { -0.3, 1.16, 0.66, 1.02 }, { 0.44, 1.02, 0.66, 0.9 }, { 0.1, 1.68, 0.56, 0.86 } }
	local czupryna = {}
	for i, q in KEDZIORY do
		czupryna[i] = { "kula", q[4], q[4], q[4], q[1], q[2], q[3], if i == 1 then FIOL_C elseif i % 3 == 0 then FIOL_J else FIOL }
	end
	-- niski nosi ją na głowie, olbrzym na piersi (głowę ma za paskami życia): tam środek czupryny jest w zerze
	local CZUPRYNA = K.przedmiot("czupryna", czupryna)
	local CZUPRYNA_P = K.przedmiot("czupryna_na_piersi", K.razem({ czupryna, 0, -1.25, 0 }))
	local o = {
		puls = 0.55, w = 0.82, gora = 0.5, tyl = 0.32, kiwa = 0.05, szczyt = 2.7, odpryski = { ZYG_M, ISKRA_F }, ile = 5,
		ruch = function(wiek, puls)
			return nil, 1 + 0.03 * math.sin(wiek * 34), 1 + 0.12 * puls * math.sin(wiek * 40), function(i)
				return 1 + 0.07 * math.sin(wiek * 23 + i * 2.6)
			end
		end,
		dodatki = function(b, q)
			local l, sr = { K.bryly(b, ZYG_M), K.bryly(b, ZYG_M), K.bryly(b, ZYG_M) }, if q > 1.27 then 0 else 1.2
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local skok = math.floor(wiek / 0.16 + i * 0.33)
					local kat = rad(-10 + (skok * 77 + i * 118) % 200)
					local t = (wiek / 0.16 + i * 0.33) % 1
					rys(baza * CFrame.new(math.cos(kat) * 1.95 * g, (sr + math.sin(kat) * 1.75) * g, 0.3 * g) * CFrame.Angles(0, 0, kat - math.pi / 2), g * 0.6 * (1 + 0.5 * puls) * math.min(1, (1 - t) * 3))
				end
			end
		end,
	}
	local naGlowie, naPiersi = K.stan(CZUPRYNA, o), K.naGlowieAlboPiersi(CZUPRYNA_P, o, { w = 0.6, x = 0, zawsze = true })
	Efekty.WYGLADY.naelektryzowana_czupryna = function(fx, aktor)
		return (if K.wzrostCelu(aktor) > 5.6 then naPiersi else naGlowie)(fx, aktor)
	end
end

------------------------------------------------------------------ BLACK HOLE
local function czarnaDziura(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local CIEN, CIEN_J, CIEN_JJ = "#1D1138", "#38245F", "#573C92"
	local POM, POM_J, MAG, LILA = "#FF8F22", "#FFC65A", "#E23BA8", "#C6A8FF"

	-- kula dziury (promień 1) i szeroki pierścień wokół niej: w środku pomarańcz, na zewnątrz magenta
	local KULA = K.przedmiot("czarna_kula", { { "kula", 2, 2, 2, 0, 0, 0, CIEN }, { "elipsa", 1.5, 1.4, 2.12, -0.12, 0.16, 0, CIEN_J }, { "elipsa", 0.66, 0.52, 2.2, -0.34, 0.42, 0, CIEN_JJ } })
	local function pierscien(R: number, szer: number, n: number, gr: number)
		return K.razem({ K.luk({ R = R, szer = szer, gr = gr, n = n, barwy = { POM, "#FFA436" }, neon = true }) }, { K.luk({ R = R + szer * 0.95, szer = szer * 1.05, gr = gr * 1.3, n = n, barwy = { MAG, "#C72F9C" }, neon = true }), 0, 0, -0.02 })
	end
	-- układ pierścienia: leży prawie płasko i jest przechylony w bok jak u planety
	local function planeta(obrot: number, przechyl: number): CFrame
		return CFrame.Angles(0, 0, rad(przechyl)) * CFrame.Angles(rad(-72), 0, 0) * CFrame.Angles(0, 0, obrot)
	end
	local PIERSCIEN = K.przedmiot("pierscien_dziury", pierscien(1.42, 0.32, 14, 0.16))
	local CIENKI = K.razem({ K.razem({ K.luk({ R = 1.5, szer = 0.3, gr = 0.18, n = 12, barwy = { POM }, neon = true }), 0, 0, 0, -72 }), 0, 0, 0, 0, 0, 20 })
	local MALA = K.przedmiot("mala_dziura", K.razem({ { { "kula", 2, 2, 2, 0, 0, 0, CIEN }, { "elipsa", 0.8, 0.66, 2.16, -0.24, 0.36, 0, CIEN_JJ } } }, { CIENKI }))

	-- wir: trzy świecące ramiona, środek pusty
	local function ramiona(n: number, R0: number, R1: number, zwoje: number, w0: number, w1: number, gr: number)
		local l = {}
		for j = 1, 3 do
			local lista, krok = K.spirala(n, R0, R1, zwoje, j * 120)
			for _, q in lista do
				local w = w0 + (w1 - w0) * q[4]
				table.insert(l, { "blok", krok * 1.24, w, gr, q[1], q[2], 0, MAG, 0, 0, q[3], neon = true })
				table.insert(l, { "blok", krok * 1.2, w * 0.52, gr * 1.5, q[1], q[2], 0, if q[4] < 0.4 then POM_J else POM, 0, 0, q[3], neon = true })
			end
		end
		return l
	end
	local WIR = K.przedmiot("wir", ramiona(6, 1, 2.2, 0.55, 0.62, 0.2, 0.22))
	local DZIURA_Z = K.przedmiot("dziura_w_ziemi", K.razem({ { { "walec", 0.12, 4.3, 4.3, 0, 0, 0, "#120826", 0, 0, 90 }, { "walec", 0.1, 4.9, 4.9, 0, 0, 0, CIEN_J, 0, 0, 90 } } }, { ramiona(4, 2.2, 3.2, 0.4, 0.5, 0.16, 0.12), 0, 0.04, 0, -90 }))

	-- rzeczy, które dziura wciąga
	local KAMIEN = K.przedmiot("kamien", { { "blok", 0.86, 0.66, 0.7, 0, 0, 0, "#5B5474", 14, 24, 18 }, { "blok", 0.6, 0.7, 0.62, 0.12, 0.1, 0.04, "#776F94", -18, 50, -24 } })
	local DESKA = K.przedmiot("deska", { { "blok", 0.6, 2, 0.24, 0, 0, 0, "#B4713C" }, { "blok", 0.12, 2.02, 0.28, -0.1, 0, 0, "#8A5028" }, { "blok", 0.62, 0.2, 0.28, 0, 0.72, 0, "#D08E54" } })
	local BUT = K.przedmiot("stary_but", { { "blok", 0.62, 0.92, 0.6, -0.16, 0.24, 0, "#9A6638" }, { "elipsa", 1.16, 0.56, 0.62, 0.16, -0.24, 0, "#9A6638" }, { "blok", 1.12, 0.18, 0.64, 0.1, -0.5, 0, "#4C2E20" }, { "blok", 0.7, 0.2, 0.68, -0.16, 0.66, 0, "#C48A52" } })
	local WIADRO = K.przedmiot("wiadro", { { "walec", 0.96, 0.98, 0.98, 0, 0, 0, "#8E9AC0", 0, 0, 90 }, { "walec", 0.18, 1.16, 1.16, 0, 0.46, 0, "#C3CCE6", 0, 0, 90 }, { "walec", 0.14, 0.9, 0.9, 0, 0.52, 0, "#2A2140", 0, 0, 90 }, { "walec", 0.16, 1.04, 1.04, 0, -0.16, 0, "#C3CCE6", 0, 0, 90 } })
	local KEPA = K.przedmiot("kepa_trawy", { { "elipsa", 0.26, 1.3, 0.24, 0, 0.5, 0, "#6CC63C" }, { "elipsa", 0.26, 1.16, 0.24, -0.3, 0.42, 0.04, "#4FA832", 0, 0, 24 }, { "elipsa", 0.26, 1.16, 0.24, 0.3, 0.42, 0.04, "#8BDB4E", 0, 0, -24 }, { "elipsa", 0.8, 0.44, 0.56, 0, -0.06, 0, "#8A5A38" } })
	local SMUGA = K.przedmiot("liliowa_smuga", { { "elipsa", 0.5, 2.2, 0.16, 0, 0.7, 0, LILA, 0, 0, 0, prz = 0.3, neon = true } })
	local RZECZY = { KAMIEN, DESKA, KEPA, WIADRO, BUT, KAMIEN }

	-- wybuch i drobiazgi
	local BRYLA = K.przedmiot("bryla_pierscienia", { { "blok", 1.2, 0.62, 0.66, 0, 0.3, 0, MAG, 0, 0, 0, neon = true }, { "blok", 1, 0.62, 0.76, 0, -0.18, 0, POM, 0, 0, 0, neon = true }, { "blok", 0.62, 0.3, 0.84, -0.06, -0.36, 0, POM_J, 0, 0, 8, neon = true } })
	local KLIN_F = K.przedmiot("ciemny_klin", K.zab(1.7, 0.66, 0.5, CIEN_JJ, CIEN_J))
	local function kulka(nazwa: string, d: number, a: string, b: string)
		return K.przedmiot(nazwa, { { "kula", d, d, d, 0, 0, 0, a }, { "elipsa", d * 0.62, d * 0.5, d * 1.12, d * -0.12, d * 0.18, 0, b } })
	end
	local PL_Z, PL_N, PL_O = kulka("zielona_planeta", 0.95, "#2FB56A", "#7CF08E"), kulka("niebieska_planeta", 0.76, "#4C7DF0", "#9CC8FF"), kulka("zolta_planeta", 0.62, "#F2B61E", "#FFE98A")
	local PEKNIETY = K.przedmiot("pekniety_kamien", { { "blok", 0.8, 0.74, 0.76, 0, 0, 0, "#453B5C", 10, 20, 12 }, { "blok", 0.16, 0.78, 0.86, 0.04, 0, 0, POM, 0, 0, 24, neon = true }, { "blok", 0.14, 0.5, 0.86, 0.18, 0.1, 0, POM, 0, 0, -48, neon = true } })
	local LUK = K.przedmiot("kawalek_pierscienia", K.razem({ K.luk({ R = 1.3, szer = 0.34, gr = 0.34, n = 3, od = 55, do_ = 125, barwy = { POM, POM_J }, neon = true }), 0, -1.35, 0 }, { K.luk({ R = 1.62, szer = 0.34, gr = 0.36, n = 3, od = 55, do_ = 125, barwy = { MAG }, neon = true }), 0, -1.35, -0.01 }))

	-- rzeczy lecą prosto w dziurę, rozciągają się i zostawiają liliowe smugi; srodek() = gdzie jest dziura
	local function wciaga(fx, srodek: () -> Vector3, o)
		ruch(fx, o.czas, function(b)
			local l = {}
			for i = 1, o.ile do
				l[i] = { rys = K.bryly(b, RZECZY[(i - 1) % #RZECZY + 1]), smuga = K.bryly(b, SMUGA), kat = rad((o.od or 0) + (i - 1) * (o.luk or 360) / o.ile), t = (i * 0.37) % 1 * 0.3 }
			end
			return function(_, u)
				local c = K.kuKamerze(srodek()) * CFrame.new(0, 0, o.blizej or 0)
				for _, q in l do
					local x = math.clamp((u - q.t) / (1 - q.t) * 1.06, 0, 1)
					local kat = q.kat + 0.7 * x * x
					local R = o.R * (1 - 0.94 * x ^ 1.8)
					local g = o.w * math.min(1, x * 9) * (1 - 0.75 * x ^ 3) * (if x >= 1 then 0 else 1)
					local cf = c * CFrame.new(math.cos(kat) * R, math.sin(kat) * R, 0) * CFrame.Angles(0, 0, kat - math.pi / 2)
					q.rys(cf, g, 1 + 0.9 * x * x)
					q.smuga(cf, g * (0.5 + 0.6 * x), 1 + 0.8 * x)
				end
			end
		end)
	end

	Efekty.POCISKI.dziura_z_pierscieniem = K.pocisk(function(b)
		local kula, l, smugi = K.bryly(b, MALA), {}, { K.bryly(b, SMUGA), K.bryly(b, SMUGA), K.bryly(b, SMUGA) }
		for i = 1, 3 do
			l[i] = K.bryly(b, KAMIEN)
		end
		return function(c, wiek, u)
			local w = (0.6 + 0.36 * gladko(u / 0.6)) * math.min(1, wiek * 12)
			kula(c * CFrame.Angles(0, 0, 0.16 * math.sin(wiek * 11)), w)
			for i, rys in smugi do
				local y = (2 - i) * 0.56
				rys(c * CFrame.new(-0.9 * w, y * w, -0.1) * CFrame.Angles(0, 0, math.pi / 2 + y * 0.2), w * 1.1, (if i == 2 then 1.7 else 1.2) + 0.2 * math.sin(wiek * 30 + i))
			end
			for i, rys in l do
				local a = wiek * 7 + i * 2.1
				rys(c * CFrame.new(-1.7 - 0.85 * i, math.sin(a) * 0.8, math.cos(a) * 0.7) * CFrame.Angles(a, a * 0.6, a), 0.7 * math.min(1, wiek * 5))
			end
		end
	end)

	Scenki.wielka_dziura = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.35, k.czas)
			local function koniec(): Vector3
				return K.punktA(A, "Pocisk", 0.75) + k.kier * 0.5 + V(0, 0.2, 0)
			end
			wciaga(fx, koniec, { ile = 6, R = 4.2, czas = T * 0.92, w = 0.82, od = 20, blizej = 0.3 })
			K.pokaz(fx, MALA, { czas = T + 0.06, w = 0.6, rosnie = 0, znika = 0, ruch = function(wiek)
				local u = math.min(1, wiek / T)
				return K.kuKamerze(koniec()) * CFrame.Angles(0, 0, 0.2 * math.sin(wiek * 9)), 0.25 + 0.75 * gladko(u) + 0.08 * math.sin(wiek * 26)
			end })
		end,
		wypuszczenie = function(fx, k)
			K.wachlarz(fx, { KLIN_F, LUK }, { p = k.od, ile = 6, R0 = 0.8, R1 = 2.4, czas = 0.32, w = 0.62, blizej = 0.2, obrot = 20 })
			if k.unik then
				-- pudło: dziura otwiera się w ziemi za wrogiem i zaraz zamyka
				local za = V(k.punkt.X, k.ziemia.Y, k.punkt.Z) + k.kier * 5
				po(fx, k.czas * 1.06, function()
					K.pokaz(fx, DZIURA_Z, { czas = 0.8, w = 0.6, rosnie = 0.14, znika = 0.2, ruch = function(wiek)
						return K.kuKamerze(za) * CFrame.new(0, 0.07, 0) * CFrame.Angles(0, wiek * 7, 0), 1
					end })
					K.wachlarz(fx, KLIN_F, { p = za + V(0, 0.7, 0), ile = 6, od = 0, do_ = 180, R0 = 0.8, R1 = 2.4, czas = 0.4, w = 0.7, blizej = 0.4 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, z = math.max(k.s, 1), k.ziemia
			local h, cialo = K.wzrostCelu(k.D), K.cialo(k.D)
			-- kula stoi za wrogiem, pierścień wokół niego: widać go cały czas na tle dziury
			local Rk = math.clamp(math.max(h * 0.5 + 0.3, cialo + 0.7), 2.3, 3.7)
			local sr = z + V(0, math.max(math.min(h * 0.5, 3.4), Rk * 0.86), 0)
			local Rb = math.clamp(math.max(Rk, h * 0.62), 2.3, 5.4)
			-- cios kończący: pęka wcześniej, zanim kamera podjedzie do pokonanego
			local ZWIJA, PEKA = if k.konczy then 0.2 else 0.5, if k.konczy then 0.36 else 0.74
			K.blysk(fx, k.D, K.hex("#8A5AE0"), 0.12)
			ruch(fx, PEKA, function(b)
				local kula, pas = K.bryly(b, KULA), K.bryly(b, PIERSCIEN)
				return function(wiek)
					local g = sprezyscie(wiek / 0.22) * (1 - gladko((wiek - PEKA + 0.1) / 0.1))
					local c = K.kuKamerze(sr)
					kula(c * CFrame.new(0, math.max(0, Rb * 0.8 - sr.Y + z.Y), -Rb - cialo * 0.8) * CFrame.Angles(0, 0, 0.1 * math.sin(wiek * 9)), Rb * g * (1 + 0.03 * math.sin(wiek * 40)))
					pas(c * planeta(wiek * -5, 18), math.max(Rk, cialo * 1.05) * sprezyscie((wiek - 0.06) / 0.2) * (1 - gladko((wiek - ZWIJA + 0.06) / 0.14)))
				end
			end)
			-- wciąga, co leży na arenie
			po(fx, if k.konczy then 0.03 elseif k.krytyk then 0.3 else 0.12, function()
				if k.konczy and k.krytyk then
					return
				end
				wciaga(fx, function()
					return sr
				end, { ile = if k.krytyk then 4 else 6, R = Rk * 1.9, czas = if k.konczy then 0.33 elseif k.krytyk then 0.42 else 0.58, w = 1.05 * s, od = 8, blizej = cialo * 0.6 })
			end)
			-- wir: trzy ramiona zwijają się do środka
			po(fx, if k.krytyk and not k.konczy then ZWIJA - 0.06 else ZWIJA - 0.12, function()
				local czas = PEKA - ZWIJA + 0.14
				K.pokaz(fx, WIR, { czas = czas, w = Rk * 0.72, rosnie = 0.1, znika = 0, ruch = function(wiek)
					local x = wiek / czas
					return K.kuKamerze(sr) * CFrame.new(0, 0, cialo + 0.5) * CFrame.Angles(0, 0, wiek * 13), 1.12 - 0.95 * gladko((x - 0.35) / 0.65)
				end })
			end)
			-- wybuch: kawały pierścienia i ciemne kliny, środek pusty
			po(fx, PEKA, function()
				K.blysk(fx, k.D, K.hex(POM), 0.1)
				K.wachlarz(fx, BRYLA, { p = sr, ile = 9, R0 = Rk * 0.3, R1 = Rk * 1.22, czas = 0.42, w = 1.05 * s, blizej = cialo * 0.6, obrot = 12, losowo = 0.06 })
				K.wachlarz(fx, KLIN_F, { p = sr, ile = if k.konczy then 5 else 8, od = 20, do_ = 380, R0 = Rk * 0.6, R1 = Rk * 1.75, czas = 0.44, w = 1.05 * s, blizej = cialo * 0.4, obrot = 6 })
				K.rozrzut(fx, { PL_Z, PEKNIETY, PL_N, LUK, PL_O, PEKNIETY, LUK }, { p = sr, ile = if k.konczy then 3 else 7, sila = 11, gora = 14, czas = 1, podloga = z.Y, w = 0.95 * s })
			end)
			po(fx, PEKA + 0.12, function()
				K.pokaz(fx, DZIURA_Z, { czas = 1.25, w = math.max(0.86 * s, cialo / 2.1), rosnie = 0.16, znika = 0.3, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.07, 0) * CFrame.Angles(0, wiek * 2.6, 0), 1
				end })
			end)
		end,
	}

	-- stan: podpalenie = mała popękana planeta z płomykiem na czubku i cienkim pierścieniem
	local planetka = K.razem({ { { "kula", 1.7, 1.7, 1.7, 0, 0.9, 0, CIEN_JJ }, { "elipsa", 1.2, 1.1, 1.8, -0.1, 1.04, 0, "#6B4DAE" },
} },
		{ lamana({ { 0.1, 0.72 }, { -0.24, 0.34 }, { 0.14, 0.04 }, { -0.12, -0.56 } }, 0.14, 1.82, POM, true), 0, 0.9, 0 }, { lamana({ { 0.14, 0.04 }, { 0.62, 0.2 } }, 0.12, 1.7, POM, true), 0, 0.9, 0 },
		{ K.razem({ K.razem({ K.luk({ R = 1.32, szer = 0.24, gr = 0.16, n = 12, barwy = { MAG }, neon = true }), 0, 0, 0, -74 }), 0, 0, 0, 0, 0, 18 }), 0, 0.9, 0 })
	local PLANETKA = K.przedmiot("plonaca_planeta", planetka)
	local PLOMYK = K.przedmiot("plomyk_planety", plomien(K, 0.8, 1.35, 0.5, { "#F0407A", "#C72F7A", POM, POM_J }, true))
	local ISKIERKA = K.przedmiot("iskierka", { { "elipsa", 0.3, 0.5, 0.3, 0, 0, 0, POM, neon = true } })
	Efekty.WYGLADY.plonaca_planeta = K.naGlowieAlboPiersi(PLANETKA, {
		puls = 0.5, w = 0.72, gora = 0.75, tyl = 0.1, kiwa = 0.1, szczyt = 2.7, odpryski = { PEKNIETY, ISKIERKA }, ile = 4,
		dodatki = function(b)
			local ogien = K.bryly(b, PLOMYK)
			return function(baza, wiek, puls, _, g)
				ogien(baza * CFrame.new(0, 1.62 * g, 0) * CFrame.Angles(0, 0, 0.1 * math.sin(wiek * 9)), g * (1 + 0.1 * math.sin(wiek * 22) + 0.45 * puls), 1 + 0.14 * math.sin(wiek * 17))
			end
		end,
	}, { w = 0.62, x = 0 })
end

------------------------------------------------------------------ FALLING STAR
local function spadajacaGwiazda(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local ZLOTO, ZLOTO_J, ZLOTO_C = "#FFCB2E", "#FFE98C", "#F5A21C"
	local ROZ, BLEKIT, FIOL, NIEB, KREM = "#FF86BE", "#7CCEFF", "#A66BF2", "#5AA0FA", "#FFE27A"

	-- pulchna gwiazdka z pięciu elipsoid: każda leży wzdłuż linii łączącej dwa czubki (jak kreski gwiazdy rysowanej jednym ruchem)
	local function pulchna(d: number, barwa: string, neon: boolean?, gl: number?)
		local l = {}
		for i = 1, 5 do
			local a = 90 + i * 72
			l[i] = { "elipsa", d * 1, d * 0.27, gl or d * 0.3, math.cos(rad(a)) * d * 0.15, math.sin(rad(a)) * d * 0.15, 0, barwa, 0, 0, a + 90, neon = neon }
		end
		return l
	end
	-- wielka gwiazda o promieniu 1: pięć ramion z jasną i ciemną połową, zaokrąglone czubki
	local ramiona = {}
	for i = 1, 5 do
		ramiona[i] = { K.razem({ K.romb(1, 0.78, 0.5, ZLOTO_J, ZLOTO, 0.51, true), 0, 0.49, 0 }, { { { "walec", 0.46, 0.4, 0.4, 0, 0.8, 0, ZLOTO, 0, 90, 0, neon = true } } }), 0, 0, 0, 0, 0, i * 72 }
	end
	local GWIAZDA = K.przedmiot("wielka_gwiazda", K.razem(table.unpack(ramiona)))
	-- pasiasty ogon: trzy współśrodkowe łuki, zaczyna się w środku gwiazdy, wygina się w tył i w dół
	local OGON = K.przedmiot("pasiasty_ogon", K.razem({ K.razem({ K.luk({ R = 5.35, szer = 0.46, gr = 0.24, n = 4, od = 92, do_ = 134, barwy = { BLEKIT }, neon = true }) }, { K.luk({ R = 4.9, szer = 0.46, gr = 0.26, n = 4, od = 92, do_ = 138, barwy = { ROZ }, neon = true }) }, { K.luk({ R = 4.45, szer = 0.46, gr = 0.24, n = 4, od = 92, do_ = 134, barwy = { FIOL }, neon = true }) }), 0, -4.9, -0.1 }))
	local G_ROZ, G_NIEB, G_ZOL = K.przedmiot("rozowa_gwiazdka", pulchna(1, ROZ)), K.przedmiot("niebieska_gwiazdka", pulchna(1, BLEKIT)), K.przedmiot("zolta_gwiazdka", pulchna(1, ZLOTO, true))

	-- obrys gwiazdy z dziesięciu listew: R, r = promienie czubków i wcięć
	local function obrys(R: number, r: number, szer: number, gr: number, barwa: string, z: number)
		local l = {}
		for i = 1, 10 do
			local a, c = rad(54 + i * 36), rad(90 + i * 36)
			local Ra, Rc = if i % 2 == 0 then r else R, if i % 2 == 0 then R else r
			local x0, y0, x1, y1 = math.cos(a) * Ra, math.sin(a) * Ra, math.cos(c) * Rc, math.sin(c) * Rc
			l[i] = { "blok", math.sqrt((x1 - x0) ^ 2 + (y1 - y0) ^ 2) + szer * 0.55, szer, gr, (x0 + x1) / 2, (y0 + y1) / 2, z, barwa, 0, 0, math.deg(math.atan2(y1 - y0, x1 - x0)), neon = true }
		end
		return l
	end
	local czubki = {}
	for i = 1, 5 do
		local a = rad(18 + i * 72)
		czubki[i] = { "walec", 0.42, 0.48, 0.48, math.cos(a) * 2.42, math.sin(a) * 2.42, 0, BLEKIT, 0, 90, 0, neon = true }
	end
	local RAMKA = K.przedmiot("gwiezdna_ramka", K.razem({ obrys(2.5, 1.36, 0.27, 0.4, BLEKIT, 0) }, { obrys(2.2, 1.16, 0.27, 0.44, KREM, 0) }, { obrys(1.9, 0.96, 0.27, 0.4, ROZ, 0) }, { czubki }))

	-- korona: złota gwiazda, w środku mniejsza błękitna; przy krytyku (cudzy wybuch) sama złota
	local KORONA = K.przedmiot("gwiazda_korony", K.razem({ pulchna(2.1, ZLOTO, true) }, { pulchna(1.1, "#5FB8FF", true, 1.15), 0, 0, 0 }))
	local KORONA_Z = K.przedmiot("gwiazda_korony_zlota", pulchna(2.1, ZLOTO, true))

	-- gwiazdozbiór w kształcie kociej łapki
	local lapka = {}
	local PODUSZKA = { { 0, 0.6 }, { 0.9, -0.12 }, { 0.62, -0.86 }, { -0.62, -0.86 }, { -0.9, -0.12 } }
	for i, q in PODUSZKA do
		local n = PODUSZKA[i % 5 + 1]
		local dx, dy = n[1] - q[1], n[2] - q[2]
		table.insert(lapka, { { { "blok", math.sqrt(dx * dx + dy * dy), 0.1, 0.1, (q[1] + n[1]) / 2, (q[2] + n[2]) / 2, 0, if i % 2 == 0 then KREM else BLEKIT, 0, 0, math.deg(math.atan2(dy, dx)), neon = true } } })
		table.insert(lapka, { pulchna(0.5, if i % 3 == 0 then ROZ elseif i % 3 == 1 then ZLOTO else BLEKIT, true), q[1], q[2], 0.05 })
	end
	for i, q in { { -1.24, 0.62, 34 }, { -0.5, 1.24, 12 }, { 0.5, 1.24, -12 }, { 1.24, 0.62, -34 } } do
		table.insert(lapka, { K.luk({ R = 0.35, szer = 0.1, gr = 0.1, n = 5, barwy = { if i % 2 == 0 then KREM else BLEKIT }, neon = true }), q[1], q[2], 0 })
		table.insert(lapka, { pulchna(0.46, if i % 2 == 0 then ZLOTO else ROZ, true), q[1] - math.sin(rad(q[3])) * 0.36, q[2] + math.cos(rad(q[3])) * 0.36, 0.05 })
	end
	local LAPKA = K.przedmiot("gwiezdna_lapka", K.razem(table.unpack(lapka)))

	-- drobiazgi: księżyc i pastelowy kryształ
	local KSIEZYC = K.przedmiot("ksiezyc", K.sznur({ { 0.34, 0.72, 0.22 }, { 0, 0.6, 0.38 }, { -0.28, 0.3, 0.5 }, { -0.34, -0.08, 0.54 }, { -0.16, -0.46, 0.44 }, { 0.26, -0.68, 0.22 } }, 0.34, 0.2, 0, { "#FFDE62" }, 1.9, true))
	local KRYSZTAL = K.przedmiot("pastelowy_krysztal", K.romb(1.5, 0.62, 0.44, "#D9C4FF", "#FFB5DC", 0.4))

	-- krater: świecący brzeg w kształcie gwiazdy, w środku ciemniejsza gwiazda
	local KRATER = K.przedmiot("gwiezdny_krater", K.razem({ K.razem({ pulchna(5.1, "#7E4C6A", false, 0.12) }, { { { "walec", 0.2, 1.7, 1.7, 0, 0, 0, "#A8744E", 0, 90, 0 } } }), 0, 0.03, 0, -90 }, { obrys(2.75, 1.42, 0.36, 0.3, ZLOTO, 0), 0, 0.06, 0, -90 }))

	-- pocisk: mała gwiazdka leci wysokim łukiem i rośnie w wielką gwiazdę z pasiastym ogonem
	Efekty.POCISKI.gwiazda_z_ogonem = K.pocisk(function(b)
		local ogon, gwiazda, male = K.bryly(b, OGON), K.bryly(b, GWIAZDA), { K.bryly(b, G_ROZ), K.bryly(b, G_NIEB), K.bryly(b, G_ZOL) }
		return function(c, wiek, u)
			local w = (0.62 + 1.15 * gladko((u - 0.35) / 0.55)) * math.min(1, wiek * 12)
			gwiazda(K.kuKamerze(c.Position) * CFrame.new(0, 0, 0.2 * w) * CFrame.Angles(0, 0, wiek * -7), w)
			ogon(c, w * 0.8, 1, function()
				return 1
			end)
			for i, rys in male do
				local a = wiek * 5 + i * 2.1
				rys(c * CFrame.new((-1.9 - 1.15 * i) * (0.6 + 0.4 * w), -0.9 - 0.3 * i + math.sin(a) * 0.9, math.cos(a) * 0.5) * CFrame.Angles(0, 0, a), 0.62 * math.min(1, wiek * 5))
			end
		end
	end)

	Scenki.wielka_gwiazda = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.35, k.czas)
			local function lapa(): Vector3
				return K.punktA(A, "Pocisk", 0.75) + k.kier * 0.9 + V(0, 0.8, 0)
			end
			-- gwiazdy zapalają się po kolei i układają w kocią łapkę, na końcu zlatują się w jedną
			K.pokaz(fx, LAPKA, { czas = T * 0.95, w = 1.12, rosnie = 0, znika = 0, ruch = function(wiek)
				local u = wiek / T
				local zwija = gladko((u - 0.72) / 0.22)
				return K.kuKamerze(lapa()) * CFrame.Angles(0, 0, 0.06 * math.sin(wiek * 5) + 1.6 * zwija), 1 - zwija, 1, function(i)
					return sprezyscie((u - i * 0.0068) / 0.16)
				end
			end })
			po(fx, T * 0.78, function()
				K.pokaz(fx, GWIAZDA, { czas = T * 0.22 + 0.05, w = 0.62, rosnie = T * 0.18, znika = 0, ruch = function(wiek)
					return K.kuKamerze(lapa() + (K.punktA(A, "Pocisk", 0.75) - lapa()) * gladko((wiek / T - 0.07) / 0.15)) * CFrame.Angles(0, 0, wiek * -7)
				end })
			end)
		end,
		wypuszczenie = function(fx, k)
			K.wachlarz(fx, { G_ROZ, G_NIEB, G_ZOL }, { p = k.od, ile = 6, R0 = 0.4, R1 = 2.2, czas = 0.36, w = 0.6, blizej = 0.2, obrot = 90 })
			if k.unik then
				local za = V(k.punkt.X, k.ziemia.Y, k.punkt.Z) + k.kier * 5
				po(fx, k.czas * 1.06, function()
					K.pokaz(fx, KRATER, { czas = 0.95, w = 0.56, rosnie = 0.14, znika = 0.24, cf = K.kuKamerze(za) * CFrame.new(0, 0.05, 0) })
					K.rozrzut(fx, { G_ROZ, KSIEZYC, G_NIEB, G_ZOL }, { p = za + V(0, 1, 0), ile = 6, sila = 9, gora = 13, czas = 0.9, podloga = za.Y, w = 0.8 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 1), k.punkt, k.ziemia
			local h, cialo = K.wzrostCelu(k.D), K.cialo(k.D)
			local sr = z + V(0, math.clamp(h * 0.48, 1.7, 3.1), 0)
			local przed = cialo + 0.6
			K.blysk(fx, k.D, K.hex(ZLOTO_J), 0.12)
			-- gwiazda rozpłaszcza się na wrogu i znika w ramce, która rozchodzi się na boki
			K.pokaz(fx, GWIAZDA, { czas = 0.17, w = 1.75, rosnie = 0, znika = 0.09, ruch = function(wiek)
				return K.kuKamerze(p) * CFrame.new(0, 0, 0.4) * CFrame.Angles(0, 0, -0.5), 1 + 0.5 * wiek / 0.17, 1 - 0.14 * math.sin(math.min(1, wiek / 0.17) * 3.14)
			end })
			po(fx, 0.05, function()
				K.pokaz(fx, RAMKA, { czas = if k.konczy then 0.33 else 0.52, w = 1, rosnie = 0, znika = 0.14, ruch = function(wiek, u)
					local x = wybicie(u * 1.1)
					return K.kuKamerze(sr) * CFrame.new(0, 0, przed) * CFrame.Angles(0, 0, 0.3 * (1 - x)), (0.35 + 0.85 * x) * math.max(s, cialo / 2) * (if k.krytyk then 0.9 else 1)
				end })
			end)
			-- korona: cztery gwiazdy wstają z ziemi wokół wroga (przerwa za nim, tam i tak ich nie widać)
			po(fx, if k.krytyk and not k.konczy then 0.32 else 0.12, function()
				K.krag(fx, z, if k.krytyk then KORONA_Z else KORONA, { ile = 4, R = cialo + 0.9 * s, czas = if k.konczy then 0.4 else 0.78, w = 0.92 * s, od = 160, do_ = 380, wys = 0.9 * s, kolejno = 0.12, rosnie = 0.17, znika = 0.2, przed = 0.86, doWidza = true, ruch = function(wiek, i, u, kat)
					-- przodem do widza, boczne lekko odwrócone na zewnątrz
					return 1 + 0.25 * wybicie(u), 0.5 * math.sin(math.min(1, wiek / 0.3) * 3.14), CFrame.Angles(0, 0.5 * math.cos(kat), -0.3 * math.cos(kat) + 0.1 * math.sin(wiek * 8 + i)), 1
				end })
			end)
			po(fx, 0.16, function()
				K.rozrzut(fx, { G_ROZ, KSIEZYC, G_NIEB, KRYSZTAL, G_ZOL, G_ROZ, KRYSZTAL }, { p = p, ile = if k.krytyk then 3 else 6, sila = 12, gora = 15, czas = 1.05, podloga = z.Y, w = 0.86 * s })
			end)
			po(fx, 0.5, function()
				K.pokaz(fx, KRATER, { czas = 1.5, w = math.max(0.84 * s, cialo / 2.2), rosnie = 0.18, znika = 0.3, cf = K.kuKamerze(z) * CFrame.new(0, 0.05, 0) })
			end)
		end,
	}

	-- stan: spowolnienie = na plecach wyrasta pasiasta skorupa ślimaka, wokół niej krążą dwie gwiazdki
	local SKORUPA = K.przedmiot("skorupa_slimaka", { { "elipsa", 2, 1.1, 1.3, 0.86, 0.46, 0, "#8F7BF0", 0, 0, 14 }, { "walec", 0.9, 3, 3, 0, 1.5, 0, "#5FB4F5", 0, 90, 0 },
		-- każdy następny krążek dotyka poprzedniego w innym miejscu: paski układają się w spiralę
		{ "walec", 1.1, 2.44, 2.44, -0.08, 1.29, 0, "#FFD765", 0, 90, 0 }, { "walec", 1.28, 1.92, 1.92, 0.12, 1.22, 0, "#FF7FB8", 0, 90, 0 }, { "walec", 1.44, 1.44, 1.44, 0.18, 1.4, 0, "#5FB4F5", 0, 90, 0 },
		{ "walec", 1.58, 1, 1, 0.02, 1.45, 0, "#FFD765", 0, 90, 0 }, { "walec", 1.7, 0.6, 0.6, -0.04, 1.3, 0, "#FF7FB8", 0, 90, 0 } })
	Efekty.WYGLADY.skorupa_slimaka = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.6)
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		local skorupa, g1, g2 = K.bryly(b, SKORUPA), K.bryly(b, G_ROZ), K.bryly(b, G_NIEB)
		local h, cialo = K.wzrostCelu(aktor), K.cialo(aktor)
		local w = math.clamp(h * 0.24, 0.66, 1.45)
		function o:rysuj(cf)
			-- za plecami: po przeciwnej stronie niż patrzy postać, spiralą ku widzowi
			local tyl = cf.LookVector * -(math.clamp(aktor.wpis.glebokosc * 0.5, cialo * 0.8, 5.5) + 0.7 * w)
			local c = K.kuKamerze(cf.Position + tyl + V(0, h * 0.2 + 0.1, 0))
			local strona = if math.sign(tyl:Dot(c.RightVector)) < 0 then -1 else 1
			local puls = self.pulsy / 0.6
			local g = w * sprezyscie((self.wiek - 0.1) / 0.32)
			skorupa(c * CFrame.Angles(0, 0, strona * -0.12 + 0.05 * math.sin(self.wiek * 2.1)), g * (1 + 0.1 * puls), 1 - 0.16 * math.sin(puls * 9.4) * puls)
			for i, rys in { g1, g2 } do
				local a = self.wiek * 2 + i * math.pi
				rys(c * CFrame.new(math.cos(a) * 1.95 * g, (1.4 + 0.5 * math.cos(a)) * g, math.sin(a) * 1.5 * g) * CFrame.Angles(0, 0, a), 0.66 * g)
			end
		end
		function o:buch(cf)
			K.rozrzut(fx, { G_ROZ, G_NIEB, G_ZOL }, { p = cf.Position + V(0, h * 0.5, 0), ile = 3, sila = 6, gora = 9, czas = 0.7, podloga = cf.Position.Y, w = 0.7 * w })
		end
		return o
	end
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	local K, Scenki = ScenkiWalki.narzedzia, ScenkiWalki.SCENKI
	kulaOgnia(K, Scenki, Efekty3D)
	lodowyPocisk(K, Scenki, Efekty3D)
	bariera(K, Scenki, Efekty3D)
	klatwa(K, Scenki, Efekty3D)
	lancuch(K, Scenki, Efekty3D)
	czarnaDziura(K, Scenki, Efekty3D)
	spadajacaGwiazda(K, Scenki, Efekty3D)
end

return M
