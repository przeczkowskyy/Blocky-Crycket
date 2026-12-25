-- Lobby w liczbach. Wszystko w układzie lobby (świat = LobbyDane.CF * x): plac w środku, trzy sklepy przy −Z, trzy bramy stref przy +Z,
-- po trzy zagrody z lewej (1–3) i z prawej (4–6). Posadzka leży na y = 0 wszędzie, także w zagrodach.
-- Każdy CFrame stoi na ziemi i patrzy (−Z) tam, gdzie przód: sprzedawca na gracza, brama i zagroda na plac.
local V3, CF, KAT, PI = Vector3.new, CFrame.new, CFrame.Angles, math.pi
local D = {}
D.CF = CF(3000, 0, 0)
D.START = V3(0, 0, 4)
D.KAT = 0 -- na starcie kotek patrzy w −Z, na sklepy
D.KAMERA = { V3(0, 12, 28), V3(0, 6.2, -14), 50 } -- podpowiedź na start: skąd, na co, FOV; mieszczą się w niej wszystkie trzy sklepy
D.PLAC = { x0 = -33, x1 = 33, z0 = -26, z1 = 40 } -- wolne miejsce na trening: bez kolizji, wszystko płaskie
D.GRANICE = { x0 = -62, x1 = 62, z0 = -52, z1 = 58 } -- dokąd sięga wyspa dla kotka

local function przod(cf, d) return (cf * CF(0, 0, -d)).Position end

---------------------------------------------------------------- sklepy: budynek 20 × 12, lada z przodu, krąg wejścia przed ladą
D.SKLEPY = {}
for id, w in { buty = { -27, -43, PI + 0.30 }, bramki = { 0, -46, PI }, notatniki = { 27, -43, PI - 0.30 } } do
	local cf = CF(w[1], 0, w[2]) * KAT(0, w[3], 0)
	D.SKLEPY[id] = {
		cf = cf, szer = 20, gl = 12, -- budynek
		p = przod(cf, 11.5), r = 3.4, -- krąg wejścia
		kasa = cf * CF(0, 0.65, -2.4), -- sprzedawca stoi za ladą; jego głowa jest ok. 5 studów wyżej
	}
end

---------------------------------------------------------------- bramy stref: p to środek portalu
D.BRAMY = {}
for id, w in { trawa = { -25, 49, -0.32 }, pustynia = { 0, 52, 0 }, candy = { 25, 49, 0.32 } } do
	local cf = CF(w[1], 0, w[2]) * KAT(0, w[3], 0)
	D.BRAMY[id] = { cf = cf, p = cf.Position, r = 4.2, szer = 9 } -- szer: przejście między słupami
end

---------------------------------------------------------------- zagrody: cf to środek podłoża, −Z to wejście (na plac)
D.ZAGRODY = {}
D.WEJSCIE = 8 -- szerokość wejścia do zagrody
for i = 1, 6 do
	local lewa = i <= 3
	local z = -19 + 24 * ((i - 1) % 3)
	local cf = CF(if lewa then -49 else 49, 0, z) * KAT(0, if lewa then -PI / 2 else PI / 2, 0)
	D.ZAGRODY[i] = { cf = cf, szer = 22, gl = 24, tabliczka = cf * CF(if lewa then 6.4 else -6.4, 0, -13.2) * KAT(0, if lewa then -0.6 else 0.6, 0) } -- szer wzdłuż wejścia, gl w głąb
end

---------------------------------------------------------------- kolizje: { x, z, r } to koło, { x, z, sx, sz, kat } to prostokąt o pełnych bokach sx, sz obrócony jak CFrame.Angles(0, kat, 0)
D.KOLIZJE = {}
local function kolo(p, r) table.insert(D.KOLIZJE, { x = p.X, z = p.Z, r = r }) end
local function prost(cf, sx, sz)
	local l = cf.LookVector
	table.insert(D.KOLIZJE, { x = cf.X, z = cf.Z, sx = sx, sz = sz, kat = math.atan2(-l.X, -l.Z) })
end
for _, s in D.SKLEPY do prost(s.cf, s.szer, s.gl + 1.6) end
for _, b in D.BRAMY do
	for _, z in { -1, 1 } do prost(b.cf * CF(z * (b.szer / 2 + 2), 0, 0), 4, 4) end
	prost(b.cf * CF(0, 0, 5), b.szer + 8, 4)
end
for _, z in D.ZAGRODY do
	local s, g = z.szer / 2, z.gl / 2
	prost(z.cf * CF(0, 0, g), z.szer + 1, 1.2)
	for _, x in { -1, 1 } do
		prost(z.cf * CF(x * s, 0, 0), 1.2, z.gl + 1)
		prost(z.cf * CF(x * (s + D.WEJSCIE / 2) / 2, 0, -g), s - D.WEJSCIE / 2, 1.2)
	end
	kolo(z.tabliczka.Position, 0.7)
end
for _, x in { -1, 1 } do -- rogi wyspy i przerwy między budynkami: drzewa i klomby, więc za sklepy i bramy nie da się wejść
	kolo(V3(x * 58, 0, -48), 15)
	kolo(V3(x * 41, 0, -47), 6)
	kolo(V3(x * 55, 0, 56), 13)
	kolo(V3(x * 39, 0, 54), 7)
	prost(CF(x * 13.6, 0, -47), 9, 8)
	prost(CF(x * 12.6, 0, 55), 9, 7)
	for _, z in { -31, -7, 17, 41 } do kolo(V3(x * 35.4, 0, z), 0.6) end -- latarnie
end

-- wypycha kotka (koło o promieniu r) z kolizji i pilnuje granic; p w układzie lobby
function D.wypchnij(p, r)
	local x, z = p.X, p.Z
	for _ = 1, 2 do
		for _, k in D.KOLIZJE do
			local dx, dz = x - k.x, z - k.z
			if k.r then
				local d, m = math.sqrt(dx * dx + dz * dz), k.r + r
				if d < m then
					if d < 1e-3 then dx, dz, d = 0, 1, 1 end
					x, z = k.x + dx / d * m, k.z + dz / d * m
				end
			else
				local s, c = math.sin(k.kat), math.cos(k.kat)
				local u, w = dx * c - dz * s, dx * s + dz * c -- układ prostokąta
				local hu, hw = k.sx / 2, k.sz / 2
				local nu, nw = math.clamp(u, -hu, hu), math.clamp(w, -hw, hw)
				local eu, ew = u - nu, w - nw
				local d = math.sqrt(eu * eu + ew * ew)
				if d < r then
					if d > 1e-3 then
						u, w = nu + eu / d * r, nw + ew / d * r
					elseif hu - math.abs(u) < hw - math.abs(w) then -- środek kotka w bryle: najkrótszą drogą na zewnątrz
						u = (if u < 0 then -1 else 1) * (hu + r)
					else
						w = (if w < 0 then -1 else 1) * (hw + r)
					end
					x, z = k.x + u * c + w * s, k.z - u * s + w * c
				end
			end
		end
	end
	local g = D.GRANICE
	return V3(math.clamp(x, g.x0 + r, g.x1 - r), p.Y, math.clamp(z, g.z0 + r, g.z1 - r))
end
return D
