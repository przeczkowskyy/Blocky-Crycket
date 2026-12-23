--[[
	ScenkaKlepsydra — umiejętności Strażnika Klepsydry (Hourglass Warden, boss Pustyni) według arkuszy
	assets/refs/vfx_umiejetnosci/pustynia_sand_quake.jpg, pustynia_sun_beam.jpg i pustynia_sands_of_time.jpg (D-326).
	Jedna umiejętność = jedna funkcja niżej. (ScenkaStraznik to inny potwór: Strażnik Gaju z Lasu.)

	  miazdzacy_cios  Sand Quake     do kota biegną podważone płyty, pięści biją w ziemię: wyrastają trzy kwadratowe progi i cztery
	                                 obeliski ze złotymi czubkami; rozbita zbroja = napierśnik w kopczyku piasku
	  kula_ognia      Sun Beam       między złotymi rogami zapala się tarcza słońca z dwunastoma promieniami i strzela słupem
	                                 światła; podpalenie = wielka lupa, pod którą tli się płomyk
	  kamienna_skora  Sands of Time  wielka klepsydra przekręca się, wokół olbrzyma leje się sześć strug piasku, na ziemi leży
	                                 tarcza zegara; potem krąży pierścień z godzinami

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	straznik_klepsydry = {
		miazdzacy_cios = { styl = "wrecz", smuga = false, wstrzas = 1, kamera = "boczny", zamach = 2, dojazd = 0.6, scenka = "obeliski", stop = 0.1, nazwa = "Sand Quake", wyglady = { zdarcie_pancerza = "napiersnik_w_piasku" } },
		kula_ognia = { styl = "pocisk", pocisk = "slup_swiatla", predkosc = 15, grot = 1.3, zamach = 0.4, dojazd = 0.6, wstrzas = 0.6, scenka = "tarcza_slonca", stop = 0.08, nazwa = "Sun Beam", wyglady = { podpalenie = "lupa_i_plomyk" } },
		kamienna_skora = { styl = "na_siebie", aura = "piaskowiec", scenka = "wielka_klepsydra", wstrzas = 0.3, nazwa = "Sands of Time", wyglady = { kamienna_skora = "pierscien_godzin" } },
	},
}
local rad = math.rad
local V = Vector3.new
-- barwy z arkuszy (kamień i złoto ciemniejsze: na ekranie jaśnieją)
local KAM, KAM_J, KAM_C = "#C0704A", "#DC8A5C", "#7E4330"
local ZLOTO, ZLOTO_J, ZLOTO_C = "#FA8020", "#FFA03C", "#BC5418"
local PIACH, PIACH_J = "#FF9426", "#FFAE50"
local PEKN = "#4A2A3C"

-- ostrosłup czubkiem w górę, podstawa 2b × 2b w y = 0
local function ostroslup(b: number, wys: number, barwy)
	local l = {}
	for i = 1, 4 do
		local a = i * 90
		l[i] = { "rog", b, wys, b, math.cos(rad(a + 135)) * b * 0.707, wys / 2, math.sin(rad(a + 135)) * b * 0.707, barwy[(i - 1) % #barwy + 1], 0, -a, 0 }
	end
	return l
end

------------------------------------------------------------------ SAND QUAKE
local function obeliski(K, Scenki, Efekty)
	local ruch, po, gladko, sprezyscie = K.ruch, K.po, K.gladko, K.sprezyscie
	local STAL, STAL_J, STAL_C = "#77818F", "#9FA9B7", "#4B5463"
	local PUSTYNNY = "#D08048"

	local OBELISK = K.przedmiot("obelisk", K.razem({ { { "blok", 1.12, 4.9, 1.12, 0, 2.3, 0, KAM_J }, { "blok", 1.38, 0.4, 1.38, 0, 3.7, 0, ZLOTO }, { "elipsa", 2.6, 1, 2.2, 0, 0.06, 0, PUSTYNNY } } }, { ostroslup(0.6, 1.15, { ZLOTO_J, ZLOTO, ZLOTO_C, ZLOTO }), 0, 4.74, 0 }))
	-- kwadratowe progi: najwyższy przy środku, każdy następny niższy; w narożnikach jaśniejsze głazy
	local function rama(bok: number, szer: number, wys: number, barwa: string, jasna: string)
		local l = { { "blok", 2 * bok, wys, szer, 0, wys / 2, -bok, barwa }, { "blok", 2 * bok, wys, szer, 0, wys / 2, bok, barwa }, { "blok", szer, wys, 2 * bok, -bok, wys / 2, 0, barwa }, { "blok", szer, wys, 2 * bok, bok, wys / 2, 0, barwa } }
		for i = 1, 4 do
			local x, z = if i <= 2 then -bok else bok, if i % 2 == 0 then -bok else bok
			table.insert(l, { "blok", szer * 1.24, wys + 0.1, szer * 1.24, x, wys / 2, z, jasna })
		end
		return l
	end
	local PROGI = { K.przedmiot("prog_1", rama(1.96, 0.78, 1.2, KAM_J, KAM)), K.przedmiot("prog_2", rama(2.72, 0.78, 0.8, KAM, KAM_J)), K.przedmiot("prog_3", rama(3.48, 0.78, 0.42, KAM_J, KAM)) }
	-- płyty przewracające się jedna za drugą i szczelina pod nimi
	local PLYTA = K.przedmiot("podwazona_plyta", { { "blok", 0.44, 2.1, 2.1, 0, 1.05, 0, KAM_J }, { "blok", 0.5, 1.6, 0.14, 0, 0.9, 0.3, KAM_C, 24, 0, 0 } })
	local SZCZELINA = K.przedmiot("szczelina", { { "blok", 1.5, 0.12, 0.34, -0.4, 0, 0.1, PEKN, 0, 20, 0 }, { "blok", 1.4, 0.12, 0.3, 0.6, 0, -0.08, PEKN, 0, -24, 0 } })
	-- pasy nacisku pod pięściami
	local PAS = K.przedmiot("pas_nacisku", K.luk({ R = 2.6, szer = 0.46, gr = 0.7, n = 8, od = 212, do_ = 328, barwy = { ZLOTO, ZLOTO_J } }))
	-- drobiazgi
	local CZUBEK = K.przedmiot("zloty_czubek", K.razem({ ostroslup(0.5, 0.95, { ZLOTO_J, ZLOTO, ZLOTO_C, ZLOTO }), 0, -0.4, 0 }))
	local KOSTKA = K.przedmiot("kostka_piaskowca", { { "blok", 0.84, 0.78, 0.8, 0, 0, 0, KAM }, { "blok", 0.64, 0.92, 0.62, 0, 0, 0, KAM_J } })
	local GRUDA = K.przedmiot("gruda_pustyni", { { "elipsa", 1.1, 0.76, 0.9, 0, 0, 0, PUSTYNNY }, { "elipsa", 0.6, 0.5, 0.6, 0.2, 0.2, 0.1, "#E69C64" } })
	local OPASKA = K.przedmiot("zlota_opaska", K.luk({ R = 0.66, szer = 0.28, gr = 0.4, n = 4, od = 10, do_ = 190, barwy = { ZLOTO, ZLOTO_J } }))
	-- ślad: schodkowy kwadrat z góry, z rogów wybiegają pęknięcia
	local slad = {}
	for i, q in { { 4.6, KAM }, { 3.5, KAM_J }, { 2.4, KAM }, { 1.3, KAM_J } } do
		table.insert(slad, { "blok", q[1], 0.12 + 0.07 * i, q[1], 0, 0, 0, q[2], 0, 45, 0 })
	end
	for i = 1, 4 do
		local a = i * 90
		local function pkt(R: number, bok: number): (number, number)
			return math.cos(rad(a)) * R - math.sin(rad(a)) * bok, math.sin(rad(a)) * R + math.cos(rad(a)) * bok
		end
		local x1, z1 = pkt(3.5, 0.1)
		local x2, z2 = pkt(4.4, -0.1)
		table.insert(slad, { "blok", 1.1, 0.12, 0.34, x1, 0, z1, PEKN, 0, -a - 26, 0 })
		table.insert(slad, { "blok", 1, 0.12, 0.24, x2, 0, z2, PEKN, 0, -a + 30, 0 })
	end
	local SLAD = K.przedmiot("schodkowy_slad", slad)

	Scenki.obeliski = {
		start = function(fx, k)
			local A, D, T = k.A, k.D, math.max(0.5, k.czas)
			local z0, z = A:cfZiemi().Position, D:cfZiemi().Position
			local za = z + k.kier * 3.8 - K.przodKamery(z) * 2.2
			-- pasy nacisku opadają pod pięściami tuż przed uderzeniem
			po(fx, math.max(0, T - 0.24), function()
				ruch(fx, 0.24, function(b)
					local p1, p2 = K.bryly(b, PAS), K.bryly(b, PAS)
					local c = K.kuKamerze(z + V(0, K.wzrostCelu(D) + 2, 0)) * CFrame.new(0, 0, 1.4)
					return function(_, u)
						local y = 6.5 * (1 - u * u)
						p1(c * CFrame.new(0, y + 1.5, 0), 0.86 * math.min(1, u * 6) * (1 - gladko((u - 0.86) / 0.14)))
						p2(c * CFrame.new(0, y + 0.2, 0), 1.2 * math.min(1, u * 6) * (1 - gladko((u - 0.86) / 0.14)))
					end
				end)
			end)
			-- płyty podważają się jedna za drugą, coraz większe, aż do celu
			local meta = if k.unik then za else z
			local droga = (meta - z0) * V(1, 0, 1)
			local ILE, OD = 5, math.min(3.4, droga.Magnitude * 0.3)
			local kier = if droga.Magnitude > 0.1 then droga.Unit else k.kier
			local dl = math.max(droga.Magnitude - OD - (if k.unik then 0 else K.cialo(D) + 0.6), 1)
			po(fx, math.max(0, T - 0.52), function()
				ruch(fx, 0.52 + 0.5, function(b)
					local pl, sz = {}, {}
					for i = 1, ILE do
						pl[i], sz[i] = K.bryly(b, PLYTA), K.bryly(b, SZCZELINA)
					end
					return function(wiek)
						for i = 1, ILE do
							local t = wiek - 0.085 * (i - 1)
							local p = z0 + kier * (OD + dl * (i - 0.5) / ILE)
							local c = CFrame.lookAt(p, p + kier) * CFrame.Angles(0, math.pi / 2, 0) -- +X w stronę kota
							local wstaje = sprezyscie(t / 0.14)
							local opada = gladko((t - 0.3) / 0.2)
							local w = (0.72 + 0.14 * i) * math.min(1, math.max(t, 0) * 20) * (1 - gladko((wiek - 0.86) / 0.16))
							pl[i](c * CFrame.new(-0.7 * w, 0.1, 0) * CFrame.Angles(0, 0, rad(-88 + 58 * wstaje * (1 - opada) - 4 * opada)), w)
							sz[i](c * CFrame.new(0, 0.07, 0), w * 1.2)
						end
					end
				end)
			end)
			if k.unik then
				-- pudło: obeliski wyrastają za kotem
				po(fx, T, function()
					K.krag(fx, za, OBELISK, { ile = 3, R = 1.7, od = 30, do_ = 270, czas = 0.8, w = 0.72, pochyl = 20, wys = -0.3, kolejno = 0.08, rosnie = 0.13, znika = 0.2 })
					K.rozrzut(fx, { KOSTKA, GRUDA, CZUBEK }, { p = za + V(0, 1, 0), ile = 6, sila = 9, gora = 11, czas = 0.85, podloga = z.Y, w = 0.95 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 1), k.punkt, k.ziemia
			local ciala = K.cialo(k.D)
			local w = math.max(1, (ciala + 0.5) / 1.7)
			K.blysk(fx, k.D, K.hex(KAM_J), 0.1)
			-- trzy kwadratowe progi wyskakują od środka na zewnątrz i zapadają się z powrotem
			for i, prog in PROGI do
				ruch(fx, 0.62 + 0.03 * i, function(b)
					local rys = K.bryly(b, prog)
					local c = K.kuKamerze(z) * CFrame.Angles(0, rad(45), 0)
					return function(wiek)
						local t = wiek - 0.04 * (i - 1)
						local gora = sprezyscie(t / 0.13) * (1 - gladko((t - 0.4) / 0.16))
						rys(c * CFrame.new(0, -1.3 * w * (1 - gora), 0), if t <= 0 or gora < 0.03 then 0 else w)
					end
				end)
			end
			-- cztery obeliski wybijają się z ziemi, pochylone na zewnątrz (nie od strony olbrzyma)
			local R = math.max(2.9 * w, ciala + 1.6)
			local _, zn = K.ukladCiosu(p, k.kier)
			po(fx, if k.krytyk then 0.24 else 0.1, function()
				K.krag(fx, z, OBELISK, { ile = 4, R = R, od = if zn < 0 then 56 else 124, do_ = if zn < 0 then 206 else -26, czas = if k.konczy then 0.56 else 0.95, w = 1.04 * s, pochyl = 17, wys = -0.3, kolejno = 0.12, rosnie = 0.13, znika = 0.2, losowo = 0.1, ruch = function(wiek, i)
					return 1, -2.4 * math.exp(wiek * -26), CFrame.Angles(0, 0, 0.08 * math.exp(wiek * -6) * math.sin(wiek * 30 + i)), 1
				end })
			end)
			po(fx, if k.krytyk then 0.42 else 0.08, function()
				K.rozrzut(fx, { KOSTKA, GRUDA, CZUBEK, KOSTKA, OPASKA, GRUDA }, { p = p, ile = if k.krytyk then 5 else 8, sila = 11, gora = 14, czas = 1, podloga = z.Y, w = s })
			end)
			po(fx, if k.konczy then 0.34 else 0.56, function()
				K.pokaz(fx, SLAD, { czas = 1.25, w = 0.98 * w, rosnie = 0.16, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.07, 0) })
			end)
		end,
	}

	-- stan: zdarcie pancerza = pęknięty napierśnik w kopczyku piasku, nad nim krążą trzy kostki
	local CIEN = "#20243A"
	local NAPIERSNIK = K.przedmiot("napiersnik_w_piasku", K.razem({ { { "elipsa", 3, 0.9, 2.2, 0, 0.12, 0, PUSTYNNY }, { "elipsa", 1.6, 0.6, 1.2, -0.7, 0.3, 0.5, "#E69C64" } } }, { {
		{ "elipsa", 1.9, 1.7, 1.24, 0, 0.62, 0, STAL_C }, { "elipsa", 1.36, 1.6, 1.2, -0.52, 1.24, 0.1, STAL_J, 0, 0, -8 }, { "elipsa", 1.36, 1.6, 1.2, 0.52, 1.24, 0.1, STAL, 0, 0, 8 }, -- brzuch i dwie płyty piersi
		{ "blok", 0.56, 0.8, 1.1, -0.78, 1.94, 0, STAL_J, 0, 0, 16 }, { "blok", 0.56, 0.8, 1.1, 0.78, 1.94, 0, STAL, 0, 0, -16 }, { "elipsa", 1.02, 0.7, 1.1, 0, 1.96, 0, CIEN }, -- naramienniki i wycięcie na szyję
		{ "walec", 0.24, 1.06, 1.06, 1.1, 1.36, 0, STAL_J, 0, 0, -6 }, { "walec", 0.3, 0.74, 0.74, 1.12, 1.36, 0, CIEN, 0, 0, -6 }, { "walec", 0.24, 1.06, 1.06, -1.1, 1.36, 0, STAL_J, 0, 0, 6 }, { "walec", 0.3, 0.74, 0.74, -1.12, 1.36, 0, CIEN, 0, 0, 6 }, -- otwory na łapy
		{ "blok", 0.15, 0.62, 0.2, 0.22, 1.56, 0.62, CIEN, 0, 0, 24 }, { "blok", 0.15, 0.56, 0.2, 0.26, 1.14, 0.7, CIEN, 0, 0, -36 }, { "blok", 0.13, 0.46, 0.2, 0.5, 0.86, 0.66, CIEN, 0, 0, 40 } }, 0, 0.12, 0, 0, 0, -13 }))
	local KOSTECZKA = K.przedmiot("mala_kostka", { { "blok", 0.5, 0.48, 0.5, 0, 0, 0, KAM_J, 14, 24, 10 } })
	Efekty.WYGLADY.napiersnik_w_piasku = K.stan(NAPIERSNIK, {
		puls = 0.5, w = 0.86, gora = 0.74, tyl = 0.1, kiwa = 0.06, szczyt = 2.8, odpryski = { GRUDA, KOSTKA }, ile = 4,
		dodatki = function(b)
			local l = { K.bryly(b, KOSTECZKA), K.bryly(b, KOSTECZKA), K.bryly(b, KOSTECZKA) }
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local a = wiek * (2.8 + 3 * puls) + i * 2.094
					rys(baza * CFrame.new(math.cos(a) * 1.7 * g, (2.3 + 0.14 * math.sin(a * 2)) * g, math.sin(a) * 1.1 * g) * CFrame.Angles(a, a, 0), g)
				end
			end
		end,
	})
end

------------------------------------------------------------------ SUN BEAM
local function slonce(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local BIEL, ZOLTY, POM, CZER = "#FFFBE6", "#FFE04A", "#FF9A2A", "#FF6E1C"

	-- tarcza słońca przodem do widza: dwanaście promieni to bryły 6–17, zapalają się po kolei
	local tarcza = { { "walec", 0.7, 3.7, 3.7, 0, 0, 0, ZLOTO_J, 0, 90, 0 }, { "walec", 0.8, 3.1, 3.1, 0, 0, 0, ZLOTO_C, 0, 90, 0 }, { "walec", 0.94, 2.7, 2.7, 0, 0, 0, CZER, 0, 90, 0, neon = true }, { "walec", 1.06, 2, 2, 0, 0, 0, POM, 0, 90, 0, neon = true }, { "walec", 1.16, 1.2, 1.2, -0.1, 0.12, 0, ZOLTY, 0, 90, 0, neon = true } }
	for i = 1, 12 do
		local a = 90 - i * 30
		table.insert(tarcza, { "blok", 1.06, 0.8 - 0.1 * (i % 2), 0.56, math.cos(rad(a)) * 2.72, math.sin(rad(a)) * 2.72, 0, if i % 2 == 0 then ZLOTO_J else ZLOTO, 0, 0, a })
	end
	local TARCZA = K.przedmiot("tarcza_slonca", tarcza)
	local rog = K.sznur({ { 1, -1.7, 1.1 }, { 2, -1.6, 1.16 }, { 2.9, -0.9, 1.08 }, { 3.3, 0.2, 0.92 }, { 3.2, 1.4, 0.7 }, { 2.9, 2.5, 0.46 }, { 2.7, 3.2, 0.26 } }, 0.9, 0.3, 0, { ZLOTO }, 2.7)
	local ROGI = K.przedmiot("zlote_rogi", K.razem({ rog }, { K.lustro(rog) }, { { { "kula", 1.5, 1.5, 1.3, 0, -1.9, 0.1, ZLOTO_J } } }))
	local KROPLA = K.przedmiot("kropla_swiatla", { { "elipsa", 0.54, 0.7, 0.5, 0, -0.1, 0, POM, neon = true }, { "elipsa", 0.24, 0.8, 0.24, 0, 0.34, 0, POM, neon = true }, { "elipsa", 0.3, 0.4, 0.56, 0, -0.16, 0, ZOLTY, neon = true } })

	-- słup światła: grot jak oszlifowany kryształ (czubek w +X), za nim trzy barwne pasy i złote obręcze
	local GROT = K.przedmiot("grot_slupa", { { "klin", 1.7, 1, 1.7, 0.2, 0.5, 0, ZOLTY, 0, -90, 0, neon = true }, { "klin", 1.7, 1, 1.7, 0.2, -0.5, 0, POM, 180, -90, 0, neon = true }, { "klin", 1.8, 0.5, 1, 0.1, 0.25, 0, BIEL, 0, -90, 0, neon = true } })
	local PIERSCIEN = K.przedmiot("obrecz_slupa", K.razem({ K.luk({ R = 1.4, szer = 0.38, gr = 0.6, n = 8, barwy = { ZLOTO, ZLOTO_J } }), 0, 0, 0, 0, 90, 0 }))
	local ISKRA = K.przedmiot("iskra_slonca", { { "elipsa", 1, 0.26, 0.26, 0, 0, 0, POM, neon = true } })

	-- wieniec: tępe kliny (węższy koniec do środka) i płomyki; drobiazgi; zegar słoneczny ze spalonym środkiem
	local KLIN = K.przedmiot("tepy_klin", { { "blok", 0.62, 1.7, 0.5, 0, 0.8, 0, ZLOTO_J }, { "klin", 0.44, 1.64, 0.32, 0.46, 0.8, 0, ZLOTO, 180, -90, 0 }, { "klin", 0.44, 1.64, 0.32, -0.46, 0.8, 0, ZLOTO, 180, 90, 0 } })
	local PROMIEN = K.przedmiot("promien_slonca", { { "blok", 0.5, 1.5, 0.4, 0, 0.7, 0, ZOLTY, neon = true }, { "blok", 0.86, 0.7, 0.5, 0, 1.3, 0, POM, neon = true } })
	local PLOMYK = K.przedmiot("pomaranczowy_plomyk", { { "elipsa", 0.96, 1.1, 0.7, 0, 0.5, 0, POM, neon = true }, { "elipsa", 0.52, 1.4, 0.46, 0.08, 1.06, 0, CZER, 0, 0, -8, neon = true }, { "elipsa", 0.52, 0.76, 0.84, 0, 0.42, 0, ZOLTY, neon = true } })
	local zegar = { { "walec", 0.2, 5.6, 5.6, 0, -0.02, 0, "#8A7468", 0, 0, 90 }, { "walec", 0.24, 5.1, 5.1, 0, 0, 0, "#A8907E", 0, 0, 90 }, { "walec", 0.27, 3.3, 3.3, 0, 0, 0, CZER, 0, 0, 90, neon = true }, { "walec", 0.3, 2.8, 2.8, 0, 0, 0, "#3E2420", 0, 0, 90 }, { "walec", 0.32, 1.5, 1.5, 0.2, 0, 0.1, "#5A342A", 0, 0, 90 } }
	for i = 1, 12 do
		table.insert(zegar, { "blok", 0.62, 0.36, 0.26, math.cos(rad(i * 30)) * 2.1, 0, math.sin(rad(i * 30)) * 2.1, ZLOTO_J, 0, -i * 30, 0 })
	end
	local ZEGAR = K.przedmiot("zegar_sloneczny", zegar)

	Efekty.POCISKI.slup_swiatla = K.pocisk(function(b)
		local grot, p1, iskry = K.bryly(b, GROT), K.bryly(b, PIERSCIEN), {}
		for i = 1, 5 do
			iskry[i] = K.bryly(b, ISKRA)
		end
		return function(c, wiek)
			local w = 1.06 * math.min(1, wiek * 16)
			grot(c, w)
			p1(c * CFrame.new(-1.3 * w, 0, 0) * CFrame.Angles(wiek * 9, 0, 0), w)
			for i, rys in iskry do
				local a, x = i * 1.257 + wiek * 5, (wiek * 3 + i * 0.2) % 1
				rys(c * CFrame.new((-1.5 - 3.4 * x) * w, math.sin(a) * 1.2 * w, math.cos(a) * 1.2 * w), w * (1 - x))
			end
		end
	end)

	Scenki.tarcza_slonca = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.4, k.czas)
			local function korona(): Vector3
				return K.punktA(A, "Pocisk", 0.92)
			end
			ruch(fx, T + 0.01, function(b) -- w chwili strzału tarczę przejmuje słup światła, rogi się chowają
				local rogi, tar = K.bryly(b, ROGI), K.bryly(b, TARCZA)
				return function(wiek)
					local u = wiek / T
					local c = K.kuKamerze(korona()) * CFrame.new(0, 0.3, 1.6)
					local gasnie = 1 - gladko((u - 0.9) / 0.1)
					rogi(c, 0.98 * sprezyscie(u / 0.22) * gasnie)
					-- tarcza nabrzmiewa, promienie zapalają się po kolei jak godziny na zegarze
					local g = (0.45 + 0.6 * gladko(u / 0.9)) * sprezyscie((u - 0.1) / 0.24) * (1 + 0.05 * math.sin(wiek * 40) * u)
					tar(c * CFrame.new(0, 0.4, 0.3) * CFrame.Angles(0, 0, if u > 0.86 then (u - 0.86) * -4 else 0), g, nil, function(i)
						return if i <= 5 then 1 else sprezyscie((u - 0.24 - 0.047 * (i - 6)) / 0.1)
					end)
				end
			end)
			K.zlatuja(fx, { KROPLA }, korona, { ile = 7, R = 4.6, czas = T * 0.92, w = 1.1, z = 2.2 })
		end,
		wypuszczenie = function(fx, k)
			local A, od, T = k.A, k.od, k.czas
			local cel = if k.unik then V(k.punkt.X, k.ziemia.Y + 0.6, k.punkt.Z) + k.kier * 4.4 else k.punkt
			-- gruby słup światła z trzech pasów ciągnie się od tarczy przy koronie aż do celu, zsuwają się po nim złote obręcze;
			-- po trafieniu gaśnie od strony tarczy
			ruch(fx, T + 0.3, function(b)
				local pasy, obr, tar = {}, {}, K.bryly(b, TARCZA)
				for i, q in { { BIEL, 0.5 }, { ZOLTY, 0 }, { POM, -0.5 } } do
					pasy[i] = { b("blok", K.naNeon(q[1]), Enum.Material.Neon), q[2] }
				end
				for i = 1, 3 do
					obr[i] = K.bryly(b, PIERSCIEN)
				end
				return function(wiek)
					local glowa, ogon = math.min(1, wiek / T), gladko((wiek - T - 0.06) / 0.24)
					local kor = K.punktA(A, "Pocisk", 0.92)
					tar(K.kuKamerze(kor) * CFrame.new(0, 0.7, 1.9) * CFrame.Angles(0, 0, wiek * -4), 1.05 * (1 - gladko((wiek - T - 0.1) / 0.18)))
					local a, e = kor + (cel - kor) * ogon, od + (cel - od) * glowa
					local d = e - a
					local dl = d.Magnitude
					for i, rys in obr do
						local x = math.min(1, wiek / T * 1.2 - 0.26 * i) -- 0 = przy tarczy, 1 = przy celu
						local g = if x > 0 then math.min(1, x * 8) * (1 - gladko((wiek - T - 0.05 * i) / 0.12)) else 0
						local p = a + d * math.max(x, 0) * 0.86
						rys(if dl > 0.4 then CFrame.lookAt(p, e + d) * CFrame.Angles(0, math.pi / 2, 0) * CFrame.Angles(wiek * 7, 0, 0) else CFrame.new(a), g * 1.06)
					end
					if dl < 0.4 then
						for _, q in pasy do
							K.ust(q[1], Vector3.zero, CFrame.new(a))
						end
						return
					end
					local os = d / dl
					local bok = K.przodKamery(a):Cross(os)
					bok = if bok.Magnitude > 0.05 then bok.Unit else Vector3.yAxis
					local c = CFrame.fromMatrix(a + d * 0.5, os, bok)
					local gr = (1.2 + 0.12 * math.sin(wiek * 50)) * (1 - 0.6 * ogon)
					for i, q in pasy do
						K.ust(q[1], V(dl, 0.52 * gr, (1.5 - 0.1 * i) * gr), c * CFrame.new(0, q[2] * gr, 0.04 * i))
					end
				end
			end)
			if k.unik then
				local za = V(k.punkt.X, k.ziemia.Y, k.punkt.Z) + k.kier * 4.4
				po(fx, T * 1.02, function()
					K.pokaz(fx, ZEGAR, { czas = 1.05, w = 0.66, rosnie = 0.1, znika = 0.24, cf = K.kuKamerze(za) * CFrame.new(0, 0.08, 0) })
					K.krag(fx, za, { KLIN, PLOMYK }, { ile = 8, R = 1.7, czas = 0.7, w = 0.8, pochyl = 24, rosnie = 0.12, znika = 0.2 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 0.95), k.punkt, k.ziemia
			local R = math.max(2 * s, K.cialo(k.D) + 0.6)
			K.blysk(fx, k.D, K.hex(ZOLTY), 0.1)
			-- rozbłysk słońca: tępe promienie rozchodzą się od celu, środek pusty
			K.wachlarz(fx, PROMIEN, { p = p, ile = if k.krytyk then 6 else 12, R0 = 1.5 * s, R1 = 3.7 * s, czas = 0.44, w = 1.1 * s, blizej = 0.8, losowo = 0.04 })
			-- wieniec: na przemian złote kliny i płomyki
			po(fx, if k.krytyk then 0.2 else 0.12, function()
				K.krag(fx, z, { KLIN, PLOMYK }, { ile = 14, R = R, czas = if k.konczy then 0.56 else 0.95, w = 1.08 * s, pochyl = 30, kolejno = 0.1, rosnie = 0.13, znika = 0.2, losowo = 0.08, przed = 0.8, ruch = function(wiek, i)
					local plonie = if i % 2 == 0 then 0.14 * math.sin(wiek * 24 + i * 2) else 0
					return 1, 0, CFrame.Angles(0, 0, plonie), 1 + plonie * 0.6
				end })
			end)
			po(fx, 0.3, function()
				K.pokaz(fx, ZEGAR, { czas = 1.5, w = (R + 0.5) / 2.8, rosnie = 0.16, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0) })
			end)
			po(fx, if k.krytyk then 0.34 else 0.12, function()
				K.rozrzut(fx, { KLIN, KROPLA, PLOMYK, KROPLA }, { p = p, ile = if k.krytyk then 3 else 6, sila = 10, gora = 13, czas = 0.9, podloga = z.Y, w = 0.86 * s })
			end)
		end,
	}

	-- stan: podpalenie = wielka złota lupa zbiera światło, pod nią na głowie pali się płomyk
	local LUPA = K.przedmiot("lupa_i_plomyk", K.razem({ K.razem({ K.luk({ R = 1.3, szer = 0.36, gr = 0.5, n = 10, barwy = { ZLOTO, ZLOTO_J } }) }, { { { "walec", 0.12, 2.3, 2.3, 0, 0, 0, "#BFEFFF", 0, 90, 0, prz = 0.6 }, { "blok", 0.44, 0.5, 0.44, 0, -1.66, 0, ZLOTO_C }, { "blok", 0.62, 1.6, 0.62, 0, -2.6, 0, ZLOTO_J } } }), 0.5, 2.5, 0.2, 0, -24, 52 },
		{ { { "elipsa", 0.9, 1, 0.8, -0.5, 0.5, 0.3, CZER, neon = true }, { "elipsa", 0.5, 1.2, 0.46, -0.44, 0.96, 0.3, CZER, 0, 0, -10, neon = true }, { "elipsa", 0.5, 0.68, 0.94, -0.5, 0.42, 0.3, ZOLTY, neon = true } } }))
	Efekty.WYGLADY.lupa_i_plomyk = K.stan(LUPA, {
		puls = 0.6, w = 0.7, gora = 0.6, tyl = 0.1, kiwa = 0.05, szczyt = 3.6, odpryski = { KROPLA, PLOMYK }, ile = 4,
		dodatki = function(b)
			local l = { K.bryly(b, KROPLA), K.bryly(b, KROPLA) }
			return function(baza, wiek, puls, _, g)
				-- krople światła spływają ze szkła do płomyka
				for i, rys in l do
					local u = (wiek * (0.9 + puls) + i * 0.5) % 1
					rys(baza * CFrame.new((0.3 - 0.8 * u) * g, (2.3 - 1.4 * u) * g, 0.4 * g), 0.62 * g * math.min(1, u * 6) * math.min(1, (1 - u) * 6))
				end
			end
		end,
	})
end

------------------------------------------------------------------ SANDS OF TIME
local function klepsydra(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local SZKLO, SZKLO_J = "#3FB5AC", "#8FE3DA"
	local SYPKI, SYPKI_J = "#FFA23C", "#FFC07A" -- sypiący się piasek jest wyraźnie jaśniejszy od złota

	-- wielka klepsydra: złote płyty, cztery kolumny, dwie szklane bańki, piasek; środek w (0, 0, 0)
	local kle = {}
	for _, zn in { 1, -1 } do
		table.insert(kle, { "walec", 0.6, 4.3, 4.3, 0, zn * 2.75, 0, ZLOTO_J, 0, 0, 90 })
		table.insert(kle, { "walec", 0.4, 3.7, 3.7, 0, zn * 2.36, 0, ZLOTO, 0, 0, 90 })
		table.insert(kle, { "elipsa", 2.6, 2.4, 2.6, 0, zn * 1.16, 0, SZKLO, prz = 0.35 })
		table.insert(kle, { "elipsa", 1.9, if zn > 0 then 0.9 else 1.5, 1.9, 0, if zn > 0 then 0.96 else -1.4, 0, if zn > 0 then PIACH_J else PIACH })
	end
	table.insert(kle, { "walec", 1.1, 0.5, 0.5, 0, 0, 0, SZKLO_J, 0, 0, 90 })
	table.insert(kle, { "walec", 1.8, 0.24, 0.24, 0, -0.3, 0.2, PIACH_J, 0, 0, 90 })
	for i = 1, 4 do
		local a = rad(i * 90 + 45)
		table.insert(kle, { "walec", 4.6, 0.42, 0.42, math.cos(a) * 1.7, 0, math.sin(a) * 1.7, ZLOTO_C, 0, 0, 90 })
		table.insert(kle, { "kula", 0.66, 0.66, 0.66, math.cos(a) * 1.7, 0, math.sin(a) * 1.7, ZLOTO_J })
	end
	local KLEPSYDRA = K.przedmiot("wielka_klepsydra", kle)
	-- pas ruchu wokół obracającej się klepsydry
	local PAS = K.przedmiot("pas_obrotu", K.luk({ R = 4, szer = 0.7, gr = 0.5, n = 8, od = -58, do_ = 58, barwy = { ZLOTO_J, ZLOTO }, ostro = true }))
	local GRUDKA = K.przedmiot("grudka_piasku", { { "blok", 0.5, 0.46, 0.5, 0, 0, 0, PIACH, 20, 30, 10 } })
	local LEJEK = K.przedmiot("zloty_lejek", { { "walec", 0.4, 1.7, 1.7, 0, 0.3, 0, ZLOTO_J, 0, 0, 90 }, { "walec", 0.44, 1.2, 1.2, 0, 0, 0, ZLOTO, 0, 0, 90 }, { "walec", 0.8, 0.5, 0.5, 0, -0.5, 0, ZLOTO, 0, 0, 90 } })

	-- drobiazgi
	local ODLAMEK = K.przedmiot("odlamek_klepsydry", K.razem({ K.romb(1.2, 0.9, 0.26, SZKLO_J, SZKLO, 0.4) }))
	local KUPKA = K.przedmiot("kupka_piasku", { { "elipsa", 1.1, 0.7, 0.9, 0, 0, 0, PIACH }, { "elipsa", 0.6, 0.5, 0.6, 0.16, 0.2, 0.1, PIACH_J } })
	local ZEBATKA = K.przedmiot("zebatka", { { "walec", 0.3, 0.92, 0.92, 0, 0, 0, ZLOTO, 0, 90, 0 }, { "blok", 1.24, 0.26, 0.28, 0, 0, 0, ZLOTO }, { "blok", 1.24, 0.26, 0.28, 0, 0, 0, ZLOTO, 0, 0, 60 }, { "blok", 1.24, 0.26, 0.28, 0, 0, 0, ZLOTO, 0, 0, 120 }, { "walec", 0.36, 0.4, 0.4, 0, 0, 0, KAM_C, 0, 90, 0 } })
	local KOLUMNA = K.przedmiot("mala_kolumna", { { "walec", 1.4, 0.4, 0.4, 0, 0, 0, ZLOTO, 0, 0, 90 }, { "walec", 0.24, 0.66, 0.66, 0, 0.7, 0, ZLOTO_J, 0, 0, 90 }, { "walec", 0.24, 0.66, 0.66, 0, -0.7, 0, ZLOTO_J, 0, 0, 90 } })
	-- tarcza zegara na ziemi (promień 3): godziny bez cyfr, dwie wskazówki, trochę piasku
	local zegar = { { "walec", 0.2, 6, 6, 0, -0.02, 0, ZLOTO_C, 0, 0, 90 }, { "walec", 0.24, 5.5, 5.5, 0, 0, 0, ZLOTO, 0, 0, 90 }, { "walec", 0.27, 3.9, 3.9, 0, 0, 0, PIACH_J, 0, 0, 90 }, { "walec", 0.4, 0.6, 0.6, 0, 0.02, 0, ZLOTO_C, 0, 0, 90 } }
	for i = 1, 12 do
		table.insert(zegar, { "blok", if i % 3 == 0 then 0.8 else 0.56, 0.36, 0.3, math.cos(rad(i * 30)) * 2.36, 0, math.sin(rad(i * 30)) * 2.36, ZLOTO_J, 0, -i * 30, 0 })
	end
	local ZEGAR = K.przedmiot("tarcza_zegara", zegar)
	local WSKAZOWKA = K.przedmiot("wskazowka", { { "blok", 2.1, 0.2, 0.34, 0.95, 0, 0, KAM_C } })

	-- złoty pierścień o promieniu 1 (rysowany w poziomie)
	local OBRECZ = K.przedmiot("obrecz_klepsydry", K.razem({ K.luk({ R = 1, szer = 0.14, gr = 0.12, n = 14, barwy = { ZLOTO, ZLOTO_J } }), 0, 0, 0, 90, 0, 0 }))

	Scenki.wielka_klepsydra = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.35, k.czas)
			local h = A.wpis.wysokosc
			local function srodek(): CFrame
				local z = A:cfZiemi().Position
				return K.kuKamerze(z) * CFrame.new(0, h * 0.34, math.min(K.promienPostaci(A), 5) * 0.75 + 1)
			end
			-- klepsydra staje przed olbrzymem i przekręca się do góry nogami
			ruch(fx, T, function(b)
				local rys, p1, p2 = K.bryly(b, KLEPSYDRA), K.bryly(b, PAS), K.bryly(b, PAS)
				return function(wiek)
					local u = wiek / T
					local c = srodek()
					local g = 0.98 * sprezyscie(u / 0.3) * (1 - gladko((u - 0.92) / 0.08))
					local obrot = math.pi * (gladko((u - 0.34) / 0.5) + 0.06 * math.sin(math.clamp((u - 0.84) / 0.16, 0, 1) * math.pi))
					rys(c * CFrame.Angles(rad(14), 0, 0) * CFrame.Angles(0, 0, obrot * -1), g)
					local pas = gladko((u - 0.34) / 0.12) * (1 - gladko((u - 0.82) / 0.14))
					p1(c * CFrame.Angles(0, 0, obrot * -1.1 + 0.5), 0.9 * g * pas)
					p2(c * CFrame.Angles(0, 0, obrot * -1.1 + 0.5 + math.pi), 0.9 * g * pas)
				end
			end)
			-- piasek wiruje i zlatuje się do lejka nad klepsydrą
			ruch(fx, T, function(b)
				local lej, l = K.bryly(b, LEJEK), {}
				for i = 1, 14 do
					l[i] = K.bryly(b, GRUDKA)
				end
				return function(wiek, u)
					local c = srodek() * CFrame.new(0, 3.6, 0)
					lej(c, 0.9 * sprezyscie(u / 0.2) * (1 - gladko((u - 0.5) / 0.14)))
					for i, rys in l do
						local s = (u * 1.7 + i / 14) % 1
						local a = i * 2.4 + s * 7
						local R = 0.4 + 3.6 * (1 - s)
						rys(c * CFrame.new(math.cos(a) * R, 0.5 + 2.6 * (1 - s), math.sin(a) * R * 0.6) * CFrame.Angles(a, a, 0), 1.2 * math.min(1, s * 6) * (1 - gladko((u - 0.62) / 0.2)))
					end
				end
			end)
		end,
		aura = function(fx, k)
			local A, z = k.A, k.ziemia
			local h = A.wpis.wysokosc
			local R = math.min(K.promienPostaci(A) * 0.86, 6)
			K.blysk(fx, A, K.hex(PIACH_J), 0.12)
			-- dwa pierścienie rozjeżdżają się w górę i w dół, między nimi leje się sześć szerokich zasłon piasku
			local STOI = 0.92
			local gora = math.min(h * 0.62, 8)
			ruch(fx, STOI + 0.2, function(b)
				local g1, d1, strugi = K.bryly(b, OBRECZ), K.bryly(b, OBRECZ), {}
				for i = 1, 6 do
					local q = {}
					for j, d in { { "klin", SYPKI }, { "klin", SYPKI }, { "blok", SYPKI }, { "elipsa", SYPKI }, { "blok", SYPKI_J }, { "blok", SYPKI_J } } do
						q[j] = b(d[1], K.hex(d[2]), Enum.Material.SmoothPlastic)
					end
					strugi[i] = q
				end
				return function(wiek)
					local c = K.kuKamerze(z)
					local otw = sprezyscie(wiek / 0.2)
					local gasnie = 1 - gladko((wiek - STOI) / 0.2)
					local yG = h * 0.3 + (gora - h * 0.3) * otw
					g1(c * CFrame.new(0, yG, 0) * CFrame.Angles(0, wiek * 1.6, 0), R * gasnie * math.min(1, otw + 0.2))
					d1(c * CFrame.new(0, 0.4, 0) * CFrame.Angles(0, wiek * -1.6, 0), R * 1.04 * gasnie * math.min(1, otw + 0.2))
					for i, q in strugi do
						local a = i * 1.047 + 0.4 + wiek * 0.7
						local leci = gladko((wiek - 0.08 - 0.03 * i) / 0.18) -- jak nisko sięga struga
						local konczy = gladko((wiek - STOI + 0.14) / 0.2) -- górny koniec odrywa się od pierścienia
						local y1, y0 = yG * (1 - konczy), yG * (1 - leci) + 0.2
						local dl = math.max(y1 - y0, 0)
						local jest = dl > 0.3
						local p = c * CFrame.new(math.cos(a) * R, 0, math.sin(a) * R * -1) * CFrame.Angles(0, a + math.pi / 2, 0)
						-- zasłona zwęża się ku dołowi (dwa kliny i wąski pas), zjeżdżają po niej jaśniejsze smugi
						local pol = 0.95 + 0.14 * math.sin(wiek * 16 + i * 2)
						local hK = dl * 0.72
						for j, bok in { 1, -1 } do
							K.ust(q[j], if jest then V(0.36, hK, pol) else Vector3.zero, p * CFrame.new(bok * (pol / 2 + 0.38), y1 - hK / 2, 0) * CFrame.Angles(math.pi, bok * math.pi / -2, 0))
						end
						K.ust(q[3], if jest then V(0.8, dl * 0.98, 0.42) else Vector3.zero, p * CFrame.new(0, (y0 + y1) / 2, 0))
						for j = 5, 6 do
							local s = (wiek * 2.4 + i * 0.29 + j * 0.5) % 1
							local dlS = dl * 0.42 * math.min(1, s * 4) * math.min(1, (1 - s) * 4)
							K.ust(q[j], if jest and dlS > 0.05 then V(0.26, dlS, 0.52) else Vector3.zero, p * CFrame.new(if j == 5 then -0.24 else 0.28, y1 - dl * s, 0))
						end
						-- kopczyk tam, gdzie piasek spada na ziemię
						local kop = gladko((wiek - 0.2 - 0.03 * i) / 0.3) * gasnie
						K.ust(q[4], if kop > 0.03 then V(3.6 * kop, 1.7 * kop, 2.4 * kop) else Vector3.zero, p * CFrame.new(0, 0.12, 0))
					end
				end
			end)
			-- pod stopami tarcza zegara, wskazówki pędzą i zatrzymują się
			ruch(fx, 1.5, function(b)
				local rys, w1, w2 = K.bryly(b, ZEGAR), K.bryly(b, WSKAZOWKA), K.bryly(b, WSKAZOWKA)
				return function(wiek)
					local c = K.kuKamerze(z) * CFrame.new(0, 0.08, 0)
					local g = R * 1.12 / 3 * sprezyscie(wiek / 0.2) * (1 - gladko((wiek - 1.24) / 0.26))
					local pedzi = wybicie(wiek / 0.9)
					rys(c, g)
					w1(c * CFrame.new(0, 0.2, 0) * CFrame.Angles(0, -9 * pedzi - 0.6, 0), g)
					w2(c * CFrame.new(0, 0.26, 0) * CFrame.Angles(0, -3 * pedzi + 0.9, 0), g * 0.72)
				end
			end)
			po(fx, 0.02, function()
				K.rozrzut(fx, { ZEBATKA, ODLAMEK, KUPKA, KOLUMNA, KUPKA }, { p = (K.kuKamerze(z) * CFrame.new(0, h * 0.34, R * 0.6)).Position, ile = 7, sila = 12, gora = 11, czas = 0.9, podloga = z.Y, w = 1.3 })
			end)
		end,
	}

	-- stan: złoty pierścień z dwunastoma godzinami krąży wokół pasa i tyka; po ciosie pękają trzy pierścienie i sypie się piasek
	local GODZINA = K.przedmiot("godzina", { { "blok", 0.8, 0.7, 0.8, 0, 0, 0, ZLOTO_J } })
	local rozbity = K.razem({ K.luk({ R = 2, szer = 0.34, gr = 0.44, n = 9, od = 205, do_ = 515, barwy = { ZLOTO, ZLOTO_J } }) }, { K.luk({ R = 1.36, szer = 0.3, gr = 0.4, n = 8, barwy = { ZLOTO_J, ZLOTO } }) }, { K.luk({ R = 0.76, szer = 0.28, gr = 0.36, n = 6, barwy = { ZLOTO, ZLOTO_J } }) },
		{ { { "elipsa", 0.9, 1.7, 0.6, -1.6, -1.2, 0.2, PIACH, 0, 0, 18 }, { "elipsa", 1.5, 0.8, 0.8, -1.9, -2, 0.2, PIACH_J } } })
	local ROZBITY = K.przedmiot("rozbity_zegar", rozbity)
	Efekty.WYGLADY.pierscien_godzin = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.5)
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		local pier, godz = K.bryly(b, OBRECZ), {}
		for i = 1, 12 do
			godz[i] = K.bryly(b, GODZINA)
		end
		local R = math.min(K.promienPostaci(aktor) * 0.8, 5.6)
		local q = R / 5
		function o:rysuj(cf)
			local puls = self.pulsy / 0.5
			local g = sprezyscie(self.wiek / 0.3)
			-- tyka: co pół sekundy przeskakuje o jedną godzinę
			local t = self.wiek * 2
			local tik = math.floor(t) + sprezyscie((t % 1) / 0.35)
			local c = K.kuKamerze(cf.Position) * CFrame.new(0, aktor.wpis.wysokosc * 0.36 + 0.3 * puls, 0) * CFrame.Angles(0, tik * -0.5236, 0.05 * math.sin(self.wiek * 1.7))
			pier(c, R * g * (1 + 0.06 * puls))
			for i, rys in godz do
				local a = i * 0.5236
				rys(c * CFrame.new(math.cos(a) * R * g, 0.42 * q, math.sin(a) * R * g) * CFrame.Angles(0, -a, 0), q * g * (if i % 3 == 0 then 1.3 else 0.95))
			end
		end
		function o:trafiony(p: Vector3, kier: Vector3)
			local c = K.kuKamerze(p) * CFrame.new(0, 0, 1.2)
			K.pokaz(fx, ROZBITY, { czas = 0.52, w = 0.95, rosnie = 0.08, znika = 0.18, ruch = function(wiek)
				return c * CFrame.Angles(0, 0, 0.5 * math.exp(wiek * -9)), 1
			end })
			K.rozrzut(fx, { KUPKA, ZEBATKA, KUPKA }, { p = p, ile = 4, sila = 6, gora = 8, czas = 0.75, podloga = aktor:cfZiemi().Position.Y, w = 0.9, kier = kier * -1 })
		end
		return o
	end
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	local K, Scenki = ScenkiWalki.narzedzia, ScenkiWalki.SCENKI
	obeliski(K, Scenki, Efekty3D)
	slonce(K, Scenki, Efekty3D)
	klepsydra(K, Scenki, Efekty3D)
end

return M
