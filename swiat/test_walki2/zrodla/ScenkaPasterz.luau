--[[
	ScenkaPasterz — umiejętności Kamiennego Pasterza (strażnik Gór) według arkuszy assets/refs/vfx_umiejetnosci/gory_bell_toll.jpg,
	gory_stone_sheep.jpg i gory_summit_wind.jpg (D-326). Jedna umiejętność = jedna funkcja niżej.

	  ogluszajace_uderzenie  Bell Toll    pod drewnianym hakiem buja się złoty dzwon → Pasterz ciska wielką laską, która wiruje jak
	                                      bumerang, a za nią ciągnie się półksiężyc z drewna → hak łapie kota, dookoła stają trzy złote
	                                      obręcze jak brama → zostaje granitowa płyta z rytem laski, a kot ma na głowie za duży kapelusz
	                                      pasterza i trzy dzwonki (ogłuszenie)
	  miazdzacy_cios         Stone Sheep  ze śniegu wyłamuje się głaz z rogami → wielka kamienna owca galopuje i taranuje kota, rozpada
	                                      się na głazy i wełnę, a trzy małe owieczki przeskakują nad kotem → ślady kopytek na śniegu,
	                                      nad pogiętą tarczą skaczą trzy owieczki (zdarty pancerz)
	  lodowy_pocisk          Summit Wind  wyrasta ośnieżony szczyt, z którego zwija się wiatr → leci zwój wiatru jak rulon → wokół kota
	                                      kręci się pięć obręczy wiatru i rozchodzi sześć zawijasów jak płatki → zaspy w wirze, a nad
	                                      kotem wisi własna śniegowa chmurka (spowolnienie)

	Pola czasu (styl, predkosc) są z wpisu krainy: swiat/gory_potwory/do_gry/walka.py; `zamach` jest tu tylko po to, żeby przy pocisku
	olbrzyma działał `dojazd` (kamera z boku podjeżdża do kota). Pasterz ma 16 studów, więc k.s = 1,5,
	a rzeczy wokół kota mierzymy do kota (`przyKocie`). Kształty: ScenkiWalki.narzedzia; wszystko w czasie sceny.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	kamienny_pasterz = {
		ogluszajace_uderzenie = { styl = "pocisk", pocisk = "pasterz_laska", predkosc = 16, grot = 1.5, kamera = false, zamach = 0.4, dojazd = 0.62, wstrzas = 0.9, scenka = "pasterz_hak_i_dzwon", stop = 0.1, nazwa = "Bell Toll", wyglady = { ogluszenie = "pasterz_kapelusz" } },
		miazdzacy_cios = { styl = "pocisk", pocisk = "pasterz_owca", predkosc = 15, grot = 0, kamera = false, zamach = 0.4, dojazd = 0.62, wstrzas = 0.8, scenka = "pasterz_kamienna_owca", stop = 0.09, nazwa = "Stone Sheep", wyglady = { zdarcie_pancerza = "pasterz_owce_nad_tarcza", ogluszenie = "pasterz_kapelusz" } },
		lodowy_pocisk = { styl = "pocisk", pocisk = "pasterz_zwoj_wiatru", predkosc = 16, grot = 1.6, zamach = 0.4, dojazd = 0.62, wstrzas = 0.5, scenka = "pasterz_wiatr_ze_szczytu", stop = 0.06, nazwa = "Summit Wind", wyglady = { spowolnienie = "pasterz_chmurka" } },
	},
}
local rad = math.rad
local V = Vector3.new
-- barwy z arkuszy: drewno, złoto, liliowy granit, śnieg z błękitem i fioletem, świerk; światło areny Gór przesuwa je w zieleń,
-- więc wpisane są bardziej czerwone i fioletowe niż na arkuszu
local DREWNO, DREWNO_J, DREWNO_C = "#A4552E", "#C06A3A", "#70351C"
local ZLOTO, ZLOTO_J, ZLOTO_C = "#FA8020", "#FFA03C", "#BC5418"
local GRAN, GRAN_J, GRAN_C, LEB = "#927098", "#B892BC", "#6A5072", "#524058"
local SNIEG, SNIEG_C, SNIEG_F = "#F4F8FF", "#BCCEF6", "#DAB8EA"
local WIATR_N, WIATR_NJ = "#6AA8F4", "#A2CEFA"
local SWIERK, SWIERK_J, SZYSZKA = "#2C7A44", "#46A05A", "#A04A24"
local CZERW = "#C2281C"

-- wielkość rzeczy wokół kota: k.s jest tu zawsze 1,5 od wzrostu Pasterza, a kot ma ok. 4,4 studa
local function przyKocie(K, D): number
	return math.clamp(K.wzrostCelu(D) / 4.4, 0.9, 1.3)
end
-- dzwonek: korona w (0, 0, 0), kielich w dół; 5 brył
local function dzwon(w: number)
	return { { "blok", 0.22 * w, 0.3 * w, 0.22 * w, 0, 0, 0, ZLOTO_C }, { "elipsa", 0.84 * w, 0.8 * w, 0.84 * w, 0, -0.42 * w, 0, ZLOTO_J }, { "walec", 0.6 * w, 0.9 * w, 0.9 * w, 0, -0.72 * w, 0, ZLOTO, 0, 0, 90 },
		{ "walec", 0.24 * w, 1.24 * w, 1.24 * w, 0, -1.04 * w, 0, ZLOTO_J, 0, 0, 90 }, { "kula", 0.4 * w, 0.4 * w, 0.4 * w, 0, -1.22 * w, 0, ZLOTO_C } }
end
-- mały dzwonek: 3 bryły (przy obroży, wokół kapelusza, w odłamkach)
local function dzwonek(w: number)
	return { { "elipsa", 0.8 * w, 1.1 * w, 0.8 * w, 0, -0.45 * w, 0, ZLOTO }, { "walec", 0.24 * w, 1.1 * w, 1.1 * w, 0, -0.86 * w, 0, ZLOTO_J, 0, 0, 90 }, { "kula", 0.36 * w, 0.36 * w, 0.36 * w, 0, -1.02 * w, 0, ZLOTO_C } }
end
-- drobiazgi wspólne dla trzech umiejętności
local function drobiazgi(K)
	return {
		GALAZKA = K.przedmiot("pasterz_galazka", { { "blok", 1.5, 0.16, 0.16, -0.1, 0, 0, DREWNO_C }, { "blok", 0.24, 0.8, 0.2, 0.05, 0.26, 0, SWIERK_J, 0, 0, -42 }, { "blok", 0.24, 0.8, 0.2, 0.05, -0.26, 0, SWIERK, 0, 0, 42 }, { "blok", 0.24, 0.7, 0.2, 0.5, 0.22, 0, SWIERK, 0, 0, -42 }, { "blok", 0.24, 0.7, 0.2, 0.5, -0.22, 0, SWIERK_J, 0, 0, 42 } }),
		SZYSZKA = K.przedmiot("pasterz_szyszka", { { "walec", 0.36, 0.5, 0.5, 0, -0.32, 0, "#7A3F20", 0, 0, 90 }, { "walec", 0.36, 0.72, 0.72, 0, -0.04, 0, "#C86834", 0, 0, 90 }, { "elipsa", 0.54, 0.6, 0.54, 0, 0.26, 0, SZYSZKA } }),
		KAMIEN = K.przedmiot("pasterz_kamien", { { "blok", 0.8, 0.66, 0.74, 0, 0, 0, GRAN_J, 14, 26, 10 }, { "blok", 0.62, 0.8, 0.6, 0.06, 0.02, 0.04, GRAN, 40, 50, 24 } }),
		BRYLA = K.przedmiot("pasterz_bryla_sniegu", { { "blok", 0.9, 0.66, 0.8, 0, 0, 0, SNIEG, 12, 24, 14 }, { "blok", 0.64, 0.74, 0.66, 0.24, -0.04, 0.1, SNIEG_C, 30, 50, -20 } }),
		DZWONEK = K.przedmiot("pasterz_dzwonek", K.razem({ dzwonek(1), 0, 0.5, 0 })),
	}
end

------------------------------------------------------------------ BELL TOLL
local function laska(K, Scenki, Efekty, R)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie

	-- wielka laska: drzewce, zawinięty hak, na końcu haka dzwon; środek mniej więcej w połowie (wysokość ok. 8)
	local LASKA = K.przedmiot("pasterz_wielka_laska", K.razem({ { { "blok", 0.72, 3, 0.72, -0.1, -2.7, 0, DREWNO, 0, 0, 3 }, { "blok", 0.62, 2.9, 0.62, 0, 0.1, 0, DREWNO_J, 0, 0, -2 }, { "blok", 0.84, 0.5, 0.84, -0.1, -3.1, 0, DREWNO_C } } },
		{ K.luk({ R = 1.25, szer = 0.66, gr = 0.72, n = 8, od = -28, do_ = 196, barwy = { DREWNO, DREWNO_J } }), 1.2, 1.95, 0 }, { dzwon(1.25), 2.36, 1.15, 0 }))
	-- półksiężyc zamachu: słoje drewna, od środka złota krawędź
	local PL = 9
	local POLKSIEZYC = K.przedmiot("pasterz_polksiezyc", K.razem({ K.luk({ R = 4.1, szer = 1.7, gr = 0.4, n = PL, od = -20, do_ = 190, barwy = { DREWNO, DREWNO_J, DREWNO_C }, ostro = true }) }, { K.luk({ R = 2.62, szer = 0.42, gr = 0.5, n = PL, od = -8, do_ = 178, barwy = { ZLOTO_J, ZLOTO }, ostro = true }) }))
	-- zbieranie: dzwon pod hakiem i dwa złote łuki po bokach
	local HAK_M = K.przedmiot("pasterz_hak_z_dzwonem", K.razem({ K.luk({ R = 0.8, szer = 0.44, gr = 0.5, n = 6, od = 30, do_ = 280, barwy = { DREWNO, DREWNO_J } }), 0, 1.5, 0 }, { dzwon(1.9), 0.1, 0.7, 0 }))
	local LUK_Z = K.przedmiot("pasterz_zloty_luk", K.luk({ R = 2.5, szer = 0.62, gr = 0.4, n = 7, od = -48, do_ = 48, barwy = { ZLOTO_J, ZLOTO }, ostro = true }))
	-- hak wokół kota: otwarta obręcz przy ziemi, z niej wyrasta zawijas z dzwonem (po stronie +X)
	local HAK = K.przedmiot("pasterz_hak_wokol", K.razem({ K.luk({ R = 2.3, szer = 0.66, gr = 0.62, n = 12, od = 24, do_ = 352, barwy = { DREWNO, DREWNO_J } }), 0, 0, 0, -90 },
		{ K.luk({ R = 0.86, szer = 0.56, gr = 0.6, n = 6, od = -20, do_ = 186, barwy = { DREWNO_J, DREWNO } }), 3.1, 1.3, 0 }, { { { "blok", 0.6, 1.5, 0.6, 2.24, 0.7, 0, DREWNO } } }, { dzwon(1), 3.9, 1, 0 }))
	-- złota obręcz stojąca jak brama (otwarta u dołu), R = 1
	local OBRECZ = K.przedmiot("pasterz_obrecz", K.luk({ R = 1, szer = 0.12, gr = 0.14, n = 11, od = -32, do_ = 212, barwy = { ZLOTO_J, ZLOTO } }))
	-- płyta granitu z rytem laski, pęknięciami i mchem (płasko: X w prawo, −Z w głąb)
	local plyta = { { { { "walec", 0.22, 6, 6, 0, 0, 0, GRAN_C, 0, 0, 90 }, { "walec", 0.28, 5.6, 5.6, 0, 0, 0, GRAN_J, 0, 0, 90 } } } }
	for i, q in { { 25, 1.3, 2.1 }, { 105, 1, 2.2 }, { 205, 1.4, 2 }, { 300, 1.2, 2.1 } } do
		local a = rad(q[1])
		table.insert(plyta, { { { "blok", q[2], 0.1, 0.14, math.cos(a) * q[3], 0.13, math.sin(a) * -q[3], GRAN_C, 0, q[1] + 16 * (i % 2), 0 } } })
		table.insert(plyta, { { { "elipsa", 1.15, 0.5, 0.8, math.cos(a + 0.5) * 2.85, 0.06, math.sin(a + 0.5) * -2.85, if i % 2 == 0 then SWIERK_J else SWIERK, 0, q[1], 0 } } })
	end
	table.insert(plyta, { K.razem({ K.luk({ R = 0.72, szer = 0.34, gr = 0.12, n = 6, od = -40, do_ = 190, barwy = { GRAN_C } }), 0.5, 0.75, 0 }, { { { "blok", 0.34, 2.4, 0.12, -0.5, -0.5, 0, GRAN_C, 0, 0, -12 } } }), 0, 0.12, 0, -90 })
	local PLYTA = K.przedmiot("pasterz_plyta", K.razem(table.unpack(plyta)))
	local PATYK = K.przedmiot("pasterz_patyk", { { "blok", 1.1, 0.26, 0.26, 0, 0, 0, DREWNO }, { "blok", 0.5, 0.2, 0.2, 0.16, 0.22, 0, DREWNO_J, 0, 0, 48 } })
	-- stan: za duży kapelusz pasterza, przekrzywiony, z załamanym czubkiem
	local KAPELUSZ = K.przedmiot("pasterz_kapelusz", { { "walec", 0.24, 3.1, 3.1, 0, 0, 0, DREWNO, 0, 0, 90 }, { "blok", 1.1, 0.22, 2.5, -1.2, 0.08, 0, DREWNO_J, 0, 0, -14 }, { "walec", 0.36, 1.74, 1.74, 0, 0.24, 0, DREWNO_C, 0, 0, 90 }, { "walec", 0.6, 1.6, 1.6, 0, 0.6, 0, DREWNO_J, 0, 0, 90 },
		{ "walec", 0.62, 1.2, 1.2, -0.1, 1.06, 0, DREWNO, 0, 0, 98 }, { "walec", 0.6, 0.8, 0.8, -0.06, 1.46, 0, DREWNO_J, 0, 0, 70 }, { "elipsa", 0.86, 0.46, 0.46, 0.34, 1.6, 0, DREWNO, 0, 0, -28 } })

	Efekty.POCISKI.pasterz_laska = K.pocisk(function(b)
		local la, pk, g = K.bryly(b, LASKA), K.bryly(b, POLKSIEZYC), { K.bryly(b, R.GALAZKA), K.bryly(b, R.GALAZKA) }
		return function(c, wiek, u)
			local w = (0.95 - 0.2 * u) * math.min(1, wiek * 10)
			local e = c * CFrame.new(-1.2, 1.1 + 0.7 * math.sin(math.pi * u), 0)
			local a = -wiek * 15
			la(e * CFrame.Angles(0, 0, a) * CFrame.new(0, 0.3 * w, 0.15), w)
			pk(e * CFrame.Angles(0, 0, a + 0.5), 0.98 * w, nil, function(i)
				return math.clamp(u * 5 - ((i - 1) % PL) * 0.12, 0, 1)
			end)
			for i, rys in g do
				rys(c * CFrame.new(-4.6 - 1.4 * i, 1.3 * math.sin(wiek * 9 + i * 2.6), 0.5) * CFrame.Angles(0, 0, wiek * 11 * (if i == 1 then 1 else -1)), 1.5 * math.clamp(wiek * 7 - i * 0.4, 0, 1))
			end
		end
	end)

	-- hak łapie to, co stoi w `gdzie()`, i zaciska się; bok = 1: zawijas z dzwonem w prawo na ekranie
	local function lapie(fx, gdzie: () -> Vector3, w: number, bok: number, czas: number)
		K.pokaz(fx, HAK, { czas = czas, w = w, rosnie = 0, znika = 0.18, ruch = function(wiek)
			local spada = 1 - math.min(1, wiek / 0.09)
			local zacisk = 1 + 0.35 * math.exp(wiek * -11) + 0.05 * math.exp(wiek * -5) * math.sin(wiek * 40)
			return K.kuKamerze(gdzie()) * CFrame.new(0, (0.55 + 3 * spada) * w, 0) * CFrame.Angles(0, (if bok < 0 then math.pi else 0) + 0.35 * bok, 0) * CFrame.Angles(0, 0, 0.12 * math.exp(wiek * -6) * math.sin(wiek * 30)), zacisk
		end })
	end
	-- trzy złote obręcze stają jedna w drugiej jak brama i drżą od dźwięku
	local function brama(fx, z: Vector3, H: number, czas: number, ile: number)
		for i = 1, ile do
			po(fx, 0.07 * (i - 1), function()
				K.pokaz(fx, OBRECZ, { czas = czas - 0.05 * i, w = 1, rosnie = 0, znika = 0.2, ruch = function(wiek)
					local r = H * (0.66 + 0.17 * i)
					local drzy = math.exp(wiek * -5) * math.sin(wiek * 60 + i) * 0.05
					return K.kuKamerze(z) * CFrame.new(0, r * 0.52, 0.9 - 0.75 * i) * CFrame.Angles(0, 0.2 * math.sin(wiek * 9 + i * 2) * math.exp(wiek * -3), 0), r * (0.35 + 0.65 * sprezyscie(wiek / 0.18) + drzy)
				end })
			end)
		end
	end

	Scenki.pasterz_hak_i_dzwon = {
		start = function(fx, k)
			-- dzwon pod hakiem buja się przed Pasterzem (jego własny chowa się pod paskiem życia), po bokach dwa złote łuki
			local A, T = k.A, math.max(0.3, k.czas)
			local baza = A:cfZiemi().Position + k.kier * 4.2
			ruch(fx, T + 0.1, function(b)
				local h, l = K.bryly(b, HAK_M), { K.bryly(b, LUK_Z), K.bryly(b, LUK_Z) }
				return function(wiek, u)
					local c = K.kuKamerze(baza) * CFrame.new(0, 6.6, 4.5)
					local g = sprezyscie(wiek / 0.15) * (1 - gladko((u - 0.86) / 0.14))
					local buja = 0.55 * math.sin(wiek * 17)
					h(c * CFrame.new(0, 2.2, 0) * CFrame.Angles(0, 0, buja) * CFrame.new(0, -2.2, 0), 1.35 * g)
					for i, rys in l do
						local zn = if i == 1 then 1 else -1
						local fala = (wiek * 4 + i * 0.5) % 1
						rys(c * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0), g * (0.85 + 0.35 * fala))
					end
				end
			end)
		end,
		wypuszczenie = function(fx, k)
			if k.unik then
				-- pudło: hak łapie powietrze za kotem, brama staje pusta
				local w = przyKocie(K, k.D)
				local za = k.ziemia + k.kier * 5.6
				local _, zn = K.ukladCiosu(za, k.kier)
				po(fx, k.czas * 1.06, function()
					lapie(fx, function()
						return za
					end, 0.8 * w, -zn, 0.75)
					brama(fx, za, 3 * w, 0.7, 2)
					K.rozrzut(fx, { R.KAMIEN, PATYK, R.SZYSZKA }, { p = za + V(0, 0.8, 0), ile = 5, sila = 9, gora = 10, czas = 0.8, podloga = za.Y, w = 0.85 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local D, z = k.D, k.ziemia
			local w, h = przyKocie(K, D), K.wzrostCelu(D)
			local _, zn = K.ukladCiosu(z, k.kier)
			K.blysk(fx, D, K.hex(ZLOTO_J), 0.09)
			lapie(fx, function()
				return D:cfZiemi().Position
			end, math.max(0.95, (K.cialo(D) + 0.55) / 2.3), -zn, if k.konczy then 0.4 else 0.78)
			po(fx, if k.krytyk then 0.24 else 0.05, function()
				brama(fx, z, h * 0.92, if k.konczy then 0.4 else 0.82, if k.krytyk then 2 else 3)
			end)
			-- kamyki podskakują przy stopach bramy
			K.krag(fx, z, R.KAMIEN, { ile = if k.krytyk then 4 else 7, R = 2.9 * w, czas = 0.6, w = 0.95 * w, od = 20, do_ = 380, rosnie = 0.06, znika = 0.2, losowo = 0.25, przed = 0.7, ruch = function(wiek, i)
				return 1 + 0.35 * wybicie(wiek / 0.5), 1.5 * math.abs(math.sin(math.min(1, wiek / 0.55) * math.pi * 1.5)) * (1 - wiek), CFrame.Angles(wiek * 7, i, 0), 1
			end })
			po(fx, if k.krytyk then 0.45 else 0.14, function()
				K.rozrzut(fx, { R.GALAZKA, PATYK, R.SZYSZKA, R.DZWONEK, PATYK, R.SZYSZKA }, { p = z + V(0, h * 0.75, 0), ile = if k.krytyk then 3 else 6, sila = 11, gora = 14, czas = 1, podloga = z.Y, w = 0.95 * w })
			end)
			po(fx, 0.5, function()
				K.pokaz(fx, PLYTA, { czas = 1.3, w = 0.9 * w, rosnie = 0.16, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.1, 0) })
			end)
		end,
	}

	Efekty.WYGLADY.pasterz_kapelusz = K.stan(KAPELUSZ, {
		puls = 0.6, w = 0.86, gora = 0.86, tyl = 0.1, kiwa = 0.07, pochyl = 9, szczyt = 1.8, odpryski = { R.SZYSZKA, R.GALAZKA }, ile = 3,
		dodatki = function(b)
			local l = { K.bryly(b, R.DZWONEK), K.bryly(b, R.DZWONEK), K.bryly(b, R.DZWONEK) }
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local a = wiek * 3 + i * 2.094
					rys(baza * CFrame.new(math.cos(a) * 2 * g, (0.62 + 0.14 * math.sin(wiek * 5 + i)) * g, math.sin(a) * 1.7 * g) * CFrame.Angles(0, 0, 0.45 * math.sin(wiek * 12 + i * 2)), g * (0.66 + 0.25 * puls))
				end
			end
		end,
	})
end

------------------------------------------------------------------ STONE SHEEP
local function owca(K, Scenki, Efekty, R)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local ROG, ROG_C, TRAWA, TRAWA_J, STAL, STAL_J, STAL_C = "#D8AE80", "#B08054", "#3E8E3A", "#66B84C", "#8088A8", "#A8B0D0", "#545A7C"

	-- wielka kamienna owca bokiem, łbem w +X, kopyta w y = 0 (nogi osobno, bo galopują)
	local welna = { { "kula", 3.1, 3.1, 3.1, -0.2, 2.5, 0, GRAN } }
	for i, q in { { -1.75, 2.5, 0.1, 1.5 }, { -1.35, 1.5, 0.7, 1.35 }, { -1.05, 3.35, 0.65, 1.45 }, { 0.05, 3.85, 0.3, 1.5 }, { 1.05, 3.3, 0.6, 1.35 }, { -0.35, 2.55, 1.35, 1.5 }, { 0.85, 2.15, 1.15, 1.4 }, { 0.05, 1.35, 1, 1.35 }, { -1.15, 2.35, 1.1, 1.25 }, { -0.9, 3.4, -0.75, 1.3 }, { 0.7, 3.3, -0.7, 1.3 } } do
		local b = 1.12 * q[4]
		table.insert(welna, { "kula", b, b, b, q[1], q[2], q[3], if q[2] > 3.25 then (if i % 2 == 0 then SNIEG else "#E6CCEE") elseif i % 3 == 0 then "#D0AED6" elseif i % 3 == 1 then "#B08EB8" else "#DEC4E4" })
	end
	local rog = K.luk({ R = 0.62, szer = 0.42, gr = 0.46, n = 5, od = -70, do_ = 200, barwy = { ROG_C, ROG }, ostro = false })
	local OWCA = K.przedmiot("pasterz_wielka_owca", K.razem({ welna }, { { { "walec", 0.4, 1.9, 1.9, 1.5, 2.65, 0, CZERW, 0, 0, 22 }, { "blok", 1.5, 1.4, 1.3, 2.35, 3.05, 0, LEB, 0, 0, -14 }, { "blok", 0.95, 1.05, 1.1, 3.2, 2.72, 0, "#624E68", 0, 0, -14 }, { "blok", 0.36, 0.3, 0.9, 1.95, 3.1, 0.95, LEB, 0, -30, 0 } } }, { rog, 1.9, 3.8, 0.72 }, { rog, 1.9, 3.8, -0.72 }, { dzwonek(1), 2.1, 1.95, 0.5 }))
	local NOGA = K.przedmiot("pasterz_noga_owcy", { { "blok", 0.7, 1.9, 0.7, 0, -0.6, 0, LEB } })
	-- mała owieczka: 8 brył, środek w (0, 0, 0)
	local OWIECZKA = K.przedmiot("pasterz_owieczka", { { "elipsa", 1.9, 1.4, 1.4, 0, 0.1, 0, SNIEG }, { "elipsa", 1.05, 0.9, 1, -0.6, 0.3, 0.3, SNIEG_F }, { "elipsa", 1.05, 0.9, 1, 0.24, 0.42, 0.34, "#FFFFFF" }, { "blok", 0.74, 0.7, 0.66, 1.02, 0.2, 0, LEB, 0, 0, -16 }, { "blok", 0.24, 0.18, 1.1, 0.8, 0.42, 0, LEB },
		{ "blok", 0.26, 0.66, 0.84, 0.46, -0.72, 0, LEB, 0, 0, 24 }, { "blok", 0.26, 0.66, 0.84, -0.52, -0.72, 0, LEB, 0, 0, -24 } })
	-- głaz z rogami, wyłamuje się ze śniegu
	local GLAZ = K.przedmiot("pasterz_glaz_z_rogami", K.razem({ { { "blok", 2.5, 2.3, 2.3, 0, 0, 0, GRAN, 24, 20, 14 }, { "blok", 2.3, 2.4, 2.2, 0.06, 0.05, 0.1, GRAN_J, -20, 50, 38 }, { "blok", 2.2, 2, 2.4, -0.1, -0.2, 0, GRAN_C, 50, 10, -30 } } }, { rog, 1.05, 1.75, 0.3, 0, 0, 20, 1.1 }, { K.lustro(rog), -1.05, 1.75, 0.3, 0, 0, -20, 1.1 }))
	local KULKA = K.przedmiot("pasterz_kamienna_kula", { { "kula", 1.1, 1.1, 1.1, 0, 0, 0, GRAN }, { "blok", 0.74, 0.74, 0.74, 0.04, 0.06, 0.12, GRAN_J, 40, 30, 45 } })
	local WELNA = K.przedmiot("pasterz_klebek", { { "elipsa", 0.95, 0.7, 0.7, 0, 0, 0, "#FFF8E8" }, { "elipsa", 0.62, 0.56, 0.6, 0.3, 0.16, 0.1, "#F0E6D2" }, { "elipsa", 0.6, 0.5, 0.56, -0.28, 0.14, 0.12, "#FFFFFF" } })
	local KEPKA = K.przedmiot("pasterz_kepka_trawy", { { "klin", 0.16, 1.1, 0.3, 0, 0.5, 0, TRAWA_J, 0, 90, 0 }, { "klin", 0.16, 0.9, 0.3, -0.28, 0.38, 0, TRAWA, 0, 90, 22 }, { "klin", 0.16, 0.9, 0.3, 0.28, 0.38, 0, TRAWA, 0, -90, -22 } })
	-- ślad: śnieżny krąg z dwuczęściowymi kopytkami i trawą
	local slad = { { "walec", 0.18, 5.9, 5.9, 0, 0, 0, SNIEG_C, 0, 0, 90 }, { "walec", 0.24, 5.5, 5.5, 0, 0, 0, SNIEG, 0, 0, 90 } }
	for i = 0, 4 do
		local x, y = -1.8 + 0.9 * i, -1.4 + 0.7 * i + (if i % 2 == 0 then 0.5 else -0.5)
		for zn = -1, 1, 2 do
			table.insert(slad, { "elipsa", 0.66, 0.12, 0.3, x + 0.12 * zn, 0.12, -y + 0.19 * zn, "#8088C0", 0, 38 + 12 * zn, 0 })
		end
	end
	local kepka = { { "klin", 0.16, 0.9, 0.26, 0, 0.4, 0, TRAWA_J, 0, 90, 0 }, { "klin", 0.16, 0.7, 0.26, 0.26, 0.3, 0, TRAWA, 0, -90, -18 } }
	local SLAD = K.przedmiot("pasterz_kopytka", K.razem({ slad }, { kepka, -1.9, 0.1, -1.1 }, { kepka, 1.7, 0.1, 1.3 }))
	-- stan: pogięta stalowa tarcza pęknięta na dwie połowy
	local function polowa(zn: number)
		return { { "blok", 0.86, 1.3, 0.3, 0.44 * zn, 0.3, 0, STAL_C }, { "klin", 0.3, 0.95, 0.86, 0.44 * zn, -0.82, 0, STAL_C, 0, -90 * zn, 180 }, { "blok", 0.66, 1.1, 0.4, 0.4 * zn, 0.3, 0.02, if zn < 0 then STAL_J else STAL }, { "klin", 0.4, 0.72, 0.66, 0.4 * zn, -0.6, 0.02, if zn < 0 then STAL_J else STAL, 0, -90 * zn, 180 } }
	end
	local TARCZA = K.przedmiot("pasterz_pogieta_tarcza", K.razem({ polowa(-1), -0.14, 0, 0, 0, 18, 7 }, { polowa(1), 0.14, -0.14, 0.05, 0, -22, -13 }))
	local OWIECZKA_M = K.przedmiot("pasterz_owieczka_stanu", { { "elipsa", 0.86, 0.66, 0.6, 0, 0, 0, SNIEG }, { "blok", 0.32, 0.32, 0.3, 0.44, 0.06, 0, LEB, 0, 0, -14 }, { "blok", 0.46, 0.34, 0.34, 0, -0.32, 0, LEB } })

	-- pocisk istnieje tylko dla odtwarzacza (czas lotu): owcę prowadzi po ziemi faza „wypuszczenie”
	Efekty.POCISKI.pasterz_owca = K.pocisk(function()
		return function() end
	end)

	-- owca biegnie od `a` do `b` przez T sekund, potem dobieg(wiek) przesuwa ją i zmienia: przesunięcie, podskok, pochylenie, wielkość
	local function galop(fx, a: Vector3, m: Vector3, T: number, po_: number, w: number, dobieg)
		ruch(fx, T + po_, function(b)
			local cialo, nogi, snieg = K.bryly(b, OWCA), {}, {}
			for i = 1, 4 do
				nogi[i] = K.bryly(b, NOGA)
			end
			for i = 1, 4 do
				snieg[i] = K.bryly(b, if i % 2 == 0 then KEPKA else R.BRYLA)
			end
			local _, zn = K.ukladCiosu(a, m - a)
			return function(wiek)
				local u = math.min(1, wiek / T)
				local dx, skok, poch, g = 0, 0, 0, 1
				if wiek > T then
					dx, skok, poch, g = dobieg(wiek - T)
				end
				local faza = wiek * 21
				local bieg = if wiek > T then 0 else 1
				local p = a + (m - a) * (u ^ 1.25) + V(0, 0, 0)
				local e = K.kuKamerze(p) * CFrame.new(dx * zn, skok + 0.55 * math.abs(math.sin(faza * 0.5)) * bieg, 0) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0) * CFrame.Angles(0, 0, rad(poch) + 0.12 * math.sin(faza) * bieg)
				local ww = w * g * sprezyscie(wiek / 0.12)
				cialo(e, ww)
				for i, rys in nogi do
					local tyl = i <= 2
					rys(e * CFrame.new((if tyl then -1.15 else 1) * ww, 1.35 * ww, (if i % 2 == 0 then 0.75 else -0.75) * ww) * CFrame.Angles(0, 0, (if tyl then 0.85 else -0.85) * math.sin(faza + i * 0.35) * bieg), ww)
				end
				for i, rys in snieg do
					local t = (wiek * 3.4 + i * 0.25) % 1
					rys(K.kuKamerze(p) * CFrame.new((-2.4 - 2.6 * t - 0.3 * i) * w * zn, 1.7 * math.sin(math.pi * t) * w + 0.2, 0.9 - 0.5 * i) * CFrame.Angles(0, 0, t * 5), 1.05 * w * (1 - t) * bieg * math.min(1, wiek * 6))
				end
			end
		end)
	end
	-- trzy owieczki biegną gęsiego i przeskakują nad przeszkodą w `nad`; tz = kiedy pierwsza jest dokładnie nad nią
	local function stadko(fx, a: Vector3, nad: Vector3, tz: number, H: number, w: number)
		local droga = nad - a
		local dl = droga.Magnitude
		local n = droga / dl
		local PRED = 17
		ruch(fx, tz + 0.62, function(b)
			local l = { K.bryly(b, OWIECZKA), K.bryly(b, OWIECZKA), K.bryly(b, OWIECZKA) }
			local _, zn = K.ukladCiosu(a, n)
			return function(wiek, u)
				for i, rys in l do
					local x = (wiek - tz - 0.17 * (i - 1)) * PRED -- droga względem kota
					local s = math.clamp(x / 4.6, -1, 1)
					local luk = 1 - s * s
					local drobny = math.abs(math.sin(wiek * 20 + i)) * 0.35 * (1 - math.min(1, luk * 3))
					local jest = math.clamp((x + dl) * 0.7, 0, 1) * (1 - gladko((x - 5) / 1.6)) * (1 - gladko((u - 0.93) / 0.07))
					rys(K.kuKamerze(nad + n * x) * CFrame.new(0, 0.95 * w + H * luk + drobny, 0.3) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0) * CFrame.Angles(0, 0, -0.75 * s * (if luk > 0 then 1 else 0)), w * jest)
				end
			end
		end)
	end

	Scenki.pasterz_kamienna_owca = {
		start = function(fx, k)
			-- głaz z rogami wyłamuje się ze śniegu u stóp Pasterza
			local T = math.max(0.26, k.czas)
			local p = k.A:cfZiemi().Position + k.kier * 4.6
			K.krag(fx, p + K.przodKamery(p) * 3, R.BRYLA, { ile = 8, R = 1.9, czas = T + 0.3, w = 1.7, pochyl = 20, rosnie = 0.1, znika = 0.2, losowo = 0.2, ruch = function(wiek)
				return 1 + 0.25 * wybicie(wiek / 0.3), 0.3, nil, 1
			end })
			K.pokaz(fx, GLAZ, { czas = T + 0.06, w = 1.35, rosnie = 0, znika = 0.08, ruch = function(wiek)
				local u = math.min(1, wiek / T)
				return K.kuKamerze(p) * CFrame.new(0.12 * math.sin(wiek * 70), -1.6 + 3.6 * wybicie(u), 3) * CFrame.Angles(0, 0, 0.2 * math.sin(wiek * 30)), 1
			end })
		end,
		wypuszczenie = function(fx, k)
			local T, w = k.czas, 1.02
			local bok = K.przodKamery(k.ziemia)
			local a = k.A:cfZiemi().Position + k.kier * 5 + bok * 2.4
			if k.unik then
				-- pudło: owca przebiega obok i rozsypuje się za kotem, owieczki lecą za nią
				local za = k.ziemia + k.kier * 6.4 - bok * 1.6
				galop(fx, a, za, T * 1.25, 0.1, w, function(t)
					return 0, 0, 0, 1 - gladko(t / 0.1)
				end)
				po(fx, T * 1.25, function()
					K.rozrzut(fx, { KULKA, WELNA, R.KAMIEN, KULKA, WELNA }, { p = za + V(0, 1.6, 0), ile = 9, sila = 9, gora = 10, czas = 0.9, podloga = za.Y, w = 1.05 })
				end)
				stadko(fx, a, k.ziemia, T + 0.3, K.wzrostCelu(k.D) + 0.1, 0.8)
				return
			end
			-- wielka owca taranuje: staje przed kotem, odbija się i rozpada
			local m = k.ziemia - k.kier * (K.cialo(k.D) + 2.1) + bok * 0.3
			galop(fx, a, m, T, 0.2, w, function(t)
				local x = t / 0.2
				return -1.1 * wybicie(x), 0.9 * math.sin(math.pi * x), 16 * math.sin(math.pi * x), 1 - gladko((x - 0.72) / 0.28)
			end)
			if not k.konczy then
				stadko(fx, a, k.ziemia, T + 0.4, K.wzrostCelu(k.D) + 0.1, 0.82)
			end
		end,
		trafienie = function(fx, k)
			local D, z = k.D, k.ziemia
			local w, h = przyKocie(K, D), K.wzrostCelu(D)
			K.blysk(fx, D, K.hex(SNIEG_F), 0.09)
			-- głazy i wełna odskakują w kręgu
			po(fx, if k.krytyk then 0.2 else 0.06, function()
				K.krag(fx, z, { KULKA, WELNA, KULKA, R.BRYLA }, { ile = if k.krytyk then 5 else 9, R = 1.6 * w, czas = 0.72, w = 1.05 * w, od = 15, do_ = 375, rosnie = 0.07, znika = 0.22, losowo = 0.25, przed = 0.75, ruch = function(wiek, i)
					local x = math.min(1, wiek / 0.7)
					return 1 + 1.15 * wybicie(x), 0.5 + 2.1 * math.abs(math.sin(x * math.pi * 1.7)) * (1 - 0.6 * x), CFrame.Angles(wiek * 8, i * 2, 0), 1
				end })
			end)
			po(fx, if k.krytyk then 0.5 else 0.2, function()
				K.rozrzut(fx, { WELNA, R.DZWONEK, KEPKA, WELNA, KULKA }, { p = z + V(0, h * 0.7, 0) - k.kier * 1.5, ile = if k.krytyk then 2 else 4, sila = 10, gora = 14, czas = 1, podloga = z.Y, w = 0.95 * w })
			end)
			po(fx, 0.95, function()
				K.pokaz(fx, SLAD, { czas = 1.2, w = 0.88 * w, rosnie = 0.18, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.1, 0) })
			end)
		end,
	}

	Efekty.WYGLADY.pasterz_owce_nad_tarcza = K.stan(TARCZA, {
		puls = 0.6, w = 0.95, plecy = 1.65, y = -1.1, kiwa = 0.05, prosto = true, szczyt = 0.4, odpryski = { WELNA, R.KAMIEN }, ile = 4,
		dodatki = function(b)
			local l = { K.bryly(b, OWIECZKA_M), K.bryly(b, OWIECZKA_M), K.bryly(b, OWIECZKA_M) }
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local t = (wiek * 0.42 + i / 3) % 1
					local s = t * 2 - 1
					rys(baza * CFrame.new(1.45 * s * g, (0.62 + 1.15 * (1 - s * s)) * g, 0.2) * CFrame.Angles(0, 0, -0.8 * s), g * math.min(1, t * 7) * math.min(1, (1 - t) * 7) * (1 + 0.25 * puls))
				end
			end
		end,
	})
end

------------------------------------------------------------------ SUMMIT WIND
local function wiatr(K, Scenki, Efekty, R)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie

	-- zwój wiatru jak rulon: spirala z klocków i zwężający się ogon w −X; R0 → R1 = promienie zwoju, og = długość ogona, n / no = bryły
	local function zwoj(n: number, zwoje: number, R1: number, gr: number, gl: number, og: number, no: number, barwy, wygiecie: number)
		local pkt, krok = K.spirala(n, R1 * 0.16, R1, zwoje, -90 - 360 * zwoje)
		-- ciemniejszy krąg w środku zwoju: spirala wystaje z niego jak zawinięty brzeg i nie ma w niej dziur
		local l = { { "walec", gl * 0.6, R1 * 1.8, R1 * 1.8, 0, 0, 0, barwy[3], 0, 90, 0 } }
		for i, q in pkt do
			l[i + 1] = { "blok", krok * 1.12, gr * (0.5 + 0.3 * q[4]), gl * (0.72 + 0.28 * q[4]), q[1], q[2], 0, barwy[(i - 1) % 2 + 1], 0, 0, q[3] }
		end
		local yo = wygiecie
		for i = 1, no do
			local s = (i - 0.5) / no
			local dl = og / no
			local y = -R1 + yo * s * s
			table.insert(l, { "blok", dl * 1.12, gr * (1 - 0.8 * s), gl * (1 - 0.55 * s), -s * og, y, 0, barwy[(i - 1) % 2 + 1], 0, 0, -math.deg(math.atan2(2 * yo * s, og)) })
		end
		return l
	end
	local BL, BI, FI = { "#98C4FA", "#B8D8FD", "#2A70D0" }, { SNIEG, "#D8E0FA", "#7A9AE4" }, { "#E0C0F2", "#CCA4EC", "#8C5CC0" }
	local ZWOJ = K.przedmiot("pasterz_zwoj", zwoj(12, 1.7, 1.3, 0.46, 1.3, 5, 3, BL, 0.7))
	local ZWOJ_B = K.przedmiot("pasterz_zwoj_bialy", zwoj(8, 1.4, 0.95, 0.36, 0.95, 4, 2, BI, 0.4))
	local ZWOJ_F = K.przedmiot("pasterz_zwoj_fioletowy", K.razem({ zwoj(8, 1.4, 0.95, 0.36, 0.95, 4, 2, FI, 0.4), 0, 0, 0, 180 }))
	-- pierścień wiatru (płasko, R = 1)
	local PIERSCIEN = { K.przedmiot("pasterz_pierscien_blekitny", K.razem({ K.luk({ R = 1, szer = 0.2, gr = 0.12, n = 7, barwy = { WIATR_N, WIATR_NJ } }), 0, 0, 0, 90 })), K.przedmiot("pasterz_pierscien_fioletowy", K.razem({ K.luk({ R = 1, szer = 0.2, gr = 0.12, n = 8, barwy = { SNIEG, "#C09AEA" } }), 0, 0, 0, 90 })) }
	-- zawijas-płatek: ogon w (0, 0), zwój w górę (+Y)
	local function platek(barwy)
		return K.razem({ zwoj(5, 1.15, 0.66, 0.36, 0.6, 1.8, 1, barwy, 0.3), 0.62, 2, 0, 0, 0, 90 })
	end
	local PLATEK = { K.przedmiot("pasterz_platek_blekitny", platek({ "#98C4FA", "#B8D8FD", "#4A90E8" })), K.przedmiot("pasterz_platek_bialy", platek({ "#E0C0F2", "#CCA4EC", "#A878D8" })) }
	-- ośnieżony szczyt z dwoma świerkami; podstawa w y = 0
	local swierk = K.razem({ { { "blok", 0.24, 0.5, 0.24, 0, 0.2, 0, DREWNO_C } } }, { K.zab(0.95, 1.1, 0.8, SWIERK_J, SWIERK), 0, 0.35, 0 }, { K.zab(0.9, 0.8, 0.6, SWIERK_J, SWIERK), 0, 0.9, 0 })
	local SZCZYT = K.przedmiot("pasterz_szczyt", K.razem({ K.zab(3.4, 3.6, 2.2, GRAN_J, GRAN), 0, 0, -0.2 }, { K.zab(1.35, 1.44, 2.36, SNIEG, SNIEG_C), 0, 2.08, -0.2 }, { K.zab(2.1, 2.4, 1.9, GRAN, GRAN_C), 1.5, 0, 0.2 }, { K.zab(0.8, 0.94, 2, SNIEG, SNIEG_C), 1.5, 1.32, 0.2 },
		{ { { "blok", 2.6, 0.8, 1.7, -1.2, 0.2, 0.5, GRAN_C, 0, 14, 0 }, { "blok", 2.3, 0.3, 1.5, -1.2, 0.66, 0.5, SNIEG, 0, 14, 0 } } }, { swierk, -1.75, 0.75, 0.6 }, { swierk, -0.85, 0.75, 1, 0, 0, 0, 0.8 }))
	-- zaspy w wirze (płasko): cztery sierpy, środek pusty
	local zaspy = {}
	for i = 1, 4 do
		local a = i * 90
		table.insert(zaspy, { K.luk({ R = 2.5, szer = 1, gr = 0.4, n = 4, od = -52, do_ = 62, barwy = { SNIEG, SNIEG_C, "#FFFFFF" }, ostro = true }), math.cos(rad(a)) * 0.45, math.sin(rad(a)) * 0.45, 0, 0, 0, a })
	end
	local ZASPY = K.przedmiot("pasterz_zaspy", K.razem({ K.razem(table.unpack(zaspy)), 0, 0, 0, -90 }))
	-- stan: szaroniebieska chmurka z płaskim spodem
	local CHMURKA = K.przedmiot("pasterz_chmurka", { { "elipsa", 1.5, 1.2, 1.2, 0, 0.42, 0, "#A8B4E0" }, { "elipsa", 1.25, 1, 1.1, -0.82, 0.2, 0.05, "#929ED0" }, { "elipsa", 1.25, 1, 1.1, 0.84, 0.18, 0.05, "#929ED0" }, { "elipsa", 1.1, 0.86, 1, -0.35, 0.14, 0.4, "#B8C4EA" }, { "elipsa", 1, 0.8, 0.9, 0.42, 0.12, 0.42, "#A2AEDC" }, { "elipsa", 2.7, 0.44, 1.2, 0, -0.16, 0.05, "#727EB4" } })
	local SNIEZEK = K.przedmiot("pasterz_sniezek", { { "blok", 0.32, 0.32, 0.32, 0, 0, 0, "#FFFFFF", 30, 40, 20 } })

	-- trzy zwoje lecą razem: niebieski w środku, biały nad nim, fioletowy pod nim
	Efekty.POCISKI.pasterz_zwoj_wiatru = K.pocisk(function(b)
		local g, bi, f, dr = K.bryly(b, ZWOJ), K.bryly(b, ZWOJ_B), K.bryly(b, ZWOJ_F), { K.bryly(b, R.BRYLA), K.bryly(b, R.GALAZKA) }
		return function(c, wiek, u)
			local w = 1.25 * (0.4 + 0.6 * gladko(u / 0.5)) * math.min(1, wiek * 12)
			g(c * CFrame.new(0, 0.18 * math.sin(wiek * 14), 0) * CFrame.Angles(0, 0, 0.1 * math.sin(wiek * 14 + 1)), w)
			bi(c * CFrame.new(-1.5 * w, 1.75 * w + 0.2 * math.sin(wiek * 12 + 2), -0.4) * CFrame.Angles(0, 0, 0.08), w)
			f(c * CFrame.new(-1.9 * w, -1.75 * w + 0.2 * math.sin(wiek * 12 + 4), 0.4) * CFrame.Angles(0, 0, -0.08), w)
			for i, rys in dr do
				local a = wiek * 9 + i * 1.6
				rys(c * CFrame.new((-1.4 - 1.25 * i) * w, math.sin(a) * 1.9, math.cos(a) * 1.2) * CFrame.Angles(a, 0, a * 1.3), 1.15 * math.clamp(wiek * 8 - i * 0.4, 0, 1))
			end
		end
	end)

	-- lej z pierścieni: wąski u dołu, szeroki u góry; na końcu rozchodzi się i gaśnie
	local function lej(fx, gdzie: () -> Vector3, w: number, ile: number, czas: number, R0: number, H: number)
		ruch(fx, czas, function(b)
			local l = {}
			for i = 1, ile do
				l[i] = K.bryly(b, PIERSCIEN[(i - 1) % 2 + 1])
			end
			return function(wiek, u)
				local c = K.kuKamerze(gdzie())
				for i, rys in l do
					local x = (i - 1) / (ile - 1)
					local g = sprezyscie((wiek - 0.03 * i) / 0.14) * (1 - gladko((u - 0.78) / 0.22))
					local faza = wiek * 14 + i * 1.3
					rys(c * CFrame.new(0.22 * math.cos(faza) * w, (0.3 + H * x) * w, 0.22 * math.sin(faza) * w) * CFrame.Angles(rad(9), 0, rad(9) * math.sin(faza)) * CFrame.Angles(0, faza, 0), (R0 + 1.25 * x) * w * g * (1 + 0.5 * gladko((u - 0.72) / 0.28)))
				end
			end
		end)
	end

	Scenki.pasterz_wiatr_ze_szczytu = {
		start = function(fx, k)
			-- u stóp Pasterza wyrasta mały szczyt, a z jego czubka zwija się wiatr
			local T = math.max(0.26, k.czas)
			local p = k.A:cfZiemi().Position + k.kier * 4.4
			local c, zn = K.ukladCiosu(p, k.kier)
			K.pokaz(fx, SZCZYT, { czas = T + 0.24, w = 1.5, rosnie = 0, znika = 0.18, ruch = function(wiek)
				return c * CFrame.new(0, -3.4 * (1 - sprezyscie(wiek / 0.18)), 4), 1
			end })
			K.pokaz(fx, ZWOJ_B, { czas = T + 0.14, w = 1.9, rosnie = 0, znika = 0.1, ruch = function(wiek)
				local u = math.min(1, wiek / T)
				return c * CFrame.new(0.4 * zn, 6.4 + 0.6 * u, 4) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0) * CFrame.Angles(0, 0, 1.35 - 0.9 * u), wybicie(u * 1.2)
			end })
		end,
		wypuszczenie = function(fx, k)
			local D, w = k.D, przyKocie(K, k.D)
			local h = K.wzrostCelu(D)
			if k.unik then
				-- pudło: lej kręci się za kotem i rozsypuje w płatki
				local za = k.ziemia + k.kier * 5.6
				po(fx, k.czas, function()
					lej(fx, function()
						return za
					end, 0.85 * w, 4, 0.62, 1.1, 3)
				end)
				po(fx, k.czas + 0.42, function()
					K.wachlarz(fx, PLATEK, { p = za + V(0, 1.6, 0), ile = 5, od = 10, do_ = 170, R0 = 0.3, R1 = 1.7, czas = 0.5, w = 0.8, blizej = 0.5 })
				end)
				return
			end
			po(fx, math.max(0, k.czas - 0.08), function()
				lej(fx, function()
					return D:cfZiemi().Position
				end, w, if k.krytyk then 3 else 4, 0.62, K.cialo(D) + 0.35, h * 0.84 / w)
			end)
		end,
		trafienie = function(fx, k)
			local D, z = k.D, k.ziemia
			local w, h = przyKocie(K, D), K.wzrostCelu(D)
			K.blysk(fx, D, K.hex(WIATR_NJ), 0.08)
			-- zawijasy otwierają się dookoła kota jak płatki kwiatu
			po(fx, if k.krytyk then 0.62 else 0.5, function()
				local c = K.kuKamerze(V(z.X, z.Y + h * 0.5, z.Z)) * CFrame.new(0, 0, 0.3)
				ruch(fx, 0.56, function(b)
					local l = {}
					for i = 1, 6 do
						l[i] = K.bryly(b, PLATEK[(i - 1) % 2 + 1])
					end
					return function(wiek, u)
						local x = wybicie(u * 2.4)
						for i, rys in l do
							local a = rad(i * 60 + 18) + 0.7 * x
							rys(c * CFrame.Angles(0, 0, a) * CFrame.new(0, (0.9 + 1.1 * x) * w, 0), w * (0.5 + 0.85 * x) * math.min(1, wiek * 14) * (1 - gladko((u - 0.72) / 0.28)))
						end
					end
				end)
			end)
			po(fx, if k.krytyk then 0.5 else 0.12, function()
				K.rozrzut(fx, { R.GALAZKA, R.BRYLA, R.SZYSZKA, R.BRYLA, R.GALAZKA, R.SZYSZKA, R.BRYLA }, { p = z + V(0, h * 0.75, 0), ile = if k.krytyk then 2 else 4, sila = 12, gora = 14, czas = 1, podloga = z.Y, w = 0.9 * w })
			end)
			po(fx, if k.krytyk then 1.2 else 1.07, function()
				K.pokaz(fx, ZASPY, { czas = 1.2, w = 0.98 * w, rosnie = 0.2, znika = 0.3, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.12, 0) * CFrame.Angles(0, -1.2 * (1 - wybicie(wiek / 0.5)), 0), 1
				end })
			end)
		end,
	}

	Efekty.WYGLADY.pasterz_chmurka = K.stan(CHMURKA, {
		puls = 0.7, w = 0.86, gora = 2.2, tyl = 0.2, kiwa = 0.03, prosto = true, szczyt = 1.1, odpryski = { R.BRYLA }, ile = 4,
		dodatki = function(b)
			local l = {}
			for i = 1, 5 do
				l[i] = K.bryly(b, SNIEZEK)
			end
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local t = (wiek * 0.75 + i * 0.37) % 1
					rys(baza * CFrame.new((-1.5 + 0.5 * i + 0.1 * math.sin(wiek * 4 + i)) * g, (-0.3 - 2.3 * t) * g, (if i % 2 == 0 then 0.5 else -0.5) * g) * CFrame.Angles(wiek * 2, i, 0), g * (1 + 0.6 * puls) * math.min(1, t * 6) * math.min(1, (1 - t) * 5))
				end
			end
		end,
	})
end

function M.zarejestruj(Efekty, ScenkiWalki)
	local K = ScenkiWalki.narzedzia
	local R = drobiazgi(K)
	laska(K, ScenkiWalki.SCENKI, Efekty, R)
	owca(K, ScenkiWalki.SCENKI, Efekty, R)
	wiatr(K, ScenkiWalki.SCENKI, Efekty, R)
end

return M
