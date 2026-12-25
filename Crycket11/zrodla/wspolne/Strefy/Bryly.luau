--!native
--!optimize 2
-- Bryły do map (lobby i strefy): gładkie, zaokrąglone siatki liczone w kodzie. Wzór powstaje raz, na mapie stoją jego kopie.
-- Wzór ma warstwy, każda o jednej barwie (`Color` części), a w wierzchołkach siedzi tylko cień 0–1. Dzięki temu ta sama siatka
-- wychodzi w dowolnych kolorach, a nastroje boiska („noc”, „papier”) przebarwiają ją tak samo jak zwykły klocek.
--   local k = Bryly.klocki(folder, barwy, uklad)
--   k.wzor("drzewo", function(w) w("pien", RGB(…)):walec(CF(0, 1, 0), 0.3, 2) w("korona", RGB(…)):kula(CF(0, 3, 0), V3(3, 3, 3)) end)
--   k.daj("drzewo", CF(5, 0, 5), 1.2, { korona = RGB(…) })
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local L = require(Wspolne:WaitForChild("Klocki"))
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, tan, pi, abs, max, min, sqrt = math.sin, math.cos, math.tan, math.pi, math.abs, math.max, math.min, math.sqrt
local TAU, Y = 2 * pi, Vector3.yAxis
local GLAD, NEON = Enum.Material.SmoothPlastic, Enum.Material.Neon
local KULA, WALEC, BLOK = Enum.PartType.Ball, Enum.PartType.Cylinder, Enum.PartType.Block
local B = {}

---------------------------------------------------------------- powierzchnie: p punkty, n normalne, j cień, t trójkąty
local Pow = {}
Pow.__index = Pow
local function wierz(s, p, n)
	local i = #s.p + 1
	s.p[i], s.n[i] = p, n
	return i
end
local function troj(s, a, b, c) -- strona zewnętrzna wynika z normalnych, więc kolejność punktów nie ma znaczenia
	local P, N = s.p, s.n
	local x = (P[b] - P[a]):Cross(P[c] - P[a])
	if x.Magnitude < 1e-8 then return end
	table.insert(s.t, if x:Dot(N[a] + N[b] + N[c]) < 0 then { a, c, b } else { a, b, c })
end
local function siec(s, w, nu, nv, zamknij) -- w[j][i]: numery wierzchołków
	for j = 1, nv do
		for i = 1, if zamknij then nu else nu - 1 do
			local q = i % nu + 1
			troj(s, w[j][i], w[j][q], w[j + 1][q])
			troj(s, w[j][i], w[j + 1][q], w[j + 1][i])
		end
	end
end
-- cień od dołu do góry każdej następnej bryły: 1 to pełna barwa
function Pow:cien(dol, gora)
	self.j0, self.j1 = dol, gora or dol
	return self
end
-- krycie od dołu do góry (warstwa musi mieć przezroczystość 0.02, inaczej Roblox go nie liczy)
function Pow:krycie(dol, gora)
	self.a0, self.a1 = dol, gora or dol
	self.a = self.a or {}
	return self
end
local function koniec(s, od)
	local a, b = math.huge, -math.huge
	for i = od, #s.p do
		local y = s.p[i].Y
		a, b = min(a, y), max(b, y)
	end
	local d = max(b - a, 1e-6)
	for i = od, #s.p do
		local x = (s.p[i].Y - a) / d
		s.j[i] = s.j0 + (s.j1 - s.j0) * x
		if s.a then s.a[i] = s.a0 + (s.a1 - s.a0) * x end
	end
	return s
end
function Pow:kula(cf, rozm, nu, nv)
	nu, nv = nu or 12, nv or 8
	local od, w, r = #self.p + 1, {}, rozm / 2
	for j = 1, nv + 1 do
		w[j] = {}
		local b = pi * ((j - 1) / nv - 0.5)
		for i = 1, nu do
			local a = i / nu * TAU
			local q = V3(cos(b) * cos(a), sin(b), cos(b) * sin(a))
			w[j][i] = wierz(self, cf * (q * r), (cf.Rotation * (q / r)).Unit)
		end
	end
	siec(self, w, nu, nv, true)
	return koniec(self, od)
end
-- prostopadłościan o zaokrąglonych krawędziach; g: ile odcinków na połowę łuku
function Pow:pudlo(cf, rozm, r, g)
	g = g or 1
	local od, h = #self.p + 1, rozm / 2
	r = min(r or 0.2, h.X, h.Y, h.Z)
	local obr = cf.Rotation
	local e = {}
	for i = g, 1, -1 do table.insert(e, { -1, tan(pi / 4 * i / g) }) end
	table.insert(e, { -1, 0 })
	table.insert(e, { 1, 0 })
	for i = 1, g do table.insert(e, { 1, tan(pi / 4 * i / g) }) end
	for o = 1, 3 do
		for _, z in { -1, 1 } do
			local w = {}
			for j, b in e do
				w[j] = {}
				for i, a in e do
					local sr, d
					if o == 1 then
						sr, d = V3(z * (h.X - r), a[1] * (h.Y - r), b[1] * (h.Z - r)), V3(z, a[1] * a[2], b[1] * b[2])
					elseif o == 2 then
						sr, d = V3(a[1] * (h.X - r), z * (h.Y - r), b[1] * (h.Z - r)), V3(a[1] * a[2], z, b[1] * b[2])
					else
						sr, d = V3(a[1] * (h.X - r), b[1] * (h.Y - r), z * (h.Z - r)), V3(a[1] * a[2], b[1] * b[2], z)
					end
					d = d.Unit
					w[j][i] = wierz(self, cf * (sr + d * r), obr * d)
				end
			end
			siec(self, w, #e, #e - 1, false)
		end
	end
	return koniec(self, od)
end
-- Placek: obrys (lista { x, z, nx, nz, u }) obciągnięty profilem { d, y }: d w bok od obrysu, y w górę; od dołu, przez bok, na wierzch.
-- y może być funkcją numeru punktu (krople lukru). Wierzch i spód zamykają się same, gdy `pelny` ~= false.
function Pow:placek(cf, obrys, profil, pelny)
	local od, n, obr = #self.p + 1, #obrys, cf.Rotation
	local function wys(y, i) return if type(y) == "function" then y(obrys[i], i) else y end
	local od2 = {} -- odcinki profilu z normalnymi
	for i = 1, #profil - 1 do
		local a, b = profil[i], profil[i + 1]
		local dd, dy = b[1] - a[1], wys(b[2], 1) - wys(a[2], 1)
		local m = max(sqrt(dd * dd + dy * dy), 1e-6)
		od2[i] = { dy / m, -dd / m, m }
	end
	local function rzad(q, x, y)
		local w = {}
		for i, o in obrys do
			w[i] = wierz(self, cf * V3(o[1] + o[3] * q[1], wys(q[2], i), o[2] + o[4] * q[1]), (obr * V3(o[3] * x, y, o[4] * x)).Unit)
		end
		return w
	end
	local function mieszaj(a, b) -- dłuższa ściana trzyma swoją normalną, więc płaskie zostaje płaskie, a krawędź wygląda na zaokrągloną
		local x, y = a[1] * a[3] + b[1] * b[3], a[2] * a[3] + b[2] * b[3]
		local m = max(sqrt(x * x + y * y), 1e-6)
		return x / m, y / m
	end
	local gora
	for i, s in od2 do
		local x0, y0, x1, y1 = s[1], s[2], s[1], s[2]
		local p, q = od2[i - 1], od2[i + 1]
		if p and p[1] * s[1] + p[2] * s[2] > 0.55 then x0, y0 = mieszaj(p, s) end
		if q and q[1] * s[1] + q[2] * s[2] > 0.55 then x1, y1 = mieszaj(s, q) end
		local a, b = rzad(profil[i], x0, y0), rzad(profil[i + 1], x1, y1)
		siec(self, { a, b }, n, 1, true)
	end
	if pelny ~= false then
		for _, q in { { profil[1], -1 }, { profil[#profil], 1 } } do
			local sx, sz = 0, 0
			for _, o in obrys do sx, sz = sx + o[1] / n, sz + o[2] / n end
			local sr = wierz(self, cf * V3(sx, wys(q[1][2], 1), sz), obr * V3(0, q[2], 0))
			gora = rzad(q[1], 0, q[2])
			for i = 1, n do troj(self, sr, gora[i], gora[i % n + 1]) end
		end
	end
	return koniec(self, od)
end
-- płaski pas wzdłuż obrysu, od d0 do d1 w bok (linie, krawężniki)
function Pow:pas(cf, obrys, d0, d1)
	local od, a, b, n = #self.p + 1, {}, {}, cf.YVector
	for i, o in obrys do
		a[i] = wierz(self, cf * V3(o[1] + o[3] * d0, 0, o[2] + o[4] * d0), n)
		b[i] = wierz(self, cf * V3(o[1] + o[3] * d1, 0, o[2] + o[4] * d1), n)
	end
	siec(self, { a, b }, #obrys, 1, true)
	return koniec(self, od)
end
-- płaska plama: wnętrze obrysu
function Pow:plama(cf, obrys, d)
	local od, a, n = #self.p + 1, {}, cf.YVector
	local sr = wierz(self, cf.Position, n)
	for i, o in obrys do a[i] = wierz(self, cf * V3(o[1] + o[3] * (d or 0), 0, o[2] + o[4] * (d or 0)), n) end
	for i = 1, #a do troj(self, sr, a[i], a[i % #a + 1]) end
	return koniec(self, od)
end
-- płaski łuk o szerokości w (linie boiska)
function Pow:luk(cf, R, w, od_, do_, n)
	local od, a, b, g = #self.p + 1, {}, {}, cf.YVector
	for i = 0, n do
		local f = od_ + (do_ - od_) * i / n
		a[i + 1] = wierz(self, cf * V3(cos(f) * (R - w / 2), 0, sin(f) * (R - w / 2)), g)
		b[i + 1] = wierz(self, cf * V3(cos(f) * (R + w / 2), 0, sin(f) * (R + w / 2)), g)
	end
	siec(self, { a, b }, n + 1, 1, false)
	return koniec(self, od)
end
-- miękki cień na ziemi: krycie gaśnie ku brzegowi
function Pow:plamka(cf, rx, rz, moc)
	self.a = self.a or {}
	self.a0, self.a1 = 1, 1
	local n, g, kr = 18, cf.YVector, {}
	local sr = wierz(self, cf.Position, g)
	kr[sr] = moc
	local w = {}
	for j, q in { { 0.62, 0.86 }, { 1, 0 } } do
		w[j] = {}
		for i = 1, n do
			local f = i / n * TAU
			w[j][i] = wierz(self, cf * V3(cos(f) * rx * q[1], 0, sin(f) * rz * q[1]), g)
			kr[w[j][i]] = moc * q[2]
		end
	end
	for i = 1, n do troj(self, sr, w[1][i], w[1][i % n + 1]) end
	siec(self, w, n, 1, true)
	koniec(self, sr)
	for i, x in kr do self.a[i] = x end
	return self
end
-- koci odcisk: poduszka i cztery palce, palcami w −Z, wypukłością w +Y
function Pow:lapa(cf, r, gr, nu)
	gr, nu = gr or 0.1, nu or 10
	self:kula(cf * CF(0, 0, 0.28 * r), V3(1.35 * r, gr, 1.1 * r), nu, 4)
	for _, q in { { -0.76, -0.24, 0.42 }, { -0.29, -0.72, 0.48 }, { 0.29, -0.72, 0.48 }, { 0.76, -0.24, 0.42 } } do
		self:kula(cf * CF(q[1] * r, 0, q[2] * r) * KAT(0, -q[1] * 0.5, 0), V3(q[3] * r, gr, q[3] * 1.3 * r), nu, 4)
	end
	return self
end
B.NA_PRZOD = KAT(-pi / 2, 0, 0) * KAT(0, pi, 0) -- kładzie odcisk na ścianie zwróconej w −Z, palcami do góry
local kola = {}
local function kolo(n) -- obrys o zerowym promieniu: sam kierunek, promień daje profil
	if not kola[n] then
		local o = {}
		for i = 1, n do
			local a = i / n * TAU
			o[i] = { 0, 0, cos(a), sin(a), i / n }
		end
		kola[n] = o
	end
	return kola[n]
end
B.kolo = function(r, n) return B.obrys(n or 40, function(u) return cos(u * TAU) * r, sin(u * TAU) * r end) end
function Pow:toczone(cf, profil, n) return self:placek(cf, kolo(n or 14), profil, false) end -- profil { promień, y }
function Pow:walec(cf, r, h, f, n) -- oś Y; f: ścięcie krawędzi
	f = min(f or 0.12, r * 0.9, h / 2)
	local a, b = -h / 2, h / 2
	return self:toczone(cf, { { 0, a }, { r - f, a }, { r - 0.3 * f, a + 0.3 * f }, { r, a + f }, { r, b - f }, { r - 0.3 * f, b - 0.3 * f }, { r - f, b }, { 0, b } }, n)
end
-- obwarzanek w płaszczyźnie XZ (oś Y); od, ile: wycinek w radianach
function Pow:obrecz(cf, R, r, nu, nv, od_, ile)
	nu, nv = nu or 24, nv or 8
	local od, w = #self.p + 1, {}
	local caly = ile == nil
	for i = 1, nu + 1 do
		w[i] = {}
		local a = (od_ or 0) + (ile or TAU) * (i - 1) / nu
		local e = V3(cos(a), 0, sin(a))
		for j = 1, nv do
			local b = j / nv * TAU
			local n = e * cos(b) + Y * sin(b)
			w[i][j] = wierz(self, cf * (e * R + n * r), cf.Rotation * n)
		end
	end
	siec(self, w, nv, nu, true)
	koniec(self, od)
	if not caly then
		for _, i in { 0, 1 } do
			local a = (od_ or 0) + ile * i
			self:kula(cf * CF(cos(a) * R, 0, sin(a) * R), V3(2, 2, 2) * r, nv, 4)
		end
	end
	return self
end
-- rura przez punkty; r: liczba albo funkcja 0–1
function Pow:rura(pkt, r, nv, bezKoncow)
	nv = nv or 8
	local od, w, n = #self.p + 1, {}, #pkt
	local u = nil
	local function prom(i) return if type(r) == "function" then r((i - 1) / (n - 1)) else r end
	for i = 1, n do
		local d = (pkt[min(n, i + 1)] - pkt[max(1, i - 1)]).Unit
		if not u then u = if abs(d.Y) < 0.9 then Y:Cross(d).Unit else Vector3.xAxis:Cross(d).Unit end
		u = (u - d * u:Dot(d)).Unit
		local v = d:Cross(u)
		w[i] = {}
		for j = 1, nv do
			local a = j / nv * TAU
			local q = u * cos(a) + v * sin(a)
			w[i][j] = wierz(self, pkt[i] + q * prom(i), q)
		end
	end
	siec(self, w, nv, n - 1, true)
	koniec(self, od)
	if not bezKoncow then
		for _, i in { 1, n } do self:kula(CF(pkt[i]), V3(2, 2, 2) * prom(i), nv, 4) end
	end
	return self
end
-- powłoka z funkcji f(u, v) → punkt; `srodek(u, v)`: punkt, od którego ma odchodzić normalna
function Pow:powloka(nu, nv, f, srodek, zamknij)
	local od, w, e = #self.p + 1, {}, 1e-3
	for j = 1, nv + 1 do
		w[j] = {}
		local v = (j - 1) / nv
		for i = 1, nu do
			local u = if zamknij then i / nu else (i - 1) / (nu - 1)
			local p = f(u, v)
			local n = (f(u + e, v) - f(u - e, v)):Cross(f(u, min(1, v + e)) - f(u, max(0, v - e)))
			local ku = p - srodek(u, v)
			n = if n.Magnitude > 1e-9 then n.Unit else ku.Unit
			w[j][i] = wierz(self, p, if n:Dot(ku) < 0 then -n else n)
		end
	end
	siec(self, w, nu, nv, zamknij)
	return koniec(self, od)
end
-- dwustronna płachta z siatki punktów w[j][i] (liście, płatki, sieć bramki)
function Pow:plachta(cf, w)
	local od, id = #self.p + 1, {}
	local obr = cf.Rotation
	for j, rz in w do
		id[j] = {}
		for i, p in rz do
			local a, b = rz[min(#rz, i + 1)] - rz[max(1, i - 1)], w[min(#w, j + 1)][i] - w[max(1, j - 1)][i]
			local n = a:Cross(b)
			n = if n.Magnitude > 1e-8 then n.Unit else Y
			if n.Y < 0 then n = -n end
			id[j][i] = wierz(self, cf * p, obr * n)
		end
	end
	local ile = #self.t
	siec(self, id, #w[1], #w - 1, false)
	for i = ile + 1, #self.t do -- druga strona
		local t = self.t[i]
		table.insert(self.t, { t[1], t[3], t[2] })
	end
	return koniec(self, od)
end

---------------------------------------------------------------- obrysy
-- prostokąt o połowach a, b i zaokrągleniu r; krok: najdłuższy odcinek prostych boków
function B.prost(a, b, r, luk, krok)
	local o = {}
	luk = luk or 5
	local rogi = { { a - r, b - r, 0 }, { -a + r, b - r, 1 }, { -a + r, -b + r, 2 }, { a - r, -b + r, 3 } }
	for q, c in rogi do
		for i = 0, luk do
			local f = (c[3] + i / luk) * pi / 2
			table.insert(o, { c[1] + cos(f) * r, c[2] + sin(f) * r, cos(f), sin(f) })
		end
		if krok then
			local p, d = o[#o], rogi[q % 4 + 1]
			local f = (d[3] % 4) * pi / 2
			local x1, z1 = d[1] + cos(f) * r, d[2] + sin(f) * r
			local n = math.ceil(sqrt((x1 - p[1]) ^ 2 + (z1 - p[2]) ^ 2) / krok)
			for i = 1, n - 1 do table.insert(o, { p[1] + (x1 - p[1]) * i / n, p[2] + (z1 - p[2]) * i / n, p[3], p[4] }) end
		end
	end
	for i, p in o do p[5] = i / #o end
	return o
end
-- dowolny zamknięty obrys: f(u) → x, z
function B.obrys(n, f)
	local o, znak = {}, 0
	for i = 1, n do
		local u = i / n
		local x, z = f(u)
		local x0, z0 = f(u - 1e-3)
		local x1, z1 = f(u + 1e-3)
		local tx, tz = x1 - x0, z1 - z0
		local m = max(sqrt(tx * tx + tz * tz), 1e-9)
		o[i] = { x, z, tz / m, -tx / m, u }
		znak += x * o[i][3] + z * o[i][4]
	end
	if znak < 0 then for _, p in o do p[3], p[4] = -p[3], -p[4] end end
	return o
end
function B.gwiazda(ramion, R, r, n) -- miękka gwiazdka, bez kolców
	return B.obrys(n or ramion * 8, function(u)
		local x = 0.5 + 0.5 * cos(u * TAU * ramion)
		local q = r + (R - r) * x ^ 1.25
		return sin(u * TAU) * q, cos(u * TAU) * q
	end)
end

---------------------------------------------------------------- siatka → część
local function czesc(s, mat, przezr)
	local em = L.siatka()
	local r = 0
	for _, p in s.p do r = max(r, abs(p.X), abs(p.Y), abs(p.Z)) end
	L.naroza(em, r + 0.02)
	local kol, kr = table.create(#s.p), table.create(#s.p)
	for i, j in s.j do kol[i], kr[i] = if s.kol then s.kol[i] else Color3.new(j, j, j), if s.a then s.a[i] or 1 else 1 end
	local A = Enum.MeshAttribute
	local w, n, c = em:BatchAdd(A.Vertex, s.p), em:BatchAdd(A.Normal, s.n), em:BatchAdd(A.Color, kol, kr)
	local tw, tn, tc = table.create(#s.t), table.create(#s.t), table.create(#s.t)
	for i, t in s.t do
		local x, y, z = t[1], t[2], t[3]
		tw[i], tn[i], tc[i] = { w[x], w[y], w[z] }, { n[x], n[y], n[z] }, { c[x], c[y], c[z] }
	end
	local f = em:BatchAdd(A.Face, tw)
	em:BatchSetFaceAttributes(f, tn)
	em:BatchSetFaceAttributes(f, tc)
	return L.czesc(em, mat or GLAD, przezr or 0)
end

---------------------------------------------------------------- stawianie części
-- barwy: lista { p, k, x }, z której korzystają nastroje boiska (nil: część nie zmienia barwy)
-- C: układ, w którym podaje się miejsca: CFrame albo funkcja (świat może się przesunąć w czasie budowy, patrz Swiat.kotwicz)
-- wzory: wspólny słownik wzorów, gdy kilka map stoi naraz (pasy świata); wzór o znanej nazwie nie liczy się drugi raz
-- osobne: { ["wzór.warstwa"] = true }. Gdy jest podane (lobby, bez nastrojów), pozostałe zwykłe warstwy wzoru sklejają się w jedną
-- siatkę z barwami w wierzchołkach: kilka razy mniej siatek do policzenia i części do rysowania.
function B.klocki(dom, barwy, C, osobne, wzory)
	-- ile części i trójkątów stoi na mapie; cz, cf: wszystkie części i ich miejsca w układzie mapy
	local k = { ile = 0, troj = 0, dom = dom, cz = {}, cf = {} }
	local wspolne = wzory ~= nil
	wzory = wzory or {}
	local uklad = if type(C) == "function" then C else function() return C end
	local zbior -- dokąd dopisywać stawiane części (k.zbierz)
	local kolejka, robotnicy = {}, 0 -- siatki liczy czterech robotników: gracz może mieć naraz tylko kilka edytowalnych (Klocki.siatka)
	local function robotnik()
		while #kolejka > 0 do table.remove(kolejka, 1)() end
		robotnicy -= 1
	end
	local function wstaw(p, kolor, cf, bezBarw)
		p.CFrame = uklad() * cf
		p.Parent = dom
		table.insert(k.cz, p)
		table.insert(k.cf, cf)
		if zbior then table.insert(zbior, p) end
		if barwy and not bezBarw then table.insert(barwy, { p = p, k = kolor, x = 0 }) end
		k.ile += 1
		if k.ile % 150 == 0 then task.wait() end -- klient nie staje na czas budowy
		return p
	end
	function k.b(rozm, kolor, cf, ksz, mat, przezr)
		local p = Instance.new("Part")
		p.Shape = ksz or BLOK
		p.Size, p.Color, p.Material, p.Transparency = rozm, kolor, mat or GLAD, przezr or 0
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		return wstaw(p, kolor, cf)
	end
	function k.elipsa(rozm, kolor, cf)
		local p = k.b(V3(1, 1, 1), kolor, cf)
		local m = Instance.new("SpecialMesh")
		m.MeshType, m.Scale, m.Parent = Enum.MeshType.Sphere, rozm, p
		return p
	end
	-- wzór: f dostaje funkcję w(nazwa warstwy, barwa, materiał, przezroczystość) → powierzchnia. Siatki liczą się równolegle w tle.
	function k.wzor(nazwa, f)
		if wspolne and wzory[nazwa] then return end
		local w = { war = {}, czeka = 0 }
		wzory[nazwa] = w
		f(function(n, kolor, mat, przezr)
			for _, x in w.war do if x.n == n then return x.s end end
			local s = setmetatable({ p = {}, n = {}, j = {}, t = {}, j0 = 1, j1 = 1 }, Pow)
			table.insert(w.war, { n = n, k = kolor or RGB(255, 255, 255), mat = mat, pr = przezr, s = s })
			return s
		end)
		if osobne then
			local z = { p = {}, n = {}, j = {}, t = {}, kol = {} }
			local nowe = {}
			for _, x in w.war do
				if x.mat or x.pr or osobne[nazwa .. "." .. x.n] then
					table.insert(nowe, x)
				else
					local od = #z.p
					for i, p in x.s.p do
						local j = x.s.j[i]
						z.p[od + i], z.n[od + i], z.j[od + i], z.kol[od + i] = p, x.s.n[i], j, Color3.new(x.k.R * j, x.k.G * j, x.k.B * j)
					end
					for _, t in x.s.t do table.insert(z.t, { t[1] + od, t[2] + od, t[3] + od }) end
				end
			end
			if #z.p > 0 then table.insert(nowe, { n = "reszta", k = RGB(255, 255, 255), s = z }) end
			w.war = nowe
		end
		for _, x in w.war do
			w.czeka += 1
			x.nt = #x.s.t
			table.insert(kolejka, function()
				local ok, m = pcall(czesc, x.s, x.mat, x.pr)
				if ok then
					x.m, x.s = m, nil
					m.Name = nazwa
				else
					w.blad = tostring(m)
				end
				w.czeka -= 1
			end)
			if robotnicy < 4 then
				robotnicy += 1
				task.spawn(robotnik)
			end
		end
	end
	local function gotowy(nazwa)
		local w = assert(wzory[nazwa], "brak wzoru " .. nazwa)
		while w.czeka > 0 do task.wait() end
		if w.blad then error("wzór " .. nazwa .. ": " .. w.blad) end
		return w
	end
	-- stawia kopię; skala: liczba albo Vector3; kol: { [warstwa] = barwa, albo false: bez tej warstwy }. Zwraca { cz = lista części, [warstwa] = część }.
	function k.daj(nazwa, cf, skala, kol)
		local o = { cz = {} }
		for _, x in gotowy(nazwa).war do
			local c = if kol then kol[x.n] else nil
			if c ~= false then
				local m = x.m:Clone()
				if skala then m.Size = x.m.Size * skala end
				m.Color = c or x.k
				wstaw(m, c or x.k, cf)
				k.troj += x.nt
				table.insert(o.cz, m)
				o[x.n] = m
			end
		end
		return o
	end
	function k.czesc(wzor, skala, cf) -- kopia gotowej części spoza wzorów (bez nastrojów)
		local m = wzor:Clone()
		m.Size *= skala
		return wstaw(m, m.Color, cf, true)
	end
	function k.zbierz(f) -- lista części, które postawiła funkcja f
		local stary, l = zbior, {}
		zbior = l
		f()
		zbior = stary
		if stary then table.move(l, 1, #l, #stary + 1, stary) end
		return l
	end
	-- cienie na ziemi: zbierają się w czasie budowy, a k.cienie(barwa) kładzie je jedną siatką
	local plamy = {}
	function k.cien(cf, rx, rz, moc) table.insert(plamy, { cf, rx, rz or rx, moc or 0.34 }) end
	function k.cienie(kolor, nazwa) -- nazwa: przy wspólnych wzorach każda mapa ma swoją
		nazwa = nazwa or "cienie"
		k.wzor(nazwa, function(w)
			local s = w("c", kolor, GLAD, 0.02)
			for _, q in plamy do s:plamka(CF(V3(1, 0, 1) * q[1].Position + V3(0, 0.036, 0)) * q[1].Rotation, q[2], q[3], q[4]) end
		end)
		return k.daj(nazwa, CF())
	end
	function k.zwolnij() -- wzory; kopie znikają razem z folderem
		if wspolne then return end
		for _, w in wzory do for _, x in w.war do if x.m then x.m:Destroy() end end end
		table.clear(wzory)
	end
	return k
end
-- napis na ścianie części
function B.napis(p, sciana, tekst, kolor, wys, obrys)
	local g = Instance.new("SurfaceGui")
	g.Face, g.SizingMode, g.PixelsPerStud, g.LightInfluence = sciana, Enum.SurfaceGuiSizingMode.PixelsPerStud, 40, 0
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency, t.Size, t.Position, t.AnchorPoint = 1, UDim2.fromScale(0.94, wys or 0.8), UDim2.fromScale(0.5, 0.5), Vector2.new(0.5, 0.5)
	t.Font, t.TextScaled, t.Text, t.TextColor3 = Enum.Font.FredokaOne, true, tekst, kolor
	if obrys then
		local u = Instance.new("UIStroke")
		u.Color, u.Thickness, u.Parent = obrys, 5, t
	end
	t.Parent, g.Parent = g, p
	return t
end
B.KULA, B.WALEC, B.BLOK, B.GLAD, B.NEON = KULA, WALEC, BLOK, GLAD, NEON
return B
