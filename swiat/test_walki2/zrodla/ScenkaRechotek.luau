--[[
	ScenkaRechotek — „Belly Flop” Rechotka według arkusza assets/refs/vfx_umiejetnosci/bagno_belly_flop.jpg (D-326).

	Przebieg: żaba nadyma pod pyskiem kremowy balon i rechocze (łuki dźwięku po bokach) → skacze, a za nią zostaje łuk wielkich
	kropel i liście lilii → plask: płaski placek wody strzela na boki, w górę bije korona z ośmiu grubych języków z kulami piany
	(środek pusty, z przodu niska) → po ziemi toczy się pierścień fali z piankowym brzegiem i liliami → zostaje kałuża w kształcie
	rozpłaszczonej żaby, a kot przez chwilę nosi mokry liść lilii zamiast kapelusza (umiejętność nie nakłada stanu).

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla kota (k.s = 1).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	rechotek = {
		uderzenie_z_gory = { styl = "skok", smuga = "#3FB8AA", fala = "#3FB8AA", wysokosc = 4.5, wstrzas = 0.65, scenka = "wielki_plask", stop = 0.08, nazwa = "Plask brzuchem", dzwiekUderzenia = "galareta", dzwiekWbudowany = "plusk" },
	},
}
local rad = math.rad

local function zbuduj(K, Scenki, Efekty)
	local V = Vector3.new
	local ruch, po, r = K.ruch, K.po, K.r
	local gladko, wybicie, sprezyscie = K.gladko, K.wybicie, K.sprezyscie
	-- barwy z arkusza
	local WODA_J, WODA, WODA_C, WODA_CC = "#7FE9DF", "#3CC9C2", "#249FA3", "#17737F"
	local PIANA, PIANA_C = "#F6FBFF", "#C4DDEA"
	local LISC, LISC_J, LISC_C = "#93C832", "#B2DE4C", "#5F8F22"
	local ROZ, ROZ_J, ROZ_C = "#EE76B4", "#FFA9D6", "#CC4F93"
	local ZOLTY = "#FFD23F"
	local KREM, KREM_J, KREM_C = "#F0D68A", "#FFF3CB", "#CBA25E"
	local DZWIEK, DZWIEK_C = "#F5A93A", "#DB8524"

	------------------------------------------------------------------ przedmioty
	-- liść lilii z prawdziwym wycięciem, przodem do widza; wycięcie w stronę `kat` stopni (7 brył)
	local function liscLilii(R: number, gr: number, kat: number)
		local t = {}
		for i, q in { 120, 180, 240 } do
			local a = rad(q)
			t[i] = { { { "blok", 0.866 * R, R, gr, 0, 0, 0, if i == 2 then LISC_J else LISC } }, math.cos(a) * 0.433 * R, math.sin(a) * 0.433 * R, 0, 0, 0, q }
		end
		for _, q in { 60, -60 } do
			local a = rad(q)
			table.insert(t, { K.zab(0.866 * R, R, gr, if q > 0 then LISC_J else LISC, if q > 0 then LISC else LISC_J), math.cos(a) * 0.866 * R, math.sin(a) * 0.866 * R, 0, 0, 0, q + 90 })
		end
		return K.razem({ K.razem(table.unpack(t)), 0, 0, 0, 0, 0, kat })
	end
	-- kwiat lilii wodnej: wachlarz płatków przodem do widza, podstawa w y = 0
	local kwiat = {
		{ "elipsa", 0.62, 1.2, 0.3, -0.6, 0.4, -0.12, ROZ_C, 0, 0, 60 }, { "elipsa", 0.62, 1.2, 0.3, 0.6, 0.4, -0.12, ROZ_C, 0, 0, -60 },
		{ "elipsa", 0.66, 1.3, 0.3, 0, 0.8, -0.16, ROZ }, { "elipsa", 0.64, 1.2, 0.3, -0.38, 0.62, 0, ROZ_J, 0, 0, 32 }, { "elipsa", 0.64, 1.2, 0.3, 0.38, 0.62, 0, ROZ_J, 0, 0, -32 },
		{ "elipsa", 0.56, 0.72, 0.3, 0, 0.3, 0.16, ROZ }, { "kula", 0.4, 0.4, 0.4, 0, 0.66, 0.14, ZOLTY },
	}
	-- mały kwiat na falę i do drobiazgów (4 bryły)
	local kwiatek = { { "elipsa", 0.74, 1.3, 0.34, -0.46, 0.44, 0, ROZ_C, 0, 0, 48 }, { "elipsa", 0.74, 1.3, 0.34, 0.46, 0.44, 0, ROZ, 0, 0, -48 }, { "elipsa", 0.8, 1.3, 0.34, 0, 0.66, 0.05, ROZ_J }, { "kula", 0.42, 0.42, 0.42, 0, 0.3, 0.2, ZOLTY } }
	local KWIATEK = K.przedmiot("kwiatek", K.razem({ kwiatek, 0, -0.45, 0 }))
	-- mały liść na fali: krążek z wycięciem w barwie wody pod nim (leży płasko)
	local listek = K.razem({ K.razem({ { { "walec", 0.2, 1.6, 1.6, 0, 0, 0, LISC_J, 0, 90, 0 } } }, { K.zab(0.84, 0.62, 0.24, WODA), 0.6, -0.6, 0, 0, 0, 45 }), 0, 0, 0, -90 })
	local LISC_LOT = K.przedmiot("lisc_lot", liscLilii(0.95, 0.24, -40))

	-- 1. język wody: podstawa w y = 0, wygina się na zewnątrz (+Z), na czubku kula piany
	local JEZYK = K.przedmiot("jezyk", {
		{ "elipsa", 1.5, 2.5, 1.2, 0, 0.7, 0.05, WODA_C, 10, 0, 0 }, { "elipsa", 1.3, 2.1, 1.05, 0, 1.7, 0.5, WODA, 30, 0, 0 },
		{ "elipsa", 1.06, 1.8, 0.88, 0, 2.5, 1.3, WODA_J, 56, 0, 0 }, { "kula", 1.06, 1.06, 1.06, 0, 2.86, 2.16, PIANA },
	})

	-- 2. pierścień fali na ziemi (promień 3): niski wał wody, zębaty brzeg piany, na nim lilie
	local fala = {}
	for i = 0, 9 do
		local a = rad(i * 36 + 18)
		table.insert(fala, { "elipsa", 2.7, 0.95, 1.3, math.cos(a) * 2.75, 0.2, math.sin(a) * -2.75, if i % 3 == 1 then WODA_J else WODA, 0, i * 36 + 108, 0 })
		local e = rad(i * 36)
		table.insert(fala, { "elipsa", 1.7, 0.8, 0.95, math.cos(e) * 3.4, 0.08, math.sin(e) * -3.4, if i % 2 == 0 then PIANA else PIANA_C, 0, i * 36 + 90, 0 })
	end
	local FALA = K.przedmiot("fala", fala)
	local NA_FALI = K.przedmiot("na_fali", K.razem({ listek, -2.1, 0.72, 1.9, 14, 40, 0 }, { listek, 2.5, 0.72, 1.3, 12, -10, 0 }, { kwiatek, 1.9, 0.6, -2.1, 0, 0, 0, 1.1 }, { kwiatek, -2.7, 0.56, -0.9 }))

	-- 5. chwila uderzenia: placek z językami strzelającymi nisko na boki (w płaszczyźnie ziemi)
	local placek = {}
	for i, q in { { 6, 1.2 }, { 174, 1.2 }, { -26, 1 }, { 206, 1 } } do
		local strona = if math.cos(rad(q[1])) > 0 then 1 else -1
		table.insert(placek, { { { "elipsa", 3.4, 0.72, 1.1, 1.5, 0, 0, if i % 2 == 1 then WODA else WODA_C }, { "elipsa", 1.5, 0.5, 0.7, 2.7, 0.06, 0, WODA_J }, { "elipsa", 0.62, 0.5, 0.5, 3.5, 0.08, 0, PIANA } }, strona * 1.2, 0.3, math.sin(rad(q[1])) * -1.9, 0, q[1], strona * 15, q[2] })
	end
	local PLACEK = K.przedmiot("placek", K.razem(table.unpack(placek)))
	local PLACEK_KRYTYK = K.przedmiot("placek_krytyk", K.razem(placek[1], placek[2])) -- przy krytyku brył jest już dużo

	-- 4. balon rechotu i para łuków dźwięku po bokach
	local BALON = K.przedmiot("balon", { { "kula", 2, 2, 2, 0.05, -0.08, -0.1, KREM_C }, { "kula", 1.96, 1.96, 1.96, -0.04, 0.05, 0.08, KREM }, { "elipsa", 0.8, 0.66, 0.4, -0.36, 0.5, 0.76, KREM_J, 0, 0, 30 } })
	local LUKI = K.przedmiot("luki", K.razem({ K.luk({ R = 1.75, szer = 0.36, gr = 0.36, n = 4, od = -40, do_ = 40, barwy = { DZWIEK, DZWIEK_C } }) }, { K.luk({ R = 1.75, szer = 0.36, gr = 0.36, n = 4, od = 140, do_ = 220, barwy = { DZWIEK, DZWIEK_C } }) }))

	-- 3 i 6. kropla, pianka, pałka
	local KROPLA = K.przedmiot("kropla", { { "elipsa", 0.86, 0.96, 0.86, 0, -0.12, 0, WODA }, { "elipsa", 0.46, 0.86, 0.46, 0, 0.34, 0, WODA }, { "elipsa", 0.24, 0.34, 0.14, -0.2, 0.06, 0.36, PIANA } })
	local KROPLA_C = K.przedmiot("kropla_c", { { "elipsa", 0.78, 0.86, 0.78, 0, -0.1, 0, WODA_C }, { "elipsa", 0.42, 0.78, 0.42, 0, 0.3, 0, WODA_C } })
	local KROPLA_J = K.przedmiot("kropla_j", { { "elipsa", 0.86, 0.96, 0.86, 0, -0.12, 0, WODA }, { "elipsa", 0.46, 0.86, 0.46, 0, 0.34, 0, WODA_J } })
	local PIANKA = K.przedmiot("pianka", { { "kula", 0.66, 0.66, 0.66, 0, 0, 0, PIANA }, { "kula", 0.36, 0.36, 0.36, 0.36, 0.14, 0.1, PIANA_C } })
	local PALKA = K.przedmiot("palka", { { "blok", 0.14, 1.5, 0.14, 0, -0.5, 0, "#6C8A2C" }, { "elipsa", 0.46, 1.05, 0.46, 0, 0.6, 0, "#8E4A22" }, { "blok", 0.1, 0.34, 0.1, 0, 1.22, 0, "#6C8A2C" }, { "klin", 0.12, 1.1, 0.34, 0.24, -0.6, 0, LISC, 0, 90, -14 } })

	-- 7. mokry liść jako kapelusz: leży krzywo, z kwiatem i trzema grubymi kroplami na brzegu
	local function sopel(x: number, y: number, z: number, w: number)
		return { { { "elipsa", 0.34, 0.96, 0.3, 0, -0.1, 0, WODA }, { "elipsa", 0.5, 0.62, 0.44, 0, -0.5, 0, WODA_J } }, x, y, z, 0, 0, 0, w }
	end
	local KAPELUSZ = K.przedmiot("kapelusz", K.razem({ K.razem({ liscLilii(1.5, 0.26, -58), 0, 0, 0, -76 }) }, { kwiat, -0.5, 0.06, 0.1, 0, 0, 12, 0.8 }, sopel(-1.3, -0.3, 0.3, 1), sopel(-0.85, -0.46, 0.95, 0.9), sopel(1.3, -0.3, 0.3, 0.95)))

	-- 8. kałuża w kształcie rozpłaszczonej żaby (głowa w lewo), z rąbkiem piany
	local kaluza = {}
	for i, q in { { -1.3, 1.25 }, { 0.1, 1.5 }, { 1.5, 1.25 }, { 2.35, 0.3 }, { 1.4, -1.2 }, { 0, -1.45 }, { -1.4, -1.2 }, { -2.9, 0.75 }, { -2.9, -0.7 } } do
		table.insert(kaluza, { "elipsa", 1.5, 0.2, 1.05, q[1], 0, q[2], if i % 2 == 0 then PIANA_C else PIANA })
	end
	for _, q in { { -1.75, 1.25, 215 }, { 1.7, 1.2, -38 }, { 1.75, -1.2, 38 }, { -1.7, -1.25, 142 } } do
		local a = rad(q[3])
		local x, z = q[1] + math.cos(a) * 0.75, q[2] - math.sin(a) * 0.75
		table.insert(kaluza, { "blok", 1.7, 0.24, 0.62, x, 0.05, z, WODA_C, 0, q[3], 0 })
		for j = -1, 1 do
			local p = a + j * 0.52
			table.insert(kaluza, { "elipsa", 1.05, 0.24, 0.42, x + math.cos(a) * 0.72 + math.cos(p) * 0.4, 0.06, z - math.sin(a) * 0.72 - math.sin(p) * 0.4, if j == 0 then WODA else WODA_C, 0, math.deg(p), 0 })
		end
	end
	for _, q in { { "elipsa", 4.5, 0.34, 2.7, 0.1, 0.03, 0, WODA }, { "elipsa", 2.1, 0.36, 1.9, -2.05, 0.04, 0, WODA }, { "elipsa", 2.9, 0.36, 1.25, -0.2, 0.09, -0.2, WODA_J }, { "elipsa", 0.9, 0.36, 0.8, -2.2, 0.09, -0.15, WODA_J } } do
		table.insert(kaluza, q)
	end
	local KALUZA = K.przedmiot("kaluza", kaluza)
	local CIEN = K.przedmiot("cien", { { "walec", 0.06, 2, 2, 0, 0, 0, "#23323A", 0, 0, 90, prz = 0.45 } })

	------------------------------------------------------------------ ruch
	-- korona z języków: wystrzela, chwilę stoi, wygina się na zewnątrz i opada, rozlewając się
	local function korona(fx, z: Vector3, s: number, ile: number, R: number, w: number, przod: number)
		ruch(fx, 0.72, function(b)
			local uklad, l = K.kuKamerze(z), {}
			for i = 1, ile do
				local kat = (i - 0.5) / ile * 6.283
				l[i] = { rys = K.bryly(b, JEZYK), kat = kat, o = r(0, 0.05), w = s * w * r(0.92, 1.08) * (if math.sin(kat) < 0 then 1 + (1 - przod) * math.sin(kat) else 1 + 0.34 * math.sin(kat)) }
			end
			return function(wiek)
				local opad = gladko((wiek - 0.4) / 0.32)
				for _, q in l do
					local g = sprezyscie((wiek - q.o) / 0.15)
					local odchyl = -10 + 16 * wybicie(wiek / 0.4) + 34 * opad
					q.rys(uklad * CFrame.new(math.cos(q.kat) * R * s * (1 + 0.24 * opad), -0.1, math.sin(q.kat) * -R * s) * CFrame.Angles(0, q.kat + math.pi / 2, 0) * CFrame.Angles(rad(odchyl), 0, 0), q.w * g * (1 - gladko((wiek - 0.6) / 0.12)), (0.55 + 0.45 * math.min(1, wiek / 0.12)) * (1 - 0.72 * opad))
				end
			end
		end)
	end

	local function plusk(fx, k, pelny: boolean)
		local s, z = k.s, k.ziemia
		local uklad = K.kuKamerze(z)
		-- placek strzela na boki i od razu niknie
		K.pokaz(fx, if k.krytyk then PLACEK_KRYTYK else PLACEK, { czas = 0.24, w = s, rosnie = 0.05, znika = 0.11, ruch = function(wiek)
			return uklad * CFrame.new(0, 0, 0), 0.55 + 0.6 * wybicie(wiek / 0.19), 1 - 0.5 * gladko(wiek / 0.24)
		end })
		korona(fx, z, s, if pelny then 8 else 6, if pelny then 1.85 else 1.7, if pelny then 1.05 else 0.8, 0.45)
		-- fala toczy się po ziemi, lilie jadą na niej
		local fala = if k.krytyk then 0.5 else 0.24 -- dopiero po placku; przy krytyku najpierw schodzi wspólny wybuch krytyka
		po(fx, fala, function()
			local pierscienie = if pelny and not k.krytyk then { FALA, NA_FALI } else { FALA }
			for _, p in pierscienie do
				K.pokaz(fx, p, { czas = 0.56, w = s, rosnie = 0.08, znika = 0, ruch = function(wiek)
					local x = gladko((wiek - 0.36) / 0.2)
					return uklad * CFrame.new(0, 0.1 + 0.16 * math.sin(wiek * 16), 0) * CFrame.Angles(0, wiek * 0.5, 0), 0.62 + 0.76 * wybicie(wiek / 0.56), 1 - 0.45 * gladko(wiek / 0.56), function()
						return 1 - x -- niknie w miejscu, a nie zbiega się z powrotem do kota
					end
				end })
			end
		end)
		po(fx, fala + 0.56, function()
			K.pokaz(fx, KALUZA, { czas = if k.krytyk then 0.7 else 0.95, w = s * 0.98, cf = uklad * CFrame.new(0, 0.12, 0.1) * CFrame.Angles(rad(5), 0, 0), rosnie = 0.18, znika = 0.32 })
		end)
		po(fx, if k.krytyk then 0.34 else 0.05, function()
			K.rozrzut(fx, { KROPLA, LISC_LOT, PIANKA, KROPLA, KWIATEK, KROPLA_C, PALKA, PIANKA }, { p = z + V(0, 1.6 * s, 0), ile = if pelny and not k.krytyk then 8 else 6, sila = 9.5, gora = 17, czas = 1.15, podloga = z.Y, w = s * 0.95 })
		end)
	end

	------------------------------------------------------------------ scenka
	Scenki.wielki_plask = {
		start = function(fx, k)
			local A, s = k.A, k.s
			local lot = math.min(k.doskok, k.czas - 0.1)
			local czeka = math.max(0.24, k.czas - lot)
			local h = A.wpis.wysokosc
			-- rechnięcie: do wyskoku jest tylko ćwierć sekundy, więc jeden wielki balon i dwie pary łuków dźwięku
			local function pysk(): CFrame
				return K.kuKamerze(K.punktA(A, "Bron", 0.5) + k.kier * (0.36 * h) + V(0, h * 0.04, 0))
			end
			K.pokaz(fx, BALON, { czas = czeka + 0.08, w = h * 0.46, rosnie = 0, znika = 0.07, ruch = function(wiek)
				local x = gladko(wiek / czeka)
				return pysk(), 0.45 + 0.65 * x, 1 - 0.09 * math.sin(wiek * 46) * x
			end })
			for i = 0, 1 do
				po(fx, czeka * (0.2 + 0.55 * i), function()
					local cf = pysk() * CFrame.new(0, 0, 0.3)
					K.pokaz(fx, LUKI, { czas = 0.36, w = h * 0.42, rosnie = 0.05, znika = 0, ruch = function(wiek)
						local x = gladko((wiek - 0.2) / 0.16)
						return cf, 0.8 + 0.9 * wybicie(wiek / 0.34), nil, function()
							return 1 - x
						end
					end })
				end)
			end
			-- wyskok: chlust spod łap i łuk kropel po drodze, przy żabie największe
			po(fx, czeka, function()
				local start = A:cfZiemi().Position
				K.rozrzut(fx, { KROPLA, KROPLA_C }, { p = start + V(0, 0.4, 0), ile = 5, sila = 6, gora = 9, czas = 0.55, podloga = start.Y, w = 0.8 * s })
				ruch(fx, lot + 0.2, function(b)
					local l = {}
					for i = 1, 9 do
						l[i] = { rys = K.bryly(b, if i == 4 then LISC_LOT elseif i % 2 == 0 then KROPLA_C else KROPLA_J), t = lot * 0.9 * (i - 0.5) / 9, w = 0.75 + 0.09 * i, v = V(0, r(-1, 1), 0), o = r(0, 6) }
					end
					return function(wiek, _, d)
						for _, q in l do
							if wiek >= q.t then
								if not q.p then
									q.p = K.punktA(A, "Piers", 0.4) - k.kier * (0.3 * h) + V(0, r(-0.3, 0.3), 0)
								end
								q.v += V(0, -13 * d, 0)
								q.p += q.v * d
								local x = wiek - q.t
								q.rys(K.kuKamerze(q.p) * CFrame.Angles(0, 0, math.sin(q.o) * 0.5 + x * 2), s * q.w * math.min(1, x / 0.06) * (1 - gladko((x - 0.24) / 0.18)))
							else
								q.rys(CFrame.new(k.ziemia), 0)
							end
						end
					end
				end)
			end)
			-- cień rośnie pod celem
			po(fx, k.czas - lot * 0.9, function()
				K.pokaz(fx, CIEN, { czas = lot * 0.9, w = 2.5 * s, rosnie = 0, znika = 0, ruch = function(_, u)
					return CFrame.new(k.ziemia + V(0, 0.06, 0)), 0.25 + 0.75 * gladko(u)
				end })
			end)
			if k.unik then
				po(fx, k.czas, function()
					plusk(fx, k, false)
				end)
			end
		end,

		trafienie = function(fx, k)
			local s, D = k.s, k.D
			K.blysk(fx, D, K.hex(WODA_J), 0.08)
			plusk(fx, k, true)
			-- mokry liść spada na głowę i zostaje jak kapelusz
			local glowa = D.model and D.model:FindFirstChild("Head")
			po(fx, 0.3, function()
				local szum = r(0, 6)
				K.pokaz(fx, KAPELUSZ, { czas = 1.25, w = s * 0.92, rosnie = 0, znika = 0.24, ruch = function(wiek)
					local cel = if glowa then (glowa.CFrame * CFrame.new(0, 0.78, 0)).Position else D:cfZiemi().Position + V(0, K.wzrostCelu(D) * 0.96, 0)
					local u = math.min(1, wiek / 0.16)
					local bujanie = math.exp(-5 * math.max(0, wiek - 0.16))
					return K.kuKamerze(cel) * CFrame.new(0, (0.34 + 3.6 * (1 - u * u)) * s, 0.12) * CFrame.Angles(0, 0, rad(-9) + 0.24 * bujanie * math.sin(wiek * 26 + szum) + 0.05 * math.sin(wiek * 5)), 1, if u < 1 then 1.12 else 1 - 0.3 * bujanie * math.cos((wiek - 0.16) * 24)
				end })
			end)
		end,
	}
end

function M.zarejestruj(Efekty, ScenkiWalki)
	zbuduj(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
