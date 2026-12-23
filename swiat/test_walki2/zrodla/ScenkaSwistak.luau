--[[
	ScenkaSwistak — umiejętności Świstaka Skalnika (Cragtooth Marmot, Góry) według arkuszy
	assets/refs/vfx_umiejetnosci/gory_pickaxe_flurry.jpg i gory_piercing_whistle.jpg (D-326). Jedna umiejętność = jedna funkcja niżej.

	  rozszarpanie  Pickaxe Flurry    kilof kręci się nad świstakiem i rozmnaża: pięć kilofów staje wokół kota jak płatki kwiatu i
	                                  wszystkie walą do środka; z ziemi wyłamują się łupkowe płyty z kryształami; krwawienie =
	                                  pęknięte serce z kamienia, w którym tkwi mały kilof
	  skupienie     Piercing Whistle  zawijasy powietrza zlatują się do pyszczka, przed nim rośnie wielki gwizdek i dmucha: pierścienie
	                                  dźwięku i nuty; wokół świstaka krąży krąg nut; skupienie = czerwona opaska z klejnotem

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	swistak_skalnik = {
		rozszarpanie = { styl = "wrecz", wstrzas = 0.55, kamera = "boczny", scenka = "burza_kilofow", stop = 0.08, nazwa = "Pickaxe Flurry", wyglady = { krwawienie = "serce_z_kilofem" } },
		skupienie = { styl = "na_siebie", aura = "gwizd", scenka = "wielki_gwizdek", nazwa = "Piercing Whistle", wyglady = { skupienie = "czerwona_opaska" } },
	},
}
local rad = math.rad
local V = Vector3.new
local STAL, STAL_J, STAL_B = "#5868A6", "#8A98D4", "#E4EEF8"
local DREWNO, DREWNO_J = "#8E4822", "#C06A3A"
local CZERW, CZERW_J = "#C2281C", "#EE4A36"
local ZLOTO, ZLOTO_J = "#FA8020", "#FFA03C"

------------------------------------------------------------------ PICKAXE FLURRY
local function kilofy(K, Scenki, Efekty)
	local ruch, po, gladko, sprezyscie = K.ruch, K.po, K.gladko, K.sprezyscie
	local LUPEK, LUPEK_J, LUPEK_C = "#4C4462", "#6C6088", "#302A44"
	local KRYSZ, KRYSZ_J = "#2A6CF0", "#5CA4FF"

	-- kilof: głowica u góry (+Y), koniec trzonka u dołu, środek w (0, 0, 0)
	local ramie = K.razem({ { { "blok", 0.95, 0.6, 0.5, 0.74, 1.24, 0, STAL_J, 0, 0, -14 }, { "blok", 0.8, 0.16, 0.56, 0.8, 1.5, 0, STAL_B, 0, 0, -14 } } }, { K.zab(1.25, 0.58, 0.42, STAL_J, STAL), 1.12, 1.16, 0, 0, 0, -116 })
	local kilof = K.razem({ ramie }, { K.lustro(ramie) }, { { { "blok", 0.46, 3.3, 0.46, 0, -0.3, 0, DREWNO }, { "blok", 0.6, 1, 0.6, 0, -0.9, 0, CZERW }, { "blok", 0.84, 0.84, 0.7, 0, 1.28, 0, STAL }, { "blok", 0.5, 0.42, 0.56, 0, 1.84, 0, DREWNO_J } } })
	local KILOF = K.przedmiot("kilof", kilof)
	-- potrójny ślad: trzy równoległe sierpy, każdy mniejszy
	local slady = {}
	for i, R in { 3.6, 2.5, 1.5 } do
		-- stalowy sierp z jasną krawędzią (kolory na zmianę wyglądałyby jak klawisze)
		table.insert(slady, { K.luk({ R = R, szer = 0.62 - 0.08 * i, gr = 0.3, n = 7, od = 8, do_ = 128, barwy = { STAL_J }, ostro = true }) })
		table.insert(slady, { K.luk({ R = R + 0.2, szer = 0.2, gr = 0.36, n = 5, od = 18, do_ = 118, barwy = { STAL_B }, ostro = true }) })
	end
	local SLADY = K.przedmiot("trzy_sierpy", K.razem(table.unpack(slady)))
	-- pasy ruchu wokół kręcącego się kilofa
	local PASY = K.przedmiot("pasy_wirowania", K.razem({ K.luk({ R = 2.3, szer = 0.36, gr = 0.3, n = 6, od = 15, do_ = 150, barwy = { STAL_B }, ostro = true }) }, { K.luk({ R = 2.3, szer = 0.36, gr = 0.3, n = 6, od = 195, do_ = 330, barwy = { STAL_J }, ostro = true }) }))
	-- łupkowa płyta wyłamana z ziemi, kryształy i drobiazgi
	local PLYTA = K.przedmiot("lupkowa_plyta", { { "blok", 1.7, 1.5, 0.5, 0, 0.6, 0, LUPEK, 0, 0, 7 }, { "blok", 1.2, 1.1, 0.6, -0.12, 0.8, 0, LUPEK_J, 0, 0, -12 } })
	local KRYSZTAL = K.przedmiot("niebieski_krysztal", K.zab(1.7, 0.84, 0.7, KRYSZ_J, KRYSZ, true))
	local KRYSZTALEK = K.przedmiot("krysztalek_w_locie", K.romb(1.2, 0.7, 0.5, KRYSZ_J, KRYSZ, 0.55, true))
	local BRYLKA = K.przedmiot("zlota_brylka", { { "blok", 0.66, 0.6, 0.6, 0, 0, 0, ZLOTO_J, 20, 30, 12 }, { "blok", 0.5, 0.72, 0.5, 0.04, 0, 0, ZLOTO, 40, 10, 34 } })
	local LUPINA = K.przedmiot("odprysk_lupka", { { "blok", 0.9, 0.44, 0.7, 0, 0, 0, LUPEK, 12, 20, 14 }, { "blok", 0.6, 0.5, 0.5, 0.1, 0.06, 0, LUPEK_J, 20, 50, 4 } })
	local DRZAZGA = K.przedmiot("drzazga_trzonka", { { "blok", 1.2, 0.26, 0.26, 0, 0, 0, DREWNO_J }, { "blok", 0.7, 0.2, 0.3, 0.3, 0.12, 0, DREWNO, 0, 0, 12 } })
	-- ślad: łupkowa płyta z dołkiem i pięcioma rysami od kilofów, na brzegu kryształki
	local slad = { { "walec", 0.24, 5.6, 5.6, 0, 0, 0, LUPEK, 0, 0, 90 }, { "blok", 4.4, 0.24, 4.4, 0, 0.01, 0, LUPEK, 0, 45, 0 }, { "walec", 0.3, 4.2, 4.2, 0, 0, 0, LUPEK_J, 0, 0, 90 }, { "walec", 0.34, 1.9, 1.9, 0, 0, 0, LUPEK_C, 0, 0, 90 } }
	for i = 1, 5 do
		local a = i * 72 + 18
		table.insert(slad, { "blok", 1.5, 0.4, 0.24, math.cos(rad(a)) * 1.7, 0, math.sin(rad(a)) * 1.7, LUPEK_C, 0, -a + 8, 0 })
		table.insert(slad, { "rog", 0.5, 0.9, 0.5, math.cos(rad(a + 36)) * 2.7, 0.36, math.sin(rad(a + 36)) * 2.7, if i % 2 == 0 then KRYSZ else KRYSZ_J, 0, a * 2, 0, neon = true })
	end
	local SLAD = K.przedmiot("plyta_z_dolkiem", slad)

	-- pięć kilofów wokół punktu: stają kolejno, celują głowicami do środka i walą razem w chwili `cel`
	local function kwiat(fx, srodek: () -> Vector3, cel: number, w: number, ile: number)
		ruch(fx, cel + 0.2, function(b)
			local l = {}
			for i = 1, ile do
				l[i] = { rys = K.bryly(b, KILOF), kat = rad(90 + 360 / ile * (i - 1)), t = 0.045 * (i - 1) }
			end
			return function(wiek)
				local c = K.kuKamerze(srodek()) * CFrame.new(0, 0, 0.5)
				local ruszaj = math.clamp((wiek - cel + 0.15) / 0.15, 0, 1)
				local wraca = gladko((wiek - cel) / 0.34)
				local wiruje = 0.9 * (1 - gladko(wiek / math.max(cel - 0.12, 0.1)))
				for _, q in l do
					local a = q.kat + wiruje
					-- najpierw głowicą na zewnątrz (jak na arkuszu), tuż przed ciosem przewraca się głowicą do środka
					local obrot = math.pi * gladko((wiek - cel + 0.24) / 0.2)
					-- groty stają dookoła celu, nie w jego środku: kota widać między nimi
					local R = (4 - 1.3 * ruszaj ^ 2 + 2 * wraca) * w
					local g = 0.9 * w * sprezyscie((wiek - q.t) / 0.14) * (1 - gladko((wiek - cel - 0.05) / 0.14))
					q.rys(c * CFrame.new(math.cos(a) * R, math.sin(a) * R, 0) * CFrame.Angles(0, 0, a - math.pi / 2 + obrot + 1.6 * wraca), if wiek > q.t then g else 0)
				end
			end
		end)
	end

	Scenki.burza_kilofow = {
		start = function(fx, k)
			local A, D, T = k.A, k.D, math.max(0.4, k.czas)
			local z = D:cfZiemi().Position
			local za = z + k.kier * 3.6 - K.przodKamery(z) * 2.6
			local OD = T * 0.46
			-- kilof kręci się jak koło nad świstakiem
			ruch(fx, OD + 0.06, function(b)
				local rys, pas = K.bryly(b, KILOF), K.bryly(b, PASY)
				return function(wiek, u)
					local c = K.kuKamerze(A:cfZiemi().Position + V(0, A.wpis.wysokosc + 1.5, 0)) * CFrame.new(0, 0, 1)
					local g = 0.72 * sprezyscie(u / 0.2) * (1 - gladko((u - 0.84) / 0.16))
					rys(c * CFrame.Angles(0, 0, wiek * -19), g)
					pas(c * CFrame.Angles(rad(-62), 0, 0) * CFrame.Angles(0, 0, wiek * -15), g * 1.1)
				end
			end)
			K.zlatuja(fx, { LUPINA }, function()
				return A:cfZiemi().Position + V(0, A.wpis.wysokosc + 1.5, 0)
			end, { ile = 4, R = 3, czas = OD, w = 0.8, z = 0.8 })
			po(fx, OD, function()
				kwiat(fx, function()
					return if k.unik then za + V(0, 1.6, 0) else k.D:cfZiemi().Position + V(0, k.punkt.Y - k.ziemia.Y, 0)
				end, T - OD, if k.unik then 0.72 else math.max(0.95, k.s), 5)
			end)
			if k.unik then
				po(fx, T, function()
					K.krag(fx, za, { PLYTA, KRYSZTAL }, { ile = 7, R = 1.5, czas = 0.75, w = 0.72, pochyl = 28, rosnie = 0.1, znika = 0.22, losowo = 0.12 })
					K.rozrzut(fx, { LUPINA, BRYLKA }, { p = za + V(0, 0.8, 0), ile = 5, sila = 9, gora = 10, czas = 0.8, podloga = z.Y, w = 0.9 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 1), k.punkt, k.ziemia
			local R = math.max(2 * s, K.cialo(k.D) + 0.7)
			K.blysk(fx, k.D, K.hex(STAL_J), 0.1)
			-- trzy równoległe sierpy po stronie, w którą poszedł cios
			ruch(fx, 0.3, function(b)
				local rys = K.bryly(b, SLADY)
				local c, zn = K.ukladCiosu(p, k.kier)
				return function(wiek, u)
					rys(c * CFrame.new(zn * 0.9 * s, -0.6 * s, 1.1) * CFrame.Angles(0, if zn < 0 then math.pi else 0, rad(34 - 60 * gladko(wiek / 0.12))), s * 1.05 * sprezyscie(wiek / 0.07) * (1 - gladko((u - 0.6) / 0.4)))
				end
			end)
			-- łupkowe płyty wyłamują się z ziemi wokół kota, między nimi wychodzą kryształy
			po(fx, if k.krytyk then 0.16 else 0.02, function()
				K.krag(fx, z, { PLYTA }, { ile = 8, R = R, czas = if k.konczy then 0.55 else 0.92, w = 1.02 * s, pochyl = 34, wys = -0.1, kolejno = 0.1, rosnie = 0.11, znika = 0.2, losowo = 0.16, przed = 0.72 })
				K.krag(fx, z, { KRYSZTAL }, { ile = 7, R = R * 0.94, od = 22, do_ = 380, czas = if k.konczy then 0.52 else 0.95, w = 1.05 * s, pochyl = 22, kolejno = 0.12, rosnie = 0.16, znika = 0.22, losowo = 0.24, przed = 0.6 })
			end)
			po(fx, if k.krytyk then 0.36 else 0.06, function()
				K.rozrzut(fx, { LUPINA, KRYSZTALEK, BRYLKA, DRZAZGA }, { p = p, ile = if k.krytyk then 4 else 8, sila = 11, gora = 13, czas = 0.95, podloga = z.Y, w = 0.95 * s })
			end)
			po(fx, if k.konczy then 0.4 else 0.6, function()
				K.pokaz(fx, SLAD, { czas = 1.2, w = (R + 0.6) / 2.8, rosnie = 0.16, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0) })
			end)
		end,
	}

	-- stan: krwawienie = pęknięte kamienne serce, z boku tkwi w nim mały kilof, z dołu kapią dwie krople
	local SERCE = K.przedmiot("serce_z_kilofem", K.razem({ { { "blok", 1.5, 1.5, 1, 0, 1.36, 0, CZERW, 0, 0, 45 }, { "walec", 1, 1.5, 1.5, -0.53, 1.9, 0, CZERW_J, 0, 90, 0 }, { "walec", 1.02, 1.5, 1.5, 0.53, 1.9, 0, CZERW, 0, 90, 0 }, { "elipsa", 0.62, 0.5, 0.4, -0.62, 2.14, 0.42, "#FF8A90", 0, 0, 24 },
		{ "blok", 0.14, 0.62, 0.3, 0.22, 2, 0.42, "#4A0C1A", 0, 0, 22 }, { "blok", 0.14, 0.56, 0.3, 0.2, 1.54, 0.42, "#4A0C1A", 0, 0, -30 }, { "blok", 0.12, 0.5, 0.3, 0.22, 1.12, 0.42, "#4A0C1A", 0, 0, 24 } } }, { kilof, 1.16, 2.5, 0.35, 0, 0, 58, 0.5 }))
	local KROPLA = K.przedmiot("czerwona_kropla", { { "kula", 0.48, 0.48, 0.48, 0, -0.1, 0, CZERW_J }, { "elipsa", 0.4, 0.56, 0.4, 0, 0.02, 0, CZERW_J }, { "elipsa", 0.24, 0.6, 0.24, 0, 0.16, 0, CZERW_J } })
	Efekty.WYGLADY.serce_z_kilofem = K.stan(SERCE, {
		puls = 0.5, w = 0.72, gora = 0.52, tyl = 0.1, kiwa = 0.05, szczyt = 3.2, odpryski = { KROPLA, LUPINA }, ile = 4,
		dodatki = function(b)
			local l = { K.bryly(b, KROPLA), K.bryly(b, KROPLA) }
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local u = (wiek * (0.8 + 1.4 * puls) + i * 0.5) % 1
					rys(baza * CFrame.new((if i == 1 then -0.16 else 0.2) * g, (0.3 - 1.1 * u * u) * g, 0.3 * g), 1.2 * g * math.min(1, u * 5) * math.min(1, (1 - u) * 5))
				end
			end
		end,
	})
end

------------------------------------------------------------------ PIERCING WHISTLE
local function gwizdek(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local CYJAN, CYJAN_J, CYJAN_C = "#17A8B4", "#5FDCE2", "#0E6C7E"
	local SREBRO, SREBRO_C, BIEL = "#C9D3E2", "#9AA6BC", "#F2FBFF"

	-- gwizdek: okrągły brzuch w (0, 0, 0), ustnik w +X, u góry szczelina, z lewej czerwona pętla
	local GWIZDEK = K.przedmiot("wielki_gwizdek", K.razem({ { { "walec", 1.7, 3, 3, 0, 0, 0, SREBRO, 0, 90, 0 }, { "walec", 1.84, 2.1, 2.1, 0, 0, 0, CYJAN, 0, 90, 0 }, { "walec", 1.92, 1.2, 1.2, -0.06, 0.06, 0, CYJAN_J, 0, 90, 0 }, { "blok", 2.5, 1.3, 1.5, 1.6, 0.76, 0, CYJAN }, { "blok", 1.9, 0.4, 1.56, 1.9, 1.3, 0, CYJAN_J },
		{ "blok", 0.4, 1.6, 1.8, 2.9, 0.76, 0, SREBRO }, { "blok", 0.44, 0.9, 1.1, 2.94, 0.76, 0, CYJAN_C }, { "blok", 0.9, 0.5, 1, 0.5, 1.4, 0, "#123A48" }, { "blok", 0.6, 0.6, 0.7, -0.9, 1.4, 0, SREBRO_C } } },
		{ K.luk({ R = 1, szer = 0.34, gr = 0.7, n = 7, od = 40, do_ = 330, barwy = { CZERW_J, CZERW } }), -1.9, 0.9, 0 }))
	-- pierścień dźwięku o promieniu 1 (oś X)
	local PIERSCIEN = K.przedmiot("pierscien_dzwieku", K.razem({ K.luk({ R = 1, szer = 0.15, gr = 0.14, n = 8, barwy = { CYJAN_J, CYJAN_J, "#A6EEF2", CYJAN_J } }), 0, 0, 0, 0, 90, 0 }))
	-- zawijas powietrza: ogon w (0, 0, 0), zwój nad nim
	local ZAWIJAS = K.przedmiot("zawijas_powietrza", K.sznur({ { 0.25, 0.1, 0.14 }, { 0.8, 0.75, 0.34 }, { 0.92, 1.5, 0.44 }, { 0.45, 2.15, 0.48 }, { -0.35, 2.2, 0.46 }, { -0.85, 1.6, 0.42 }, { -0.55, 1, 0.36 }, { 0.08, 1.05, 0.3 }, { 0.2, 1.55, 0.22 } }, 0.3, 0.4, 0,
		{ CYJAN_J, CYJAN_J, CYJAN_J, CYJAN_J, CYJAN_J, "#A6EEF2", "#A6EEF2", BIEL, BIEL }, 2.5))
	-- nuty: podwójna i pojedyncza
	local NUTA2 = K.przedmiot("podwojna_nuta", { { "elipsa", 0.72, 0.54, 0.44, -0.62, -0.7, 0, CYJAN, 0, 0, 22 }, { "elipsa", 0.72, 0.54, 0.44, 0.5, -0.5, 0, CYJAN, 0, 0, 22 }, { "blok", 0.22, 1.5, 0.36, -0.36, 0.04, 0, CYJAN }, { "blok", 0.22, 1.5, 0.36, 0.76, 0.24, 0, CYJAN }, { "blok", 1.36, 0.46, 0.4, 0.2, 0.86, 0, CYJAN_J, 0, 0, 10 } })
	local NUTA1 = K.przedmiot("pojedyncza_nuta", { { "elipsa", 0.8, 0.58, 0.44, -0.2, -0.64, 0, SREBRO, 0, 0, 22 }, { "blok", 0.22, 1.6, 0.36, 0.1, 0.1, 0, SREBRO }, { "blok", 0.66, 0.3, 0.38, 0.36, 0.7, 0, CYJAN_J, 0, 0, -34 } })
	local KULKA = K.przedmiot("kulka_gwizdka", { { "kula", 0.8, 0.8, 0.8, 0, 0, 0, CYJAN } })
	local KRAG = K.przedmiot("krag_dzwieku", K.razem({ K.luk({ R = 1, szer = 0.06, gr = 0.05, n = 12, barwy = { CYJAN_J, "#8CE6EA" } }), 0, 0, 0, 90, 0, 0 }))
	-- fale wydmuchane w śniegu: dwa faliste pierścienie, środek pusty
	local fale = {}
	for i = 1, 22 do
		local wew = i > 12
		local n = if wew then 10 else 12
		local a = i * 360 / n
		local R = (if wew then 2 else 3) + 0.14 * (if i % 2 == 0 then 1 else -1)
		fale[i] = { "blok", if wew then 0.42 else 0.34, 0.08, R * 6.283 / n * 1.12, math.cos(rad(a)) * R, 0, math.sin(rad(a)) * R, if wew then "#8CE6EA" else BIEL, 0, -a, 0 }
	end
	local FALE = K.przedmiot("fale_w_sniegu", fale)

	local function pyszczek(k): Vector3
		return K.punktA(k.A, "Pocisk", 0.6)
	end
	-- środek gwizdka: tuż przed pyszczkiem i trochę niżej, żeby nie wchodził pod paski życia
	local function przyPyszczku(k): CFrame
		return K.kuKamerze(pyszczek(k) + k.kier * 1.9) * CFrame.new(0, -0.7, 1)
	end

	Scenki.wielki_gwizdek = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.35, k.czas)
			-- zawijasy powietrza zlatują się ze wszystkich stron do pyszczka
			ruch(fx, T, function(b)
				local l = {}
				for i = 1, 5 do
					l[i] = { K.bryly(b, ZAWIJAS), rad(i * 72 + 20), 0.09 * (i - 1) }
				end
				return function(wiek)
					local c = K.kuKamerze(pyszczek(k)) * CFrame.new(0, 0, 0.9)
					for _, q in l do
						local u = math.clamp((wiek / T - q[3]) / 0.56, 0, 1)
						local R = 3.2 * (1 - u ^ 1.7)
						local a = q[2] + 1.3 * (1 - u)
						q[1](c * CFrame.new(math.cos(a) * R, math.sin(a) * R * 0.86, 0) * CFrame.Angles(0, 0, a - math.pi / 2), 0.62 * math.min(1, u * 7) * (if u >= 1 then 0 else 1 - 0.6 * u))
					end
				end
			end)
			-- wielki gwizdek wyrasta przed pyszczkiem i nadyma się
			ruch(fx, T * 0.6 + 0.62, function(b)
				local rys = K.bryly(b, GWIZDEK)
				return function(wiek)
					local t = wiek - T * 0.6
					local p = pyszczek(k)
					local _, zn = K.ukladCiosu(p, k.kier)
					local c = przyPyszczku(k)
					local dmucha = math.clamp(t / 0.06, 0, 1) * (1 - gladko((t - 0.42) / 0.16))
					local g = 0.42 * sprezyscie(wiek / math.max(T * 0.34, 0.12)) * (1 + 0.2 * dmucha) * (1 - gladko((t - 0.46) / 0.16))
					rys(c * CFrame.Angles(0, if zn > 0 then math.pi else 0, 0) * CFrame.Angles(0, 0, rad(12) + 0.07 * math.sin(wiek * 70) * dmucha - 0.2 * dmucha), g, 1 - 0.12 * dmucha * math.sin(wiek * 40))
				end
			end)
			-- start trwa dłużej niż zamach: gwizdek ma dmuchać już w chwili gwizdu
		end,
		aura = function(fx, k)
			local A, z = k.A, k.ziemia
			local R = K.promienPostaci(A) + 0.5
			K.blysk(fx, A, K.hex(CYJAN_J), 0.1)
			-- fala dźwięku: trzy pierścienie rosną jeden za drugim
			for i = 1, 3 do
				po(fx, 0.1 * (i - 1), function()
					ruch(fx, 0.42, function(b)
						local rys = K.bryly(b, PIERSCIEN)
						return function(_, u)
							-- fale rosną PRZED gwizdkiem, twarzą do widza: zasłonięte do połowy wyglądały jak pazury,
							-- a duże wypadały z kadru, bo kamera stoi blisko
							local g = 0.2 + 0.6 * wybicie(u)
							rys((przyPyszczku(k) + k.kier * (0.1 + 0.4 * u)) * CFrame.new(0, 0.5, 1.1) * CFrame.Angles(0, rad(100), 0) * CFrame.Angles(u * 1.4, 0, 0), g * math.min(1, u * 8) * (1 - gladko((u - 0.6) / 0.4)))
						end
					end)
				end)
			end
			-- nuty wyskakują z gwizdka
			K.rozrzut(fx, { NUTA2, NUTA1, KULKA }, { p = przyPyszczku(k).Position + V(0, 0.4, 0), ile = 4, sila = 6, gora = 9, czas = 0.8, podloga = z.Y, w = 0.5, kier = k.kier })
			-- wokół świstaka krąży niski krąg: na zmianę nuta i zawijas
			po(fx, 0.12, function()
				ruch(fx, 0.95, function(b)
					local krag, l = K.bryly(b, KRAG), {}
					for i = 1, 6 do
						l[i] = K.bryly(b, if i % 2 == 1 then (if i == 3 then NUTA1 else NUTA2) else ZAWIJAS)
					end
					return function(wiek, u)
						local c = K.kuKamerze(z) * CFrame.new(0, 0.7, 0)
						local g = sprezyscie(wiek / 0.16) * (1 - gladko((u - 0.8) / 0.2))
						krag(c, R * g)
						for i, rys in l do
							local a = i * 1.047 + wiek * 1.9
							local skok = 0.3 * math.abs(math.sin(wiek * 9 + i))
							rys(c * CFrame.new(math.cos(a) * R * g, (if i % 2 == 1 then 0.62 else 0) + skok, math.sin(a) * R * g), (if i % 2 == 1 then 0.62 else 0.5) * g)
						end
					end
				end)
			end)
			po(fx, 0.04, function()
				K.pokaz(fx, FALE, { czas = 1.3, w = R * 0.94 / 3, rosnie = 0.2, znika = 0.3, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.07, 0), 1 + 0.05 * math.sin(wiek * 12)
				end })
			end)
		end,
	}

	-- stan: skupienie = czerwona opaska na czole z cyjanowym klejnotem, dwa końce powiewają z tyłu
	Efekty.WYGLADY.czerwona_opaska = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.5)
		local q = aktor.wpis.wysokosc / 3.535
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		-- pas wokół głowy (oś pionowa), węzeł z tyłu, klejnot z przodu (−Z = przód postaci)
		local PAS = {}
		for i = 1, 10 do
			local a = i * 36 + 18
			PAS[i] = { ks = "blok", wym = V(0.24, 0.52, 0.84), poz = V(math.cos(rad(a)) * 1.2, 0, math.sin(rad(a)) * 1.14), rot = CFrame.Angles(0, rad(-a), 0), kolor = K.hex(if i % 2 == 0 then CZERW else CZERW_J), mat = Enum.Material.SmoothPlastic }
		end
		table.insert(PAS, { ks = "blok", wym = V(0.62, 0.62, 0.2), poz = V(0, 0.02, -1.3), rot = CFrame.Angles(0, 0, math.pi / 4), kolor = K.naNeon("#4FE8EE"), mat = Enum.Material.Neon })
		table.insert(PAS, { ks = "kula", wym = V(0.66, 0.66, 0.66), poz = V(0, 0.04, 1.3), kolor = K.hex(CZERW_J), mat = Enum.Material.SmoothPlastic })
		local pas, konce = K.bryly(b, PAS), {}
		for i = 1, 2 do
			konce[i] = {}
			for j = 1, 4 do
				konce[i][j] = b("blok", K.hex(if j % 2 == 0 then CZERW else CZERW_J))
			end
		end
		function o:rysuj(cf)
			local puls = self.pulsy / 0.5
			local g = q * sprezyscie(self.wiek / 0.3)
			local glowa = aktor:punkt("Piers")
			local c = if glowa then glowa * CFrame.new(0, 0.5 * q, 1.05 * q) else cf * CFrame.new(0, aktor.wpis.wysokosc * 0.9, -0.5 * q)
			pas(c * CFrame.Angles(rad(-6), 0, 0), g * (1 + 0.08 * puls))
			for i, ogon in konce do
				-- końce falują do tyłu i trochę w bok
				local bok = if i == 1 then -1 else 1
				local p = c * CFrame.new(0, 0, 1.4 * g)
				for j, kawalek in ogon do
					local fala = 0.36 * math.sin(self.wiek * (8 + 6 * puls) - j * 0.9 + i)
					p *= CFrame.Angles(fala * 0.5 + (if j == 1 then -0.5 + 0.3 * i else 0.12), bok * (if j == 1 then 0.4 else 0.1 * math.sin(self.wiek * 5 + j)), 0)
					K.ust(kawalek, V(0.5 + 0.05 * j, 0.14, 0.62) * g, p * CFrame.new(0, 0, 0.28 * g))
					p *= CFrame.new(0, 0, 0.54 * g)
				end
			end
		end
		return o
	end
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	local K, Scenki = ScenkiWalki.narzedzia, ScenkiWalki.SCENKI
	kilofy(K, Scenki, Efekty3D)
	gwizdek(K, Scenki, Efekty3D)
end

return M
