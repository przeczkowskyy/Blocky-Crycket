--[[
	ScenkaTroll — „Trunk Slam” Leśnego Trolla według arkusza assets/refs/vfx_umiejetnosci/las_trunk_slam.jpg (D-326).

	Przebieg: wokół maczugi krążą płaty kory i jesienne liście → zamach ciągnie za sobą łuk z kory → z nieba spada wielki
	pień i stempluje kota po głowie → na ziemi zostaje odbicie słojów w wieńcu z połamanej kory, lecą drzazgi, żołędzie
	i grzybki → kot kończy z ptasim gniazdem na głowie (status STUN).

	Kształty: ScenkiWalki.narzedzia („KLOCKI DO ARKUSZY”); wszystko w czasie sceny. Wymiary w studach dla kota (k.s = 1).
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
M.WPISY = {
	lesny_troll = {
		ogluszajace_uderzenie = { styl = "wrecz", wstrzas = 0.9, kamera = "zaBroniacym", scenka = "wielki_pien", stop = 0.1, nazwa = "Cios pniem", wyglady = { ogluszenie = "gniazdo" } },
	},
}
local rad = math.rad

local function zbuduj(K, Scenki, Efekty)
	local V = Vector3.new
	local ruch, po, r = K.ruch, K.po, K.r
	local gladko, wybicie = K.gladko, K.wybicie
	-- barwy z arkusza
	local KORA, KORA_CIEMNA, KORA_JASNA, RDZEN = "#8C5230", "#6E3D22", "#AA6A3C", "#4A2816"
	local MIOD, MIOD_CIEMNY = "#F2A24C", "#C96F2E"
	local KREM, SLOJ = "#FFE7B8", "#E58F3C"
	local GALAZ, GALAZ_JASNA = "#7A4B2C", "#A9713F"
	local MECH, MECH_CIEMNY = "#6DAA3C", "#477F30"

	------------------------------------------------------------------ przedmioty
	local function sloje(R: number, gr: number, krok: number)
		return K.krazki({ { R, KREM }, { R * 0.83, SLOJ }, { R * 0.67, KREM }, { R * 0.5, SLOJ }, { R * 0.34, KREM }, { R * 0.17, SLOJ } }, gr, krok)
	end

	-- wielki pień: oś ku widzowi, słoje z przodu
	local pien = { { "walec", 3.4, 3.5, 3.5, 0, 0, 0, RDZEN, 0, 90, 0 } }
	for i = 0, 8 do
		local kat = i * 40
		table.insert(pien, { "blok", 0.5, 1.36, 3.35 + (i % 3) * 0.28, math.cos(rad(kat)) * 1.76, math.sin(rad(kat)) * 1.76, (i % 2) * -0.18, ({ KORA, KORA_CIEMNA, KORA_JASNA })[i % 3 + 1], 0, 0, kat })
	end
	local PIEN = K.przedmiot("pien", K.razem({ pien }, { sloje(1.62, 0.2, 0.07), 0, 0, 1.7 }))

	-- płaty kory do wieńca wokół kota: podstawa w y = 0
	local KORA_A = K.przedmiot("kora_a", { { "blok", 1.25, 1.7, 0.44, 0, 0.7, 0, KORA_CIEMNA }, { "klin", 0.44, 0.95, 1.25, 0, 2.02, 0, KORA_CIEMNA, 0, 90, 0 }, { "blok", 0.5, 2.2, 0.3, 0.3, 0.9, 0.2, KORA_JASNA } })
	local KORA_B = K.przedmiot("kora_b", { { "blok", 1.05, 1.3, 0.42, 0, 0.5, 0, KORA }, { "klin", 0.42, 0.85, 1.05, 0, 1.57, 0, KORA, 0, -90, 0 } })

	-- odbicie słojów na ziemi (płasko), pęknięcia i kępki mchu na brzegu
	local ODBICIE = K.przedmiot("odbicie", K.razem({ { { "walec", 0.2, 6.5, 6.5, 0, 0, 0, KORA_CIEMNA, 0, 90, 0 } }, 0, 0, 0, -90 }, { sloje(3, 0.3, 0.045), 0, 0, 0, -90 }))
	local pekniecia, mech = {}, {}
	for i, q in { { 20, 1.5 }, { 95, 1.1 }, { 160, 1.7 }, { 232, 1.3 }, { 300, 1.6 } } do
		local a = rad(q[1])
		local R = 3.15 - q[2] / 2
		table.insert(pekniecia, { "klin", 0.62, 0.42, q[2], math.cos(a) * R, 0, math.sin(a) * R * -1, "#4A2218", 0, q[1] + 90, 90 })
	end
	for _, q in { { 40, 1 }, { 130, 1.2 }, { 205, 0.9 }, { 330, 1.15 } } do
		local a = rad(q[1])
		table.insert(mech, { { { "blok", 0.7, 0.5, 0.6, 0, 0.2, 0, MECH, 0, 20, 0 }, { "blok", 0.5, 0.4, 0.5, 0.42, 0.12, 0.25, MECH_CIEMNY, 0, -15, 0 } }, math.cos(a) * 3.2, 0, math.sin(a) * -3.2, 0, 0, 0, q[2] })
	end
	local PEKNIECIA = K.przedmiot("pekniecia", pekniecia)
	local KEPKI = K.przedmiot("kepki", K.razem(table.unpack(mech)))

	-- drzazgi i drobiazgi
	local DRZAZGA = K.przedmiot("drzazga", { { "blok", 0.62, 1.3, 0.42, 0, 0.6, 0, MIOD }, { "klin", 0.42, 0.9, 0.62, 0, 1.7, 0, MIOD_CIEMNY, 0, 90, 0 } })
	local DRZAZGA2 = K.przedmiot("drzazga2", { { "blok", 0.5, 1, 0.38, 0, 0.45, 0, MIOD_CIEMNY }, { "klin", 0.38, 0.7, 0.5, 0, 1.3, 0, MIOD, 0, -90, 0 } })
	local ZOLADZ = K.przedmiot("zoladz", { { "elipsa", 0.62, 0.78, 0.62, 0, -0.08, 0, "#DE9440" }, { "elipsa", 0.76, 0.42, 0.76, 0, 0.24, 0, KORA }, { "blok", 0.13, 0.24, 0.13, 0, 0.5, 0, KORA_CIEMNA } })
	local GRZYBEK = K.przedmiot("grzybek", { { "elipsa", 0.34, 0.7, 0.34, 0, -0.18, 0, "#F6E8CC" }, { "elipsa", 0.98, 0.62, 0.98, 0, 0.2, 0, "#DB2F2B" }, { "elipsa", 0.26, 0.2, 0.12, -0.16, 0.3, 0.42, "#FFF6E6" }, { "elipsa", 0.17, 0.15, 0.12, 0.24, 0.18, 0.44, "#FFF6E6" } })
	local PLASTER = K.przedmiot("plaster", K.razem({ { { "walec", 0.3, 1.24, 1.24, 0, 0, 0, KORA, 0, 90, 0 } } }, { K.krazki({ { 0.52, KREM }, { 0.36, SLOJ }, { 0.2, KREM } }, 0.34, 0.04) }))
	local PLAT = K.przedmiot("plat", { { "blok", 0.95, 0.55, 0.24, 0, 0, 0, KORA }, { "klin", 0.24, 0.5, 0.55, 0.7, 0, 0, KORA_CIEMNA, 0, 90, 90 } })
	local LISC = K.przedmiot("lisc", { { "elipsa", 0.62, 0.42, 0.1, 0, 0, 0, "#F2A12C" }, { "blok", 0.34, 0.07, 0.07, -0.42, 0, 0, "#B8641C" } })

	-- łuk zamachu: płaty kory jak dachówki, od środka żarząca się krawędź; promień 6, kąty od tyłu (−150°) do przodu (32°)
	local LUK = 9
	local zamach = {}
	for i = 1, LUK do
		local s = (i - 0.5) / LUK
		local kat = -150 + 182 * s
		local w = 0.6 + 1.05 * math.sin(math.pi * s ^ 0.8) ^ 0.8
		table.insert(zamach, { "blok", w, 2.55, 0.5, math.cos(rad(kat)) * (6 - w / 2), math.sin(rad(kat)) * (6 - w / 2), 0, ({ KORA, KORA_CIEMNA, KORA_JASNA })[i % 3 + 1], 0, 0, kat + 9 })
	end
	for i = 1, LUK do
		local s = (i - 0.5) / LUK
		local kat = -150 + 182 * s
		local w = 0.6 + 1.05 * math.sin(math.pi * s ^ 0.8) ^ 0.8
		table.insert(zamach, { "blok", 0.25 + 0.5 * math.sin(math.pi * s), 1.9, 0.34, math.cos(rad(kat)) * (5.8 - w), math.sin(rad(kat)) * (5.8 - w), 0, "#FFB53C", 0, 0, kat, neon = true })
	end
	local ZAMACH = K.przedmiot("zamach", zamach)

	-- gniazdo na głowę: miska z gałązek, trzy nakrapiane jajka osobno (kiwają się), piórko nad nimi
	local gniazdo = { { "elipsa", 2.05, 1, 1.9, 0, 0, 0, "#4A2B1C" } }
	for i, q in { { 0, -0.12, 0.98, 1.9, 8, 0 }, { -0.35, 0.16, 0.9, 1.5, -20, 1 }, { 0.42, 0.12, 0.88, 1.5, 26, 1 }, { 0.05, 0.34, 0.8, 1.75, -6, 0 }, { -0.92, 0.12, 0.3, 1.4, 60, 1 }, { 0.92, 0.16, 0.3, 1.4, -56, 0 }, { -0.7, -0.2, 0.66, 1.3, 32, 0 }, { 0.66, -0.24, 0.7, 1.3, -30, 1 } } do
		table.insert(gniazdo, { "blok", q[4], 0.2, 0.2, q[1], q[2], q[3], if q[6] == 1 then GALAZ_JASNA else GALAZ, 0, if math.abs(q[1]) > 0.9 then 60 * -math.sign(q[1]) else 0, q[5] })
	end
	local GNIAZDO = K.przedmiot("gniazdo", gniazdo)
	-- cętki na skos i różnej wielkości: jedna czy dwie na środku wyglądały jak oczy
	local JAJKO = K.przedmiot("jajko", { { "elipsa", 0.64, 0.86, 0.6, 0, 0, 0, "#EBCF9C" }, { "elipsa", 0.17, 0.14, 0.1, -0.15, 0.2, 0.22, "#A67C4B" }, { "elipsa", 0.12, 0.11, 0.1, 0.13, 0.27, 0.19, "#A67C4B" }, { "elipsa", 0.13, 0.12, 0.1, 0.1, -0.02, 0.28, "#A67C4B" }, { "elipsa", 0.1, 0.12, 0.1, -0.12, -0.1, 0.26, "#A67C4B" } })
	local PIORKO = K.przedmiot("piorko", { { "elipsa", 1, 0.34, 0.09, 0, 0, 0, "#EDE0C8" }, { "elipsa", 0.62, 0.2, 0.11, 0.1, 0.05, 0, "#FFF8E8" }, { "blok", 0.5, 0.06, 0.06, -0.62, -0.05, 0, "#B59A78", 0, 0, 12 } })

	------------------------------------------------------------------ scenka
	Scenki.wielki_pien = {
		-- zamach: kora i liście krążą wokół maczugi, łuk z kory, a z góry leci pień (trafia dokładnie w chwili trafienia)
		start = function(fx, k)
			local A, s = k.A, k.s
			local T = math.max(0.2, k.czas)
			ruch(fx, T - 0.1, function(b)
				local l = {}
				for i = 1, 7 do
					l[i] = { rys = K.bryly(b, if i % 2 == 0 then LISC else PLAT), a = i * 0.898, R = r(2.1, 2.7) }
				end
				return function(wiek, u)
					local c = K.kuKamerze(K.punktA(A, "Bron", 0.8))
					for _, o in l do
						local R = o.R * (1 - 0.5 * u * u)
						local a = o.a + wiek * 6.5
						o.rys(c * CFrame.new(math.cos(a) * R, math.sin(a) * R, 0.6 * math.sin(a * 2)) * CFrame.Angles(0, 0, a + 1.57), 1.25 * math.min(1, u * 6) * (1 - gladko((u - 0.86) / 0.14)))
					end
				end
			end)
			local ZAM, GASNIE = 0.2, 0.24
			po(fx, math.max(0, k.czas - ZAM), function()
				local cf = K.srodekZamachu(A, k.kier)
				local dal = (k.D:cfZiemi().Position - A:cfZiemi().Position).Magnitude
				local w = math.clamp(dal * 0.55 + 2.6, 5, 7.6) / 6
				local stoi: CFrame? = nil
				K.pokaz(fx, ZAMACH, { czas = ZAM + GASNIE, rosnie = 0, znika = 0, ruch = function(wiek)
					local glowa = 1.05 * (1 - (1 - math.min(wiek / ZAM, 1)) ^ 2)
					local ogon = 1.15 * gladko((wiek - ZAM * 0.6) / (GASNIE + ZAM * 0.4))
					if wiek >= ZAM and not stoi then
						stoi = cf()
					end
					return stoi or cf(), w, nil, function(i)
						local x = ((i - 1) % LUK + 0.5) / LUK
						return math.clamp((glowa - x) * 8, 0, 1) * math.clamp((x - ogon) * 6 + 0.2, 0, 1)
					end
				end })
			end)
			if k.unik then
				-- pudło: pień wbija się w ziemię tam, gdzie kot stał przed chwilą
				local z = k.ziemia
				K.spada(fx, PIEN, { przed = k.czas, cel = z + V(0, 1.5 * s, 0), wys = 9, lot = 0.3, stoi = 0.5, znika = 0.25, w = s * 0.9, obrot = CFrame.Angles(rad(78), 0, rad(-6)), wlot = CFrame.Angles(rad(30), rad(-30), 0) })
				po(fx, k.czas, function()
					K.kurz(fx, z, k.kier, 8, 1.2 * s, 10)
					K.rozrzut(fx, { DRZAZGA2, PLAT, ZOLADZ }, { p = z + V(0, 0.8, 0), ile = 6, sila = 9, gora = 10, czas = 0.8, podloga = z.Y, w = 0.9 * s })
				end)
				return
			end
			K.spada(fx, PIEN, { przed = k.czas, cel = k.ziemia + V(0, K.wzrostCelu(k.D) * 0.86 + 1.9 * s, 0), wys = 8, lot = 0.3, stoi = 0.13, znika = 0.24, w = s, zgniot = 0.42, odskok = true,
				obrot = CFrame.Angles(rad(58), 0, rad(-8)), wlot = CFrame.Angles(rad(12), rad(-34), rad(10)) })
		end,

		trafienie = function(fx, k)
			local s, z = k.s, k.ziemia
			K.blysk(fx, k.D, K.hex("#FFC45A"), 0.08)
			-- odbicie słojów: pęka i obrasta mchem, stoi najdłużej
			local ziemia = K.kuKamerze(z) * CFrame.new(0, 0.08, 0)
			K.pokaz(fx, ODBICIE, { czas = 1.75, w = s, cf = ziemia, rosnie = 0.13, znika = 0.3 })
			po(fx, 0.12, function()
				K.pokaz(fx, PEKNIECIA, { czas = 1.6, w = s, cf = ziemia * CFrame.new(0, 0.1, 0), rosnie = 0.12, znika = 0.26 })
			end)
			po(fx, 0.5, function()
				K.pokaz(fx, KEPKI, { czas = 1.25, w = s, cf = ziemia, rosnie = 0.2, znika = 0.28 })
			end)
			-- wieniec połamanej kory, niższy od strony widza
			K.krag(fx, z, { KORA_A, KORA_B }, { ile = 11, R = 3.35 * s, czas = 0.95, w = 0.95 * s, pochyl = 26, kolejno = 0.05, rosnie = 0.13, znika = 0.3, losowo = 0.16, przed = 0.5 })
			-- wieniec drzazg leci na boki i w górę (przy krytyku to miejsce zajmuje wspólny wybuch krytyka)
			if not k.krytyk then
				K.krag(fx, z, { DRZAZGA, DRZAZGA2 }, { ile = 10, R = 1.7 * s, czas = 0.46, w = s, pochyl = 54, wys = 1.1 * s, rosnie = 0.05, znika = 0.2, losowo = 0.25, przed = 0.6, ruch = function(wiek)
					local x = wybicie(wiek / 0.42)
					return 1 + 1.7 * x, 1.7 * s * x
				end })
			end
			po(fx, if k.krytyk then 0.2 else 0.04, function()
				K.rozrzut(fx, { ZOLADZ, GRZYBEK, PLASTER, PLAT }, { p = z + V(0, 2.4 * s, 0), ile = if k.krytyk then 5 else 8, sila = 10, gora = 15, czas = 1.2, podloga = z.Y, w = s })
			end)
		end,
	}

	------------------------------------------------------------------ status: ogłuszony kot nosi gniazdo
	Efekty.WYGLADY.gniazdo = K.stan(GNIAZDO, {
		puls = 0.6, w = 0.92, gora = 1.2, tyl = 0.2, kiwa = 0.09, szczyt = 1.35, odpryski = { PLAT, LISC }, ile = 4,
		dodatki = function(b)
			local jajka = { K.bryly(b, JAJKO), K.bryly(b, JAJKO), K.bryly(b, JAJKO) }
			local piorko = K.bryly(b, PIORKO)
			return function(baza, wiek, puls, _, g)
				for i, rys in jajka do
					local skok = math.abs(math.sin(wiek * 5 + i * 1.3)) * (0.07 + 0.4 * puls)
					rys(baza * CFrame.new((i - 2) * 0.46 * g, ((if i == 2 then 0.7 else 0.44) + skok) * g, (if i == 2 then -0.2 else 0.3) * g) * CFrame.Angles(0, 0, math.sin(wiek * 4.4 + i * 2) * 0.26), g)
				end
				piorko(baza * CFrame.new(math.sin(wiek * 1.7) * 0.6 * g, (1.75 + 0.16 * math.sin(wiek * 3.4)) * g, 0) * CFrame.Angles(0, 0, 0.45 * math.cos(wiek * 1.7)), g)
			end
		end,
	})
end

function M.zarejestruj(Efekty, ScenkiWalki)
	zbuduj(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
