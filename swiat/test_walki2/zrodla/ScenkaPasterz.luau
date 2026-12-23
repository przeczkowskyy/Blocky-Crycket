--[[
	ScenkaPasterz — umiejętności Kamiennego Pasterza (strażnik Gór) według arkuszy assets/refs/vfx_umiejetnosci/gory_bell_toll.jpg,
	gory_stone_sheep.jpg i gory_summit_wind.jpg (D-326). Jedna umiejętność = jedna funkcja niżej.

	  ogluszajace_uderzenie  Bell Toll    na kosturze rośnie i bije dzwon → kostur wali w ziemię, a hak pruje pod śniegiem ku kotu →
	                                      wystrzeliwuje ogromna laska, zagina się nad kotem, za jego plecami bije wielki dzwon: trzy
	                                      uderzenia, trzy grube obręcze → zostaje granitowa płyta z rytem laski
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
--[[ Wersja 2 (23.12.2026, Paweł: „słabo wygląda”). Było: wirująca laska z półksiężycem wyglądała jak połamane koło, a dzwon ginął.
	Jest: jego własny dzwon rośnie i bije → kostur wali w ziemię (tak gra klip) → hak pruje pod śniegiem ku kotu i nurkuje →
	pod kotem wystrzeliwuje ogromna laska, zagina się nad jego głową, a za jego plecami bije wielki dzwon: trzy uderzenia, trzy
	grube obręcze. Potem laska chowa się w ziemi i zostaje płyta z jej rytem. ]]
local function laska(K, Scenki, Efekty, R)
	local ruch, po, gladko, wybicie, sprezyscie = K.ruch, K.po, K.gladko, K.wybicie, K.sprezyscie

	-- rura z walców wzdłuż punktów { x, y, z }: gładkie grube drewno albo obręcz (z klocków `K.luk` wychodzą klepki od beczki)
	local function rura(p, d0: number, d1: number, barwy)
		local l, n = {}, #p - 1
		for i = 1, n do
			local a, e = V(p[i][1], p[i][2], p[i][3] or 0), V(p[i + 1][1], p[i + 1][2], p[i + 1][3] or 0)
			local os, sr = e - a, (a + e) / 2
			local d = d0 + (d1 - d0) * (i - 0.5) / n
			local x = os.Unit
			local z = Vector3.zAxis
			l[i] = { "walec", os.Magnitude + 0.3 * d, d, d, sr.X, sr.Y, sr.Z, barwy[(i - 1) % #barwy + 1], rot = CFrame.fromMatrix(Vector3.zero, x, z:Cross(x), z) }
		end
		return l
	end
	local function lukPkt(x: number, y: number, r0: number, od: number, do_: number, n: number, t)
		for i = 0, n do
			local a = rad(od + (do_ - od) * i / n)
			table.insert(t, { x + math.cos(a) * r0, y + math.sin(a) * r0 })
		end
		return t
	end
	-- przedmiot i jego odbicie: [1] cios leci na ekranie w prawo, [-1] w lewo
	local function para(nazwa: string, lista)
		return { [1] = K.przedmiot(nazwa, lista), [-1] = K.przedmiot(nazwa .. "_l", K.lustro(lista)) }
	end

	-- ogromna laska: drzewce po stronie Pasterza (x = −2,9), łuk nad kotem, koniec daleko za jego plecami (4,6; 5): tam wisi
	-- dzwon, bo złoto tuż przy rudym kocie zlewa się z nim; poniżej y = 0 jest pod ziemią
	local KON = { 4.6, 5 }
	local pkt = lukPkt(0.9, 4.9, 3.7, 178, 2, 9, { { -2.6, -4 }, { -2.75, -0.6 }, { -2.85, 2.2 } })
	local kostur = rura(pkt, 1.3, 0.86, { DREWNO, DREWNO_J })
	table.insert(kostur, { "walec", 0.66, 1.56, 1.56, -2.8, 4.3, 0, CZERW, 0, 0, 86 })
	table.insert(kostur, { "walec", 0.26, 1.66, 1.66, -2.79, 4.74, 0, ZLOTO, 0, 0, 84 })
	table.insert(kostur, { "kula", 1.15, 1.15, 1.15, KON[1], KON[2] - 0.1, 0, DREWNO_C })
	table.insert(kostur, { "blok", 0.55, 1, 0.55, -3.4, 2, 0.1, DREWNO_J, 0, 0, 48 })
	local KOSTUR = para("pasterz_wielka_laska", kostur)
	-- dzwon: ucho w (0, 0, 0), kielich w dół, wokół złoty pasek; serce osobno, bo bije w przeciwną
	-- stronę. Korpus z ciemniejszego brązu: samo złoto ma w grze barwę kota i zlewa się z nim
	local BRAZ = "#D8641C"
	local function wielkiDzwon(w: number)
		return { { "walec", 0.2 * w, 0.44 * w, 0.44 * w, 0, -0.04 * w, 0, ZLOTO_C, 0, 90, 0 }, { "elipsa", 0.86 * w, 0.8 * w, 0.86 * w, 0, -0.46 * w, 0, BRAZ }, { "walec", 0.44 * w, 0.9 * w, 0.9 * w, 0, -0.68 * w, 0, BRAZ, 0, 0, 90 },
			{ "walec", 0.26 * w, 1.06 * w, 1.06 * w, 0, -0.96 * w, 0, BRAZ, 0, 0, 90 }, { "walec", 0.2 * w, 1.34 * w, 1.34 * w, 0, -1.14 * w, 0, ZLOTO_J, 0, 0, 90 }, { "walec", 0.08 * w, 1.1 * w, 1.1 * w, 0, -1.23 * w, 0, ZLOTO_C, 0, 0, 90 },
			{ "walec", 0.09 * w, 0.97 * w, 0.97 * w, 0, -0.62 * w, 0, ZLOTO_J, 0, 0, 90 } }
	end
	local DZWON = K.przedmiot("pasterz_wielki_dzwon", wielkiDzwon(1))
	local SERCE = K.przedmiot("pasterz_serce_dzwonu", { { "kula", 0.4, 0.4, 0.4, 0, -1.3, 0, ZLOTO_C } })
	local LUK_Z = K.przedmiot("pasterz_zloty_luk", K.luk({ R = 2.5, szer = 0.85, gr = 0.5, n = 7, od = -50, do_ = 50, barwy = { ZLOTO_J, ZLOTO }, ostro = true }))
	-- kra granitu ze śniegiem: wypycha ją hak
	local KRA = K.przedmiot("pasterz_kra", { { "blok", 1.7, 0.7, 1.4, 0, 0, 0, GRAN, 0, 14, 0 }, { "blok", 1.5, 0.26, 1.2, 0, 0.42, 0, SNIEG, 0, 14, 0 } })
	-- płyta granitu z rytem laski, pęknięciami i mchem (płasko: X w prawo, −Z w głąb)
	local plyta = { { { { "walec", 0.3, 6.6, 6.6, 0, 0, 0, GRAN_C, 0, 0, 90 }, { "walec", 0.4, 6.1, 6.1, 0, 0, 0, GRAN_J, 0, 0, 90 } } } }
	for i, q in { { 25, 1.5, 2.2 }, { 110, 1.3, 2.3 }, { 235, 1.6, 2.1 } } do
		local a = rad(q[1])
		table.insert(plyta, { { { "blok", q[2], 0.1, 0.2, math.cos(a) * q[3], 0.18, math.sin(a) * -q[3], GRAN_C, 0, q[1] + 16 * (i % 2), 0 } } })
		if i > 1 then
			table.insert(plyta, { { { "elipsa", 1.4, 0.7, 1, math.cos(a + 0.5) * 3, 0.1, math.sin(a + 0.5) * -3, if i == 2 then SWIERK_J else SWIERK, 0, q[1], 0 } } })
		end
	end
	table.insert(plyta, { K.razem({ K.luk({ R = 0.9, szer = 0.42, gr = 0.12, n = 5, od = -40, do_ = 190, barwy = { LEB } }), 0.5, 0.75, 0 }, { { { "blok", 0.42, 2.6, 0.12, -0.6, -0.6, 0, LEB, 0, 0, -12 } } }), 0, 0.17, 0, -90 })
	local PLYTA = K.przedmiot("pasterz_plyta", K.razem(table.unpack(plyta)))
	local PATYK = K.przedmiot("pasterz_patyk", { { "blok", 1.1, 0.26, 0.26, 0, 0, 0, DREWNO }, { "blok", 0.5, 0.2, 0.2, 0.16, 0.22, 0, DREWNO_J, 0, 0, 48 } })
	-- stan (wersja zapasowa, od D-329 gra wspólny wygląd): za duży kapelusz pasterza, przekrzywiony, z załamanym czubkiem
	local KAPELUSZ = K.przedmiot("pasterz_kapelusz", { { "walec", 0.24, 3.1, 3.1, 0, 0, 0, DREWNO, 0, 0, 90 }, { "blok", 1.1, 0.22, 2.5, -1.2, 0.08, 0, DREWNO_J, 0, 0, -14 }, { "walec", 0.36, 1.74, 1.74, 0, 0.24, 0, DREWNO_C, 0, 0, 90 }, { "walec", 0.6, 1.6, 1.6, 0, 0.6, 0, DREWNO_J, 0, 0, 90 },
		{ "walec", 0.62, 1.2, 1.2, -0.1, 1.06, 0, DREWNO, 0, 0, 98 }, { "walec", 0.6, 0.8, 0.8, -0.06, 1.46, 0, DREWNO_J, 0, 0, 70 }, { "elipsa", 0.86, 0.46, 0.46, 0.34, 1.6, 0, DREWNO, 0, 0, -28 } })

	-- pocisk istnieje tylko dla odtwarzacza (czas lotu): hak prowadzi pod ziemią faza „wypuszczenie”
	Efekty.POCISKI.pasterz_laska = K.pocisk(function()
		return function() end
	end)

	-- fala jednego uderzenia dzwonu: gruba złota obręcz rośnie od dzwonu i cienieje (p = środek nad ziemią); dolna część chowa się
	-- w ziemi, więc stoi jak brama. Grubość liczona osobno, bo pomniejszane klocki rozpadałyby się na kreski
	local OBR, OBR_OD, OBR_KROK = 12, rad(-46), rad(272) / 12
	local function obrecz(fx, p: Vector3, r0: number, r1: number, czas: number, z: number)
		ruch(fx, czas, function(b)
			local l = {}
			for i = 1, OBR do
				l[i] = b("walec", K.hex(if i % 2 == 0 then ZLOTO_J else ZLOTO), Enum.Material.SmoothPlastic)
			end
			return function(wiek, u)
				local R = (r0 + (r1 - r0) * wybicie(u)) * (1 + 0.025 * math.sin(wiek * 70))
				local d = 0.95 * math.min(1, 0.45 + u * 4) * (1 - gladko((u - 0.45) / 0.55))
				local c = K.kuKamerze(p) * CFrame.new(0, 0, z)
				for i, q in l do
					local kat = OBR_OD + OBR_KROK * (i - 0.5)
					K.ust(q, V(2 * R * math.tan(OBR_KROK / 2) + 0.16 * d, d, d), c * CFrame.new(math.cos(kat) * R, math.sin(kat) * R, 0) * CFrame.Angles(0, 0, kat + math.pi / 2))
				end
			end
		end)
	end
	local ODSTEP = 0.26 -- co ile sekund bije dzwon
	--[[ Laska wystrzeliwuje z ziemi wokół `gdzie()`: drzewce od strony Pasterza, łuk nad głową, dzwon za plecami. bicie = chwile
		uderzeń dzwonu; schowaj = kiedy zjeżdża pod ziemię ]]
	local function wystrzal(fx, kier: Vector3, gdzie: () -> Vector3, w: number, bicie, schowaj: number)
		local t1 = bicie[1]
		ruch(fx, schowaj + 0.22, function(b)
			local _, zn = K.ukladCiosu(gdzie(), kier)
			local la, dz, se = K.bryly(b, KOSTUR[zn]), K.bryly(b, DZWON), K.bryly(b, SERCE)
			return function(wiek)
				local gora = 1 - math.exp(wiek * -26) * math.cos(wiek * 30) -- wyskakuje, przestrzela i siada
				local dol = gladko((wiek - schowaj) / 0.2)
				local c = K.kuKamerze(gdzie()) * CFrame.new(0, (-9.4 * (1 - gora) - 9.6 * dol * dol) * w, -0.4) * CFrame.Angles(0, 0, 0.1 * zn * math.exp(wiek * -5) * math.sin(wiek * 22))
				la(c, w)
				local faza = math.pi * (wiek - t1) / ODSTEP
				local kat = 0.62 * zn * math.exp(math.max(wiek - t1, 0) * -1.2) * math.cos(faza) * math.min(1, wiek / math.max(t1, 0.05))
				local h = c * CFrame.new(KON[1] * zn * w, (KON[2] - 0.35) * w, 0.1) * CFrame.Angles(0, 0, kat)
				dz(h, 3 * w)
				se(h * CFrame.Angles(0, 0, kat * 0.3), 3 * w)
			end
		end)
		for i, t in bicie do
			po(fx, t, function()
				local p = K.kuKamerze(gdzie())
				local _, zn = K.ukladCiosu(gdzie(), kier)
				local sr = (p * CFrame.new(KON[1] * zn * w * 0.8, 3 * w, 0)).Position
				obrecz(fx, sr, 2.2 * w, (4.6 + 0.6 * i) * w, 0.5, -1.7 - 0.5 * i)
			end)
		end
	end

	Scenki.pasterz_hak_i_dzwon = {
		start = function(fx, k)
			-- jego własny dzwon na kosturze rośnie i bije, po bokach dwa złote łuki
			local A, T = k.A, math.max(0.3, k.czas)
			local kosc = A.model and A.model:FindFirstChild("Dzwon")
			local stoi = A:cfZiemi().Position
			ruch(fx, T + 0.34, function(b)
				local d, l = K.bryly(b, DZWON), { K.bryly(b, LUK_Z), K.bryly(b, LUK_Z) }
				return function(wiek, u)
					local p = if kosc and kosc:IsA("BasePart") then kosc.CFrame.Position else stoi + k.kier * 5 + V(0, 12, 0)
					-- przed głową i bliżej kota niż prawdziwy: w zamachu kostur chowa się za Pasterzem i pod paskami życia
					local c = K.kuKamerze(V(p.X, math.min(p.Y, stoi.Y + 12), p.Z) + k.kier * 3.4) * CFrame.new(0, 0, 4)
					local g = gladko(wiek / (T * 0.8)) * (1 - gladko((u - 0.8) / 0.2))
					local bum = math.exp(math.max(wiek - T, 0) * -9) * (if wiek >= T then 1 else 0)
					d(c * CFrame.Angles(0, 0, 0.5 * math.sin((wiek - T) * 15)), (2.6 + 0.8 * bum) * g)
					for i, rys in l do
						rys(c * CFrame.new(0, -2, 0) * CFrame.Angles(0, if i == 2 then math.pi else 0, 0), g * (1.25 - 0.35 * gladko(wiek / T) + 0.75 * bum))
					end
				end
			end)
		end,
		wypuszczenie = function(fx, k)
			local T, w = k.czas, przyKocie(K, k.D)
			local stopa = K.punktA(k.A, "Bron", 0) -- koniec kostura: tu wali w ziemię
			local a = V(stopa.X, k.ziemia.Y, stopa.Z)
			local cel = if k.unik then k.ziemia + k.kier * 6.2 else k.ziemia
			local droga = cel - a
			local dl = droga.Magnitude
			local n = droga / dl
			local STOP = 0.86 -- tu hak nurkuje pod kota
			-- uderzenie kostura: kamienie i śnieg
			K.rozrzut(fx, { R.KAMIEN, R.BRYLA }, { p = a + V(0, 0.4, 0), ile = 6, sila = 8, gora = 11, czas = 0.6, podloga = a.Y, w = 1.3 })
			-- hak pruje ziemię jak płetwa
			ruch(fx, T * STOP + 0.02, function(b)
				local _, zn = K.ukladCiosu(a, n)
				local la = K.bryly(b, KOSTUR[zn])
				return function(wiek, u)
					local s = 0.12 + (math.max(0.3, (dl - 5.4) / dl) - 0.12) * u
					local wyn = math.min(1, wiek / 0.08) * (1 - gladko((u - 0.8) / 0.2))
					la(K.kuKamerze(a + n * (dl * s)) * CFrame.new(-0.9 * zn * 0.74, (-4.7 - 4.6 * (1 - wyn) + 0.25 * math.sin(wiek * 34)) * 0.74, 0) * CFrame.Angles(0, 0, 0.12 * zn * math.sin(wiek * 26)), 0.74)
				end
			end)
			-- za nim wypiętrzają się kry
			local ILE = 6
			ruch(fx, T + 0.34, function(b)
				local l = {}
				for i = 1, ILE do
					l[i] = { rys = K.bryly(b, KRA), s = (i - 0.4) / ILE * (dl - 2.4) / dl, w = K.r(0.85, 1.15) }
				end
				local bok = K.przodKamery(a)
				return function(wiek)
					for i, q in l do
						local t = wiek - T * STOP * q.s * 1.1
						local wyn = sprezyscie(math.max(t, 0) / 0.12) * (1 - gladko((t - 0.42) / 0.2))
						local str = if i % 2 == 0 then 1 else -1
						q.rys(K.kuKamerze(a + n * (dl * q.s) + bok * (1.1 * str)) * CFrame.new(0, -0.7 + 0.95 * wyn, 0) * CFrame.Angles(0.5 * str * wyn, i, 0.3 * wyn), q.w * math.min(1, wyn * 2) * (1.15 + 0.6 * q.s))
					end
				end
			end)
			if k.unik then
				-- pudło: laska wyskakuje za kotem i łapie powietrze, dzwon bije raz
				po(fx, T * 1.05, function()
					wystrzal(fx, k.kier, function()
						return cel
					end, 0.8 * w, { 0.12 }, 0.5)
					K.rozrzut(fx, { R.KAMIEN, PATYK, R.BRYLA }, { p = cel + V(0, 0.6, 0), ile = 5, sila = 8, gora = 11, czas = 0.8, podloga = cel.Y, w = w })
				end)
			end
		end,
		trafienie = function(fx, k)
			local D, z = k.D, k.ziemia
			local w, h = przyKocie(K, D), K.wzrostCelu(D)
			K.blysk(fx, D, K.hex(ZLOTO_J), 0.09)
			local bicie = if k.konczy then { 0.08 } elseif k.krytyk then { 0.44, 0.44 + ODSTEP } else { 0.08, 0.08 + ODSTEP, 0.08 + 2 * ODSTEP }
			wystrzal(fx, k.kier, function()
				return D:cfZiemi().Position
			end, w, bicie, if k.konczy then 0.3 else 0.86)
			-- płyta pęka od razu, a przy każdym uderzeniu dzwonu podskakują na niej kamienie
			K.pokaz(fx, PLYTA, { czas = if k.konczy then 0.8 else 1.75, w = 0.95 * w, rosnie = 0.08, znika = 0.28, cf = K.kuKamerze(z) * CFrame.new(0, 0.08, 0) })
			-- przy krytyku najpierw gra wspólny wybuch, a kry i kamienie dopiero po nim (razem byłoby ponad 130 brył)
			local po_ = if k.krytyk then 0.46 else 0
			po(fx, po_, function()
				K.krag(fx, z, KRA, { ile = 4, R = 3.3 * w, czas = if k.konczy then 0.45 else 1 - po_, w = 1.2 * w, od = 10, do_ = 170, pochyl = 38, wys = 0.15, rosnie = 0.09, znika = 0.24, losowo = 0.2 })
				K.krag(fx, z, R.KAMIEN, { ile = 4, R = 3 * w, czas = if k.konczy then 0.4 else 0.85 - po_, w = 1.15 * w, od = 20, do_ = 380, rosnie = 0.05, znika = 0.2, losowo = 0.25, przed = 0.7, ruch = function(wiek, i)
					local t = math.max(wiek - 0.08, 0)
					return 1 + 0.12 * t, 0.2 + 1.7 * math.exp(t * -1.6) * math.abs(math.sin(math.pi * t / ODSTEP)), CFrame.Angles(wiek * 6, i, 0), 1
				end })
			end)
			po(fx, if k.krytyk then 0.5 else 0.36, function()
				K.rozrzut(fx, { R.GALAZKA, PATYK, R.SZYSZKA, R.BRYLA }, { p = z + V(0, 0.8, 0) - k.kier * 2.4, ile = if k.krytyk then 2 else 4, sila = 9, gora = 17, czas = 0.9, podloga = z.Y, w = 1.05 * w })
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
