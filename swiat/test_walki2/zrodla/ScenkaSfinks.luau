--[[
	ScenkaSfinks — umiejętności Kamiennego Sfinksa (Stone Sphinx) według arkuszy
	assets/refs/vfx_umiejetnosci/pustynia_stone_pounce.jpg i pustynia_crystal_gaze.jpg (D-326). Jedna umiejętność = jedna funkcja niżej.

	  uderzenie_z_gory  Stone Pounce  kamienne stopnie składają się w piramidkę, odlatują łukiem w niebo i wracają jako wielka lwia
	                                  łapa; na ziemi zostaje odcisk w złotej ramie, a na głowie kota przekrzywione nakrycie faraona
	  skupienie         Crystal Gaze  kryształki zlatują się w złoty amulet w kształcie oka, amulet się otwiera i omiata wroga trzema
	                                  pasami światła; potem luneta ze złotych pierścieni

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla k.s = 1.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	kamienny_sfinks = {
		uderzenie_z_gory = { styl = "skok", smuga = false, wysokosc = 4.5, wstrzas = 0.95, scenka = "lapa_z_nieba", stop = 0.1, nazwa = "Stone Pounce" },
		skupienie = { styl = "na_siebie", aura = "oko_krysztalu", scenka = "amulet_oko", odPrzodu = 50, nazwa = "Crystal Gaze", wyglady = { skupienie = "zlota_luneta" } },
	},
}
local rad = math.rad
local V = Vector3.new
-- barwy z arkuszy (kamień i złoto ciemniejsze: na ekranie jaśnieją)
local PIA, PIA_J, PIA_C = "#C27848", "#E0935E", "#874E34"
local TURK, TURK_J, TURK_C = "#1F8F8A", "#37B9AE", "#14605F"
local ZLOTO, ZLOTO_J, ZLOTO_C = "#FA8020", "#FFA03C", "#BC5418"
local CYJAN, CYJAN_J = "#36D6F2", "#B6F6FF"

------------------------------------------------------------------ STONE POUNCE
local function lapa(K, Scenki)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie

	-- wielka lwia łapa, spód w y = 0, palce ku widzowi, wyżej bransoleta i noga
	local l = { { "elipsa", 4.7, 3, 4.2, 0, 1.6, -0.2, PIA }, { "blok", 3.7, 1.7, 3.2, 0, 1.4, -0.3, PIA }, { "walec", 2.6, 3, 3, 0, 3.3, -0.5, PIA, 0, 0, 90 },
		{ "walec", 0.5, 3.7, 3.7, 0, 3.7, -0.5, ZLOTO_J, 0, 0, 90 }, { "walec", 1, 3.5, 3.5, 0, 4.4, -0.5, TURK, 0, 0, 90 }, { "walec", 0.5, 3.7, 3.7, 0, 5.1, -0.5, ZLOTO, 0, 0, 90 }, { "walec", 3.4, 2.9, 2.9, 0, 6.8, -0.5, PIA, 0, 0, 90 } }
	for i = 1, 4 do
		local x = (i - 2.5) * 1.14
		table.insert(l, { "elipsa", 1.3, 1.75, 2, x, 0.86, 1.6 - 0.14 * math.abs(x), PIA_J })
		table.insert(l, { "blok", 0.34, 0.8, 0.46, x, 0.36, 2.56 - 0.16 * math.abs(x), "#4B3A3A", -16, 0, 0 })
	end
	for i = -1, 1 do
		table.insert(l, { "blok", 0.5, 0.9, 0.5, i * 1.05, 4.4, 1.1 - 0.24 * math.abs(i), TURK_J, 0, i * 36, 0 })
	end
	local LAPA = K.przedmiot("lwia_lapa", l)

	-- obrys łapy na ziemi: cztery palce z tyłu, dwa niskie murki z przodu
	local PALEC = K.przedmiot("kamienny_palec", { { "blok", 1.36, 1.7, 1.2, 0, 0.8, 0, PIA }, { "blok", 1.06, 1.94, 0.94, 0, 0.8, 0, PIA_J } })
	local MUREK = K.przedmiot("niski_murek", { { "blok", 1.5, 0.74, 0.56, 0, 0.34, 0, PIA }, { "blok", 1.42, 0.2, 0.62, 0, 0.7, 0, PIA_J } })
	-- płyty podłogi, które odskakują od uderzenia
	local PLYTA = K.przedmiot("plyta_podlogi", { { "blok", 1.7, 1.7, 0.36, 0, 0.85, 0, PIA_J }, { "blok", 1.5, 0.11, 0.4, 0.08, 0.86, 0, PIA_C, 0, 0, 38 } })
	-- łuk z kamieni i piramidka
	local STOPNIE = { K.przedmiot("stopien_1", { { "blok", 3.6, 0.6, 3.6, 0, 0, 0, PIA } }), K.przedmiot("stopien_2", { { "blok", 2.8, 0.6, 2.8, 0, 0, 0, PIA_J } }), K.przedmiot("stopien_3", { { "blok", 2, 0.6, 2, 0, 0, 0, PIA } }),
		K.przedmiot("szczyt_piramidy", { { "blok", 1.7, 0.4, 1.7, 0, -0.1, 0, PIA_J }, { "blok", 1.1, 0.5, 1.1, 0, 0.3, 0, PIA_J }, { "blok", 0.55, 0.4, 0.55, 0, 0.68, 0, PIA_J } }) }
	local SWIATLO = K.przedmiot("swiatlo_piramidy", { { "blok", 1.5, 0.16, 1.5, 0, 0, 0, "#7FF3FF", neon = true }, { "blok", 1.9, 0.9, 1.9, 0, 0.36, 0, "#5FE6F5", neon = true, prz = 0.6 } })
	local KAMIEN = K.przedmiot("kamien_z_luku", { { "blok", 1.5, 1.4, 1.36, 0, 0, 0, PIA }, { "blok", 1.2, 1.56, 1.1, 0, 0, 0, PIA_J } })
	-- drobiazgi
	local KAMYK = K.przedmiot("kamienna_kostka", { { "blok", 0.86, 0.8, 0.8, 0, 0, 0, PIA }, { "blok", 0.66, 0.94, 0.64, 0, 0, 0, PIA_J } })
	local KAFEL = K.przedmiot("turkusowy_kafel", { { "blok", 0.9, 0.2, 0.9, 0, 0, 0, TURK_J }, { "blok", 0.6, 0.26, 0.6, 0, 0, 0, TURK } })
	local OBRECZ = K.przedmiot("kawalek_obreczy", K.luk({ R = 0.7, szer = 0.3, gr = 0.42, n = 4, od = 20, do_ = 180, barwy = { ZLOTO, ZLOTO_J } }))
	local KRYSZTALEK = K.przedmiot("cyjanowy_krysztalek", K.romb(0.95, 0.46, 0.3, CYJAN_J, CYJAN, 0.55))
	local KOLUMNA = K.przedmiot("glowica_kolumny", { { "walec", 1.2, 0.8, 0.8, 0, -0.3, 0, PIA_J, 0, 0, 90 }, { "blok", 1.2, 0.34, 1.2, 0, 0.44, 0, PIA } })

	-- ślad: kwadrat z popękanych płyt w złotej ramie, w środku odcisk łapy
	local slad = { { "blok", 5.8, 0.2, 5.8, 0, -0.02, 0, ZLOTO }, { "blok", 5.1, 0.24, 5.1, 0, 0, 0, PIA_J },
		{ "walec", 0.28, 2.1, 2.1, 0, 0, 0.75, PIA_C, 0, 0, 90 }, { "walec", 0.27, 1.5, 1.5, -0.72, 0, 1.06, PIA_C, 0, 0, 90 }, { "walec", 0.27, 1.5, 1.5, 0.72, 0, 1.06, PIA_C, 0, 0, 90 } }
	for _, q in { { -1.52, -0.36 }, { -0.56, -1.12 }, { 0.56, -1.12 }, { 1.52, -0.36 } } do
		table.insert(slad, { "walec", 0.28, 0.92, 0.92, q[1], 0, q[2], PIA_C, 0, 0, 90 })
	end
	for _, q in { { -1.9, 1.7, 1.3, 40 }, { 1.95, 1.5, 1.2, -50 }, { 0, -2.05, 1, 80 }, { -2, -1.5, 1.1, -30 }, { 2, -1.6, 1.1, 24 } } do
		table.insert(slad, { "blok", q[3], 0.27, 0.12, q[1], 0, q[2], PIA_C, 0, q[4], 0 })
	end
	local SLAD = K.przedmiot("odcisk_w_ramie", slad)

	-- pamiątka: przekrzywione nakrycie faraona w turkusowo-złote pasy
	local nemes = { { "elipsa", 2.9, 1.9, 2.4, 0, 0.3, -0.1, TURK }, { "blok", 2.7, 0.36, 0.5, 0, 0.2, 0.98, ZLOTO_J }, { "kula", 0.52, 0.52, 0.52, 0, 0.62, 1.2, ZLOTO_J } }
	for i = -1, 1 do
		table.insert(nemes, { "elipsa", 0.44, 1.98, 2.46, i * 0.78, 0.3, -0.08, ZLOTO, 0, 0, i * -16 })
	end
	for _, zn in { -1, 1 } do
		for i = 1, 3 do
			table.insert(nemes, { "blok", 0.76 + 0.07 * i, 0.46, 1.5, zn * (1.36 + 0.07 * i), 0.28 - 0.44 * i, 0.1, if i % 2 == 1 then TURK_J else ZLOTO, 0, 0, zn * 6 })
		end
	end
	local NEMES = K.przedmiot("nakrycie_faraona", nemes)

	local function plyty(fx, z: Vector3, R: number, s: number, ile: number)
		K.krag(fx, z, PLYTA, { ile = ile, R = R, od = 0, do_ = 360, czas = 0.6, w = s, rosnie = 0.05, znika = 0.18, losowo = 0.16, przed = 0.8, ruch = function(wiek, i)
			local t = math.min(wiek, 0.46)
			return 1 + 0.55 * wybicie(wiek / 0.36), (7.4 + (i % 3)) * t - 17 * t * t, CFrame.Angles(rad(28) + t * (3 + i % 3), 0, 0.3 * math.sin(i * 2.4)), 1
		end })
	end

	Scenki.lapa_z_nieba = {
		start = function(fx, k)
			local A, D, T = k.A, k.D, math.max(0.5, k.czas)
			local s = math.max(k.s, 1)
			local z0, z = A:cfZiemi().Position, D:cfZiemi().Position
			local h = K.wzrostCelu(D)
			local WYBICIE = T * 0.52
			-- stopnie piramidki spadają jeden na drugi, wierzchołek unosi się nad cyjanowym światłem
			local function podstawa(): CFrame
				return K.kuKamerze(z0 + (z - z0) * 0.5) * CFrame.new(0, 0, 1.6) * CFrame.Angles(0, rad(38), 0)
			end
			ruch(fx, WYBICIE + 0.1, function(b)
				local rys, blask = {}, K.bryly(b, SWIATLO)
				for i, q in STOPNIE do
					rys[i] = K.bryly(b, q)
				end
				return function(wiek)
					local c, u = podstawa(), wiek / WYBICIE
					local g = 0.92 * s * (1 - gladko((wiek - WYBICIE) / 0.1))
					for i, f in rys do
						local t = math.clamp((u - 0.05 - 0.16 * (i - 1)) / 0.22, 0, 1)
						local lewituje = if i == 4 then 0.75 * gladko((u - 0.74) / 0.2) + 0.06 * math.sin(wiek * 20) else 0
						f(c * CFrame.new(0, ((i - 0.5) * 0.6 + 3.4 * (1 - t * t) + lewituje) * g, 0) * CFrame.Angles(0, 1.2 * (1 - t), 0), if t <= 0 then 0 else g)
					end
					blask(c * CFrame.new(0, 1.86 * g, 0), g * gladko((u - 0.72) / 0.16))
				end
			end)
			-- kamienie lecą wysokim łukiem w niebo nad cel, za nimi cyjanowa smuga
			po(fx, WYBICIE - 0.04, function()
				local LECI = math.max(0.22, T - WYBICIE - 0.14)
				local od, do_ = podstawa().Position + V(0, 1.6, 0), z + V(0, h + 9, 0)
				local function tor(x: number): Vector3
					local u = math.clamp(x, 0, 1)
					return od + (do_ - od) * u + V(0, 3.4 * math.sin(math.pi * u), 0)
				end
				ruch(fx, LECI, function(b)
					local kam = {}
					for i = 1, 6 do
						kam[i] = K.bryly(b, KAMIEN)
					end
					return function(wiek, u)
						for i, rys in kam do
							local x = u * 1.5 - 0.1 * (i - 1)
							rys(CFrame.new(tor(x)) * CFrame.Angles(wiek * 9 + i, i, wiek * 6), s * (1.16 - 0.11 * i) * math.clamp(x * 12, 0, 1) * (if x > 1 then 0 else 1))
						end
					end
				end)
				K.wstega(fx, { czas = LECI, n = 9, ksztalt = "elipsa", neon = true, barwy = { K.naNeon("#7FF3FF"), K.naNeon("#46DDF2") }, tor = function(q, _, u)
					return tor((u * 1.5 - 0.1) * 1 - q * 0.62)
				end, szer = function(q, _, u)
					return if u * 1.5 - 0.1 - q * 0.62 > 0 then 0.5 * (1 - q) * (1 - gladko((u - 0.8) / 0.2)) else 0
				end })
			end)
			-- łapa spada dokładnie w chwili trafienia i odskakuje w górę jak stempel; przy pudle ląduje za kotem
			local w = math.max(1.02 * s, (K.cialo(D) + 0.7) / 2.1)
			local za = z + k.kier * 3.6 - K.przodKamery(z) * 2.4
			K.spada(fx, LAPA, { przed = T, cel = if k.unik then za else z + V(0, h * 0.84, 0), wys = 13, lot = 0.2, stoi = if k.unik then 0.3 elseif k.krytyk then 0.1 else 0.15, znika = 0.26, w = w, zgniot = 0.26, odskok = true })
			if k.unik then
				po(fx, T, function()
					plyty(fx, za, 2.4, 0.9, 6)
					K.pokaz(fx, SLAD, { czas = 1.1, w = 0.72, rosnie = 0.05, znika = 0.24, cf = K.kuKamerze(za) * CFrame.new(0, 0.08, 0) })
				end)
			end
		end,
		trafienie = function(fx, k)
			local D = k.D
			local s, p, z = math.max(k.s, 1), k.punkt, k.ziemia
			local h = K.wzrostCelu(D)
			local R = math.max(2 * s, K.cialo(D) + 0.8)
			K.blysk(fx, D, K.hex(PIA_J), 0.1)
			plyty(fx, z, R + 0.3, 1.05 * s, if k.krytyk then 6 else 8)
			-- obrys wielkiej łapy wyrasta wokół kota: palce z tyłu, murki z przodu
			po(fx, if k.krytyk then 0.3 else 0.2, function()
				local czas = if k.konczy then 0.5 else 0.85
				K.krag(fx, z, PALEC, { ile = 4, R = R + 0.7, od = 34, do_ = 146, czas = czas, w = 1.12 * s, rosnie = 0.13, znika = 0.16, losowo = 0.04, kolejno = 0.06 })
				K.krag(fx, z, MUREK, { ile = 3, R = R + 0.5, od = 200, do_ = 248, czas = czas, w = 0.94 * s, rosnie = 0.13, znika = 0.16, losowo = 0 })
				K.krag(fx, z, MUREK, { ile = 3, R = R + 0.5, od = 292, do_ = 340, czas = czas, w = 0.94 * s, rosnie = 0.13, znika = 0.16, losowo = 0 })
			end)
			po(fx, if k.krytyk then 0.4 else 0.12, function()
				K.rozrzut(fx, { KAMYK, KAFEL, OBRECZ, KRYSZTALEK, KAMYK, KOLUMNA, KRYSZTALEK }, { p = V(p.X, z.Y + h * 0.6, p.Z), ile = if k.krytyk then 5 else 7, sila = 11, gora = 14, czas = 1, podloga = z.Y, w = 0.95 * s })
			end)
			po(fx, if k.konczy then 0.3 else 0.5, function()
				K.pokaz(fx, SLAD, { czas = 1.3, w = math.max(s, (R + 0.9) / 2.9), rosnie = 0.16, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.07, 0) })
			end)
			-- pamiątka spada kotu na głowę
			local kosc = D.model and D.model:FindFirstChild("Head")
			local q = math.clamp(h / 4.4, 1, 1.9)
			po(fx, 0.36, function()
				K.pokaz(fx, NEMES, { czas = 1.35, w = 0.72 * q, rosnie = 0.12, znika = 0.2, ruch = function(wiek)
					local gora = if kosc and kosc:IsA("BasePart") then kosc.CFrame.Position + kosc.CFrame.UpVector * 0.8 else D:cfZiemi().Position + V(0, h * 0.86, 0)
					local spada = math.min(1, wiek / 0.16)
					local t = math.max(0, wiek - 0.16)
					local _, zn = K.ukladCiosu(gora, k.kier)
					return K.kuKamerze(gora) * CFrame.new(0, 1.8 * (1 - spada * spada), 0) * CFrame.Angles(0, -0.95 * zn, 0) * CFrame.Angles(0, 0, rad(-9 * zn) + 0.2 * math.exp(t * -5) * math.sin(t * 22)), 1, 1 - 0.2 * math.exp(t * -10) * math.cos(t * 26) * spada
				end })
			end)
		end,
	}
end

------------------------------------------------------------------ CRYSTAL GAZE
local function amulet(K, Scenki, Efekty)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie
	local KRYSZ, KRYSZ_J, KRYSZ_C = "#28C4EC", "#A6F3FF", "#1C86C8"

	-- amulet w kształcie migdała: górna i dolna złota połówka, sztabki jak korona, okrągły kryształ, zawijas pod spodem
	local PROMIEN, ODLEGLOSC = 3.7, 1.85 -- promień łuku i o ile niżej ma środek
	local gora = K.razem({ K.luk({ R = PROMIEN, szer = 0.66, gr = 0.7, n = 7, od = 31, do_ = 149, barwy = { ZLOTO, ZLOTO_J } }), 0, -ODLEGLOSC, 0 }, { K.luk({ R = PROMIEN - 0.42, szer = 0.24, gr = 0.8, n = 7, od = 33, do_ = 147, barwy = { ZLOTO_C } }), 0, -ODLEGLOSC, 0 })
	local GORA, DOL = K.przedmiot("gorna_polowka", gora), K.przedmiot("dolna_polowka", K.razem({ gora, 0, 0, 0, 0, 0, 180 }))
	local sztabki = {}
	for i = -2, 2 do
		local a = rad(90 - i * 19)
		table.insert(sztabki, { "blok", 0.62, 1.9 - 0.24 * math.abs(i), 0.6, math.cos(a) * 4.9, math.sin(a) * 4.9 - ODLEGLOSC, 0, if i % 2 == 0 then ZLOTO_J else ZLOTO, 0, 0, -i * 19 })
	end
	local SZTABKI = K.przedmiot("sztabki_korony", sztabki)
	local krysztal = K.razem({ { { "kula", 2.3, 2.3, 2.3, 0, 0, 0, KRYSZ } } }, { K.heks(1.12, 1.5, KRYSZ), 0, 0, 0, 0, 0, 15 }, { K.heks(0.74, 2.1, KRYSZ_J), 0.06, 0.08, 0 }, { { { "blok", 0.5, 0.3, 2.3, -0.34, 0.46, 0, "#FFFFFF", 0, 0, 30 }, { "elipsa", 1.5, 0.5, 1.2, 0.1, -0.84, 0.4, KRYSZ_C } } })
	local KRYSZTAL = K.przedmiot("okragly_krysztal", krysztal)
	local OPRAWA = K.przedmiot("oprawa_krysztalu", { { "walec", 0.5, 3, 3, 0, 0, -0.4, ZLOTO, 0, 90, 0 }, { "walec", 0.56, 2.6, 2.6, 0, 0, -0.38, ZLOTO_C, 0, 90, 0 } })
	local ZAWIJAS = K.przedmiot("zawijas_amuletu", K.sznur({ { -1.9, -1.5, 0.34 }, { -2.2, -2.2, 0.34 }, { -1.5, -2.6, 0.34 }, { -0.5, -2.4, 0.34 }, { 0.6, -2.9, 0.34 }, { 1.6, -2.7, 0.32 }, { 1.9, -2, 0.3 }, { 1.4, -1.9, 0.26 } }, 0.4, 0.3, 0, { ZLOTO }, 2.9))

	-- kryształki lecące z pędem, pas światła (czubek w +Y przy krysztale), złoty pierścień na ziemi, mozaika
	local LECACY = K.przedmiot("lecacy_krysztalek", K.razem({ K.romb(1.5, 0.66, 0.44, KRYSZ_J, KRYSZ, 0.5) }))
	local PAS = K.przedmiot("pas_swiatla", { { "klin", 0.1, 1, 0.1, -0.05, -0.5, 0, "#55E4F8", 0, 90, 0, neon = true, prz = 0.35 }, { "klin", 0.1, 1, 0.1, 0.05, -0.5, 0, "#55E4F8", 0, -90, 0, neon = true, prz = 0.35 } })
	local pierscien = K.luk({ R = 1, szer = 0.15, gr = 0.1, n = 14, barwy = { ZLOTO, ZLOTO_J } })
	local PIERSCIEN = K.przedmiot("zloty_pierscien", pierscien)
	local OCZKO = K.przedmiot("krysztal_w_oprawie", { { "walec", 0.4, 1.3, 1.3, 0, 0, 0, ZLOTO_J, 0, 0, 90 }, { "kula", 0.9, 0.9, 0.9, 0, 0.26, 0, KRYSZ }, { "blok", 0.5, 0.5, 0.5, 0, 0.44, 0, KRYSZ_J, 20, 40, 0 } })
	-- mozaika w kształcie migdała: dwa rzędy płytek na dwóch łukach
	local mozaika, BARWY = {}, { ZLOTO, TURK_C, CYJAN, TURK, ZLOTO_J }
	for _, zn in { 1, -1 } do
		for j, R in { 4.2 } do
			local ile, pol = 9, 54
			for i = 1, ile do
				local a = 90 + pol * ((i - 0.5) / ile * 2 - 1)
				table.insert(mozaika, { "blok", 2 * R * math.sin(rad(pol / ile)) * 0.95, 0.2, 1.06, math.cos(rad(a)) * R, 0, zn * (math.sin(rad(a)) * R - 2.3), BARWY[(i + zn) % #BARWY + 1], 0, zn * (a - 90), 0 })
			end
		end
	end
	local MOZAIKA = K.przedmiot("mozaika_oko", mozaika)
	local PACIOREK = K.przedmiot("zloty_paciorek", { { "walec", 0.44, 0.7, 0.7, 0, 0, 0, ZLOTO_J, 0, 90, 0 }, { "walec", 0.5, 0.34, 0.34, 0, 0, 0, ZLOTO_C, 0, 90, 0 } })
	local KAFEL = K.przedmiot("morski_kafel", { { "blok", 0.9, 0.2, 0.9, 0, 0, 0, TURK }, { "blok", 0.6, 0.26, 0.6, 0, 0, 0, TURK_C } })

	-- amulet wisi przed piersią Sfinksa (kamera stoi wtedy na wprost potwora)
	local function miejsce(k): CFrame
		local A = k.A
		return K.kuKamerze(A:cfZiemi().Position + k.kier * (A.wpis.glebokosc * 0.5 + 0.2) + V(0, A.wpis.wysokosc * 0.4, 0)) * CFrame.new(0, 0, 0.6)
	end

	Scenki.amulet_oko = {
		start = function(fx, k)
			local T = math.max(0.35, k.czas)
			-- kryształki nadlatują z lewej i z prawej po łukach
			ruch(fx, T, function(b)
				local l = {}
				for i = 1, 8 do
					l[i] = { K.bryly(b, LECACY), if i % 2 == 0 then 1 else -1, 0.1 * (i - 1) / 2, K.r(-1.6, 1.8), K.r(0.8, 1.15) }
				end
				return function(wiek)
					local c = miejsce(k)
					for _, q in l do
						local u = math.clamp((wiek / T - q[3]) / 0.56, 0, 1)
						local x, y = q[2] * 6.4 * (1 - u ^ 1.6), q[4] * (1 - u) + 1.5 * math.sin(u * math.pi) * (if q[4] > 0 then 1 else -1)
						local dx, dy = q[2] * -10 * u ^ 0.6, q[4] * -1 + 4.7 * math.cos(u * math.pi) * (if q[4] > 0 then 1 else -1)
						q[1](c * CFrame.new(x, y, 0.4) * CFrame.Angles(0, 0, math.atan2(dy, dx) - math.pi / 2), q[5] * math.min(1, u * 8) * (if u >= 1 then 0 else 1 - 0.4 * u))
					end
				end
			end)
			-- zamknięty amulet rośnie i drży, kryształ w środku nabiera wielkości
			ruch(fx, T + 0.02, function(b)
				local g1, d1, kr, op, zw = K.bryly(b, GORA), K.bryly(b, DOL), K.bryly(b, KRYSZTAL), K.bryly(b, OPRAWA), K.bryly(b, ZAWIJAS)
				return function(wiek)
					local c, u = miejsce(k), wiek / T
					local g = 0.64 * sprezyscie((u - 0.08) / 0.34)
					c *= CFrame.new(0, 0.12 * math.sin(wiek * 8), 0) * CFrame.Angles(0, 0, 0.04 * math.sin(wiek * 46) * gladko((u - 0.6) / 0.3))
					local mruga = 1 - 0.62 * gladko(1 - math.abs(u - 0.62) / 0.14)
					g1(c, g, mruga)
					d1(c, g, mruga)
					op(c, g * gladko((u - 0.14) / 0.2), mruga)
					kr(c * CFrame.Angles(0, 0, wiek * 1.2), g * 0.96 * gladko((u - 0.2) / 0.5) * mruga)
					zw(c, g * gladko((u - 0.3) / 0.2))
				end
			end)
		end,
		aura = function(fx, k)
			local A, z = k.A, k.ziemia
			K.blysk(fx, A, K.hex(KRYSZ_J), 0.12)
			local OTW, STOI = 0.14, 0.86
			-- amulet otwiera się, sztabki wyskakują jak korona, trzy pasy światła omiatają wroga
			ruch(fx, STOI + 0.2, function(b)
				local g1, d1, szt, kr, pasy = K.bryly(b, GORA), K.bryly(b, DOL), K.bryly(b, SZTABKI), K.bryly(b, KRYSZTAL), {}
				for i = 1, 3 do
					pasy[i] = {}
					for j = 1, 4 do -- szeroki błękitny pas i jaśniejszy środek
						pasy[i][j] = b("klin", K.naNeon(if j <= 2 then "#19C8F0" else "#C4F8FF"), Enum.Material.Neon)
					end
				end
				return function(wiek)
					local c = miejsce(k)
					local _, zn = K.ukladCiosu(c.Position, k.kier)
					local otw = sprezyscie(wiek / OTW) * (1 - gladko((wiek - STOI) / 0.12))
					local g = 0.64 * (1 - gladko((wiek - STOI - 0.06) / 0.14))
					g1(c * CFrame.new(0, 0.8 * otw * g, 0), g)
					d1(c * CFrame.new(0, -0.8 * otw * g, 0), g)
					szt(c * CFrame.new(0, (0.8 * otw - 1.5 * (1 - math.min(otw, 1))) * g, -0.1), g * math.min(1, otw * 1.4))
					kr(c * CFrame.new(0, 0, 0.5) * CFrame.Angles(0, 0, wiek * 2.2), g * (1.12 + 0.08 * math.sin(wiek * 24)))
					local swieci = gladko((wiek - 0.08) / 0.1) * (1 - gladko((wiek - STOI + 0.12) / 0.14))
					for i, kliny in pasy do
						-- pas: dwa trójkąty prostokątne, czubek przy krysztale, szeroki koniec przy wrogu
						local dl, szer = 3.7 * wybicie((wiek - 0.08) / 0.16), (if i == 2 then 2.6 else 1.8) * swieci
						local kat = 90 + 16 + (i - 2) * 36 + 7 * math.sin(wiek * 5.5 - 1.2) -- od pionu ku stronie wroga i w dół
						local os = c * CFrame.new(0, 0, 0.9) * CFrame.Angles(0, 0, rad(kat * zn * -1))
						for j, czesc in kliny do
							local bok = if j % 2 == 1 then -1 else 1
							local sz = if j <= 2 then szer else szer * 0.5
							-- klin zwęża się ku górze, więc stoi do góry nogami: czubek przy krysztale, szeroki koniec u wroga
							K.ust(czesc, if szer > 0.05 and dl > 0.2 then V(if j <= 2 then 0.12 else 0.2, dl, sz / 2) else Vector3.zero, os * CFrame.new(bok * sz / 4, dl / 2 + 0.6, 0) * CFrame.Angles(math.pi, 0, 0) * CFrame.Angles(0, rad(-90 * bok), 0), 0.12)
						end
					end
				end
			end)
			-- na ziemi układa się mozaika w kształcie oka, wokół Sfinksa krąży złoty pierścień z trzema kryształami
			local R = math.min(K.promienPostaci(A), 5)
			K.pokaz(fx, MOZAIKA, { czas = 1.3, w = R / 3.4, rosnie = 0.2, znika = 0.3, ruch = function(wiek)
				return K.kuKamerze(z) * CFrame.new(0, 0.09, 0), 1, nil, function(i)
					return sprezyscie((wiek - 0.012 * i) / 0.16)
				end
			end })
			po(fx, 0.1, function()
				ruch(fx, 0.95, function(b)
					local pier, oczka = K.bryly(b, PIERSCIEN), {}
					for i = 1, 3 do
						oczka[i] = K.bryly(b, OCZKO)
					end
					return function(wiek, u)
						local c = K.kuKamerze(z) * CFrame.new(0, 0.7 + 3.4 * gladko(u * 1.1), 0)
						local Rp = R * 1.04 * (1 - 0.16 * u)
						local g = sprezyscie(wiek / 0.16) * (1 - gladko((u - 0.82) / 0.18))
						pier(c * CFrame.Angles(rad(90), 0, 0) * CFrame.Angles(0, 0, wiek * 1.4), Rp * g)
						for i, rys in oczka do
							local a = wiek * 2.4 + i * 2.094
							rys(c * CFrame.new(math.cos(a) * Rp * g, 0.1, math.sin(a) * Rp * g), 1.05 * g)
						end
					end
				end)
			end)
			po(fx, STOI + 0.04, function()
				K.rozrzut(fx, { LECACY, PACIOREK, KAFEL, LECACY, PACIOREK }, { p = miejsce(k).Position, ile = 8, sila = 8, gora = 8, czas = 0.8, podloga = z.Y, w = 0.9 })
			end)
		end,
	}

	-- stan: skupienie = luneta z trzech złotych pierścieni, wysuwa się ku wrogowi; w ostatnim kryształ
	local PIERSC_L = K.przedmiot("pierscien_lunety", K.luk({ R = 1, szer = 0.34, gr = 0.44, n = 8, barwy = { ZLOTO, ZLOTO_J } }))
	local SOCZEWKA = K.przedmiot("soczewka", { { "kula", 1.5, 1.5, 1.5, 0, 0, 0, KRYSZ }, { "blok", 0.8, 0.8, 1.5, 0, 0, 0, KRYSZ_J, 0, 0, 30 }, { "blok", 0.34, 0.24, 1.6, -0.24, 0.3, 0, "#FFFFFF", 0, 0, 30 } })
	Efekty.WYGLADY.zlota_luneta = function(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.5)
		local function b(ks: string, kolor: Color3, mat: Enum.Material?): BasePart
			return o:bryla(ks, kolor, mat)
		end
		local l, szklo = { K.bryly(b, PIERSC_L), K.bryly(b, PIERSC_L), K.bryly(b, PIERSC_L) }, K.bryly(b, SOCZEWKA)
		function o:rysuj(cf)
			local oczy = K.punktA(aktor, "Pocisk", 0.75)
			local c, zn = K.ukladCiosu(oczy, cf.LookVector)
			local puls = self.pulsy / 0.5
			local g = sprezyscie(self.wiek / 0.3)
			-- pierścienie wysuwają się ku wrogowi i wracają, jakby Sfinks ustawiał ostrość
			local krok = 0.62 + 0.3 * math.sin(self.wiek * 2.1) + 0.5 * puls
			for i, rys in l do
				rys(c * CFrame.new(zn * (0.7 + krok * i), 0.05, 1.1) * CFrame.Angles(0, rad(48 * zn), 0) * CFrame.Angles(0, 0, self.wiek * (if i % 2 == 0 then 0.6 else -0.6)), (0.56 + 0.13 * i) * g)
			end
			szklo(c * CFrame.new(zn * (0.7 + krok * 3), 0.05, 1.1) * CFrame.Angles(0, rad(48 * zn), 0), 0.82 * g)
		end
		function o:buch(cf)
			K.rozrzut(fx, { LECACY, PACIOREK }, { p = K.punktA(aktor, "Pocisk", 0.75), ile = 5, sila = 5, gora = 8, czas = 0.7, podloga = cf.Position.Y, w = 1 })
		end
		return o
	end
end

function M.zarejestruj(Efekty3D, ScenkiWalki)
	local K, Scenki = ScenkiWalki.narzedzia, ScenkiWalki.SCENKI
	lapa(K, Scenki)
	amulet(K, Scenki, Efekty3D)
end

return M
