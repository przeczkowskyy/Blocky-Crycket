--[[
	ScenkaTopiel — Fala błota Strażnika Topieli według arkusza assets/refs/vfx_umiejetnosci/bagno_mud_wave.jpg (D-326).

	Boss podnosi pięści i zbiera na nie grudy błota, a kotu za plecami rośnie wielka zwinięta fala z pałkami wodnymi i deską.
	Uderzenie pięści: grzbiet fali wali się na kota, dookoła niego staje łuk błota z pustym środkiem, po ziemi rozjeżdża się
	wieniec błotnych kul, strzelają cztery słupy, leci stary but i pałki → zostaje kałuża z kanciastymi kręgami, a ogłuszony kot
	nosi na głowie kleks błota z pałkami i krążącymi kulkami. Unik: fala wali się na pustą deskę, a za kotem toczy się kula błota.

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla kota (k.s = 1).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	straznik_topieli = {
		ogluszajace_uderzenie = { styl = "wrecz", fala = "#66502F", wstrzas = 1, kamera = "zaBroniacym", scenka = "fala_blota", stop = 0.1, nazwa = "Fala błota", dzwiekUderzenia = "galareta", dzwiekWbudowany = "plusk", wyglady = { ogluszenie = "kleks_blota" } },
	},
}
local rad = math.rad

local function zbuduj(K, Scenki, Efekty)
	local V = Vector3.new
	local ruch, po = K.ruch, K.po
	local gladko, wybicie, sprezyscie = K.gladko, K.wybicie, K.sprezyscie
	-- ciemniejsze niż na arkuszu: w świetle Bagna brąz robi się piaskowy, a śliwka granatowa
	local BLOTO, BLOTO_J, BLOTO_JJ, BLOTO_C = "#8E5426", "#B87634", "#DDA45A", "#653A1D"
	local SLIWKA, TURKUS = "#5C2C2E", "#2E5C58"
	local PALKA_K, LODYGA, LISC, LISC_J = "#6E3525", "#7C8A3C", "#7F8E42", "#A3AE5C"
	local DESKA, DESKA_C = "#5E4752", "#43313D"
	local BUT, BUT_C = "#75805F", "#4F5846"

	-- pałka wodna: podstawa łodygi w y = 0
	local palka = { { "blok", 0.13, 2.3, 0.13, 0, 1.15, 0, LODYGA }, { "walec", 1, 0.46, 0.46, 0, 2.05, 0, PALKA_K, 0, 0, 90 } }
	local PALKA = K.przedmiot("palka", K.razem({ palka, 0, -1.2, 0 }))
	local DECHA = { { "blok", 2.3, 0.3, 0.6, 0, 0.14, 0, DESKA }, { "blok", 2.1, 0.3, 0.6, 0.1, -0.16, 0.04, DESKA_C } }
	local DESKA_P = K.przedmiot("deska", DECHA)

	-- sznur błota: zachodzące na siebie elipsy wzdłuż punktów { x, y, grubość }; gl = głębokość na początku i na końcu
	local function sznur(p, gl: number, gl2: number, z: number, barwy, dl: number?)
		local l, n = {}, #p
		for i, q in p do
			local a, c = p[math.max(i - 1, 1)], p[math.min(i + 1, n)]
			local dx, dy = c[1] - a[1], c[2] - a[2]
			local d = math.sqrt(dx * dx + dy * dy) / (if i == 1 or i == n then 1 else 2)
			l[i] = { "elipsa", d * (dl or 2.3), q[3], gl + (gl2 - gl) * (i - 1) / (n - 1), q[1], q[2], z, barwy[(i - 1) % #barwy + 1], 0, 0, math.deg(math.atan2(dy, dx)) }
		end
		return l
	end

	-- 1. zwinięta fala: gruby grzbiet zawija się nad głowę, jasna smuga po wierzchu, śliwkowy cień od środka, z czubka kapie
	local grzbiet = { { -2.5, 0.8, 3.5 }, { -3, 2.3, 3.1 }, { -2.95, 3.8, 2.8 }, { -2.3, 5.2, 2.5 }, { -1.2, 6.25, 2.3 }, { 0.2, 6.75, 2.1 }, { 1.6, 6.6, 2 }, { 2.75, 5.9, 1.8 }, { 3.35, 4.9, 1.5 } }
	local smuga = {}
	for i = 2, 8 do
		smuga[i - 1] = { grzbiet[i][1] - 0.36 + 0.1 * i, grzbiet[i][2] + 0.09 * i - 0.1, 0.78 }
	end
	local fala = K.razem(
		{ sznur(grzbiet, 4.6, 3, 0, { BLOTO, "#7F4A20" }) },
		{ sznur({ { -0.9, 0.9, 1.7 }, { -1.5, 2.4, 1.5 }, { -1.4, 3.8, 1.4 }, { -0.6, 4.9, 1.3 }, { 0.6, 5.45, 1.2 }, { 1.7, 5.3, 1 } }, 3.4, 2.4, 0.2, { SLIWKA }) },
		{ sznur(smuga, 0.9, 0.7, 1.86, { BLOTO_J, BLOTO_J, BLOTO_J, BLOTO_JJ, BLOTO_JJ, BLOTO_J, BLOTO_J }, 2) },
		{ {
			{ "elipsa", 1.9, 6.4, 1.1, -0.1, 2.5, -1.4, BLOTO_C, 0, 0, -4 }, { "elipsa", 1.6, 5.4, 1, 1, 2.1, -1.5, "#56301A", 0, 0, -9 }, { "elipsa", 1.4, 3.8, 0.9, 2, 1.4, -1.5, BLOTO_C, 0, 0, -16 },
			{ "elipsa", 5.8, 1.6, 4.2, 0.4, 0.1, -0.2, BLOTO_C }, { "elipsa", 3.8, 1.1, 3.4, 2.6, 0.05, 0, BLOTO }, { "elipsa", 2.9, 2.1, 3.6, -4, 0.3, 0, BLOTO_C }, { "elipsa", 1.2, 1.9, 1.2, -4.1, 0.9, 1.5, TURKUS, 0, 0, -20 },
			{ "elipsa", 1.1, 1.8, 1.4, 3.55, 3.9, 0.2, BLOTO_J }, { "elipsa", 0.75, 1.5, 0.9, 2.75, 4.4, 0.7, BLOTO_JJ }, { "elipsa", 0.6, 1.1, 0.7, 4, 4.5, 0.6, BLOTO },
		} },
		{ palka, -5, 0.2, 1.4, 0, 0, 20, 1.15 }, { palka, -4.3, 0.6, 1.7, 0, 0, 8, 1.35 }, { palka, 3.4, 0, 0.6, 0, 0, -24, 0.95 }, { DECHA, 4, 0.8, 0.9, 0, -10, 32, 1.05 }
	)
	local FALA, FALA_L = K.przedmiot("fala", fala), K.przedmiot("fala_lustro", K.lustro(fala))

	-- 2. łuk błota dookoła kota: pusty środek, z góry kapie, po bokach pałki i deska
	local okrag, wierzch = {}, {}
	for i = 0, 12 do
		local a = rad(-42 + 22 * i)
		okrag[i + 1] = { math.cos(a) * 2.8, math.sin(a) * 2.8, 1.45 + 0.22 * math.sin(i * 2.3) }
	end
	for i = 0, 4 do
		local a = rad(48 + 23 * i)
		wierzch[i + 1] = { math.cos(a) * 3.12, math.sin(a) * 3.12, 0.62 }
	end
	local LUK = K.przedmiot("luk_blota", K.razem(
		{ sznur(okrag, 2, 2, 0, { BLOTO, "#7F4A20", BLOTO }) }, { sznur(wierzch, 0.8, 0.8, 0.7, { BLOTO_J, BLOTO_JJ }) },
		{ { { "elipsa", 0.62, 1.5, 0.7, -1.05, 1.75, 0.4, BLOTO }, { "elipsa", 0.55, 1.1, 0.6, 0.25, 2, 0.4, BLOTO_J }, { "elipsa", 0.62, 1.7, 0.7, 1.2, 1.6, 0.4, "#7F4A20" }, { "elipsa", 2, 0.9, 1.8, -2.1, -1.9, 0.3, BLOTO_C }, { "elipsa", 2, 0.9, 1.8, 2.1, -1.9, 0.3, BLOTO_C } } },
		{ palka, -2.3, 1.6, -0.3, 0, 0, 26, 0.95 }, { palka, 2.2, 1.7, -0.3, 0, 0, -22, 0.95 }, { DECHA, 2.75, 0.7, 1, 0, 0, 52, 0.95 }
	))

	-- 3. i 4. kule błota
	local KULA = K.przedmiot("kula_blota", { { "kula", 2.6, 2.6, 2.6, 0, 0, 0, BLOTO }, { "elipsa", 1.7, 1.5, 1.2, -0.4, 0.5, 0.72, BLOTO_J }, { "elipsa", 0.8, 0.6, 0.5, -0.56, 0.72, 1.12, BLOTO_JJ }, { "elipsa", 1.2, 1.5, 1.4, 0.66, -0.4, 0.5, TURKUS } })
	local KULA_S = K.przedmiot("kula_srednia", { { "kula", 1.5, 1.5, 1.5, 0, 0, 0, BLOTO }, { "elipsa", 0.95, 0.8, 0.7, -0.22, 0.3, 0.42, BLOTO_J } })
	local KULKA = K.przedmiot("kulka_blota", { { "kula", 0.9, 0.9, 0.9, 0, 0, 0, BLOTO_J } })

	-- 5. słup błota strzelający z ziemi: podstawa w y = 0
	local SLUP = K.przedmiot("slup_blota", { { "blok", 1.05, 5, 1.05, 0, 2.5, 0, BLOTO, 0, 22, 0 }, { "blok", 0.42, 4.9, 0.9, 0.44, 2.45, 0.1, TURKUS, 0, 22, 0 }, { "blok", 1.55, 1.15, 1.4, 0.06, 5, 0, BLOTO_J, 12, 34, 14 }, { "blok", 0.8, 0.62, 0.8, -0.3, 5.5, 0.2, BLOTO_JJ, 20, 10, 30 }, { "blok", 1.35, 0.9, 1.3, 0.16, 2.6, 0.12, "#7F4A20", 0, 12, -14 } })

	-- 6. drobiazgi
	local GRUDA = K.przedmiot("gruda", { { "blok", 1.05, 0.8, 0.9, 0, 0, 0, BLOTO_C, 10, 20, 12 }, { "blok", 0.8, 0.7, 0.75, 0.12, 0.16, 0.1, BLOTO, 30, 0, 38 } })
	local TRZCINA = K.przedmiot("trzcina", K.razem({ K.zab(2.3, 0.5, 0.16, LISC, LISC_J), 0, -1, 0, 0, 0, -9 }, { K.zab(1.7, 0.44, 0.16, LISC_J, LISC), 0.1, -1, 0, 0, 0, -38 }))
	local BUCIK = K.przedmiot("but", { { "blok", 1, 1.4, 0.95, -0.2, 0.4, 0, BUT }, { "blok", 1.12, 0.26, 1.06, -0.2, 1.08, 0, BUT_C }, { "elipsa", 1.75, 0.95, 1.05, 0.2, -0.42, 0, BLOTO }, { "blok", 1.6, 0.22, 0.95, 0.16, -0.8, 0, BLOTO_C } })

	-- 8. kałuża: kręgi jeden w drugim jak po wrzuconym kamieniu, po bokach trzcina
	local kregi = {}
	for i, q in { { 3.3, SLIWKA }, { 3.12, BLOTO }, { 2.25, BLOTO_J }, { 2, BLOTO_C }, { 1.36, BLOTO_J }, { 1.12, BLOTO_C } } do
		kregi[i] = { "walec", 0.1, q[1] * 2, q[1] * 2, 0, 0.02 + i * 0.045, 0, q[2], 0, 0, 90 }
	end
	local KALUZA = K.przedmiot("kaluza_blota", K.razem({ kregi }, { K.zab(1.5, 0.44, 0.16, LISC, LISC_J), -2.9, 0, -1, 0, 0, 24 }, { K.zab(1.8, 0.44, 0.16, LISC_J, LISC), 2.5, 0, -1.6, 0, 0, -20 }, { K.zab(1.2, 0.4, 0.16, LISC, LISC_J), 3, 0, -1.3, 0, 0, -46 },
		{ { { "elipsa", 0.9, 0.4, 0.7, -3.2, 0.1, 1, BLOTO_C }, { "elipsa", 0.6, 0.34, 0.5, 3.1, 0.1, 1.2, BLOTO } } }))

	local function boczneBloto(fx, z: Vector3, s: number, ile: number, R: number)
		K.krag(fx, z, { KULA_S, KULKA }, { ile = ile, R = R * s, czas = 0.66, w = 1.05 * s, wys = 0.5 * s, rosnie = 0.06, znika = 0.24, losowo = 0.16, przed = 0.72, od = 8, do_ = 368, doWidza = true, ruch = function(wiek, i)
			return 0.52 + 0.68 * wybicie(wiek / 0.5), 0.9 * math.abs(math.sin(wiek * 8.5)) * math.exp(wiek * -3.4), CFrame.Angles(0, 0, wiek * (if i % 2 == 0 then 5 else -5))
		end })
	end

	Scenki.fala_blota = {
		-- grudy lecą na pięści bossa, za plecami kota rośnie fala; w chwili uderzenia wali się na niego
		start = function(fx, k)
			local s, T, z = k.s, math.max(0.5, k.czas), k.ziemia
			local uklad, znak = K.ukladCiosu(z, k.kier)
			K.zlatuja(fx, { GRUDA, KULKA }, function()
				return K.punktA(k.A, "Bron", 0.62)
			end, { ile = 7, R = 5.5, czas = T * 0.72, w = 1.3 })
			ruch(fx, T + 0.22, function(b)
				local rys = K.bryly(b, if znak < 0 then FALA else FALA_L)
				return function(wiek)
					local x = gladko((wiek - 0.1) / (T * 0.62))
					local wali = math.clamp((wiek - (T - 0.17)) / 0.22, 0, 1) ^ 2
					local wdech = gladko((wiek - T * 0.74) / 0.16) * (1 - wali)
					-- fala chlupie, przed uderzeniem odchyla się do tyłu, a potem rozlewa się na kota
					local cf = uklad * CFrame.new((1.3 + 1.6 * (1 - x) + 0.6 * wdech - 1.5 * wali) * s * znak, 0, -2.5 * s)
						* CFrame.Angles(0, 0, (math.sin(wiek * 8) * 0.03 * x - 0.14 * wdech + rad(20) * wali) * znak)
					rys(cf, s * 0.98 * (0.4 + 0.6 * x) * (1 - gladko((wiek - T - 0.05) / 0.16)), (0.3 + 0.7 * x + 0.05 * math.sin(wiek * 11) * x + 0.1 * wdech) * (1 - 0.62 * wali))
				end
			end)
			if k.unik then
				po(fx, T, function()
					boczneBloto(fx, z, s, 8, 2.8)
					K.rozrzut(fx, { GRUDA, PALKA, BUCIK, KULKA }, { p = z + V(0, 1.5 * s, 0), ile = 4, sila = 9, gora = 13, czas = 1, podloga = z.Y, w = 0.8 * s })
					K.pokaz(fx, KALUZA, { czas = 1.2, w = s * 0.7, cf = K.kuKamerze(z) * CFrame.new(0, 0.05, 0), rosnie = 0.2, znika = 0.3 })
					-- kula błota toczy się za kotem i ciągnie ogon
					ruch(fx, 0.85, function(b)
						local kula, og = K.bryly(b, KULA), { K.bryly(b, KULA_S), K.bryly(b, KULKA), K.bryly(b, KULKA) }
						return function(wiek, u)
							local function gdzie(t: number): CFrame
								return uklad * CFrame.new((-2.4 + 13 * t) * s * znak, 0, -2.4 * s)
							end
							local g = s * math.min(1, wiek / 0.08) * (1 - gladko((u - 0.75) / 0.25))
							kula(gdzie(wiek) * CFrame.new(0, 1.2 * g + 0.6 * math.abs(math.sin(wiek * 11)), 0) * CFrame.Angles(0, 0, wiek * -9 * znak), g * 0.95)
							for i, rys in og do
								rys(gdzie(math.max(0, wiek - 0.075 * i)) * CFrame.new(0, (0.7 - 0.14 * i) * g, 0), g * (1.1 - 0.2 * i))
							end
						end
					end)
				end)
			end
		end,

		trafienie = function(fx, k)
			local s, z, D = k.s, k.ziemia, k.D
			K.blysk(fx, D, K.hex(BLOTO_JJ), 0.08)
			-- łuk błota staje dookoła kota i zapada się w ziemię
			K.pokaz(fx, LUK, { czas = 0.52, w = s * 0.98, rosnie = 0.05, znika = 0, ruch = function(wiek)
				local opada = gladko((wiek - 0.3) / 0.22)
				return K.kuKamerze(z) * CFrame.new(0, (1.75 - 4.6 * opada) * s, -0.5 * s), 0.66 + 0.38 * wybicie(wiek / 0.16)
			end })
			po(fx, if k.krytyk then 0.32 else 0.03, function()
				boczneBloto(fx, z, s, if k.krytyk then 8 else 10, 3.3)
			end)
			-- cztery słupy błota strzelają po bokach
			po(fx, if k.krytyk then 0.38 else 0.17, function()
				for i, q in { { -2.3, 1, 7 }, { 2.4, 0.92, -8 }, { -4.1, 0.72, 15 }, { 4.2, 0.68, -16 } } do
					K.pokaz(fx, SLUP, { czas = 0.7, w = s * q[2], rosnie = 0, znika = 0, ruch = function(wiek)
						local t = wiek - 0.03 * (i - 1)
						local wys = sprezyscie(t / 0.2) * (1 - gladko((t - 0.42) / 0.22))
						return K.kuKamerze(z) * CFrame.new(q[1] * s, -0.2, -0.9 * s) * CFrame.Angles(0, 0, rad(q[3])), if t <= 0 or wys < 0.02 then 0 else 0.6 + 0.4 * math.min(wys, 1), math.max(wys, 0.05)
					end })
				end
			end)
			po(fx, if k.krytyk then 0.42 else 0.08, function()
				K.rozrzut(fx, { BUCIK, PALKA, GRUDA, TRZCINA, DESKA_P, GRUDA, PALKA, KULKA }, { p = z + V(0, 2.4 * s, 0), ile = if k.krytyk then 6 else 8, sila = 10, gora = 15, czas = 1.15, podloga = z.Y, w = 0.85 * s })
			end)
			po(fx, 0.62, function()
				K.pokaz(fx, KALUZA, { czas = 1.2, w = s * 0.94, rosnie = 0.2, znika = 0.3, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.05, 0), 1, nil, function(i)
						return if i <= 6 then 1 + 0.08 * math.sin(wiek * 9 - i // 2 * 2) * math.exp(wiek * -1.6) else 1
					end
				end })
			end)
		end,
	}

	------------------------------------------------------------------ stan: kleks błota z pałkami na głowie, nad nim krążą kulki
	local KLEKS = K.przedmiot("kleks_blota", K.razem({ {
		{ "elipsa", 2.5, 0.72, 2.2, 0.03, -0.12, -0.04, BLOTO_C }, { "elipsa", 2.3, 0.66, 2.1, -0.06, 0.02, 0.06, BLOTO }, { "elipsa", 1.75, 1.5, 1.6, 0.06, 0.36, -0.06, BLOTO }, { "elipsa", 1.35, 1.2, 1.2, -0.16, 0.6, 0.16, BLOTO_J }, { "elipsa", 0.56, 0.34, 0.4, -0.3, 1, 0.5, BLOTO_JJ },
		{ "elipsa", 0.44, 0.7, 0.34, 0.74, -0.24, 0.86, BLOTO }, { "elipsa", 0.4, 0.5, 0.32, -0.8, -0.2, 0.8, BLOTO }, { "elipsa", 0.9, 0.5, 0.9, 1, 0.02, 0.4, "#7F4A20", 0, 0, -14 }, { "elipsa", 0.8, 0.46, 0.8, -1.06, 0, 0.3, BLOTO_C, 0, 0, 16 },
	} }, { palka, -0.5, 0.6, -0.1, 0, 0, 30, 0.62 }, { palka, -0.14, 0.8, -0.1, 0, 0, 9, 0.72 }))
	Efekty.WYGLADY.kleks_blota = K.stan(KLEKS, {
		puls = 0.6, w = 0.86, gora = 1.02, tyl = 0.1, kiwa = 0.08, szczyt = 2.1, odpryski = { GRUDA, KULKA }, ile = 5,
		dodatki = function(b)
			local t = { K.bryly(b, KULKA), K.bryly(b, KULKA), K.bryly(b, KULKA) }
			return function(baza, wiek, puls, _, g)
				for i, rys in t do
					local a = wiek * 3 + i * 2.094
					rys(baza * CFrame.new(math.cos(a) * 1.35 * g, (1.15 + 0.12 * math.sin(wiek * 5 + i * 2)) * g, math.sin(a) * 1.1 * g), g * (0.62 + 0.18 * puls))
				end
			end
		end,
	})
end

function M.zarejestruj(Efekty, ScenkiWalki)
	zbuduj(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
