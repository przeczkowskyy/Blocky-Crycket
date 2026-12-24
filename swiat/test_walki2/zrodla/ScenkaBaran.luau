--[[
	ScenkaBaran — umiejętności Barana Dzwonnika (Bellhorn Ram, Góry) według arkuszy
	assets/refs/vfx_umiejetnosci/gory_bell_charge.jpg i gory_bell_slam.jpg (D-326). Jedna umiejętność = jedna funkcja niżej.

	  miazdzacy_cios         Bell Charge  kopyto szura śniegiem, baran rusza między dwiema zaspami, przed nim pędzą wielkie rogi ze
	                                      złotymi obręczami; po bokach kota rozwijają się dwa śnieżne zawijasy; rozbita zbroja =
	                                      powgniatany hełm, nad którym buja się dzwonek
	  ogluszajace_uderzenie  Bell Slam    złota kula buja się na łańcuchu, z góry spada wielki dzwon z kokardą, okrywa kota do pasa,
	                                      bije i odskakuje, potem spadają trzy obręcze jak sprężyna; ogłuszenie = dzwonek zamiast czapki

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	baran_dzwonnik = {
		miazdzacy_cios = { styl = "wrecz", smuga = false, wstrzas = 0.8, kamera = "boczny", zamach = 2, scenka = "szarza_rogow", stop = 0.09, nazwa = "Bell Charge", wyglady = { zdarcie_pancerza = "helm_z_dzwonkiem" } },
		ogluszajace_uderzenie = { styl = "wrecz", smuga = false, wstrzas = 0.9, kamera = "boczny", scenka = "wielki_dzwon", stop = 0.1, nazwa = "Bell Slam", wyglady = { ogluszenie = "dzwonek_zamiast_czapki" } },
	},
}
local rad = math.rad
local V = Vector3.new
-- barwy Gór z arkuszy: liliowy granit, śnieg z błękitem i liliowym cieniem, złoto, czerwony sznur
local GRAN, GRAN_J = "#866088", "#AA86AE"
local SNIEG = { "#EEF4FC", "#C2D2F4", "#E0C4EA" }
local ZLOTO, ZLOTO_J, ZLOTO_C = "#FA8020", "#FFA03C", "#BC5418"
local CZERW, CZERW_J = "#C2281C", "#EE4A36"
local PEKN = "#3A3048"

-- mały dzwonek z rozchylonym brzegiem (wysokość ok. 1,4, środek w połowie), 6 brył
local function dzwonek(w: number)
	return { { "walec", 0.2 * w, 1.34 * w, 1.34 * w, 0, -0.54 * w, 0, ZLOTO_J, 0, 0, 90 }, { "walec", 0.3 * w, 1.06 * w, 1.06 * w, 0, -0.34 * w, 0, ZLOTO, 0, 0, 90 }, { "walec", 0.6 * w, 0.84 * w, 0.84 * w, 0, -0.02 * w, 0, ZLOTO, 0, 0, 90 },
		{ "kula", 0.84 * w, 0.84 * w, 0.84 * w, 0, 0.28 * w, 0, ZLOTO_J }, { "kula", 0.4 * w, 0.4 * w, 0.4 * w, 0, -0.74 * w, 0, ZLOTO_C }, { "walec", 0.16 * w, 0.42 * w, 0.42 * w, 0, 0.78 * w, 0, ZLOTO_C, 0, 90, 0 } }
end

-- wspólne drobiazgi obu umiejętności
local function drobiazgi(K)
	return {
		GLAZ = K.przedmiot("glaz_granitu", { { "blok", 0.9, 0.8, 0.84, 0, 0, 0, GRAN, 12, 24, 8 }, { "blok", 0.66, 0.92, 0.7, 0.06, 0.04, 0.02, GRAN_J, 30, 50, 20 } }),
		KULA_SNIEGU = K.przedmiot("bryla_sniegu", { { "elipsa", 1.1, 0.9, 1, 0, 0, 0, SNIEG[1] }, { "elipsa", 0.7, 0.62, 0.7, 0.34, -0.12, 0.2, SNIEG[2] }, { "elipsa", 0.6, 0.6, 0.6, -0.36, -0.1, 0.14, SNIEG[3] } }),
		DZWONEK = K.przedmiot("maly_dzwonek", dzwonek(0.8)),
		OBRACZKA = K.przedmiot("zlota_obraczka", K.luk({ R = 0.5, szer = 0.2, gr = 0.26, n = 6, barwy = { ZLOTO, ZLOTO_J } })),
		RZEMYK = K.przedmiot("czerwony_rzemyk", { { "blok", 0.8, 0.12, 0.34, -0.3, 0, 0, CZERW_J, 0, 0, 24 }, { "blok", 0.7, 0.12, 0.34, 0.32, -0.02, 0, CZERW, 0, 0, -30 } }),
	}
end

------------------------------------------------------------------ BELL CHARGE
local function szarza(K, Scenki, Efekty, R)
	local ruch, po, gladko, sprezyscie = K.ruch, K.po, K.gladko, K.sprezyscie
	local STAL, STAL_J, STAL_C = "#7A7A98", "#AAA4BE", "#4C4A64"

	-- rogi jaśniejsze niż wełna barana, inaczej zlewają się z nim w jedną plamę
	local ROG, ROG_J, ROG_C = "#AE98BC", "#CBB6D4", "#8C789E"
	-- róg jak muszla ślimaka: gruby zwój od czoła górą na zewnątrz i do środka, czubek bliżej widza; trzy złote obręcze.
	-- Cienki i luźny wyglądał jak ramię robota.
	local prawy = {}
	do
		local pkt, krok = K.spirala(11, 0.42, 1.62, 1.28, 50)
		for i, q in pkt do
			local gr = 0.5 + 1.05 * q[4]
			prawy[i] = { "elipsa", krok * (1.7 + 1.1 * q[4]), gr, gr, q[1] + 2.75, q[2] - 0.2, 0.75 * (1 - q[4]), if q[2] > 0.55 then ROG_J elseif q[2] > -0.6 then ROG else ROG_C, 0, 0, q[3] }
		end
		for i, nr in { 5, 8, 10 } do
			local q = prawy[nr]
			table.insert(prawy, { "walec", 0.36, q[3] * 1.12, q[3] * 1.12, q[5], q[6], q[7], if i == 2 then ZLOTO else ZLOTO_J, 0, 0, q[11] })
		end
	end
	local ROGI = K.przedmiot("wielkie_rogi", K.razem({ prawy }, { K.lustro(prawy) }, { { { "elipsa", 2.9, 1.5, 1.5, 0, 0.5, 0, ROG }, { "elipsa", 1.7, 1.1, 1.3, 0, 0.1, 0.3, ROG_C } } }))

	-- śnieżny zawijas jak fala (lewy; ogon u góry od strony kota)
	local zaw = {}
	do
		local pkt, krok = K.spirala(15, 0.32, 2.3, -1.55, 258)
		for i, q in pkt do
			local gr = 0.5 + 1.15 * math.sin(math.pi * math.min(1, 0.12 + q[4] * 0.8))
			-- jasno u góry, błękitny i liliowy cień u dołu (kolory na zmianę wyglądałyby jak koraliki)
			zaw[i] = { "elipsa", krok * 2.4, gr, 0.95, q[1], q[2], 0, if q[2] < -1.3 then SNIEG[3] elseif q[2] < -0.2 then SNIEG[2] else SNIEG[1], 0, 0, q[3] }
		end
	end
	local ZAWIJASY = { K.przedmiot("zawijas_lewy", zaw), K.przedmiot("zawijas_prawy", K.lustro(zaw)) }

	local ZASPA = K.przedmiot("zaspa", { { "elipsa", 1.7, 1.3, 1.5, 0, 0.3, 0, SNIEG[1] } })
	local ZASPA_C = K.przedmiot("zaspa_w_cieniu", { { "elipsa", 1.5, 1, 1.4, 0, 0.24, 0, SNIEG[2] } })
	local SLAD_KOPYTA = K.przedmiot("slad_kopyta", { { "blok", 0.36, 0.12, 0.62, -0.2, 0, 0, "#AC88C2", 0, 12, 0 }, { "blok", 0.36, 0.12, 0.62, 0.2, 0, 0, "#AC88C2", 0, -12, 0 } })

	-- ślad: płat śniegu z dwoma wytłoczonymi zawijasami i pęknięciem między nimi
	local slad = { { "walec", 0.2, 4, 4, -1.75, 0, 0, SNIEG[1], 0, 0, 90 }, { "walec", 0.2, 4, 4, 1.75, 0, 0, SNIEG[1], 0, 0, 90 }, { "blok", 3.4, 0.2, 3.7, 0, -0.01, 0, SNIEG[1] },
		{ "blok", 0.36, 0.3, 1.5, -0.1, 0, -1.2, PEKN, 0, 24, 0 }, { "blok", 0.4, 0.3, 1.4, 0.06, 0, 0.1, PEKN, 0, -22, 0 }, { "blok", 0.32, 0.3, 1.4, -0.06, 0, 1.3, PEKN, 0, 20, 0 },
		{ "elipsa", 1.4, 0.8, 1.1, -3.2, 0.1, -1.4, SNIEG[2] }, { "elipsa", 1.2, 0.7, 1, 3.3, 0.1, 1.2, SNIEG[2] } }
	do
		local pkt, krok = K.spirala(9, 0.22, 1.35, 1.5, 40)
		for _, q in pkt do
			for _, bok in { 1, -1 } do
				table.insert(slad, { "blok", krok * 1.3, 0.28, 0.34, (q[1] + 1.8) * bok, 0, q[2], "#B48CD0", 0, q[3] * -bok, 0 })
			end
		end
	end
	local SLAD = K.przedmiot("slad_rogow", slad)

	Scenki.szarza_rogow = {
		start = function(fx, k)
			local A, D, T = k.A, k.D, math.max(0.5, k.czas)
			local z0, z = A:cfZiemi().Position, D:cfZiemi().Position
			local za = z + k.kier * 3.8 - K.przodKamery(z) * 2.6
			local meta = if k.unik then za else z
			local droga = (meta - z0) * V(1, 0, 1)
			local kier = if droga.Magnitude > 0.1 then droga.Unit else k.kier
			local wPoprzek = V(kier.Z, 0, kier.X * -1)
			-- dwa szurnięcia kopytem: śnieg i kamyki lecą do tyłu
			for _, t in { T * 0.3, T * 0.52 } do
				po(fx, t, function()
					K.rozrzut(fx, { R.KULA_SNIEGU, R.GLAZ, R.KULA_SNIEGU }, { p = A:cfZiemi().Position + kier * 2 + V(0, 0.5, 0), ile = 4, sila = 9, gora = 8, czas = 0.5, podloga = z.Y, w = 0.72, kier = kier * -1 })
				end)
			end
			-- zaspy wyrastają po obu stronach drogi za pędzącym baranem, między nimi ślady kopyt
			po(fx, math.max(0, T - 0.26), function()
				ruch(fx, 0.26 + 0.8, function(b)
					local l = {}
					local dl = math.max(droga.Magnitude - 1.6, 2)
					for i = 1, 7 do
						for _, bok in { 1, -1 } do
							table.insert(l, { rys = K.bryly(b, if (i + bok) % 2 == 0 then ZASPA else ZASPA_C), p = z0 + kier * (dl * (i - 0.4) / 7) + wPoprzek * (bok * (1.9 + K.r(-0.15, 0.15))), t = 0.03 * i, w = 1.15 - 0.07 * i, o = K.r(0, 3) })
						end
					end
					for i = 1, 4 do
						table.insert(l, { rys = K.bryly(b, SLAD_KOPYTA), p = z0 + kier * (dl * (i - 0.5) / 4) + wPoprzek * (if i % 2 == 0 then 0.55 else -0.55) + V(0, 0.07, 0), t = 0.05 * i, w = 1.2, slad = true })
					end
					return function(wiek)
						local opada = gladko((wiek - 0.8) / 0.24)
						for _, q in l do
							local g = sprezyscie((wiek - q.t) / 0.14) * (1 - opada)
							q.rys(CFrame.lookAt(q.p, q.p + kier) * CFrame.Angles(0, q.o or 0, 0), if wiek > q.t then q.w * g else 0)
						end
					end
				end)
			end)
			-- wielkie rogi pędzą przed łbem, obrócone trochę do widza
			local TR = math.min(0.3, T * 0.4)
			po(fx, T - TR, function()
				ruch(fx, TR + 0.16, function(b)
					local rys = K.bryly(b, ROGI)
					return function(wiek)
						local glowa = K.punktA(A, "Bron", 0.6)
						local cel = V(meta.X, z.Y + 2.4, meta.Z) - kier * (K.cialo(D) + 0.7)
						local u = math.min(1, wiek / TR)
						local p = glowa + (cel - glowa) * (0.35 + 0.65 * u * u) + V(0, 0.5 * (1 - u), 0)
						local _, zn = K.ukladCiosu(p, k.kier)
						local g = 1.02 * sprezyscie(wiek / 0.13) * (1 - gladko((wiek - TR - 0.02) / 0.13))
						rys(K.kuKamerze(p) * CFrame.Angles(0, rad(34 * zn), 0) * CFrame.Angles(rad(14 - 26 * u), 0, 0), g * 0.94)
					end
				end)
			end)
			if k.unik then
				po(fx, T, function()
					for i, bok in { -1, 1 } do
						K.pokaz(fx, ZAWIJASY[i], { czas = 0.75, w = 0.66, rosnie = 0.12, znika = 0.24, cf = K.kuKamerze(za + V(0, 1.6, 0)) * CFrame.new(bok * 2, 0, 0) })
					end
					K.rozrzut(fx, { R.KULA_SNIEGU, R.GLAZ }, { p = za + V(0, 1, 0), ile = 6, sila = 9, gora = 10, czas = 0.8, podloga = z.Y, w = 0.9 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 1), k.punkt, k.ziemia
			local ciala = K.cialo(k.D)
			K.blysk(fx, k.D, K.hex(SNIEG[2]), 0.1)
			-- po bokach rozwijają się dwa zawijasy śniegu, środek zostaje pusty
			local _, zn = K.ukladCiosu(p, k.kier)
			local TRWA = if k.konczy then 0.5 else 0.84
			for i, bok in { -1, 1 } do
				ruch(fx, TRWA, function(b)
					local rys = K.bryly(b, ZAWIJASY[i])
					-- zawijas po stronie barana stoi dalej i wyżej, żeby wystawał zza jego grzbietu
					local dalej = if bok * zn < 0 then 1 else 0
					local c = K.kuKamerze(V(p.X, z.Y + (2.7 + 0.7 * dalej) * s, p.Z)) * CFrame.new(bok * (ciala + (2.5 + 1.1 * dalej) * s), 0, -0.4 - 1.6 * dalej)
					return function(wiek)
						local konc = gladko((wiek - TRWA + 0.28) / 0.28)
						rys(c * CFrame.new(bok * 0.5 * konc, -1.6 * s * konc, 0) * CFrame.Angles(0, 0, bok * (0.75 * math.exp(wiek * -9) - 0.16 * konc)), s * (1 - konc), nil, function(j)
							return sprezyscie((wiek - 0.009 * j) / 0.1)
						end)
					end
				end)
			end
			-- odłamki granitu i złote obrączki rozchodzą się od celu wieńcem
			K.wachlarz(fx, { R.GLAZ, R.OBRACZKA, R.GLAZ }, { p = p, ile = if k.krytyk then 7 else 9, R0 = 1.5 * s, R1 = 4.6 * s, czas = 0.5, w = 1.12 * s, blizej = 0.6, obrot = 160 })
			po(fx, if k.krytyk then 0.4 else 0.1, function()
				K.rozrzut(fx, { R.KULA_SNIEGU, R.GLAZ, R.DZWONEK, R.KULA_SNIEGU, R.RZEMYK, R.OBRACZKA }, { p = p, ile = if k.krytyk then 4 else 6, sila = 11, gora = 14, czas = 1, podloga = z.Y, w = s })
			end)
			po(fx, 0.5, function()
				K.pokaz(fx, SLAD, { czas = 1.35, w = math.max(0.86 * s, (ciala + 1.7) / 3.6), rosnie = 0.16, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0.3) })
			end)
		end,
	}

	-- stan: zdarcie pancerza = hełm z wgnieceniami po jednej stronie (po obu wyglądałyby jak oczy), nad nim buja się dzwonek na rzemyku
	local HELM = K.przedmiot("helm_z_dzwonkiem", K.razem({ { { "kula", 2.3, 2.3, 2.3, 0, 0.6, 0, STAL }, { "walec", 0.32, 2.56, 2.56, 0, 0.36, 0, STAL_C, 0, 0, 90 }, { "blok", 0.24, 1, 1.1, -1.14, -0.24, 0.2, STAL }, { "blok", 0.24, 1, 1.1, 1.14, -0.24, 0.2, STAL_C },
		-- wgniecenia leżą prawie równo z hełmem (wystające wyglądają jak guzy)
		{ "elipsa", 0.86, 0.76, 0.5, -0.5, 0.98, 0.7, STAL_C }, { "elipsa", 0.56, 0.5, 0.4, -0.84, 0.66, 0.54, STAL_C } }, 0, 0, 0, 0, 0, -8 },
		{ K.luk({ R = 1.18, szer = 0.24, gr = 0.4, n = 5, od = 10, do_ = 158, barwy = { STAL_J } }), 0.1, 0.6, 0, 0, 90, -8 }))
	local WISZACY = K.przedmiot("dzwonek_na_rzemyku", K.razem({ dzwonek(0.9), 0, -1.5, 0 }, { K.luk({ R = 0.62, szer = 0.2, gr = 0.3, n = 7, od = -70, do_ = 250, barwy = { CZERW_J, CZERW } }), 0, -0.2, 0 }))
	Efekty.WYGLADY.helm_z_dzwonkiem = K.stan(HELM, {
		puls = 0.5, w = 0.92, gora = 0.36, tyl = 0.05, kiwa = 0.05, szczyt = 3.4, odpryski = { R.KULA_SNIEGU, R.OBRACZKA }, ile = 4,
		dodatki = function(b)
			local rys = K.bryly(b, WISZACY)
			return function(baza, wiek, puls, _, g)
				rys(baza * CFrame.new(0.3 * g, 3 * g, 0) * CFrame.Angles(0, 0, (0.4 + 0.3 * puls) * math.sin(wiek * (5 + 5 * puls))), 0.72 * g)
			end
		end,
	})
end

------------------------------------------------------------------ BELL SLAM
local function dzwon(K, Scenki, Efekty, R)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie

	-- wielki dzwon (dolny brzeg w y = 0, wysokość ok. 4,4) z czerwoną kokardą
	-- dół rozszerzają skośne ścianki od strony widza (stos krążków wyglądał jak schody, a dzwon i tak stoi zawsze przodem)
	local dzw = { { "walec", 0.44, 4.6, 4.6, 0, 0.22, 0, ZLOTO_J, 0, 0, 90 }, { "walec", 1, 2.8, 2.8, 0, 2.3, 0, ZLOTO, 0, 0, 90 }, { "walec", 0.3, 3.24, 3.24, 0, 1.96, 0, ZLOTO_J, 0, 0, 90 },
		{ "kula", 2.8, 2.8, 2.8, 0, 2.7, 0, ZLOTO }, { "elipsa", 0.6, 1.5, 0.5, -0.66, 2.7, 1.12, "#FFB866", 0, 0, 5 }, { "walec", 0.2, 3.7, 3.7, 0, -0.02, 0, "#6A3320", 0, 0, 90 }, { "kula", 1.2, 1.2, 1.2, 0, -0.3, 0, ZLOTO_J }, { "walec", 0.4, 1, 1, 0, 4.1, 0, ZLOTO_C, 0, 90, 0 },
		{ "elipsa", 1.5, 1, 0.8, -0.9, 4, 0.5, CZERW_J, 0, 0, -22 }, { "elipsa", 1.5, 1, 0.8, 0.9, 4, 0.5, CZERW, 0, 0, 22 }, { "kula", 0.7, 0.7, 0.7, 0, 3.9, 0.7, CZERW_J }, { "blok", 0.46, 1.2, 0.24, -0.5, 3.2, 1.3, CZERW, -20, 0, -22 }, { "blok", 0.46, 1.2, 0.24, 0.5, 3.2, 1.3, CZERW_J, -20, 0, 22 } }
	for i = -3, 3 do
		local a = rad(30 * i)
		table.insert(dzw, { "blok", 1.12, 1.74, 0.4, math.sin(a) * 1.6, 1.2, math.cos(a) * 1.6, if i < -1 then ZLOTO_J elseif i < 2 then ZLOTO else "#DC6C1C", rot = CFrame.Angles(0, a, 0) * CFrame.Angles(rad(-22), 0, 0) })
	end
	local DZWON = K.przedmiot("wielki_dzwon", dzw)
	-- złota obręcz o promieniu 1 (leży płasko)
	local OBRECZ = K.przedmiot("obrecz_dzwonu", K.razem({ K.luk({ R = 1, szer = 0.17, gr = 0.16, n = 10, barwy = { ZLOTO, ZLOTO_J } }), 0, 0, 0, 90, 0, 0 }))
	-- wahadło: kula na trzech ogniwach (zawieszona w 0, 0, 0)
	local WAHADLO = K.przedmiot("wahadlo", { { "kula", 1.8, 1.8, 1.8, 0, -2.5, 0, ZLOTO }, { "elipsa", 0.8, 0.8, 1.1, -0.36, -2.2, 0.5, ZLOTO_J }, { "walec", 0.24, 0.6, 0.6, 0, -0.2, 0, ZLOTO_C, 0, 90, 0 }, { "blok", 0.24, 0.62, 0.5, 0, -0.66, 0, ZLOTO_J }, { "walec", 0.24, 0.6, 0.6, 0, -1.14, 0, ZLOTO_C, 0, 90, 0 }, { "blok", 0.3, 0.5, 0.4, 0, -1.54, 0, ZLOTO_J } })
	local function drgania(R1: number, gr: number)
		return K.luk({ R = R1, szer = 0.32 * gr, gr = 0.36, n = 3, od = -34, do_ = 34, barwy = { "#FFDCB0", ZLOTO_J } })
	end
	local pol = K.razem({ drgania(1.7, 1) }, { drgania(2.5, 1.2) })
	local DRGANIA = K.przedmiot("luki_drgan", K.razem({ pol }, { K.lustro(pol) }))
	-- łuk zamachu z czterema dzwonkami
	local luk = { { K.luk({ R = 4, szer = 1.3, gr = 0.46, n = 8, od = 20, do_ = 150, barwy = { ZLOTO_J }, ostro = true }) }, { K.luk({ R = 3.62, szer = 0.6, gr = 0.54, n = 7, od = 26, do_ = 144, barwy = { ZLOTO }, ostro = true }) } }
	for i = 1, 3 do
		local a = rad(8 + 38 * i)
		table.insert(luk, { { { "walec", 0.22, 1.5, 1.5, 0, -0.36, 0, ZLOTO_J, 0, 0, 90 }, { "walec", 0.28, 1.2, 1.2, 0, -0.14, 0, ZLOTO, 0, 0, 90 }, { "elipsa", 1.04, 0.96, 1.04, 0, 0.06, 0, ZLOTO }, { "kula", 0.44, 0.44, 0.44, 0, -0.54, 0, ZLOTO_C } }, math.cos(a) * 4.8, math.sin(a) * 4.8, 0.1, 0, 0, math.deg(a) - 90 + 16 * (i - 2) })
	end
	local LUK = K.przedmiot("luk_z_dzwonkami", K.razem(table.unpack(luk)))
	-- drobiazgi i ślad: złoty gong z trzema stopniami, na brzegu śnieg
	local KULKA = K.przedmiot("zlota_kulka", { { "kula", 0.8, 0.8, 0.8, 0, 0, 0, ZLOTO } })
	local OKRUCH = K.przedmiot("okruch_brzegu", K.luk({ R = 1, szer = 0.5, gr = 0.4, n = 3, od = 20, do_ = 110, barwy = { ZLOTO_J, ZLOTO } }))
	local GONG = K.przedmiot("gong", { { "walec", 0.24, 6.4, 6.4, 0, 0, 0, ZLOTO_C, 0, 0, 90 }, { "walec", 0.32, 5.8, 5.8, 0, 0, 0, ZLOTO_J, 0, 0, 90 }, { "walec", 0.38, 4.5, 4.5, 0, 0, 0, ZLOTO_C, 0, 0, 90 }, { "walec", 0.44, 4, 4, 0, 0, 0, ZLOTO, 0, 0, 90 }, { "walec", 0.5, 2.7, 2.7, 0, 0, 0, ZLOTO_C, 0, 0, 90 },
		{ "walec", 0.56, 2.2, 2.2, 0, 0, 0, ZLOTO_J, 0, 0, 90 }, { "elipsa", 1.9, 0.8, 1.5, -2.7, 0.1, 1.2, SNIEG[1] }, { "elipsa", 1.6, 0.7, 1.3, 2.7, 0.1, 1.3, SNIEG[2] }, { "elipsa", 1.5, 0.7, 1.3, 1.6, 0.1, -2.6, SNIEG[1] } })

	--[[ Dzwon spada z brzegiem na wysokości `y` (kot wystaje spod niego od pasa w dół), drży i bije, po `BIJE` s podskakuje, przechyla
		się i znika: pyszczek kota widać od ok. 0,3 s. Potem z góry zjeżdżają trzy obręcze i układają się wokół nóg jak sprężyna. ]]
	local function bije(fx, k, gdzie: () -> Vector3, y: number, promien: number, w: number, krotko: boolean?)
		local BIJE = if krotko then 0.1 else 0.2
		ruch(fx, BIJE + 0.26, function(b)
			local rys, drg = K.bryly(b, DZWON), K.bryly(b, DRGANIA)
			return function(wiek)
				local c = K.kuKamerze(gdzie()) * CFrame.new(0, 0, -0.1)
				local v = math.clamp((wiek - BIJE) / 0.26, 0, 1)
				local konc = gladko((v - 0.45) / 0.55)
				local _, zn = K.ukladCiosu(k.punkt, k.kier)
				local buja = 0.1 * math.sin(wiek * 62) * (1 - v) + zn * (0.22 * math.sin(math.min(wiek / 0.3, 1) * math.pi) - 0.62 * v)
				local sy = 0.82 - 0.3 * math.exp(wiek * -18)
				local miejsce = c * CFrame.new(zn * -1.6 * v, y + 4 * w * v * (1.5 - 0.5 * v), 0)
				rys(miejsce * CFrame.new(0, 2 * w, 0) * CFrame.Angles(0, 0, buja * -1) * CFrame.new(0, -2 * w, 0), w * (1 - konc), sy)
				drg(c * CFrame.new(0, y + 1.5 * w, 0.4), 1.24 * w * sprezyscie(wiek / 0.07) * (1 - gladko((v - 0.2) / 0.5)) * (1 + 0.16 * math.sin(wiek * 46)))
			end
		end)
		-- Karol 24.12.2026 (zadanie: za duże efekty): dwie obręcze zamiast trzech — górna zasłaniała kotu tułów i pyszczek
		for i = 2, 3 do
			local czas = (if krotko then 0.34 else 0.8) - 0.04 * i
			po(fx, BIJE + 0.02 + 0.06 * i, function()
				ruch(fx, czas, function(b)
					local rys = K.bryly(b, OBRECZ)
					return function(wiek)
						local spada = math.min(1, (wiek / 0.17) ^ 2)
						local dol = 0.3 + 0.92 * (3 - i) * (1 + 0.24 * math.exp((wiek - 0.17) * -7) * math.sin((wiek - 0.17) * 30) * spada)
						local h = 7 * (1 - spada) + dol * spada
						local rr = promien * (0.62 + (0.38 - 0.05 * i) * spada)
						rys(K.kuKamerze(gdzie()) * CFrame.new(0, h, 0) * CFrame.Angles(0, wiek * 1.2, 0), rr * sprezyscie(wiek / 0.08) * (1 - gladko((wiek - czas + 0.16) / 0.16)))
					end
				end)
			end)
		end
	end

	-- wielkość dzwonu i wysokość jego brzegu: zakrywa cel od pasa w górę (głowa z uszami mieści się w środku) i nie wchodzi pod
	-- paski życia
	local function miaraDzwonu(D): (number, number)
		local h = K.wzrostCelu(D)
		return math.clamp(h * 0.225, 0.95, 1.7), h * 0.3
	end
	-- miejsce na ziemi pod głową celu (odrzut przechyla kota, a dzwon ma na niej zostać)
	local function podGlowa(D): Vector3
		local z = D:cfZiemi().Position
		local g = D.model and D.model:FindFirstChild("Head")
		return if g then V(g.Position.X, z.Y, g.Position.Z) else z
	end

	Scenki.wielki_dzwon = {
		start = function(fx, k)
			local A, D, T = k.A, k.D, math.max(0.5, k.czas)
			local z = D:cfZiemi().Position
			local za = z + k.kier * 3.8 - K.przodKamery(z) * 2.4
			-- zbieranie: złota kula buja się jak wahadło przed piersią barana, po bokach drgania
			ruch(fx, T * 0.72, function(b)
				local rys, drg = K.bryly(b, WAHADLO), K.bryly(b, DRGANIA)
				return function(wiek, u)
					local c = K.kuKamerze(A:cfZiemi().Position + V(0, A.wpis.wysokosc * 0.98, 0)) * CFrame.new(0, 1, 3.4)
					local g = 1.22 * sprezyscie(u / 0.2) * (1 - gladko((u - 0.86) / 0.14))
					local kat = 0.62 * math.sin(wiek * 13)
					rys(c * CFrame.Angles(0, 0, kat), g)
					drg(c * CFrame.new(math.sin(kat) * 2.5 * g, -2.5 * g, 0.1), g * (0.72 + 0.2 * math.sin(wiek * 26)))
				end
			end)
			-- łeb wali w dół: od góry w stronę kota rysuje się łuk z dzwonkami
			po(fx, math.max(0, T - 0.2), function()
				ruch(fx, 0.34, function(b)
					local rys = K.bryly(b, LUK)
					local _, zn = K.ukladCiosu(z, k.kier)
					return function(wiek)
						local c = K.kuKamerze(A:cfZiemi().Position + V(0, 1.2, 0)) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0)
						local u = wiek / 0.2
						rys(c * CFrame.new(0, 0, (if zn < 0 then -1 else 1) * 1.6) * CFrame.Angles(0, 0, rad(-48)), 0.96, nil, function(i)
							-- łuk (8 brył) i jego cień (7) od końca do początku, potem trzy dzwonki po 4 bryły
							local gdzie = if i <= 8 then (8 - i) / 8 elseif i <= 15 then (15 - i) / 7 else (2 - (i - 16) // 4) / 3 + 0.1
							return sprezyscie((u - 0.7 * gdzie) / 0.35) * (1 - gladko((wiek - 0.2 - 0.06 * gdzie) / 0.08))
						end)
					end
				end)
			end)
			-- wielki dzwon spada z góry prosto na głowę
			local LOT = 0.26
			local w, y = miaraDzwonu(D)
			po(fx, math.max(0, T - LOT), function()
				ruch(fx, LOT, function(b)
					local rys = K.bryly(b, DZWON)
					return function(_, u)
						local c = K.kuKamerze(if k.unik then za else podGlowa(D)) * CFrame.new(0, 0, -0.1)
						rys(c * CFrame.new(0, (if k.unik then 0.2 else y) + 11 * (1 - u * u), 0) * CFrame.Angles(0, 0, rad(18) * (1 - u)), (if k.unik then 0.8 else w) * math.min(1, u * 5), 0.96)
					end
				end)
			end)
			if k.unik then
				po(fx, T, function()
					bije(fx, k, function()
						return za
					end, 0.2, 2.3, 0.8, true)
					K.rozrzut(fx, { R.KULA_SNIEGU, KULKA }, { p = za + V(0, 0.6, 0), ile = 5, sila = 9, gora = 9, czas = 0.8, podloga = z.Y, w = 0.9 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 1), k.punkt, k.ziemia
			local R1 = K.cialo(k.D) + 1.1 * s
			K.blysk(fx, k.D, K.hex(ZLOTO_J), 0.1)
			local w, y = miaraDzwonu(k.D)
			bije(fx, k, function()
				return podGlowa(k.D)
			end, y, R1, w, k.konczy)
			-- wokół podskakują bryły śniegu
			po(fx, 0.1, function()
				K.krag(fx, z, { R.KULA_SNIEGU }, { ile = if k.krytyk then 5 else 7, R = R1 + 0.9 * s, od = 20, do_ = 330, czas = if k.konczy then 0.45 else 0.8, w = 1.1 * s, rosnie = 0.1, znika = 0.24, losowo = 0.2, przed = 0.7, ruch = function(wiek, i)
					return 1 + 0.16 * wiek, 0.3 + 1.9 * math.abs(math.sin(math.min(wiek * 5.4 + (i % 3) * 0.3, math.pi))), CFrame.Angles(wiek * 2, 0, wiek * 1.4), 1
				end })
			end)
			po(fx, if k.krytyk then 0.42 else 0.14, function()
				K.rozrzut(fx, { R.DZWONEK, OKRUCH, KULKA, R.RZEMYK, OKRUCH }, { p = p, ile = if k.krytyk then 4 else 6, sila = 11, gora = 13, czas = 0.95, podloga = z.Y, w = s })
			end)
			po(fx, if k.konczy then 0.36 else 0.5, function()
				K.pokaz(fx, GONG, { czas = 1.35, w = (R1 + 0.7) / 3.2, rosnie = 0.16, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0) })
			end)
		end,
	}

	-- stan: ogłuszenie = przekrzywiony dzwonek zamiast czapki, po bokach drgania
	local CZAPKA = K.przedmiot("dzwonek_zamiast_czapki", K.razem({ { { "walec", 0.46, 2.9, 2.9, 0, 0.24, 0, ZLOTO_J, 0, 0, 90 }, { "walec", 0.4, 2.5, 2.5, 0, 0.62, 0, ZLOTO_C, 0, 0, 90 }, { "walec", 0.9, 2.1, 2.1, 0, 1.2, 0, ZLOTO, 0, 0, 90 }, { "elipsa", 2.1, 1.6, 2.1, 0, 1.6, 0, ZLOTO_J }, { "walec", 0.34, 0.8, 0.8, 0, 2.5, 0, ZLOTO_C, 0, 90, 0 }, { "elipsa", 0.8, 0.7, 0.5, 0.5, 1.4, 0.84, ZLOTO_C } }, 0, 0, 0, 0, 0, -13 }))
	Efekty.WYGLADY.dzwonek_zamiast_czapki = K.stan(CZAPKA, {
		puls = 0.7, w = 0.84, gora = 0.5, tyl = 0.05, kiwa = 0.16, szczyt = 2.7, odpryski = { KULKA, OKRUCH }, ile = 4,
		dodatki = function(b)
			local rys = K.bryly(b, DRGANIA)
			return function(baza, wiek, puls, _, g)
				local bicie = math.abs(math.sin(wiek * (4.4 + 3 * puls)))
				rys(baza * CFrame.new(0, 1.3 * g, 0.2), g * (0.74 + 0.2 * bicie), nil, function(i)
					-- na zmianę: bliższe i dalsze łuki
					return if (i - 1) % 6 < 3 then 1 - 0.5 * bicie else 0.5 + 0.5 * bicie
				end)
			end
		end,
	})
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	local K, Scenki = ScenkiWalki.narzedzia, ScenkiWalki.SCENKI
	local R = drobiazgi(K)
	szarza(K, Scenki, Efekty3D, R)
	dzwon(K, Scenki, Efekty3D, R)
end

return M
