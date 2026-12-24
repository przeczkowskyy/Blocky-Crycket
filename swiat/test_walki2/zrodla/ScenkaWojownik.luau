--[[
	ScenkaWojownik — umiejętności Wojownika według arkuszy assets/refs/vfx_umiejetnosci/gracz_*.jpg (D-326).
	Jedna umiejętność = jedna funkcja niżej (przedmioty z arkusza, scenka, ozdoba stanu).

	  ciecie          Mighty Slash   złoty sierp wylatuje z miecza, przelatuje przez wroga i przecina głaz za nim
	  miazdzacy_cios  Crushing Blow  spada kowadło, blachy pancerza lecą na boki, na ziemi zostaje odcisk kowadła
	  dzikie_pazury   Wild Claws     dwie wielkie łapy drapią wroga z obu stron, zostają trzy krwawiące szramy
	  cios_tarcza     Shield Bash    wielka tarcza z kocią łapą taranuje wroga, na głowie rośnie mu różowy guz
	  kamienna_skora  Stone Skin     głazy wyrywają się z ziemi, krążą i zatrzaskują w zbroję; potem pas głazów, który odbija ciosy
	  ostrze_niebios  SKY BLADE      nad wrogiem otwierają się chmury i spada skrzydlaty miecz, za nim sześć mniejszych
	  mlot_swiatla    SUN HAMMER     młot z cegieł światła wbija wroga w ziemię jak gwóźdź

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	wojownik = {
		ciecie = { styl = "wrecz", wstrzas = 0.5, kamera = "zaBroniacym", scenka = "zloty_sierp", stop = 0.09 },
		miazdzacy_cios = { styl = "wrecz", wstrzas = 0.8, kamera = "boczny", zamach = 3.5, scenka = "kowadlo", stop = 0.1, wyglady = { zdarcie_pancerza = "zgniotka" } },
		dzikie_pazury = { styl = "wrecz", wstrzas = 0.55, kamera = "zaBroniacym", scenka = "wielkie_lapy", stop = 0.08, wyglady = { krwawienie = "szramy" } },
		cios_tarcza = { styl = "wrecz", wstrzas = 0.7, kamera = "boczny", scenka = "taran_tarczy", stop = 0.1, wyglady = { ogluszenie = "guz" } },
		kamienna_skora = { styl = "na_siebie", aura = "kamien", scenka = "kamienna_zbroja", wstrzas = 0.3, odPrzodu = 50, wyglady = { kamienna_skora = "kamienny_pas" } },
		ostrze_niebios = { styl = "wrecz", wstrzas = 1, kamera = "boczny", zamach = 5, scenka = "miecz_z_nieba", dzwiekUderzenia = "krytyk", stop = 0.12, wyglady = { zdarcie_pancerza = "przeciety_puklerz" } },
		mlot_swiatla = { styl = "wrecz", wstrzas = 1, kamera = "boczny", zamach = 5, scenka = "sloneczny_mlot", dzwiekUderzenia = "krytyk", stop = 0.12, wyglady = { ogluszenie = "mloteczki" } },
	},
}
local rad = math.rad
local V = Vector3.new

------------------------------------------------------------------ MIGHTY SLASH
local function ciecie(K, Scenki)
	local BIEL, ZOLTY, ZLOTO, POMARANCZ, CZERWIEN = "#FFFBE2", "#FFE25E", "#FFBE30", "#F4811E", "#A3261F"
	local SKALA, SKALA_JASNA, SKALA_CIEMNA = "#8E8272", "#AEA18E", "#6A5F55"

	-- sierp: ciemny grzbiet, pomarańczowe ciało, żółć i biała krawędź tnąca z przodu (wypukłością w stronę lotu)
	local function sierp(R: number, szer: number, n: number, od: number, do_: number)
		local function warstwa(x: number, gr: number, barwy, neon: boolean?)
			return { K.luk({ R = R, szer = szer * x, gr = gr, n = n, od = od, do_ = do_, ostro = true, barwy = barwy, neon = neon }) }
		end
		-- ostre końce: trójkąty przedłużają łuk po stycznej
		local function koniec(kat: number, zn: number)
			local a = rad(kat)
			return { K.zab(1.25, 0.62, 0.7, ZOLTY, ZLOTO, true), math.cos(a) * (R - 0.3), math.sin(a) * (R - 0.3), 0, 0, 0, if zn > 0 then kat else kat - 180 }
		end
		return K.razem(warstwa(1, 0.5, { CZERWIEN }), warstwa(0.78, 0.62, { POMARANCZ }, true), warstwa(0.5, 0.74, { ZOLTY }, true), warstwa(0.22, 0.86, { BIEL }, true), koniec(do_, 1), koniec(od, -1))
	end
	local SIERP = K.przedmiot("sierp", sierp(3, 1.9, 7, -112, 112))

	-- łuk za mieczem: cienki za głową, szeroki z przodu; barwy jak na arkuszu
	local LUK = 9
	local zamach = {}
	for w, q in { { 1, 0.4, CZERWIEN }, { 0.74, 0.52, POMARANCZ, true }, { 0.46, 0.64, ZOLTY, true }, { 0.2, 0.76, BIEL, true } } do
		for i = 1, LUK do
			local s = (i - 0.5) / LUK
			local kat = -150 + 182 * s
			local szer = (0.35 + 1.75 * s) * q[1]
			zamach[(w - 1) * LUK + i] = { "blok", szer, 2.2, q[2], math.cos(rad(kat)) * (6.2 - szer / 2), math.sin(rad(kat)) * (6.2 - szer / 2), 0, q[3], 0, 0, kat, neon = q[4] }
		end
	end
	local ZAMACH = K.przedmiot("luk_miecza", zamach)

	-- świetlny sztych na mieczu i złote kostki
	local SZTYCH = K.przedmiot("sztych", K.razem({ K.romb(3.5, 1.25, 0.3, ZLOTO, POMARANCZ, 0.68, true) }, { K.romb(2.7, 0.8, 0.44, BIEL, ZOLTY, 0.68, true), 0, 0.05, 0 }))
	local KOSTKA = K.przedmiot("kostka", { { "blok", 0.46, 0.46, 0.46, 0, 0, 0, ZLOTO, 0, 20, 10, neon = true }, { "blok", 0.3, 0.3, 0.5, -0.06, 0.06, 0.03, BIEL, 0, 20, 10, neon = true } })

	-- ślad cięcia: długi romb, biały w środku
	local CIECIE = K.przedmiot("ciecie", K.razem({ K.romb(7.4, 1.25, 0.3, POMARANCZ, ZLOTO, 0.5, true) }, { K.romb(6, 0.6, 0.46, BIEL, ZOLTY, 0.5, true) }))
	local KLIN = K.przedmiot("klin", K.zab(1.15, 0.8, 0.42, ZLOTO, POMARANCZ, true))

	-- głaz przecięty na pół: połówki z cięciem w y = 0
	local function polowa(zn: number)
		return {
			{ "blok", 2.7, 0.85, 2.05, 0, 0.42 * zn, 0, if zn > 0 then SKALA_JASNA else SKALA, 0, 12, 0 },
			{ "blok", 2, 0.86, 2.6, 0, 0.42 * zn, 0, SKALA, 0, 52, 0 },
			{ "blok", 1.75, 0.62, 1.7, 0.05, 1.08 * zn, 0, if zn > 0 then SKALA_JASNA else SKALA_CIEMNA, 0, 34, 0 },
			{ "walec", 0.12, 2.3, 2.3, 0, 0.02 * zn, 0, ZOLTY, 0, 0, 90, neon = true },
		}
	end
	local GLAZ_GORA = K.przedmiot("glaz_gora", polowa(1))
	local GLAZ_DOL = K.przedmiot("glaz_dol", polowa(-1))
	local caly = {}
	for i = 1, 3 do
		caly[i], caly[i + 3] = polowa(1)[i], polowa(-1)[i]
	end
	local GLAZ = K.przedmiot("glaz_caly", caly)

	-- rozcięta ziemia (płasko, wzdłuż +X): żarząca się szczelina i odchylone płyty po obu stronach
	-- z przodu płyty są niskie, z tyłu wysokie, z rozżarzonym brzegiem: kamera patrzy nisko i inaczej nie byłoby widać żaru
	local szczelina = { { "blok", 8.6, 0.12, 1.5, 0, 0, 0.1, ZLOTO, neon = true }, { "blok", 8, 0.18, 0.5, 0.1, 0, 0.25, "#7A2F14" }, { "blok", 8.2, 0.5, 0.16, 0, 0.2, -0.62, ZOLTY, neon = true } }
	for i, q in { { -2.9, 1.7, 14 }, { -0.7, 2.2, -8 }, { 1.7, 1.9, 9 }, { 3.6, 1.3, -14 } } do
		table.insert(szczelina, { "blok", q[2], 0.22, 0.9, q[1], 0, 1.3, if i % 2 == 0 then SKALA_JASNA else SKALA, 6, q[3], 0 })
		table.insert(szczelina, { "blok", q[2] * 0.95, 0.75, 0.9, q[1] + 0.35, 0.3, -1.15, if i % 2 == 0 then SKALA else SKALA_JASNA, 16, q[3] * -0.6, 0 })
	end
	local SZCZELINA = K.przedmiot("szczelina", szczelina)

	-- drobiazgi
	local SIERPIK = K.przedmiot("sierpik", K.luk({ R = 0.5, szer = 0.32, gr = 0.26, n = 5, od = 20, do_ = 230, ostro = true, barwy = { ZOLTY, ZLOTO }, neon = true }))
	local KAMYK = K.przedmiot("kamyk", { { "blok", 0.55, 0.45, 0.5, 0, 0, 0, SKALA, 10, 25, 20 }, { "blok", 0.4, 0.42, 0.42, 0.1, 0.1, 0.05, SKALA_JASNA, 30, 0, -25 } })

	-- sierp leci z miecza przez wroga; po drodze rozcina ziemię i głaz, który wyrósł za wrogiem
	local function lot(fx, k, opoz: number, kat: number)
		K.po(fx, opoz, function()
			local s = k.s
			local c, zn = K.ukladCiosu(k.punkt, k.kier)
			local dal = 7.6 * s
			K.pokaz(fx, SIERP, { czas = 0.4, w = s, rosnie = 0, znika = 0, ruch = function(wiek)
				local u = wiek / 0.4
				local x = -1.6 * s + dal * u ^ 0.85
				return c * CFrame.new(x * zn, 0, 2.3) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0) * CFrame.Angles(0, 0, rad(kat)), (0.72 + 0.5 * math.min(1, u * 3)) * (1 - K.gladko((u - 0.72) / 0.28)), 1 + 0.25 * u
			end })
		end)
	end
	local GLAZ_X = 5.4
	local function miejsceGlazu(k)
		local z = k.D:cfZiemi().Position
		local c, zn = K.ukladCiosu(z, k.kier)
		return c, zn, c * CFrame.new((K.promienPostaci(k.D) + 2.6) * zn, 1.55 * k.s, 0.4)
	end
	local function rozcina(fx, k)
		local s = k.s
		local c, zn, g = miejsceGlazu(k)
		K.pokaz(fx, SZCZELINA, { czas = 1.5, w = s, cf = c * CFrame.new(2 * s * zn, 0.1, K.promienPostaci(k.D) * 0.5 + 0.5), rosnie = 0.1, znika = 0.3 })
		-- połówki: górna zjeżdża po cięciu i spada
		local skos = CFrame.Angles(0, 0, rad(-17 * zn))
		K.pokaz(fx, GLAZ_DOL, { czas = 1.45, w = s, cf = g * skos, rosnie = 0, znika = 0.25 })
		K.pokaz(fx, GLAZ_GORA, { czas = 1.45, w = s, rosnie = 0, znika = 0.25, ruch = function(wiek)
			local x = math.max(0, wiek - 0.22)
			local zjazd = math.min(2.3, 5.2 * x * x)
			return g * skos * CFrame.new(zjazd * s * zn, (0.12 - math.max(0, zjazd - 1.3) * 0.75) * s, 0.02) * CFrame.Angles(0, 0, rad(-34 * zn) * math.clamp((zjazd - 1.1) / 1.2, 0, 1)), 1
		end })
	end

	Scenki.zloty_sierp = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local function bron()
				return K.punktA(A, "Bron", 0.8)
			end
			local _, zn = K.ukladCiosu(k.ziemia, k.kier)
			K.zlatuja(fx, { KOSTKA }, bron, { ile = 7, R = 2.6, czas = T - 0.16, w = 1.15, z = 0.8 })
			K.pokaz(fx, SZTYCH, { czas = T - 0.12, rosnie = 0, znika = 0.1, ruch = function(wiek, u)
				return K.kuKamerze(bron()) * CFrame.new(0, 0, 0.5) * CFrame.Angles(0, 0, rad(-38 * zn)) * CFrame.new(0, 0.7, 0), K.gladko(u / 0.55) * (1 + 0.07 * math.sin(wiek * 30))
			end })
			K.po(fx, math.max(0, k.czas - k.doskok), function()
				K.kurz(fx, A:cfZiemi().Position, k.kier * -1, 6, 1, 7)
			end)
			-- głaz wyrasta z ziemi za wrogiem, zanim padnie cios
			K.po(fx, T * 0.42, function()
				local _, _, g = miejsceGlazu(k)
				local skos = CFrame.Angles(0, 0, rad(-17 * zn))
				local trwa = k.czas - T * 0.42 + 0.02
				K.pokaz(fx, GLAZ, { czas = trwa, w = k.s, rosnie = 0, znika = 0, ruch = function(wiek)
					return g * CFrame.new(0, (K.sprezyscie(wiek / 0.24) - 1) * 3.2 * k.s, 0) * skos, 1
				end })
				K.kurz(fx, g.Position - V(0, 1.4 * k.s, 0), k.kier * 0, 5, 0.9 * k.s, 6)
			end)
			-- przy krytyku łuk gaśnie od razu: wspólny wybuch krytyka to 45 brył
			K.zamachBronia(fx, k, ZAMACH, LUK, 0.17, if k.krytyk then 0.01 else 0.16)
			if k.unik then
				-- pudło: sierp przelatuje obok, ale ziemię i głaz rozcina i tak
				lot(fx, k, k.czas, -14)
				K.po(fx, k.czas, function()
					rozcina(fx, k)
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p = k.s, k.punkt
			local c, zn = K.ukladCiosu(p, k.kier)
			K.blysk(fx, k.D, K.hex(ZOLTY), 0.08)
			lot(fx, k, 0, -14)
			K.pokaz(fx, CIECIE, { czas = 0.34, w = s, rosnie = 0.05, znika = 0.16, cf = c * CFrame.new(0, 0.2, 2) * CFrame.Angles(0, 0, rad(-48 * zn)) })
			if k.krytyk then
				-- krytyk: drugie cięcie na krzyż
				K.po(fx, 0.1, function()
					K.pokaz(fx, CIECIE, { czas = 0.36, w = s * 1.15, rosnie = 0.05, znika = 0.18, cf = c * CFrame.new(0, 0.2, 2.2) * CFrame.Angles(0, 0, rad(46 * zn)) })
				end)
			else
				K.wachlarz(fx, KLIN, { p = p, katy = if zn > 0 then { 98, 122, 146, 172, 2, -22, -46, -70 } else { 82, 58, 34, 8, 178, 202, 226, 250 }, R0 = 1.1 * s, R1 = 4.3 * s, czas = 0.44, w = s, blizej = 1.8 })
			end
			rozcina(fx, k)
			K.po(fx, 0.15, function()
				K.rozrzut(fx, { KLIN, KOSTKA, SIERPIK, KAMYK }, { p = p, ile = if k.krytyk then 3 else 7, sila = 11, gora = 13, czas = 0.95, podloga = k.ziemia.Y, w = s, kier = k.kier })
			end)
		end,
	}
end

------------------------------------------------------------------ CRUSHING BLOW
local function miazdzacyCios(K, Scenki, Efekty)
	local ZELAZO, ZELAZO_JASNE, ZELAZO_CIEMNE = "#34466F", "#5670A3", "#222D4C"
	local STAL, STAL_JASNA, STAL_CIEMNA = "#8C97AB", "#B9C4D4", "#626C82"
	local ZAR, ZAR_ZOLTY, ZAR_CIEMNY = "#FF8420", "#FFC24A", "#C9471C"
	local SKALA, SKALA_JASNA, SKALA_CIEMNA = "#5F4E55", "#7C6870", "#43353C"

	-- kowadło: róg w prawo, pięta w lewo, rozżarzona podstawa
	local KOWADLO = K.przedmiot("kowadlo", K.razem({ {
		{ "blok", 2.7, 1, 1.5, 0, 0.75, 0, ZELAZO },
		{ "blok", 2.8, 0.3, 1.56, 0, 1.25, 0, ZELAZO_JASNE },
		{ "blok", 0.8, 0.62, 1.2, -1.65, 0.98, 0, ZELAZO },
		{ "blok", 1.35, 0.95, 1.1, 0, -0.15, 0, ZELAZO_CIEMNE },
		{ "blok", 2.3, 0.6, 1.5, 0, -0.85, 0, ZELAZO },
		{ "blok", 2.7, 0.34, 1.7, 0, -1.22, 0, ZAR, neon = true },
		{ "blok", 1.7, 0.36, 1.74, 0.15, -1.2, 0, ZAR_ZOLTY, neon = true },
	} }, { K.zab(1.7, 1.05, 1.2, ZELAZO_JASNE, ZELAZO), 1.3, 0.85, 0, 0, 0, -82 }))

	-- wygięta blacha pancerza: rozżarzona krawędź od środka
	local BLACHA = K.przedmiot("blacha", K.razem({ K.luk({ R = 1.9, szer = 0.95, gr = 0.42, n = 4, od = 52, do_ = 128, barwy = { STAL, STAL_JASNA, STAL_JASNA, STAL_CIEMNA } }), 0, -1.5, 0 }, { K.luk({ R = 1.42, szer = 0.3, gr = 0.5, n = 3, od = 60, do_ = 120, barwy = { ZAR, ZAR_ZOLTY, ZAR }, neon = true }), 0, -1.5, 0 }))

	-- łuk za bronią: gięta sztaba, z tyłu zimna, z przodu rozżarzona
	local SZTABA, sztaba = 11, {}
	for i, barwa in { ZELAZO_CIEMNE, ZELAZO, ZELAZO, ZELAZO_JASNE, "#5B4C66", "#7C4B4C", "#A9502F", ZAR_CIEMNY, "#EE6C1E", ZAR, ZAR_ZOLTY } do
		local kat = -150 + 182 * (i - 0.5) / SZTABA
		sztaba[i] = { "blok", 1.05, 1.95, 1.05, math.cos(rad(kat)) * 5.4, math.sin(rad(kat)) * 5.4, 0, barwa, 0, 0, kat, neon = i >= 8 }
	end
	sztaba = K.przedmiot("sztaba", sztaba)

	-- rozżarzona kostka żelaza i obręcze żaru wokół niej
	local KOSTKA = K.przedmiot("kostka_zaru", { { "blok", 1.15, 1.15, 1.15, 0, 0, 0, ZAR, 18, 35, 0, neon = true }, { "blok", 0.72, 0.72, 1.24, 0, 0.05, 0, ZAR_ZOLTY, 18, 35, 0, neon = true } })
	local OBRECZ = K.przedmiot("obrecz", K.luk({ R = 1.35, szer = 0.26, gr = 0.26, n = 9, barwy = { "#8F4A2E", "#B5562A", ZAR_CIEMNY } }))

	-- płyta ziemi do wieńca (podstawa w y = 0), żar od strony środka
	local PLYTA = K.przedmiot("plyta_zaru", { { "blok", 1.7, 1.5, 0.95, 0, 0.6, 0, SKALA }, { "blok", 1.2, 1.2, 0.9, 0.35, 0.95, 0.12, SKALA_JASNA, 0, 0, 24 }, { "blok", 1.75, 0.5, 0.5, 0, 0.2, 0.36, ZAR, neon = true } })

	-- odcisk kowadła w popękanej ziemi (płasko; +Z = góra kowadła od strony widza patrząc z góry)
	local odcisk = {}
	for i = 0, 8 do
		local a = rad(i * 40)
		table.insert(odcisk, { "blok", 1.75, 0.34, 1.15, math.cos(a) * 2.75, 0, math.sin(a) * 1.95, if i % 2 == 0 then SKALA else SKALA_JASNA, 0, i * -40 + 90, 0 })
	end
	table.insert(odcisk, { "elipsa", 5.2, 0.2, 3.8, 0, -0.02, 0, SKALA_CIEMNA })
	for _, q in { { 3.5, 0.85, 0.1, -0.72 }, { 1.35, 1.2, 0, 0 }, { 2.7, 0.8, 0, 0.75 } } do
		table.insert(odcisk, { "blok", q[1] + 0.34, 0.3, q[2] + 0.34, q[3], 0.04, q[4], ZAR, neon = true })
		table.insert(odcisk, { "blok", q[1], 0.36, q[2], q[3], 0.05, q[4], "#2E211F" })
	end
	local ODCISK = K.przedmiot("odcisk", odcisk)

	-- drobiazgi
	local NAKRETKA = K.przedmiot("nakretka", K.razem({ K.heks(0.42, 0.34, STAL_JASNA) }, { { { "walec", 0.4, 0.36, 0.36, 0, 0, 0, STAL_CIEMNA, 0, 90, 0 } } }))
	local NIT = K.przedmiot("nit", { { "elipsa", 0.62, 0.5, 0.62, 0, 0.12, 0, STAL_JASNA }, { "walec", 0.5, 0.3, 0.3, 0, -0.22, 0, STAL_CIEMNA, 0, 0, 90 } })
	local BLASZKA = K.przedmiot("blaszka", K.luk({ R = 0.75, szer = 0.62, gr = 0.24, n = 3, od = 45, do_ = 135, barwy = { STAL, STAL_JASNA, STAL_CIEMNA } }))
	local KAMYK = K.przedmiot("kamyk_ciemny", { { "blok", 0.62, 0.5, 0.55, 0, 0, 0, SKALA, 10, 25, 20 }, { "blok", 0.45, 0.46, 0.46, 0.1, 0.1, 0.05, SKALA_JASNA, 30, 0, -25 } })
	local ISKRA = K.przedmiot("iskra_zaru", K.romb(0.95, 0.34, 0.2, ZAR_ZOLTY, ZAR, 0.6, true))

	-- zgnieciony napierśnik (stan: zdarty pancerz), trzy nakrętki krążą osobno
	local ZGNIOTKA = K.przedmiot("zgniotka", {
		{ "blok", 2, 0.72, 0.85, 0, 0.55, 0, STAL },
		{ "blok", 1.5, 0.46, 1.02, 0.14, 0.06, 0, STAL_JASNA, 0, 14, -15 },
		{ "blok", 1.62, 0.42, 0.8, -0.1, -0.36, 0, STAL_CIEMNA, 0, -10, 13 },
		{ "blok", 1.55, 0.4, 1, 0.08, -0.72, 0, STAL_JASNA, 0, 8, -8 },
		{ "blok", 1.95, 0.34, 0.92, 0, -1.08, 0, STAL, 0, 0, 5 },
		{ "blok", 0.62, 0.62, 0.92, -0.76, 1, 0, STAL_JASNA, 0, 0, 14 },
		{ "blok", 0.62, 0.62, 0.92, 0.76, 1, 0, STAL, 0, 0, -14 },
		{ "blok", 0.84, 0.32, 0.72, 0, 0.84, 0, "#39405A" },
		{ "blok", 0.62, 0.62, 0.2, -0.45, 0.5, 0.4, "#CFD9E6", 0, 0, 38 },
	})

	Scenki.kowadlo = {
		start = function(fx, k)
			local A, T, s = k.A, math.max(0.3, k.czas), k.s
			local function bron()
				return K.punktA(A, "Bron", 0.8)
			end
			-- broń rozgrzewa się jak w kuźni: rozżarzona kostka w trzech obręczach
			K.ruch(fx, T - 0.12, function(b)
				local kostka = K.bryly(b, KOSTKA)
				local obrecze = { K.bryly(b, OBRECZ), K.bryly(b, OBRECZ) }
				return function(wiek, u)
					local c = K.kuKamerze(bron()) * CFrame.new(0, 0, 0.6)
					local g = K.gladko(u / 0.5) * (1 - K.gladko((u - 0.86) / 0.14))
					kostka(c * CFrame.Angles(0, wiek * 5, 0), 0.95 * g * (1 + 0.08 * math.sin(wiek * 26)))
					for i, rys in obrecze do
						rys(c * CFrame.Angles(0, 0, rad(if i == 1 then 38 else -38)) * CFrame.Angles(rad(68), 0, wiek * (if i == 1 then 7 else -7)), (1.45 - 0.45 * u) * g)
					end
				end
			end)
			K.po(fx, math.max(0, k.czas - k.doskok), function()
				K.kurz(fx, A:cfZiemi().Position, k.kier * -1, 7, 1.1, 8)
			end)
			K.zamachBronia(fx, k, sztaba, SZTABA, 0.18, 0.2)
			-- kowadło: spada dokładnie w chwili trafienia na głowę (dużemu wrogowi na pierś, żeby nie zasłonił go podpis),
			-- potem zsuwa się na ziemię przed wrogiem
			local widz = K.przodKamery(k.ziemia)
			local _, zn = K.ukladCiosu(k.ziemia, k.kier)
			local Rd = K.promienPostaci(k.D)
			local h = math.min(K.wzrostCelu(k.D) * 0.84 + 1.2 * s, 6.3)
			local duzy = K.wzrostCelu(k.D) * 0.84 + 1.2 * s > 6.3
			local gora = k.ziemia + V(0, h, 0) + widz * (if duzy then Rd * 0.8 + 0.6 else 0.5)
			local dol = k.ziemia + V(0, 1.45 * s, 0) + widz * (Rd * 0.7 + 1.5 * s) + k.kier * 0.9 * s
			local LOT, STOI, ZSUWA = 0.26, 0.1, 0.17
			if k.unik then
				gora, STOI, ZSUWA = dol, 0, 0.001
			end
			K.po(fx, math.max(0, k.czas - LOT), function()
				K.pokaz(fx, KOWADLO, { czas = LOT + 0.72, w = s, rosnie = 0.06, znika = 0.2, ruch = function(wiek)
					local t = wiek - LOT
					local u = math.clamp(wiek / LOT, 0, 1)
					local x = math.clamp((t - STOI) / ZSUWA, 0, 1)
					local p = gora:Lerp(dol, x) + V(0, 1.1 * s * math.sin(math.pi * x) * (if k.unik then 0 else 1) + 10 * (1 - u * u), 0)
					local kat = -26 + 20 * u * u + (if x > 0 and x < 1 then -14 * math.sin(math.pi * x) else 0)
					local sy = 1
					if t > 0 then
						local t2 = if x >= 1 then t - STOI - ZSUWA else t
						sy = 1 - 0.3 * math.exp(t2 * -10) * math.cos(t2 * 26)
					end
					return K.kuKamerze(p) * CFrame.Angles(0, 0, rad(kat * zn)) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0), 1, sy
				end })
			end)
			-- drugie uderzenie: kowadło ląduje na ziemi i zostawia odcisk
			K.po(fx, k.czas + STOI + ZSUWA, function()
				local c = K.kuKamerze(V(dol.X, k.ziemia.Y, dol.Z)) * CFrame.new(0, 0.1, 0)
				K.pokaz(fx, ODCISK, { czas = 1.4, w = s, cf = c, rosnie = 0.1, znika = 0.3 })
				K.kurz(fx, V(dol.X, k.ziemia.Y, dol.Z), k.kier, 7, 1.2 * s, 10)
				K.rozrzut(fx, { KAMYK, ISKRA, NIT }, { p = V(dol.X, k.ziemia.Y + 0.7, dol.Z), ile = if k.krytyk then 3 else 6, sila = 10, gora = 13, czas = 0.9, podloga = k.ziemia.Y, w = s })
			end)
		end,
		trafienie = function(fx, k)
			local s, p, z = k.s, k.punkt, k.ziemia
			K.blysk(fx, k.D, K.hex(ZAR_ZOLTY), 0.08)
			-- pancerz rozlatuje się na cztery blachy
			K.wachlarz(fx, BLACHA, { p = p, katy = { 38, 142, 218, 322 }, R0 = 0.9 * s, R1 = 4.6 * s, czas = 0.62, w = 1.05 * s, blizej = 2, obrot = 60, losowo = 0.08 })
			-- ziemia pęka w wieniec, w szczelinach żar (przy krytyku wieniec zasłoniłby wspólny wybuch)
			if not k.krytyk then
				K.krag(fx, z, PLYTA, { ile = 9, R = 3.5 * s, czas = 0.85, w = s, pochyl = 30, kolejno = 0.05, rosnie = 0.13, znika = 0.26, losowo = 0.15, przed = 0.35 })
			end
			K.rozrzut(fx, { NAKRETKA, BLASZKA, NIT, ISKRA }, { p = p, ile = if k.krytyk then 3 else 7, sila = 11, gora = 14, czas = 1, podloga = z.Y, w = 1.05 * s })
		end,
	}

	Efekty.WYGLADY.zgniotka = K.naGlowieAlboPiersi(ZGNIOTKA, {
		puls = 0.55, w = 0.8, gora = 1.5, y = 0.75, kiwa = 0.08, szczyt = 2.6, odpryski = { NAKRETKA, BLASZKA }, ile = 4,
		dodatki = function(b)
			local n = { K.bryly(b, NAKRETKA), K.bryly(b, NAKRETKA), K.bryly(b, NAKRETKA) }
			return function(baza, wiek, puls, _, g)
				for i, rys in n do
					local a = wiek * 2.6 + i * 2.094
					rys(baza * CFrame.new(math.cos(a) * 1.35 * g, (1.75 + 0.25 * math.sin(a) + 0.4 * puls) * g, math.sin(a) * -0.6 * g) * CFrame.Angles(0, 0, wiek * 4 + i), g * 1.05)
				end
			end
		end,
	}, { w = 0.62 })
end

------------------------------------------------------------------ WILD CLAWS
local function dzikiePazury(K, Scenki, Efekty)
	local CZERWIEN, CZERWIEN_JASNA, CZERWIEN_CIEMNA, WINO = "#EE3A2C", "#FF6A3E", "#B31C26", "#6E1022"
	local BIEL, BIEL_CIEPLA = "#FFFFFF", "#FFE6DA"
	local FUTRO, FUTRO_JASNE = "#8A5A34", "#AC7746"

	-- łapa z boku: dłoń, cztery palce i białe pazury w prawo (w stronę wroga)
	local lapa = {
		{ "elipsa", 2, 2.7, 1.5, -0.55, 0, 0, CZERWIEN, neon = true },
		{ "elipsa", 1.7, 2.3, 1.62, -1.15, -0.1, -0.12, CZERWIEN_CIEMNA, neon = true },
	}
	for i, y in { 1.08, 0.38, -0.36, -1.04 } do
		local x = if i == 1 or i == 4 then 0.12 else 0.42
		table.insert(lapa, { "kula", 0.98, 0.98, 0.98, x, y, 0.25, CZERWIEN_JASNA, neon = true })
	end
	local pazur = K.zab(1.35, 0.5, 0.42, BIEL, BIEL_CIEPLA)
	local LAPA = K.razem({ lapa }, { pazur, 0.42, 1.12, 0.3, 0, 0, -82 }, { pazur, 0.76, 0.4, 0.34, 0, 0, -92 }, { pazur, 0.76, -0.36, 0.34, 0, 0, -100 }, { pazur, 0.42, -1.06, 0.3, 0, 0, -110 })
	local LAPA_P = K.przedmiot("lapa", LAPA)
	local LAPA_L = K.przedmiot("lapa_lustro", K.lustro(LAPA))

	-- cztery równoległe szramy (skos „/”), białe w środku
	local drap = {}
	for i, q in { { 1.25, 4.6 }, { 0.42, 6.4 }, { -0.42, 6.6 }, { -1.25, 4.8 } } do
		table.insert(drap, { K.szrama(q[2], 0.62, 0.3, if i % 2 == 0 then CZERWIEN else CZERWIEN_JASNA, true), (i - 2.5) * 0.25, q[1], 0 })
		table.insert(drap, { K.szrama(q[2] * 0.74, 0.27, 0.46, BIEL, true), (i - 2.5) * 0.25, q[1] - 0.08, 0 })
	end
	local DRAP = K.przedmiot("podrapanie", K.razem(table.unpack(drap)))

	-- świetlisty ślad łapy z wysuwanymi pazurami (zbieranie): poduszka, palce, pazury osobno
	local slad = { { "elipsa", 3.7, 3.7, 0.5, 0, 0, -0.1, WINO, neon = true }, { "elipsa", 2.2, 1.6, 0.7, 0, -0.75, 0.05, CZERWIEN_JASNA, neon = true }, { "elipsa", 1.3, 1.3, 0.7, 0, -0.45, 0.06, CZERWIEN_JASNA, neon = true } }
	local PALCE = { { -1.35, 0.35, 24 }, { -0.52, 1.12, 8 }, { 0.52, 1.12, -8 }, { 1.35, 0.35, -24 } }
	for _, q in PALCE do
		table.insert(slad, { "elipsa", 1.2, 1.45, 0.6, q[1] * 1.03, q[2] * 1.03, -0.02, CZERWIEN, 0, 0, q[3], neon = true })
		table.insert(slad, { "elipsa", 0.8, 1, 0.72, q[1], q[2], 0.04, CZERWIEN_JASNA, 0, 0, q[3], neon = true })
	end
	local SLAD = K.przedmiot("slad_lapy", slad)
	local PAZUR = K.przedmiot("pazur", K.zab(1.15, 0.5, 0.4, BIEL, BIEL_CIEPLA))

	-- bruzdy na ziemi (płasko): dwa razy po cztery, zbiegają się w środku
	local bruzdy = {}
	for i = 1, 8 do
		local zn = if i > 4 then -1 else 1
		local n = (i - 1) % 4 - 1.5
		local dl = if math.abs(n) > 1 then 2.5 else 3.3
		table.insert(bruzdy, { "blok", dl + 0.25, 0.14, 0.5, 1.75 * zn, 0, n * 0.72, CZERWIEN, 0, 16 * zn, 0, neon = true })
		table.insert(bruzdy, { "blok", dl, 0.2, 0.26, 1.75 * zn, 0.02, n * 0.72, "#4A0C18", 0, 16 * zn, 0 })
	end
	local BRUZDY = K.przedmiot("bruzdy", bruzdy)

	-- drobiazgi
	local KLIN = K.przedmiot("klin_czerwony", K.zab(1.1, 0.72, 0.4, CZERWIEN_JASNA, CZERWIEN, true))
	local KLAK = K.przedmiot("klak", { { "blok", 0.62, 0.62, 0.5, 0, 0, 0, FUTRO, 0, 0, 10 }, { "blok", 0.6, 0.6, 0.52, 0, 0, 0, FUTRO_JASNE, 0, 20, 52 }, { "blok", 0.4, 0.86, 0.36, 0.05, 0, 0.05, FUTRO, 0, 30, 30 } })
	local KROPLA = K.przedmiot("kropla", K.razem({ { { "kula", 0.46, 0.46, 0.46, 0, -0.1, 0, CZERWIEN_CIEMNA } } }, { K.zab(0.5, 0.4, 0.36, CZERWIEN, CZERWIEN_CIEMNA), 0, 0.02, 0 }))

	-- trzy krótkie szramy na ciele (stan: krwawienie); krople spadają z ich dolnych końców
	local rany = {}
	for i, q in { { -0.72, 1.9 }, { 0, 2.3 }, { 0.72, 1.9 } } do
		table.insert(rany, { K.szrama(q[2] + 0.35, 0.56, 0.24, BIEL_CIEPLA), q[1], (i - 2) * 0.12, 0, 0, 0, 66 })
		table.insert(rany, { K.szrama(q[2], 0.36, 0.36, CZERWIEN, true), q[1], (i - 2) * 0.12, 0, 0, 0, 66 })
	end
	local RANY = K.przedmiot("rany", K.razem(table.unpack(rany)))

	Scenki.wielkie_lapy = {
		start = function(fx, k)
			local A, T, s = k.A, math.max(0.3, k.czas), k.s
			local _, zn = K.ukladCiosu(k.ziemia, k.kier)
			-- za kotem zapala się wielki ślad łapy i wysuwa pazury; gaśnie, gdy kot rusza
			local RUSZA = math.max(0.25, k.czas - k.doskok)
			local GASNIE = math.max(RUSZA, k.czas - 0.2)
			K.ruch(fx, GASNIE + 0.1, function(b)
				local rys = K.bryly(b, SLAD)
				local pazury = {}
				for i = 1, 4 do
					pazury[i] = K.bryly(b, PAZUR)
				end
				local z = A:cfZiemi().Position
				return function(wiek)
					local p = z + V(0, A.wpis.wysokosc * 0.5 + 1.1, 0) - K.przodKamery(z) * 2.2 - k.kier * 0.4
					local g = 1.05 * K.sprezyscie(wiek / 0.18) * (1 - K.gladko((wiek - GASNIE) / 0.1)) * (1 + 0.04 * math.sin(wiek * 24))
					local c = K.kuKamerze(p) * CFrame.Angles(0, 0, rad(-10 * zn))
					rys(c, g)
					for i, q in PALCE do
						local w = K.wybicie((wiek - 0.1 - i * 0.03) / 0.08)
						pazury[i](c * CFrame.new(q[1] * 1.2 * g, (q[2] * 1.12 + 0.45) * g, 0.1) * CFrame.Angles(0, 0, rad(q[3])), g * w)
					end
				end
			end)
			-- skok: trzy skręcone czerwone pasma za kotem
			K.po(fx, RUSZA, function()
				local z0 = A:cfZiemi().Position
				K.kurz(fx, z0, k.kier * -1, 6, 1, 8)
				for i = 1, 3 do
					K.wstega(fx, { czas = k.doskok + 0.07, n = 9, neon = true, barwy = { K.naNeon(if i == 2 then CZERWIEN_JASNA else CZERWIEN) }, gr = 0.3,
						tor = function(x)
							local do_ = A:cfZiemi().Position
							local p = z0:Lerp(do_, x) + V(0, A.wpis.wysokosc * 0.42, 0)
							local kat = x * 5 + i * 2.094
							return p + V(0, math.cos(kat) * 0.95 * (0.25 + x), 0) + K.przodKamery(p) * (math.sin(kat) * 0.7 + 0.4)
						end,
						szer = function(x, _, u)
							return 0.62 * (0.15 + x) * math.min(1, u * 5) * math.clamp((x - 1.5 * K.gladko((u - 0.45) / 0.55)) * 4 + 1, 0, 1)
						end })
				end
			end)
			-- dwie łapy wyrastają po obu stronach wroga, biorą zamach i drapią na krzyż dokładnie w chwili trafienia
			local h = k.punkt.Y - k.ziemia.Y + 0.5 * s
			local R = K.promienPostaci(k.D) * 0.45 + 2.1 * s
			local c = K.kuKamerze(k.D:cfZiemi().Position + V(0, h, 0)) * CFrame.new(0, 0, K.promienPostaci(k.D) * 0.5 + 1.4)
			local ZAM = 0.24
			local PO = if k.krytyk then 0.12 else 0.24 -- przy krytyku łapy znikają szybciej: wspólny wybuch to 45 brył
			for i, przedmiot in { LAPA_P, LAPA_L } do
				local bok = if i == 1 then -1 else 1
				local opoz = (i - 1) * 0.12
				K.po(fx, math.max(0, k.czas - ZAM + opoz), function()
					-- Karol 24.12.2026 (zadanie: za duże efekty): łapy mniejsze; ta od strony kota bije z góry, nad jego głową
					local nadKotem = if bok * (if zn > 0 then 1 else -1) < 0 then 1.7 * s else 0
					K.pokaz(fx, przedmiot, { czas = ZAM + PO, w = 0.74 * s, rosnie = 0.1, znika = 0.1, ruch = function(wiek)
						local cofa = K.gladko(wiek / (ZAM * 0.6))
						local x = K.gladko((wiek - ZAM * 0.62) / (ZAM * 0.38 + 0.12))
						local X = bok * R * (1 + 0.28 * cofa * (1 - x)) * (1 - 1.15 * x)
						local Y = (0.9 + 0.7 * cofa * (1 - x) - 1.9 * x) * s + nadKotem * (1 - 0.55 * x)
						return c * CFrame.new(X, Y, 0.3 * i) * CFrame.Angles(0, 0, rad(bok * (24 * cofa * (1 - x) + 42 * x))), 1
					end })
				end)
			end
			if k.unik then
				K.po(fx, k.czas, function()
					K.pokaz(fx, BRUZDY, { czas = 1.2, w = s, cf = K.kuKamerze(k.ziemia) * CFrame.new(0, 0.1, 1), rosnie = 0.1, znika = 0.3 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p = k.s, k.punkt
			local _, zn = K.ukladCiosu(p, k.kier)
			-- Karol 24.12.2026 (zadanie: za duże efekty): szramy na wrogu, nie na kocie
			local c = K.kuKamerze(p) * CFrame.new(1 * s * zn, 0.5 * s, K.promienPostaci(k.D) * 0.4 + 1.5)
			K.blysk(fx, k.D, K.hex(CZERWIEN), 0.08)
			-- drugi ślad na krzyż: siatka szram
			for i, kat in { -40, 40 } do
				K.po(fx, (i - 1) * (if k.krytyk then 0.2 else 0.12), function()
					K.pokaz(fx, DRAP, { czas = 0.62 - i * 0.06, w = 0.74 * s, rosnie = 0.06, znika = 0.24, cf = c * CFrame.new(0, 0, 0.35 * i) * CFrame.Angles(0, 0, rad(kat)) })
				end)
			end
			if not k.krytyk then
				K.wachlarz(fx, KLIN, { p = p, ile = 9, R0 = 1.4 * s, R1 = 4.4 * s, czas = 0.46, w = s, blizej = 1.2, od = 20, do_ = 380 })
			end
			K.po(fx, if k.krytyk then 0.42 else 0.22, function()
				K.pokaz(fx, BRUZDY, { czas = 1.45, w = s, cf = K.kuKamerze(k.ziemia) * CFrame.new(0, 0.1, K.promienPostaci(k.D) * 0.5 + 1), rosnie = 0.1, znika = 0.3 })
				K.rozrzut(fx, { KLIN, KLAK, PAZUR, KROPLA }, { p = p, ile = if k.krytyk then 3 else 7, sila = 10, gora = 13, czas = 1, podloga = k.ziemia.Y, w = 1.05 * s })
			end)
		end,
	}

	Efekty.WYGLADY.szramy = K.naGlowieAlboPiersi(RANY, {
		puls = 0.5, w = 0.62, kiwa = 0.02, szczyt = 0, odpryski = { KROPLA }, ile = 5,
		dodatki = function(b)
			local kr = { K.bryly(b, KROPLA), K.bryly(b, KROPLA), K.bryly(b, KROPLA) }
			return function(baza, wiek, puls, _, g)
				for i, rys in kr do
					-- kropla nabrzmiewa na końcu szramy i spada
					local u = (wiek * 0.85 + i * 0.37) % 1
					local spada = math.max(0, u - 0.55) / 0.45
					rys(baza * CFrame.new(((i - 2) * 0.72 - 0.44) * g, (-1.2 + (i - 2) * 0.12 - 2.6 * spada * spada) * g, 0.12), g * (0.8 + 0.4 * puls) * math.min(1, u * 2.4) * (1 - K.gladko((spada - 0.75) / 0.25)))
				end
			end
		end,
	}, { w = 0.8, x = 0.2, zawsze = true })
end

------------------------------------------------------------------ SHIELD BASH
local function ciosTarcza(K, Scenki, Efekty)
	local BLEKIT, BLEKIT_JASNY, BLEKIT_CIEMNY = "#1F45B4", "#3467D6", "#18307E"
	local ZLOTO, ZLOTO_JASNE, ZLOTO_CIEMNE = "#FFC23A", "#FFE384", "#D88A1E"
	-- złoto bez poświaty: w świetle Lasu zwykłe żółte złoto robi się oliwkowe
	local MAT, MAT_JASNE, MAT_CIEMNE = "#FF9F26", "#FFC152", "#DB7A1C"
	local ROZ, ROZ_JASNY, ROZ_CIEMNY = "#FF86A6", "#FFC4D4", "#E05A82"
	local SKALA, SKALA_JASNA = "#8D8A8E", "#B3AFAE"

	-- rycerska tarcza przodem do widza: prostokąt, daszek u góry, szpic u dołu (lewa połowa jaśniejsza)
	local function pole(szer: number, wys: number, gr: number, lewa: string, prawa: string)
		return K.razem({ {
			{ "blok", szer / 2, wys * 0.5, gr, szer / -4, wys * 0.15, 0, lewa },
			{ "blok", szer / 2, wys * 0.5, gr, szer / 4, wys * 0.15, 0, prawa },
		} }, { K.zab(wys * 0.13, szer, gr, lewa, prawa), 0, wys * 0.4, 0 }, { K.zab(wys * 0.47, szer, gr, prawa, lewa), 0, wys * -0.1, 0, 0, 0, 180 })
	end
	-- elipsy są grube, bo widać tylko to, co wystaje z pola tarczy
	local lapka = { { "elipsa", 1.62, 1.3, 1.5, 0, -0.42, 0, MAT }, { "elipsa", 0.62, 0.84, 1.3, -0.92, 0.34, 0, MAT, 0, 0, 22 }, { "elipsa", 0.64, 0.9, 1.3, -0.34, 0.84, 0, MAT, 0, 0, 6 }, { "elipsa", 0.64, 0.9, 1.3, 0.34, 0.84, 0, MAT, 0, 0, -6 }, { "elipsa", 0.62, 0.84, 1.3, 0.92, 0.34, 0, MAT, 0, 0, -22 } }
	local TARCZA = K.przedmiot("tarcza", K.razem({ pole(3.5, 4.3, 0.55, MAT_JASNE, MAT) }, { pole(2.75, 3.4, 0.74, BLEKIT_JASNY, BLEKIT) }, { lapka, 0, 0.15, 0 }))
	local MALA = K.przedmiot("mala_tarcza", K.razem({ {
		{ "blok", 1.7, 1.15, 0.4, 0, 0.42, 0, MAT },
		{ "blok", 1.3, 0.95, 0.54, 0, 0.38, 0, BLEKIT_JASNY },
	} }, { K.zab(1.15, 1.7, 0.4, MAT, MAT_CIEMNE), 0, -0.14, 0, 0, 0, 180 }, { K.zab(0.84, 1.3, 0.54, BLEKIT, BLEKIT_JASNY), 0, -0.08, 0, 0, 0, 180 }))

	-- obrys tarczy (smuga szarży)
	local obrys = {}
	for _, q in { { 0.3, 2.2, -1.62, 0.65, 0 }, { 0.3, 2.2, 1.62, 0.65, 0 }, { 0.3, 2.35, -0.82, -1.35, 43 }, { 0.3, 2.35, 0.82, -1.35, -43 }, { 0.3, 1.75, -0.8, 1.9, -75 }, { 0.3, 1.75, 0.8, 1.9, 75 } } do
		table.insert(obrys, { "blok", q[1], q[2], 0.3, q[3], q[4], 0, if q[3] < 0 then ZLOTO_JASNE else ZLOTO, 0, 0, q[5], neon = true })
	end
	local OBRYS = K.przedmiot("obrys", obrys)

	-- pasmo złotego światła za tarczą, kostka
	local PASMO = K.przedmiot("pasmo", K.razem({ K.luk({ R = 2.7, szer = 0.62, gr = 0.4, n = 6, od = 105, do_ = 250, ostro = true, barwy = { ZLOTO_CIEMNE, ZLOTO }, neon = true }) }, { K.luk({ R = 2.1, szer = 0.42, gr = 0.4, n = 5, od = 120, do_ = 240, ostro = true, barwy = { ZLOTO_JASNE }, neon = true }) }))
	local KOSTKA = K.przedmiot("zlota_kostka", { { "blok", 0.44, 0.44, 0.44, 0, 0, 0, ZLOTO, 0, 20, 10, neon = true } })

	-- kliny wybuchu i drobiazgi
	local KLIN_Z = K.przedmiot("klin_zloty", K.zab(1.45, 0.95, 0.5, ZLOTO_JASNE, ZLOTO, true))
	local KLIN_B = K.przedmiot("klin_niebieski", K.zab(1.3, 1.05, 0.55, BLEKIT_JASNY, BLEKIT, true))
	local NIT = K.przedmiot("zloty_nit", { { "kula", 0.5, 0.5, 0.5, 0, 0, 0, MAT } })
	local KAMYK = K.przedmiot("kamyk_szary", { { "blok", 0.55, 0.45, 0.5, 0, 0, 0, SKALA, 10, 25, 20 }, { "blok", 0.4, 0.42, 0.42, 0.1, 0.1, 0.05, SKALA_JASNA, 30, 0, -25 } })

	-- odcisk tarczy (płasko, szpicem ku widzowi) i dwie rysy po butach
	local slad = {
		{ "blok", 3.2, 0.2, 2, 0, 0, -0.6, ZLOTO, neon = true }, { "klin", 0.2, 2, 1.6, -0.8, 0, 1.38, ZLOTO, 0, 90, 90, neon = true }, { "klin", 0.2, 2, 1.6, 0.8, 0, 1.38, ZLOTO, 0, -90, -90, neon = true },
		{ "blok", 2.7, 0.28, 1.75, 0, 0, -0.55, "#4C4A55" }, { "klin", 0.28, 1.6, 1.35, -0.67, 0, 1.1, "#4C4A55", 0, 90, 90 }, { "klin", 0.28, 1.6, 1.35, 0.67, 0, 1.1, "#4C4A55", 0, -90, -90 },
	}
	for i, q in { { -2.5, -1, 20 }, { 2.5, -1, -20 }, { -2.05, 0.9, -34 }, { 2.05, 0.9, 34 }, { 0, -2.3, 0 } } do
		table.insert(slad, { "blok", if i == 5 then 2.6 else 1, 0.42, if i == 5 then 0.9 else 1.6, q[1], 0.02, q[2], if i % 2 == 0 then SKALA_JASNA else SKALA, 0, q[3], if q[1] < 0 then -12 elseif q[1] > 0 then 12 else 0 })
	end
	local SLAD = K.przedmiot("odcisk_tarczy", slad)
	local RYSA = K.przedmiot("rysa", { { "blok", 4.6, 0.1, 0.42, 0, 0, 0, "#5A5048" }, { "blok", 3.6, 0.13, 0.2, 0.4, 0, 0, "#3E3733" } })

	-- guz z plastrem (stan: ogłuszenie), małe tarcze krążą osobno
	local GUZ = K.przedmiot("guz", {
		{ "elipsa", 2.36, 1.3, 2.1, 0, 0.1, 0, ROZ_CIEMNY },
		{ "elipsa", 2.2, 2.6, 1.95, 0, 0.36, 0, ROZ },
		{ "elipsa", 0.6, 0.62, 0.3, -0.46, 1.16, 0.68, ROZ_JASNY, 0, 0, -30 },
		{ "blok", 1.05, 0.36, 0.14, 0.4, 0.6, 0.98, "#F7DCAE", 0, 14, 42 },
		{ "blok", 1.05, 0.36, 0.14, 0.4, 0.6, 1, "#EFCB94", 0, 14, -42 },
		{ "blok", 0.36, 0.34, 0.14, 0.4, 0.6, 1.03, "#D9A66B", 0, 14, 0 },
	})

	-- obrys wielkiej tarczy jako mnożnik drogi klinów
	local function ksztaltTarczy(kat: number): number
		local x, y = math.cos(kat), math.sin(kat)
		if y >= 0 then
			return math.min(1 / math.max(math.abs(x), 0.01), 1.12 / math.max(y, 0.01))
		end
		return 1.5 / (1.5 * math.abs(x) + math.abs(y))
	end

	Scenki.taran_tarczy = {
		start = function(fx, k)
			local A, D, s = k.A, k.D, k.s
			local T = math.max(0.3, k.czas)
			local LOT = 0.15
			local _, zn = K.ukladCiosu(k.ziemia, k.kier)
			local hA, hD = A.wpis.wysokosc * 0.5, math.clamp(D.wpis.wysokosc * 0.45, 1.9 * s, 4.2)
			local skret = CFrame.Angles(0, rad(40 * zn), 0)
			local function przed(): Vector3
				local p = A:cfZiemi().Position
				return p + V(0, hA, 0) + k.kier * (K.promienPostaci(A) + 0.7) + K.przodKamery(p) * 0.6
			end
			local cel = D:cfZiemi().Position
			cel += V(0, hD, 0) - k.kier * (K.promienPostaci(D) * 0.15) + K.przodKamery(cel) * (K.promienPostaci(D) * 0.5 + 0.6)
			-- Karol 24.12.2026 (zadanie: za duże efekty): tarcza najwyżej trochę większa od kota i dobita do wroga, nie na kocie
			local DUZA = 0.62 * math.clamp(s, 1, 1.35)
			-- tarcza wyrasta przed kotem, cofa się i wpada na wroga; po uderzeniu pęka
			K.pokaz(fx, TARCZA, { czas = k.czas + 0.16, w = 1, rosnie = 0.22, znika = 0.07, ruch = function(wiek)
				local u = math.clamp((wiek - (k.czas - LOT)) / LOT, 0, 1)
				local cofa = math.sin(math.pi * math.clamp(wiek / T, 0, 1) * 0.86) * (1 - u)
				local p = przed():Lerp(cel, u * u) - k.kier * 0.8 * cofa
				local po = math.max(0, wiek - k.czas)
				return K.kuKamerze(p) * skret * CFrame.Angles(0, 0, rad(-7 * zn) * cofa), (0.56 + (DUZA - 0.56) * u) * (1 + 0.12 * math.sin(math.min(po / 0.08, 1) * math.pi)), 1
			end })
			-- za tarczą zbiera się złote światło
			K.pokaz(fx, PASMO, { czas = T - LOT, w = 0.8, rosnie = 0.2, znika = 0.12, ruch = function(wiek)
				return K.kuKamerze(przed() - k.kier * 0.5) * CFrame.new(0, 0, -0.3) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0) * CFrame.Angles(0, 0, 0.5 * math.sin(wiek * 9)), 1
			end })
			K.zlatuja(fx, { KOSTKA }, function()
				return przed() - k.kier * 0.4
			end, { ile = 5, R = 2.7, czas = T - LOT, w = 1.1, z = 0.9 })
			-- szarża: trzy obrysy tarczy zostają z tyłu, coraz mniejsze
			K.po(fx, math.max(0, k.czas - k.doskok), function()
				K.kurz(fx, A:cfZiemi().Position, k.kier * -1, 7, 1, 8)
			end)
			for i = 1, 3 do
				K.po(fx, math.max(0, k.czas - k.doskok * (1.02 - i * 0.24)), function()
					local cf = K.kuKamerze(przed() - k.kier * 1.2) * skret
					K.pokaz(fx, OBRYS, { czas = 0.3, w = 0.42 + 0.13 * i, rosnie = 0.04, znika = 0.22, cf = cf })
				end)
			end
			if k.unik then
				K.po(fx, k.czas, function()
					K.wachlarz(fx, { KLIN_Z, KLIN_B }, { p = cel, ile = 9, R0 = 0.8 * s, R1 = 3 * s, czas = 0.4, w = 0.9 * s, blizej = 0.6 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = k.s, k.punkt, k.ziemia
			local c, zn = K.ukladCiosu(z, k.kier)
			local Rd = K.promienPostaci(k.D)
			K.blysk(fx, k.D, K.hex(ZLOTO_JASNE), 0.08)
			-- kliny układają się w obrys wielkiej tarczy
			if not k.krytyk then
				K.wachlarz(fx, { KLIN_Z, KLIN_B }, { p = p, ile = 13, od = 90, do_ = 450, R0 = 1.2 * s, R1 = 3.5 * s, czas = 0.5, w = s, blizej = 1.6, losowo = 0.03, promien = ksztaltTarczy })
			end
			-- mur pięciu tarcz wyrasta za wrogiem i nie daje mu uciec
			K.po(fx, 0.09, function()
				K.krag(fx, z, MALA, { ile = 5, R = Rd * 0.7 + 1.5 * s, od = if zn > 0 then -16 else 48, do_ = if zn > 0 then 132 else 196, czas = 0.72, w = 1.2 * s, wys = 1.3 * s, kolejno = 0.1, rosnie = 0.12, znika = 0.2, losowo = 0.04, doWidza = true, ruch = function(wiek, _, _, kat)
					return 1 + 0.12 * math.exp(wiek * -9) * math.sin(wiek * 40), 0, CFrame.Angles(0, -0.75 * math.cos(kat), 0)
				end })
			end)
			-- na ziemi odcisk tarczy i dwie długie rysy
			K.po(fx, 0.16, function()
				local ziemia = c * CFrame.new(1.1 * s * zn, 0.1, Rd * 0.5 + 1.3 * s)
				K.pokaz(fx, SLAD, { czas = 1.35, w = 0.95 * s, cf = ziemia, rosnie = 0.1, znika = 0.3 })
				for i = 1, 2 do
					K.pokaz(fx, RYSA, { czas = 1.35, w = s, cf = c * CFrame.new(-2.5 * s * zn, 0.07, Rd * 0.4 + (0.4 + i * 0.75) * s), rosnie = 0.1, znika = 0.3 })
				end
				K.rozrzut(fx, { KLIN_Z, KLIN_B, NIT, KAMYK }, { p = p, ile = if k.krytyk then 4 else 7, sila = 11, gora = 14, czas = 0.95, podloga = z.Y, w = s, kier = k.kier })
			end)
			K.kurz(fx, z, k.kier, 6, 1.1 * s, 10)
		end,
	}

	Efekty.WYGLADY.guz = K.stan(GUZ, {
		puls = 0.6, w = 0.95, gora = 0.95, tyl = 0.1, kiwa = 0.1, szczyt = 1.9, odpryski = { NIT, KOSTKA }, ile = 5,
		dodatki = function(b)
			local t = { K.bryly(b, MALA), K.bryly(b, MALA), K.bryly(b, MALA) }
			return function(baza, wiek, puls, _, g)
				for i, rys in t do
					local a = wiek * 3.1 + i * 2.094
					local p = (baza * CFrame.new(math.cos(a) * 1.75 * g, (1 + 0.16 * math.sin(a * 2) + 0.35 * puls) * g, math.sin(a) * -1.05 * g)).Position
					rys(K.kuKamerze(p) * CFrame.Angles(0, 0.5 * math.cos(a), 0.12 * math.sin(wiek * 7 + i)), 0.5 * g)
				end
			end
		end,
	})
end

------------------------------------------------------------------ STONE SKIN
local function kamiennaSkora(K, Scenki, Efekty)
	-- ciemniejsze niż na arkuszu: w słońcu areny jasny kamień robi się biały i zlewa z koszulką kota
	local GLAZ, GLAZ_JASNY, GLAZ_CIEMNY = "#7C6C5F", "#9A8A78", "#5A4B46"
	local ZLOTO, ZLOTO_JASNE = "#FFC93C", "#FFE894"
	local ZIEMIA, ZIEMIA_JASNA, TRAWA, TRAWA_JASNA = "#7C5536", "#9A6E48", "#5E9E35", "#86C24A"

	-- głazy: trzy przekręcone klocki, w szczelinie złoto
	local function glaz(w: number, a: number)
		return K.razem({ {
			{ "blok", 1.15, 0.95, 0.95, 0, 0, 0, GLAZ, 8, 14, 10 },
			{ "blok", 0.95, 1.1, 0.85, -0.08, 0.05, 0.05, GLAZ_JASNY, -14, 36, -20 },
			{ "blok", 0.85, 0.75, 1.1, 0.12, -0.14, 0, GLAZ_CIEMNY, 20, -24, 32 },
		}, 0, 0, 0, a, a * 1.7, a * 0.6, w })
	end
	local GLAZ_A, GLAZ_B = K.przedmiot("glaz_a", glaz(1, 0)), K.przedmiot("glaz_b", glaz(0.8, 70))
	local GLAZ_ZYLA = K.przedmiot("glaz_zyla", K.razem({ glaz(1, 20) }, { { { "blok", 0.13, 0.8, 0.2, 0.08, 0.1, 0.56, ZLOTO, 0, 0, 28, neon = true }, { "blok", 0.12, 0.5, 0.2, -0.16, -0.2, 0.56, ZLOTO, 0, 0, -38, neon = true } } }))

	-- głaz do pasa: dwa klocki i pęknięcie, bo pas krąży przez kilka tur
	local GLAZ_PASA = K.przedmiot("glaz_pasa", { { "blok", 1.12, 0.92, 0.7, 0, 0, 0, GLAZ_JASNY, 0, 0, 8 }, { "blok", 0.98, 1.06, 0.62, 0.04, -0.03, -0.03, GLAZ, 0, 0, -24 }, { "blok", 0.16, 0.94, 0.78, -0.06, 0, 0, ZLOTO, 0, 0, 26, neon = true } })
	-- kamienna zbroja: złota płyta pod spodem świeci w szczelinach między kamieniami
	local ZBROJA = K.przedmiot("zbroja", {
		{ "blok", 1.84, 1.66, 1.44, 0, -0.05, 0, ZLOTO, neon = true },
		{ "blok", 0.82, 0.84, 1.7, -0.56, 0.48, 0, GLAZ_JASNY, 0, 6, 7 },
		{ "blok", 0.8, 0.82, 1.64, 0.57, 0.48, 0, GLAZ, 0, -7, -7 },
		{ "blok", 0.52, 0.56, 1.56, -0.71, -0.32, 0, GLAZ_CIEMNY, 0, 6, -10 },
		{ "blok", 0.5, 0.52, 1.72, 0, -0.34, 0, GLAZ_JASNY, 0, -5, 8 },
		{ "blok", 0.52, 0.56, 1.58, 0.71, -0.32, 0, GLAZ_JASNY, 0, -6, 10 },
		{ "blok", 0.86, 0.36, 1.66, -0.49, -0.84, 0, GLAZ, 0, 4, 5 },
		{ "blok", 0.86, 0.36, 1.6, 0.49, -0.84, 0, GLAZ_CIEMNY, 0, -4, -6 },
		-- żyły po bokach: kamera „na siebie” widzi kota z boku
		{ "blok", 2.1, 0.7, 0.2, 0, 0.5, -0.12, ZLOTO, 24, 0, 0, neon = true },
		{ "blok", 2.08, 0.6, 0.2, 0, 0.04, 0.05, ZLOTO, -30, 0, 0, neon = true },
	})
	-- naramiennik to głaz jak te z kręgu: z płyt wyglądał z boku jak deska; złota żyła przebija go na wylot
	local BARK = K.przedmiot("bark", K.razem({ glaz(1.36, 14) }, { {
		{ "blok", 2.05, 0.7, 0.16, 0, 0.36, -0.14, ZLOTO, 34, 0, 0, neon = true },
		{ "blok", 2.02, 0.66, 0.15, 0, -0.16, -0.08, ZLOTO, -36, 0, 0, neon = true },
	} }))

	-- złoty zygzak w chwili zatrzaśnięcia
	local ZYGZAK = K.przedmiot("zygzak", { { "blok", 0.24, 1.2, 0.24, -0.2, 1.35, 0, ZLOTO_JASNE, 0, 0, 24, neon = true }, { "blok", 0.24, 1.15, 0.24, 0.02, 0.45, 0, ZLOTO, 0, 0, -34, neon = true }, { "blok", 0.24, 1.15, 0.24, -0.02, -0.45, 0, ZLOTO_JASNE, 0, 0, 34, neon = true }, { "blok", 0.24, 1.2, 0.24, 0.2, -1.35, 0, ZLOTO, 0, 0, -24, neon = true } })

	-- kopczyk ziemi z trawą, z którego wyrywa się głaz; drobiazgi
	local KOPIEC = K.przedmiot("kopczyk", K.razem({ {
		{ "blok", 1.3, 0.55, 0.9, 0, 0.1, 0, ZIEMIA, 0, 20, 0 }, { "blok", 0.8, 0.6, 0.8, -0.5, 0.12, 0.2, ZIEMIA_JASNA, 0, -15, 14 },
	} }, { K.zab(0.95, 0.34, 0.2, TRAWA_JASNA, TRAWA), 0.52, 0.2, 0.3, 0, 0, -20 }, { K.zab(0.8, 0.3, 0.2, TRAWA, TRAWA_JASNA), -0.2, 0.25, 0.45, 0, 0, 14 }))
	local GRUDA = K.przedmiot("gruda_ziemi", { { "blok", 0.6, 0.5, 0.55, 0, 0, 0, ZIEMIA, 0, 25, 14 }, { "blok", 0.4, 0.45, 0.5, 0.15, 0.08, 0.05, ZIEMIA_JASNA, 20, 0, -30 } })
	local KEPA = K.przedmiot("kepa", K.razem({ K.zab(0.95, 0.3, 0.2, TRAWA_JASNA, TRAWA), 0, -0.3, 0 }, { K.zab(0.75, 0.26, 0.2, TRAWA, TRAWA_JASNA), 0.12, -0.3, 0.05, 0, 0, -30 }))
	local ISKRA = K.przedmiot("iskra_zlota", { { "blok", 0.4, 0.4, 0.4, 0, 0, 0, ZLOTO, 0, 20, 10, neon = true } })
	local ODPRYSK = K.przedmiot("odprysk", { { "blok", 0.55, 0.42, 0.5, 0, 0, 0, GLAZ_JASNY, 10, 25, 20 }, { "blok", 0.4, 0.4, 0.42, 0.1, 0.1, 0.05, GLAZ, 30, 0, -25 } })

	-- krąg bruku na ziemi: złoty pierścień pod spodem świeci w szczelinach
	local bruk = {}
	for i = 0, 10 do
		local a = rad(i * 360 / 11)
		table.insert(bruk, { "blok", 1.42, 0.36, 1.15 + 0.2 * (i % 2), math.cos(a) * 2.75, (i % 3) * 0.05, math.sin(a) * 2.75, ({ GLAZ, GLAZ_JASNY, GLAZ_CIEMNY })[i % 3 + 1], 0, 90 - i * 360 / 11, 0 })
	end
	local BRUK = K.przedmiot("bruk", K.razem({ bruk }, { K.luk({ R = 2.75, szer = 0.85, gr = 0.3, n = 11, barwy = { ZLOTO }, neon = true }), 0, 0, 0, -90 }))

	-- kamień przyjmuje cios: łuki światła odbijają się od niego
	local ODBICIE = K.przedmiot("odbicie_ciosu", K.razem(
		{ K.luk({ R = 1.5, szer = 0.44, gr = 0.34, n = 4, od = -46, do_ = 46, ostro = true, barwy = { ZLOTO_JASNE }, neon = true }) },
		{ K.luk({ R = 2.3, szer = 0.46, gr = 0.34, n = 4, od = -38, do_ = 38, ostro = true, barwy = { ZLOTO }, neon = true }) }))

	local function tulow(A): CFrame
		local t = A.model and A.model:FindFirstChild("UpperTorso")
		return (if t and t:IsA("BasePart") then t.CFrame else A:cfZiemi() * CFrame.new(0, A.wpis.wysokosc * 0.42, 0)) * CFrame.Angles(0, math.pi, 0)
	end
	local function ramie(A, nazwa: string): CFrame?
		local t = A.model and A.model:FindFirstChild(nazwa)
		return if t and t:IsA("BasePart") then t.CFrame else nil
	end

	Scenki.kamienna_zbroja = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.35, k.czas)
			local z0 = A:cfZiemi().Position
			local h = A.wpis.wysokosc
			local c0 = K.kuKamerze(z0)
			K.kurz(fx, z0, k.kier * 0, 6, 0.9, 7)
			-- z ziemi wyrywają się kolejno trzy głazy
			for i, q in { { -2.9, 0.5 }, { 2.8, 0.9 }, { -1.7, 2.3 } } do
				K.po(fx, (i - 1) * T * 0.1, function()
					local p = c0 * CFrame.new(q[1], 0.05, q[2])
					K.pokaz(fx, KOPIEC, { czas = T + 0.34 - i * 0.05, w = 1.15, cf = p, rosnie = 0.1, znika = 0.22 })
					K.rozrzut(fx, { GRUDA, KEPA }, { p = p.Position + V(0, 0.4, 0), ile = 2, sila = 4, gora = 12, czas = 0.6, podloga = z0.Y })
				end)
			end
			-- osiem głazów wchodzi na pochylony krąg, kręci się coraz szybciej i zaciska na kocie
			K.ruch(fx, T, function(b)
				local l = {}
				for i = 1, 8 do
					l[i] = { rys = K.bryly(b, if i % 3 == 0 then GLAZ_ZYLA elseif i % 3 == 1 then GLAZ_A else GLAZ_B), kat = i / 8 * 6.283, o = (i % 3) * 0.1, w = K.r(0.85, 1.15), kr = K.r(-3, 3) }
				end
				return function(wiek, u)
					local p = A:cfZiemi().Position + V(0, h * 0.42, 0)
					local c = K.kuKamerze(p) * CFrame.Angles(rad(16), 0, rad(20))
					local zac = K.gladko((u - 0.72) / 0.28)
					for _, q in l do
						local wy = K.wybicie((u - q.o) / 0.42)
						local R = 3.2 * (1 - 0.72 * zac)
						local a = q.kat + 7.5 * u * u + 1.2 * u
						q.rys(c * CFrame.new(math.cos(a) * R, -h * 0.5 * (1 - wy), math.sin(a) * R * -1) * CFrame.Angles(wiek * q.kr, wiek * 4, 0), q.w * math.min(1, wy * 1.6) * (1 - 0.35 * zac))
					end
				end
			end)
		end,
		aura = function(fx, k)
			local A = k.A
			local z, h = k.ziemia, A.wpis.wysokosc
			K.blysk(fx, A, K.hex(ZLOTO), 0.1)
			-- zbroja zatrzaskuje się na ciele: tułów i oba barki idą za kośćmi kota
			local STOI = 1.05
			K.ruch(fx, STOI, function(b)
				local tors, lewy, prawy = K.bryly(b, ZBROJA), K.bryly(b, BARK), K.bryly(b, BARK)
				return function(wiek)
					local zam = 1 + 0.75 * math.exp(wiek * -16)
					local g = 0.8 * zam * (1 - K.gladko((wiek - STOI + 0.2) / 0.2))
					tors(tulow(A) * CFrame.new(0, -0.12, 0), g)
					for i, rys in { lewy, prawy } do
						local r = ramie(A, if i == 1 then "LeftUpperArm" else "RightUpperArm")
						if r then
							rys(r * CFrame.new((if i == 1 then -0.16 else 0.16) * zam, 0.26 * zam, 0), g * 0.9)
						else
							rys(CFrame.new(z), 0)
						end
					end
				end
			end)
			-- zygzak światła i odłamki po obu stronach
			local c = K.kuKamerze(z + V(0, h * 0.42, 0)) * CFrame.new(0, 0, 1.5)
			K.pokaz(fx, ZYGZAK, { czas = 0.3, w = 1.15, cf = c, rosnie = 0.05, znika = 0.18 })
			K.wachlarz(fx, { ODPRYSK, ISKRA }, { p = z + V(0, h * 0.42, 0), ile = 8, R0 = 1.3, R1 = 3.8, czas = 0.5, w = 1, blizej = 0.8, obrot = 160 })
			-- bruk wypiętrza się dookoła
			K.pokaz(fx, BRUK, { czas = 1.35, w = 1, rosnie = 0.14, znika = 0.3, ruch = function(wiek)
				return K.kuKamerze(z) * CFrame.new(0, 0.12 - 0.5 * math.exp(wiek * -14), 0), 1
			end })
			K.kurz(fx, z, k.kier * 0, 6, 0.8, 12)
			K.po(fx, 0.16, function()
				K.rozrzut(fx, { ODPRYSK, GRUDA, ISKRA }, { p = z + V(0, h * 0.4, 0), ile = 6, sila = 10, gora = 13, czas = 0.8, podloga = z.Y })
			end)
		end,
	}

	-- stan: pas sześciu głazów ze złotą żyłą krąży nisko wokół kota; gdy ktoś go uderzy, głaz odbija cios łukami światła
	Efekty.WYGLADY.kamienny_pas = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.45)
		local gl = {}
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		for i = 1, 6 do
			gl[i] = { rys = K.bryly(b, GLAZ_PASA), kat = i / 6 * 6.283, w = if i % 2 == 0 then 0.82 else 1.08 }
		end
		function o:rysuj(cf)
			local w = math.clamp(self.w.wysokosc / 5.5, 0.8, 1.6)
			local R = (1.95 - 0.35 * self.pulsy / 0.45) * w
			local c = K.kuKamerze(cf.Position + V(0, self.w.wysokosc * 0.27, 0)) * CFrame.Angles(rad(13), 0, 0)
			for i, q in gl do
				local a = q.kat + self.wiek * 0.8
				local x = c * CFrame.new(math.cos(a) * R, 0.1 * math.sin(self.wiek * 2.6 + i), math.sin(a) * R)
				q.rys(x * CFrame.Angles(0, math.pi / 2 - a, 0), q.w * w * 0.92 * K.sprezyscie(self.wiek / 0.3))
			end
		end
		function o:trafiony(p: Vector3, kier: Vector3)
			local c = K.kuKamerze(p) * CFrame.new(0, 0, 1.2)
			local zn = if math.sign(kier:Dot(c.RightVector)) > 0 then -1 else 1 -- łuki wracają tam, skąd przyszedł cios
			K.pokaz(fx, GLAZ_PASA, { czas = 0.42, w = 1.7, rosnie = 0.06, znika = 0.16, cf = c * CFrame.new(-0.3 * zn, 0, 0) })
			K.pokaz(fx, ODBICIE, { czas = 0.42, w = 0.8, rosnie = 0.05, znika = 0.2, ruch = function(_, u)
				return c * CFrame.new(1.7 * zn * K.wybicie(u), 0.5 * u, 0.2) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0.35), 0.75 + 0.5 * u
			end })
			K.rozrzut(fx, { ODPRYSK }, { p = p, ile = 1, sila = 8, gora = 10, czas = 0.7, podloga = o.aktor:cfZiemi().Position.Y, kier = kier * -1 })
		end
		return o
	end
end

------------------------------------------------------------------ SKY BLADE
local function ostrzeNiebios(K, Scenki, Efekty)
	local LOD, LOD_JASNY, LOD_CIEMNY, BIEL = "#93D4FF", "#D9F2FF", "#4FA9F0", "#FFFFFF"
	local ZLOTO, ZLOTO_JASNE = "#FFC63C", "#FFE48C"
	-- złoto bez poświaty: w świetle Lasu zwykłe żółte złoto robi się oliwkowe
	local MAT, MAT_JASNE, MAT_CIEMNE = "#FF9F26", "#FFC152", "#DB7A1C"
	local CHMURA, CHMURA_CIEN = "#FFFFFF", "#D3CFF0"
	local STAL, STAL_JASNA, STAL_CIEMNA = "#9AA3B4", "#C3CBD8", "#6E778C"
	local SKALA, SKALA_JASNA = "#92909A", "#B9B6BE"

	-- złote skrzydło jelca: trzy pióra od nasady w x = 0 w prawo, najdłuższe u góry, z końcem ściętym od spodu
	local function pioro(dl: number, szer: number, barwa: string)
		local x = dl * 0.55
		return { { "blok", x, szer, 0.36, x / 2, 0, 0, barwa }, { "klin", 0.36, szer, dl - x, (dl + x) / 2, 0, 0, barwa, 180, -90, 0 } }
	end
	local SKRZYDLO = K.razem({ pioro(2.35, 0.6, MAT_JASNE), 0.25, 0.34, 0, 0, 0, 21 }, { pioro(1.95, 0.58, MAT), 0.3, -0.02, 0.03, 0, 0, 9 }, { pioro(1.4, 0.54, MAT_CIEMNE), 0.3, -0.36, 0.06, 0, 0, -4 })

	-- wielki miecz ostrzem w dół; czubek w (0, 0, 0)
	local MIECZ = K.przedmiot("miecz", K.razem({ {
		{ "blok", 0.8, 4.3, 0.5, -0.4, 3.55, 0, LOD_JASNY, neon = true }, { "blok", 0.8, 4.3, 0.5, 0.4, 3.55, 0, LOD, neon = true },
		{ "blok", 0.26, 3.9, 0.62, 0, 3.5, 0, BIEL, neon = true },
		{ "blok", 0.5, 1.3, 0.5, 0, 6.7, 0, LOD_CIEMNY }, { "kula", 0.98, 0.98, 0.98, 0, 7.65, 0, MAT },
		{ "blok", 1.05, 1.05, 0.74, 0, 5.85, 0, MAT, 0, 0, 45 }, { "blok", 0.55, 0.55, 0.86, 0, 5.85, 0, MAT_JASNE, 0, 0, 45 },
	} }, { K.zab(1.45, 1.6, 0.5, LOD, LOD_JASNY, true), 0, 1.42, 0, 0, 0, 180 }, { SKRZYDLO, 0.1, 5.9, 0 }, { K.lustro(SKRZYDLO), -0.1, 5.9, 0 }))
	-- mały miecz do kręgu: czubek w (0, 0, 0)
	local MIECZYK = K.przedmiot("mieczyk", K.razem({ K.zab(2.5, 0.72, 0.36, LOD, LOD_JASNY, true), 0, 2.3, 0, 0, 0, 180 }, { { { "blok", 1.5, 0.3, 0.42, 0, 2.4, 0, MAT }, { "blok", 0.26, 0.7, 0.26, 0, 2.85, 0, LOD_CIEMNY }, { "kula", 0.42, 0.42, 0.42, 0, 3.3, 0, MAT_JASNE } } }))

	-- kłąb chmury (biały wierzch, fioletowawy spód) i złota dziura w niebie
	local KLAB = K.przedmiot("klab", { { "kula", 1.9, 1.9, 1.9, 0, 0, 0, CHMURA }, { "elipsa", 2.1, 1.1, 1.9, 0, -0.5, 0, CHMURA_CIEN }, { "kula", 1.2, 1.2, 1.2, 0.75, 0.3, 0.2, CHMURA } })
	local DZIURA = K.przedmiot("dziura", { { "elipsa", 4.6, 0.5, 4.6, 0, 0, 0, ZLOTO, neon = true }, { "elipsa", 3, 0.66, 3, 0, 0, 0, ZLOTO_JASNE, neon = true } })

	-- pasy światła za spadającym mieczem
	local PASY = K.przedmiot("pasy", { { "blok", 0.4, 6.4, 0.3, -1.15, 1.2, 0, BIEL, neon = true }, { "blok", 0.46, 8, 0.3, -0.42, 0, 0, LOD, neon = true }, { "blok", 0.46, 7.2, 0.3, 0.42, 0.8, 0, LOD_JASNY, neon = true }, { "blok", 0.4, 6, 0.3, 1.15, 1.6, 0, ZLOTO, neon = true } })

	-- słup światła do wieńca, pióro, odłamek
	local SLUP = K.przedmiot("slup", { { "klin", 0.5, 0.75, 0.95, 0, 2.55, 0, BIEL, 0, 90, 0, neon = true }, { "blok", 0.95, 2.4, 0.5, 0, 1, 0, LOD, neon = true } })
	local PIORO = K.przedmiot("zlote_pioro", K.razem({ K.szrama(1.7, 0.56, 0.18, MAT), -0.1, 0.15, 0, 0, 0, 90 }, { { { "blok", 0.13, 0.62, 0.13, 0.08, -0.82, 0, MAT_CIEMNE, 0, 0, 10 } } }))
	local ODLAMEK = K.przedmiot("odlamek_nieba", K.romb(1, 0.5, 0.34, LOD_JASNY, LOD, 0.62, true))
	local KORALIK = K.przedmiot("koralik", { { "kula", 0.42, 0.42, 0.42, 0, 0, 0, MAT } })

	-- szczelina po mieczu (płasko, wzdłuż osi ku widzowi), cztery płyty i dwa złote skrzydła
	local slad = { { "blok", 1.15, 0.16, 4.2, 0, 0, 0, LOD_CIEMNY, neon = true }, { "blok", 0.62, 0.22, 3.6, 0, 0.02, 0, "#D8F4FF", neon = true } }
	for i, q in { { -1.75, -1.45, 14 }, { 1.75, -1.45, -14 }, { -1.6, 1.5, -10 }, { 1.6, 1.5, 10 } } do
		table.insert(slad, { "blok", 1.5, 0.42, 1.15, q[1], 0.05, q[2], if i % 2 == 0 then SKALA_JASNA else SKALA, 0, q[3], if q[1] < 0 then -13 else 13 })
	end
	local SLAD = K.przedmiot("szczelina_miecza", K.razem({ slad }, { SKRZYDLO, 0.7, 0.45, 0.1, -48 }, { K.lustro(SKRZYDLO), -0.7, 0.45, 0.1, -48 }))

	-- przecięty puklerz (stan: zdarty pancerz): dwie połówki i świecące cięcie
	local function polowa(zn: number)
		local a = K.luk({ R = 1.22, szer = 0.34, gr = 0.42, n = 5, od = -78, do_ = 78, barwy = { STAL_JASNA, STAL } })
		local l = K.razem({ a }, { { { "blok", 0.62, 1.75, 0.3, 0.42, 0, 0, STAL }, { "blok", 0.4, 1.15, 0.3, 0.86, 0, 0, STAL_CIEMNA }, { "blok", 0.42, 0.42, 0.44, 0.28, 0, 0, STAL_JASNA, 0, 0, 45 } } })
		return if zn > 0 then l else K.lustro(l)
	end
	local PUKLERZ = K.przedmiot("puklerz", K.razem({ { { "walec", 0.2, 2.3, 2.3, 0, 0, -0.02, STAL_CIEMNA, 0, 90, 0 } } }, { polowa(1), 0.12, -0.12, 0, 0, 0, -5 }, { polowa(-1), -0.12, 0.12, 0, 0, 0, -5 }, { { { "blok", 0.17, 1, 0.5, 0.06, 0.95, 0, LOD_JASNY, 0, 0, 16, neon = true }, { "blok", 0.17, 1, 0.5, 0.02, 0, 0, LOD, 0, 0, -18, neon = true }, { "blok", 0.17, 1, 0.5, -0.04, -0.95, 0, LOD_JASNY, 0, 0, 16, neon = true } } }))

	local LOT = 0.22
	Scenki.miecz_z_nieba = {
		start = function(fx, k)
			local D, s = k.D, math.max(k.s, 1) -- cios specjalny jest wielki także przy małym wrogu
			local T = math.max(0.36, k.czas)
			local z = D:cfZiemi().Position
			local widz = K.przodKamery(z)
			local _, zn = K.ukladCiosu(z, k.kier)
			-- niebo otwiera się nad wrogiem: krąg chmur, złoty środek, z dziury wychyla się czubek miecza
			local wysoko = math.clamp(D.wpis.wysokosc + 2.2, 7, 9.4)
			local niebo = z + V(0, wysoko, 0) + widz * 0.6
			K.krag(fx, niebo, KLAB, { ile = 9, R = 2.7 * s, czas = T + 0.03, w = 0.86 * s, kolejno = 0.08, rosnie = 0.14, znika = 0.14, losowo = 0.18, doWidza = true, ruch = function(wiek, i, _, kat)
				return 1.12 - 0.12 * math.min(1, wiek * 5) + 0.02 * math.sin(wiek * 9 + i), -1.35 * s * math.sin(kat)
			end })
			K.pokaz(fx, DZIURA, { czas = T + 0.03, w = 0.92 * s, cf = K.kuKamerze(niebo) * CFrame.Angles(rad(27), 0, 0), rosnie = 0.18, znika = 0.12 })
			local cel = z + widz * (K.promienPostaci(D) * 0.75 + 0.9)
			if k.unik then
				cel += k.kier * 2.6
			end
			local cf = K.kuKamerze(cel) * CFrame.Angles(0, 0, rad(-6 * zn))
			local w = 0.66 * s -- Karol 24.12.2026 (zadanie: za duże efekty): było 0.86, miecz zasłaniał całego wroga
			K.ruch(fx, T + 0.95, function(b)
				local rys = K.bryly(b, MIECZ)
				local pasy: any = nil
				local start = T - LOT
				return function(wiek)
					local wyglada = K.gladko((wiek - 0.12) / math.max(0.1, start - 0.12))
					if wiek < start then
						-- sam czubek ostrza wystaje z chmur
						rys(K.kuKamerze(niebo) * CFrame.new(0, (0.4 - 2.4 * wyglada) * s, 0.4), w * math.min(1, wiek * 8), nil, function(i)
							return if i <= 3 or i == 8 or i == 9 then 1 else 0
						end)
						return
					end
					if not pasy then
						pasy = K.bryly(b, PASY)
					end
					local t = wiek - T
					local u = math.clamp((wiek - start) / LOT, 0, 1)
					local g = w * (1 - K.gladko((t - 0.7) / 0.24))
					if t < 0 then
						rys(cf * CFrame.new(0, (wysoko - 2) * (1 - u * u) - 0.8 * s * u, 0), g)
					else
						rys(cf * CFrame.new(0, -0.8 * s, 0) * CFrame.Angles(0, 0, rad(5) * math.sin(t * 46) * math.exp(t * -8)), g)
					end
					local gasnie = 1 - K.gladko((t + 0.02) / 0.16)
					pasy(cf * CFrame.new(0, 6 * s * (1 - 0.3 * u), -0.5) , 0.95 * s * math.min(1, u * 4), 1, function()
						return gasnie
					end)
				end
			end)
			if k.unik then
				K.po(fx, k.czas, function()
					local c = K.kuKamerze(V(cel.X, z.Y, cel.Z)) * CFrame.new(0, 0.1, 0)
					K.pokaz(fx, SLAD, { czas = 1.1, w = 0.9 * s, cf = c, rosnie = 0.1, znika = 0.3 })
					K.kurz(fx, V(cel.X, z.Y, cel.Z), k.kier, 7, 1.2 * s, 10)
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, z, p = math.max(k.s, 1), k.ziemia, k.punkt
			local widz = K.przodKamery(z)
			local przed = z + widz * (K.promienPostaci(k.D) * 0.75 + 0.9)
			K.blysk(fx, k.D, K.hex(LOD_JASNY), 0.1)
			K.pokaz(fx, SLAD, { czas = 1.6, w = 0.78 * s, cf = K.kuKamerze(przed) * CFrame.new(0, 0.1, 0), rosnie = 0.1, znika = 0.3 })
			K.kurz(fx, z, k.kier, 6, 1.3 * s, 12)
			if not k.krytyk then
				-- słupy światła wyskakują w kręgu, między nimi lecą złote pióra
				K.krag(fx, z, SLUP, { ile = 8, R = 3.1 * s, czas = 0.56, w = 0.8 * s, pochyl = 14, rosnie = 0.09, znika = 0.24, losowo = 0.25, przed = 0.35, ruch = function(wiek)
					return 0.8 + 0.35 * K.wybicie(wiek / 0.4), 0
				end })
			end
			K.wachlarz(fx, PIORO, { p = p + V(0, 0.4 * s, 0), ile = if k.krytyk then 3 else 6, od = -10, do_ = 190, R0 = 1.2 * s, R1 = 4.6 * s, czas = 0.8, w = 1.05 * s, blizej = 1.4, obrot = 70 })
			-- sześć mniejszych mieczy wbija się po kolei wokół wroga
			K.po(fx, if k.krytyk then 0.46 else 0.2, function()
				K.krag(fx, z, MIECZYK, { ile = if k.krytyk then 4 else 6, R = 3.5 * s, od = 30, do_ = 390, czas = 0.95, w = 0.92 * s, pochyl = 8, kolejno = 0.16, rosnie = 0.06, znika = 0.22, losowo = 0.05, przed = 0.75, ruch = function(wiek)
					local u = math.min(1, wiek / 0.09)
					return 1, (5 * (1 - u * u) - 0.35) * s
				end })
			end)
			K.po(fx, 0.14, function()
				K.rozrzut(fx, { ODLAMEK, KORALIK, PIORO }, { p = p, ile = if k.krytyk then 3 else 5, sila = 11, gora = 14, czas = 1, podloga = z.Y, w = s })
			end)
		end,
	}

	Efekty.WYGLADY.przeciety_puklerz = K.naGlowieAlboPiersi(PUKLERZ, {
		puls = 0.55, w = 0.78, gora = 1.5, y = 0.75, kiwa = 0.08, szczyt = 1.5, odpryski = { ODLAMEK, KORALIK }, ile = 4,
	}, { w = 0.82 })
end

------------------------------------------------------------------ SUN HAMMER
local function mlotSwiatla(K, Scenki, Efekty)
	local ZLOTO, ZLOTO_JASNE, ZAR, POMARANCZ = "#FFC02C", "#FFE07A", "#FFF7D6", "#F58A1C"
	local CZERWIEN, CZERWIEN_CIEMNA = "#DB2A30", "#9C1A26"
	local ZELAZO, ZELAZO_JASNE, ZELAZO_CIEMNE = "#7C8598", "#A3ACBD", "#565E72"
	local ZIEMIA = "#5B3A2C"

	-- młot w chwili uderzenia: obuch pionowo (lico w dół), trzonek w lewo; środek układu = środek obucha
	local mlot = {
		{ "blok", 2.3, 3.3, 2.3, 0, 0, 0, POMARANCZ, neon = true },
		{ "blok", 2.62, 0.42, 2.62, 0, -1.72, 0, ZAR, neon = true }, { "blok", 2.62, 0.42, 2.62, 0, 1.72, 0, ZAR, neon = true },
	}
	-- cegły: trzy rzędy na mijankę, wystają z zaprawy
	for i, q in { { -0.6, 0.98, 1.12 }, { 0.6, 0.98, 1.12 }, { -0.88, 0, 0.6 }, { 0, 0, 1.02 }, { 0.88, 0, 0.6 }, { -0.6, -0.98, 1.12 }, { 0.6, -0.98, 1.12 } } do
		table.insert(mlot, { "blok", q[3], 0.86, 2.5, q[1], q[2], 0, if i % 2 == 0 then ZLOTO_JASNE else ZLOTO, neon = true })
	end
	table.insert(mlot, { "blok", 3.7, 0.62, 0.62, -3, 0, 0, CZERWIEN })
	for i = 0, 2 do
		table.insert(mlot, { "blok", 0.32, 0.74, 0.74, -2 - i * 0.95, 0, 0, CZERWIEN_CIEMNA, 0, 0, 14 })
	end
	table.insert(mlot, { "blok", 0.85, 0.95, 0.95, -4.95, 0, 0, "#FF9F26" })
	local MLOT = K.przedmiot("mlot", mlot)
	local CEGLA = K.przedmiot("cegla", { { "blok", 1.15, 0.72, 0.8, 0, 0, 0, "#FF8F1E" }, { "blok", 0.92, 0.5, 0.9, -0.04, 0.05, 0, ZLOTO_JASNE, neon = true } })

	-- płyta wieńca „jak kawałek tortu” (podstawa w y = 0, węższa i biała od środka)
	local PLYTA = K.przedmiot("kawalek", { { "blok", 2.05, 0.7, 1.7, 0, 0, 0.3, "#F5861A" }, { "blok", 1.6, 0.34, 1.5, 0, 0.24, 0.15, ZLOTO, neon = true }, { "blok", 1.3, 0.8, 0.5, 0, 0.02, -0.75, ZAR, neon = true } })
	local PLOMIEN = K.przedmiot("plomien", K.zab(1.15, 0.72, 0.4, "#FFB02A", POMARANCZ, true))

	-- łuk zamachu z osobnych cegieł: od małych pomarańczowych do wielkich białych; promień 4,9 wokół końca trzonka
	local LUK, luk = 12, {}
	for i = 1, LUK do
		local x = (i - 0.5) / LUK
		local kat = 104 * (1 - x)
		local w = 0.34 + 0.72 * x
		luk[i] = { "blok", w, w, w, math.cos(rad(kat)) * (5.5 + 0.5 * (i % 2)), math.sin(rad(kat)) * (5.5 + 0.5 * (i % 2)), 0, if x > 0.72 then ZAR elseif x > 0.42 then ZLOTO_JASNE elseif x > 0.2 then ZLOTO else POMARANCZ, 0, 0, kat, neon = true }
	end
	local SMUGA = K.przedmiot("smuga_cegiel", luk)

	-- odcisk młota w ziemi (kwadrat narożnikiem do widza) i żelazny gwóźdź
	local odcisk = { { "blok", 3.7, 0.16, 3.7, 0, 0, 0, ZLOTO, 0, 45, 0, neon = true }, { "blok", 3.2, 0.22, 3.2, 0, 0.01, 0, ZLOTO_JASNE, 0, 45, 0, neon = true }, { "blok", 2.6, 0.28, 2.6, 0, 0.02, 0, ZIEMIA, 0, 45, 0 } }
	for _, a in { 38, 142, 218, 322 } do
		table.insert(odcisk, { "blok", 1.3, 0.16, 0.2, math.cos(rad(a)) * 2.75, 0.02, math.sin(rad(a)) * 2.2, "#4A2E22", 0, a * -1 + 14, 0 })
	end
	local ODCISK = K.przedmiot("odcisk_mlota", odcisk)
	-- główka w y = 0, trzpień w dół
	local GWOZDZ = K.przedmiot("gwozdz", K.razem({ { { "walec", 0.42, 1.7, 1.7, 0, 0, 0, ZELAZO, 0, 0, 90 }, { "walec", 0.2, 1.45, 1.45, 0, 0.2, 0, ZELAZO_JASNE, 0, 0, 90 }, { "blok", 0.55, 1.1, 0.55, 0, -0.7, 0, ZELAZO_CIEMNE, 0, 20, 0 } } }, { K.zab(0.6, 0.55, 0.5, ZELAZO, ZELAZO_CIEMNE), 0, -1.2, 0, 0, 0, 180 }))
	local ISKRA = K.przedmiot("iskra_slonca", K.romb(0.9, 0.42, 0.24, ZLOTO_JASNE, POMARANCZ, 0.5, true))
	local SZMATKA = K.przedmiot("szmatka", { { "blok", 0.85, 0.6, 0.12, 0, 0, 0, CZERWIEN, 0, 14, 12 }, { "klin", 0.12, 0.4, 0.5, 0.55, -0.12, 0.06, CZERWIEN_CIEMNA, 0, -80, -12 } })

	-- mały młotek ze smugą (stan: ogłuszenie): trzonkiem do środka kręgu
	local MLOTEK = K.przedmiot("mlotek", K.razem({ {
		{ "blok", 1.15, 0.72, 0.72, 0, 0.62, 0, "#FF8F1E" }, { "blok", 0.26, 0.86, 0.86, -0.6, 0.62, 0, "#FFB93E" }, { "blok", 0.26, 0.86, 0.86, 0.6, 0.62, 0, "#FFB93E" },
		{ "blok", 0.26, 1.1, 0.26, 0, -0.2, 0, CZERWIEN }, { "blok", 0.36, 0.3, 0.36, 0, -0.8, 0, "#FF9F26" },
	} }))
	local WSTAZKA = K.przedmiot("wstazka", K.luk({ R = 2.05, szer = 0.22, gr = 0.34, n = 4, od = 0, do_ = 58, barwy = { ZLOTO, ZLOTO, POMARANCZ, POMARANCZ }, neon = true }))
	local PUSTY = K.przedmiot("srodek_kregu", { { "kula", 0.05, 0.05, 0.05, 0, 0, 0, ZLOTO } })

	Scenki.sloneczny_mlot = {
		start = function(fx, k)
			local A, D, s = k.A, k.D, math.max(k.s, 1)
			local T = math.max(0.36, k.czas)
			local OBROT = 0.24
			local hs = 0.84 * s
			local z = D:cfZiemi().Position
			local ciala = math.min(D.wpis.szerokosc, D.wpis.glebokosc, D.wpis.wysokosc * 0.6) * 0.5 + 0.4
			-- uderza w ziemię tuż przed wrogiem (w środku wielkiego potwora nie byłoby go widać)
			local cel = z + K.przodKamery(z) * (ciala + 0.7 * s) - k.kier * (if k.unik then -2.2 else 0.5) * s
			local bok = k.kier:Cross(Vector3.yAxis)
			local reka = cel - k.kier * 4.9 * hs + V(0, 1.95 * hs, 0)
			local function mlotKat(kat: number, w: number): CFrame
				local os_ = k.kier * math.cos(kat) + Vector3.yAxis * math.sin(kat)
				return CFrame.fromMatrix(reka + os_ * 4.9 * w, os_, Vector3.yAxis * math.cos(kat) - k.kier * math.sin(kat), bok)
			end
			-- obuch składa się z cegieł nad Wojownikiem, potem młot zatacza łuk na wroga
			K.ruch(fx, T + 0.52, function(b)
				local rys = K.bryly(b, MLOT)
				return function(wiek)
					local t = wiek - T
					local u = math.clamp((wiek - (T - OBROT)) / OBROT, 0, 1)
					local kat = rad(104) * (1 - u ^ 2.2) + rad(12) * math.sin(math.pi * math.clamp(wiek / (T - OBROT), 0, 1)) * (1 - u)
					local ros = 0.7 + 0.3 * K.gladko(u * 1.6)
					local g = hs * ros * (1 - K.gladko((t - 0.34) / 0.18))
					if t > 0.12 then
						kat = rad(38) * K.wybicie((t - 0.12) / 0.34) -- odbija się w górę i odsłania odcisk
					elseif t > 0 then
						kat = rad(4) * math.abs(math.sin(t * 24))
					end
					rys(mlotKat(kat, hs * ros), g, nil, function(i)
						-- trzonek jest od razu, cegły doskakują po kolei
						return if i > 10 then math.min(1, wiek * 12) else K.sprezyscie((wiek - (if i <= 3 then 0.02 * i else 0.03 + (i - 3) * 0.022)) / 0.09)
					end)
				end
			end)
			K.zlatuja(fx, { CEGLA }, function()
				return mlotKat(rad(104), hs * 0.7).Position
			end, { ile = 5, R = 3.2 * s, czas = T - OBROT + 0.04, w = 0.95 * s, z = 1.4 })
			-- za obuchem zostaje łuk z cegieł światła
			K.po(fx, math.max(0, k.czas - OBROT), function()
				local cf = CFrame.fromMatrix(reka, k.kier, Vector3.yAxis, bok)
				K.pokaz(fx, SMUGA, { czas = OBROT + 0.24, w = hs, rosnie = 0, znika = 0, ruch = function(wiek)
					local glowa = math.min(1, wiek / OBROT) ^ 2.2
					local ogon = 1.15 * K.gladko((wiek - OBROT * 0.7) / 0.28)
					return cf, 1, nil, function(i)
						local x = (i - 0.5) / LUK
						return math.clamp((glowa - x) * 9, 0, 1) * math.clamp((x - ogon) * 6 + 0.2, 0, 1)
					end
				end })
			end)
			-- odcisk młota i gwóźdź, który wyskakuje ze środka
			K.po(fx, k.czas + 0.1, function()
				local c = K.kuKamerze(V(cel.X, z.Y, cel.Z)) * CFrame.new(0, 0.1, 0)
				K.pokaz(fx, ODCISK, { czas = 1.55, w = s, cf = c, rosnie = 0.08, znika = 0.3 })
				K.po(fx, 0.16, function()
					K.pokaz(fx, GWOZDZ, { czas = 1.36, w = s, rosnie = 0, znika = 0.25, ruch = function(wiek)
						return c * CFrame.new(0, (0.25 + 1.05 * K.sprezyscie(wiek / 0.26)) * s, 0) * CFrame.Angles(0, 0, rad(7) * math.sin(wiek * 30) * math.exp(wiek * -6)), math.min(1, wiek * 14)
					end })
				end)
			end)
		end,
		trafienie = function(fx, k)
			local s, z = math.max(k.s, 1), k.ziemia
			K.blysk(fx, k.D, K.hex(ZLOTO_JASNE), 0.1)
			K.kurz(fx, z, k.kier, 5, 1.1 * s, 15)
			-- osiem złotych płyt unosi się jak kawałki tortu
			if not k.krytyk then
				K.krag(fx, z, PLYTA, { ile = 8, R = 3.3 * s, czas = 0.6, w = 0.95 * s, pochyl = -24, wys = 0.5 * s, rosnie = 0.09, znika = 0.24, losowo = 0.06, przed = 0.5, ruch = function(wiek)
					return 0.85 + 0.3 * K.wybicie(wiek / 0.35), 0.9 * s * math.sin(math.pi * math.min(1, wiek / 0.6))
				end })
			end
			-- cegły podskakują, pod nimi tańczą płomyki
			K.krag(fx, z, CEGLA, { ile = 8, R = 2.8 * s, od = 22, do_ = 382, czas = 0.95, w = s, rosnie = 0.06, znika = 0.25, losowo = 0.2, przed = 0.6, ruch = function(wiek, i)
				local t = wiek * (1 + 0.1 * (i % 3))
				return 1 + 0.9 * K.wybicie(wiek / 0.8), math.max(0.3, 13 * t - 21 * t * t) * 0.9 * s, CFrame.Angles(wiek * 7, 0, wiek * (4 + i % 3))
			end })
			K.po(fx, if k.krytyk then 0.3 else 0.08, function()
				K.krag(fx, z, PLOMIEN, { ile = 10, R = 3.4 * s, czas = 0.85, w = 1.05 * s, kolejno = 0.05, rosnie = 0.1, znika = 0.3, losowo = 0.25, doWidza = true, przed = 0.6, ruch = function(wiek, i)
					return 1, 0, CFrame.Angles(0, 0, 0.16 * math.sin(wiek * 19 + i * 2)), 0.9 + 0.22 * math.sin(wiek * 23 + i * 1.7)
				end })
			end)
			K.po(fx, 0.18, function()
				K.rozrzut(fx, { CEGLA, ISKRA, SZMATKA, GWOZDZ }, { p = k.punkt, ile = if k.krytyk then 3 else 6, sila = 11, gora = 14, czas = 1, podloga = z.Y, w = 0.72 * s })
			end)
		end,
	}

	Efekty.WYGLADY.mloteczki = K.naGlowieAlboPiersi(PUSTY, {
		puls = 0.6, w = 0.72, gora = 1.35, y = 0.75, prosto = true, kiwa = 0.03, szczyt = 1.3, odpryski = { ISKRA }, ile = 5,
		dodatki = function(b)
			local l = {}
			for i = 1, 3 do
				l[i] = { K.bryly(b, MLOTEK), K.bryly(b, WSTAZKA) }
			end
			return function(baza, wiek, puls, _, g)
				-- krąg pochylony ku widzowi, młotki stoją przodem i stukają przy tyknięciu
				local krag = baza * CFrame.Angles(rad(-54), 0, 0)
				for i, q in l do
					local a = wiek * 3.2 + i * 2.094
					local p = (krag * CFrame.new(math.cos(a) * 2.05 * g, math.sin(a) * 2.05 * g, 0)).Position
					q[1](CFrame.new(p) * (baza - baza.Position) * CFrame.new(0, 0.5 * g, 0) * CFrame.Angles(0, 0, -0.35 * math.cos(a) - 0.9 * puls * math.abs(math.sin(wiek * 14))), 0.86 * g)
					q[2](krag * CFrame.Angles(0, 0, a - rad(84)), g)
				end
			end
		end,
	}, { w = 0.82 })
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	local K, Scenki = ScenkiWalki.narzedzia, ScenkiWalki.SCENKI
	ciecie(K, Scenki)
	miazdzacyCios(K, Scenki, Efekty3D)
	dzikiePazury(K, Scenki, Efekty3D)
	ciosTarcza(K, Scenki, Efekty3D)
	kamiennaSkora(K, Scenki, Efekty3D)
	ostrzeNiebios(K, Scenki, Efekty3D)
	mlotSwiatla(K, Scenki, Efekty3D)
end

return M
