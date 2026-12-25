--!native
--!optimize 2
-- Siatki zwierzaków z Dane/*.luau (zapis: Crycket11/modele/zwierzaki_bryly.py): gładkie normalne i barwa na każdym wierzchołku.
-- Każdy kształt w danym wariancie buduje się raz; potem jest kopiowany. Wariant to inne barwy wierzchołków i jeden mały
-- wspólny obrazek (połysk złota, płynąca tęcza, migotanie diamentu), więc ruch barw kosztuje tyle samo dla 1 i dla 60 zwierzaków.
local AssetService = game:GetService("AssetService")
local L = require(game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne"):WaitForChild("Klocki"))
local V3, V2, C3 = Vector3.new, Vector2.new, Color3.new
local ATR = Enum.MeshAttribute
local byte, floor, max, min, clamp, sin = string.byte, math.floor, math.max, math.min, math.clamp, math.sin
local los, gladko = L.los, L.gladko
local S = {}

local function hex(h) return Color3.fromHex(h) end
local function rampa(tab, x)
	for i = 2, #tab do
		if x <= tab[i][1] then
			local a, b = tab[i - 1], tab[i]
			return a[2]:Lerp(b[2], clamp((x - a[1]) / (b[1] - a[1]), 0, 1))
		end
	end
	return tab[#tab][2]
end
local SWIATLO = V3(-0.32, 0.80, -0.52).Unit -- skąd „świeci” namalowany połysk
local ZLOTO = { { -1, hex("F09A2A") }, { -0.6, hex("B4600F") }, { -0.12, hex("DE8A1A") }, { 0.28, hex("FFB01F") }, { 0.62, hex("FFCC48") }, { 0.86, hex("FFE99E") }, { 1, hex("FFF8DC") } }
local DIAMENT = { { -0.9, hex("5FA2F0") }, { -0.35, hex("84C6FA") }, { 0.1, hex("B4E4FF") }, { 0.5, hex("DDF5FF") }, { 0.85, hex("FFFFFF") } }
local CIEN = { { -1, hex("1A1140") }, { 0.1, hex("251A58") }, { 0.75, hex("3A2C80") }, { 1, hex("4A3A98") } }
local TECZA = { hex("FF4F9A"), hex("FF8A34"), hex("FFD93B"), hex("4FE07C"), hex("36BDFF"), hex("9A6BFF") }
local function jasnosc(c) return 0.30 * c.R + 0.59 * c.G + 0.11 * c.B end

---------------------------------------------------------------- wspólne obrazki wariantów
local SZER, WYS = 64, 4
local obrazy = {} -- [wariant] = { im, buf, bylo }
local function pisz(b, i, r, g, bl)
	buffer.writeu8(b, i * 4, r)
	buffer.writeu8(b, i * 4 + 1, g)
	buffer.writeu8(b, i * 4 + 2, bl)
	buffer.writeu8(b, i * 4 + 3, 255)
end
local MALUJ = {
	gold = function(b, t) -- pas światła przebiega po ciele co 3,2 s
		local s = (t / 3.2) % 1 * 2.2 - 0.6
		for x = 0, SZER - 1 do
			local d = (x / SZER - s) / 0.085
			local k = math.exp(-d * d)
			for y = 0, WYS - 1 do pisz(b, y * SZER + x, 224 + 31 * k, 218 + 37 * k, 204 + 51 * k) end
		end
	end,
	rainbow = function(b, t)
		for x = 0, SZER - 1 do
			local u = (x / SZER - t * 0.22) % 1 * 6
			local i = floor(u)
			local c = TECZA[i + 1]:Lerp(TECZA[(i + 1) % 6 + 1], gladko(0.15, 0.85, u - i))
			for y = 0, WYS - 1 do pisz(b, y * SZER + x, c.R * 255, c.G * 255, c.B * 255) end
		end
	end,
	diamond = function(b, t) -- każda ścianka bierze barwę z jednego punktu obrazka, więc błyska osobno
		for i = 0, SZER * WYS - 1 do
			local k = max(0, sin(t * (1.1 + 1.3 * los(i, 3)) + 6.28 * los(i, 5))) ^ 14
			local f = 0.5 + 0.5 * sin(t * 0.7 + i * 0.9)
			pisz(b, i, 206 + 14 * f + 35 * k, 214 + 12 * (1 - f) + 29 * k, 232 + 23 * k)
		end
	end,
}
local function obraz(wariant)
	local o = obrazy[wariant]
	if not o and MALUJ[wariant] then
		o = { im = AssetService:CreateEditableImage({ Size = V2(SZER, WYS) }), buf = buffer.create(SZER * WYS * 4), bylo = -9 }
		obrazy[wariant] = o
	end
	return o
end
-- Ożywia barwy wariantu; można wołać dla każdego zwierzaka w każdej klatce, praca wykona się najwyżej 20 razy na sekundę.
function S.ozyw(wariant, t)
	local o = obrazy[wariant]
	if not o or math.abs(t - o.bylo) < 0.05 then return end
	o.bylo = t
	MALUJ[wariant](o.buf, t)
	o.im:WritePixelsBuffer(Vector2.zero, V2(SZER, WYS), o.buf)
end

---------------------------------------------------------------- odczyt danych
local function cyfra(c) return if c == 125 then 58 else c - 35 end
local function wczytaj(d, zakres, v, n, c, tr, odsun)
	local baza = #v
	local s, k = d.v, 2 * zakres / 8099
	for i = 1, #s, 12 do
		local a, b, e, f, g, h, p, q, r, x, y, z = byte(s, i, i + 11)
		table.insert(v, V3((cyfra(a) * 90 + cyfra(b)) * k - zakres, (cyfra(e) * 90 + cyfra(f)) * k - zakres, (cyfra(g) * 90 + cyfra(h)) * k - zakres) + odsun)
		table.insert(n, V3(cyfra(p) / 44.5 - 1, cyfra(q) / 44.5 - 1, cyfra(r) / 44.5 - 1).Unit)
		table.insert(c, C3(cyfra(x) / 89, cyfra(y) / 89, cyfra(z) / 89))
	end
	s = d.t
	for i = 1, #s, 6 do
		local a, b, e, f, g, h = byte(s, i, i + 5)
		table.insert(tr, { baza + cyfra(a) * 90 + cyfra(b) + 1, baza + cyfra(e) * 90 + cyfra(f) + 1, baza + cyfra(g) * 90 + cyfra(h) + 1 })
	end
end
local function przepisz(lista, id)
	local w = table.create(#lista)
	for i, x in lista do w[i] = { id[x[1]], id[x[2]], id[x[3]] } end
	return w
end
local function zbuduj(v, n, c, tr, uv)
	local em = L.siatka()
	local r = 0
	for _, p in v do r = max(r, math.abs(p.X), math.abs(p.Y), math.abs(p.Z)) end
	L.naroza(em, r + 0.01)
	local vi = em:BatchAdd(ATR.Vertex, v)
	local fi = em:BatchAdd(ATR.Face, przepisz(tr, vi))
	em:BatchSetFaceAttributes(fi, przepisz(tr, em:BatchAdd(ATR.Normal, n)))
	em:BatchSetFaceAttributes(fi, przepisz(tr, em:BatchAdd(ATR.Color, c, table.create(#c, 1))))
	if uv then em:BatchSetFaceAttributes(fi, przepisz(tr, em:BatchAdd(ATR.UV, uv))) end
	return L.czesc(em, Enum.Material.SmoothPlastic, 0)
end

-- barwy wariantu; od: położenie stawu, żeby pasy szły przez całe ciało, a nie przez każdą część osobno
local function przemaluj(wariant, v, n, c, tr, od, wys, stale)
	local uv = {}
	if wariant == "diamond" and not stale then
		local v2, n2, c2, t2 = {}, {}, {}, {}
		for i, x in tr do
			local a, b, e = v[x[1]], v[x[2]], v[x[3]]
			local N = (b - a):Cross(e - a)
			N = if N.Magnitude > 1e-9 then N.Unit else n[x[1]]
			local j = c[x[1]]
			local ciemny = jasnosc(j) < 0.26
			local k = rampa(DIAMENT, N:Dot(SWIATLO) * 0.85 + (los(i, 7) - 0.5) * 0.8)
			if los(i, 9) > 0.78 then k = k:Lerp(hex("CDB6FF"), 0.55) end
			k = if ciemny then hex("2C3E86") else k:Lerp(C3(k.R * j.R, k.G * j.G, k.B * j.B), 0.16)
			local p = V2((floor(los(i, 11) * SZER) + 0.5) / SZER, (floor(los(i, 12) * WYS) + 0.5) / WYS)
			for q = 1, 3 do
				table.insert(v2, v[x[q]])
				table.insert(n2, N)
				table.insert(c2, k)
				table.insert(uv, p)
			end
			t2[i] = { i * 3 - 2, i * 3 - 1, i * 3 }
		end
		return v2, n2, c2, t2, uv
	end
	local w = {}
	for i, j in c do
		local d = n[i]:Dot(SWIATLO)
		local lum = jasnosc(j)
		local p = v[i] + od
		if stale then
			w[i] = j
		elseif wariant == "gold" then
			local k = rampa(ZLOTO, d)
			w[i] = if lum < 0.26 then hex("6A3410") else k:Lerp(hex("A65A12"), 0.55 * (1 - gladko(0.25, 0.85, lum)))
			uv[i] = V2((0.45 * p.Y + 0.30 * p.X - 0.12 * p.Z) / wys + 0.35, 0.5)
		elseif wariant == "rainbow" then
			local k = (0.74 + 0.26 * gladko(0.2, 0.9, lum)) * (0.88 + 0.12 * d)
			w[i] = if lum < 0.26 then C3(0.20, 0.12, 0.30) else C3(k, k, k)
			uv[i] = V2((0.62 * p.Y + 0.34 * p.X + 0.30 * p.Z) / wys, 0.5)
		elseif wariant == "cien" then
			w[i] = rampa(CIEN, n[i].Y)
		else
			w[i] = j
		end
	end
	return v, n, w, tr, if #uv > 0 then uv else nil
end

local wzory = {} -- [dane][wariant] = { { m, kosc, stale }, … }
local function buduj(dane, wariant)
	local w = {}
	local st = {}
	for _, k in dane.kosci do st[k[1]] = V3(k[3], k[4], k[5]) end
	if wariant == "cien" then -- sylwetka: wszystko w jednej części
		local v, n, c, tr = {}, {}, {}, {}
		for _, d in dane.siatki do wczytaj(d, dane.zakres, v, n, c, tr, st[d.kosc]) end
		local m = zbuduj(przemaluj("cien", v, n, c, tr, Vector3.zero, dane.wys))
		m.Name = "Sylwetka"
		w[1] = { m = m }
	else
		local o = obraz(wariant)
		if o then S.ozyw(wariant, os.clock()) end
		for _, d in dane.siatki do
			local v, n, c, tr = {}, {}, {}, {}
			wczytaj(d, dane.zakres, v, n, c, tr, Vector3.zero)
			local m = zbuduj(przemaluj(wariant, v, n, c, tr, st[d.kosc], dane.wys, d.stale))
			if o and not d.stale then m.TextureContent = Content.fromObject(o.im) end
			m.Name = d.kosc
			table.insert(w, { m = m, kosc = d.kosc, stale = d.stale })
		end
	end
	return w
end
-- Lista części wzorcowych. Pierwsze wywołanie może oddać klatkę.
function S.wzor(dane, wariant)
	wzory[dane] = wzory[dane] or {}
	local w = wzory[dane][wariant]
	while w == "budowa" do
		task.wait()
		w = wzory[dane][wariant]
	end
	if w then return w end
	wzory[dane][wariant] = "budowa"
	local ok, x = pcall(buduj, dane, wariant)
	wzory[dane][wariant] = if ok then x else nil -- po błędzie (np. brak pamięci) następny spróbuje jeszcze raz, zamiast czekać bez końca
	if not ok then error(x, 0) end
	return x
end
return S
