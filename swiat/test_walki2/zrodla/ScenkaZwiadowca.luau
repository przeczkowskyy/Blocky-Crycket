--[[
	ScenkaZwiadowca — umiejętności Zwiadowcy według arkuszy assets/refs/vfx_umiejetnosci/gracz_*.jpg (D-326).
	Jedna umiejętność = jedna funkcja niżej (przedmioty z arkusza, scenka, ozdoba stanu).

	  uderzenie_z_gory  Overhead Smash  wiatr wystrzeliwuje kota w górę, kot spada na wroga jak niebieska kometa
	  zatruta_strzala   Poison Arrow    strzała z flakonem trucizny; flakon pęka i z wroga wypływa bańka z czaszką
	  skupienie         Focus           otwiera się złote kocie oko, celownik zatrzaskuje się na kocie; potem jabłko ze strzałką na głowie
	  krok_cienia       Shadow Step     kot wskakuje w cień, za wrogiem wyrasta wielki sztylet i przecina paski pancerza
	  sidla             Snare Trap      pod wrogiem zatrzaskuje się stalowy potrzask, spada sieć z liny, u nogi zostaje żelazna kula
	  taniec_cieni      Shadow Dance    trzy koty-cienie biegną wokół wroga, zamyka się klatka cięć, na końcu wybuchają fioletowe wstęgi
	  ulewa_strzal      Arrow Storm     z zielonego kręgu na niebie spada stado strzał i stoi jak las; potem pomidor-igielnik na głowie

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	zwiadowca = {
		uderzenie_z_gory = { styl = "skok", wysokosc = 4.5, wstrzas = 0.65, scenka = "niebieska_kometa", stop = 0.09 },
		zatruta_strzala = { styl = "pocisk", pocisk = "strzala_flakon", predkosc = 16, stronaKamery = -1, grot = 1.6, wstrzas = 0.35, scenka = "flakon_trucizny", stop = 0.06, wyglady = { trucizna = "termometr" }, bron = {
			proca = { styl = "pocisk", pocisk = "kamyk_flakon", predkosc = 16, stronaKamery = -1, wstrzas = 0.35, scenka = "flakon_trucizny", stop = 0.06, wyglady = { trucizna = "termometr" } },
		} },
		skupienie = { styl = "na_siebie", aura = "zloto", scenka = "zlote_oko", wyglady = { skupienie = "jablko" } },
		krok_cienia = { styl = "skok", wysokosc = 2.5, wstrzas = 0.5, scenka = "sztylet_cienia", stop = 0.08, wyglady = { zdarcie_pancerza = "przeciete_paski" } },
		sidla = { styl = "pocisk", pocisk = "potrzask_na_linie", predkosc = 16, luk = 1.8, grot = 0.6, stronaKamery = -1, wstrzas = 0.5, scenka = "potrzask_i_siec", dzwiekUderzenia = "cios", stop = 0.08, wyglady = { spowolnienie = "kula_u_nogi" } },
		taniec_cieni = { styl = "skok", wysokosc = 4.5, wstrzas = 0.9, scenka = "taniec_kotow", dzwiekUderzenia = "krytyk", stop = 0.12, wyglady = { krwawienie = "karmazynowa_wstazka" } },
		ulewa_strzal = { styl = "pocisk", pocisk = "strzala_ze_wstega", predkosc = 14, luk = 7, grot = 1.09, stronaKamery = -1, wstrzas = 0.85, scenka = "las_strzal", dzwiekUderzenia = "krytyk", stop = 0.1, wyglady = { trucizna = "pomidor", spowolnienie = "przyszpilony" } },
	},
}
local rad = math.rad
local V = Vector3.new

-- zawijas wiatru jak przecinek: kulka w środku zwoju, gruby grzbiet i długi ogon, który zwęża się w szpic
local function zawijas(barwa: string, cien: string, gr: number, n: number)
	local l = { { "kula", 0.42, 0.42, 0.42, 0, 0, 0, cien } }
	local function pkt(u: number): (number, number)
		local a, R = rad(200 - 330 * u), 0.2 + 0.42 * math.min(1, u * 1.7) + 0.95 * math.max(0, u - 0.6) ^ 1.2
		return math.cos(a) * R, math.sin(a) * R
	end
	for i = 1, n do
		local u = (i - 0.5) / n
		local x0, y0 = pkt((i - 1) / n)
		local x1, y1 = pkt(i / n)
		local dl, szer = math.sqrt((x1 - x0) ^ 2 + (y1 - y0) ^ 2), 0.44 * math.sin(math.pi * (0.2 + 0.72 * u)) + 0.04
		table.insert(l, { "elipsa", dl * 1.75, szer, gr, (x0 + x1) / 2, (y0 + y1) / 2, 0, if u < 0.5 then barwa else cien, 0, 0, math.deg(math.atan2(y1 - y0, x1 - x0)) })
	end
	return l
end

------------------------------------------------------------------ OVERHEAD SMASH
local function uderzenieZGory(K, Scenki)
	local NIEB, NIEB_J, NIEB_C = "#1F86F5", "#7CCBFF", "#1658C9"
	local BIEL, FIOLET, FIOLET_J, INDYGO = "#F4FBFF", "#8156E8", "#B79DFF", "#3A2E8C"
	local LISC, LISC_J, KAMIEN = "#4C9A36", "#74C24C", "#5F6377"

	-- kometa: przód (biały) w +X, z tyłu trzy wstęgi: biała, niebieska, fioletowa
	local KOMETA = K.przedmiot("kometa", {
		{ "kula", 3.3, 3.3, 3.3, -0.5, -0.1, -0.1, NIEB_C },
		{ "kula", 3.2, 3.2, 3.2, -0.1, 0.05, 0.05, NIEB, neon = true },
		{ "kula", 3, 3, 3, 0.42, 0.06, 0.12, NIEB_J, neon = true },
		{ "kula", 2.6, 2.6, 2.6, 0.95, 0.08, 0.2, BIEL, neon = true },
		{ "blok", 5.6, 0.66, 0.7, -3.6, 0.42, 0.35, BIEL, neon = true },
		{ "blok", 4.8, 1.1, 0.9, -3.1, -0.3, 0.1, NIEB, neon = true },
		{ "blok", 3.9, 0.62, 0.8, -2.8, -1.1, 0, FIOLET, neon = true },
		{ "blok", 3.7, 0.6, 0.8, -2.6, 1.12, 0, FIOLET_J },
		{ "blok", 4.6, 0.7, 0.6, -3, 0.95, -0.4, NIEB_C },
	})
	local DYSK = K.przedmiot("dysk_wiatru", { { "elipsa", 3.6, 0.72, 3.6, 0, 0, 0, NIEB_J }, { "elipsa", 2.7, 0.76, 2.7, -0.2, 0.05, 0.1, BIEL } })
	local ZAWIJAS = K.przedmiot("zawijas", zawijas(NIEB_J, "#A9DDFF", 0.34, 8))
	local KLOC = K.przedmiot("kloc_sladu", { { "blok", 1.05, 1.05, 1.05, 0, 0, 0, NIEB, 0, 20, 8 }, { "blok", 0.86, 1.2, 0.86, 0, 0, 0, NIEB_J, 0, 62, 10 } })
	local KLOC_M = K.przedmiot("kloc_maly", { { "blok", 1, 1, 1, 0, 0, 0, NIEB, 0, 30, 12 } })

	-- płatek korony: gruby niebieski klin z białą krawędzią (podstawa w y = 0)
	local PLATEK = K.przedmiot("platek", K.razem({ { { "blok", 2.1, 1.9, 0.7, 0, 0.75, 0, NIEB }, { "blok", 2.2, 0.5, 0.76, 0, 1.85, 0, BIEL, 0, 0, 6 }, { "blok", 1.7, 1.1, 0.76, 0, 0.15, 0.05, INDYGO } } }))
	local PLATEK_M = K.przedmiot("platek_maly", { { "blok", 1.25, 1.05, 0.6, 0, 0.35, 0, NIEB_J }, { "blok", 1.32, 0.3, 0.66, 0, 0.95, 0, BIEL, 0, 0, -8 } })

	-- drobiazgi
	local KLIN = K.przedmiot("klin", K.razem({ K.zab(1.3, 0.9, 0.55, NIEB, NIEB_C) }, { { { "blok", 0.94, 0.26, 0.6, 0, 0.02, 0, BIEL } } }))
	local ZAWIJAS_M = K.przedmiot("zawijas_maly", K.razem({ zawijas("#A9DDFF", NIEB_J, 0.3, 6), 0, 0, 0, 0, 0, 0, 0.85 }))
	local LISTEK = K.przedmiot("listek", { { "elipsa", 0.5, 1.05, 0.14, 0, 0, 0, LISC_J, 0, 0, 12 }, { "elipsa", 0.14, 0.95, 0.18, 0, 0, 0, LISC, 0, 0, 12 } })
	local KAMYK = K.przedmiot("kamyk", { { "blok", 0.52, 0.42, 0.48, 0, 0, 0, KAMIEN, 10, 25, 20 } })

	-- parasolka wywinięta wiatrem na drugą stronę: czasza jak kielich, trzonek z rączką w dół
	local czasza = {}
	for i = 0, 4 do
		local a = i * 72 + 18
		table.insert(czasza, { K.zab(1.75, 1.75, 0.16, if i % 2 == 0 then NIEB else NIEB_J, if i % 2 == 0 then NIEB_C else NIEB), 0, 0, 0, 0, a, 0 })
	end
	local parasol = {}
	for _, q in czasza do
		-- płatek: czubkiem w dół, odchylony na zewnątrz
		local obrot = K.razem({ q[1], 0, 0, 0, 0, 0, 180 }, { { { "kula", 0.26, 0.26, 0.26, 0.86, 0, 0, INDYGO } } })
		local wgore = K.razem({ obrot, 0, 1.75, 0 })
		table.insert(parasol, { K.razem({ wgore, 0, 0, 0, 48, 0, 0 }), 0, 0.2, 0, 0, q[6], 0 })
	end
	table.insert(parasol, { { { "blok", 0.16, 2.6, 0.16, 0, -1, 0, "#B9CBE6" } } })
	table.insert(parasol, { K.luk({ R = 0.3, szer = 0.2, gr = 0.2, n = 4, od = 180, do_ = 360, barwy = { NIEB_C } }), -0.3, -2.3, 0 })
	local PARASOL = K.przedmiot("parasolka", K.razem(table.unpack(parasol)))

	-- wgłębienie (płasko): jasne odchylone płyty dookoła, fioletowe dno, zakrzywione zadrapania
	local wgl = { { "elipsa", 4.4, 0.16, 4.4, 0, -0.02, 0, FIOLET }, { "elipsa", 3, 0.2, 3, 0.2, 0, 0.1, "#6A4CC4" } }
	for i = 0, 8 do
		local a = rad(i * 40)
		table.insert(wgl, { "blok", 1.62, 0.3, 0.9, math.cos(a) * 2.25, 0.04, math.sin(a) * 2.25, ({ NIEB_J, "#9FB6F5", "#A9DDFF" })[i % 3 + 1], 0, 90 - i * 40, 0 })
	end
	-- (płasko: x w prawo, y w głąb; trzy zadrapania wybiegają za brzeg z jednej strony, dwa z drugiej)
	local rysy = {}
	for i, q in { { 1, 1.5, 40 }, { 1.9, 0.75, 34 }, { 2.4, -0.1, 28 }, { -1.5, -0.5, 36 }, { -1, -1.4, 42 } } do
		table.insert(rysy, { { { "elipsa", 4 - 0.2 * i, 0.74, 0.3, 0, 0, 0, "#CFEFFF" }, { "elipsa", 3.6 - 0.2 * i, 0.42, 0.4, 0, 0, 0, INDYGO } }, q[1], q[2], 0, 0, 0, q[3] })
	end
	local WGLEBIENIE = K.przedmiot("wglebienie", K.razem({ wgl }, { K.razem(table.unpack(rysy)), 0, 0.08, 0, -90 }))

	-- kometa wbija się w ziemię: korona klinów, odłamki, parasolka i wgłębienie
	local function uderzenie(fx, k, z: Vector3, R: number)
		-- Karol 24.12.2026 (zadanie: za duże efekty): korona, odłamki i ślad rosną z wrogiem wolniej
		local s = math.clamp(k.s, 1, 1.35)
		local widz = K.przodKamery(z)
		K.krag(fx, z, { PLATEK, PLATEK_M }, { ile = 7, R = R, czas = 0.6, w = 0.78 * s, pochyl = 38, kolejno = 0.05, rosnie = 0.12, znika = 0.26, losowo = 0.08, przed = 0.6, od = 18, do_ = 378, ruch = function(wiek)
			return 0.8 + 0.3 * K.wybicie(wiek / 0.3), 0
		end })
		K.po(fx, 0.05, function()
			K.rozrzut(fx, { KLIN, LISTEK, KAMYK, ZAWIJAS_M, LISTEK, KLIN }, { p = z + V(0, 1.2 * s, 0), ile = if k.krytyk then 1 else 6, sila = 12, gora = 15, czas = 1, podloga = z.Y, w = 0.85 * s })
		end)
		K.po(fx, 0.2, function()
			K.pokaz(fx, WGLEBIENIE, { czas = 1.2, w = 0.86 * s, cf = K.kuKamerze(z + widz * 0.5 * s) * CFrame.new(0, 0.08, 0), rosnie = 0.14, znika = 0.3 })
		end)
		-- parasolka wyskakuje z korony i kołysząc się opada na spadochronie z samej siebie
		K.po(fx, 0.12, function()
			local c, zn = K.ukladCiosu(z, k.kier)
			local wp = 0.74 * math.min(s, 1.2)
			K.pokaz(fx, PARASOL, { czas = 1.3, w = wp, rosnie = 0.12, znika = 0.22, ruch = function(wiek)
				local w = K.wybicie(wiek / 0.34)
				local h = 1.4 + 3.3 * w - 2.1 * math.max(0, wiek - 0.34)
				return c * CFrame.new((-1.2 - 2.2 * w) * zn * s, math.max(2.7 * wp, h), 1.6 + 0.8 * w) * CFrame.Angles(0, 0, rad(18) * math.sin(wiek * 5.5) + rad(14 * zn)) * CFrame.Angles(0, wiek * 2.4, 0)
			end })
		end)
	end

	Scenki.niebieska_kometa = {
		start = function(fx, k)
			local A, s = k.A, 1
			local z0, h = A:cfZiemi().Position, A.wpis.wysokosc
			local WYBICIE = math.max(0.1, k.czas - k.doskok)
			-- wiatr zbiera się pod łapami: trzy dyski ściskają się jak sprężyna, po bokach dwa zawijasy
			K.ruch(fx, WYBICIE + 0.16, function(b)
				local dyski, zaw = { K.bryly(b, DYSK), K.bryly(b, DYSK), K.bryly(b, DYSK) }, { K.bryly(b, ZAWIJAS), K.bryly(b, ZAWIJAS) }
				local c = K.kuKamerze(z0)
				return function(wiek)
					local scisk = K.gladko(wiek / WYBICIE)
					local pusc = K.wybicie((wiek - WYBICIE) / 0.16)
					local g = K.sprezyscie(wiek / 0.12) * (1 - K.gladko((wiek - WYBICIE - 0.04) / 0.12))
					for i, rys in dyski do
						rys(c * CFrame.new(0, (0.2 + (i - 1) * (0.62 - 0.36 * scisk + 1.1 * pusc)) * s, -0.2), g * (1.06 - 0.14 * i + 0.22 * scisk), 1 - 0.35 * scisk + 0.5 * pusc)
					end
					for i, rys in zaw do
						local zn = if i == 1 then 1 else -1
						rys(c * CFrame.new(zn * (3 - 0.9 * scisk), 0.9 + 0.5 * i, 0.4) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0) * CFrame.Angles(0, 0, wiek * 9), g * 0.95)
					end
				end
			end)
			K.po(fx, WYBICIE, function()
				K.kurz(fx, z0, k.kier * -1, 5, 1, 9)
				-- podwójna zjeżdżalnia wiatru skręca się wokół miejsca wybicia
				for i = 1, 2 do
					K.wstega(fx, { czas = 0.5, n = 11, gr = 0.34, barwy = { K.hex(NIEB_J), K.hex(BIEL), K.hex(if i == 1 then NIEB_J else FIOLET_J) },
						tor = function(x, wiek)
							local a = x * 6.6 + i * math.pi + wiek * 5
							local R = 1.75 + 0.55 * x
							local c = K.kuKamerze(z0) * CFrame.new(math.cos(a) * R, 0.3 + (4.9 * x) * K.wybicie(wiek / 0.2), math.sin(a) * R * -0.8)
							return c.Position
						end,
						szer = function(x, wiek)
							return 0.95 * math.sin(math.pi * math.clamp(x, 0.02, 0.98)) ^ 0.7 * math.min(1, wiek * 12) * (1 - K.gladko((wiek - 0.3 - 0.1 * x) / 0.16))
						end })
				end
				-- ślad skoku: coraz większe klocki zostają na drodze kota
				local ILE = 9
				K.ruch(fx, k.doskok + 0.12, function(b)
					local l = {}
					for i = 1, ILE do
						l[i] = { rys = K.bryly(b, if i < 5 then KLOC_M else KLOC), o = i * 0.7 }
					end
					return function(wiek)
						local u = wiek / k.doskok
						for i, q in l do
							if not q.p and u >= (i - 0.4) / (ILE + 1.5) then
								q.p, q.t = A:cfZiemi().Position + V(0, h * 0.3, 0), wiek
							end
							if q.p then
								local t = wiek - q.t
								q.rys(K.kuKamerze(q.p) * CFrame.new(0, 0, -0.9) * CFrame.Angles(0, t * 3, q.o), (0.34 + 0.085 * i) * K.sprezyscie(t / 0.12) * (1 - K.gladko((t - 0.3) / 0.2)))
							else
								q.rys(CFrame.new(z0), 0)
							end
						end
					end
				end)
			end)
			-- spadanie: kot leci na wielkiej komecie, ogon ciągnie się za nim w górę
			local LOT = math.min(0.36, k.doskok * 0.5)
			K.po(fx, k.czas - LOT, function()
				local poprz, kat = A:cfZiemi().Position, nil
				K.pokaz(fx, KOMETA, { czas = LOT + 0.07, rosnie = 0.12, znika = 0.06, ruch = function(wiek)
					local p = A:cfZiemi().Position
					local c = K.kuKamerze(p)
					local v = p - poprz
					if v.Magnitude > 0.02 then
						local cel = math.atan2(v.Y, math.clamp(v:Dot(c.RightVector), -9, 9))
						kat = if kat then kat + (cel - kat) * 0.35 else cel
						poprz = p
					end
					local u = wiek / LOT
					-- Karol 24.12.2026 (zadanie: za duże efekty): kometa mniejsza i ZA kotem — kota ma być widać cały czas
					local x = c * CFrame.new(0, 1.15, -1.3) * CFrame.Angles(0, 0, kat or -1.2)
					return x * CFrame.new(0.3, 0, 0), (0.58 + 0.2 * math.min(u, 1)) * (1 + 0.03 * math.sin(wiek * 50))
				end })
			end)
			if k.unik then
				-- pudło: kometa wbija się w ziemię tam, gdzie przed chwilą stał wróg
				K.po(fx, k.czas, function()
					uderzenie(fx, k, A:cfZiemi().Position + k.kier * 1.4, 2.4)
				end)
			end
		end,
		trafienie = function(fx, k)
			local z = k.ziemia - k.kier * 0.7 * k.s
			K.blysk(fx, k.D, K.hex(NIEB_J), 0.08)
			uderzenie(fx, k, z, K.promienPostaci(k.D) * 0.8 + 1.5 * math.max(k.s, 1))
			if not k.krytyk then
				K.wachlarz(fx, { KLIN, KLIN, ZAWIJAS_M }, { p = k.punkt, ile = 5, R0 = 1.4 * k.s, R1 = 4 * k.s, czas = 0.4, w = 0.85 * k.s, blizej = 1.2, od = 12, do_ = 372, losowo = 0.1 })
			end
		end,
	}
end

------------------------------------------------------------------ POISON ARROW
local function zatrutaStrzala(K, Scenki, Efekty)
	local JAD, JAD_J, JAD_C = "#86D92A", "#C6F457", "#4C9E1F"
	local SZKLO, SZKLO_J = "#1D5A41", "#4FA27B"
	local DREWNO, DREWNO_J, KOREK = "#A55A2A", "#CC8242", "#B0683A"
	local PIORO, PIORO_J, DYMEK, DYMEK_C = "#7C35CC", "#A768E8", "#C39BF0", "#9C6BD6"

	-- flakon: ciemne szkło, w środku świecąca trucizna, szyjka i korek
	local FLAKON = {
		{ "kula", 1.42, 1.42, 1.42, 0, 0, 0, SZKLO, prz = 0.62 },
		{ "elipsa", 1.36, 0.96, 1.36, 0, -0.2, 0, JAD, neon = true },
		{ "elipsa", 1.12, 0.22, 1.12, 0, 0.22, 0, JAD_J, neon = true },
		{ "walec", 0.44, 0.52, 0.52, 0, 0.78, 0, SZKLO, 0, 0, 90 },
		{ "walec", 0.16, 0.68, 0.68, 0, 0.98, 0, SZKLO_J, 0, 0, 90 },
		{ "walec", 0.4, 0.42, 0.42, 0, 1.2, 0, KOREK, 0, 0, 90 },
		{ "elipsa", 0.26, 0.4, 0.12, -0.34, 0.3, 0.55, "#E9FFF2" },
	}
	-- strzała czubkiem w prawo; lotki z obu stron i na sztorc, żeby było je widać z każdej kamery
	local LOTKI = {
		{ "blok", 1.1, 0.6, 0.16, -1.5, 0.42, 0, PIORO, 0, 0, -24 }, { "blok", 1.1, 0.6, 0.16, -1.5, -0.42, 0, PIORO, 0, 0, 24 },
		{ "blok", 0.46, 0.5, 0.2, -1.92, 0.58, 0, PIORO_J, 0, 0, -24 }, { "blok", 0.46, 0.5, 0.2, -1.92, -0.58, 0, PIORO_J, 0, 0, 24 },
		{ "blok", 1.05, 0.16, 1.2, -1.5, 0, 0, PIORO_J },
	}
	local GROT = { K.zab(0.85, 1.15, 0.5, DREWNO_J, DREWNO), 0.2, 0, 0, 0, 0, -90 }
	local STRZALA = K.przedmiot("strzala_flakon", K.razem({ { { "walec", 2.7, 0.36, 0.36, -0.75, 0, 0, DREWNO_J }, { "walec", 2.6, 0.3, 0.42, -0.75, -0.05, 0, DREWNO } } }, { LOTKI }, GROT, { FLAKON, 1.35, 0.06, 0, 0, 0, -14, 0.92 }))
	local SAM_FLAKON = K.przedmiot("flakon", FLAKON)

	-- krople i bąble
	local KROPLA = K.przedmiot("kropla", K.razem({ { { "kula", 0.5, 0.5, 0.5, 0, -0.1, 0, JAD, neon = true } } }, { K.zab(0.55, 0.44, 0.4, JAD_J, JAD, true), 0, 0.02, 0 }))
	local KROPLA_D = K.przedmiot("kropla_duza", K.razem({ { { "elipsa", 0.74, 0.9, 0.74, 0, -0.1, 0, JAD, neon = true }, { "elipsa", 0.4, 0.95, 0.4, 0, 0.42, 0, JAD_J, neon = true }, { "elipsa", 0.2, 0.34, 0.12, -0.16, 0.05, 0.34, "#F2FFD0", neon = true } } }))
	local STRUGA = K.przedmiot("struga_lotu", { { "elipsa", 0.72, 0.3, 0.3, 0, 0, 0, JAD, neon = true } })
	local BABEL = K.przedmiot("babel", { { "kula", 0.56, 0.56, 0.56, 0, 0, 0, JAD, neon = true }, { "kula", 0.2, 0.2, 0.2, -0.12, 0.13, 0.2, "#F2FFD0", neon = true } })

	-- szkło, korek, pióro
	local ODLAMEK = K.przedmiot("odlamek_szkla", K.razem({ K.zab(1, 0.8, 0.2, SZKLO_J, SZKLO) }, { { { "blok", 0.62, 0.42, 0.2, 0.06, -0.12, 0, SZKLO_J, 0, 0, 18 } } }))
	local ODLAMEK_M = K.przedmiot("odlamek_maly", K.zab(0.9, 0.5, 0.2, "#7CC79E", SZKLO_J))
	local KORECZEK = K.przedmiot("koreczek", { { "walec", 0.56, 0.48, 0.48, 0, 0, 0, KOREK, 0, 0, 90 } })
	local PIORKO = K.przedmiot("piorko", { { "elipsa", 1.25, 0.46, 0.12, 0, 0, 0, PIORO, 0, 0, 24 }, { "elipsa", 1.3, 0.12, 0.16, -0.06, -0.03, 0, PIORO_J, 0, 0, 24 } })
	local OBLOK = K.przedmiot("fioletowy_oblok", { { "kula", 0.9, 0.9, 0.9, 0, 0, 0, DYMEK }, { "kula", 0.66, 0.66, 0.66, 0.42, 0.12, -0.05, DYMEK_C }, { "kula", 0.6, 0.6, 0.6, -0.36, -0.14, 0.05, DYMEK_C } })

	-- pierścień trucizny: nierówny wieniec elips z trzema strugami w prawo
	local wieniec = {}
	for i = 0, 10 do
		local a = i * 360 / 11
		table.insert(wieniec, { "elipsa", 0.62 + 0.12 * (i % 3), 1.05, 0.62, math.cos(rad(a)) * 1.5, math.sin(rad(a)) * 1.5, 0, if i % 3 == 1 then JAD_J else JAD, 0, 0, a, neon = true })
	end
	local PIERSCIEN = K.przedmiot("pierscien_trucizny", wieniec)

	-- wielka bańka z czaszką: przezroczysta, żeby wróg był widoczny
	local CZACHA, DZIURA = "#F2FFCB", "#1F4A1C"
	local BANKA = K.przedmiot("banka_z_czaszka", {
		{ "kula", 3.1, 3.1, 3.1, 0, 0, 0, JAD, prz = 0.42 },
		{ "elipsa", 1.72, 1.5, 0.7, 0, 0.2, 1.4, CZACHA, neon = true },
		{ "blok", 0.98, 0.6, 0.6, 0, -0.6, 1.35, CZACHA, neon = true },
		{ "elipsa", 0.5, 0.58, 0.24, -0.4, 0.14, 1.74, DZIURA }, { "elipsa", 0.5, 0.58, 0.24, 0.4, 0.14, 1.74, DZIURA },
		{ "elipsa", 0.22, 0.26, 0.2, 0, -0.26, 1.72, DZIURA },
		{ "blok", 0.11, 0.36, 0.2, -0.17, -0.74, 1.6, DZIURA }, { "blok", 0.11, 0.36, 0.2, 0.17, -0.74, 1.6, DZIURA },
		{ "elipsa", 0.46, 0.86, 0.3, -1.05, 0.82, 0.85, "#F6FFDC", 0, 0, -38, neon = true },
	})

	-- kałuża (płasko) z bąblami i złamaną strzałą
	local kaluza = { { "elipsa", 5, 0.26, 3.4, 0, 0, 0, JAD_C }, { "elipsa", 4.6, 0.32, 3.1, 0, 0.03, 0, JAD, neon = true }, { "elipsa", 1.7, 0.28, 1.3, 2.3, 0, 0.9, JAD, neon = true }, { "elipsa", 1.5, 0.28, 1.2, -2.2, 0, -0.7, JAD, neon = true } }
	for _, q in { { -0.9, 0.7, 1.15 }, { 1, -0.4, 1.3 }, { 1.4, 1, 0.7 }, { -1.8, -0.2, 0.62 }, { 0.2, 1.15, 0.55 } } do
		table.insert(kaluza, { "elipsa", q[3], q[3] * 0.8, q[3], q[1], 0.12, q[2], JAD_J, neon = true })
	end
	local ZLAMANA = K.razem({ { { "walec", 1.7, 0.34, 0.34, -0.3, 0, 0, DREWNO_J } } }, { LOTKI, 0.55, 0, 0 }, { K.zab(0.5, 0.3, 0.3, DREWNO_J, DREWNO), 0.5, 0, 0, 0, 0, -90 })
	local KALUZA = K.przedmiot("kaluza", K.razem({ kaluza }, { ZLAMANA, -0.7, 0.85, -0.2, 0, 24, -48, 0.95 }))

	-- termometr (stan: trucizna): płyn w rurce i dwa bąble rysują się osobno
	local OBUDOWA, OBUDOWA_J = "#A79BD6", "#DCD6F6"
	local TERMOMETR = K.przedmiot("termometr", {
		{ "kula", 1.5, 1.5, 1.5, 0, -1.05, -0.1, OBUDOWA }, { "walec", 2.5, 0.92, 0.92, 0, 0.35, -0.1, OBUDOWA, 0, 0, 90 }, { "kula", 0.92, 0.92, 0.92, 0, 1.6, -0.1, OBUDOWA },
		{ "kula", 1.34, 1.34, 1.34, 0, -1.05, 0.08, OBUDOWA_J }, { "walec", 2.5, 0.74, 0.74, 0, 0.35, 0.1, OBUDOWA_J, 0, 0, 90 }, { "kula", 0.74, 0.74, 0.74, 0, 1.6, 0.1, OBUDOWA_J },
		{ "kula", 0.98, 0.98, 0.98, 0, -1.05, 0.42, JAD, neon = true },
		{ "blok", 0.3, 0.09, 0.2, 0.2, 0.5, 0.42, OBUDOWA }, { "blok", 0.3, 0.09, 0.2, 0.2, 1, 0.42, OBUDOWA },
	})
	local PLYN = K.przedmiot("plyn", { { "blok", 0.32, 2.2, 0.32, 0, 1.1, 0, JAD, neon = true } })

	Efekty.POCISKI.strzala_flakon = K.pocisk(function(b)
		local strzala, krople = K.bryly(b, STRZALA), {}
		for i = 1, 10 do
			krople[i] = K.bryly(b, STRUGA)
		end
		return function(c, wiek)
			strzala(c * CFrame.new(-0.2, 0, 0) * CFrame.Angles(math.sin(wiek * 30) * 0.1, 0, 0), 0.88 * math.min(1, wiek * 14))
			for i, rys in krople do
				local j = math.ceil(i / 2)
				local a = wiek * 17 - j * 1.05 + (i % 2) * math.pi
				rys(c * CFrame.new(0.55 - 0.62 * j, 0, 0) * CFrame.Angles(a, 0, 0) * CFrame.new(0, 0.62 + 0.05 * j, 0) * CFrame.Angles(0, -0.7, 0), (1.25 - 0.13 * j) * math.min(1, wiek * 9))
			end
		end
	end)
	-- proca: leci sam koziołkujący flakon
	Efekty.POCISKI.kamyk_flakon = K.pocisk(function(b)
		local flakon, krople = K.bryly(b, SAM_FLAKON), {}
		for i = 1, 8 do
			krople[i] = K.bryly(b, STRUGA)
		end
		return function(c, wiek)
			flakon(c * CFrame.Angles(0, 0, wiek * -15), 0.95 * math.min(1, wiek * 14))
			for i, rys in krople do
				local j = math.ceil(i / 2)
				local a = wiek * 17 - j * 1.05 + (i % 2) * math.pi
				rys(c * CFrame.new(0.1 - 0.62 * j, 0, 0) * CFrame.Angles(a, 0, 0) * CFrame.new(0, 0.6 + 0.05 * j, 0) * CFrame.Angles(0, -0.7, 0), (1.25 - 0.14 * j) * math.min(1, wiek * 9))
			end
		end
	end)

	Scenki.flakon_trucizny = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local function grot()
				return K.punktA(A, "Pocisk", 0.6) + k.kier * 0.5
			end
			-- krople zlatują się do grotu, a flakon na nim puchnie i bulgocze
			K.zlatuja(fx, { KROPLA, BABEL }, grot, { ile = 8, R = 2.6, czas = T - 0.06, w = 0.9, z = 0.7 })
			K.pokaz(fx, SAM_FLAKON, { czas = T, rosnie = 0, znika = 0, ruch = function(wiek, u)
				local g = K.gladko(u / 0.6)
				return K.kuKamerze(grot()) * CFrame.new(0, 0, 0.35) * CFrame.Angles(0, 0, 0.22 * math.sin(wiek * 17) * g), 0.95 * g * (1 + 0.07 * math.sin(wiek * 34)), 1 + 0.1 * math.sin(wiek * 27)
			end })
		end,
		wypuszczenie = function(fx, k)
			-- pierścień trucizny otwiera się za strzałą i pryska do przodu
			local c, zn = K.ukladCiosu(k.od, k.kier)
			K.pokaz(fx, PIERSCIEN, { czas = 0.36, rosnie = 0, znika = 0.14, ruch = function(wiek)
				local x = K.wybicie(wiek / 0.26)
				return c * CFrame.new((0.4 + 0.9 * x) * zn, 0, 0) * CFrame.Angles(0, rad(-58 * zn), 0), 0.35 + 0.72 * x
			end })
			K.wachlarz(fx, KROPLA_D, { p = k.od + k.kier * 0.8, katy = if zn > 0 then { 52, 28, 8, -14, -36, -58 } else { 128, 152, 172, 194, 216, 238 }, R0 = 0.8, R1 = 3.3, czas = 0.36, w = 0.8, blizej = 0.4 })
			if k.unik then
				-- pudło: flakon rozbija się daleko za wrogiem
				K.po(fx, k.czas * 1.02, function()
					local p = k.punkt + k.kier * 5.2 + V(0, 0.9, 0)
					K.wachlarz(fx, { KROPLA, ODLAMEK_M }, { p = p, ile = 8, R0 = 0.4, R1 = 2.6, czas = 0.4, w = 0.9, blizej = 0 })
					K.pokaz(fx, OBLOK, { czas = 0.5, w = 1.5, cf = K.kuKamerze(p), rosnie = 0.1, znika = 0.3 })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = k.s, k.punkt, k.ziemia
			K.blysk(fx, k.D, K.hex(JAD), 0.07)
			-- szkło i krople lecą w wieńcu, między nimi fioletowe obłoczki; środek zostaje pusty
			local c = K.kuKamerze(p) * CFrame.new(0, 0, 1.4)
			K.pokaz(fx, PIERSCIEN, { czas = 0.34, rosnie = 0, znika = 0.16, ruch = function(wiek)
				return c * CFrame.Angles(0, 0, wiek * 2), (0.5 + 0.85 * K.wybicie(wiek / 0.24)) * s
			end })
			K.wachlarz(fx, { ODLAMEK, KROPLA_D, ODLAMEK_M, KROPLA_D }, { p = p, ile = if k.krytyk then 6 else 10, R0 = 1.3 * s, R1 = 4.1 * s, czas = 0.5, w = 1.05 * s, blizej = 1.9, od = 8, do_ = 368, losowo = 0.12 })
			if not k.krytyk then
				K.po(fx, 0.06, function()
					K.wachlarz(fx, OBLOK, { p = p, katy = { 42, 138, 222, 318 }, R0 = 1.4 * s, R1 = 3.4 * s, czas = 0.62, w = 1.05 * s, blizej = 1.2, obrot = 40 })
				end)
			end
			K.po(fx, 0.14, function()
				K.rozrzut(fx, { ODLAMEK, KORECZEK, KROPLA, BABEL, PIORKO, ODLAMEK_M, KROPLA, BABEL }, { p = p, ile = if k.krytyk then 4 else 8, sila = 10, gora = 13, czas = 0.95, podloga = z.Y, w = s })
			end)
			-- z trucizny wypływa wielka bańka z czaszką, kołysze się i pęka w krople
			local START, STOI = 0.12, 0.72
			-- (niżej niż trafienie: nad nim stoją liczba obrażeń i paski życia)
			local WYS = 0.9 * s
			local gora = K.kuKamerze(V(p.X, math.max(p.Y - 1.5 * s, z.Y + 1.7 * s), p.Z)) * CFrame.new(0, 0, math.min(k.D.wpis.szerokosc, 4) * 0.4 + 1.2)
			K.po(fx, START, function()
				K.pokaz(fx, BANKA, { czas = STOI, w = s * 0.86, rosnie = 0.2, znika = 0.05, ruch = function(wiek)
					return gora * CFrame.new(0.16 * math.sin(wiek * 8), WYS * K.gladko(wiek / STOI), 0) * CFrame.Angles(0, 0, 0.14 * math.sin(wiek * 9)), 1 + 0.05 * math.sin(wiek * 22), 1 + 0.07 * math.sin(wiek * 19)
				end })
			end)
			K.po(fx, START + STOI, function()
				K.wachlarz(fx, { KROPLA, BABEL }, { p = (gora * CFrame.new(0, WYS, 0)).Position, ile = 8, R0 = 1 * s, R1 = 2.7 * s, czas = 0.34, w = 0.9 * s, blizej = 0.4 })
			end)
			K.po(fx, 0.24, function()
				K.pokaz(fx, KALUZA, { czas = 1.25, w = 0.86 * s, cf = K.kuKamerze(z + K.przodKamery(z) * 0.6 * s) * CFrame.new(0, 0.09, 0), rosnie = 0.16, znika = 0.3 })
			end)
		end,
	}

	Efekty.WYGLADY.termometr = K.naGlowieAlboPiersi(TERMOMETR, {
		puls = 0.6, w = 0.8, gora = 0.9, y = 1.5, pochyl = -24, kiwa = 0.09, szczyt = 3, odpryski = { KROPLA, BABEL }, ile = 5,
		dodatki = function(b)
			local plyn, bable = K.bryly(b, PLYN), { K.bryly(b, BABEL), K.bryly(b, BABEL) }
			return function(baza, wiek, puls, _, g)
				plyn(baza * CFrame.new(0, -0.9 * g, 0.42 * g), g, math.clamp(0.82 + 0.1 * math.sin(wiek * 3) + 0.24 * puls, 0.3, 1.08))
				for i, rys in bable do
					local u = (wiek * 0.55 + i * 0.5) % 1
					rys(baza * CFrame.new((0.2 * math.sin(wiek * 5 + i * 2) + 0.24 * (i - 1.5)) * g, (2 + 0.95 * u) * g, 0.1), g * (0.5 + 0.35 * i) * math.sin(math.pi * u))
				end
			end
		end,
	}, { w = 0.62 })
end

------------------------------------------------------------------ FOCUS
local function skupienie(K, Scenki, Efekty)
	-- (czyste żółte złoto robi się na arenie oliwkowe, dlatego bursztyn)
	local ZLOTO, ZLOTO_J, ZLOTO_C = "#FF9A24", "#FFB540", "#D06C16"
	local BIEL, CZERWIEN, CZERWIEN_C, ZRENICA_K = "#FFF3C8", "#EF2F3A", "#A8182E", "#2B1C3E"

	-- celownik: gruby pierścień (góra jasna, dół ciemny) i cztery sztabki do środka
	local pierscien = {}
	for i = 0, 15 do
		local a = (i + 0.5) * 22.5
		pierscien[i + 1] = { "blok", 0.62, 1.36, 0.5, math.cos(rad(a)) * 3, math.sin(rad(a)) * 3, 0, if a < 160 and a > 20 then ZLOTO_J elseif a > 200 and a < 340 then ZLOTO_C else ZLOTO, 0, 0, a }
	end
	local sztabki = {}
	for i = 0, 3 do
		table.insert(sztabki, { { { "blok", 1.7, 0.5, 0.72, 2.75, 0, 0, if i == 1 then ZLOTO_J elseif i == 3 then ZLOTO_C else ZLOTO }, { "blok", 1.5, 0.2, 0.8, 2.72, 0, 0, BIEL, neon = true } }, 0, 0, 0, 0, 0, i * 90 })
	end
	local CELOWNIK = K.przedmiot("celownik", K.razem({ pierscien }, table.unpack(sztabki)))
	local DIAMENT = K.przedmiot("czerwony_diament", K.romb(1.15, 0.72, 0.4, CZERWIEN, CZERWIEN_C, 0.5))

	-- złote kocie oko: migdałowa oprawa, bursztynowa tęczówka; źrenica rysuje się osobno
	local oprawa = {}
	for i = 0, 11 do
		local a = (i + 0.5) * 30
		oprawa[i + 1] = { "blok", 0.46, 1.02, 0.55, math.cos(rad(a)) * 1.72, math.sin(rad(a)) * 1.56, 0, if a < 150 and a > 30 then ZLOTO_J elseif a > 210 and a < 330 then ZLOTO_C else ZLOTO, 0, 0, a }
	end
	local OKO = K.przedmiot("zlote_oko", K.razem({ oprawa }, { K.zab(0.72, 1.35, 0.5, ZLOTO, ZLOTO_J), 1.82, 0, 0, 0, 0, -90 }, { K.zab(0.72, 1.35, 0.5, ZLOTO_J, ZLOTO), -1.82, 0, 0, 0, 0, 90 }, { {
		{ "walec", 0.3, 3.1, 3.1, 0, 0, 0, "#F49A1C", 0, 90, 0, neon = true }, { "walec", 0.36, 2.3, 2.3, -0.06, 0.06, 0, "#FFC53A", 0, 90, 0, neon = true },
		{ "elipsa", 0.62, 0.44, 0.2, -0.62, 0.72, 0.24, "#FFFFFF", 0, 0, 28, neon = true },
	} }))
	local ZRENICA = K.przedmiot("zrenica", { { "elipsa", 0.5, 2.3, 0.3, 0, 0, 0.2, ZRENICA_K } })

	-- narożnik celownika (lewy górny); pozostałe trzy to obroty
	local function naroznik(jasny: string, ciemny: string)
		return { { "blok", 1.4, 0.54, 0.56, 0.44, 0, 0, jasny }, { "blok", 0.54, 1.4, 0.56, 0, -0.44, 0, ciemny }, { "blok", 0.58, 0.58, 0.62, 0, 0, 0, jasny, 0, 0, 45 } }
	end
	local NAROZNIKI = {}
	for i, q in { { -1, 1, 0, ZLOTO_J, ZLOTO }, { 1, 1, -90, ZLOTO_J, ZLOTO }, { 1, -1, 180, ZLOTO_C, ZLOTO }, { -1, -1, 90, ZLOTO, ZLOTO_C } } do
		NAROZNIKI[i] = { K.przedmiot("naroznik_" .. i, K.razem({ naroznik(q[4], q[5]), 0, 0, 0, 0, 0, q[3] })), q[1], q[2] }
	end

	-- skrzyżowane obręcze i znak na ziemi (płasko, cztery ostrza jak w kompasie)
	local OBRECZ = K.przedmiot("obrecz", K.luk({ R = 2.15, szer = 0.24, gr = 0.24, n = 12, barwy = { ZLOTO, ZLOTO_J } }))
	local kompas = K.razem({ K.luk({ R = 2.7, szer = 0.62, gr = 0.24, n = 14, barwy = { ZLOTO, ZLOTO_J } }) }, { K.zab(1.5, 0.56, 0.22, ZLOTO_J, ZLOTO), 1.9, 1.9, 0, 0, 0, -45 }, { K.zab(1.5, 0.56, 0.22, ZLOTO_J, ZLOTO), -1.9, 1.9, 0, 0, 0, 45 }, { K.zab(1.5, 0.56, 0.22, ZLOTO_J, ZLOTO), 1.9, -1.9, 0, 0, 0, -135 }, { K.zab(1.5, 0.56, 0.22, ZLOTO_J, ZLOTO), -1.9, -1.9, 0, 0, 0, 135 })
	local KOMPAS = K.przedmiot("kompas", K.razem({ kompas, 0, 0, 0, -90 }))

	-- drobiazgi
	local ROMBIK = K.przedmiot("zloty_romb", K.romb(1, 0.56, 0.3, ZLOTO_J, ZLOTO, 0.55))
	local SZTABKA = K.przedmiot("zlota_sztabka", { { "blok", 0.3, 1.1, 0.3, 0, 0, 0, ZLOTO }, { "blok", 0.12, 1, 0.34, 0, 0, 0, BIEL, neon = true } })
	local ISKRA = K.przedmiot("zlota_iskra", { { "kula", 0.4, 0.4, 0.4, 0, 0, 0, "#FFC53A", neon = true } })

	-- jabłko (stan: skupienie): strzałka wbija się osobno
	local JABLKO = K.przedmiot("jablko", {
		{ "elipsa", 1.6, 1.5, 1.6, 0, 0.72, 0, CZERWIEN_C }, { "kula", 1.22, 1.22, 1.22, -0.3, 0.86, 0.1, CZERWIEN }, { "kula", 1.22, 1.22, 1.22, 0.3, 0.84, 0.08, CZERWIEN },
		{ "elipsa", 1.24, 1.16, 1.2, -0.02, 0.6, 0.18, CZERWIEN }, { "elipsa", 0.3, 0.42, 0.14, -0.42, 1.08, 0.66, "#FFE1DC", 0, 0, 24 },
		{ "blok", 0.17, 0.56, 0.17, 0.04, 1.6, 0, "#6B4326", 0, 0, -14 }, { "elipsa", 0.92, 0.42, 0.16, -0.46, 1.68, 0.04, "#6FBF3C", 0, 0, -22 }, { "elipsa", 0.6, 0.3, 0.16, 0.4, 1.66, 0.04, "#4F9A34", 0, 0, 28 },
	})
	-- strzałka: grot w (0, 0), leci w lewo w dół
	local STRZALKA = K.przedmiot("strzalka", K.razem({ {
		{ "blok", 1.7, 0.2, 0.2, 0.85, 0, 0, ZLOTO }, { "blok", 0.7, 0.46, 0.14, 1.62, 0.26, 0, ZLOTO_J, 0, 0, 24 }, { "blok", 0.7, 0.46, 0.14, 1.62, -0.26, 0, ZLOTO, 0, 0, -24 },
	} }))

	Scenki.zlote_oko = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.35, k.czas)
			local h = A.wpis.wysokosc
			local _, zn = K.ukladCiosu(A:cfZiemi().Position, k.kier)
			local function srodek()
				return A:cfZiemi().Position + V(0, h * 0.5, 0)
			end
			-- złote diamenty zlatują się do oczu kota
			K.zlatuja(fx, { ROMBIK }, function()
				return A:cfZiemi().Position + V(0, h * 0.66, 0)
			end, { ile = 7, R = 3.6, czas = T - 0.04, w = 0.8, z = 1.2 })
			-- za plecami kota otwiera się wielkie kocie oko, zwęża źrenicę i zamyka
			K.ruch(fx, T + 0.04, function(b)
				local oko, zrenica = K.bryly(b, OKO), K.bryly(b, ZRENICA)
				return function(wiek)
					local otw = K.sprezyscie(wiek / 0.2) * (1 - K.gladko((wiek - T + 0.08) / 0.12))
					local c = K.kuKamerze(srodek()) * CFrame.new(-3.7 * zn, 0.55 + 0.1 * math.sin(wiek * 9), 0.2)
					local g = 0.9 * math.min(1, wiek * 16)
					oko(c, g, math.max(otw, 0.06))
					local waska = K.gladko((wiek - 0.2) / 0.14)
					zrenica(c * CFrame.new(0.34 * zn * K.gladko((wiek - 0.18) / 0.12) * g, 0, 0.12), g * (if otw > 0.3 then 1 else 0) * (1.25 - 0.3 * waska), 0.72 + 0.5 * waska)
				end
			end)
			-- gdy oko się otworzy, wielki celownik kręci się i zaciska na kocie; zatrzaskuje się w chwili wypuszczenia
			K.ruch(fx, T + 0.1, function(b)
				local cel, d = K.bryly(b, CELOWNIK), K.bryly(b, DIAMENT)
				return function(wiek)
					local OD = math.min(0.2, T * 0.4)
					local x = K.gladko((wiek - OD) / (T - OD))
					local g = (1.62 - 0.74 * x) * K.gladko((wiek - OD) / 0.1) * (1 - K.gladko((wiek - T) / 0.1))
					local c = K.kuKamerze(srodek()) * CFrame.new(0, 0, 0.9)
					cel(c * CFrame.Angles(0, 0, rad(-135 * (1 - x) * zn)), g)
					d(c * CFrame.new(0, 0, 1.2), g * 0.9 * x)
				end
			end)
		end,
		aura = function(fx, k)
			local A = k.A
			local h, z = A.wpis.wysokosc, k.ziemia
			local function srodek()
				return A:cfZiemi().Position + V(0, h * 0.5, 0)
			end
			K.blysk(fx, A, K.hex("#FFC53A"), 0.12)
			-- cztery narożniki doskakują i zamykają kota w ramce
			K.ruch(fx, 0.52, function(b)
				local l, d = {}, K.bryly(b, DIAMENT)
				for i, q in NAROZNIKI do
					l[i] = { K.bryly(b, q[1]), q[2], q[3] }
				end
				return function(wiek)
					local c = K.kuKamerze(srodek()) * CFrame.new(0, -0.35, 1.3)
					local luz = 2.4 * math.exp(wiek * -15) * math.cos(wiek * 22)
					local g = math.min(1, wiek * 18) * (1 - K.gladko((wiek - 0.4) / 0.12))
					for _, q in l do
						q[1](c * CFrame.new(q[2] * (2.05 + luz), q[3] * (1.7 + luz), 0), g)
					end
					d(c * CFrame.new(0, 0, 0.6), (1.5 - 0.6 * K.wybicie(wiek / 0.12)) * (1 - K.gladko((wiek - 0.2) / 0.1)))
				end
			end)
			K.wachlarz(fx, { ROMBIK, SZTABKA, ROMBIK, ISKRA, DIAMENT }, { p = srodek(), ile = 10, R0 = 2.3, R1 = 5, czas = 0.5, w = 1, blizej = 0.4, losowo = 0.12 })
			K.pokaz(fx, KOMPAS, { czas = 1.3, w = 1, rosnie = 0.14, znika = 0.3, ruch = function(wiek)
				return K.kuKamerze(z) * CFrame.new(0, 0.1, 0) * CFrame.Angles(0, 1.6 * math.exp(wiek * -6), 0), 1
			end })
			-- po zatrzasku kota okrążają dwie skrzyżowane obręcze z czerwonymi diamentami (krzyżują się na pasie, nie na pyszczku)
			K.po(fx, 0.36, function()
				local STOI = 0.95
				K.ruch(fx, STOI, function(b)
					local o = { K.bryly(b, OBRECZ), K.bryly(b, OBRECZ) }
					local d = { K.bryly(b, DIAMENT), K.bryly(b, DIAMENT) }
					return function(wiek)
						local g = K.sprezyscie(wiek / 0.16) * (1 - K.gladko((wiek - STOI + 0.22) / 0.22))
						for i, rys in o do
							local a = 2.6 * wiek + i * 2.4
							local c = K.kuKamerze(A:cfZiemi().Position + V(0, h * 0.44, 0)) * CFrame.Angles(0, 0, rad(if i == 1 then 26 else -26)) * CFrame.Angles(rad(-64), 0, 0)
							rys(c * CFrame.Angles(0, 0, a), g)
							d[i](K.kuKamerze((c * CFrame.new(math.cos(a) * 2.15 * g, math.sin(a) * 2.15 * g, 0)).Position), g * 0.8)
						end
					end
				end)
			end)
		end,
	}

	Efekty.WYGLADY.jablko = K.stan(JABLKO, {
		puls = 0.6, w = 0.82, gora = 0.66, tyl = 0.1, kiwa = 0.05, szczyt = 2.1, odpryski = { ROMBIK, ISKRA }, ile = 4,
		dodatki = function(b)
			local strzalka = K.bryly(b, STRZALKA)
			return function(baza, wiek, puls, _, g)
				-- przylatuje z góry i wbija się w sam środek; potem drży
				local u = math.clamp((wiek - 0.22) / 0.14, 0, 1)
				local drga = 0.24 * math.exp((wiek - 0.36) * -6) * math.sin(wiek * 60) * (if u >= 1 then 1 else 0) + 0.2 * puls * math.sin(wiek * 40)
				strzalka(baza * CFrame.new((0.2 + 5 * (1 - u)) * g, (0.9 + 4 * (1 - u)) * g, 0.5 * g) * CFrame.Angles(0, 0, rad(39) + drga), if u > 0 then g else 0)
			end
		end,
	})
end

------------------------------------------------------------------ SHADOW STEP
local function krokCienia(K, Scenki, Efekty)
	-- (fiolet na arenie robi się granatowy, dlatego przesunięty ku różowi)
	local CIEN, CIEN_J, CIEN_JJ, CIEN_C = "#54307A", "#7A48A6", "#A676D2", "#2C1340"
	local MAGENTA, MAGENTA_J, MAGENTA_C = "#F03CD0", "#FF9AEC", "#A81E96"
	local SKORA, SKORA_C, STAL, STAL_J, STAL_C = "#9A5B34", "#6E3D22", "#8C95A8", "#BCC5D4", "#5E677A"

	-- wielki sztylet: zakrzywiony trzonek, jelec i sierp ostrza z magentowym brzegiem (czubek w prawo w górę)
	local SZTYLET = K.przedmiot("sztylet_cienia", K.razem(
		{ K.sznur({ { -3.3, 2.5, 0.8 }, { -3, 1.7, 0.95 }, { -2.5, 1, 1.05 }, { -1.9, 0.45, 1 } }, 0.9, 0.9, 0, { CIEN, CIEN_J }) },
		{ { { "blok", 0.62, 2, 1.05, -1.55, 0.2, 0, CIEN_JJ, 0, 0, 38 } } },
		{ K.luk({ R = 2.9, szer = 0.62, gr = 0.34, n = 6, od = 205, do_ = 352, barwy = { MAGENTA }, neon = true }), 0.55, 1.75, 0 },
		{ K.luk({ R = 2.35, szer = 0.95, gr = 0.6, n = 5, od = 208, do_ = 338, barwy = { CIEN, CIEN_J } }), 0.55, 1.75, 0 },
		{ K.zab(1.5, 0.75, 0.36, CIEN_J, MAGENTA), 3.18, 1.35, 0, 0, 0, -6 }))

	-- dziura cienia na ziemi (płasko) i zawinięte języki po jej brzegu, z magentową krawędzią
	local DZIURA = K.przedmiot("dziura_cienia", { { "elipsa", 5.4, 0.14, 5.4, 0, -0.02, 0, MAGENTA, neon = true }, { "elipsa", 5.1, 0.2, 5.1, 0, 0, 0, CIEN_C } })
	local JEZYK = K.przedmiot("jezyk_cienia", K.razem(
		{ K.sznur({ { 0, 0.4, 0.95 }, { 0.05, 1.45, 0.78 }, { 0.45, 2.2, 0.6 }, { 1, 1.95, 0.4 } }, 0.7, 0.4, 0, { CIEN, CIEN, CIEN_J, CIEN_JJ }) },
		{ { { "elipsa", 0.2, 1.7, 0.6, 0.36, 1.2, 0.14, MAGENTA, 0, 0, -6, neon = true } } }))

	-- odcisk łapy (płasko) i dymek, który z niego wstaje
	local LAPKA = K.przedmiot("odcisk_lapki", { { "elipsa", 1.25, 0.16, 0.95, 0, 0, 0.22, CIEN_C }, { "elipsa", 0.42, 0.16, 0.52, -0.62, 0, -0.38, CIEN_C }, { "elipsa", 0.44, 0.16, 0.58, -0.2, 0, -0.66, CIEN_C }, { "elipsa", 0.44, 0.16, 0.58, 0.26, 0, -0.66, CIEN_C }, { "elipsa", 0.42, 0.16, 0.52, 0.66, 0, -0.36, CIEN_C } })
	local DYMEK = K.przedmiot("dymek_cienia", K.sznur({ { 0, 0.1, 0.24 }, { 0.16, 0.62, 0.42 }, { -0.2, 1.1, 0.4 } }, 0.34, 0.34, 0, { CIEN, CIEN_J }))

	-- wir cienia pod kotem; wystaje z niego czubek ogona
	local wir = { { "elipsa", 4.8, 0.14, 4.8, 0, 0, 0, CIEN_C }, { "elipsa", 1.9, 0.24, 1.9, 0, 0, 0, "#1B0A28" } }
	for i = 0, 2 do
		for _, q in K.razem({ K.luk({ R = 2.05 - 0.2 * i, szer = 0.42, gr = 0.2, n = 4, od = i * 120, do_ = i * 120 + 92, ostro = true, barwy = { CIEN_J, CIEN_JJ } }), 0, 0.03, 0, -90 }) do
			table.insert(wir, q)
		end
	end
	local WIR = K.przedmiot("wir_cienia", wir)
	local OGON = K.przedmiot("ogon_cienia", K.sznur({ { 0.35, 0.2, 0.7 }, { 0.5, 0.95, 0.66 }, { 0.42, 1.7, 0.62 }, { 0, 2.2, 0.58 }, { -0.55, 2.1, 0.54 }, { -0.75, 1.6, 0.5 } }, 0.66, 0.5, 0, { CIEN_J, CIEN }))

	-- cięcie: długi magentowy romb; wstęgi cienia odwijają się od niego
	local CIECIE = K.przedmiot("ciecie_cienia", K.razem({ K.romb(7.8, 0.86, 0.36, MAGENTA, MAGENTA_C, 0.5, true) }, { K.szrama(5.6, 0.3, 0.5, MAGENTA_J, true), 0, 0, 0, 0, 0, 90 }))
	local WSTEGA = K.przedmiot("wstega_cienia", zawijas(CIEN_J, CIEN_JJ, 0.5, 6))

	-- drobiazgi
	local SIERPIK = K.przedmiot("sierp_cienia", K.luk({ R = 0.72, szer = 0.4, gr = 0.3, n = 4, od = 10, do_ = 170, ostro = true, barwy = { CIEN_J, CIEN } }))
	local KLIN = K.przedmiot("klin_magenta", K.zab(0.9, 0.7, 0.36, MAGENTA, MAGENTA_C, true))
	local klamra = { { "blok", 0.17, 0.95, 0.24, -0.42, 0, 0, STAL_J }, { "blok", 0.17, 0.95, 0.24, 0.42, 0, 0, STAL }, { "blok", 1, 0.18, 0.24, 0, 0.42, 0, STAL_J }, { "blok", 1, 0.18, 0.24, 0, -0.42, 0, STAL }, { "blok", 0.13, 0.72, 0.2, 0.06, 0.06, 0.1, STAL_C } }
	local KLAMRA = K.przedmiot("klamra", klamra)
	local pasek = { { "blok", 0.52, 0.85, 0.16, -0.06, 0.62, 0, SKORA, 0, 0, 14 }, { "blok", 0.52, 0.85, 0.16, 0, -0.05, 0, SKORA_C, 0, 0, -16 }, { "blok", 0.5, 0.7, 0.16, 0.02, -0.66, 0, SKORA, 0, 0, 12 } }
	local PASEK = K.przedmiot("pasek", pasek)

	-- ślad (płasko): przeciągający się kot-cień z zakręconym ogonem; wydłużony w głąb, bo kamera patrzy nisko
	local GLAB = 1.7
	local function kocur(b: number, barwa: string, z: number, neon: boolean?)
		local function el(w: number, h: number, x: number, y: number, kat: number)
			return { "elipsa", w + b, h * GLAB + b * 1.6, 0.12, x, y * GLAB, z, barwa, 0, 0, kat, neon = neon }
		end
		local l = { el(3.3, 1.5, 0.3, 0, 8), el(1.5, 1.35, -1.45, -0.05, 0), el(1.25, 0.42, -1.9, -0.78, 14), el(1.1, 0.5, 1.35, -0.72, 30), el(0.52, 0.85, -1.9, 0.62, 14), el(0.52, 0.85, -1.12, 0.66, -14) }
		for _, q in K.sznur({ { 1.75, 0.6, 0.55 + b }, { 2.5, 1.7, 0.55 + b }, { 2.3, 3.2, 0.55 + b }, { 1.3, 3.5, 0.55 + b }, { 0.95, 2.5, 0.5 + b } }, 0.12, 0.12, z, { barwa }, 2.2, neon) do
			table.insert(l, q)
		end
		return l
	end
	-- głową za kotem, w stronę wroga (uszy w głąb, nie ku widzowi)
	local KOCUR = K.przedmiot("kot_cien", K.razem({ K.lustro(K.razem({ kocur(0.26, MAGENTA, 0, true) }, { kocur(0, CIEN_C, 0.05) })), 0, 0, 0, -90 }))

	-- przecięte paski z klamrą i odpadająca blacha (stan: zdarty pancerz)
	local PASKI = K.przedmiot("przeciete_paski", K.razem({ pasek, -0.95, 0.75, 0, 0, 0, 12, 1.1 }, { klamra, -0.72, -0.35, 0.06, 0, 0, 8, 0.86 }, { pasek, 0.95, 0.7, 0, 0, 0, -10, 1.15 }))
	local BLACHA = K.przedmiot("odpadajaca_blacha", K.razem({ {
		{ "blok", 1.5, 0.95, 0.3, 0, 0.25, 0, STAL }, { "blok", 1.2, 0.72, 0.36, -0.05, 0.3, 0.02, STAL_J }, { "blok", 0.1, 0.8, 0.4, 0.3, 0.3, 0.03, STAL_C, 0, 0, 24 },
	} }, { K.zab(0.75, 1.5, 0.3, STAL_J, STAL), 0, -0.2, 0, 0, 0, 180 }))

	-- cięcie w poprzek wroga: magentowa rysa, a od niej odwijają się wstęgi cienia
	local function przeciecie(fx, k, p: Vector3, s: number, wstegi: number)
		local c, zn = K.ukladCiosu(p, k.kier)
		local u = c * CFrame.new(-0.5 * zn * s, -0.5 * s, 2) * CFrame.Angles(0, 0, rad(-40 * zn))
		K.pokaz(fx, CIECIE, { czas = 0.42, w = s, rosnie = 0.05, znika = 0.2, cf = u })
		for i, q in { { 1, 1.4, 1.3 }, { -1, -1, 1.2 }, { -1, 2.1, 0.8 } } do
			if i <= wstegi then
				K.po(fx, 0.03 * i, function()
					K.pokaz(fx, WSTEGA, { czas = 0.56, w = q[3] * s, rosnie = 0.12, znika = 0.24, ruch = function(wiek)
						local x = K.wybicie(wiek / 0.4)
						return u * CFrame.new(q[1] * (0.5 + 1.5 * x) * s, q[2] * s, -0.3) * CFrame.Angles(0, if q[1] < 0 then math.pi else 0, 0) * CFrame.Angles(0, 0, rad(70 - 130 * x)), 1
					end })
				end)
			end
		end
	end

	Scenki.sztylet_cienia = {
		start = function(fx, k)
			local A, D, s = k.A, k.D, math.max(k.s, 1)
			local z0 = A:cfZiemi().Position
			local c0, zn = K.ukladCiosu(z0, k.kier)
			local WYBICIE = math.max(0.1, k.czas - k.doskok)
			-- pod kotem kręci się wir cienia; kot skacze, a z wiru wystaje jeszcze jego ogon
			local STOI = WYBICIE + 0.62
			K.ruch(fx, STOI, function(b)
				local w, o = K.bryly(b, WIR), K.bryly(b, OGON)
				return function(wiek)
					local g = K.sprezyscie(wiek / 0.16) * (1 - K.gladko((wiek - STOI + 0.18) / 0.18))
					w(c0 * CFrame.new(0, 0.08, 0) * CFrame.Angles(0, wiek * 9, 0), g)
					local t = wiek - WYBICIE - 0.06
					local wy = K.wybicie(t / 0.16) * (1 - K.gladko((t - 0.34) / 0.18))
					o(c0 * CFrame.new(0, -1.6 * (1 - wy), 0) * CFrame.Angles(0, if zn < 0 then math.pi else 0, 0.26 * math.sin(t * 16)), if wy > 0.02 then 1.05 else 0)
				end
			end)
			-- na ziemi zostają coraz większe odciski łap, z każdego wstaje dymek
			for i = 1, 3 do
				K.po(fx, WYBICIE + k.doskok * (0.06 + 0.24 * i), function()
					local p = A:cfZiemi().Position
					local c = K.kuKamerze(V(p.X, z0.Y, p.Z)) * CFrame.new(-0.5 * zn, 0.1, 0.5 + 0.45 * (i % 2))
					local w = 0.6 + 0.18 * i
					K.pokaz(fx, LAPKA, { czas = 0.56, w = w, rosnie = 0.08, znika = 0.24, cf = c * CFrame.Angles(0, rad(-70 * zn), 0) })
					K.pokaz(fx, DYMEK, { czas = 0.44, w = w, rosnie = 0.14, znika = 0.24, ruch = function(wiek)
						return c * CFrame.new(0, 0.1 + 1.3 * wiek, -0.2) * CFrame.Angles(0, 0, 0.3 * math.sin(wiek * 12 + i)), 1
					end })
				end)
			end
			-- pod wrogiem otwiera się dziura cienia, z jej brzegu wyrastają zawinięte języki
			local OTW = 0.34
			local Rd = K.promienPostaci(D)
			local z = D:cfZiemi().Position
			K.po(fx, math.max(0, k.czas - OTW), function()
				local R = Rd * 0.8 + 1.2 * s
				local trwa = OTW + (if k.krytyk then -0.03 else 0.13)
				K.pokaz(fx, DZIURA, { czas = trwa, w = R / 2.6, rosnie = 0.14, znika = 0.14, cf = K.kuKamerze(z) * CFrame.new(0, 0.07, 0) })
				for bok = -1, 1, 2 do
					-- języki zawijają się na zewnątrz: osobno prawa i lewa strona
					K.krag(fx, z, JEZYK, { ile = 3, R = R, od = if bok > 0 then -38 else 122, do_ = if bok > 0 then 58 else 218, czas = trwa, w = 0.95 * s, kolejno = 0.07, rosnie = 0.13, znika = 0.13, losowo = 0.12, przed = 0.75, doWidza = true, ruch = function(wiek, i)
						return 1, 0, CFrame.Angles(0, if bok < 0 then math.pi else 0, 0.16 * math.sin(wiek * 14 + i))
					end })
				end
			end)
			-- za wrogiem wyrasta wielki sztylet, bierze zamach i tnie dokładnie w chwili trafienia
			local ZAM = 0.32
			K.po(fx, math.max(0, k.czas - ZAM), function()
				local h = math.min(K.wzrostCelu(D) * 0.5, 3.4)
				local c = K.kuKamerze(D:cfZiemi().Position + V(0, h, 0))
				K.pokaz(fx, SZTYLET, { czas = ZAM + 0.12, w = 0.8 * s, rosnie = 0.12, znika = 0.08, ruch = function(wiek)
					local cofa = K.gladko(wiek / 0.18)
					local x = K.gladko((wiek - 0.2) / (ZAM - 0.2 + 0.08))
					local X = (Rd + 2.2 * s + 0.6 * cofa * (1 - x)) * (1 - 1.7 * x) * zn
					local Y = (0.1 + 0.7 * cofa * (1 - x) - 1.2 * x) * s
					return c * CFrame.new(X, Y, 0.6 + 1.6 * x) * CFrame.Angles(0, if zn > 0 then math.pi else 0, 0) * CFrame.Angles(0, 0, rad(34 * cofa * (1 - x) - 62 * x)), 1
				end })
			end)
			if k.unik then
				K.po(fx, k.czas, function()
					local p = D:cfZiemi().Position
					przeciecie(fx, k, V(z.X, p.Y + 1.7 * s, z.Z) - k.kier * 0.8, 0.72 * s, 2)
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 1), k.punkt, k.ziemia
			K.blysk(fx, k.D, K.hex(MAGENTA), 0.08)
			przeciecie(fx, k, p, s, if k.krytyk then 2 else 4)
			K.po(fx, 0.1, function()
				K.rozrzut(fx, { KLAMRA, KLIN, PASEK, SIERPIK, KLIN, KLAMRA, KLIN }, { p = p, ile = if k.krytyk then 3 else 7, sila = 10, gora = 13, czas = 0.95, podloga = z.Y, w = s })
			end)
			-- cień kota zostaje na ziemi
			K.po(fx, 0.3, function()
				local c, zn = K.ukladCiosu(z, k.kier)
				K.pokaz(fx, KOCUR, { czas = 1.15, w = 1.05 * s, rosnie = 0.16, znika = 0.32, cf = c * CFrame.new(-0.4 * zn, 0.09, 1.5 * s) * CFrame.Angles(0, if zn > 0 then 0 else math.pi, 0) })
			end)
		end,
	}

	Efekty.WYGLADY.przeciete_paski = K.naGlowieAlboPiersi(PASKI, {
		puls = 0.6, w = 0.8, gora = 1.5, y = 1, kiwa = 0.1, szczyt = 1.9, odpryski = { KLAMRA, PASEK }, ile = 3,
		dodatki = function(b)
			local blacha = K.bryly(b, BLACHA)
			return function(baza, wiek, puls, _, g)
				-- blacha wisi na jednym nicie, buja się i co chwila obsuwa
				local x = 0.5 + 0.5 * math.sin(wiek * 2.3)
				blacha(baza * CFrame.new(0.1 * g, (-1.05 - 0.22 * x - 0.4 * puls) * g, 0.14) * CFrame.Angles(0, 0, rad(-14) + 0.2 * math.sin(wiek * 3.1) + 0.5 * puls * math.sin(wiek * 30)), g * 0.92)
			end
		end,
	}, { w = 0.72, zawsze = true })
end

------------------------------------------------------------------ SNARE TRAP
local function sidla(K, Scenki, Efekty)
	local STAL, STAL_J, STAL_C = "#8494AF", "#B9C6DA", "#5A6681"
	local ZLOTO, ZLOTO_J, ZLOTO_C = "#FF9A24", "#FFB540", "#D06C16"
	local LINA, LINA_J, LINA_C = "#EE6A1E", "#FF9242", "#A8440F"
	local DREWNO, DREWNO_J = "#96582A", "#C98C4C"
	local ZELAZO, ZELAZO_J, ZELAZO_JJ = "#2C2740", "#4A4366", "#A49DC8"

	-- szczęka potrzasku: pół obręczy z zawiasem w x = ±2.6; pionowo = zamknięta, zęby odchylone na zewnątrz i w głąb
	-- (położona przodem do widza ma zęby w górę)
	local ZAB = K.razem({ K.zab(1.15, 0.95, 0.46, STAL_J, STAL), 0, 0, 0, -42 })
	local czesci = { { K.luk({ R = 2.6, szer = 0.56, gr = 0.62, n = 7, od = 0, do_ = 180, barwy = { STAL, STAL_C } }) } }
	for i = 0, 4 do
		local a = 22 + i * 34
		table.insert(czesci, { ZAB, math.cos(rad(a)) * 2.66, math.sin(rad(a)) * 2.66, 0, 0, 0, a - 90 })
	end
	local SZCZEKA = K.przedmiot("szczeka", K.razem(table.unpack(czesci)))

	-- spód potrzasku: pręt ze złotą sprężyną, krzyżak i zawiasy
	local spod = { { "walec", 5.3, 0.26, 0.26, 0, 0.42, 0, STAL_C }, { "blok", 4.7, 0.16, 0.5, 0, 0.08, 0, STAL_C, 0, 34, 0 }, { "kula", 0.86, 0.86, 0.86, 2.6, 0.36, 0, ZLOTO }, { "kula", 0.86, 0.86, 0.86, -2.6, 0.36, 0, ZLOTO } }
	for i = -2, 2 do
		table.insert(spod, { "walec", 0.27, 1.1, 1.1, i * 0.44, 0.52, 0, if i % 2 == 0 then ZLOTO_J else ZLOTO, 0, 0, 11 })
	end
	local SPOD = K.przedmiot("spod_potrzasku", spod)

	-- sieć: dzwon z okrągłej liny, pusty w środku; na ziemi zamyka go pętla z kołkami. Robiona na wymiar wroga (promień R,
	-- wysokość H), bo lina ma być tak samo cienka przy slimie i przy trollu. Dwa południki stoją po bokach przodu, nie na środku.
	-- zwiazana = false: bez węzła (olbrzym wystaje z niej górą)
	local function siec(R: number, H: number, zwiazana: boolean)
		local w = 0.8 + 0.09 * R
		local l = {}
		local function lina(a: Vector3, c: Vector3, barwa: string)
			local d = c - a
			local m = (a + c) * 0.5
			table.insert(l, { "walec", d.Magnitude + 0.2 * w, 0.28 * w, 0.28 * w, m.X, m.Y, m.Z, barwa, rot = CFrame.lookAt(Vector3.zero, d) * CFrame.Angles(0, math.pi / 2, 0) })
		end
		local poziomy = if zwiazana then { { 1, 0.02 }, { 0.96, 0.37 }, { 0.72, 0.72 }, { 0.16, 0.97 } } else { { 1, 0.02 }, { 0.98, 0.5 }, { 0.92, 1 } } -- { promień, wysokość }
		for i = 0, 7 do
			local function p(q, j: number): Vector3
				local a = rad((i + j) * 45 + 22.5)
				return V(math.cos(a) * q[1] * R, q[2] * H, math.sin(a) * q[1] * R)
			end
			for j = 1, #poziomy - 1 do
				lina(p(poziomy[j], 0), p(poziomy[j + 1], 0), if (i + j) % 2 == 0 then LINA else LINA_J)
			end
			for j = 2, 3 do
				lina(p(poziomy[j], 0), p(poziomy[j], 1), if (i + j) % 2 == 0 then LINA_J else LINA)
			end
		end
		if zwiazana then
			for _, q in K.razem({ { { "elipsa", 1.25, 0.76, 1.25, 0, 0, 0, LINA_J }, { "elipsa", 0.86, 0.6, 0.86, 0, 0.42, 0, LINA }, { "walec", 0.95, 0.34, 0.34, -0.26, 0.84, 0, LINA_J, 0, 0, 118 }, { "walec", 0.95, 0.34, 0.34, 0.26, 0.84, 0, LINA, 0, 0, 62 } }, 0, H, 0, 0, 0, 0, w }) do
				table.insert(l, q)
			end
		end
		return K.przedmiot("siec", l)
	end
	siec(2.6, 4.4, true)

	-- sprężyna między krążkami (zbieranie) i pętla liny (rzut)
	local sprezyna = { { "walec", 0.46, 2.5, 2.5, 0, 1.45, 0, STAL_J, 0, 0, 90 }, { "walec", 0.46, 2.5, 2.5, 0, -1.45, 0, STAL, 0, 0, 90 }, { "walec", 2.5, 1.2, 1.2, 0, 0, 0, ZLOTO_C, 0, 0, 90 } }
	for i = -2, 2 do
		table.insert(sprezyna, { "walec", 0.3, 1.9, 1.9, 0, i * 0.52, 0, if i % 2 == 0 then ZLOTO_J else ZLOTO, 0, 0, 97 })
	end
	local SPREZYNA = K.przedmiot("sprezyna", sprezyna)
	local PETLA = K.przedmiot("petla_liny", K.razem({ K.luk({ R = 1.3, szer = 0.32, gr = 0.32, n = 11, barwy = { LINA, LINA_J } }) }, { { { "elipsa", 0.62, 0.5, 0.5, 0, -1.3, 0, LINA_J } } }))

	-- lecący potrzask: zamknięte szczęki przodem w +X, złota piasta z tyłu; lina faluje za nim z osobnych ogniw
	local maly = { { "kula", 0.74, 0.74, 0.74, -0.1, 0, 0.12, ZLOTO_J }, { "blok", 0.34, 2.3, 0.4, -0.12, 0, 0, STAL_C }, { "kula", 0.5, 0.5, 0.5, -0.12, 1.1, 0, ZLOTO }, { "kula", 0.5, 0.5, 0.5, -0.12, -1.1, 0, ZLOTO } }
	for i = 0, 3 do
		local a = rad(-63 + 42 * i)
		table.insert(maly, { "elipsa", 0.4, 0.75, 0.6, math.cos(a) * 1.42, math.sin(a) * 1.42, 0, STAL_J, 0, 0, math.deg(a) - 90 })
	end
	local POTRZASK = K.przedmiot("potrzask_zamkniety", K.razem({ K.luk({ R = 1.12, szer = 0.44, gr = 0.66, n = 6, od = -90, do_ = 90, barwy = { STAL, STAL_J } }) }, { maly }))
	local LINKA = K.przedmiot("ogniwo_liny", { { "elipsa", 1.2, 0.36, 0.36, 0, 0, 0, LINA } })
	local LINKA_J = K.przedmiot("ogniwo_liny_j", { { "elipsa", 1.2, 0.38, 0.38, 0, 0, 0, LINA_J } })

	-- biała kreska trzasku; pętla na ziemi z czterema kołkami
	local KRESKA = K.przedmiot("kreska_trzasku", K.razem({ K.zab(1.8, 0.62, 0.2, "#FFFFFF", "#FFFFFF", true), 0, 1.8, 0, 0, 0, 180 }))
	local function petla(R: number)
		local w = 0.8 + 0.07 * R
		local l = K.razem({ K.luk({ R = R, szer = 0.38 * w, gr = 0.28 * w, n = 14, barwy = { LINA, LINA_J } }), 0, 0.14, 0, -90 })
		for i = 0, 3 do
			local a = rad(45 + 90 * i)
			local x, z = math.cos(a) * R, math.sin(a) * R
			table.insert(l, { "walec", 1.3 * w, 0.6 * w, 0.6 * w, x, 0.55 * w, z, DREWNO_J, 0, 0, 90 })
			table.insert(l, { "elipsa", 0.92 * w, 0.36 * w, 0.92 * w, x, 0.3 * w, z, LINA_J })
		end
		return K.przedmiot("petla_z_kolkami", l)
	end
	petla(3)

	-- drobiazgi: ogniwo łańcucha, kawałek liny, sprężynka, zaokrąglony ząb, kołek
	local OGNIWO = K.przedmiot("ogniwo", { { "blok", 1.1, 0.2, 0.24, 0, 0.27, 0, STAL_J }, { "blok", 1.1, 0.2, 0.24, 0, -0.27, 0, STAL }, { "blok", 0.2, 0.6, 0.24, 0.5, 0, 0, STAL }, { "blok", 0.2, 0.6, 0.24, -0.5, 0, 0, STAL_J } })
	local KAWALEK = K.przedmiot("kawalek_liny", K.sznur({ { -0.7, 0.5, 0.3 }, { -0.45, -0.1, 0.32 }, { 0.1, -0.25, 0.32 }, { 0.6, 0.2, 0.3 } }, 0.3, 0.3, 0, { LINA, LINA_J }))
	local SPREZYNKA = K.przedmiot("sprezynka", { { "walec", 1.4, 0.3, 0.3, 0, 0, 0, ZLOTO_C }, { "walec", 0.2, 0.74, 0.74, -0.5, 0, 0, ZLOTO_J, 0, 0, 10 }, { "walec", 0.2, 0.74, 0.74, -0.16, 0, 0, ZLOTO, 0, 0, 10 }, { "walec", 0.2, 0.74, 0.74, 0.18, 0, 0, ZLOTO_J, 0, 0, 10 }, { "walec", 0.2, 0.74, 0.74, 0.52, 0, 0, ZLOTO, 0, 0, 10 } })
	local ZABEK = K.przedmiot("zabek_stalowy", { { "elipsa", 0.62, 0.8, 0.44, 0, 0, 0, STAL_J } })
	local KOLEK = K.przedmiot("kolek", { { "walec", 0.95, 0.44, 0.44, 0, 0, 0, DREWNO_J, 0, 0, 90 }, { "walec", 0.2, 0.5, 0.5, 0, 0.45, 0, DREWNO, 0, 0, 90 } })

	-- żelazna kula na łańcuchu (stan: spowolnienie); obejma i ogniwa rysują się osobno
	local KULA = K.przedmiot("kula_zelazna", { { "kula", 2.1, 2.1, 2.1, 0, 1.05, 0, ZELAZO }, { "kula", 1.72, 1.72, 1.72, -0.14, 1.2, 0.18, ZELAZO_J }, { "elipsa", 0.62, 0.42, 0.26, -0.46, 1.66, 0.8, ZELAZO_JJ, 0, 0, 30 } })
	local OBEJMA = K.przedmiot("obejma", K.razem({ K.luk({ R = 0.72, szer = 0.32, gr = 0.6, n = 8, barwy = { STAL, STAL_J } }), 0, 0, 0, -90 }))
	local OGNIWKO = { K.przedmiot("ogniwko_plaskie", { { "elipsa", 0.8, 0.22, 0.5, 0, 0, 0, ZELAZO_J } }), K.przedmiot("ogniwko_na_sztorc", { { "elipsa", 0.8, 0.5, 0.22, 0, 0, 0, ZELAZO } }) }

	Efekty.POCISKI.potrzask_na_linie = K.pocisk(function(b)
		local potrzask, lina = K.bryly(b, POTRZASK), {}
		for i = 1, 8 do
			lina[i] = K.bryly(b, if i % 2 == 0 then LINKA_J else LINKA)
		end
		return function(c, wiek)
			local g = math.min(1, wiek * 14)
			potrzask(c * CFrame.Angles(0, 0, 0.35 * math.sin(wiek * 13)), 0.92 * g)
			local function y(x: number): number
				return 0.62 * math.sin(wiek * 21 - x * 2.1) * math.min(1, x * 0.7)
			end
			for i, rys in lina do
				local x = 0.52 * (i - 0.5)
				rys(c * CFrame.new(-0.3 - x, y(x), 0) * CFrame.Angles(0, 0, math.atan2(y(x - 0.3) - y(x + 0.3), 0.6)), g * math.min(1, math.max(0.02, wiek * 9 - x)))
			end
		end
	end)

	-- szczęki leżą otwarte pod wrogiem, w chwili `zamknij` zatrzaskują się na nim i jadą z nim, gdy odrzuci go cios
	local function zasadzka(fx, D, s: number, zamknij: number, stoi: number, pudlo: boolean?)
		local z = D:cfZiemi().Position
		local w = (K.cialo(D) + 0.35 * s) / 2.6
		local STOI = zamknij + stoi
		K.ruch(fx, STOI, function(b)
			local przod, tyl, pod = K.bryly(b, SZCZEKA), K.bryly(b, SZCZEKA), K.bryly(b, SPOD)
			return function(wiek)
				local g = w * K.sprezyscie(wiek / 0.16) * (1 - K.gladko((wiek - STOI + 0.14) / 0.14))
				local t = wiek - zamknij
				local c = K.kuKamerze(if t > 0 and not pudlo then D:cfZiemi().Position else z) * CFrame.new(0, 0.2, 0)
				local kat = 82 - 58 * K.gladko((t + 0.05) / 0.06) + (if t > 0 then 10 * math.exp(t * -13) * math.sin(t * 66) else 0)
				przod(c * CFrame.Angles(rad(kat), 0, 0), g)
				tyl(c * CFrame.Angles(0, math.pi, 0) * CFrame.Angles(rad(kat), 0, 0), g)
				pod(c, g)
			end
		end)
		K.po(fx, zamknij, function()
			local R = w * 2.6
			K.wachlarz(fx, KRESKA, { p = z + V(0, 1.5 * s, 0), katy = { 10, 30, 50, 130, 150, 170 }, R0 = R + 0.2, R1 = R + 2.2 * s, czas = 0.3, w = s, blizej = 1 })
		end)
	end

	Scenki.potrzask_i_siec = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.3, k.czas)
			local function lapa()
				return K.punktA(A, "Pocisk", 0.6) + k.kier * 0.8
			end
			K.zlatuja(fx, { ZABEK, KOLEK, ZABEK }, lapa, { ile = 6, R = 2.6, czas = T - 0.08, w = 0.85, z = 0.4 })
			-- sprężyna ściska się między krążkami i odbija w chwili rzutu
			K.pokaz(fx, SPREZYNA, { czas = T + 0.1, w = 0.66, rosnie = 0.12, znika = 0.1, ruch = function(wiek)
				local sciska = K.gladko((wiek - 0.08) / (T - 0.12))
				return K.kuKamerze(lapa()) * CFrame.new(0.06 * math.sin(wiek * 62) * sciska, 0.15, 0.7), 1, 1.15 - 0.62 * sciska + 1.1 * K.gladko((wiek - T + 0.03) / 0.07)
			end })
		end,
		wypuszczenie = function(fx, k)
			local D, s = k.D, math.max(k.s, 1)
			local zA = k.A:cfZiemi().Position
			local c, zn = K.ukladCiosu(k.od, k.kier)
			-- za potrzaskiem otwiera się pętla liny, sprężyna odskakuje w tył
			K.pokaz(fx, PETLA, { czas = 0.36, rosnie = 0, znika = 0.14, ruch = function(wiek)
				local x = K.wybicie(wiek / 0.26)
				return c * CFrame.new((0.2 + 0.9 * x) * zn, 0, 0) * CFrame.Angles(0, rad(-56 * zn), 0), 0.35 + 0.75 * x
			end })
			K.rozrzut(fx, { SPREZYNKA, ZABEK, ZABEK }, { p = k.od, ile = 3, sila = 6, gora = 12, czas = 0.7, podloga = zA.Y, w = 0.9, kier = k.kier * -1 })
			K.kurz(fx, zA, k.kier * -1, 5, 0.8, 8)
			local OTW = math.clamp(k.czas - 0.08, 0.1, 0.4)
			K.po(fx, k.czas - OTW, function()
				zasadzka(fx, D, s, OTW, if k.krytyk then 0.42 else 0.4, k.unik)
			end)
		end,
		trafienie = function(fx, k)
			local D, s, z = k.D, math.max(k.s, 1), k.ziemia
			local R = K.cialo(D) * 1.1 + 0.6 * s
			local h = K.wzrostCelu(D)
			K.blysk(fx, D, K.hex(LINA_J), 0.07)
			K.kurz(fx, z, k.kier * 0, 7, 1 * s, 13)
			-- sieć spada z góry, przysiada i szarpie się z wrogiem
			local OP = if k.krytyk then 0.44 else 0.12
			K.po(fx, OP, function()
				local STOI = 1.02 - OP
				K.pokaz(fx, siec(R, if h > 11 then 7 else h + 0.4, h <= 11), { czas = STOI, rosnie = 0.06, znika = 0.16, ruch = function(wiek)
					local spada = math.min(1, wiek / 0.16)
					local t = math.max(0, wiek - 0.16)
					local szarpie = 0.05 * math.sin(t * 23) * math.min(1, t * 8)
					return K.kuKamerze(D:cfZiemi().Position) * CFrame.new(0, 5 * s * (1 - spada * spada), 0) * CFrame.Angles(0, 0, szarpie), 1, 1 - 0.3 * math.exp(t * -11) * math.sin(math.min(t * 30, 6.28))
				end })
			end)
			-- pętla z kołkami ściąga sieć przy ziemi i zostaje po niej
			K.po(fx, OP + 0.29, function()
				local TRZYMA = 0.73 - OP
				local c = K.kuKamerze(z)
				K.pokaz(fx, petla(R), { czas = 1.25, rosnie = 0.1, znika = 0.28, ruch = function(wiek)
					if wiek < TRZYMA then
						local p = D:cfZiemi().Position
						c = K.kuKamerze(V(p.X, z.Y, p.Z))
					end
					return c, 1
				end })
			end)
			K.po(fx, 0.08, function()
				K.rozrzut(fx, { OGNIWO, KAWALEK, SPREZYNKA, ZABEK, OGNIWO, KOLEK, KAWALEK, ZABEK }, { p = z + V(0, 1.2 * s, 0), ile = if k.krytyk then 2 else 6, sila = 11, gora = 15, czas = 0.95, podloga = z.Y, w = s })
			end)
		end,
	}

	Efekty.WYGLADY.kula_u_nogi = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.6)
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		local kula, obejma, ogniwa = K.bryly(b, KULA), K.bryly(b, OBEJMA), {}
		for i = 1, 5 do
			ogniwa[i] = K.bryly(b, OGNIWKO[i % 2 + 1])
		end
		local Rd = K.cialo(aktor)
		local q = math.clamp(K.wzrostCelu(aktor) / 4.4, 0.85, 1.45)
		local L = 2.5 * q
		function o:rysuj(cf, d)
			local e = K.kuKamerze(cf.Position)
			local bok = if math.sign(cf.LookVector:Dot(e.RightVector)) > 0 then -1 else 1 -- z dala od przeciwnika
			local noga = (e * CFrame.new(bok * Rd * 0.42, 0.42 * q, Rd * 0.5)).Position
			local cel = (e * CFrame.new(bok * (Rd * 0.55 + 1.7 * q), 0, Rd * 0.5 + 0.7 * q)).Position
			-- kula stoi, aż łańcuch się napnie; wtedy wlecze się za nogą
			local p = self.p or cel
			p += (cel - p) * math.min(1, d * 3)
			local lin = p - noga
			if lin.Magnitude > L then
				p = noga + lin.Unit * L
			end
			self.dno = math.min(self.dno or cf.Position.Y, cf.Position.Y)
			p = V(p.X, math.max(p.Y, self.dno), p.Z)
			self.p = p
			local spada = math.max(0, 1 - self.wiek / 0.2)
			local puls = self.pulsy / 0.6
			local h = 5 * spada * (2 - spada) + 0.7 * q * math.abs(math.sin(puls * 6.283)) * puls
			local t = math.max(0, self.wiek - 0.2)
			local sy = 1 - 0.28 * math.exp(t * -12) * math.cos(t * 32) * (if spada > 0 then 0 else 1)
			kula(K.kuKamerze(p) * CFrame.new(0, h, 0), 0.92 * q, sy)
			local g = K.sprezyscie(self.wiek / 0.24)
			obejma(K.kuKamerze(noga) * CFrame.Angles(rad(8), 0, 0), q * g)
			local a, c = noga + (p - noga) * 0.24, p + V(0, h + 0.95 * q, 0) + (noga - p) * 0.3
			for i, rys in ogniwa do
				local x = (i - 0.5) / 5
				local w = c - a
				local m = a + w * x - V(0, 0.34 * q * math.sin(x * math.pi), 0)
				rys(CFrame.lookAt(m, m + w) * CFrame.Angles(0, math.pi / 2, 0), q * 0.92 * g)
			end
			if spada <= 0 and not self.spadla then
				self.spadla = true
				K.kurz(fx, p, V(0, 0, 0), 5, 0.7 * q, 9)
			end
		end
		function o:buch()
			K.rozrzut(fx, { OGNIWO, ZABEK }, { p = (self.p or aktor:cfZiemi().Position) + V(0, 1.2 * q, 0), ile = 3, sila = 5, gora = 8, czas = 0.7, podloga = self.dno, w = 0.7 * q })
		end
		return o
	end
end

------------------------------------------------------------------ SHADOW DANCE
local function taniecCieni(K, Scenki, Efekty)
	local CIEN, CIEN_J, CIEN_JJ, CIEN_C = "#4F2C74", "#7C4AA8", "#B183DC", "#2A123E"
	local MAGENTA, MAGENTA_J, MAGENTA_C = "#F03CD0", "#FF9AEC", "#A81E96"
	local KARMIN, KARMIN_J, KARMIN_C = "#C4203C", "#F0505C", "#861230"
	local ZLOTO, ZLOTO_J, ZLOTO_C = "#FFA62B", "#FFC95C", "#A8560F"

	-- kot-cień w długim skoku, przodem w +X; magentowa krawędź na grzbiecie, ogon ze wstążki
	local KOT = K.przedmiot("kot_w_skoku", K.razem({ {
		{ "elipsa", 2.8, 1.12, 0.8, -0.1, 0, 0, CIEN, 0, 0, 14 }, { "elipsa", 1.3, 1.18, 0.78, 0.9, 0.3, 0, CIEN }, { "elipsa", 1.12, 1, 0.84, 1.78, 0.88, 0, CIEN },
		{ "elipsa", 1.55, 0.42, 0.36, 1.9, 0.04, 0.14, CIEN, 0, 0, -10 }, { "elipsa", 1.35, 0.44, 0.36, 1.4, -0.36, -0.12, CIEN_C, 0, 0, -36 },
		{ "elipsa", 1.6, 0.5, 0.4, -1.5, -0.7, 0.14, CIEN, 0, 0, 42 }, { "elipsa", 1.4, 0.48, 0.38, -1, -0.95, -0.12, CIEN_C, 0, 0, 64 },
		{ "elipsa", 2.5, 0.3, 0.6, -0.2, 0.5, 0, MAGENTA, 0, 0, 14, neon = true },
		{ "blok", 1, 0.36, 0.16, -1.8, 0.14, 0, CIEN_JJ, 0, 0, -24 }, { "blok", 1, 0.36, 0.16, -2.55, 0.42, 0, MAGENTA, 0, 0, -16 }, { "blok", 1, 0.36, 0.16, -3.3, 0.36, 0, CIEN_JJ, 0, 0, 26 },
	} }, { K.zab(0.66, 0.5, 0.3, CIEN, MAGENTA), 1.52, 1.24, 0, 0, 0, 14 }, { K.zab(0.66, 0.5, 0.3, CIEN, MAGENTA), 2.06, 1.2, 0, 0, 0, -12 }))

	-- kałuża cienia i para uszu, która z niej wystaje
	local KALUZA = K.przedmiot("kaluza_cienia", { { "elipsa", 5.2, 0.16, 4.2, 0, 0, 0, CIEN_C }, { "elipsa", 2.6, 0.16, 2.2, 1.9, -0.01, 0.9, CIEN_C }, { "elipsa", 2.6, 0.16, 2.2, -1.9, -0.01, -0.7, CIEN_C } })
	local UCHO = K.zab(1.15, 0.9, 0.5, CIEN, CIEN_J)
	local USZY = K.przedmiot("para_uszu", K.razem({ UCHO, -0.52, 0, 0, 0, 0, 10 }, { UCHO, 0.52, 0, 0, 0, 0, -10 }, { { { "klin", 0.2, 0.62, 0.34, -0.5, 0.36, 0.2, MAGENTA, 0, 90, 0, neon = true }, { "klin", 0.2, 0.62, 0.34, 0.54, 0.36, 0.2, MAGENTA, 0, 90, 0, neon = true } } }))

	-- cięcie klatki: zakrzywiony pas, środek w (0, 0), promień 3
	local function ciecie(jasna: string, ciemna: string)
		return K.razem({ K.luk({ R = 3, szer = 0.66, gr = 0.32, n = 5, od = -46, do_ = 46, ostro = true, barwy = { jasna, ciemna, jasna }, neon = true }), -3, 0, 0 })
	end
	local CIECIA = { K.przedmiot("ciecie_magenta", ciecie(MAGENTA, "#D63AE0")), K.przedmiot("ciecie_liliowe", ciecie("#D9A2FF", CIEN_JJ)) }

	-- finał: szeroka wstęga z zagiętym końcem i magentowy klin
	local WSTEGA = K.przedmiot("wstega_finalu", { { "blok", 0.8, 1.9, 0.36, 0, 0.1, 0, CIEN_J }, { "blok", 1.02, 1.2, 0.36, 0, 1.45, 0.2, CIEN_JJ, 32, 0, 0 } })
	local KLIN = K.przedmiot("klin_finalu", K.razem({ K.zab(1.7, 0.56, 0.3, MAGENTA, MAGENTA_C, true), 0, 1, 0, 0, 0, 180 }))

	-- drobiazgi: dzwoneczek z obroży, loczek cienia, strzęp wstążki, klin
	local DZWONEK = K.przedmiot("dzwoneczek", { { "kula", 0.95, 0.95, 0.95, 0, 0, 0, ZLOTO }, { "walec", 0.15, 1.04, 1.04, 0, 0.02, 0, ZLOTO_J, 0, 0, 90 }, { "kula", 0.27, 0.27, 0.27, 0, -0.26, 0.4, ZLOTO_C }, { "kula", 0.3, 0.3, 0.3, 0, 0.55, 0, ZLOTO_J } })
	local LOCZEK = K.przedmiot("loczek_cienia", K.sznur({ { -0.5, -0.2, 0.26 }, { 0, 0.3, 0.32 }, { 0.42, -0.1, 0.3 } }, 0.3, 0.3, 0, { CIEN, CIEN_J }))
	local STRZEP = K.przedmiot("strzep_wstazki", { { "blok", 0.75, 0.4, 0.13, -0.28, 0, 0, CIEN_JJ, 0, 0, 24 }, { "blok", 0.75, 0.4, 0.13, 0.32, 0.02, 0, CIEN_J, 0, 0, -28 } })
	local KLINIK = K.przedmiot("klinik", K.zab(0.9, 0.56, 0.3, MAGENTA, MAGENTA_C, true))
	local LAPKA = K.przedmiot("odcisk_w_tancu", { { "elipsa", 1.2, 0.14, 1, 0, 0, 0.24, CIEN_C }, { "elipsa", 0.48, 0.14, 0.62, -0.56, 0, -0.44, CIEN_C }, { "elipsa", 0.5, 0.14, 0.66, 0, 0, -0.66, CIEN_C }, { "elipsa", 0.48, 0.14, 0.62, 0.56, 0, -0.44, CIEN_C } })

	-- karmazynowa wstążka owinięta dwa razy (stan: krwawienie); krople kapią osobno
	local function zwoj(barwa: string, barwa2: string)
		return K.razem({ K.luk({ R = 1.45, szer = 0.15, gr = 0.6, n = 9, barwy = { barwa, barwa2 } }), 0, 0, 0, -90 })
	end
	local WSTAZKA = K.przedmiot("karmazynowa_wstazka", K.razem({ zwoj(KARMIN, KARMIN_J), 0, 0.26, 0, 9, 0, 11 }, { zwoj(KARMIN_J, KARMIN), 0, -0.2, 0, 7, 0, -12, 1.04 }, { {
		{ "blok", 0.95, 0.56, 0.14, 1.75, -0.36, 0.42, KARMIN_J, 0, 0, -16 }, { "blok", 0.8, 0.54, 0.14, 2.35, -0.78, 0.44, KARMIN, 0, 0, -62 }, { "blok", 0.75, 0.54, 0.14, 2.42, -1.36, 0.42, KARMIN_C, 0, 0, -104 },
	} }))
	local KROPLA = K.przedmiot("czerwona_kropla", K.razem({ { { "kula", 0.5, 0.5, 0.5, 0, 0, 0, "#E0283E" }, { "kula", 0.17, 0.17, 0.17, -0.1, 0.08, 0.2, "#FFB9BE" } } }, { K.zab(0.5, 0.4, 0.34, "#E0283E", KARMIN), 0, 0.12, 0 }))

	Scenki.taniec_kotow = {
		start = function(fx, k)
			local A, D, T, s = k.A, k.D, k.czas, math.max(k.s, 1)
			local zA, zD = A:cfZiemi().Position, D:cfZiemi().Position
			local cA, zn = K.ukladCiosu(zA, k.kier)
			local eD = K.kuKamerze(zD)
			local YC = math.clamp(K.wzrostCelu(D) * 0.5, 2.3, 4.1)
			local Rx = math.min(K.cialo(D) + 2.1 * s, 5.4)
			-- pod kotem rozlewa się cień, wystają z niego trzy pary uszu
			local WYJSCIE = { T * 0.07, T * 0.26, T * 0.45 }
			local MIEJSCA = { { 1.7, 0.7 }, { -1.5, 1.1 }, { 0.3, 1.9 } }
			K.pokaz(fx, KALUZA, { czas = T * 0.72, w = 0.95, rosnie = 0.12, znika = 0.2, cf = cA * CFrame.new(0, 0.08, 0.2) })
			for i, m in MIEJSCA do
				local ILE = WYJSCIE[i] + 0.1
				K.pokaz(fx, USZY, { czas = ILE, w = 0.86, rosnie = 0, znika = 0.06, ruch = function(wiek)
					return cA * CFrame.new(m[1], -1.2 * (1 - K.wybicie(wiek / 0.09)), m[2]) * CFrame.Angles(0, 0, 0.12 * math.sin(wiek * 34 + i)), 1
				end })
				-- kot-cień wyskakuje z kałuży, biegnie wokół wroga i nurkuje w niego razem z ciosem
				local OD, LECI = WYJSCIE[i], 0.17
				K.po(fx, OD, function()
					local CZAS = T - OD
					local NUR = CZAS - 0.09
					local px, py = nil, nil
					K.pokaz(fx, KOT, { czas = CZAS, w = 0.86 * s, rosnie = 0.1, znika = 0, ruch = function(wiek)
						local a = (if zn > 0 then math.pi else 0) + 13 * (wiek - LECI)
						local x, y, z = math.cos(a) * Rx, YC + math.sin(a) * math.min(1.7 * s, YC - 1.1), math.sin(a) * Rx * -0.7 + 0.5
						local p = (eD * CFrame.new(x, y, z)).Position
						local w1, w2 = K.gladko(wiek / LECI), K.gladko((wiek - NUR) / 0.09)
						local zaczyna = (cA * CFrame.new(m[1], 1 + 2.2 * math.sin(math.pi * w1), m[2])).Position
						p = zaczyna + (p - zaczyna) * w1
						p += ((eD * CFrame.new(0, YC, 0.6)).Position - p) * w2
						-- pyszczkiem tam, dokąd biegnie na ekranie
						local e = eD:PointToObjectSpace(p)
						local dx, dy = if px then e.X - px else zn, if py then e.Y - py else 0.4
						px, py = e.X, e.Y
						return K.kuKamerze(p) * CFrame.Angles(0, if dx < 0 then math.pi else 0, 0) * CFrame.Angles(0, 0, math.clamp(math.atan2(dy, math.max(math.abs(dx), 0.02)), -0.9, 0.9)), 1 - 0.45 * w2
					end })
				end)
			end
			-- wokół wroga zamyka się klatka z zakrzywionych cięć; pęka w chwili uderzenia
			local ILE = 7
			local Rc = math.clamp(K.cialo(D) + 0.8 * s, 2.5, 3.9)
			local OD = math.max(0, T - 0.42)
			K.po(fx, OD, function()
				local CZAS = T - OD
				K.ruch(fx, CZAS + 0.12, function(b)
					local l = {}
					for i = 1, ILE do
						l[i] = K.bryly(b, CIECIA[i % 2 + 1])
					end
					local c = K.kuKamerze(zD) * CFrame.new(0, math.max(YC, Rc * 0.86), K.cialo(D) * 0.9 + 0.5)
					return function(wiek)
						local peka = K.gladko((wiek - CZAS) / 0.12)
						for i, rys in l do
							local t = wiek - (i - 1) * 0.052
							local skos = if i % 2 == 0 then 0.44 else -0.44
							local g = math.min(1, math.max(t, 0) / 0.05) * (1 - peka)
							rys(c * CFrame.Angles(0, 0, rad(i * 154 + 18)) * CFrame.new(Rc * (1 + 0.45 * peka), 0, 0) * CFrame.Angles(skos * 0.8, 0, skos), Rc / 3 * g, nil, function(j)
								return if (j - 1) * 0.02 <= t then 1 else 0.02
							end)
						end
					end
				end)
			end)
			if k.unik then
				-- pudło: cienie wpadają na siebie i rozlatują się w strzępy wstążek
				K.po(fx, T, function()
					local p = zD + V(0, 1.8 * s, 0)
					K.wachlarz(fx, WSTEGA, { p = p, ile = 6, od = 0, do_ = 180, R0 = 0.7, R1 = 2.6 * s, czas = 0.42, w = 0.72 * s, blizej = 0.6, obrot = 20 })
					K.rozrzut(fx, { DZWONEK, STRZEP, LOCZEK, STRZEP }, { p = p, ile = 4, sila = 8, gora = 12, czas = 0.9, podloga = zD.Y, w = 0.9 * s })
				end)
			end
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 1), k.punkt, k.ziemia
			K.blysk(fx, k.D, K.hex(MAGENTA), 0.1)
			-- wstęgi strzelają na boki jak rozłożona dłoń, między nimi kliny; środek pusty
			K.wachlarz(fx, WSTEGA, { p = p, ile = 8, R0 = 1.2 * s, R1 = 3.7 * s, czas = 0.55, w = 0.95 * s, blizej = 1.8, obrot = 16, losowo = 0.08 })
			if not k.krytyk then
				K.wachlarz(fx, KLIN, { p = p, ile = 8, od = 22.5, do_ = 382.5, R0 = 1.4 * s, R1 = 4.6 * s, czas = 0.42, w = 0.95 * s, blizej = 1.6, losowo = 0.12 })
			end
			K.po(fx, 0.1, function()
				K.rozrzut(fx, { DZWONEK, LOCZEK, STRZEP, KLINIK, DZWONEK, STRZEP, LOCZEK, KLINIK }, { p = p, ile = if k.krytyk then 4 else 8, sila = 12, gora = 15, czas = 1, podloga = z.Y, w = s })
			end)
			-- odciski łap biegną w kółko dookoła wroga
			K.po(fx, if k.krytyk then 0.4 else 0.26, function()
				K.krag(fx, z + V(0, 0.09, 0), LAPKA, { ile = 9, R = math.min(K.cialo(k.D) + 1.3 * s, 4.6), czas = 1.25, w = 0.9 * s, kolejno = 0.4, rosnie = 0.09, znika = 0.3, ruch = function()
					return 1, 0, CFrame.Angles(0, math.pi / 2, 0)
				end })
			end)
			-- na koniec spod ziemi wyglądają uszy: rozglądają się i chowają
			K.po(fx, 0.62, function()
				local e = K.kuKamerze(z)
				for i, x in { -2.3, 0.4, 2.7 } do
					K.po(fx, 0.09 * i, function()
						local STOI = 0.8 - 0.09 * i
						K.pokaz(fx, USZY, { czas = STOI, w = 0.72 * s, rosnie = 0, znika = 0, ruch = function(wiek)
							local wy = K.wybicie(wiek / 0.12) * (1 - K.gladko((wiek - STOI + 0.14) / 0.14))
							return e * CFrame.new(x * s, -1.25 * s * (1 - wy), (1.7 + 0.5 * (i % 2)) * s) * CFrame.Angles(0, 0, 0.2 * math.sin(wiek * 15 + i * 2)), if wy > 0.02 then 1 else 0
						end })
					end)
				end
			end)
		end,
	}

	Efekty.WYGLADY.karmazynowa_wstazka = K.naGlowieAlboPiersi(WSTAZKA, {
		puls = 0.6, w = 0.72, gora = 1.35, tyl = 0.1, kiwa = 0.09, szczyt = 0.7, odpryski = { KROPLA }, ile = 3,
		dodatki = function(b)
			local krople = { K.bryly(b, KROPLA), K.bryly(b, KROPLA), K.bryly(b, KROPLA) }
			return function(baza, wiek, puls, _, g)
				for i, rys in krople do
					-- wisi, pęcznieje, spada, zaczyna od nowa
					local t = (wiek * (0.62 + 0.5 * puls) + i * 0.37) % 1
					local spada = math.max(0, t - 0.55) / 0.45
					rys(baza * CFrame.new((i - 2) * 0.72 * g, (-0.72 - 0.16 * (i % 2) - 2.2 * spada * spada) * g, 1.2 * g), g * math.min(1, t * 3) * (1 - K.gladko((spada - 0.75) / 0.25)))
				end
			end
		end,
	}, { w = 0.6, x = 0.1 })
end

------------------------------------------------------------------ ARROW STORM
local function ulewaStrzal(K, Scenki, Efekty)
	local LIMONKA, LIMONKA_J, LIMONKA_C = "#94DB2B", "#D2FB6E", "#4F9A1E"
	local DREWNO, DREWNO_J = "#8A5029", "#B5733E"
	local MORSKI, MORSKI_C = "#2FA9A0", "#1C7479"
	local SLONCE, SLONCE_C = "#FF9C2B", "#DB761A"
	local CZERWIEN, CZERWIEN_C = "#E4434F", "#A82440"
	local FIOLET = "#3A1F4E"

	-- strzała: czubek grotu w (0, 0), leci w +X; dwa barwne pióra odchylone jak litera V
	local function strzala(gora: string, dol: string, grot: boolean)
		local l = { { "walec", 3.1, 0.34, 0.34, -2.1, 0, 0, DREWNO_J }, { "blok", 1.15, 0.52, 0.18, -3.45, 0.36, 0, gora, 0, 0, -25 }, { "blok", 1.15, 0.52, 0.18, -3.45, -0.36, 0, dol, 0, 0, 25 } }
		if grot then
			for _, q in K.razem({ K.zab(1, 0.95, 0.42, LIMONKA_J, LIMONKA_C), -1, 0, 0, 0, 0, -90 }) do
				table.insert(l, q)
			end
		end
		return l
	end
	local STRZALY = {
		K.przedmiot("strzala_morska", strzala(MORSKI, MORSKI_C, true)), K.przedmiot("strzala_sloneczna", strzala(SLONCE, SLONCE_C, true)),
		K.przedmiot("strzala_czerwona", strzala(CZERWIEN, CZERWIEN_C, true)), K.przedmiot("strzala_pstra", strzala(MORSKI, SLONCE, true)),
	}

	-- jedna strzała z bliska: świecący grot, w locie wije się za nią wstęga
	local DUZA = K.przedmiot("strzala_ze_wstega", K.razem({ strzala(MORSKI, MORSKI_C, false) }, { K.zab(1.35, 1.25, 0.5, LIMONKA_J, LIMONKA, true), -1.2, 0, 0, 0, 0, -90 }))
	local WSTEGA = { K.przedmiot("wstega_limonkowa", { { "blok", 0.8, 0.42, 0.14, 0, 0, 0, LIMONKA } }), K.przedmiot("wstega_limonkowa_j", { { "blok", 0.8, 0.42, 0.14, 0, 0, 0, LIMONKA_J } }) }

	-- krąg na niebie (płasko): szeroka limonkowa obręcz z jaśniejszym środkiem; z niego wystają groty
	local KRAG = K.przedmiot("krag_na_niebie", K.razem({ K.luk({ R = 3.3, szer = 1.15, gr = 0.24, n = 12, barwy = { LIMONKA }, neon = true }), 0, 0, 0, -90 }, { K.luk({ R = 3.2, szer = 0.42, gr = 0.34, n = 12, barwy = { LIMONKA_J }, neon = true }), 0, 0, 0, -90 }))
	local GROT = K.przedmiot("grot_w_dol", K.razem({ K.zab(1.1, 0.85, 0.4, LIMONKA_J, LIMONKA_C), 0, 0, 0, 0, 0, 180 }))

	-- miejsca strzał na ziemi (promień 1): pierścień z pustym środkiem i przerwą z przodu, żeby było widać pyszczek wroga;
	-- w tych samych miejscach kałuża ma dziury
	local MIEJSCA = {}
	for i = 0, 9 do
		local a, R = rad(-62 + i * 33.8), if i % 2 == 0 then 1 else 0.82
		MIEJSCA[i + 1] = { math.cos(a) * R, math.sin(a) * R * -1 }
	end
	local kaluza = { { "elipsa", 2.66, 0.12, 2.56, 0, -0.012, 0, LIMONKA_C }, { "elipsa", 2.5, 0.15, 2.36, 0, 0, 0, "#A9E43C" }, { "elipsa", 0.9, 0.14, 0.8, 0.98, 0, 0.6, "#A9E43C" }, { "elipsa", 0.86, 0.14, 0.76, -1, 0, -0.5, "#A9E43C" } }
	for _, m in MIEJSCA do
		table.insert(kaluza, { "elipsa", 0.3, 0.17, 0.3, m[1], 0.012, m[2], FIOLET })
	end
	local KALUZA = K.przedmiot("kaluza_z_dziurami", kaluza)

	-- drobiazgi: złamana strzała, trzy pióra, grot, kropla
	local function pioro(barwa: string, ciemna: string)
		return { { "elipsa", 1.35, 0.56, 0.12, 0, 0, 0, barwa }, { "blok", 1.6, 0.1, 0.16, -0.12, -0.02, 0, ciemna } }
	end
	local ZLAMANA = K.przedmiot("zlamana_strzala", { { "walec", 1.5, 0.32, 0.32, 0.3, 0, 0, DREWNO_J }, { "blok", 0.85, 0.42, 0.16, -0.5, 0.28, 0, SLONCE, 0, 0, -25 }, { "blok", 0.85, 0.42, 0.16, -0.5, -0.28, 0, MORSKI, 0, 0, 25 } })
	local PIORO_M, PIORO_S, PIORO_C = K.przedmiot("pioro_morskie", pioro(MORSKI, MORSKI_C)), K.przedmiot("pioro_sloneczne", pioro(SLONCE, SLONCE_C)), K.przedmiot("pioro_czerwone", pioro(CZERWIEN, CZERWIEN_C))
	local KROPLA = K.przedmiot("kropla_limonki", { { "elipsa", 0.52, 0.62, 0.52, 0, -0.08, 0, LIMONKA, neon = true }, { "elipsa", 0.26, 0.62, 0.26, 0, 0.3, 0, LIMONKA_J, neon = true } })

	-- pomidor-igielnik (stan: trucizna): cztery strzałki sterczą, listki u góry
	local pomidor = {
		{ "elipsa", 2.2, 1.8, 2.1, 0, 0.9, 0, "#C92A34" }, { "elipsa", 1.2, 1.76, 1.9, -0.52, 0.92, 0.12, "#EE4B38" }, { "elipsa", 1.1, 1.72, 1.9, 0.55, 0.9, 0.1, "#E03A34" }, { "elipsa", 0.5, 0.34, 0.16, -0.62, 1.34, 0.98, "#FFD9CC", 0, 0, 24 },
		{ "blok", 0.24, 0.62, 0.24, 0.04, 2.02, 0, "#2F7A32", 0, 0, -10 },
	}
	for i = 0, 4 do
		local a = i * 72 + 18
		table.insert(pomidor, { "elipsa", 1, 0.16, 0.42, math.cos(rad(a)) * 0.46, 1.76, math.sin(rad(a)) * 0.46, if i % 2 == 0 then "#49A83C" else "#2F8A38", 0, -a, 0 })
	end
	local function szpilka(gora: string, dol: string)
		return { { "walec", 1.3, 0.2, 0.2, -0.65, 0, 0, DREWNO_J }, { "blok", 0.62, 0.32, 0.13, -1.2, 0.2, 0, gora, 0, 0, -25 }, { "blok", 0.62, 0.32, 0.13, -1.2, -0.2, 0, dol, 0, 0, 25 } }
	end
	local POMIDOR = K.przedmiot("pomidor", K.razem({ pomidor }, { szpilka(MORSKI, MORSKI_C), -0.78, 1.36, 0.4, 0, 0, -38 }, { szpilka(CZERWIEN, SLONCE), 0.86, 1.2, 0.4, 0, 0, -148 }, { szpilka(SLONCE, MORSKI), 0.5, 1.66, -0.2, 0, 0, -108 }, { szpilka(SLONCE, SLONCE_C), -0.92, 0.6, 0.35, 0, 0, 6 }))

	Efekty.POCISKI.strzala_ze_wstega = K.pocisk(function(b)
		local duza, wstega = K.bryly(b, DUZA), {}
		for i = 1, 9 do
			wstega[i] = K.bryly(b, WSTEGA[i % 2 + 1])
		end
		return function(c, wiek)
			local g = math.min(1, wiek * 14)
			duza(c * CFrame.new(1.05, 0, 0) * CFrame.Angles(math.sin(wiek * 24) * 0.12, 0, 0), g)
			for i, rys in wstega do
				-- dwie wstęgi od nasady grotu, każda w swoją stronę
				local strona = if i % 2 == 0 then 1 else -1
				local x = 0.72 * math.ceil(i / 2)
				local y = strona * (0.34 + 0.5 * math.sin(wiek * 19 - x * 1.5 + (if strona > 0 then 0 else 1)) * math.min(1, x * 0.6))
				rys(c * CFrame.new(-0.4 - x, y, 0.1) * CFrame.Angles(0, 0, 0.75 * math.cos(wiek * 19 - x * 1.5) * strona * -1), g * (1 - 0.09 * x))
			end
		end
	end)

	-- stado strzał: spada klinem z kręgu na niebie i wbija się dookoła wroga; stoi jak las, potem wyskakuje z ziemi
	local function deszcz(fx, z: Vector3, kier: Vector3, R: number, s: number, uderza: number, wysokosc: number, ile: number, stoi: number)
		K.ruch(fx, uderza + stoi, function(b)
			local e, zn = K.ukladCiosu(z, kier)
			local l = {}
			for i = 1, ile do
				local m = MIEJSCA[i]
				-- kierunek lotu w układzie kamery; pióra zawsze płasko do widza, inaczej połowa strzał to same kreski
				local d = V(0.32 * zn - 0.26 * m[1], -1, -0.22 * m[2]).Unit
				local przod = V(d.X * d.Z * -1, d.Y * d.Z * -1, 1 - d.Z * d.Z).Unit
				-- pierwsze trzy trafiają razem z ciosem, reszta dosypuje się po nim
				local kolej = (i * 7) % ile
				l[i] = { rys = K.bryly(b, STRZALY[(i - 1) % #STRZALY + 1]), p = V(m[1] * R, 0, m[2] * R), d = d, rot = CFrame.fromMatrix(Vector3.zero, d, przod:Cross(d), przod),
					t = uderza + (if kolej < 3 then -0.02 * kolej else 0.034 * (kolej - 2)), w = s * (0.86 + 0.05 * (i % 4)), i = i }
			end
			local KONIEC = uderza + stoi
			return function(wiek)
				for _, q in l do
					local t = wiek - q.t
					local g, cf = 0, nil
					if t < 0 then
						local dal = t * -36
						if dal < wysokosc then
							g = math.min(1, (wysokosc - dal) / 2.5)
						end
						cf = CFrame.new(q.p + q.d * (0.8 * s - dal))
					else
						local znika = K.gladko((wiek - KONIEC + 0.2 + 0.014 * q.i) / 0.16)
						g = 1 - znika
						cf = CFrame.new(q.p + q.d * (0.8 * s - 1.6 * znika)) * CFrame.Angles(0, 0, 0.2 * math.exp(t * -9) * math.sin(t * 54))
					end
					q.rys(e * cf * q.rot, q.w * g)
				end
			end
		end)
	end

	Scenki.las_strzal = {
		start = function(fx, k)
			local A, T = k.A, math.max(0.4, k.czas)
			local h = A.wpis.wysokosc
			-- nad plecami kota rozkłada się wachlarz strzał jak ogon pawia
			K.ruch(fx, T, function(b)
				local l = {}
				for i = 1, 7 do
					l[i] = K.bryly(b, STRZALY[({ 1, 2, 3, 4, 2, 1, 3 })[i] ])
				end
				return function(wiek)
					local c = K.kuKamerze(A:cfZiemi().Position + V(0, h * 0.62, 0)) * CFrame.new(0, 0, -0.7)
					local napina = K.gladko((wiek - T + 0.16) / 0.16)
					for i, rys in l do
						local t = wiek - 0.05 - 0.045 * math.abs(i - 4) * 2
						local a = (i - 4) * 19 * K.wybicie(t / 0.2) * (1 - 0.35 * napina)
						-- groty w środku, pióra na zewnątrz
						rys(c * CFrame.Angles(0, 0, rad(a + 1.5 * math.sin(wiek * 30 + i) * napina)) * CFrame.new(0, 0.4 - 0.5 * napina, 0.02 * i) * CFrame.Angles(0, 0, rad(-90)), 0.8 * K.sprezyscie(t / 0.16))
					end
				end
			end)
			K.zlatuja(fx, { KROPLA }, function()
				return K.punktA(A, "Pocisk", 0.6)
			end, { ile = 6, R = 2.8, czas = T - 0.06, w = 0.8, z = 0.6 })
		end,
		wypuszczenie = function(fx, k)
			local A, D, s = k.A, k.D, math.max(k.s, 1)
			local zA, z = A:cfZiemi().Position, D:cfZiemi().Position
			local cA, zn = K.ukladCiosu(zA + V(0, A.wpis.wysokosc * 0.62, 0), k.kier)
			-- wachlarz strzela w górę
			K.ruch(fx, 0.34, function(b)
				local l = {}
				for i = 1, 7 do
					l[i] = K.bryly(b, STRZALY[({ 1, 2, 3, 4, 2, 1, 3 })[i] ])
				end
				return function(wiek)
					for i, rys in l do
						local t = math.max(0, wiek - 0.012 * math.abs(i - 4))
						rys(cA * CFrame.new(0, 0, -0.7) * CFrame.Angles(0, 0, rad((i - 4) * 9 - 14 * zn)) * CFrame.new(0, 2.6 + 44 * t, 0) * CFrame.Angles(0, 0, rad(90)), 0.85 * (1 - K.gladko((wiek - 0.24) / 0.1)))
					end
				end
			end)
			K.kurz(fx, zA, V(0, 0, 0), 6, 0.9, 11)
			-- nad wrogiem otwiera się limonkowy krąg, wychylają się z niego groty
			local W = math.clamp(K.wzrostCelu(D) + 1.4, 4.7, 7.8) -- wyżej są już paski życia
			local R = K.cialo(D) + 0.8 * s
			local OTW = math.min(0.16, k.czas * 0.25)
			K.po(fx, OTW, function()
				local STOI = k.czas - OTW + 0.02
				local c = K.kuKamerze(z) * CFrame.new(0, W, 0) * CFrame.Angles(rad(20), 0, 0) -- przodem w dół: widać otwór
				K.pokaz(fx, KRAG, { czas = STOI, w = (R + 0.5) / 3.3, rosnie = 0.2, znika = 0.12, ruch = function(wiek)
					return c * CFrame.Angles(0, wiek * 2.4, 0), 1
				end })
				K.krag(fx, (c * CFrame.new(0, -0.1, 0)).Position, GROT, { ile = 6, R = R * 0.72, czas = STOI, w = 0.95 * s, kolejno = 0.2, rosnie = 0.12, znika = 0.06, doWidza = true, ruch = function(wiek, i)
					return 1, -0.35 * K.gladko(wiek / 0.2) + 0.09 * math.sin(wiek * 40 + i * 2), nil
				end })
			end)
			local LEC = 0.3
			local OD = math.max(0, k.czas - LEC)
			K.po(fx, OD, function()
				deszcz(fx, z, k.kier, R, s, k.czas - OD, W + 1, if k.krytyk then 7 else 10, 1.2)
			end)
			K.po(fx, k.czas + 0.1, function()
				K.pokaz(fx, KALUZA, { czas = 1.5, w = R, rosnie = 0.2, znika = 0.3, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0) })
			end)
		end,
		trafienie = function(fx, k)
			local s, p, z = math.max(k.s, 1), k.punkt, k.ziemia
			K.blysk(fx, k.D, K.hex(LIMONKA_J), 0.08)
			K.kurz(fx, z, k.kier, if k.krytyk then 3 else 6, 1.1 * s, 12)
			K.wachlarz(fx, { KROPLA, GROT }, { p = p, ile = if k.krytyk then 2 else 8, R0 = 1.3 * s, R1 = 4 * s, czas = 0.42, w = 1.05 * s, blizej = 1.6, losowo = 0.14 })
			K.po(fx, 0.12, function()
				K.rozrzut(fx, { ZLAMANA, PIORO_M, PIORO_S, PIORO_C, GROT, ZLAMANA, KROPLA, PIORO_M }, { p = p, ile = if k.krytyk then 3 else 7, sila = 11, gora = 14, czas = 1.05, podloga = z.Y, w = s })
			end)
		end,
	}

	Efekty.WYGLADY.pomidor = K.naGlowieAlboPiersi(POMIDOR, {
		puls = 0.6, w = 0.72, gora = 0.7, tyl = 0.1, kiwa = 0.07, szczyt = 2.4, odpryski = { KROPLA, PIORO_S }, ile = 4,
		dodatki = function(b)
			local krople = { K.bryly(b, KROPLA), K.bryly(b, KROPLA) }
			return function(baza, wiek, puls, _, g)
				for i, rys in krople do
					local t = (wiek * (0.6 + 0.5 * puls) + i * 0.5) % 1
					local spada = math.max(0, t - 0.5) / 0.5
					rys(baza * CFrame.new((if i == 1 then -0.34 else 0.42) * g, (-0.1 - 1.7 * spada * spada) * g, 0.85 * g), 0.72 * g * math.min(1, t * 3) * (1 - K.gladko((spada - 0.7) / 0.3)))
				end
			end
		end,
	}, { w = 0.72 })

	-- stan: spowolnienie; strzałki przybijają stopy do limonkowej plamy, wróg ciągnie ją za sobą
	local PLAMA = K.przedmiot("plama_pod_stopami", { { "elipsa", 2.2, 0.16, 2, 0, 0, 0, LIMONKA_C }, { "elipsa", 1.96, 0.22, 1.76, 0, 0.01, 0, LIMONKA, neon = true }, { "elipsa", 0.8, 0.2, 0.7, 0.95, 0, 0.4, LIMONKA, neon = true } })
	local SZPILKI = { K.przedmiot("szpilka_morska", szpilka(MORSKI, MORSKI_C)), K.przedmiot("szpilka_czerwona", szpilka(CZERWIEN, CZERWIEN_C)), K.przedmiot("szpilka_sloneczna", szpilka(SLONCE, SLONCE_C)) }
	Efekty.WYGLADY.przyszpilony = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.6)
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		local plama, l = K.bryly(b, PLAMA), {}
		local R = K.cialo(aktor)
		local q = math.clamp(K.wzrostCelu(aktor) / 4.4, 0.9, 1.5)
		for i, a in { 196, 244, 296, 344 } do
			l[i] = { rys = K.bryly(b, SZPILKI[i % 3 + 1]), a = rad(a) }
		end
		function o:rysuj(cf)
			local e = K.kuKamerze(cf.Position)
			local puls = self.pulsy / 0.6
			plama(e * CFrame.new(0, 0.1, 0), (R + 0.3 * q) * K.sprezyscie(self.wiek / 0.3) * (1 + 0.1 * puls * math.sin(puls * 18)))
			for i, w in l do
				local t = self.wiek - 0.06 * i
				local spada = math.max(0, 1 - t / 0.12)
				local x, z = math.cos(w.a) * R, math.sin(w.a) * R * -0.9
				local drga = (0.24 * math.exp(math.max(0, t - 0.12) * -8) + 0.2 * puls) * math.sin(self.wiek * 46 + i)
				w.rys(e * CFrame.new(x, 0.05 + 5 * spada, z) * CFrame.Angles(0, 0, rad(-90 - 20 * math.cos(w.a)) + drga), if t > 0 then 1.5 * q else 0)
			end
		end
		function o:buch(cf)
			K.rozrzut(fx, { KROPLA }, { p = cf.Position + V(0, 0.4, 0), ile = 3, sila = 5, gora = 9, czas = 0.6, podloga = cf.Position.Y, w = 0.8 * q })
		end
		return o
	end
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	local K, Scenki = ScenkiWalki.narzedzia, ScenkiWalki.SCENKI
	uderzenieZGory(K, Scenki)
	zatrutaStrzala(K, Scenki, Efekty3D)
	skupienie(K, Scenki, Efekty3D)
	krokCienia(K, Scenki, Efekty3D)
	sidla(K, Scenki, Efekty3D)
	taniecCieni(K, Scenki, Efekty3D)
	ulewaStrzal(K, Scenki, Efekty3D)
end

return M
