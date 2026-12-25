-- Świat w liczbach: jeden korytarz między ścianami. Wszystko w układzie lobby: rząd sześciu zagród (+Z) → plac → łąka → pustynia → candy (coraz dalej w −Z).
-- Boisko każdego pasa ma ten sam układ osi, tylko przesunięty: punkt boiska = punkt lobby − V3(0, 0, Z[nr]). Posadzka wszędzie na y = 0.
-- Gdzie świat stoi naprawdę, wie u klienta Swiat.luau (Swiat.lobby(), Swiat.pas(nr)); CF to tylko miejsce na start (używa go serwer).
-- Każdy CFrame stoi na ziemi i patrzy (−Z) tam, gdzie przód: sprzedawca na gracza, zagroda na plac.
local B = require(script.Parent.BoiskoDane)
local V3, CF, KAT, PI = Vector3.new, CFrame.new, CFrame.Angles, math.pi
local floor, sqrt, abs, sin, cos, min, max = math.floor, math.sqrt, math.abs, math.sin, math.cos, math.min, math.max
local D = {}

---------------------------------------------------------------- pasy
D.KROK = 126 -- od początku pasa do początku następnego
D.Z = { -116, -242, -368 } -- łąka, pustynia, candy (kolejność jak Katalog.STREFY)
D.CF = B.CF * CF(0, 0, -D.Z[1])
D.HX = 73 -- wewnętrzna strona ścian: |x|
-- w układzie boiska:
D.OD, D.DO = 72, -54 -- pas zajmuje z od OD (wejście) do DO (tu zaczyna się następny)
D.PLOT = { x = 27.6, z0 = -35.1, z1 = 59.4, wejscie = { 17, 23.6, 23.6 } } -- linie płotu wokół murawy; wejscie: połowa szerokiej przerwy z tyłu (dalej mieszczą się w niej obie ścieżki spod łuków)
D.PRZEJSCIE = { x = 18, szer = 10, luk = -53.5 } -- przerwy po obu stronach bramki i łuki nad nimi
D.PODWORKO = { x = 9.5, z = -51.6 } -- puste miejsce za bramką dla obron skilli: |x| i dokąd sięga
D.KONIEC = -80 -- ściana za ostatnim pasem
D.TYL = 76 -- ściana za zagrodami (układ lobby)

---------------------------------------------------------------- plac
D.START = V3(0, 0, 6)
D.KAT = 0 -- na starcie kotek patrzy w −Z, na pasy
D.KAMERA = { V3(0, 12, 30), V3(0, 4.2, 6), 50 } -- podpowiedź na start: skąd, na co, FOV
D.PLAC = { x0 = -62, x1 = 62, z0 = -20, z1 = 34 } -- wolne miejsce na trening: bez kolizji, wszystko płaskie
D.GRANICE = { x0 = -70, x1 = 70, z0 = D.Z[#D.Z] + D.PLOT.z0, z1 = 72 } -- dokąd w ogóle dojdzie kotek

local function przod(cf, d) return (cf * CF(0, 0, -d)).Position end

---------------------------------------------------------------- sklepy: budynek 20 × 12, lada z przodu, krąg wejścia przed ladą; środek placu zostaje wolny
D.SKLEPY = {}
for id, w in { buty = { -60.2, -30.5, PI + 0.34 }, bramki = { -39.2, -36, PI + 0.13 }, notatniki = { 39.2, -36, PI - 0.13 } } do
	local cf = CF(w[1], 0, w[2]) * KAT(0, w[3], 0)
	D.SKLEPY[id] = {
		cf = cf, szer = 20, gl = 12, -- budynek
		p = przod(cf, 11.5), r = 3.4, -- krąg wejścia
		kasa = cf * CF(0, 0.65, -2.4), -- sprzedawca stoi za ladą; jego głowa jest ok. 5 studów wyżej
	}
end
D.POMNIK = CF(59.5, 0, -30.5) * KAT(0, PI - 0.34, 0) -- złoty kotek z piłką, na czwartym miejscu

---------------------------------------------------------------- zagrody: cf to środek podłoża, −Z to wejście (na plac)
D.ZAGRODY = {}
D.WEJSCIE = 8 -- szerokość wejścia do zagrody
for i = 1, 6 do
	local cf = CF(-60 + 24 * (i - 1), 0, 57.5)
	D.ZAGRODY[i] = {
		cf = cf, szer = 20, gl = 27, -- szer wzdłuż wejścia, gl w głąb
		tabliczka = cf * CF(0, 0, -13.5), -- szyld nad wejściem
		ulepsz = { p = przod(cf, 18.5), r = 3 }, -- tu właściciel wciska E
	}
end

---------------------------------------------------------------- kolizje: { x, z, r } to koło, { x, z, sx, sz, kat } to prostokąt o pełnych bokach sx, sz obrócony jak CFrame.Angles(0, kat, 0)
D.KOLIZJE = {}
local function kolo(x, z, r) table.insert(D.KOLIZJE, { x = x, z = z, r = r }) end
local function prost(cf, sx, sz)
	local l = cf.LookVector
	table.insert(D.KOLIZJE, { x = cf.X, z = cf.Z, sx = sx, sz = sz, kat = math.atan2(-l.X, -l.Z) })
end
local function pole(x0, x1, z0, z1) prost(CF((x0 + x1) / 2, 0, (z0 + z1) / 2), x1 - x0, z1 - z0) end
for _, s in D.SKLEPY do prost(s.cf, s.szer, s.gl + 1.6) end
kolo(D.POMNIK.X, D.POMNIK.Z, 6.6)
for _, z in D.ZAGRODY do
	local s, g = z.szer / 2, z.gl / 2
	prost(z.cf * CF(0, 0, g), z.szer + 1, 1.2)
	for _, x in { -1, 1 } do
		prost(z.cf * CF(x * s, 0, 0), 1.2, z.gl + 1)
		prost(z.cf * CF(x * (s + D.WEJSCIE / 2) / 2, 0, -g), s - D.WEJSCIE / 2, 1.2)
	end
end
for _, x in { 0, -24, 24, -48, 48 } do pole(x - 2, x + 2, 44, 73) end -- między zagrodami latarnie i krzewy
for _, x in { -1, 1 } do
	local function bok(x0, x1, z0, z1) pole(min(x * x0, x * x1), max(x * x0, x * x1), z0, z1) end
	bok(28.2, 90, -66, -36) -- zieleń za sklepami: na łąkę wchodzi się tylko środkiem
	bok(69, 90, -40, -18)
	bok(70, 90, 44, 73)
	local P, J, G = D.PLOT, D.PRZEJSCIE, D.PODWORKO
	for nr, z in D.Z do
		local ost = nr == #D.Z
		bok(P.wejscie[nr], P.x + 6, z + P.z1 - 0.45, z + P.z1 + 0.45) -- płot z tyłu murawy
		if ost then
			bok(0, P.x + 6, z - 60, z + P.z0 + 0.45) -- za candy nie ma już nic
		else
			bok(G.x - 0.5, J.x - J.szer / 2, z + P.z0 - 0.45, z + P.z0 + 0.45) -- płot przy linii bramki, po obu stronach przejścia
			bok(J.x + J.szer / 2, P.x + 6, z + P.z0 - 0.45, z + P.z0 + 0.45)
			bok(11.3 - 2, 11.3 + 2, z + J.luk - 2.2, z + J.luk + 2.2) -- nogi łuku
			bok(24.7 - 2, P.x + 6, z + J.luk - 2.2, z + J.luk + 2.2)
		end
	end
end
for nr, z in D.Z do
	pole(-8.4, 8.4, z - 37, z - 29) -- bramka razem z miejscem bramkarza
	if nr < #D.Z then pole(-D.PODWORKO.x - 0.5, D.PODWORKO.x + 0.5, z + D.DO - 1.5, z + D.PLOT.z0) end -- podwórko za bramką
end

-- kolizje w kubełkach wzdłuż z: jedno zapytanie patrzy tylko na to, co jest blisko
local KUBEL, ZAPAS = 14, 6 -- ZAPAS: największy promień, o jaki wolno pytać
local kubelki = {}
for _, k in D.KOLIZJE do
	local h = k.r
	if not h then
		k.s, k.c = sin(k.kat), cos(k.kat)
		h = abs(k.s) * k.sx / 2 + abs(k.c) * k.sz / 2
	end
	for i = floor((k.z - h - ZAPAS) / KUBEL), floor((k.z + h + ZAPAS) / KUBEL) do
		kubelki[i] = kubelki[i] or {}
		table.insert(kubelki[i], k)
	end
end
local PUSTY = {}
local G = D.GRANICE
local WASKO = D.Z[1] + D.OD -- od tego miejsca w −Z korytarz jest tak szeroki jak płot boiska
-- wypycha kotka (koło o promieniu r ≤ 6) z kolizji całego świata i pilnuje granic; p w układzie lobby
function D.wypchnij(p, r)
	local x, z = p.X, p.Z
	for _ = 1, 3 do
		local x0, z0 = x, z
		for _, k in kubelki[floor(z / KUBEL)] or PUSTY do
			local dx, dz = x - k.x, z - k.z
			if k.r then
				local d, m = sqrt(dx * dx + dz * dz), k.r + r
				if d < m then
					if d < 1e-3 then dx, dz, d = 0, 1, 1 end
					x, z = k.x + dx / d * m, k.z + dz / d * m
				end
			else
				local s, c = k.s, k.c
				local u, w = dx * c - dz * s, dx * s + dz * c -- układ prostokąta
				local hu, hw = k.sx / 2, k.sz / 2
				local eu, ew = u - min(max(u, -hu), hu), w - min(max(w, -hw), hw)
				local d2 = eu * eu + ew * ew
				if d2 < r * r then
					if d2 > 1e-6 then
						local q = r / sqrt(d2) - 1
						u, w = u + eu * q, w + ew * q
					elseif hu - abs(u) < hw - abs(w) then -- środek kotka w bryle: najkrótszą drogą na zewnątrz
						u = (if u < 0 then -1 else 1) * (hu + r)
					else
						w = (if w < 0 then -1 else 1) * (hw + r)
					end
					x, z = k.x + u * c + w * s, k.z - u * s + w * c
				end
			end
		end
		local gx = (if z < WASKO then D.PLOT.x - 0.4 else G.x1) - r
		x, z = min(max(x, -gx), gx), min(max(z, G.z0 + r), G.z1 - r)
		if abs(x - x0) + abs(z - z0) < 1e-4 then break end
	end
	return V3(x, p.Y, z)
end
return D
