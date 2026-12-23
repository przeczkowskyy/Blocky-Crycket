--[[
	ScenkaRopucha — dwie umiejętności Ropuchy z Chatką według arkuszy z assets/refs/vfx_umiejetnosci/ (D-326).

	Dym z komina (bagno_chimney_smoke.jpg): komin drży, wyskakuje z niego kamienna pokrywa, kłęby i iskry → leci wielka kula
	sadzy z żarem w środku, za nią falujący ogon → wokół kota owija się gruby wąż dymu z żarem między kłębami, nisko rozchodzi
	się wieniec sadzy → zostaje plama sadzy z węglem, a otruty kot nosi przy głowie krzywy kociołek, z którego kipi trucizna.

	Skok z chatką (bagno_house_drop.jpg): na grzbiecie ropuchy podskakuje dach i lecą trzy obłoczki → z nieba spada na kota cała
	chatka, za nią słup desek i gontów → w chwili trafienia cztery ściany rozkładają się na boki jak pudełko (kot zostaje w pustym
	środku), dach odbija się w górę i spada kotu na głowę jak kapelusz → na ziemi zostaje odcisk podłogi z pęknięciami.

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla kota (k.s = 1).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	ropucha_z_chatka = {
		chmura_zarodnikow = { styl = "chmura", kolor = "#4A445E", wybuch = "zarodniki", wstrzas = 0.3, scenka = "waz_sadzy", stop = 0.06, wlasnyLot = true, nazwa = "Dym z komina", wyglady = { trucizna = "kociolek" } },
		uderzenie_z_gory = { styl = "skok", smuga = false, fala = "#A0703E", wysokosc = 4.5, wstrzas = 0.9, scenka = "chatka_z_nieba", stop = 0.1, nazwa = "Skok z chatką" },
	},
}
local rad = math.rad

------------------------------------------------------------------ DYM Z KOMINA
local function dym(K, Scenki, Efekty)
	local V = Vector3.new
	local ruch, po, r = K.ruch, K.po, K.r
	local gladko, wybicie, sprezyscie = K.gladko, K.wybicie, K.sprezyscie
	local DYM_J, DYM, DYM_C, DYM_CC = "#B8A3BE", "#8B7994", "#67576F", "#493C52"
	local ZAR, ZAR_J = "#FF7A1E", "#FFC04A"
	local WEGIEL, WEGIEL_J = "#2B2832", "#4A4654"
	local GLAZ, GLAZ_J, GLAZ_C = "#77717A", "#96909A", "#565059"
	local ZELAZO, ZELAZO_J, ZELAZO_C = "#55536B", "#85829C", "#3A384B"
	local MAZ, MAZ_J, MAZ_C = "#D9D136", "#F3EE86", "#A69F22"
	local ODCIEN = { DYM_C, DYM, DYM, DYM_J, DYM_J } -- wąż jaśnieje ku górze

	-- kłąb sadzy: ciemny spód, jasny wierzch
	local KLAB = K.przedmiot("klab_sadzy", { { "kula", 1.5, 1.5, 1.5, 0.06, -0.08, -0.06, DYM_C }, { "kula", 1.36, 1.36, 1.36, -0.08, 0.12, 0.08, DYM } })
	local KLAB_J = K.przedmiot("klab_jasny", { { "kula", 1.5, 1.5, 1.5, 0.06, -0.08, -0.06, DYM }, { "kula", 1.32, 1.32, 1.32, -0.1, 0.14, 0.08, DYM_J } })
	local KLEBEK = K.przedmiot("klebek", { { "kula", 1, 1, 1, 0, 0, 0, DYM } })
	local ISKRA = K.przedmiot("iskra_zaru", { { "elipsa", 0.3, 0.72, 0.3, 0, 0, 0, ZAR_J, neon = true } })
	local ZAREK = K.przedmiot("zarek", { { "blok", 0.5, 0.42, 0.4, 0, 0, 0, ZAR, 20, 30, 15, neon = true } })
	local BRYLA = K.przedmiot("bryla_wegla", { { "blok", 0.95, 0.8, 0.85, 0, 0, 0, WEGIEL, 0, 25, 12 }, { "blok", 0.75, 0.75, 0.75, 0.08, 0.1, 0.06, WEGIEL_J, 35, 0, 30 }, { "blok", 0.14, 0.8, 0.5, -0.02, 0.05, 0.32, ZAR, 0, 10, 34, neon = true } })
	local CEGLA = K.przedmiot("cegla_komina", { { "blok", 1.15, 0.56, 0.62, 0, 0, 0, GLAZ }, { "blok", 0.5, 0.34, 0.66, -0.3, 0.3, 0, GLAZ_J } })

	-- 3. lecąca kula sadzy z żarem w środku
	local KULA = K.przedmiot("kula_sadzy", { { "kula", 2.3, 2.3, 2.3, 0.05, -0.1, -0.08, DYM_CC }, { "kula", 2.16, 2.16, 2.16, -0.08, 0.1, 0.02, DYM_C }, { "elipsa", 1.2, 1.24, 0.6, -0.12, 0.02, 0.86, ZAR, neon = true }, { "elipsa", 0.62, 0.66, 0.4, -0.14, 0.04, 1.06, ZAR_J, neon = true }, { "kula", 1.1, 1.1, 1.1, 0.72, 0.62, 0.3, DYM }, { "kula", 0.95, 0.95, 0.95, -0.72, -0.62, 0.34, DYM } })

	-- 4. komin i jego pokrywa
	local KOMIN = K.przedmiot("komin", { { "blok", 2, 2.2, 2, 0, -1.3, 0, GLAZ }, { "blok", 0.9, 0.62, 0.2, -0.4, -0.95, 0.98, GLAZ_J }, { "blok", 0.8, 0.6, 0.2, 0.46, -1.7, 0.98, GLAZ_C }, { "blok", 2.5, 0.66, 2.5, 0, 0, 0, GLAZ_J }, { "blok", 1.5, 0.12, 1.5, 0, 0.32, 0, DYM_CC } })
	local POKRYWA = K.przedmiot("pokrywa", { { "blok", 2.6, 0.42, 2, 0, 0, 0, GLAZ_C }, { "blok", 2.3, 0.2, 1.7, -0.05, 0.24, 0, GLAZ_J } })

	-- 8. plama sadzy z węglem i żarem dookoła
	local plama = { { "elipsa", 6.4, 0.16, 4.7, 0, 0, 0, "#5A4660" }, { "elipsa", 4.6, 0.2, 3.1, 0.1, 0.02, 0, "#3A2C42" }, { "elipsa", 1.7, 0.22, 0.8, -0.8, 0.03, 0.5, "#54405C" } }
	local czesci = { { plama } }
	for i, q in { { 20, 0.9 }, { 78, 0.7 }, { 140, 1 }, { 205, 0.95 }, { 332, 1.05 } } do
		local a = rad(q[1])
		table.insert(czesci, { { { "blok", 0.95, 0.8, 0.85, 0, 0.3, 0, if i % 2 == 0 then WEGIEL_J else WEGIEL, 12, q[1], 18 }, { "blok", 0.16, 0.66, 0.5, 0.02, 0.36, 0.34, ZAR, 0, 0, 30, neon = true } }, math.cos(a) * 3, 0, math.sin(a) * -2.2, 0, 0, 0, q[2] })
	end
	for _, q in { 48, 110, 178, 236, 300 } do
		local a = rad(q)
		table.insert(czesci, { { { "blok", 0.46, 0.4, 0.4, 0, 0.18, 0, if q % 4 == 0 then ZAR_J else ZAR, 0, q, 24, neon = true } }, math.cos(a) * 3.1, 0, math.sin(a) * -2.25 })
	end
	local PLAMA = K.przedmiot("plama_sadzy", K.razem(table.unpack(czesci)))

	-- 7. krzywy żelazny kociołek z kipiącą trucizną
	local KOCIOLEK = K.przedmiot("kociolek", {
		{ "elipsa", 2.02, 1.62, 1.6, 0.03, -0.12, -0.05, ZELAZO_C }, { "elipsa", 1.92, 1.5, 1.56, -0.04, -0.02, 0.05, ZELAZO }, { "elipsa", 0.62, 0.5, 0.3, -0.42, 0.06, 0.68, ZELAZO_J, 0, 0, 24 },
		{ "walec", 0.34, 1.62, 1.5, 0, 0.62, 0, ZELAZO_J, 0, 0, 90 }, { "elipsa", 1.34, 0.5, 1.24, 0, 0.74, 0, MAZ }, { "elipsa", 0.6, 0.3, 0.5, -0.2, 0.92, 0.1, MAZ_J },
		{ "elipsa", 0.34, 0.84, 0.26, -0.36, 0.42, 0.72, MAZ }, { "elipsa", 0.3, 0.56, 0.26, 0.4, 0.54, 0.7, MAZ_C }, { "kula", 0.3, 0.3, 0.3, -0.36, 0.02, 0.78, MAZ_J },
		{ "blok", 0.24, 0.4, 0.24, -0.5, -0.84, 0.2, ZELAZO_C, 0, 0, -14 }, { "blok", 0.24, 0.4, 0.24, 0.5, -0.84, 0.2, ZELAZO_C, 0, 0, 14 },
	})
	local BABEL = K.przedmiot("babel_mazi", { { "kula", 0.5, 0.5, 0.5, 0, 0, 0, MAZ }, { "elipsa", 0.18, 0.14, 0.1, -0.1, 0.12, 0.2, MAZ_J } })

	-- komin rośnie nad głową ropuchy, przed chatką: nad samą chatką zasłania go pasek życia
	local function wylot(k): Vector3
		local komin, glowa = K.punktA(k.A, "Pocisk", 0.95), K.punktA(k.A, "Piers", 0.6)
		return komin:Lerp(glowa, 0.62) + V(0, 1.1, 0)
	end

	Scenki.waz_sadzy = {
		-- komin dygocze i nadyma się, spod pokrywy uciekają kłęby
		start = function(fx, k)
			local T = math.max(0.25, k.czas)
			K.pokaz(fx, KOMIN, { czas = T + 0.42, w = 1.4, rosnie = 0.1, znika = 0.16, ruch = function(wiek)
				local x = math.min(wiek / T, 1)
				local pchniecie = if wiek > T then math.exp((wiek - T) * -9) else 0
				return K.kuKamerze(wylot(k)) * CFrame.new(0, 0.3, 0.6) * CFrame.Angles(0, rad(24), rad(6) * math.sin(wiek * 44) * x * x), 1 + 0.12 * x, 1 - 0.14 * math.sin(wiek * 26) * x + 0.35 * pchniecie
			end })
			K.pokaz(fx, POKRYWA, { czas = T, w = 1.4, rosnie = 0.1, znika = 0, ruch = function(wiek, u)
				return K.kuKamerze(wylot(k)) * CFrame.new(0, 1.15 + 0.5 * u * math.abs(math.sin(wiek * 30)), 0.6) * CFrame.Angles(rad(8), rad(24), rad(14) * math.sin(wiek * 32) * u), 1
			end })
			K.zlatuja(fx, { KLEBEK, ISKRA }, function()
				return wylot(k)
			end, { ile = 7, R = 3.4, czas = T, w = 0.8 })
		end,

		wypuszczenie = function(fx, k)
			local p0, T, s = wylot(k), math.max(0.1, k.czas), k.s
			local cel = k.punkt + V(0, if k.unik then 2.6 * s else 0, 0)
			local v = cel - p0
			-- pokrywa leci w górę i na bok, wokół komina cztery kłęby i iskry
			local start = K.kuKamerze(p0) * CFrame.new(0, 1.4, 0.8)
			-- (leci w bok i szybko opada: wyżej zlewałaby się z paskiem życia)
			K.pokaz(fx, POKRYWA, { czas = 0.52, w = 1.15, rosnie = 0, znika = 0.16, ruch = function(wiek)
				return start * CFrame.new(-5.5 * wiek * k.kier:Dot(start.RightVector), 7 * wiek - 19 * wiek * wiek, 0.8) * CFrame.Angles(wiek * 5, 0.5, wiek * -9)
			end })
			K.wachlarz(fx, { KLAB_J, KLAB }, { p = p0 + V(0, 0.6, 0), ile = 4, od = 10, do_ = 170, R0 = 0.8, R1 = 3, czas = 0.46, w = 1.05, blizej = 1, obrot = 90 })
			K.wachlarz(fx, ISKRA, { p = p0 + V(0, 0.8, 0), ile = 6, od = 20, do_ = 160, R0 = 1, R1 = 4.4, czas = 0.42, w = 1.2, blizej = 1.2 })
			-- kula sadzy i falujący ogon
			ruch(fx, if k.unik then T * 1.7 else T + 0.1, function(b)
				local kula, og, zar = K.bryly(b, KULA), {}, {}
				for i = 1, 7 do
					og[i] = K.bryly(b, if i < 4 then KLAB else KLEBEK)
				end
				for i = 1, 3 do
					zar[i] = K.bryly(b, ZAREK)
				end
				return function(wiek)
					local u = (wiek / T) ^ 1.2
					local function gdzie(x: number): Vector3
						return p0 + v * x + V(0, 2.4 * math.sin(math.pi * math.clamp(x, 0, 1)) + 0.45 * math.sin(x * 15 - wiek * 9) * (1 - math.clamp(x, 0, 1) * 0.5), 0)
					end
					local g = s * (0.62 + 0.38 * math.min(u, 1)) * (1 - gladko((u - 1.35) / 0.5))
					local czolo = if k.unik then u else math.min(u, 1)
					kula(K.kuKamerze(gdzie(czolo)) * CFrame.Angles(0, 0, wiek * 5), if not k.unik and u > 1 then 0 else g)
					for i, rys in og do
						local x = u - 0.075 * i - 0.03
						rys(K.kuKamerze(gdzie(math.min(x, 1))) * CFrame.Angles(0, 0, wiek * 4 + i), if x <= 0 or (not k.unik and x > 1) then 0 else g * (if i < 4 then 0.98 - 0.14 * i else 0.86 - 0.09 * i))
					end
					for i, rys in zar do
						local x = u - 0.12 * i
						rys(CFrame.new(gdzie(math.min(x, 1)) + V(0, 0.5 * math.sin(wiek * 20 + i * 2), 0)) * CFrame.Angles(wiek * 8, i, 0), if x <= 0 or (not k.unik and x > 1) then 0 else g * 0.9)
					end
				end
			end)
		end,

		trafienie = function(fx, k)
			if k.unik then
				return -- kula przelatuje nad kotem (faza „wypuszczenie”)
			end
			local s, D, z = k.s, k.D, k.ziemia
			local h = K.wzrostCelu(D)
			K.blysk(fx, D, K.hex(ZAR_J), 0.08)
			-- wąż dymu wspina się wokół kota półtora raza: gruby u dołu, cienki u góry; przed kotem jest na nogach i nad czołem
			local trwa = 1.12
			ruch(fx, trwa, function(b)
				local n, l, zar = 18, {}, {}
				for i = 1, n do
					l[i] = { rys = K.bryly(b, if i < 5 then KLAB else { { ks = "kula", wym = Vector3.one * 1.5, poz = Vector3.zero, kolor = K.hex(ODCIEN[math.min(5, 1 + (i - 5) // 3)]), mat = Enum.Material.SmoothPlastic } }), f = (i - 1) / (n - 1), o = r(0, 6) }
				end
				for i = 1, 6 do
					zar[i] = { rys = K.bryly(b, ZAREK), f = 0.06 + 0.15 * (i - 1) }
				end
				return function(wiek, u)
					local uklad = K.kuKamerze(D:cfZiemi().Position)
					local glowa = (wiek - 0.06) / 0.42
					local gasnie = gladko((u - 0.7) / 0.3)
					local R0 = (2.55 - 0.45 * gladko((wiek - 0.4) / 0.3)) * s
					local function gdzie(f: number): Vector3
						local a = rad(205) + f * math.pi * 3 + wiek * 0.7
						local R = R0 * (1 - 0.3 * f) + 0.8 * gasnie * s
						return V(math.cos(a) * R, (0.45 + f * (h / s + 0.5)) * s + 1.4 * gasnie * f, math.sin(a) * -R)
					end
					for _, q in l do
						local g = math.clamp((glowa - q.f) * 6, 0, 1) * (1.02 - 0.62 * q.f) * s * (1 - gasnie) * (1 + 0.07 * math.sin(wiek * 13 + q.o))
						q.rys(uklad * CFrame.new(gdzie(q.f)) * CFrame.Angles(0, 0, q.o * 0.2), g)
					end
					for i, q in zar do
						local p = gdzie(q.f)
						local bok = V(p.X, 0, p.Z).Unit * (0.55 - 0.3 * q.f) * s
						q.rys(uklad * CFrame.new(p + bok + V(0, 0.32 * s, 0)) * CFrame.Angles(i, wiek * 3, 0), math.clamp((glowa - q.f) * 6, 0, 1) * (1.15 - 0.4 * q.f) * s * (1 - gasnie) * (0.85 + 0.2 * math.sin(wiek * 22 + i * 2)))
					end
				end
			end)
			-- nisko: wieniec sadzy rozchodzi się na boki, w górę iskry
			po(fx, if k.krytyk then 0.3 else 0.02, function()
				K.krag(fx, z, { KLAB_J, KLAB }, { ile = if k.krytyk then 8 else 11, R = 2.5 * s, czas = 0.46, w = 0.95 * s, wys = 0.4 * s, rosnie = 0.06, znika = 0.24, losowo = 0.12, przed = 0.7, od = 20, do_ = 380, doWidza = true, ruch = function(wiek)
					return 0.7 + 0.8 * wybicie(wiek / 0.4), 0.2 * wybicie(wiek / 0.4)
				end })
				K.wachlarz(fx, ISKRA, { p = z + V(0, 1.2 * s, 0), ile = 7, od = 15, do_ = 165, R0 = 1.8 * s, R1 = 4.2 * s, czas = 0.5, w = 1.2 * s, blizej = 1 })
			end)
			po(fx, if k.krytyk then 0.4 else 0.08, function()
				K.rozrzut(fx, { BRYLA, ZAREK, CEGLA, BRYLA, ZAREK, KLEBEK, BRYLA }, { p = z + V(0, 2 * s, 0), ile = if k.krytyk then 5 else 7, sila = 9, gora = 13, czas = 1.05, podloga = z.Y, w = 0.85 * s })
			end)
			po(fx, 0.7, function()
				K.pokaz(fx, PLAMA, { czas = 1.15, w = s * 0.95, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0), rosnie = 0.2, znika = 0.3 })
			end)
		end,
	}

	------------------------------------------------------------------ stan: kociołek kipi przy głowie kota
	Efekty.WYGLADY.kociolek = K.stan(KOCIOLEK, {
		puls = 0.55, w = 0.94, gora = 0.2, tyl = 0.1, plecy = 1.86, pochyl = 13, kiwa = 0.1, szczyt = 1.4, prosto = true, odpryski = { BABEL }, ile = 5,
		dodatki = function(b)
			local krople, bable = {}, {}
			for i = 1, 2 do
				krople[i] = { rys = K.bryly(b, { { ks = "elipsa", wym = V(0.26, 0.38, 0.26), poz = Vector3.zero, kolor = K.hex(MAZ), mat = Enum.Material.SmoothPlastic } }), x = if i == 1 then -0.36 else 0.4, y = if i == 1 then -0.1 else 0.24, f = i * 0.45 }
			end
			for i = 1, 3 do
				bable[i] = { rys = K.bryly(b, BABEL), x = ({ -0.4, 0.3, 0 })[i], f = i / 3 }
			end
			return function(baza, wiek, puls, _, g)
				for _, q in krople do
					local u = (wiek * (0.8 + 0.8 * puls) + q.f) % 1
					q.rys(baza * CFrame.new(q.x * g, (q.y - 1.9 * u * u) * g, 0.8 * g), g * math.min(1, u * 5) * (1 - u ^ 4))
				end
				for _, q in bable do
					local u = (wiek * (0.6 + 0.9 * puls) + q.f) % 1
					q.rys(baza * CFrame.new((q.x + 0.12 * math.sin(wiek * 5 + q.f * 9)) * g, (0.85 + 1.15 * u) * g, 0.1), g * (0.6 + 0.5 * u) * math.min(1, u * 5) * (1 - u ^ 5))
				end
			end
		end,
	})
end

------------------------------------------------------------------ SKOK Z CHATKĄ
local function chatka(K, Scenki)
	local V = Vector3.new
	local ruch, po, r = K.ruch, K.po, K.r
	local gladko, wybicie, sprezyscie = K.gladko, K.wybicie, K.sprezyscie
	local DESKA, DESKA_J, DESKA_C, RAMA = "#D27F38", "#EAA054", "#AE6229", "#65392A"
	local GONT, GONT_J, GONT_C = "#83333B", "#A54A4E", "#5C2430"
	local OKNO, KAMIEN, KAMIEN_J, KAMIEN_C = "#FFDF52", "#857C9C", "#A79EBC", "#625A78"
	local PYL, PYL_C, PYL_CC = "#D0AA70", "#B48A52", "#936C3C" -- w świetle areny jaśnieje: beż robił się tu biały
	local DYM, DYM_C = "#C6D1B6", "#A3B293"
	local SLAD_J, SLAD_C, PEKNIECIE = "#8C6E55", "#6A5042", "#3A2930"

	-- ściana z desek: dolna krawędź w y = 0, przodem do widza; szerokość 3,4, wysokość 2,5
	local function deski(a: string, c: string, e: string)
		return { { "blok", 3.4, 0.82, 0.26, 0, 0.41, 0, a }, { "blok", 3.4, 0.82, 0.3, 0, 1.25, 0, c }, { "blok", 3.4, 0.82, 0.26, 0, 2.09, 0, e } }
	end
	local slupki = { { "blok", 0.3, 2.5, 0.4, -1.6, 1.25, 0, RAMA } }
	local SCIANY = {
		K.przedmiot("sciana_okno", K.razem({ deski(DESKA_C, DESKA, DESKA_J) }, { slupki }, { { { "blok", 1.3, 1.3, 0.2, 0.1, 1.4, 0.14, RAMA }, { "blok", 1.02, 1.02, 0.24, 0.1, 1.4, 0.16, OKNO, neon = true }, { "blok", 0.14, 1.1, 0.3, 0.1, 1.4, 0.18, RAMA }, { "blok", 1.1, 0.14, 0.3, 0.1, 1.4, 0.18, RAMA } } })),
		K.przedmiot("sciana_drzwi", K.razem({ deski(DESKA, DESKA_J, DESKA) }, { slupki }, { { { "blok", 1.16, 1.86, 0.2, 0.1, 0.94, 0.14, DESKA_C }, { "blok", 0.2, 0.2, 0.3, 0.48, 0.95, 0.18, KAMIEN_J } } })),
		K.przedmiot("sciana", K.razem({ deski(DESKA_J, DESKA, DESKA_C) }, { slupki })),
	}
	-- dach: kalenica od widza w głąb, z przodu trójkąt z desek; podstawa w y = 0
	local dach = {}
	for zn = -1, 1, 2 do
		for i = 0, 2 do
			local x, y = 2.04 - i * 0.72, 0.16 + i * 0.6
			table.insert(dach, { "blok", 1.06, 0.3, 4.2 - 0.1 * (i % 2), x * zn, y, 0, ({ GONT_C, GONT, GONT_J })[(i + (if zn > 0 then 0 else 1)) % 3 + 1], 0, 0, -39 * zn })
		end
	end
	local DACH = K.przedmiot("dach", K.razem({ dach }, { K.zab(1.62, 3.9, 3.7, DESKA, DESKA_J), 0, -0.02, 0 }, { { { "blok", 0.36, 0.3, 4.2, 0, 1.9, 0, GONT_C }, { "blok", 0.8, 1.7, 0.8, 1.05, 1.75, 0.3, KAMIEN }, { "blok", 1.06, 0.34, 1.06, 1.05, 2.66, 0.3, KAMIEN_J }, { "blok", 0.6, 0.1, 0.6, 1.05, 2.84, 0.3, KAMIEN_C } } }))

	-- drobiazgi
	local BELKA = K.przedmiot("belka", { { "blok", 2.1, 0.24, 0.52, 0, 0, 0, DESKA }, { "blok", 1.9, 0.28, 0.14, 0.05, 0, 0.1, DESKA_C } })
	local GONCIK = K.przedmiot("goncik", { { "blok", 0.95, 0.2, 0.78, 0, 0, 0, GONT_J } })
	local GONCIK_C = K.przedmiot("goncik_c", { { "blok", 0.95, 0.2, 0.78, 0, 0, 0, GONT } })
	local OKIENKO = K.przedmiot("okienko", { { "blok", 1.3, 1.3, 0.22, 0, 0, 0, RAMA }, { "blok", 1, 1, 0.3, 0, 0, 0, OKNO, neon = true }, { "blok", 0.15, 1.1, 0.36, 0, 0, 0, RAMA }, { "blok", 1.1, 0.15, 0.36, 0, 0, 0, RAMA } })
	local DRZWI = K.przedmiot("drzwi", { { "blok", 1.15, 1.8, 0.24, 0, 0, 0, DESKA_C }, { "blok", 0.36, 1.7, 0.3, 0, 0, 0, DESKA }, { "blok", 0.2, 0.24, 0.36, 0.4, 0, 0, KAMIEN_J } })
	local CEGLA = K.przedmiot("cegla", { { "blok", 1.05, 0.62, 0.66, 0, 0, 0, KAMIEN }, { "blok", 0.6, 0.3, 0.7, -0.16, 0.24, 0, KAMIEN_J } })
	local PYLKI = {
		K.przedmiot("pylek", { { "kula", 1.6, 1.6, 1.6, 0, 0, 0, PYL_C }, { "kula", 1.1, 1.1, 1.1, 0.5, 0.42, 0.22, PYL } }),
		K.przedmiot("pylek_c", { { "kula", 1.3, 1.3, 1.3, 0, -0.1, 0.1, PYL_CC }, { "kula", 0.9, 0.9, 0.9, -0.5, 0.2, 0.32, PYL_C } }),
		K.przedmiot("pylek_cc", { { "kula", 1.45, 1.45, 1.45, 0.05, -0.05, 0, PYL_C }, { "kula", 0.95, 0.95, 0.95, -0.36, 0.52, 0.2, PYL } }),
	}
	local OBLOCZEK = K.przedmiot("obloczek", { { "kula", 1.3, 1.3, 1.3, 0.05, -0.08, -0.05, DYM_C }, { "kula", 1.16, 1.16, 1.16, -0.06, 0.1, 0.06, DYM } })

	-- 8. odcisk podłogi: kwadratowa rama w ziemi, szerokie pęknięcia, dwie deski
	local slad = { { "blok", 4.6, 0.14, 3.6, 0, 0, 0, SLAD_J, 0, 24, 0 } }
	for _, q in { { 0, 1.8, 5, 0 }, { 0, -1.8, 5, 0 }, { 2.3, 0, 4, 90 }, { -2.3, 0, 4, 90 } } do
		local a = CFrame.Angles(0, rad(24), 0) * CFrame.new(q[1], 0, q[2])
		table.insert(slad, { "blok", q[3], 0.24, 0.42, a.X, 0.02, a.Z, SLAD_C, 0, 24 + q[4], 0 })
	end
	for _, q in { { 1.3, -0.5, 20, 2.6 }, { -1.4, 0.4, 195, 2.8 }, { 0.3, 1.2, 285, 2.2 }, { 0.2, -1.3, 98, 2 }, { -0.9, -0.9, 140, 1.8 } } do
		table.insert(slad, { "klin", 0.14, 0.7, q[4], q[1], 0.09, q[2], PEKNIECIE, 0, q[3] + 90, 90 })
	end
	local SLAD = K.przedmiot("odcisk_podlogi", K.razem({ slad }, { { { "blok", 2.4, 0.26, 0.56, 0, 0, 0, DESKA_J }, { "blok", 2.2, 0.3, 0.16, 0, 0, 0.12, DESKA_C } }, 2.1, 0.24, 1.2, 0, -16, 5 }, { { { "blok", 2.2, 0.26, 0.56, 0, 0, 0, DESKA }, { "blok", 2, 0.3, 0.16, 0, 0, 0.12, DESKA_C } }, -2, 0.24, -1, 0, 28, -4 }))

	local OBROT = 28 -- chatka stoi do widza rogiem: widać drzwi i okno
	-- cztery ściany: układ podłogi, kąt wokół pionu; pion 0° = ściana stoi, 90° = leży na zewnątrz
	local KATY = { { 0, 1 }, { 90, 3 }, { 180, 3 }, { -90, 2 } }

	-- spadająca chatka rozbija się o cel: `wys` = na jakiej wysokości uderza jej podłoga
	local function spada(fx, k, cel: Vector3, wys: number, nosi: boolean)
		local s = k.s * 0.94
		local lot = math.min(0.36, k.czas - 0.02)
		po(fx, k.czas - lot, function()
			local uklad = K.kuKamerze(cel)
			-- słup desek i gontów leci za chatką
			ruch(fx, lot + 0.3, function(b)
				local l = {}
				for i = 1, if k.krytyk then 7 else 9 do
					l[i] = { rys = K.bryly(b, if i % 3 == 0 then BELKA elseif i % 3 == 1 then GONCIK else GONCIK_C), x = r(-1.5, 1.5), z = r(-1, 0.6), y = 3.4 + i * 0.95, o = r(0, 6), kr = r(-9, 9) }
				end
				return function(wiek)
					local u = math.min(wiek / lot, 1)
					local t = math.max(wiek - lot, 0)
					for _, q in l do
						local y = wys + (12 * (1 - u * u) + q.y) * s - 30 * t
						q.rys(uklad * CFrame.new(q.x * s * (1 + 2.4 * t), math.max(y, 0.3), q.z * s) * CFrame.Angles(q.o + wiek * q.kr, q.o, wiek * q.kr), s * 0.9 * math.min(1, wiek / 0.08) * (1 - gladko((t - 0.16) / 0.14)))
					end
				end
			end)
			ruch(fx, lot + (if nosi then 1.62 else 0.95), function(b)
				local sc, da = {}, K.bryly(b, DACH)
				for i, q in KATY do
					sc[i] = K.bryly(b, SCIANY[q[2]])
				end
				return function(wiek)
					local u = math.min(wiek / lot, 1)
					local t = math.max(wiek - lot, 0)
					local obrot = CFrame.Angles(0, rad(OBROT), 0) * CFrame.Angles(0, 0, rad(16) * (1 - u * u))
					local h = wys + 12 * s * (1 - u * u)
					-- po uderzeniu podłoga zjeżdża na ziemię, a ściany kładą się na zewnątrz i podskakują
					local dol = h - (wys - 0.12) * gladko(t / 0.15)
					local kat = 90 * math.min(1, t / 0.2) ^ 1.6 - 9 * math.exp(math.max(0, t - 0.2) * -9) * math.abs(math.sin(math.max(0, t - 0.2) * 24))
					local baza = uklad * CFrame.new(0, dol, 0) * obrot
					local g = s * math.min(1, wiek / 0.08)
					local ginie = 1 - gladko((t - 0.62) / 0.2)
					for i, rys in sc do
						rys(baza * CFrame.Angles(0, rad(KATY[i][1]), 0) * CFrame.new(0, 0, 1.62 * g) * CFrame.Angles(rad(kat), 0, 0), g * ginie)
					end
					-- dach: razem z chatką, potem wysoki odskok i lądowanie na głowie kota
					if t <= 0 then
						da(baza * CFrame.new(0, 2.5 * g, 0), g)
					elseif nosi then
						local LOT = 0.52
						local x = math.min(t / LOT, 1)
						local glowa = k.D.model and k.D.model:FindFirstChild("Head")
						local dom = if glowa then (glowa.CFrame * CFrame.new(0, 0.62, 0)).Position else cel + V(0, wys, 0)
						local w = g * (1 - 0.52 * gladko(x * 1.3))
						local p = (baza * CFrame.new(0, 2.5 * g, 0)).Position:Lerp(dom, x) + V(0, 5.2 * x * (1 - x) * s, 0)
						local bujanie = math.exp(math.max(0, t - LOT) * -5) * math.sin(math.max(0, t - LOT) * 24)
						da(K.kuKamerze(p) * CFrame.Angles(0, rad(OBROT * (1 - x) + 22 * x), 0) * CFrame.Angles(0, 0, rad(-9) * x + 5.6 * x * (1 - x) + 0.2 * bujanie), w * (1 - gladko((t - 1.4) / 0.22)), 1 - 0.24 * math.exp(math.max(0, t - LOT) * -8) * math.cos((t - LOT) * 24) * (if t > LOT then 1 else 0))
					else
						da(baza * CFrame.new(1.8 * t * s, (2.5 + 9 * t - 13 * t * t) * g, 0) * CFrame.Angles(0, 0, -2.4 * t), g * ginie)
					end
				end
			end)
		end)
	end

	local function rozbicie(fx, k)
		local s, z = k.s, k.ziemia
		-- kurz bucha spod kładących się ścian: szeroki wieniec zachodzących na siebie kłębów
		po(fx, if k.krytyk then 0.34 else 0.13, function()
			K.krag(fx, z, PYLKI, { ile = if k.krytyk then 9 else 14, R = 3.5 * s, czas = 0.7, w = 1.3 * s, wys = 0.42 * s, rosnie = 0.09, znika = 0.4, losowo = 0.1, przed = 0.7, od = 20, do_ = 380, doWidza = true, ruch = function(wiek)
				return 0.86 + 0.34 * wybicie(wiek / 0.5), 0.2 * wybicie(wiek / 0.5)
			end })
		end)
		po(fx, if k.krytyk then 0.5 else 0.03, function()
			K.rozrzut(fx, { BELKA, GONCIK, OKIENKO, GONCIK_C, DRZWI, CEGLA, BELKA, GONCIK }, { p = z + V(0, 2.2 * s, 0), ile = if k.krytyk then 5 else 8, sila = 11, gora = 15, czas = 1.1, podloga = z.Y, w = 0.86 * s })
		end)
		po(fx, 0.56, function()
			K.pokaz(fx, SLAD, { czas = 1.15, w = s * 0.92, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0), rosnie = 0.14, znika = 0.3 })
		end)
	end

	Scenki.chatka_z_nieba = {
		start = function(fx, k)
			local A, s = k.A, k.s
			local lot = math.min(k.doskok, k.czas - 0.1)
			local czeka = math.max(0.24, k.czas - lot)
			-- na grzbiecie podskakuje dach, z komina lecą trzy obłoczki
			local function komin(): Vector3
				return K.punktA(A, "Pocisk", 0.95)
			end
			K.pokaz(fx, DACH, { czas = czeka + 0.2, w = 1.5, rosnie = 0.08, znika = 0.12, ruch = function(wiek)
				return K.kuKamerze(komin()) * CFrame.new(-1.4, -2.7 + 2.2 * math.abs(math.sin(wiek / czeka * math.pi)), 1.5) * CFrame.Angles(0, rad(OBROT), rad(10) * math.sin(wiek * 22))
			end })
			for i = 0, 2 do
				po(fx, czeka * 0.3 * i, function()
					local p = komin()
					K.pokaz(fx, OBLOCZEK, { czas = 0.62, w = 1.15 + 0.25 * i, rosnie = 0.12, znika = 0.26, ruch = function(wiek)
						return K.kuKamerze(p) * CFrame.new(0.5 * math.sin(i * 2) + wiek * 1.4, 0.8 + 4.6 * wybicie(wiek / 0.6), 0.6), 1 + 0.3 * wiek
					end })
				end)
			end
			po(fx, czeka, function()
				K.kurz(fx, A:cfZiemi().Position, k.kier * -1, 7, 1.6, 12)
			end)
			spada(fx, k, k.ziemia, if k.unik then 0.12 else K.wzrostCelu(k.D) * 0.97, not k.unik)
			if k.unik then
				po(fx, k.czas, function()
					rozbicie(fx, k)
				end)
			end
		end,
		trafienie = function(fx, k)
			K.blysk(fx, k.D, K.hex(DESKA_J), 0.08)
			rozbicie(fx, k)
		end,
	}
end

function M.zarejestruj(Efekty, ScenkiWalki)
	dym(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
	chatka(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI)
end

return M
