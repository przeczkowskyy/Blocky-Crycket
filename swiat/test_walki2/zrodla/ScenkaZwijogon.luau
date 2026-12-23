--[[
	ScenkaZwijogon — dwie umiejętności Zwijogona (kameleon) według arkuszy z assets/refs/vfx_umiejetnosci/ (D-326).

	Kamuflaż (dzungla_camouflage.jpg): łuski zlatują się do ogona i zwija się z nich tęczowa spirala, wkoło kameleona wstaje
	parawan z siedmiu liści → liście zasłaniają go i kładą się na boki, on sam miga tęczą, na szyi ma kryzę z łusek, na ziemi
	leży mozaika z liści. Stan (skupienie) = tarcza strzelnicza z listkiem na jego boku.

	Smagnięcie językiem (dzungla_tongue_lash.jpg): przed pyskiem zwija się język jak trąbka z odpustu → wystrzeliwuje do kota
	i owija go dwa razy, kameleon wciąga się po nim → smagnięcie: różowy łuk, lepkie nitki strzelają na boki, na ziemi zostaje
	różowa spirala, a na głowie kota dwa skrzyżowane plastry (krwawienie). Przy uniku język przykleja się do ziemi za kotem.

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla kota (k.s = 1).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	zwijogon = {
		skupienie = { styl = "na_siebie", aura = "kamuflaz", scenka = "teczowy_kamuflaz", nazwa = "Kamuflaż", wyglady = { skupienie = "tarcza_z_lisciem" } },
		rozszarpanie = { styl = "wrecz", pazury = "#FF5A3C", wybuch = "liscie", wstrzas = 0.5, kamera = "boczny", scenka = "lepki_jezyk", stop = 0.08, nazwa = "Smagnięcie językiem", wyglady = { krwawienie = "plastry" } },
	},
}
local rad = math.rad
local V = Vector3.new


------------------------------------------------------------------ KAMUFLAŻ
local function kamuflaz(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	-- tęcza łusek: jasna połowa, ciemna połowa
	local TECZA = {
		{ "#8FDB2E", "#5DB81F" }, { "#C6E02A", "#93BF1C" }, { "#FFD02E", "#EFA51A" }, { "#FFA42B", "#EB7A18" }, { "#FF7A45", "#E2522B" },
		{ "#FF5CA8", "#D9327F" }, { "#F765D2", "#C63BA6" }, { "#C672F5", "#9444CC" }, { "#9A73F7", "#6A45CB" }, { "#6CCB3A", "#3F9A2A" },
	}
	local BIEL, WINO = "#FFFFFF", "#4A2350"

	-- łuska w kształcie liścia, czubkiem w górę, podstawa w zerze; pelna = zaokrąglone boki
	local function luska(wys: number, szer: number, gr: number, i: number, pelna: boolean?)
		local b = TECZA[(i - 1) % #TECZA + 1]
		local l = { { K.romb(wys, szer, gr, b[1], b[2], 0.52), 0, wys * 0.48, 0 } }
		if pelna then
			table.insert(l, { { { "elipsa", szer * 1.08, wys * 0.76, gr * 0.7, 0, wys * 0.48, 0, b[2] } } })
		end
		return K.razem(table.unpack(l))
	end
	-- mały listek, środek w zerze
	local function listek(dl: number, szer: number, i: number)
		local b = TECZA[(i - 1) % #TECZA + 1]
		return K.romb(dl, szer, 0.2, b[1], b[2], 0.5)
	end
	local LISTKI = {}
	for j, i in { 1, 3, 4, 6, 8 } do
		LISTKI[j] = K.przedmiot("listek_" .. j, listek(1.2, 0.62, i))
	end

	-- wielka spirala: dwa i pół zwoju z łusek, kolor idzie od limonki (na zewnątrz) do fioletu (w środku)
	local luski, ILE = {}, 30
	local tor, krok = K.spirala(ILE, 0.42, 3, 2.35, 40)
	for i, q in tor do
		local u = q[4]
		local b = TECZA[math.max(1, 9 - math.floor(u * 8.99))]
		luski[ILE + 1 - i] = { "blok", krok * 1.42, 0.5 + 0.5 * u, 0.34 + 0.16 * (i % 2), q[1], q[2], 0, b[i % 2 + 1], 0, 0, q[3] + 15 }
	end
	local SPIRALA = K.przedmiot("teczowa_spirala", luski)

	-- parawan: siedem wysokich liści
	local TARCZE = {}
	for j, i in { 1, 3, 4, 6, 8, 9, 2 } do
		TARCZE[j] = K.przedmiot("tarcza_lisc_" .. j, luska(3.3, 1.5, 0.3, i, true))
	end
	-- wielki liść w czterech pasach z białymi brzegami
	local function pas(y: number, h: number, dol: number, gora: number, i: number)
		local b = TECZA[i]
		local w = math.min(dol, gora)
		local x = math.abs(dol - gora) / 2
		local l = { { "blok", w / 2, h, 0.34, w / -4, y, 0, b[1] }, { "blok", w / 2, h, 0.34, w / 4, y, 0, b[2] } }
		if x > 0.02 then
			local obrot = if gora > dol then 180 else 0
			table.insert(l, { "klin", 0.34, h, x, (w + x) / -2, y, 0, b[1], 0, 90, obrot })
			table.insert(l, { "klin", 0.34, h, x, (w + x) / 2, y, 0, b[2], 0, -90, obrot })
		end
		return l
	end
	local LISC = K.przedmiot("lisc_w_pasy", K.razem({ K.razem({ K.zab(1.15, 2.1, 0.34, TECZA[6][1], TECZA[6][2]), 0, 1.35, 0 }) }, { pas(0.72, 1.1, 2.9, 2.1, 4) }, { pas(-0.5, 1.1, 2.6, 2.9, 3) },
		{ K.zab(1.5, 2.6, 0.34, TECZA[1][2], TECZA[1][1]), 0, -1.1, 0, 0, 0, 180 },
		{ { { "blok", 0.17, 4.7, 0.42, 0, 0, 0, BIEL, neon = true }, { "blok", 1.45, 0.17, 0.42, -0.62, 1.2, 0, BIEL, 0, 0, -24, neon = true }, { "blok", 1.45, 0.17, 0.42, 0.62, 1.2, 0, BIEL, 0, 0, 24, neon = true },
			{ "blok", 1.7, 0.17, 0.42, -0.72, 0, 0, BIEL, 0, 0, -24, neon = true }, { "blok", 1.7, 0.17, 0.42, 0.72, 0, 0, BIEL, 0, 0, 24, neon = true },
			{ "blok", 1.6, 0.17, 0.42, -0.68, -1.2, 0, BIEL, 0, 0, -24, neon = true }, { "blok", 1.6, 0.17, 0.42, 0.68, -1.2, 0, BIEL, 0, 0, 24, neon = true } } }))

	-- kryza na szyi: dziesięć łusek po kolei w barwach tęczy; mozaika na ziemi: liście w wirze
	local kryza, mozaika = {}, {}
	for i = 1, 12 do
		local a = i * 30 + 60
		local b = TECZA[math.min(10, math.floor((i - 1) / 12 * 10) + 1)]
		-- kwadrat postawiony na rogu: róg patrzy na zewnątrz jak czubek łuski
		table.insert(kryza, { "blok", 0.98, 0.98, 0.18 + 0.08 * (i % 2), math.cos(rad(a)) * 1.5, math.sin(rad(a)) * 1.5, 0, b[i % 2 + 1], 0, 0, a + 45 })
	end
	for i = 1, 22 do
		local srodek = i > 13
		local a = if srodek then (i - 13) / 9 * 360 else i / 13 * 360
		local R = if srodek then 2.35 else 3.25
		local b = TECZA[math.floor((a - 1) / 360 * 9) + 1]
		mozaika[i] = { "elipsa", if srodek then 1.9 else 2.2, if srodek then 0.2 else 0.15, 0.9, math.cos(rad(a)) * R, 0, math.sin(rad(a)) * R, b[i % 2 + 1], 0, -a - 52, 0 }
	end
	local KRYZA = K.przedmiot("kryza", kryza)
	local MOZAIKA = K.przedmiot("mozaika", mozaika)

	-- drobiazgi: koniec pnącza zwinięty w ślimak, koralik
	local PNACZE = K.przedmiot("slimak_pnacza", K.sznur({ { 0.02, 0.02, 0.2 }, { 0.2, 0.1, 0.2 }, { 0.1, 0.34, 0.21 }, { -0.2, 0.32, 0.22 }, { -0.36, 0.02, 0.24 }, { -0.2, -0.4, 0.26 }, { 0.12, -0.72, 0.28 } }, 0.2, 0.28, 0, TECZA[10], 2.6))
	local KORALIK = K.przedmiot("koralik", { { "kula", 0.55, 0.55, 0.55, 0, 0, 0, TECZA[5][1] }, { "kula", 0.2, 0.2, 0.2, -0.1, 0.12, 0.2, "#FFF1C9" } })

	-- stan: okrągła tarcza strzelnicza z limonkowym listkiem w środku
	local TARCZA = K.przedmiot("tarcza_strzelnicza", K.razem({ K.krazki({ { 1, WINO }, { 0.94, TECZA[6][1] }, { 0.68, BIEL }, { 0.42, TECZA[4][1] }, { 0.17, BIEL } }, 0.16, 0.07) },
		{ luska(0.95, 0.52, 0.16, 1), -0.02, 0.02, 0.32, 0, 0, 62 }))

	-- środek spirali: ogon kameleona, od strony widza
	local function ogon(A): Vector3
		local z = A:cfZiemi()
		return z.Position - z.LookVector * 1.9 + V(0, 2.1, 0)
	end

	Scenki.teczowy_kamuflaz = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.36, k.czas)
			local z = k.ziemia
			K.zlatuja(fx, LISTKI, function()
				return ogon(A)
			end, { ile = 7, R = 3.6, czas = T * 0.7, w = 0.95, z = 1.7 })
			-- spirala nawija się od brzegu do środka i kręci jak lizak
			K.pokaz(fx, SPIRALA, { czas = T + 0.06, w = 0.8, rosnie = 0, znika = 0.12, ruch = function(wiek)
				return K.kuKamerze(ogon(A)) * CFrame.new(0, 0, 1.55) * CFrame.Angles(0, 0, wiek * -5.2), 1, nil, function(i)
					return math.clamp(wiek / (T * 0.5) * ILE - i + 1, 0, 1)
				end
			end })
			-- parawan: liście wstają w kręgu, krążą, a w chwili przemiany kładą się na boki
			po(fx, T * 0.46, function()
				local T2 = T * 0.54
				ruch(fx, T2 + 0.36, function(b)
					local l = {}
					for i = 1, 7 do
						l[i] = { rys = K.bryly(b, TARCZE[i]), kat = (i - 1) / 7 * 6.283 }
					end
					local uklad = K.kuKamerze(z)
					return function(wiek)
						local t = math.max(0, wiek - T2)
						local kreci = 3.4 * wybicie(math.min(1, wiek / T2)) + 1.2 * t
						for i, q in l do
							local g = sprezyscie((wiek - 0.012 * i) / 0.13) * (1 - gladko((t - 0.14) / 0.18))
							local a = q.kat + kreci
							local R = 3.1 + 1.5 * wybicie(t / 0.3)
							q.rys(uklad * CFrame.new(math.cos(a) * R, 0, math.sin(a) * R * -0.8) * CFrame.Angles(0, a + math.pi / 2, 0) * CFrame.Angles(rad(8 + 74 * gladko(t / 0.24)), 0, 0), if wiek < 0.012 * i then 0 else g)
						end
					end
				end)
			end)
		end,
		aura = function(fx, k)
			local A, z = k.A, k.ziemia
			-- kameleon miga po kolei wszystkimi barwami
			for i, n in { 1, 3, 4, 6, 8, 1 } do
				po(fx, 0.075 * (i - 1), function()
					K.blysk(fx, A, K.hex(TECZA[n][1]), 0.12)
				end)
			end
			-- wielki liść w pasy odwraca się przed nim jak karta
			K.pokaz(fx, LISC, { czas = 0.4, w = 0.62, rosnie = 0.09, znika = 0.14, ruch = function(wiek)
				return K.kuKamerze(A:cfZiemi().Position + V(0, 1.7, 0)) * CFrame.new(-0.9 + 1.5 * wiek / 0.4, 0.3 * wybicie(wiek / 0.3), 2.1) * CFrame.Angles(0, rad(-70 + 250 * wybicie(wiek / 0.4)), rad(-10))
			end })
			K.pokaz(fx, MOZAIKA, { czas = 1.35, w = 0.94, rosnie = 0.2, znika = 0.3, ruch = function(wiek)
				return K.kuKamerze(z) * CFrame.new(0, 0.06, 0) * CFrame.Angles(0, 1.6 * wybicie(wiek / 0.6), 0), 1
			end })
			-- kryza jedzie za szyją
			po(fx, 0.16, function()
				K.pokaz(fx, KRYZA, { czas = 1, w = 0.66, rosnie = 0.18, znika = 0.24, ruch = function(wiek)
					local a, b = K.punktA(A, "Piers", 0.55), K.punktA(A, "Pocisk", 0.5)
					local os = b - a
					os = if os.Magnitude > 0.1 then os.Unit else A:cfZiemi().LookVector
					return CFrame.lookAt(a + os * 0.32 + V(0, 0.25, 0), a + os * -2) * CFrame.Angles(0, 0, 1.4 * wybicie(wiek / 0.5)), 1 + 0.06 * math.sin(wiek * 12)
				end })
			end)
			po(fx, 0.06, function()
				K.rozrzut(fx, { LISTKI[1], KORALIK, LISTKI[4], PNACZE, LISTKI[3], KORALIK }, { p = z + V(0, 1.8, 0), ile = 6, sila = 11, gora = 14, czas = 0.95, podloga = z.Y, w = 0.9 })
			end)
		end,
	}

	Efekty.WYGLADY.tarcza_z_lisciem = K.stan(TARCZA, {
		puls = 0.6, w = 0.82, y = -1, z = 1.75, prosto = true, kiwa = 0.05, szczyt = 0.6, odpryski = { LISTKI[1], LISTKI[4] }, ile = 4,
		ruch = function(wiek, puls)
			return CFrame.Angles(0, 0, 0), 1 + 0.05 * math.sin(wiek * 3) + 0.16 * puls
		end,
	})
end

------------------------------------------------------------------ SMAGNIĘCIE JĘZYKIEM
local function jezyk(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie = K.ruch, K.po, K.gladko, K.wybicie
	local ROZ, ROZ_J, MALINA, MALINA_C = "#F4568C", "#FF9ABD", "#CE2F68", "#96204E"
	local BIEL, WODA, WODA_J = "#FFF4F8", "#46D3CE", "#B8F5F0"
	local PLASTER, PLASTER_J, PLASTER_C, KREW = "#E2A56C", "#F6CB97", "#B97A45", "#E0263C"
	local LISC, LISC_C = "#5CB52B", "#3C8A22"

	-- lepki czubek języka: gruba kula z błyskiem i trzema kroplami; +X = do przodu
	local CZUBEK = K.przedmiot("czubek_jezyka", { { "elipsa", 1.7, 1.3, 1.35, 0.1, 0, 0, ROZ }, { "elipsa", 1.2, 0.5, 1.1, 0.12, 0.36, 0.14, ROZ_J },
		{ "kula", 0.3, 0.3, 0.3, 0.52, 0.42, 0.44, WODA }, { "kula", 0.22, 0.22, 0.22, 0.05, 0.62, 0.4, WODA_J }, { "kula", 0.24, 0.24, 0.24, 0.6, -0.12, 0.6, WODA_J } })

	-- zwinięty jak trąbka z odpustu, w środku czubek
	local rulon, ILE_R = { { "walec", 0.56, 2.7, 2.7, 0, 0, 0, MALINA_C, 0, 90, 0 } }, 20
	local tor, krok = K.spirala(ILE_R, 0.24, 1.42, 2.1, 100)
	for i, q in tor do
		rulon[i + 1] = { "blok", krok * 1.14, 0.32, 0.8, q[1], q[2], 0, if i % 2 == 0 then ROZ else ROZ_J, 0, 0, q[3] }
	end
	table.insert(rulon, { "elipsa", 1.05, 0.8, 0.8, -1.5, -1.05, 0.12, ROZ, 0, 0, 24 })
	table.insert(rulon, { "kula", 0.24, 0.24, 0.24, -1.62, -0.84, 0.5, WODA })
	local RULON = K.przedmiot("zwiniety_jezyk", rulon)
	local KRESKI = K.przedmiot("kreski_zwijania", K.razem({ K.luk({ R = 1.95, szer = 0.34, gr = 0.3, n = 4, od = 96, do_ = 168, barwy = { BIEL, ROZ_J } }) }, { K.luk({ R = 1.95, szer = 0.34, gr = 0.3, n = 4, od = -84, do_ = -12, barwy = { BIEL, ROZ_J } }) }))

	-- sprężyna wokół kota: dwa zwoje taśmy, promień 1; na końcu czubek patrzy w górę
	local zwoje, ILE_Z = {}, 18
	for i = 1, ILE_Z do
		local a = rad(200 - i * 40)
		local rot = CFrame.lookAt(Vector3.zero, V(math.sin(a), 0.12, math.cos(a))) * CFrame.Angles(0, rad(90), 0)
		local x, y, z = math.cos(a), 0.12 + 0.092 * i, math.sin(a) * -1
		zwoje[i * 2 - 1] = { "blok", 0.78, 0.46, 0.16, x, y, z, if i % 2 == 0 then ROZ_J else "#FF86B0", rot = rot }
		zwoje[i * 2] = { "blok", 0.8, 0.16, 0.2, x, y, z, MALINA, rot = rot }
	end
	local ZWOJE = K.przedmiot("owiniety_jezyk", zwoje)

	-- smagnięcie: gruby różowy sierp z białym brzegiem od środka
	local SIERP = K.przedmiot("rozowy_sierp", K.razem({ K.luk({ R = 3, szer = 0.92, gr = 0.4, n = 11, od = 20, do_ = 205, barwy = { ROZ, "#E3437B" }, ostro = true }) },
		{ K.luk({ R = 2.42, szer = 0.34, gr = 0.46, n = 10, od = 30, do_ = 198, barwy = { BIEL }, ostro = true, neon = true }) }))

	-- krople, grudki, listek, nitka
	local KROPLA = K.przedmiot("kropla_wody", { { "kula", 0.48, 0.48, 0.48, 0, 0, 0, WODA }, { "elipsa", 0.24, 0.5, 0.24, 0, 0.28, 0, WODA }, { "kula", 0.16, 0.16, 0.16, -0.1, 0.06, 0.18, "#EDFFFD" } })
	local GRUDKA = K.przedmiot("lepka_grudka", { { "elipsa", 0.72, 0.5, 0.56, 0, 0, 0, ROZ }, { "elipsa", 0.42, 0.3, 0.4, 0.2, 0.18, 0.06, ROZ_J } })
	local LISTEK = K.przedmiot("listek_z", K.szrama(0.95, 0.46, 0.18, LISC))
	local NITKA = K.przedmiot("nitka", K.sznur({ { -0.62, -0.2, 0.2 }, { -0.3, 0.02, 0.22 }, { 0, -0.02, 0.22 }, { 0.24, 0.24, 0.22 }, { 0.6, 0.3, 0.18 } }, 0.2, 0.2, 0, { ROZ }, 2.8))
	local KROPLA_R = K.przedmiot("rozowa_kropla", { { "elipsa", 0.4, 0.84, 0.4, 0, 0, 0, ROZ }, { "kula", 0.46, 0.46, 0.46, 0, -0.22, 0, ROZ_J } })

	-- chwila uderzenia: niski pierścień i osiem lepkich nitek z kulką na końcu (układ płaski, +Y = na zewnątrz)
	local NIC = K.przedmiot("lepka_nic", { { "elipsa", 0.56, 1, 0.46, 0, 0.25, 0, ROZ }, { "elipsa", 0.3, 1.8, 0.3, 0, 1.15, 0, "#E3437B" }, { "kula", 0.7, 0.7, 0.7, 0, 2.05, 0, ROZ } })
	local PIERSCIEN = K.przedmiot("lepki_pierscien", K.razem({ K.luk({ R = 1.75, szer = 0.52, gr = 0.42, n = 12, barwy = { ROZ, "#E3437B" } }), 0, 0, 0, 90 }))

	-- ślad: płaska spirala z kroplami
	local slad, ILE_S = {}, 21
	local torS, krokS = K.spirala(ILE_S, 0.35, 2.85, 2, 20)
	for i, q in torS do
		slad[i] = { "blok", krokS * 1.12, 0.12 + 0.03 * (i % 2), 0.56, q[1], 0, q[2], if i % 2 == 0 then ROZ else "#E3437B", 0, q[3] * -1, 0 }
	end
	for i, q in { { 3.5, 40, 0.5 }, { 3.7, 128, 0.36 }, { 3.4, 205, 0.44 }, { 3.7, 300, 0.4 } } do
		table.insert(slad, { "elipsa", q[3], 0.16, q[3], math.cos(rad(q[2])) * q[1], 0, math.sin(rad(q[2])) * q[1], if i % 2 == 0 then WODA else ROZ_J })
	end
	local SLAD = K.przedmiot("lepka_spirala", slad)

	-- stan: dwa skrzyżowane plastry
	local function plaster(z: number)
		return { { "blok", 1.7, 0.7, 0.16, 0, 0, z, PLASTER_J }, { "walec", 0.16, 0.7, 0.7, -0.85, 0, z, PLASTER_J, 0, 90, 0 }, { "walec", 0.16, 0.7, 0.7, 0.85, 0, z, PLASTER_J, 0, 90, 0 }, { "blok", 0.68, 0.72, 0.2, 0, 0, z, PLASTER } }
	end
	local PLASTRY = K.przedmiot("plastry", K.razem({ plaster(0), 0, 0.72, 0, 0, 0, 42 }, { plaster(0.15), 0, 0.72, 0, 0, 0, -48 },
		{ { { "kula", 0.1, 0.1, 0.1, -0.12, 0.8, 0.27, PLASTER_C }, { "kula", 0.1, 0.1, 0.1, 0.13, 0.66, 0.27, PLASTER_C } } }))
	local KREW_K = K.przedmiot("kropla_krwi", { { "kula", 0.32, 0.32, 0.32, 0, 0, 0, KREW }, { "elipsa", 0.17, 0.36, 0.17, 0, 0.19, 0, KREW } })

	-- taśma języka między dwoma punktami; faluje, gdy luz > 0
	local function tasma(b, n: number)
		local l = {}
		for i = 1, n do
			l[i] = { b("blok", K.hex(if i % 2 == 0 then ROZ else MALINA)), b("blok", K.hex(ROZ_J)) }
		end
		return function(a: Vector3, e: Vector3, g: number, luz: number, faza: number)
			local dl = (e - a).Magnitude
			local widz = K.przodKamery((a + e) / 2)
			local os = if dl > 0.05 then (e - a) / dl else V(1, 0, 0)
			local gora = widz:Cross(os)
			gora = if gora.Magnitude > 0.05 then gora.Unit else Vector3.yAxis
			local function pkt(u: number): Vector3
				return a:Lerp(e, u) + gora * (math.sin(u * 9 + faza) * luz * math.sin(u * math.pi))
			end
			local p0 = pkt(0)
			for i, q in l do
				local p1 = pkt(i / n)
				local d = p1 - p0
				local dd = math.max(d.Magnitude, 0.01)
				local w = g * (1.12 - 0.3 * i / n)
				local jest = if dl > 0.3 and g > 0.05 then 1 else 0
				local x = d / dd
				local y = widz:Cross(x)
				y = if y.Magnitude > 0.05 then y.Unit else gora
				local cf = CFrame.fromMatrix((p0 + p1) / 2, x, y, x:Cross(y))
				K.ust(q[1], V(dd * 1.14 + 0.1, w, w * 0.8) * jest, cf)
				K.ust(q[2], V(dd * 1.14 + 0.1, w * 0.3, w * 0.86) * jest, cf * CFrame.new(0, w * 0.26, 0))
				p0 = p1
			end
		end
	end

	Scenki.lepki_jezyk = {
		start = function(fx, k)
			local A, D, T, s = k.A, k.D, math.max(0.5, k.czas), math.max(k.s, 0.9)
			local STRZAL, LOT = T * 0.36, 0.13
			local function pysk(): Vector3
				return K.punktA(A, "Pocisk", 0.5)
			end
			-- zwija się przed pyskiem i kręci, w chwili strzału rozwija się w taśmę
			K.pokaz(fx, RULON, { czas = STRZAL + 0.12, rosnie = 0.14, znika = 0.12, ruch = function(wiek)
				local _, zn = K.ukladCiosu(pysk(), k.kier)
				return K.kuKamerze(pysk() + k.kier * 0.9 + V(0, 0.15, 0)) * CFrame.new(0, 0, 0.7) * CFrame.Angles(0, 0, wiek * -13 * zn), 0.86 + 0.24 * gladko(wiek / STRZAL)
			end })
			K.pokaz(fx, KRESKI, { czas = STRZAL, rosnie = 0.1, znika = 0.08, ruch = function(wiek)
				local _, zn = K.ukladCiosu(pysk(), k.kier)
				return K.kuKamerze(pysk() + k.kier * 0.9 + V(0, 0.15, 0)) * CFrame.new(0, 0, 0.6) * CFrame.Angles(0, 0, wiek * -7 * zn), 0.95 + 0.12 * math.sin(wiek * 24)
			end })
			-- cel czubka: tułów kota, a przy uniku ziemia za nim
			local z0 = D:cfZiemi().Position
			local za = z0 + k.kier * (2.6 + D.wpis.szerokosc * 0.4) + V(0, 0.35, 0)
			local function cel(): Vector3
				return if k.unik then za else D:cfZiemi().Position - k.kier * 1.1 + V(0, 1.55 * s, 0)
			end
			po(fx, STRZAL, function()
				local KONIEC = T - STRZAL
				ruch(fx, KONIEC + 0.05, function(b)
					local rys, cz = tasma(b, 11), K.bryly(b, CZUBEK)
					return function(wiek)
						local a = pysk()
						local x = wybicie(math.min(1, wiek / LOT))
						local wraca = if k.unik then gladko((wiek - KONIEC + 0.04) / 0.16) else 0
						local e = a:Lerp(cel(), x * (1 - wraca))
						local g = 0.86 * math.min(1, wiek / 0.04) * (1 - gladko((wiek - KONIEC + 0.02) / 0.07))
						rys(a, e, g, 0.75 * math.exp(math.max(0, wiek - LOT) * -7), wiek * -30)
						local c, zn = K.ukladCiosu(e, k.kier)
						cz(c * CFrame.new(0, 0, 0.1) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0), if k.unik or wiek < LOT + 0.05 then g * 1.12 else 0)
					end
				end)
				-- owija kota od dołu do góry
				if not k.unik then
					po(fx, LOT, function()
						local T2 = KONIEC - LOT
						ruch(fx, T2 + 0.01, function(b)
							local rz, cz = K.bryly(b, ZWOJE), K.bryly(b, CZUBEK)
							return function(wiek)
								local c = K.kuKamerze(D:cfZiemi().Position)
								local _, zn = K.ukladCiosu(c.Position, k.kier)
								if zn > 0 then
									c *= CFrame.Angles(0, math.pi, 0)
								end
								local x = wybicie(math.min(1, wiek / 0.24))
								local sciska = 1 + 0.07 * math.sin(wiek * 34) * gladko((wiek - 0.2) / 0.1)
								local R = 1.5 * s * sciska
								rz(c * CFrame.new(0, 0.15 * s, 0), R, nil, function(i)
									return math.clamp(x * ILE_Z - math.ceil(i / 2) + 1, 0, 1)
								end)
								local i = math.min(ILE_Z, x * ILE_Z)
								local a = rad(200 - i * 40)
								cz(c * CFrame.new(math.cos(a) * R, (0.3 + 0.092 * i) * R + 0.15 * s + 0.3 * x, math.sin(a) * R * -1) * CFrame.Angles(0, 0, rad(90) * x), 0.8 * s * math.min(1, wiek / 0.06))
							end
						end)
					end)
				end
			end)
			-- przy uniku czubek plaska w ziemię za kotem
			if k.unik then
				po(fx, STRZAL + LOT, function()
					K.krag(fx, V(za.X, z0.Y, za.Z), NIC, { ile = 6, R = 0.5, czas = 0.5, w = 0.62, pochyl = 62, rosnie = 0.1, znika = 0.2 })
					K.rozrzut(fx, { KROPLA, GRUDKA }, { p = za, ile = 5, sila = 7, gora = 9, czas = 0.7, podloga = z0.Y, w = 0.8 })
				end)
				po(fx, STRZAL + LOT + 0.2, function()
					K.pokaz(fx, SLAD, { czas = 0.95, w = 0.5, rosnie = 0.12, znika = 0.24, cf = K.kuKamerze(V(za.X, z0.Y, za.Z)) * CFrame.new(0, 0.06, 0) })
				end)
			end
			po(fx, math.max(0, T - k.doskok), function()
				K.kurz(fx, A:cfZiemi().Position, k.kier * -1, 6, 0.9, 9)
			end)
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 0.9), k.punkt, k.ziemia
			local c, zn = K.ukladCiosu(p, k.kier)
			K.blysk(fx, k.D, K.hex(ROZ_J), 0.08)
			-- smagnięcie: sierp przelatuje i gaśnie od ogona
			K.pokaz(fx, SIERP, { czas = 0.34, w = 0.98 * s, rosnie = 0, znika = 0, ruch = function(wiek)
				local u = wiek / 0.34
				return c * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0) * CFrame.new(-0.7, 0.2, 1.3 * zn) * CFrame.Angles(0, 0, rad(64 - 96 * wybicie(u))), 1, nil, function(i)
					local x = if i <= 11 then (i - 0.5) / 11 else (i - 11.5) / 10
					return math.clamp((1 - x) * 3 - u * 4.4 + 2, 0, 1) * math.min(1, wiek / 0.05)
				end
			end })
			if not k.krytyk then
				K.wachlarz(fx, KROPLA_R, { p = p, katy = { 150, 118, 84, 48, 14 }, R0 = 1.8 * s, R1 = 4 * s, czas = 0.4, w = s, blizej = 1.2 })
			end
			-- lepkie nitki strzelają na boki z niskiego pierścienia
			po(fx, if k.krytyk then 0.08 else 0.05, function() -- dopiero gdy zniknie język (mniej brył naraz)
				K.krag(fx, z, NIC, { ile = if k.krytyk then 6 else 8, R = 1.5 * s, czas = 0.62, w = 1.02 * s, pochyl = 58, wys = 0.35, rosnie = 0.12, znika = 0.22, przed = 0.7, ruch = function(wiek, i)
					local d = math.exp(wiek * -6) * math.sin(wiek * 26 + i)
					return 1 + 0.12 * wybicie(wiek / 0.2), 0, CFrame.Angles(0, 0, 0.12 * d), 1 + 0.12 * d
				end })
				K.pokaz(fx, PIERSCIEN, { czas = 0.5, w = 0.95 * s, rosnie = 0.1, znika = 0.2, cf = K.kuKamerze(z) * CFrame.new(0, 0.3, 0) })
			end)
			po(fx, if k.krytyk then 0.34 else 0.12, function()
				K.rozrzut(fx, { KROPLA, GRUDKA, LISTEK, KROPLA, NITKA, GRUDKA, LISTEK }, { p = p, ile = if k.krytyk then 4 else 7, sila = 10, gora = 13, czas = 0.95, podloga = z.Y, w = s })
			end)
			po(fx, 0.42, function()
				K.pokaz(fx, SLAD, { czas = 1.15, w = 1.16 * s, rosnie = 0.22, znika = 0.28, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.06, 0) * CFrame.Angles(0, 1.1 * wybicie(wiek / 0.4), 0), 1
				end })
			end)
		end,
	}

	Efekty.WYGLADY.plastry = K.naGlowieAlboPiersi(PLASTRY, {
		puls = 0.55, w = 0.78, gora = 0.95, tyl = 0.1, kiwa = 0.05, pochyl = 8, szczyt = 1.4, odpryski = { KREW_K }, ile = 3,
		dodatki = function(b, q)
			local krople = { K.bryly(b, KREW_K), K.bryly(b, KREW_K), K.bryly(b, KREW_K) }
			return function(baza, wiek, puls, _, g)
				for i, rys in krople do
					local t = (wiek * (0.55 + 0.5 * puls) + i * 0.34) % 1
					local spada = math.max(0, t - 0.45) / 0.55
					rys(baza * CFrame.new((i - 2) * 0.42 * g, (0.02 - (if i == 2 then 0.12 else 0)) * g - 1.3 * spada * spada * q, 0.34 * g), g * math.min(1, t / 0.3) * (1 - spada ^ 3) * 0.95)
				end
			end
		end,
	}, { w = 0.72, x = 0, zawsze = false })
end

function M.zarejestruj(Efekty, ScenkiWalki)
	local K = ScenkiWalki.narzedzia
	kamuflaz(K, ScenkiWalki.SCENKI, Efekty)
	jezyk(K, ScenkiWalki.SCENKI, Efekty)
end

return M
