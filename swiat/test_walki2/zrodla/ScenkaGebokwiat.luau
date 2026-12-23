--[[
	ScenkaGebokwiat — Usypiający pyłek Gębokwiata według arkusza assets/refs/vfx_umiejetnosci/dzungla_sleep_dust.jpg (D-326).

	Ziarna złotego pyłku zlatują się do paszczy, wokół niej rozchyla się wieniec płatków jak trąbka → dmuchnięcie: stożek pyłku
	i wirujący pąk, za nim ogon ziaren → pąk wzlatuje nad kota i otwiera się tam do góry nogami jak lampa, sypie się z niego
	złoty pyłek, wokół kota kładą się płatki jak łóżko → płatki i ziarna opadają powoli, na ziemi zostaje liliowy kwiat, a śpiący
	kot nosi szlafmycę z płatka (spowolnienie). Przy uniku kwiat otwiera się za kotem i sypie na pustą ziemię.

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla kota (k.s = 1).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	gebokwiat = {
		lodowy_pocisk = { styl = "pocisk", pocisk = "wirujacy_pak", predkosc = 17, grot = 0.9, zamach = 3, wstrzas = 0.3, scenka = "senny_kwiat", stop = 0.05, nazwa = "Usypiający pyłek", wyglady = { spowolnienie = "szlafmyca" }, dzwiekUderzenia = false, dzwiekWypuszczenia = "zarodniki" },
	},
}
local rad = math.rad
local V = Vector3.new

local function pylek(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local KORAL, KORAL_J, KORAL_C = "#E9452E", "#FF7650", "#B52C34"
	local POM, POM_J = "#FF8F2B", "#FFB65A"
	local PYL, PYL_J, PYL_C = "#FFC42E", "#FFE48C", "#F29A1F"
	local LILA, LILA_J, LILA_C = "#B79AF2", "#DCCBFF", "#8E6FD6"
	local ZIEL, ZIEL_J = "#3F8F35", "#63B84A"

	-- ziarna pyłku (świecą, bo żółć bez poświaty robi się w grze oliwkowa)
	local ZIARNO = K.przedmiot("ziarno", { { "kula", 0.5, 0.5, 0.5, 0, 0, 0, PYL, neon = true } })
	local ZIARNO_J = K.przedmiot("ziarno_jasne", { { "kula", 0.36, 0.36, 0.36, 0, 0, 0, PYL_J, neon = true } })
	local ZIARNO_D = K.przedmiot("ziarno_duze", { { "kula", 0.74, 0.74, 0.74, 0, 0, 0, PYL_C, neon = true }, { "kula", 0.42, 0.42, 0.42, -0.1, 0.13, 0.2, PYL_J, neon = true } })

	-- gruby płatek: podstawa w zerze, rośnie w +Y, pomarańczowy czubek
	local function platek(dl: number, szer: number, gr: number, ciemny: boolean?)
		return K.razem({ { { "blok", szer / 2, dl * 0.62, gr, szer / -4, dl * 0.31, 0, if ciemny then KORAL else KORAL_J }, { "blok", szer / 2, dl * 0.62, gr, szer / 4, dl * 0.31, 0, if ciemny then KORAL_C else KORAL } } },
			{ K.zab(dl * 0.4, szer, gr, POM_J, POM), 0, dl * 0.61, 0 })
	end
	local PLATEK_M = K.przedmiot("platek_maly", { { "elipsa", 0.72, 1.1, 0.24, 0, -0.08, 0, KORAL }, { "elipsa", 0.52, 0.56, 0.26, 0.02, 0.32, 0, POM } })

	-- wielki kwiat do góry nogami: siedem płatków jak klosz lampy, złoty środek, zielony kielich
	local klosz = { { { { "kula", 1.75, 1.75, 1.75, 0, -0.5, 0, PYL, neon = true }, { "kula", 1, 1, 0.9, -0.2, -0.5, 0.52, PYL_J, neon = true }, { "elipsa", 1.7, 0.8, 1.7, 0, 0.55, 0, ZIEL }, { "walec", 0.8, 0.42, 0.42, 0, 1.1, 0, ZIEL_J, 0, 0, 90 } } } }
	for i = 1, 7 do
		table.insert(klosz, { K.razem({ { { "blok", 1.4, 1.5, 0.3, 0, 0.75, 0, if i % 2 == 0 then KORAL else KORAL_J } } , 0, 0, 0, 112 }, { K.zab(0.95, 1.4, 0.3, POM_J, POM), 0, -0.56, 1.38, 112 }), math.sin(rad(i * 360 / 7)) * 0.62, 0.32, math.cos(rad(i * 360 / 7)) * 0.62, 0, i * 360 / 7, 0 })
	end
	local KWIAT = K.przedmiot("kwiat_lampa", K.razem(table.unpack(klosz)))

	-- płatek łóżka: leży na zewnątrz (+Z), czubek zawija się w górę
	local LOZE = K.przedmiot("platek_loza", K.razem({ { { "blok", 1.42, 0.34, 1.3, 0, 0.2, 0.6, KORAL }, { "blok", 1.42, 0.3, 0.9, 0, 0.42, 1.5, KORAL_J, -28 } } }, { K.zab(0.95, 1.4, 0.3, POM_J, POM), 0, 0.62, 1.86, 30 }))

	-- zamknięty pąk, czubek w +X, skręcone płatki
	local PAK = K.przedmiot("wirujacy_pak", K.razem({ { { "elipsa", 1.8, 1.24, 1.24, 0, 0, 0, KORAL }, { "elipsa", 1.3, 0.72, 0.72, 0.82, 0, 0, POM },
		{ "elipsa", 1.7, 0.36, 0.7, 0.1, 0.42, 0.24, KORAL_J, 0, 0, -14 }, { "elipsa", 1.7, 0.36, 0.7, 0.1, -0.42, -0.24, KORAL_C, 0, 0, 14 }, { "elipsa", 1.6, 0.7, 0.36, 0.12, 0.2, -0.46, KORAL_C, 0, -14, 0 },
		{ "elipsa", 0.8, 1, 1, -0.86, 0, 0, ZIEL }, { "walec", 0.5, 0.26, 0.26, -1.3, 0, 0, ZIEL_J } } }))

	-- wieniec wokół paszczy: płatki patrzą do przodu i na boki (+Z = do przodu)
	local wieniec = {}
	for i = 1, 8 do
		local a = i * 45
		table.insert(wieniec, { K.razem({ platek(1.7, 1.15, 0.26, i % 2 == 0), 0, 1.05, 0, 34 }), 0, 0, 0, 0, 0, a })
	end
	local WIENIEC = K.przedmiot("trabka_z_platkow", K.razem(table.unpack(wieniec)))

	-- drobiazgi: księżyc i piórko
	local KSIEZYC = K.przedmiot("ksiezyc", K.sznur({ { 0.34, 0.56, 0.16 }, { -0.12, 0.5, 0.32 }, { -0.42, 0.06, 0.42 }, { -0.16, -0.42, 0.32 }, { 0.32, -0.5, 0.16 } }, 0.24, 0.24, 0, { LILA, LILA_J, LILA_J, LILA }, 2.4))
	local PIORKO = K.przedmiot("piorko", { { "elipsa", 0.42, 1.2, 0.14, 0, 0, 0, "#FFFFFF" }, { "elipsa", 0.28, 0.8, 0.16, 0.1, -0.1, 0, LILA_J, 0, 0, -10 }, { "walec", 0.55, 0.08, 0.08, 0, -0.72, 0, LILA_C, 0, 0, 90 } })

	-- ślad: płaski kwiat z siedmiu liliowych płatków
	local slad = { { "walec", 0.2, 1.5, 1.5, 0, 0.02, 0, PYL_C, 0, 0, 90 }, { "walec", 0.26, 0.9, 0.9, 0, 0.02, 0, PYL, 0, 0, 90, neon = true } }
	for i = 1, 7 do
		local a = i * 360 / 7
		table.insert(slad, { "elipsa", 1.95, 0.15, 1.45, math.cos(rad(a)) * 1.65, 0, math.sin(rad(a)) * 1.65, if i % 2 == 0 then LILA else LILA_J, 0, -a, 0 })
	end
	for i, a in { 20, 95, 150, 215, 290, 330 } do
		table.insert(slad, { "kula", 0.3, 0.3, 0.3, math.cos(rad(a)) * (2.95 + 0.2 * (i % 2)), 0.05, math.sin(rad(a)) * (2.95 + 0.2 * (i % 2)), PYL, neon = true })
	end
	local SLAD = K.przedmiot("sladowy_kwiat", slad)

	-- stan: krzywa szlafmyca z jednego długiego płatka, na końcu złota kulka
	local czapka = K.sznur({ { 0, 0.26, 1.7 }, { 0.02, 0.62, 1.5 }, { 0.12, 1, 1.22 }, { 0.36, 1.32, 0.98 }, { 0.74, 1.44, 0.78 }, { 1.1, 1.24, 0.6 }, { 1.3, 0.86, 0.44 } }, 1.5, 0.42, 0, { KORAL, KORAL_J, KORAL, KORAL_C })
	local SZLAFMYCA = K.przedmiot("szlafmyca", K.razem({ czapka }, { { { "elipsa", 1.95, 0.5, 1.85, 0, 0.12, 0, POM_J }, { "kula", 0.66, 0.66, 0.66, 1.42, 0.42, 0, PYL, neon = true }, { "kula", 0.26, 0.26, 0.26, 1.33, 0.55, 0.24, "#FFF3C4", neon = true } } }))
	local BABEL = K.przedmiot("senny_babel", { { "kula", 0.6, 0.6, 0.6, 0, 0, 0, LILA }, { "elipsa", 0.24, 0.18, 0.1, -0.12, 0.15, 0.24, "#FFFFFF", 0, 0, 30 } })

	-- pąk leci, wiruje i wzlatuje nad głowę celu; za nim ziarna i dwa zgubione płatki
	local WZLOT = 2.9
	Efekty.POCISKI.wirujacy_pak = K.pocisk(function(b)
		local pak, ogon = K.bryly(b, PAK), {}
		for i = 1, 8 do
			ogon[i] = K.bryly(b, if i == 3 or i == 6 then PLATEK_M elseif i % 2 == 0 then ZIARNO_J else ZIARNO)
		end
		return function(c, wiek, u)
			local h = WZLOT * gladko((u - 0.3) / 0.6)
			local g = math.min(1, wiek * 12) * (1 - gladko((u - 0.93) / 0.07))
			pak(c * CFrame.new(0, h, 0) * CFrame.Angles(0, 0, 0.7 * math.sin(math.pi * math.clamp((u - 0.25) / 0.6, 0, 1))) * CFrame.Angles(wiek * 19, 0, 0), 1.02 * g)
			for i, rys in ogon do
				local hj = WZLOT * gladko((u - 0.3 - 0.05 * i) / 0.6)
				local a = wiek * 11 - i * 0.9
				rys(c * CFrame.new(-0.7 - 0.5 * i, hj + math.sin(a) * 0.42, math.cos(a) * 0.42) * CFrame.Angles(a, a, 0), (1.2 - 0.08 * i) * g * math.min(1, wiek * 16 - i * 0.5) * (if wiek * 16 > i * 0.5 then 1 else 0))
			end
		end
	end)

	-- kwiat otwiera się nad miejscem `z` i sypie pyłkiem; H = wysokość środka
	local function lampa(fx, z: Vector3, H: number, s: number, stoi: number, ile: number)
		K.pokaz(fx, KWIAT, { czas = stoi, w = s, rosnie = 0, znika = 0.2, ruch = function(wiek)
			local x = sprezyscie(wiek / 0.2)
			-- najpierw zamknięty (wąski i długi), potem rozchyla się na boki
			return K.kuKamerze(z + V(0, H, 0)) * CFrame.Angles(rad(-26), 0, 0.09 * math.sin(wiek * 5)) * CFrame.Angles(0, wiek * 0.9, 0), math.min(1, wiek / 0.05), 2.1 - 1.1 * x
		end })
		ruch(fx, stoi, function(b)
			local l = {}
			for i = 1, ile do
				l[i] = { rys = K.bryly(b, if i % 4 == 0 then ZIARNO_D elseif i % 2 == 0 then ZIARNO_J else ZIARNO), a = i * 2.4, R = 0.35 + 1.1 * ((i * 0.37) % 1), o = i / ile }
			end
			return function(wiek, u)
				local c = K.kuKamerze(z)
				for _, q in l do
					local t = (wiek * 1.5 + q.o) % 1
					local y = (H - 1 * s) * (1 - t ^ 1.5) + 0.25
					q.rys(c * CFrame.new(math.cos(q.a + t) * q.R * (0.7 + 0.7 * t) * s, y, math.sin(q.a + t) * q.R * (0.7 + 0.7 * t) * s), 0.95 * s * math.min(1, t * 7) * math.min(1, (1 - t) * 6) * math.min(1, wiek * 8) * (1 - gladko((u - 0.84) / 0.16)))
				end
			end
		end)
	end

	Scenki.senny_kwiat = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local function pysk(): Vector3
				return K.punktA(A, "Pocisk", 0.68)
			end
			K.zlatuja(fx, { ZIARNO, ZIARNO_J, ZIARNO_D }, function()
				return pysk() + k.kier * 0.5
			end, { ile = 10, R = 3, czas = T, w = 0.95, z = 0.7 })
			-- wieniec płatków rozchyla się wokół paszczy i zostaje do końca dmuchnięcia
			K.pokaz(fx, WIENIEC, { czas = T + 0.34, w = 0.98, rosnie = 0, znika = 0.16, ruch = function(wiek)
				local p = pysk() + k.kier * -0.1
				local dmucha = math.exp(math.max(0, wiek - T) * -9) * (if wiek > T then 1 else 0)
				return CFrame.lookAt(p, p - k.kier) * CFrame.Angles(0, 0, wiek * 2.2), gladko(wiek / (T * 0.8)) * (1 + 0.24 * dmucha)
			end })
		end,
		wypuszczenie = function(fx, k)
			local s, z = math.max(k.s, 0.95), k.ziemia
			-- stożek pyłku
			ruch(fx, 0.5, function(b)
				local l = {}
				for i = 1, 13 do
					l[i] = { rys = K.bryly(b, if i % 4 == 0 then ZIARNO_D elseif i % 2 == 0 then ZIARNO_J else ZIARNO), y = K.r(-1, 1), x = K.r(-1, 1), v = K.r(0.45, 1) }
				end
				local c, zn = K.ukladCiosu(k.od, k.kier)
				return function(_, u)
					local x = wybicie(u)
					for _, q in l do
						local R = 0.6 + 4.6 * x * q.v
						q.rys(c * CFrame.new(R * zn, R * 0.42 * q.y - 0.5 * u * u, R * 0.4 * q.x), (0.7 + 0.8 * q.v) * math.min(1, u * 10) * (1 - gladko((u - 0.5) / 0.5)))
					end
				end
			end)
			local H = K.wzrostCelu(k.D) + 1.7 * s
			if k.unik then
				-- pudło: kwiat otwiera się za plecami kota i usypia puste miejsce
				local za = k.D:cfZiemi().Position + k.kier * 4.4
				po(fx, k.czas * 1.05, function()
					lampa(fx, za, H - 0.9, 0.92 * s, 1, 7)
				end)
				po(fx, k.czas + 0.5, function()
					K.pokaz(fx, SLAD, { czas = 0.9, w = 0.72 * s, rosnie = 0.16, znika = 0.24, cf = K.kuKamerze(za) * CFrame.new(0, 0.07, 0) })
				end)
				return
			end
			po(fx, math.max(0, k.czas - 0.07), function()
				lampa(fx, z, H, 0.96 * s, 1.02, if k.krytyk then 6 else 9)
			end)
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 0.95), k.punkt, k.ziemia
			K.blysk(fx, k.D, K.hex(PYL), 0.1)
			-- łóżko z płatków
			po(fx, if k.krytyk then 0.2 else 0.02, function()
				K.krag(fx, z, LOZE, { ile = 7, R = 1.05 * s, czas = 0.86, w = 0.96 * s, kolejno = 0.1, rosnie = 0.17, znika = 0.24, od = 90, do_ = 450, przed = 0.86, ruch = function(wiek, i)
					return 1, 0, CFrame.Angles(-0.5 * math.exp(wiek * -9) * math.cos(wiek * 24 + i), 0, 0)
				end })
			end)
			-- płatki i ziarna opadają powoli w szerokim kręgu
			po(fx, if k.krytyk then 0.36 else 0.1, function()
				K.krag(fx, z, { PLATEK_M, ZIARNO, PLATEK_M, ZIARNO_D }, { ile = if k.krytyk then 8 else 12, R = 3 * s, czas = 1.15, w = 0.98 * s, doWidza = true, rosnie = 0.12, znika = 0.2, losowo = 0.2, ruch = function(wiek, i, u, kat)
					local h = (4.4 - 0.5 * (i % 3)) * s * (1 - u ^ 1.3)
					return 0.8 + 0.3 * wybicie(u * 1.6) + 0.06 * math.sin(wiek * 6 + i), h, CFrame.Angles(0, 0, 0.7 * math.sin(wiek * 5 + i * 1.7) + kat), 1
				end })
			end)
			po(fx, if k.krytyk then 0.44 else 0.22, function()
				K.rozrzut(fx, { PLATEK_M, ZIARNO, KSIEZYC, ZIARNO_D, PIORKO, KSIEZYC }, { p = p, ile = if k.krytyk then 3 else 6, sila = 9, gora = 12, czas = 1, podloga = z.Y, w = 0.9 * s })
			end)
			-- liliowy kwiat na ziemi, gdy łóżko się złoży
			po(fx, 0.9, function()
				K.pokaz(fx, SLAD, { czas = 1, w = 0.98 * s, rosnie = 0.2, znika = 0.26, ruch = function(wiek)
					return K.kuKamerze(z) * CFrame.new(0, 0.07, 0) * CFrame.Angles(0, 0.7 * wybicie(wiek / 0.4), 0), 1
				end })
			end)
		end,
	}

	Efekty.WYGLADY.szlafmyca = K.naGlowieAlboPiersi(SZLAFMYCA, {
		puls = 0.8, w = 0.8, gora = 0.86, tyl = 0.12, kiwa = 0.07, pochyl = -6, szczyt = 1.9, odpryski = { ZIARNO, ZIARNO_J }, ile = 4,
		dodatki = function(b, q)
			local l = { K.bryly(b, BABEL), K.bryly(b, BABEL) }
			return function(baza, wiek, puls, _, g)
				for i, rys in l do
					local t = (wiek * 0.45 + i * 0.5) % 1
					rys(baza * CFrame.new((-0.7 - 0.25 * math.sin(t * 7 + i)) * q, (0.9 + 1.5 * t) * q, 0.3 * q), g * (0.5 + 0.7 * t) * math.min(1, t * 6) * math.min(1, (1 - t) * 7) * (1 + 0.3 * puls))
				end
			end
		end,
	}, { w = 0.8, x = 0 })
end

function M.zarejestruj(Efekty, ScenkiWalki)
	pylek(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
