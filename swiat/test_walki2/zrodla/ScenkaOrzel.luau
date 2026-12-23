--[[
	ScenkaOrzel — umiejętności Orła Wichroskrzydłego (Galewing Eagle, Góry) według arkuszy
	assets/refs/vfx_umiejetnosci/gory_icicle_feathers.jpg i gory_feather_cage.jpg (D-326). Jedna umiejętność = jedna funkcja niżej.

	  lodowy_pocisk   Icicle Feathers  przed orłem rozkłada się wachlarz pięciu piór z lodowymi ostrzami, a spod skrzydeł wychodzą
	                                   zawijasy wiatru → pióra lecą w kluczu jak dzikie gęsi, za każdym jasna smuga → wielkie lodowe
	                                   pióro wbija się za kotem, dookoła rozlatują się bryłki lodu i biały puch → na ziemi zostaje
	                                   szron w kształcie rozłożonych skrzydeł, a kot nosi parę zamarzniętych skrzydeł (spowolnienie)
	  uscisk_korzeni  Feather Cage     orzeł owija się skrzydłami, wokół niego krąży turkusowy wiatr → cztery pióra nurkują jak
	                                   włócznie, wokół kota kręci się lej z piór → osiem wielkich piór wbija się w śnieg, pochyla do
	                                   środka, a złota obręcz spina je w klatkę z chorągiewkami → klatka pęka, zostaje róża wiatrów
	                                   z piór, a na głowie kota kręci się karuzela (ogłuszenie)

	Pola czasu (styl, predkosc, kamera) są z wpisu krainy: swiat/gory_potwory/do_gry/walka.py.
	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	orzel_wichroskrzydly = {
		lodowy_pocisk = { styl = "pocisk", pocisk = "orzel_klucz_pior", predkosc = 13, grot = 1.7, wstrzas = 0.45, scenka = "orzel_lodowe_piora", stop = 0.07, nazwa = "Icicle Feathers", wyglady = { spowolnienie = "orzel_zamarzle_skrzydla" } },
		uscisk_korzeni = { styl = "pocisk", pocisk = "orzel_nurkujace_piora", predkosc = 13, grot = 0, kamera = false, punkt = "Korzenie", puszcza = 0.53, wstrzas = 0.45, scenka = "orzel_klatka", stop = 0.07, nazwa = "Feather Cage", wyglady = { ogluszenie = "orzel_karuzela" } },
	},
}
local rad = math.rad
local V = Vector3.new
-- barwy z arkuszy: łupkowe pióra, czysty lód, śnieg z liliowym cieniem, złoto, chorągiewki
local LUPEK, LUPEK_J, LUPEK_C, TRZON = "#54496A", "#74688E", "#42385A", "#26243A"
-- światło areny Gór przesuwa barwy w zieleń, więc złoto jest tu bardziej pomarańczowe, a lód i cienie bliżej fioletu niż na arkuszu
local LOD, LOD_J, LOD_C, LOD_B = "#5AA2F0", "#A2CEFA", "#2A70D0", "#DDF4FF"
local SNIEG, SNIEG_C, SNIEG_L = "#F4F8FF", "#C2D2F4", "#E0C4EA"
local ZLOTO, ZLOTO_J, ZLOTO_C = "#FA8020", "#FFA03C", "#BC5418"
local FLAGI = { "#E2352F", "#FFB32E", "#2E7BE0", "#35A84C" }

-- odłamki wspólne dla obu umiejętności
local function chorazka(K, nr: number)
	return K.przedmiot("orzel_choragiewka_" .. nr, K.razem({ { { "blok", 0.15, 1.3, 0.15, -0.3, -0.1, 0, "#5A3440" } } }, { K.zab(0.85, 0.62, 0.12, FLAGI[nr]), -0.24, 0.2, 0, 0, 0, -90 }))
end
local function bryla(K)
	return K.przedmiot("orzel_bryla_sniegu", { { "blok", 0.95, 0.66, 0.8, 0, 0, 0, SNIEG, 12, 24, 14 }, { "blok", 0.66, 0.74, 0.7, 0.24, -0.04, 0.1, SNIEG_C, 30, 50, -20 } })
end

------------------------------------------------------------------ ICICLE FEATHERS
local function lodowePiora(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie

	-- wielkie pióro (czubek w +Y, długość ok. 4,9): ciemny trzon, łupkowa chorągiewka, lodowe ostrze i lodowe zadry
	local WIELKIE = K.przedmiot("orzel_wielkie_pioro", K.razem({ {
		{ "blok", 0.22, 4, 0.56, 0, -0.85, 0, TRZON }, { "blok", 0.86, 1.5, 0.34, -0.43, -0.3, 0, LUPEK_J }, { "blok", 0.86, 1.5, 0.34, 0.43, -0.5, 0, LUPEK },
		{ "klin", 0.34, 0.5, 0.86, -0.43, -1.3, 0, LUPEK_J, 0, 90, 180 }, { "klin", 0.34, 0.5, 0.86, 0.43, -1.5, 0, LUPEK, 0, -90, 180 }, { "blok", 1.9, 0.62, 0.4, 0, 0.6, 0, LOD_J },
	} }, { K.zab(2, 1.9, 0.42, LOD_J, LOD), 0, 0.88, 0 }, { K.zab(1.15, 0.8, 0.36, LOD_J, LOD), -0.86, 0.36, 0, 0, 0, 26 }, { K.zab(1.15, 0.8, 0.36, LOD, LOD_C), 0.86, 0.3, 0, 0, 0, -26 },
		{ K.zab(1.4, 0.8, 0.32, LOD_J, LOD), -0.06, -2.3, 0, 0, 0, 40 }, { K.zab(1.4, 0.8, 0.32, LOD, LOD_C), 0.06, -2.4, 0, 0, 0, -44 }))

	-- pióro do wachlarza i lotu: ten sam kształt z siedmiu brył
	local PIORO = K.przedmiot("orzel_pioro", K.razem({ {
		{ "blok", 0.17, 2.6, 0.38, 0, -0.55, 0, TRZON }, { "blok", 0.5, 1.15, 0.26, -0.26, -0.2, 0, LUPEK_J }, { "blok", 0.5, 1.15, 0.26, 0.26, -0.28, 0, LUPEK },
		{ "blok", 0.3, 0.95, 0.24, -0.34, -1.05, 0, LOD_J, 0, 0, 38 }, { "blok", 0.3, 0.95, 0.24, 0.34, -1.12, 0, LOD, 0, 0, -38 },
	} }, { K.zab(1.55, 1.3, 0.34, LOD_J, LOD), 0, 0.3, 0 }))

	-- bryłki lodu, puch, zawijas wiatru
	local LODOWA = K.przedmiot("orzel_bryla_lodu", K.razem({ K.romb(1.5, 0.92, 0.62, LOD_J, LOD, 0.62) }, { { { "blok", 0.4, 0.62, 0.7, -0.06, 0.02, 0, LOD_B, 0, 0, 20 } } }))
	local LODOWA_M = K.przedmiot("orzel_okruch_lodu", { { "blok", 0.5, 0.86, 0.46, 0, 0, 0, LOD, 20, 30, 24 }, { "blok", 0.4, 0.62, 0.5, -0.1, 0.12, 0.06, LOD_J, 10, 50, 40 } })
	local PUCH = K.przedmiot("orzel_puch", { { "elipsa", 1.25, 0.8, 0.5, 0, 0, 0, SNIEG, 0, 0, 24 }, { "elipsa", 0.8, 0.72, 0.54, -0.24, -0.14, 0.05, SNIEG_L, 0, 0, 40 }, { "elipsa", 0.72, 0.6, 0.56, 0.24, 0.2, 0.06, "#FFFFFF" } })
	local pkt = {}
	for i, q in K.spirala(8, 0.34, 1.15, 1.45, -60) do
		pkt[i] = { q[1], q[2], 0.4 + 0.2 * q[4] }
	end
	local ost, przed = pkt[8], pkt[7]
	for j = 1, 2 do
		table.insert(pkt, { ost[1] + (ost[1] - przed[1]) * 0.9 * j, ost[2] + (ost[2] - przed[2]) * 0.8 * j + 0.1 * j, 0.62 - 0.2 * j })
	end
	local ZAWIJAS = K.przedmiot("orzel_zawijas", K.sznur(pkt, 0.42, 0.3, 0, { SNIEG, SNIEG_C, SNIEG }, 2.3))
	local SMUGA = K.przedmiot("orzel_smuga", { { "klin", 0.2, 0.62, 3.6, -1.8, 0, 0, LOD_B, 0, 90, 0 }, { "blok", 1.7, 0.2, 0.24, -1.2, -0.28, 0.02, LOD_J } })

	-- szron w kształcie skrzydeł: białe pióra pod spodem, błękitne na wierzchu (płasko)
	local skrzydlo = {}
	for _, q in { { 34, 3.5 }, { 10, 3.6 }, { -14, 3.2 }, { -40, 2.6 }, { -70, 1.9 } } do
		table.insert(skrzydlo, { K.zab(q[2], 1.2, 0.1, "#FFFFFF", SNIEG), 0.35, 0, 0, 0, 0, q[1] - 90 })
		table.insert(skrzydlo, { { { "blok", 0.66, q[2] * 0.66, 0.14, 0, q[2] * 0.36, 0.02, if q[1] % 20 == 10 then LOD_J else "#A9E0F8" } }, 0.35, 0, 0, 0, 0, q[1] - 90 })
	end
	local prawe = K.razem(table.unpack(skrzydlo))
	local SZRON = K.przedmiot("orzel_szron_skrzydla", K.razem({ prawe, 0, 0, 0, -90 }, { K.lustro(prawe), 0, 0, 0, -90 }))

	-- stan: para zamarzniętych skrzydeł z soplami i czapą śniegu (za plecami kota)
	local sople = { { { { "blok", 1.7, 0.74, 0.5, 0.62, -0.05, 0.1, "#55679C", 0, 0, -16 }, { "elipsa", 1.35, 0.78, 0.96, 0.3, 0.36, 0.1, SNIEG }, { "elipsa", 1.1, 0.58, 0.86, 1.05, 0.14, 0.12, SNIEG_C, 0, 0, -16 } } } }
	for i, q in { { 0.12, 2.3, 0 }, { 0.5, 2.8, 10 }, { 0.92, 2.4, 22 }, { 1.24, 1.8, 38 } } do
		table.insert(sople, { K.zab(q[2], 0.96, 0.34, if i % 2 == 0 then LOD_J else LOD, if i % 2 == 0 then LOD else LOD_C), q[1], -0.1 * i, -0.06 * i, 0, 0, 180 + q[3] })
	end
	local jedno = K.razem(table.unpack(sople))
	local SKRZYDLA = K.przedmiot("orzel_zamarzle_skrzydla", K.razem({ jedno, 0.55, 0, 0 }, { K.lustro(jedno), -0.55, 0, 0 }))
	local FLAGA_CZ, FLAGA_Z = chorazka(K, 1), chorazka(K, 2)

	-- układ pięciu piór: wachlarz (x = 0) → klucz (x = 1); wynik: przesunięcie w przód, w górę, obrót od osi lotu
	local KLUCZ = { { 0, 0 }, { -1.5, 1.15 }, { -1.5, -1.15 }, { -2.9, 2.1 }, { -2.9, -2.1 } }
	local KAT = { 0, 27, -27, 54, -54 }
	local function uklad(i: number, x: number, rozwarcie: number): (number, number, number)
		local a = rad(KAT[i]) * rozwarcie
		local px, py = -1.4 + math.cos(a) * 1.75, math.sin(a) * 1.75
		return px + (KLUCZ[i][1] - px) * x, py + (KLUCZ[i][2] - py) * x, a * (1 - x)
	end
	local WLK = { 1.3, 1.08, 1.08, 0.9, 0.9 }

	Efekty.POCISKI.orzel_klucz_pior = K.pocisk(function(b)
		local pi, sm = {}, {}
		for i = 1, 5 do
			pi[i], sm[i] = K.bryly(b, PIORO), K.bryly(b, SMUGA)
		end
		return function(c, wiek, u)
			local x = gladko((u - 0.06) / 0.34)
			for i = 1, 5 do
				local px, py, a = uklad(i, x, 1)
				local drzy = 0.05 * math.sin(wiek * 40 + i * 2)
				local e = c * CFrame.new(px, py + drzy, 0.1 * i) * CFrame.Angles(0, 0, a)
				pi[i](e * CFrame.Angles(0, 0, -math.pi / 2) * CFrame.Angles(0, 0.5 * math.sin(wiek * 12 + i), 0), WLK[i])
				sm[i](e * CFrame.new(-1.3 * WLK[i], 0, -0.05), WLK[i] * gladko((u - 0.12) / 0.2) * (if i > 3 then 0.8 else 1))
			end
		end
	end)

	-- pióra wbite w ziemię czubkiem w dół; lista = { { bok, głąb (+ od widza), wielkość, pochylenie } }
	local function wbite(fx, z: Vector3, lista, s: number, czas: number)
		for i, q in lista do
			po(fx, 0.035 * (i - 1), function()
				K.pokaz(fx, PIORO, { czas = czas - 0.03 * i, w = q[3] * s, rosnie = 0, znika = 0.2, ruch = function(wiek)
					local u = math.min(1, wiek / 0.07)
					local t = math.max(0, wiek - 0.07)
					local kiwa = 0.24 * math.exp(t * -8) * math.sin(t * 38)
					return K.kuKamerze(z) * CFrame.new(q[1] * s, 5 * (1 - u) * s, -q[2] * s) * CFrame.Angles(0, 0, rad(180 + q[4]) + kiwa) * CFrame.new(0, -1.05 * q[3] * s, 0), 1
				end })
			end)
		end
	end

	-- niski wieniec śniegu przy ziemi zamiast kurzu
	local BRYLA = bryla(K)
	local function sniezek(fx, z: Vector3, s: number, ile: number)
		K.krag(fx, z, BRYLA, { ile = ile, R = 1.5 * s, czas = 0.42, w = 0.85 * s, od = 20, do_ = 380, rosnie = 0.07, znika = 0.24, wys = 0.2, losowo = 0.25, przed = 0.7, ruch = function(wiek)
			return 1 + 0.9 * wybicie(wiek / 0.4), 0.7 * math.sin(math.pi * math.min(1, wiek / 0.4)), nil, 1
		end })
	end

	Scenki.orzel_lodowe_piora = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.24, k.czas)
			-- wachlarz rozkłada się przed piersią orła, czubkami do kota
			ruch(fx, T, function(b)
				local pi = {}
				for i = 1, 5 do
					pi[i] = K.bryly(b, PIORO)
				end
				return function(wiek, u)
					local c, zn = K.ukladCiosu(K.punktA(A, "Pocisk", 0.6), k.kier)
					local otw = sprezyscie((u - 0.1) / 0.55)
					for i = 1, 5 do
						local px, py, a = uklad(i, 0, otw)
						local cofa = -0.7 * gladko((u - 0.55) / 0.45)
						pi[i](c * CFrame.new((px + cofa) * zn, py - 0.4, 1.2 + 0.1 * i) * CFrame.Angles(0, 0, (a - math.pi / 2) * zn), WLK[i] * math.min(1, wiek * 12))
					end
				end
			end)
		end,
		wypuszczenie = function(fx, k)
			local A, s, T = k.A, k.s, k.czas
			-- zawijasy wiatru spod skrzydeł
			local c, zn = K.ukladCiosu(A:cfZiemi().Position, k.kier)
			for i, q in { { 2.3, 1.5, 1.25, 1 }, { 0.6, 1, 0.9, -1 }, { 3.9, 0.9, 0.75, -1 } } do
				po(fx, 0.05 * (i - 1), function()
					K.pokaz(fx, ZAWIJAS, { czas = 0.46, w = q[3], rosnie = 0.12, znika = 0.2, ruch = function(wiek)
						return c * CFrame.new((q[1] + 2.4 * wybicie(wiek / 0.46)) * zn, q[2] + 0.4 * wiek, 2.4) * CFrame.Angles(0, if q[4] * zn > 0 then 0 else math.pi, wiek * -3 * q[4])
					end })
				end)
			end
			if k.unik then
				-- pudło: cały klucz wbija się w ziemię za kotem i zostawia mały ślad szronu
				local za = k.ziemia + k.kier * 4.8
				po(fx, T * 1.05, function()
					wbite(fx, za, { { 0, 0, 1.3, 26 * zn }, { -1.3, 0.6, 1, 14 * zn }, { 1.3, 0.4, 1, 34 * zn }, { 0.6, -0.8, 0.85, 20 * zn } }, s, 0.85)
					sniezek(fx, za, s, 5)
					K.wachlarz(fx, { LODOWA_M, PUCH }, { p = za + V(0, 1, 0), ile = 6, od = 10, do_ = 170, R0 = 0.4, R1 = 2.6, czas = 0.44, w = 0.85, blizej = 0.3 })
				end)
				po(fx, T + 0.35, function()
					K.pokaz(fx, SZRON, { czas = 1, w = 0.6 * s, rosnie = 0.18, znika = 0.24, cf = K.kuKamerze(za) * CFrame.new(0, 0.1, 0) })
				end)
				return
			end
			-- wielkie pióro spada z góry i wbija się za kotem dokładnie w chwili trafienia
			local za = k.ziemia + k.kier * 1.9 * s - K.przodKamery(k.ziemia) * 1.1
			local pochyl = CFrame.Angles(0, 0, rad(180 + 13 * zn))
			K.spada(fx, WIELKIE, { przed = T, cel = za + V(0, 2.75 * s, 0), wys = 8, bokiem = -3 * zn, lot = 0.24, stoi = if k.konczy then 0.3 else 0.72, znika = 0.2, w = 1.2 * s, zgniot = 0.16, obrot = pochyl, wlot = CFrame.Angles(0, 0, rad(180 + 30 * zn)) })
		end,
		trafienie = function(fx, k)
			local s, p, z = k.s, k.punkt, k.ziemia
			local h = K.wzrostCelu(k.D)
			K.blysk(fx, k.D, K.hex(LOD_J), 0.09)
			local _, zn = K.ukladCiosu(z, k.kier)
			-- wieniec: bryłki lodu i biały puch, środek pusty
			K.wachlarz(fx, { LODOWA, PUCH, LODOWA_M, LODOWA, LODOWA_M }, { p = V(z.X, z.Y + h * 0.52, z.Z), ile = if k.krytyk then 7 else 12, R0 = 1.5 * s, R1 = 3.7 * s, czas = 0.56, w = 1.06 * s, blizej = 0.8, losowo = 0.12, obrot = 30 })
			-- dwa mniejsze pióra po bokach
			po(fx, if k.krytyk then 0.26 else 0.03, function()
				wbite(fx, z, { { -2.5 * zn, 0.7, 0.95, -16 * zn }, { 2.9 * zn, -0.7, 0.9, 24 * zn } }, s, 0.72)
			end)
			sniezek(fx, z, s, if k.krytyk then 3 else 5)
			po(fx, if k.krytyk then 0.42 else 0.16, function()
				K.rozrzut(fx, { PUCH, LODOWA_M, FLAGA_CZ, LODOWA_M, PUCH, FLAGA_Z, LODOWA_M }, { p = V(p.X, z.Y + h * 0.7, p.Z), ile = if k.krytyk then 4 else 7, sila = 10, gora = 13, czas = 1.05, podloga = z.Y, w = 0.95 * s })
			end)
			po(fx, 0.46, function()
				K.pokaz(fx, SZRON, { czas = 1.2, w = 0.98 * s, rosnie = 0.2, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.12, 0.5) })
			end)
		end,
	}

	Efekty.WYGLADY.orzel_zamarzle_skrzydla = K.stan(SKRZYDLA, {
		puls = 0.7, w = 0.82, gora = -0.75, tyl = 0.4, z = -0.75, kiwa = 0.05, prosto = true, szczyt = 0.4, odpryski = { LODOWA_M, PUCH }, ile = 5,
		ruch = function(wiek, puls)
			return CFrame.new(0, 0.1 * math.sin(wiek * 3), 0), 1, 1 + 0.05 * math.sin(wiek * 3) + 0.2 * math.sin(puls * 12) * puls
		end,
	})
end

------------------------------------------------------------------ FEATHER CAGE
local function klatkaZPior(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local KRAW, TURKUS, TURKUS_J = "#86B4DC", "#25B9CC", "#7DE6EE"

	-- pióro klatki w trzech członach; każdy ma początek w zerze i rośnie w +Y
	local H1, H2 = 3.0, 2.75
	local dolL = { { "blok", 0.92, 2.2, 0.3, 0, 1.92, 0, LUPEK_J }, { "blok", 0.2, 3.1, 0.42, 0, 1.45, 0, KRAW }, { "klin", 0.3, 0.6, 0.46, -0.23, 0.54, 0, LUPEK_J, 0, 90, 180 }, { "klin", 0.3, 0.6, 0.46, 0.23, 0.54, 0, LUPEK, 0, -90, 180 } }
	local srodL = { { "blok", 0.86, H2 + 0.1, 0.28, 0, H2 / 2, 0, LUPEK }, { "blok", 0.18, H2 + 0.1, 0.4, 0, H2 / 2, 0, KRAW } }
	local czubL = K.zab(1.25, 0.72, 0.28, LUPEK_J, LUPEK)
	local DOL, SROD, CZUB = K.przedmiot("orzel_klatka_dol", dolL), K.przedmiot("orzel_klatka_srodek", srodL), K.przedmiot("orzel_klatka_czub", czubL)

	local OBRECZ = K.przedmiot("orzel_zlota_obrecz", K.razem({ K.luk({ R = 0.82, szer = 0.34, gr = 0.46, n = 10, barwy = { ZLOTO_J, ZLOTO } }), 0, 0, 0, 90 }))
	local FLAGA = {}
	for i, barwa in FLAGI do
		FLAGA[i] = K.przedmiot("orzel_proporczyk_" .. i, K.razem({ K.zab(0.78, 0.7, 0.1, barwa, barwa), 0, 0, 0, 0, 0, 180 }))
	end

	-- cała klatka w jednym kawałku: tylko do porównania z arkuszem
	local cala = { { K.razem({ K.luk({ R = 0.82, szer = 0.34, gr = 0.46, n = 10, barwy = { ZLOTO_J, ZLOTO } }), 0, 4.78, 0, 90 }) } }
	for i = 1, 8 do
		local a = -50 + (i - 1) * 40
		local pion = K.razem({ dolL, 0, 0, 2.45, 3 }, { srodL, 0, H1, 2.6, -48 }, { czubL, 0, 4.82, 0.56, 16 })
		table.insert(cala, { pion, 0, 0, 0, 0, a + 90, 0 })
		if i < 8 then
			local e = rad(a + 20)
			table.insert(cala, { K.razem({ K.zab(0.78, 0.7, 0.1, FLAGI[i % 4 + 1]), 0, 0, 0, 0, 0, 180 }), math.cos(e) * 2.65, 2.5, math.sin(e) * -2.65, 0, a + 110, 0 })
		end
	end
	K.przedmiot("orzel_klatka", K.razem(table.unpack(cala)))

	-- długie pióro: włócznia (czubek w +Y) i płaskie pióro do leja, karuzeli i róży wiatrów
	local WLOCZNIA = K.przedmiot("orzel_wlocznia", K.razem({ { { "blok", 0.4, 2.3, 0.26, -0.2, 0, 0, LUPEK_J }, { "blok", 0.4, 2.3, 0.26, 0.2, -0.1, 0, LUPEK }, { "blok", 0.15, 3.3, 0.36, 0, -0.5, 0, KRAW } } }, { K.zab(1, 0.8, 0.26, LUPEK_J, LUPEK), 0, 1.1, 0 }))
	local PIORKO = K.przedmiot("orzel_pioro_lupek", K.razem({ { { "blok", 0.66, 1.2, 0.2, 0, 0, 0, LUPEK_J }, { "blok", 0.13, 1.9, 0.28, 0, -0.35, 0, KRAW } } }, { K.zab(0.66, 0.66, 0.2, LUPEK_J, LUPEK), 0, 0.58, 0 }))
	local LEJ = K.przedmiot("orzel_pioro_leja", { { "blok", 2.1, 0.6, 0.18, 0, 0, 0, LUPEK_J }, { "blok", 2.5, 0.14, 0.26, 0.1, 0, 0, KRAW } })
	local SMUGA = K.przedmiot("orzel_turkusowa_smuga", K.szrama(2.4, 0.3, 0.16, TURKUS_J))
	local KRAG = K.przedmiot("orzel_turkusowy_krag", K.razem({ K.luk({ R = 1, szer = 0.15, gr = 0.1, n = 12, od = 0, do_ = 300, barwy = { TURKUS_J, TURKUS }, ostro = true }), 0, 0, 0, 90 }))
	local SNIEG_K, OBR_M = bryla(K), K.przedmiot("orzel_obraczka", K.luk({ R = 0.5, szer = 0.2, gr = 0.24, n = 6, barwy = { ZLOTO_J, ZLOTO } }))
	local CHLUST = K.przedmiot("orzel_chlust_sniegu", { { "blok", 1.15, 1.05, 0.8, -0.2, 0.26, 0, SNIEG, 14, 20, 24 }, { "blok", 0.95, 0.8, 0.8, 0.52, 0.14, 0.12, SNIEG_C, -10, 34, -22 } })
	local FLAGA_M = { chorazka(K, 1), chorazka(K, 3), chorazka(K, 4) }

	-- ślad: róża wiatrów z ośmiu piór na śnieżnym pierścieniu (płasko)
	local roza = { { K.luk({ R = 2.2, szer = 0.95, gr = 0.1, n = 8, od = 22.5, do_ = 382.5, barwy = { SNIEG, SNIEG_C } }), 0, 0, 0, -90 } }
	for i = 1, 8 do
		table.insert(roza, { K.razem({ K.zab(2.3, 0.8, 0.18, LUPEK_J, LUPEK), 0, 1.7, 0.08 }), 0, 0, 0, -90, 0, i * 45 })
	end
	local ROZA = K.przedmiot("orzel_roza_wiatrow", K.razem(table.unpack(roza)))

	-- stan: karuzela — złota obręcz z sześcioma chorągiewkami i stojącym piórem
	local kar = { { K.luk({ R = 1.12, szer = 0.32, gr = 0.36, n = 10, barwy = { ZLOTO_J, ZLOTO } }), 0, 0, 0, 90 }, { { { "blok", 0.6, 0.8, 0.2, 0, 0.86, 0, LUPEK_J }, { "blok", 0.14, 1.3, 0.28, 0, 0.7, 0, KRAW } } }, { K.zab(0.5, 0.6, 0.2, LUPEK_J, LUPEK), 0, 1.24, 0 } }
	for i = 1, 6 do
		table.insert(kar, { K.razem({ K.zab(0.66, 0.66, 0.1, FLAGI[(i - 1) % 4 + 1]), 0, -0.14, 1.2, 0, 0, 180 }), 0, 0, 0, 0, i * 60, 0 })
	end
	local KARUZELA = K.przedmiot("orzel_karuzela", K.razem(table.unpack(kar)))
	local LUK_W = K.przedmiot("orzel_wir_karuzeli", K.razem({ K.luk({ R = 1.75, szer = 0.16, gr = 0.1, n = 4, od = 0, do_ = 120, barwy = { TURKUS_J, "#FFE27A" }, ostro = true }), 0, 0, 0, 90 }))

	-- cztery włócznie nurkują jedna za drugą
	Efekty.POCISKI.orzel_nurkujace_piora = K.pocisk(function(b)
		local l, sm = {}, {}
		for i = 1, 4 do
			l[i], sm[i] = K.bryly(b, WLOCZNIA), K.bryly(b, SMUGA)
		end
		local MIEJSCE = { { 0.4, 0.2, 1.15 }, { -1.5, 1.3, 0.95 }, { -1.9, -0.9, 0.95 }, { -3.6, 0.6, 0.85 } }
		return function(c, wiek, u)
			for i, q in MIEJSCE do
				local h = 2.2 * math.sin(math.pi * math.clamp(u * 1.05, 0, 1))
				local kat = math.atan2(math.cos(math.pi * u) * 2.2 * math.pi, 9)
				local g = q[3] * math.min(1, wiek * 12) * (1 - gladko((u - 0.86) / 0.12))
				local e = c * CFrame.new(q[1], q[2] + h, 0.2 * i) * CFrame.Angles(0, 0, kat)
				l[i](e * CFrame.Angles(0, 0, -math.pi / 2) * CFrame.Angles(0, wiek * 9 + i, 0), g)
				sm[i](e * CFrame.new(-3 * q[3], 0.3, 0), g * math.min(1, wiek * 6))
			end
		end
	end)

	-- pióra klatki: wbijają się odchylone na zewnątrz, zamykają do środka, na koniec otwierają się i zapadają.
	-- N piór z przerwą od strony widza; tWbij = kiedy pierwsze dotyka ziemi, tZamk, tPusc = zamknięcie i otwarcie (od początku ruchu)
	-- przerwa jest po stronie, w którą patrzy cel (bok = 1: w prawo na ekranie), żeby było widać pyszczek
	local function klatka(fx, z: Vector3, s: number, N: number, bok: number, tWbij: number, tZamk: number, tPusc: number, zamyka: boolean)
		local koniec = tPusc + 0.24
		ruch(fx, koniec, function(b)
			local l = {}
			for i = 1, N do
				l[i] = { d = K.bryly(b, DOL), m = K.bryly(b, SROD), c = K.bryly(b, CZUB), kat = rad((if bok > 0 then -30 else -35) + (i - 1) * 245 / (N - 1)), o = 0.16 * ((i * 3) % N) / N, los = K.r(-9, 9) }
			end
			local baza = K.kuKamerze(z)
			return function(wiek)
				-- na koniec pióra otwierają się i zapadają pod ziemię
				local otw = math.clamp((wiek - tPusc) / 0.24, 0, 1)
				local x = if zamyka then sprezyscie((wiek - tZamk) / 0.2) * (1 - otw) else 0
				local w = s * (if otw >= 1 then 0 else 1)
				for _, q in l do
					local t = wiek - tWbij - q.o
					local h = (if t < 0 then 9 * math.clamp(t / -0.16, 0, 1) else 0) - 7 * s * otw ^ 1.6
					local jest = if t < -0.16 then 0 else 1
					local drzy = (if t > 0 then math.exp(t * -10) * math.sin(t * 44) * 7 else 0) + (1 - x) * q.los
					local a1, a2, a3 = 22 + drzy + (3 - 22 - drzy) * x, 24 + drzy + (-48 - 24 - drzy) * x, 24 + drzy + (16 - 24 - drzy) * x
					local c1 = baza * CFrame.new(math.cos(q.kat) * 2.45 * s, h, math.sin(q.kat) * -2.45 * s) * CFrame.Angles(0, q.kat + math.pi / 2, 0) * CFrame.Angles(rad(a1), 0, 0)
					local c2 = c1 * CFrame.new(0, H1 * w, 0) * CFrame.Angles(rad(a2 - a1), 0, 0)
					local c3 = c2 * CFrame.new(0, H2 * w, 0) * CFrame.Angles(rad(a3 - a2), 0, 0)
					q.d(c1, w * jest)
					q.m(c2, w * jest)
					q.c(c3, w * jest)
				end
			end
		end)
	end

	Scenki.orzel_klatka = {
		start = function(fx, k)
			-- orzeł owija się skrzydłami (klip), dookoła krążą turkusowe obręcze wiatru
			local A, T = k.A, math.max(0.24, k.czas)
			ruch(fx, T + 0.12, function(b)
				local l = { K.bryly(b, KRAG), K.bryly(b, KRAG), K.bryly(b, KRAG) }
				return function(wiek, u)
					local c = K.kuKamerze(A:cfZiemi().Position)
					for i, rys in l do
						local g = sprezyscie((wiek - 0.03 * i) / 0.14) * (1 - gladko((u - 0.8) / 0.2))
						rys(c * CFrame.new(0, 1 + 1.25 * i, 0) * CFrame.Angles(rad(14), 0, rad(7 * (if i % 2 == 0 then 1 else -1))) * CFrame.Angles(0, wiek * 13 + i * 2, 0), (3.7 - 0.35 * i) * g * (1 - 0.18 * u))
					end
				end
			end)
			K.zlatuja(fx, { PIORKO }, function()
				return K.punktA(A, "Piers", 0.55)
			end, { ile = 6, R = 4, czas = T, w = 0.95, z = 2 })
		end,
		wypuszczenie = function(fx, k)
			local s, T = math.max(k.s, 0.9), k.czas
			local z = if k.unik then k.ziemia + k.kier * 5.8 else k.ziemia
			local ile = if k.unik or k.krytyk then 6 else 7
			-- lej z piór kręci się wokół kota i zwęża
			local LEJ_T, LEJ_N = 0.5, 8
			po(fx, math.max(0, T - LEJ_T), function()
				ruch(fx, LEJ_T * 0.82, function(b)
					local l, kr = {}, { K.bryly(b, KRAG) }
					for i = 1, LEJ_N do
						l[i] = K.bryly(b, LEJ)
					end
					return function(wiek, u)
						local c = K.kuKamerze(z)
						local g = math.min(1, wiek * 12) * (1 - gladko((u - 0.78) / 0.22))
						for i, rys in l do
							local x = (i - 1) / (LEJ_N - 1)
							local a = wiek * 15 + i * 2.3
							local R = (0.9 + 2.2 * x) * s
							rys(c * CFrame.new(math.cos(a) * R, (0.4 + 4.5 * x) * s, math.sin(a) * -R) * CFrame.Angles(0, a + math.pi / 2, 0) * CFrame.Angles(rad(-18), 0, rad(12)), g * s * (0.6 + 0.5 * x))
						end
						for i, rys in kr do
							rys(c * CFrame.new(0, 2.6 * s, 0) * CFrame.Angles(rad(8), wiek * 16 + i * 2, 0), 2.9 * s * g)
						end
					end
				end)
			end)
			-- pióra klatki wbijają się w śnieg w chwili trafienia
			local WCZ = 0.2
			local trzyma = if k.konczy then 0.36 elseif k.krytyk then 0.95 else 0.72
			local _, zn = K.ukladCiosu(z, k.kier)
			po(fx, math.max(0, T - WCZ), function()
				klatka(fx, z, s, ile, -zn, WCZ - 0.06, WCZ + 0.2, WCZ + (if k.unik then 0.62 else trzyma), not k.unik)
			end)
			if k.unik then
				po(fx, T, function()
					K.krag(fx, z, CHLUST, { ile = 6, R = 2.6 * s, czas = 0.5, w = 0.85 * s, od = 30, do_ = 390, rosnie = 0.1, znika = 0.24, przed = 0.6 })
				end)
				po(fx, T + 0.45, function()
					K.pokaz(fx, ROZA, { czas = 0.95, w = 0.7 * s, rosnie = 0.16, znika = 0.24, cf = K.kuKamerze(z) * CFrame.new(0, 0.1, 0) })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, z = math.max(k.s, 0.9), k.ziemia
			local h = K.wzrostCelu(k.D)
			K.blysk(fx, k.D, K.hex(TURKUS_J), 0.08)
			-- śnieg pryska spod piór
			K.krag(fx, z, CHLUST, { ile = if k.krytyk then 2 else 5, R = 2.75 * s, czas = 0.62, w = 0.92 * s, od = 25, do_ = 385, rosnie = 0.09, znika = 0.3, przed = 0.55, losowo = 0.2, ruch = function(wiek)
				return 1 + 0.22 * wybicie(wiek / 0.3), 0.5 * math.sin(math.pi * math.min(1, wiek / 0.4)), nil, 1
			end })
			if not k.konczy then
				-- złota obręcz spada na czubek i spina klatkę, zaraz potem wyskakują chorągiewki
				po(fx, 0.12, function()
					K.pokaz(fx, OBRECZ, { czas = 0.74, w = s, rosnie = 0, znika = 0.14, ruch = function(wiek)
						local u = math.min(1, wiek / 0.14)
						return K.kuKamerze(z) * CFrame.new(0, (4.78 + 4 * (1 - u * u)) * s, 0) * CFrame.Angles(0, wiek * 2, 0), 1, 1 - 0.4 * math.exp(math.max(0, wiek - 0.14) * -12) * (if wiek > 0.14 then 1 else 0)
					end })
				end)
				po(fx, if k.krytyk then 0.44 else 0.26, function()
					K.krag(fx, z, FLAGA, { ile = 7, R = 2.95 * s, czas = 0.56, w = 1.3 * s, od = -40, do_ = 220, wys = 3.3 * s, kolejno = 0.1, rosnie = 0.12, znika = 0.12, doWidza = true, ruch = function(wiek, i, _, kat)
						-- sznur zwisa ku widzowi; chorągiewki zawsze przodem, bo z boku widać tylko kreskę
						return 1, 0.5 * math.sin(kat) - 0.3 * (i % 2), CFrame.Angles(0, 0, 0.24 * math.sin(wiek * 9 + i)), 1
					end })
				end)
			end
			po(fx, if k.krytyk then 1 else 0.08, function()
				K.rozrzut(fx, { SNIEG_K, PIORKO, FLAGA_M[1], SNIEG_K, OBR_M, FLAGA_M[2], PIORKO, FLAGA_M[3] }, { p = z + V(0, h * 0.7, 0), ile = if k.krytyk then 2 else 5, sila = 12, gora = 13, czas = 0.82, podloga = z.Y, w = 0.92 * s })
			end)
			po(fx, if k.konczy then 0.45 elseif k.krytyk then 1.22 else 1.02, function()
				K.pokaz(fx, ROZA, { czas = 1, w = 0.94 * s, rosnie = 0.18, znika = 0.28, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.12, 0) * CFrame.Angles(0, 0.7 * (1 - wybicie(wiek / 0.4)), 0), 1
				end })
			end)
		end,
	}

	Efekty.WYGLADY.orzel_karuzela = K.stan(KARUZELA, {
		puls = 0.6, w = 0.76, gora = 1.3, tyl = 0.1, kiwa = 0.05, szczyt = 2.7, odpryski = { PIORKO, FLAGA_M[1], FLAGA_M[2] }, ile = 3,
		ruch = function(wiek, puls)
			return CFrame.Angles(rad(10), 0, 0) * CFrame.Angles(0, wiek * 3 + puls * 5, 0), 1
		end,
		dodatki = function(b)
			local l = { K.bryly(b, LUK_W) }
			return function(baza, wiek, _, _, g)
				for i, rys in l do
					rys(baza * CFrame.new(0, (0.7 * i - 0.75) * g, 0) * CFrame.Angles(0, wiek * 3 + i * math.pi, 0), g * 0.95)
				end
			end
		end,
	})
end

function M.zarejestruj(Efekty, ScenkiWalki)
	lodowePiora(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
	klatkaZPior(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
