--[[
	ScenkaMuchomor — „Spore Cloud” Muchomornika (Shroomling) według arkusza przyjętego przez Pawła 22.12.2026
	(assets/refs/vfx_umiejetnosci/muchomor_spore_cloud.jpg).

	Przebieg: kapelusz odskakuje jak pokrywka i spod niego bucha fala obłoczków z małymi muchomorkami → kula zarodników
	leci do kota → pęka przy jego nogach jak kwiat i strzela obłoczkami w górę → obłoczki zbierają się nad głową
	w wielki kapelusz, z którego sypią się limonkowe zarodniki → kapelusz zwija się na czubek głowy, a tam zostaje
	krzywy muchomorek z trucizną (status POISON). Wokół nóg wyrasta czarcie koło.

	Zbudowane na ScenkiWalki.narzedzia: bryły z tej samej puli, wszystko w czasie sceny (zatrzymanie klatki, zwolnienie
	krytyka, tempo ×2 / ×4). Użycie: require(ScenkaMuchomor).zarejestruj(Efekty3D, ScenkiWalki).
	Wymiary w studach dla kota (wzrost 4,0); q skaluje je dla innego celu.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local M = {}
-- wpis choreografii (Choreografie.WPISY_SCENEK): styl i czas jak we wpisie ogólnym, reszta własna. Kamera z boku: widać
-- kapelusz, który odskakuje jak pokrywka, falę i wielki kapelusz nad celem; zamach = tyle studów nad głowami zostaje
-- w kadrze (kapelusz mieści się pod paskami życia); wlasnyLot = kulę zarodników rysuje scenka, nie Efekty3D
M.WPISY = {
	muchomornik = {
		chmura_zarodnikow = {
			styl = "chmura",
			kolor = "#B07CFF",
			wybuch = "zarodniki",
			wstrzas = 0.45,
			kamera = "boczny",
			zamach = 4,
			scenka = "chmura_muchomora",
			stop = 0.07,
			wlasnyLot = true,
			wyglady = { trucizna = "muchomor_na_glowie" },
		},
	},
}
local rad = math.rad

local function zbuduj(K, Scenki, Efekty)
	local ruch, ust, po, kleby = K.ruch, K.ust, K.po, K.kleby
	local wybicie, gladko, sprezyscie, r = K.wybicie, K.gladko, K.sprezyscie, K.r
	local doKamery, przodKamery = K.doKamery, K.przodKamery
	local NEON, GLADKI = Enum.Material.Neon, Enum.Material.SmoothPlastic

	local function hex(h: string): Color3
		return Color3.fromHex(h)
	end
	-- barwy z arkusza: jasny liliowy od światła, fiolet, malinowy róż, ciemny fiolet i śliwka w cieniu; limonka = trucizna.
	-- Cieplejsze niż na arkuszu: światło areny zjada czerwień i fiolet robił się granatowy (nagranie 23.12.2026)
	local LILA, FIOLET, ROZ, CIEMNY, SLIWKA = hex("#D99BF5"), hex("#A347D8"), hex("#FA62BE"), hex("#7A2FA8"), hex("#641B4E")
	local KREM, TRZON, MGLA = hex("#FBEFD0"), hex("#CFA9D8"), hex("#DDA6EC")
	local LIMA = hex("#8FE02C")
	local BLASK, BLASK2 = hex("#62D82A"), hex("#3DB422") -- neon: jaśniejsza limonka świeci w grze na żółto
	local OBLOKI = { FIOLET, ROZ, LILA, FIOLET, CIEMNY, LILA, ROZ }

	------------------------------------------------------------------ układy i kształty
	-- pionowy układ w punkcie p: +X w prawo na ekranie, +Y w górę, +Z ku widzowi
	local function kuKamerze(p: Vector3): CFrame
		return CFrame.lookAt(p, p - przodKamery(p))
	end

	-- zarodnik: sześcian ustawiony narożnikiem do widza ma obrys sześciokąta i trzy ścianki, jak na arkuszu
	local NAROZNIK = CFrame.Angles(rad(35.264), 0, 0) * CFrame.Angles(0, rad(45), 0)
	local function zarodnik(p: BasePart, poz: Vector3, w: number, obrot: number)
		ust(p, Vector3.one * w, doKamery(poz, 0) * CFrame.Angles(0, 0, obrot) * NAROZNIK)
	end

	-- kropka na elipsoidzie o półosiach (ax, ay, az): miejsce i obrót płaskiej soczewki, której oś X idzie wzdłuż normalnej;
	-- kat = w bok od widza (+ w prawo), el = w górę, w stopniach
	local function naElipsie(ax: number, ay: number, az: number, kat: number, el: number): (Vector3, CFrame)
		local a, e = rad(kat), rad(el)
		local n = Vector3.new(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
		local t = 1 / math.sqrt((n.X / ax) ^ 2 + (n.Y / ay) ^ 2 + (n.Z / az) ^ 2)
		local p = n * t
		local normalna = Vector3.new(p.X / ax ^ 2, p.Y / ay ^ 2, p.Z / az ^ 2)
		return p, CFrame.lookAt(Vector3.zero, normalna) * CFrame.Angles(0, rad(90), 0)
	end

	--[[ Wielki kapelusz z arkusza: kopuła z liliowym światłem i różową łatą, garby na brzegu, śliwkowy spód i kremowe
		kropki. rysuj(cf, R, wys, kropki): cf = układ kuKamerze, R = promień, wys = spłaszczenie (1 = zwykły), kropki 0…1. ]]
	local GARBY = {
		{ -112, 0.6, CIEMNY }, { -68, 0.7, FIOLET }, { -24, 0.66, LILA }, { 18, 0.76, FIOLET }, { 60, 0.68, ROZ }, { 104, 0.6, LILA },
		{ 150, 0.64, FIOLET }, { 200, 0.64, CIEMNY },
	}
	-- bryły kopuły: { środek, półosie } w promieniach kapelusza; kropki: { bryła, kąt od widza, wysokość, średnica }
	local KOPULA = {
		szczyt = { Vector3.new(0, 0.22, 0), Vector3.new(0.87, 0.52, 0.87) },
		swiatlo = { Vector3.new(-0.3, 0.33, 0.22), Vector3.new(0.56, 0.42, 0.58) },
		lata = { Vector3.new(0.4, 0.25, 0.25), Vector3.new(0.5, 0.4, 0.55) },
	}
	local KROPKI_KOPULY = { { "swiatlo", -34, 14, 0.36 }, { "swiatlo", 22, 26, 0.24 }, { "lata", -4, 20, 0.36 }, { "lata", 50, 8, 0.26 }, { "szczyt", 6, 44, 0.28 } }
	local KROPKI_GARBOW = { { 2, -26, 8, 0.27 }, { 4, 2, 6, 0.34 }, { 5, 30, 10, 0.26 } }
	local function kapelusz(b)
		local kopula, swiatlo, lata, spod = b("elipsa", FIOLET), b("elipsa", LILA), b("elipsa", ROZ), b("elipsa", SLIWKA)
		local garby, kr = {}, {}
		for i, g in GARBY do
			local a = rad(g[1])
			garby[i] = { p = b("elipsa", g[3]), poz = Vector3.new(math.sin(a) * 0.78, 0, math.cos(a) * 0.78), w = g[2] }
		end
		for _, k in KROPKI_KOPULY do
			local e = KOPULA[k[1]]
			local p, rot = naElipsie(e[2].X, e[2].Y, e[2].Z, k[2], k[3])
			table.insert(kr, { p = b("elipsa", KREM), poz = p + e[1], rot = rot, w = k[4] })
		end
		for _, k in KROPKI_GARBOW do
			local g = GARBY[k[1]]
			local p, rot = naElipsie(g[2] * 0.5, g[2] * 0.41, g[2] * 0.5, k[2], k[3])
			table.insert(kr, { p = b("elipsa", KREM), poz = garby[k[1]].poz + p, rot = rot, w = k[4] })
		end
		return function(cf: CFrame, R: number, wys: number, kropki: number)
			local w = Vector3.new(R, R * wys, R)
			ust(kopula, KOPULA.szczyt[2] * 2 * w, cf * CFrame.new(KOPULA.szczyt[1] * w))
			ust(swiatlo, KOPULA.swiatlo[2] * 2 * w, cf * CFrame.new(KOPULA.swiatlo[1] * w))
			ust(lata, KOPULA.lata[2] * 2 * w, cf * CFrame.new(KOPULA.lata[1] * w))
			ust(spod, Vector3.new(1.72, 0.52, 1.72) * w, cf * CFrame.new(0, -0.17 * R * wys, 0))
			for _, g in garby do
				ust(g.p, Vector3.new(g.w, g.w * 0.82, g.w) * w, cf * CFrame.new(g.poz * w))
			end
			for _, k in kr do
				local d = k.w * R * kropki
				ust(k.p, Vector3.new(0.13 * R, d, d) * (if d > 0.08 then 1 else 0), cf * CFrame.new(k.poz * w) * k.rot * CFrame.new(-0.02 * R, 0, 0))
			end
		end
	end

	-- kula zarodników w locie: fiolet z różową i liliową łatą i kremowymi kropkami; w = średnica
	local KROPKI_KULI = { { 0, 8, 0.3 }, { 78, 34, 0.25 }, { 150, -14, 0.28 }, { 222, 30, 0.24 }, { 292, -22, 0.28 }, { 40, -52, 0.22 } }
	local function kula(b)
		local srodek, lata, swiatlo = b("kula", FIOLET), b("kula", ROZ), b("kula", LILA)
		local kr = {}
		for i, k in KROPKI_KULI do
			local p, rot = naElipsie(0.5, 0.5, 0.5, k[1], k[2])
			kr[i] = { p = b("elipsa", KREM), poz = p, rot = rot, w = k[3] }
		end
		return function(cf: CFrame, w: number)
			ust(srodek, Vector3.one * w, cf)
			ust(lata, Vector3.one * 0.84 * w, cf * CFrame.new(0.07 * w, -0.03 * w, 0.085 * w))
			ust(swiatlo, Vector3.one * 0.72 * w, cf * CFrame.new(-0.09 * w, 0.13 * w, 0.04 * w))
			for _, k in kr do
				ust(k.p, Vector3.new(0.13, k.w * 1.12, k.w * 1.12) * w, cf * CFrame.new(k.poz * w) * k.rot * CFrame.new(-0.01 * w, 0, 0))
			end
		end
	end

	-- mały muchomorek; rysuj(cf, h): cf = stopa (+Y w górę, +Z ku widzowi), h = wzrost. Duży ma dzwonowaty kapelusz.
	local function grzybek(b, duzy: boolean, kolor: Color3)
		local trzon, rondo, k1 = b("elipsa", TRZON), b("elipsa", kolor), b("kula", KREM)
		local spod, czub, k2 = nil, nil, nil
		if duzy then
			spod, czub, k2 = b("elipsa", SLIWKA), b("elipsa", kolor), b("kula", KREM)
		end
		return function(cf: CFrame, h: number)
			ust(trzon, Vector3.new(0.27, 0.78, 0.27) * h, cf * CFrame.new(0, 0.34 * h, 0))
			if duzy then
				ust(spod, Vector3.new(0.9, 0.3, 0.9) * h, cf * CFrame.new(0, 0.53 * h, 0))
				ust(rondo, Vector3.new(1.02, 0.5, 1.02) * h, cf * CFrame.new(0, 0.63 * h, 0))
				ust(czub, Vector3.new(0.84, 0.78, 0.84) * h, cf * CFrame.new(0, 0.72 * h, 0))
				ust(k1, Vector3.one * 0.2 * h, cf * CFrame.new(0.12 * h, 0.86 * h, 0.34 * h))
				ust(k2, Vector3.one * 0.17 * h, cf * CFrame.new(-0.24 * h, 0.72 * h, 0.4 * h))
			else
				ust(rondo, Vector3.new(0.98, 0.66, 0.98) * h, cf * CFrame.new(0, 0.7 * h, 0))
				ust(k1, Vector3.one * 0.24 * h, cf * CFrame.new(0.08 * h, 0.82 * h, 0.4 * h))
			end
		end
	end

	------------------------------------------------------------------ części scenki
	-- szpara między głową potwora a kapeluszem, który właśnie odskoczył jak pokrywka
	local function wylot(k): Vector3
		return k.A:cfZiemi().Position + Vector3.new(0, k.A.wpis.wysokosc * 0.76, 0) + k.kier * 0.45
	end
	-- czubek uszu celu nad ziemią: wpis.wysokosc Maga liczy też kostur (5,16), a kapelusz ma leżeć na głowie
	local USZY = 1.5 -- uszy nad środkiem części Head we wszystkich modelach kota
	local function wzrostCelu(D): number
		local kosc = D.model and D.model:FindFirstChild("Head")
		if kosc and kosc:IsA("BasePart") then
			return math.min(D.wpis.wysokosc, kosc.CFrame.Position.Y - D:cfZiemi().Position.Y + USZY)
		end
		return D.wpis.wysokosc
	end
	local function skala(k): number
		return math.clamp(wzrostCelu(k.D) / 4.4, 1, 1.9)
	end
	-- miejsce, w którym kula pęka: ziemia tuż przed nogami celu
	local function gdzie(k, q: number): Vector3
		return k.ziemia - k.kier * (0.75 * q)
	end

	-- czarcie koło: muchomorki wyskakują po kolei dookoła `c`, śliwkowa plama pod nimi; stoją do `trwa`
	local KOLO = { { 24, 0.95, true }, { 82, 0.7, false }, { 128, 0.95, false }, { 214, 0.8, false }, { 272, 1.1, true }, { 326, 0.62, false } }
	local function czarcieKolo(fx, c: Vector3, R: number, q: number, trwa: number, ile: number)
		ruch(fx, trwa + 0.26, function(b)
			local g = {}
			for i = 1, ile do
				local w = KOLO[i]
				g[i] = { rys = grzybek(b, w[3], if i % 2 == 0 then ROZ:Lerp(FIOLET, 0.55) else FIOLET), a = rad(w[1]), h = w[2] * q, o = 0.12 + 0.045 * i, k = r(-0.16, 0.16), R = R * r(0.94, 1.08) }
			end
			local plamy = { b("walec", SLIWKA), b("walec", SLIWKA), b("walec", SLIWKA) }
			return function(wiek)
				local baza = kuKamerze(c)
				local konczy = 1 - gladko((wiek - trwa) / 0.24)
				local u = wybicie(wiek / 0.3) * konczy
				for i, p in plamy do
					local w = ({ 3.3, 2.1, 1.7 })[i] * q * u
					ust(p, Vector3.new(0.1, w, w * ({ 0.78, 0.8, 0.9 })[i]), baza * CFrame.new(({ 0, -1.35, 1.45 })[i] * q * u, 0.1 + 0.014 * i, ({ 0, 0.42, -0.3 })[i] * q) * CFrame.Angles(0, 0, rad(90)))
				end
				for _, o in g do
					local t = (wiek - o.o) / 0.2
					local h = o.h * (if t <= 0 then 0 else sprezyscie(t)) * konczy
					o.rys(baza * CFrame.Angles(0, o.a, 0) * CFrame.new(0, 0, o.R) * CFrame.Angles(0, o.a * -1, 0) * CFrame.Angles(0, 0, o.k), h)
				end
			end
		end)
	end

	-- kula pęka jak kwiat: pięć skorup odchyla się od środka, w środku śliwka, na zewnątrz kremowe kropki
	local SKORUPY = { { -100, FIOLET }, { -36, FIOLET }, { 34, ROZ:Lerp(FIOLET, 0.45) }, { 96, FIOLET }, { 178, CIEMNY } }
	local function kwiat(fx, c: Vector3, q: number, stoi: number)
		ruch(fx, stoi + 0.2, function(b)
			local pl = {}
			for i, s in SKORUPY do
				pl[i] = { z = b("elipsa", s[2]), w = b("elipsa", SLIWKA), k = b("elipsa", KREM), a = rad(s[1]) }
			end
			return function(wiek)
				local baza = kuKamerze(c)
				local ot = sprezyscie(wiek / 0.18)
				local g = q * (1 - gladko((wiek - stoi) / 0.18))
				for _, o in pl do
					local cf = baza * CFrame.Angles(0, o.a, 0) * CFrame.new(0, 0.1, 0.32 * g) * CFrame.Angles(rad(6 + 58 * ot), 0, 0)
					ust(o.z, Vector3.new(1.36, 2, 0.6) * g, cf * CFrame.new(0, 0.95 * g, 0))
					ust(o.w, Vector3.new(1.08, 1.62, 0.5) * g, cf * CFrame.new(0, 1.06 * g, -0.13 * g))
					ust(o.k, Vector3.new(0.16, 0.5, 0.5) * g, cf * CFrame.new(0, 0.86 * g, 0.28 * g) * CFrame.Angles(0, rad(90), 0))
				end
			end
		end)
	end

	-- odłamki z arkusza: kremowe krążki, fioletowe kulki i muchomorki koziołkują i raz odbijają się od ziemi
	local function odlamki(fx, c: Vector3, q: number, ile: number, podloga: number)
		ruch(fx, 0.75, function(b)
			local l = {}
			for i = 1, ile do
				local a = i / ile * 6.283 + r(-0.3, 0.3)
				local rys
				if i % 3 == 1 then
					local p = b("walec", KREM)
					rys = function(cf, s)
						ust(p, Vector3.new(0.12, 0.42, 0.42) * s, cf)
					end
				elseif i % 3 == 2 then
					local p = b("kula", OBLOKI[i % 7 + 1])
					rys = function(cf, s)
						ust(p, Vector3.one * 0.46 * s, cf)
					end
				else
					local g = grzybek(b, false, FIOLET)
					rys = function(cf, s)
						g(cf * CFrame.new(0, -0.3 * s, 0), 0.62 * s)
					end
				end
				local v = r(0.8, 1.15)
				l[i] = { rys = rys, poz = c, v = Vector3.new(math.cos(a) * 7.5 * v, r(8, 12.5), math.sin(a) * 7.5 * v) * q, o = r(0, 6), kr = r(5, 9) * (if i % 2 == 0 then 1 else -1) }
			end
			return function(wiek, u, d)
				for _, o in l do
					o.v += Vector3.new(0, -34 * d, 0)
					o.poz += o.v * d
					if o.poz.Y < podloga + 0.2 and o.v.Y < 0 then
						o.poz = Vector3.new(o.poz.X, podloga + 0.2, o.poz.Z)
						o.v = Vector3.new(o.v.X * 0.5, o.v.Y * -0.4, o.v.Z * 0.5)
						o.kr *= 0.5
					end
					o.o += o.kr * d
					o.rys(CFrame.new(o.poz) * CFrame.Angles(o.o, o.o * 0.6, o.o * 0.4), q * math.min(1, wiek * 14) * (1 - u ^ 4))
				end
			end
		end)
	end

	-- blade smużki dymu z arkusza: gładki „przecinek” — duży kłąb u góry i zawinięty ogonek, który się zwęża.
	-- { x, y, szerokość, długość, pochylenie w stopniach }; człony zachodzą na siebie, więc nie widać kulek
	local OGON = { { 0, 0, 1, 1.02, 0 }, { 0.1, -0.36, 0.78, 1.24, 16 }, { 0.16, -0.78, 0.46, 1.16, 0 }, { 0.02, -1.24, 0.22, 0.86, -30 } }
	local function dymki(fx, c: Vector3, q: number, ile: number, czas: number)
		ruch(fx, czas, function(b)
			local l = {}
			for i = 1, ile do
				local o = { x = ((i - 0.5) / ile * 2 - 1) * 1.95 * q + r(-0.2, 0.2), z = r(0.2, 1.1) * q, o = (i * 0.37 % 1) * 0.3 * czas, w = r(0.8, 1.1) * q, f = r(0, 6), zn = if i % 2 == 0 then 1 else -1, b = {} }
				for j in OGON do
					o.b[j] = b("elipsa", if j == 1 then MGLA:Lerp(KREM, 0.25) else MGLA:Lerp(LILA, j * 0.12))
				end
				l[i] = o
			end
			return function(wiek)
				local baza = kuKamerze(c)
				for _, o in l do
					local u = math.clamp((wiek - o.o) / (czas * 0.68), 0, 1)
					local g = o.w * math.min(1, u * 5) * (1 - u ^ 3)
					local cf = baza * CFrame.new(o.x + math.sin(wiek * 6 + o.f) * 0.16 * u, (0.9 + 2.3 * u) * q, o.z) * CFrame.Angles(0, 0, 0.16 * math.sin(wiek * 7 + o.f))
					for j, w in OGON do
						local x = w[1] * o.zn * (1 + 0.35 * u)
						ust(o.b[j], Vector3.new(w[3], w[4], w[3] * 0.8) * g, cf * CFrame.new(x * g, w[2] * g, 0) * CFrame.Angles(0, 0, rad(w[5] * o.zn)))
					end
				end
			end
		end)
	end

	------------------------------------------------------------------ scenka
	Scenki.chmura_muchomora = {
		-- zamach: zarodniki zlatują się pod kapelusz, spod ronda uchodzi para, laska wali w ziemię
		start = function(fx, k)
			local A = k.A
			local T = math.max(0.12, k.czas)
			local function kapelusz0(): Vector3
				local p = A:punkt("Pocisk")
				return if p then p.Position + Vector3.new(0, -0.6, 0) else A:cfZiemi().Position + Vector3.new(0, A.wpis.wysokosc * 0.8, 0)
			end
			ruch(fx, T, function(b)
				local l = {}
				for i = 1, 12 do
					l[i] = { p = b("blok", if i % 3 == 0 then LILA else BLASK, if i % 3 == 0 then GLADKI else NEON), o = (i - 1) / 12 * 0.5, a = i * 2.4, y = r(-0.9, 0.9), R = r(2, 2.9), w = r(0.3, 0.46) }
				end
				return function(wiek)
					local c = kapelusz0()
					for _, o in l do
						local u = math.clamp((wiek / T - o.o) / 0.46, 0, 1)
						local R = o.R * (1 - u * u)
						local a = o.a + u * 2.6
						zarodnik(o.p, c + Vector3.new(math.cos(a) * R, o.y * R * 0.7, math.sin(a) * R), if u <= 0 or u >= 1 then 0 else o.w * math.min(1, u * 5) * (1 - 0.5 * u), a)
					end
				end
			end)
			-- para spod ronda: coraz większe obłoczki, zaraz wybuchnie
			for i = 1, 5 do
				po(fx, T * (0.42 + 0.1 * i), function()
					local c = kapelusz0()
					local a = i * 2.2
					local v = Vector3.new(math.cos(a), 0.35, math.sin(a))
					kleby(fx, { { poz = c + v * 1.15, v = v * 3.4, r = 0.13 + 0.035 * i, zycie = 0.26, paleta = { OBLOKI[i], OBLOKI[i] } } }, 5, 1.5)
				end)
			end
			-- uderzenie laski: kurz spod jej końca
			po(fx, math.max(0, T - 0.05), function()
				local p = A:punkt("Bron")
				local z = A:cfZiemi().Position
				local c = if p then Vector3.new(p.Position.X, z.Y, p.Position.Z) else z + k.kier
				local lista = {}
				for i = 1, 6 do
					local a = i / 6 * 6.283
					lista[i] = { poz = c + Vector3.new(math.cos(a) * 0.3, 0.2, math.sin(a) * 0.3), v = Vector3.new(math.cos(a) * 5, 1.2, math.sin(a) * 5), r = r(0.2, 0.32), zycie = 0.34, paleta = { hex("#E2CB9C"), hex("#B8965F") } }
				end
				kleby(fx, lista, 4.5, 1)
			end)
		end,

		-- wypuszczenie: fala obłoczków spod kapelusza goni kulę zarodników
		wypuszczenie = function(fx, k)
			local q = skala(k)
			local T = math.max(0.1, k.czas)
			local p0 = wylot(k)
			local p1 = gdzie(k, q) + Vector3.new(0, 0.8 * q, 0)
			local bok = k.kier:Cross(Vector3.yAxis)
			local LUK = 1.35
			local function tor(u: number): Vector3
				return p0:Lerp(p1, u) + Vector3.new(0, LUK * 4 * u * (1 - u), 0)
			end
			-- para spod pokrywki: wieniec obłoczków na boki i słup, który trzyma kapelusz w górze
			local wieniec = {}
			for i = 1, 9 do
				local a = i / 9 * 6.283 + r(-0.15, 0.15)
				local v = Vector3.new(math.cos(a), r(0, 0.3), math.sin(a))
				wieniec[i] = { poz = p0 - k.kier * 0.45 + v * 0.7, v = v * r(8, 11), r = r(0.34, 0.5), zycie = r(0.3, 0.42), paleta = { OBLOKI[i % 7 + 1], OBLOKI[(i + 1) % 7 + 1] } }
			end
			kleby(fx, wieniec, 6.5, 2)
			ruch(fx, 0.36, function(b)
				local l = {}
				for i = 1, 5 do
					l[i] = { p = b("kula", OBLOKI[i + 1]), a = i * 2.4, w = r(0.8, 1.1) }
				end
				return function(wiek)
					local g = math.min(1, wiek * 14) * (1 - gladko((wiek - 0.25) / 0.1))
					for i, o in l do
						local a = o.a + wiek * 10
						ust(o.p, Vector3.one * o.w * g, CFrame.new(p0 - k.kier * 0.5 + Vector3.new(math.cos(a) * 0.62, 0.22 * math.sin(wiek * 21 + i * 2), math.sin(a) * 0.62)))
					end
				end
			end)
			-- kula zarodników na czele fali
			ruch(fx, T, function(b)
				local rys = kula(b)
				return function(wiek, u)
					local w = 1.8 * q * (0.35 + 0.65 * math.min(1, wiek / 0.12))
					rys(CFrame.new(tor(u)) * CFrame.fromAxisAngle(bok, wiek * -9) * CFrame.Angles(0, 0.5, 0.2), w)
				end
			end)
			-- fala za kulą: gruba z przodu, cienka na końcu, toczy się wokół toru; na grzbiecie jadą trzy muchomorki.
			-- Pod koniec lotu ogon dogania czoło i cała fala wali się na cel.
			ruch(fx, T + 0.13, function(b)
				local fala, gr, zar = {}, {}, {}
				for i = 1, 14 do
					local s = (i - 1) / 13
					fala[i] = { p = b("kula", OBLOKI[(i * 3) % 7 + 1]), lag = 0.09 + 0.43 * s, w = (1.72 - 1.12 * s) * q * r(0.92, 1.08), a = i * 2.4, R = if i % 3 == 2 and i < 9 then 0 else 0.7 * (1 - 0.72 * s) * q }
				end
				for i, nr in { 2, 5, 8 } do -- te kłęby jadą środkiem toru (R = 0), żeby grzybek miał na czym stać
					gr[i] = { rys = grzybek(b, false, if i == 2 then ROZ:Lerp(FIOLET, 0.5) else FIOLET), lag = fala[nr].lag, w = fala[nr].w, h = (1.25 - 0.2 * i) * q, k = ({ 0.12, -0.28, -0.5 })[i] }
				end
				for i = 1, 6 do
					zar[i] = { p = b("blok", BLASK, NEON), lag = 0.1 + 0.08 * i, d = Vector3.new(r(-0.5, 0.5), r(0.3, 1.2) * (if i % 3 == 0 then -1 else 1), r(-0.6, 0.6)) * q, w = r(0.2, 0.34) * q, o = r(0, 6) }
				end
				local function polozenie(lag: number, wiek: number): (number, number)
					local czolo = wiek / T
					local u = czolo - lag * (1 - 0.72 * gladko((czolo - 0.72) / 0.36))
					return math.clamp(u, 0, 1), math.clamp(u * 9, 0, 1) * (1 - gladko((u - 0.93) / 0.1))
				end
				return function(wiek)
					for _, f in fala do
						local u, g = polozenie(f.lag, wiek)
						local a = f.a - wiek * 8
						ust(f.p, Vector3.one * f.w * g, CFrame.new(tor(u) + Vector3.new(0, math.sin(a) * f.R, 0) + bok * (math.cos(a) * f.R)))
					end
					for i, o in gr do
						local u, g = polozenie(o.lag, wiek)
						o.rys(kuKamerze(tor(u) + Vector3.new(0, (0.4 + 0.05 * math.sin(wiek * 20 + i)) * o.w * g, 0)) * CFrame.Angles(0, 0, o.k), o.h * g)
					end
					for _, o in zar do
						local u, g = polozenie(o.lag, wiek)
						zarodnik(o.p, tor(u) + o.d, o.w * g, o.o + wiek * 5)
					end
				end
			end)
			-- unik: kula pęka obok celu, bez wielkiego kapelusza
			if k.unik then
				local c, z = gdzie(k, q), k.ziemia
				po(fx, T, function()
					kwiat(fx, c, q * 0.8, 0.3)
					odlamki(fx, c + Vector3.new(0, 0.6, 0), q * 0.85, 6, z.Y)
					dymki(fx, c, q * 0.8, 2, 0.6)
				end)
			end
		end,

		trafienie = function(fx, k)
			local q = skala(k)
			local D, z = k.D, k.ziemia
			local c = gdzie(k, q)
			local wzrost = wzrostCelu(D)
			K.blysk(fx, D, FIOLET, 0.09)
			kwiat(fx, c, q, 0.27)
			odlamki(fx, c + Vector3.new(0, 0.7 * q, 0), q, 8, z.Y)
			po(fx, 0.13, function() -- czarcie koło dopiero, gdy fala zniknie
				czarcieKolo(fx, z, 2.35 * q, q, 0.9, 6)
			end)

			-- obłoczki strzelają z kwiatu w górę i zbierają się nad głową
			ruch(fx, 0.34, function(b)
				local l = {}
				for i = 1, 8 do
					local a = i / 8 * 6.283 + 0.4
					l[i] = { p = b("kula", OBLOKI[i % 7 + 1]), o = (i - 1) % 4 * 0.022, r = r(0.36, 0.56) * q, x = math.cos(a) * 1.7 * q, z = math.sin(a) * 1.5 * q }
				end
				return function(wiek)
					local g = D:cfZiemi().Position
					for _, o in l do
						local u = math.clamp((wiek - o.o) / 0.24, 0, 1)
						local e = wybicie(u)
						local rozchyl = math.sin(math.pi * math.min(1, u * 0.86))
						local p = c:Lerp(g, e) + Vector3.new(o.x * rozchyl, 0.4 + (wzrost + 0.2) * e, o.z * rozchyl)
						ust(o.p, Vector3.one * 2 * o.r * math.min(1, u * 6) * (1 - gladko((u - 0.6) / 0.4)), CFrame.new(p))
					end
				end
			end)

			-- wielki kapelusz: nadmuchuje się nad głową, oddycha, na koniec zwija się na jej czubek
			local NAD = 0.38 -- środek kapelusza nad czubkiem uszu; wyżej wchodzi pod paski życia
			local srodek = z + Vector3.new(0, wzrost + NAD * q, 0)
			po(fx, 0.06, function()
				ruch(fx, 0.8, function(b)
					local rys = kapelusz(b)
					return function(wiek, _, d)
						local cel = D:cfZiemi().Position + Vector3.new(0, wzrost + NAD * q, 0)
						srodek = srodek:Lerp(cel, 1 - math.exp(-9 * d))
						local a = math.clamp(wiek / 0.24, 0, 1)
						local g = if a <= 0 then 0 else sprezyscie(a)
						local kon = gladko((wiek - 0.62) / 0.15)
						local oddech = 0.045 * math.sin((wiek - 0.24) * 15) * (1 - a * 0.35)
						local R = 2.4 * q * g * (1 - kon) * (1 + oddech)
						local wys = (1 + 0.22 * math.sin(math.pi * a)) * (1 - 1.6 * oddech)
						local cf = kuKamerze(srodek + Vector3.new(0, (-1 * (1 - math.min(g, 1)) - 0.55 * kon) * q, 0)) * CFrame.Angles(rad(-4), 0, rad(-3) + oddech * 0.6)
						rys(cf, R, wys, if wiek > 0.12 then sprezyscie((wiek - 0.12) / 0.16) else 0)
					end
				end)
			end)
			-- spod kapelusza sypią się limonkowe zarodniki
			po(fx, 0.24, function()
				ruch(fx, 0.62, function(b)
					local zar = {}
					for i = 1, 12 do
						zar[i] = { p = b("blok", if i % 4 == 0 then BLASK2 else BLASK, NEON), o = (i - 1) / 12 * 0.26, a = i * 2.4, R = 0.42 + 0.5 * ((i * 5) % 7) / 7, w = r(0.24, 0.4) * q, f = r(0, 6) }
					end
					return function(wiek)
						local dol = D:cfZiemi().Position.Y + 0.12
						local gora = srodek.Y - 0.35 * q
						for _, o in zar do
							local u = math.clamp((wiek - o.o) / 0.36, 0, 1)
							local s = if u <= 0 then 0 else o.w * math.min(1, u * 7) * (if u > 0.86 then (1 - u) / 0.14 else 1)
							zarodnik(o.p, Vector3.new(srodek.X + math.cos(o.a) * o.R * 2.3 * q, gora + (dol - gora) * (0.35 * u + 0.65 * u * u), srodek.Z + math.sin(o.a) * o.R * 2.3 * q), s, o.f + wiek * 6)
						end
					end
				end)
			end)
			po(fx, 0.76, function() -- pyk: zwinięty kapelusz puszcza kilka obłoczków
				local g = D:cfZiemi().Position + Vector3.new(0, wzrost, 0)
				local lista = {}
				for i = 1, 6 do
					local a = i / 6 * 6.283
					lista[i] = { poz = g + Vector3.new(math.cos(a) * 0.4, 0, math.sin(a) * 0.4), v = Vector3.new(math.cos(a) * 4.5, 1.4, math.sin(a) * 4.5), r = r(0.18, 0.3) * q, zycie = 0.32, paleta = { OBLOKI[i], OBLOKI[i] } }
				end
				kleby(fx, lista, 5, 1)
			end)

			-- niski wieniec malinowych obłoczków przy nogach
			po(fx, 0.08, function()
				ruch(fx, 0.52, function(b)
					local l = {}
					for i = 1, 9 do
						l[i] = { p = b("elipsa", ({ ROZ, SLIWKA, FIOLET })[i % 3 + 1]), a = i / 9 * 6.283, w = r(0.62, 0.9) * q, R = r(0.9, 1.1) }
					end
					return function(wiek, u)
						local R = (0.9 + 1.15 * wybicie(u)) * q
						for _, o in l do
							local g = o.w * wybicie(wiek / 0.1) * (1 - u ^ 3)
							ust(o.p, Vector3.new(1.15, 0.8, 1.15) * g, CFrame.new(z + Vector3.new(math.cos(o.a) * R * o.R, g * 0.3, math.sin(o.a) * R * o.R)))
						end
					end
				end)
			end)
			po(fx, 0.44, function()
				dymki(fx, z, q, 3, 0.74)
			end)
		end,
	}

	------------------------------------------------------------------ status: krzywy muchomorek na głowie (POISON)
	-- Rośnie z tylnej krawędzi głowy i wygina się za plecy kota: nie zasłania twarzy, a na zbliżeniu wystaje między
	-- paskiem życia a znaczkiem VS (na czubku głowy chował się pod nimi — nagranie 23.12.2026).
	local GORA_GLOWY, TYL_GLOWY = 0.6, 0.4 -- od środka części Head (głowa kota ma 1,3 wysokości i 1,4 głębokości)
	local KROPKI_STATUSU = { { -38, 16, 0.26, true }, { 4, 30, 0.42 }, { 50, 12, 0.28 }, { 176, 22, 0.4 } } -- true: na liliowym świetle
	local ZACIEKI = { { -58, 0.7 }, { 34, 0.5 }, { 88, 0.86 } }
	local function wygladMuchomor(fx, aktor)
		local o = K.nowyStatus(fx, aktor, 0.5)
		local q = math.clamp(wzrostCelu(aktor) / 4.4, 1, 1.9)
		local dolny, gorny = o:bryla("elipsa", TRZON, GLADKI), o:bryla("elipsa", TRZON, GLADKI)
		local spod, rondo, czub, swiatlo = o:bryla("elipsa", SLIWKA, GLADKI), o:bryla("elipsa", FIOLET, GLADKI), o:bryla("elipsa", FIOLET, GLADKI), o:bryla("elipsa", LILA, GLADKI)
		local kropki, krople, bable = {}, {}, {}
		for i, k in KROPKI_STATUSU do
			local p, rot
			if k[4] then
				p, rot = naElipsie(0.33, 0.33, 0.33, k[1], k[2])
				p += Vector3.new(-0.18, 0.14, 0.2)
			else
				p, rot = naElipsie(0.56, 0.5, 0.56, k[1], k[2])
			end
			kropki[i] = { p = o:bryla("elipsa", KREM, GLADKI), poz = p, rot = rot, w = k[3] }
		end
		for i, k in ZACIEKI do -- zacieki limonkowej trucizny: glut na rondzie, strużka i kropla na jej końcu
			krople[i] = { g = o:bryla("elipsa", LIMA, GLADKI), s = o:bryla("elipsa", LIMA, GLADKI), k = o:bryla("kula", LIMA, GLADKI), a = rad(k[1]), dl = k[2], f = i * 0.37 }
		end
		for i = 1, 4 do
			bable[i] = { p = o:bryla("blok", if i % 2 == 0 then BLASK2 else BLASK, NEON), f = i / 4, x = ({ -0.6, 0.42, -0.16, 0.66 })[i], w = ({ 0.3, 0.24, 0.34, 0.2 })[i] }
		end
		local model = aktor.model
		local kosc = model and model:FindFirstChild("Head")
		local wyrost: Vector3? = nil -- środek kapelusza z ostatniej klatki (stąd leci obłok przy tyknięciu trucizny)
		function o:rysuj(cf, _)
			local stopa: CFrame
			if kosc and kosc:IsA("BasePart") then
				stopa = kosc.CFrame * CFrame.new(0, GORA_GLOWY, TYL_GLOWY)
			else
				stopa = cf * CFrame.new(0, self.w.wysokosc * 0.79, self.w.glebokosc * 0.2)
			end
			-- zawsze tą samą stroną do widza; m = w którą stronę ekranu są plecy kota (−1 w lewo, 1 w prawo)
			local puls = self.pulsy / 0.5
			local g = q * sprezyscie(self.wiek / 0.3)
			local zg = 0.28 * math.sin(puls * 9.4) * puls -- przysiad i wyciągnięcie przy tyknięciu trucizny
			local sz, wy = g * (1 + zg), g * (1 - zg)
			local kiwa = math.sin(self.wiek * 2.6) * 0.07
			local pion = kuKamerze(stopa.Position)
			local m = math.clamp(stopa.LookVector:Dot(pion.LookVector:Cross(Vector3.yAxis)) * -1.7, -1, 1)
			local baza = pion * CFrame.Angles(0, 0, kiwa)
			-- trzon: najpierw w bok zza głowy, potem kolanko i w górę
			local a1, a2 = 0.98 * m, 0.1 * m
			local kolano = Vector3.new(math.sin(a1), math.cos(a1), 0) * 0.54
			local szyja = kolano + Vector3.new(math.sin(a2), math.cos(a2), 0) * 0.42
			ust(dolny, Vector3.new(0.42 * sz, 0.92 * wy, 0.42 * sz), baza * CFrame.new(kolano * 0.5 * g) * CFrame.Angles(0, 0, a1 * -1))
			ust(gorny, Vector3.new(0.38 * sz, 0.8 * wy, 0.38 * sz), baza * CFrame.new((kolano + szyja) * 0.5 * g) * CFrame.Angles(0, 0, a2 * -1))
			local kap = baza * CFrame.new(szyja.X * g, (szyja.Y + 0.06) * wy, 0) * CFrame.Angles(rad(4), 0, -0.26 * m - kiwa)
			wyrost = kap.Position
			ust(spod, Vector3.new(1.24 * sz, 0.4 * wy, 1.24 * sz), kap * CFrame.new(0, -0.1 * wy, 0))
			ust(rondo, Vector3.new(1.4 * sz, 0.62 * wy, 1.4 * sz), kap * CFrame.new(0, 0.04 * wy, 0))
			ust(czub, Vector3.new(1.12 * sz, wy, 1.12 * sz), kap * CFrame.new(-0.02 * g, 0.18 * wy, 0))
			ust(swiatlo, Vector3.new(0.66 * sz, 0.66 * wy, 0.66 * sz), kap * CFrame.new(-0.2 * g, 0.32 * wy, 0.2 * g))
			for _, k in kropki do
				ust(k.p, Vector3.new(0.16, k.w, k.w) * g, kap * CFrame.new(k.poz.X * sz - 0.02 * g, k.poz.Y * wy + 0.18 * wy, k.poz.Z * sz) * k.rot)
			end
			for _, k in krople do
				-- strużka rośnie, na końcu wisi kropla; potem kropla odrywa się i spada
				local u = (self.wiek * (0.55 + 0.9 * puls) + k.f) % 1
				local dl = k.dl * (0.35 + 0.65 * math.min(1, u / 0.6)) * g
				local x = kap * CFrame.new(math.sin(k.a) * 0.65 * sz, 0, math.cos(k.a) * 0.65 * sz)
				local gora = x.Position
				ust(k.g, Vector3.new(0.42, 0.26, 0.28) * g, x * CFrame.Angles(0, k.a, 0))
				ust(k.s, Vector3.new(0.2 * g, dl + 0.2 * g, 0.19 * g), CFrame.new(gora + Vector3.new(0, dl * -0.5, 0)))
				local spada = math.max(0, u - 0.62) / 0.38
				ust(k.k, Vector3.one * 0.29 * g * (0.6 + 0.4 * math.min(1, u * 2)) * (1 - spada ^ 3), CFrame.new(gora + Vector3.new(0, dl * -1 - 2.2 * spada * spada, 0)))
			end
			-- bąble wstają zza kapelusza, więc go nie zasłaniają
			for _, k in bable do
				local u = (self.wiek * (0.5 + 0.9 * puls) + k.f) % 1
				local w = k.w * g * math.min(1, u * 5) * (if u > 0.86 then (1 - u) / 0.14 else 1) * (1 + 0.35 * puls)
				zarodnik(k.p, (baza * CFrame.new((szyja.X + k.x + 0.08 * math.sin(self.wiek * 5 + k.f * 9)) * g, (szyja.Y + 0.1 + 0.95 * u) * g, -0.55 * g)).Position, w, k.x)
			end
		end
		function o:buch(cf)
			local g = wyrost or cf.Position + Vector3.new(0, wzrostCelu(aktor), 0)
			local lista = {}
			for i = 1, 7 do
				local a = i / 7 * 6.283
				lista[i] = { poz = g + Vector3.new(math.cos(a) * 0.35, 0, math.sin(a) * 0.35), v = Vector3.new(math.cos(a) * 4.4, r(1, 4), math.sin(a) * 4.4), r = r(0.13, 0.24) * q, zycie = r(0.32, 0.5),
					paleta = if i % 2 == 0 then { LIMA, BLASK2 } else { LILA, FIOLET } }
			end
			kleby(fx, lista, 3, -8)
		end
		return o
	end
	Efekty.WYGLADY.muchomor_na_glowie = wygladMuchomor
end

function M.zarejestruj(Efekty, ScenkiWalki)
	zbuduj(ScenkiWalki.narzedzia, ScenkiWalki.SCENKI, Efekty)
end

return M
