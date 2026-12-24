--!native
--!optimize 2
-- OBRONA „LUCKY FORTRESS”: klaśnięcie, wir złotych monet, posąg kota szczęścia za boiskiem i złota łapa, która wyrasta przed bramką i zatrzymuje piłkę.
-- Wygląd z pojedynku „Inkborn Dragon” kontra „Lucky Fortress”. Umowa z init.luau jak w ../../KONTRAKT.md; obrona nie wie, co leci.
local L = require(script.Parent.Klocki)
local Czas = require(script.Parent.Czas)
local U = require(script.Parent.Uklad)
local N = require(script.Parent.SiatkiObrony)
local Sceneria = require(script.Parent.Sceneria)
local gladko, udzial, wyjscie, sprezyscie, mix, los = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los
local Smuga = L.Smuga
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.abs, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local TAU = 2 * pi
local X, Y, ZERO = Vector3.xAxis, Vector3.yAxis, Vector3.zero
local M = {}
M.__index = M
local GOL = Czas.GOL
local KL, KON, PEK = Czas.KL, Czas.KON, Czas.PEK
local PCHA = if GOL then Czas.KR else Czas.SM -- do tej chwili piłka i łapa się siłują
local TE = PCHA -- obrona: łapa zamyka się na strzale
local LAP, RZUT, WR = Czas.LAP or 1e3, Czas.RZUT or 1e3, Czas.WRACA
local PSTART, WSTAJE = 2.62, 4.28 -- wyrasta posąg; wyrasta łapa
local RP, B0, BRAMA, PK = U.RP, U.B0, U.BRAMA, U.PK
local LAPA, LS = BRAMA * CF(-0.8, 0, 4.6), 4.2 -- łapa-ściana: podstawa i skala
local LUSTRO = Sceneria.LUSTRO ~= false -- w większości światów posadzka odbija, więc złote bryły dostają kopię pod nią
local POSAG, PS = CF(23.0, -8.5, -34) * CFrame.Angles(0, rad(-17), 0), 8.8 -- za murkiem dachu, w dole
if LUSTRO then POSAG, PS = CF(23.0, 0, -34) * CFrame.Angles(0, rad(-17), 0), 6.9 end -- na otwartej posadzce siedzi na niej
local STOI = BRAMA * V3(2.0, 0, 1.3) -- bramkarz

---------------------------------------------------------------- piłka po obronie: wyskakuje z łapy, bramkarz ją łapie i odrzuca strzelcowi
local rece = {} -- gdzie bramkarz trzyma piłkę: chwyt i wyrzut (liczone raz, przy budowie)
function M.pilka(t, kto)
	if t < LAP then
		local x = udzial(PCHA, LAP, t)
		return PK:Lerp(rece[1] or PK, x) + Y * (4 * 2.3 * x * (1 - x))
	elseif t <= RZUT then
		return kto:pilka(t)
	end
	local C = V3(B0.X, RP, B0.Z)
	local x = udzial(RZUT, WR, t)
	return (rece[2] or C):Lerp(C, x) + Y * (4 * 2.6 * x * (1 - x))
end
local function skoki(y, vy, g, r, cz, odb) -- pionowy ruch z odbiciami od posadzki; zwraca wysokość i chwilę pierwszego uderzenia
	local t1
	for _ = 1, 4 do
		local l = (vy + sqrt(max(0, vy * vy + 2 * g * (y - r)))) / g
		if cz <= l then break end
		t1 = t1 or l
		cz -= l
		vy, y = (g * l - vy) * odb, r
		if vy < 0.7 then vy, cz = 0, 0 end
	end
	return max(r, y + vy * cz - g / 2 * cz * cz), t1
end

---------------------------------------------------------------- łapa: jedno obliczenie dla rysunku i dla pytań strzału
-- Wyrasta spod posadzki, a tam, gdzie posadzka odbija, rośnie na niej od zera (spod lustra wyłaziłaby kopia). Zwraca CFrame, czy jest, i skalę.
local function lapaCF(t)
	local wst = sprezyscie(udzial(WSTAJE, WSTAJE + 0.36, t))
	local y = -10 * (1 - wst)
	local kat, dk = 0, t - KON
		if dk > 0 then kat -= 9 * exp(-5 * dk) * cos(16 * dk) end
		if t > KON and t < PCHA then kat += 0.8 * sin(t * 47) end
	if GOL then
		kat -= 9 * gladko(PEK, PCHA, t)
	else
			kat += mix(0, -8, gladko(TE - 0.34, TE - 0.12, t)) * (1 - gladko(TE - 0.10, TE, t)) + 30 * gladko(TE - 0.10, TE, t) * (1 - gladko(TE + 0.14, TE + 0.34, t))
			y -= 10 * gladko(TE + 0.24, TE + 0.62, t)
	end
	local jest, sk = t > WSTAJE and t < (if GOL then PCHA else TE + 0.62), 1
	if LUSTRO then y, sk = 0, max(0.02, 1 + y / 10) end
	return LAPA * CF(0, y, 0) * CFrame.Angles(rad(kat), 0, 0), jest, sk * LS
end
-- prawa i lewa strona poduszki, tuż przy piłce: +Y ku palcom, +Z ku piłce
function M.lapy(t)
	local cf, _, w = lapaCF(t)
	return { cf * CF(V3(-0.226, 0.833, 0.345) * w), cf * CF(V3(0.226, 0.833, 0.345) * w) }
end
-- dwa skrajne palce: walce, na których coś może się owinąć
function M.nadgarstki(t)
	local cf, _, sk = lapaCF(t)
	local w = {}
	for i, q in { 1, 4 } do
		local p = N.PALCE[q]
		w[i] = { cf = cf * CF(p[1] * sk, p[2] * sk, 0) * CFrame.Angles(0, 0, rad(p[3])), bok = 0.27 * sk, dl = 0.62 * sk }
	end
	return w
end
function M.tulow(t)
	local cf, _, w = lapaCF(t)
	return cf * CF(0, 0.76 * w, 0.05 * w)
end
M.BRYLA = V3(1.55, 1.50, 0.70) * LS
M.WSTRZASY = if GOL then { { WSTAJE + 0.12, 0.10 }, { PCHA, 0.30 } } else { { WSTAJE + 0.12, 0.10 }, { TE, 0.38 }, { LAP, 0.14 }, { 12.12, 0.08 } }

---------------------------------------------------------------- monety i odłamki
local NM, NO = 28, 26
local function moneta(i, t) -- położenie, obrót, wielkość
	local a, b, c, e = los(i, 301), los(i, 302), los(i, 303), los(i, 304)
	local krec = CFrame.Angles(0, t * (3 + 3 * b) + a * 6, 0) * CFrame.Angles(0.3 * sin(t * 2 + i), 0, 0)
	if t < 4.75 then -- krążą wokół bramkarza dwoma kręgami i wpadają w miejsce, z którego wyrośnie łapa
		if t < KL then return nil end
		local z = if i % 2 == 0 then 1 else -1
		local f = (i + 0.4 * a) / NM * 2 * TAU * z + z * (t - KL) * 2.1
		local r = (2.5 + 1.0 * (i % 2) + 0.5 * b) * sprezyscie(udzial(KL, KL + 0.5 + 0.2 * c, t))
		local p = STOI + V3(cos(f) * r, 1.9 + 1.5 * z * sin(f * 0.5 + 1) * 0.6 + 0.9 * (c - 0.5) + 0.5 * sin(t * 2 + i), sin(f) * r * 0.8)
		local x = gladko(3.95 + 0.25 * a, 4.40 + 0.25 * a, t)
		p = p:Lerp(LAPA * V3(0.8 * (b - 0.5), 1.2 + 2.5 * x * c, 0.2), x)
		return p, krec, (0.34 + 0.14 * b) * gladko(KL, KL + 0.25, t) * (1 - gladko(0.75, 1, x))
	elseif t < PEK - 0.5 then -- pryskają spod uderzenia smoka
		local d = t - KON - 0.05 * a
		if d <= 0 or i > 14 then return nil end
		local f = (i + a) / 14 * TAU
		local v = BRAMA:VectorToWorldSpace(V3(cos(f) * (5 + 5 * b), sin(f) * 5 + 5, 2 + 4 * c))
		local p = PK + v * d
		local y = skoki(p.Y - v.Y * d, v.Y, 20, 0.35, d, 0.4)
		return V3(p.X, y, p.Z), krec * CFrame.Angles(d * 9, 0, 0), (0.32 + 0.14 * e) * (1 - gladko(0.7, 1.1, d))
	end
	local d = t - PCHA - (if GOL then 0.04 * a else 0.05 + 0.9 * a)
	if d <= 0 then return nil end
	local zy = 1.9 + 0.7 * c
	if d >= zy then return nil end
	local v, p0
	if GOL then -- łapa pęka: monety lecą z odłamkami
		local f = (i + a) / NM * TAU
		v, p0 = BRAMA:VectorToWorldSpace(V3(cos(f) * (5 + 8 * b), 4 + 9 * e, 1 + 6 * c)), LAPA * V3(2.4 * (b - 0.5), 1 + 6 * a, 0)
	else -- deszcz monet nad bramką
		v, p0 = V3(1.5 * (b - 0.5), 1.5 * e, 1.5 * (c - 0.5)), BRAMA * V3(13 * (i / NM - 0.5) + 2 * (b - 0.5), 11 + 5 * c, -1 + 6 * e)
	end
	local pion = CFrame.Angles(0, t * (3 + 4 * b) + a * 6, 0) * CFrame.Angles(1.2 * (e - 0.5), 0, 0)
	local h = (1 - exp(-0.7 * d)) / 0.7
	return V3(p0.X + v.X * h, (skoki(p0.Y, v.Y, 19, 0.42, d, 0.42)), p0.Z + v.Z * h), pion, (0.40 + 0.16 * e) * (1 - gladko(zy - 0.45, zy, d))
end
local ODL = {} -- odłamki: gdzie w łapie leżały i jak lecą
do
	local i, nr = 0, 0
	while #ODL < NO do
		i += 1
		local y = 0.20 + 0.34 * (nr // 5) + 0.10 * (los(i, 311) - 0.5)
		local x = ((nr % 5) - 2) * 0.33 + 0.10 * (los(i, 312) - 0.5)
		nr += 1
		if nr > 24 then nr = 6 end
		table.insert(ODL, { p = V3(x, y, 0.06 * (los(i, 313) - 0.5)), a = los(i, 314), b = los(i, 315), c = los(i, 316), r = 0.70 + 0.85 * los(i, 317) ^ 1.6 })
	end
end
local NK = if GOL then 0 else 14
local function kropla(i, t) -- złote spod rękawic w chwili złapania piłki
	local n = 110 + i
	local a, b, c, e = los(n, 101), los(n, 102), los(n, 103), los(n, 104)
	local d, zycie = t - LAP, 0.6 + 0.4 * c
	if d <= 0 or d >= zycie then return nil end
	local f = (i + a) / 14 * TAU
	local v = V3(cos(f) * (4 + 6 * b), sin(f) * (4 + 6 * b) + 2, 3 * e)
	local p = (rece[1] or PK) + V3(cos(f) * 0.9, sin(f) * 0.9, 0.3) + v * ((1 - exp(-1.1 * d)) / 1.1) - V3(0, 7.5 * d * d, 0)
	if p.Y < 0.05 then return nil end
	return p, (0.20 + 0.22 * e) * min(1, d * 16) * (1 - gladko(0.62 * zycie, zycie, d))
end

---------------------------------------------------------------- budowa
local PROFIL = { bok = { -1, -0.62, 0, 0.62, 1 }, kr = { 0, 0.90, 1, 0.90, 0 }, mieszaj = 0.30 }
function M.nowy(dom, sc)
	local s = setmetatable({ dom = dom, sc = sc }, M)
	local o = sc.kotwica
	local function siatka(m, nazwa, odbicie)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		local k = { m = m, b = m.Size }
		if odbicie then
			k.o = odbicie
			k.o.Name, k.o.Transparency, k.o.Parent = nazwa .. "Odbicie", 1, dom
		end
		return k
	end
	if not GOL then rece[1], rece[2] = sc.bramkarz:pilka(LAP), sc.bramkarz:pilka(RZUT) end
	s.posag = {}
	local odbicia = if LUSTRO then N.odbicie(N.posag) else {}
	for nazwa, m in N.posag() do s.posag[nazwa] = siatka(m, "Posag_" .. nazwa, odbicia[nazwa]) end
	s.lapa = siatka(N.lapa(), "Lapa", if LUSTRO then N.odbicie(N.lapa) else nil)
	local mon = N.moneta()
	s.monety = {}
	for i = 1, NM do s.monety[i] = siatka(mon:Clone(), "Moneta" .. i) end
	mon:Destroy()
	s.odlamki = {}
	if GOL then
		local wz = { N.odlamek(1), N.odlamek(2), N.odlamek(3) }
		for i = 1, NO do s.odlamki[i] = siatka(wz[i % 3 + 1]:Clone(), "Odlamek" .. i) end
		for _, w in wz do w:Destroy() end
	end

	-- wstęgi złota i pęknięcia: jedna siatka, środek bliżej kamery niż bryły, więc rysują się na nich
	local CZ, ZL, ZJ = N.E(RGB(20, 18, 23)), N.E(RGB(255, 190, 66)), N.E(RGB(255, 236, 170))
	local siec = L.Siec.nowa(100, V3(0, 0, 6))
	local function jezyki(n, pkt, a, b)
		local t = {}
		for i = 1, n do t[i] = siec:piorun(pkt, a, if i % 3 == 0 then b:Lerp(N.E(RGB(120, 114, 118)), 0.5) else b, false, PROFIL) end
		return t
	end
	s.zygzak = jezyki(7, 12, ZL, ZJ)
	s.zlWir = jezyki(5, 20, ZL, ZJ) -- złote wstęgi wokół bramkarza
	s.jPek = jezyki(if GOL then 11 else 0, 10, CZ, CZ) -- pęknięcia łapy
	siec:gotowe("Zloto", dom)

	s.zlKregi = {}
	for i, d in { { 1.9, 0.10, 0.08 }, { 3.3, 0.05, 0.02 }, { 4.4, 0.12, 0.10 }, { 5.2, 0.08, 0.06 }, { 2.7, 0.10, 0.08 } } do s.zlKregi[i] = siatka(N.krag(d[1], d[2], RGB(255, 200, 70), d[3]), "ZlotyKrag" .. i) end
	s.krople = {}
	if NK > 0 then
		local wz = N.kropla(RGB(255, 190, 60), RGB(255, 248, 200))
		for i = 1, NK do s.krople[i] = siatka(wz:Clone(), "Kropla" .. i) end
		wz:Destroy()
	end

	s.blask = {}
	for i, c in { RGB(255, 206, 90), RGB(255, 226, 140), RGB(255, 200, 80) } do
		s.blask[i] = Smuga.nowa(o, c, c, 0.5, true, 1)
		if not LUSTRO then s.blask[i].b.LightEmission = 0.25 end -- na jasnym tle samo dodawanie światła znika w bieli
	end
	local a, l = L.zaczep(o), Instance.new("PointLight")
	l.Color, l.Shadows, l.Brightness, l.Range, l.Parent = RGB(255, 206, 110), false, 0, 12, a
	s.lampa = { a = a, l = l }
	return s
end

---------------------------------------------------------------- pomocnicze
local function widac(x, w)
	x.m.Transparency = if w < 0.01 then 1 else 1 - 0.98 * min(1, w)
	return w >= 0.01
end
local function zanik(y, a) return min(1, y * 14) * (1 - gladko(a, 1, y)) end
local function wzdluz(p, kier) return CF(p) * CFrame.fromRotationBetweenVectors(Y, kier) end
local function poloz(k, jest, wielkosc, cf) -- bryła i jej odbicie w posadzce
	k.m.Transparency = if jest then 0 else 1
	if jest then k.m.Size, k.m.CFrame = k.b * wielkosc, cf end
	if k.o then
		k.o.Transparency = k.m.Transparency
		if jest then k.o.Size, k.o.CFrame = k.m.Size, Sceneria.odbij(cf) end -- obie siatki mają te same narożniki, więc i ten sam rozmiar
	end
end

function M:schowaj() -- pod planszami boisko stoi; monety i błyski mogłyby wyjść przed nie
	for _, k in self.krople do k.m.Transparency = 1 end
	for _, k in self.monety do k.m.Transparency = 1 end
	for _, b in self.blask do b:schowaj() end
	self.lampa.l.Brightness = 0
	for _, g in { self.zygzak, self.zlWir, self.jPek } do for _, j in g do j:schowaj() end end
	if self.lapa.o then self.lapa.o.Transparency = 1 end -- łapa idzie na planszę
end

-- Plansza: złota łapa po stronie bramkarza zapiera się o krawędź.
function M:plansza(t, uk, kcf)
	local M, ks = uk.M, uk.ks
	local jest = t > Czas.WALKA - 0.42 and t < PEK
	local wj = 1 - udzial(Czas.WALKA - 0.42, Czas.WALKA, t) ^ 2 -- wpadają z obu stron i zderzają się na krawędzi
	local n = uk.walka * (0.010 * sin(t * 43) + 0.007 * sin(t * 71 + 1))
	local odb = 0.10 * exp(-7 * max(0, t - Czas.WALKA)) * sin(26 * max(0, t - Czas.WALKA))
		local ex = uk.eB + 0.02 + 1.7 * wj + odb + n
		local k = self.lapa
		k.m.Transparency = if jest then 0 else 1
		if jest then
			local sk = 1.22 * ks
			local cf = CF(M(ex + 0.27 * ks, 0.33, 5.0 + 2.6 * wj ^ 0.6)) * kcf.Rotation * CFrame.Angles(0, rad(-52), 0) * CFrame.Angles(rad(-4 - 5 * uk.zryw), 0, rad(-3)) * CF(0, -1.0 * sk, 0)
			k.m.Size, k.m.CFrame = k.b * sk, cf
		end
end

---------------------------------------------------------------- jedna chwila
function M:ustaw(t, r)
	local kcf, prawo = r.kcf, r.prawo
	local d2, dk = t - TE, t - KON

	-- 1. ZŁOTE KRĘGI na posadzce: klaśnięcie, trwały krąg pod nogami, łapa, uderzenie, parada
	for i, k in self.zlKregi do
			local st = ({ KL, KL + 0.10, WSTAJE, KON, LAP })[i]
			local y = (t - st) / ({ 1.0, 1.0, 1.1, 1.0, 1.3 })[i]
			local kr, r
			if i == 2 then
				kr = gladko(st, st + 0.35, t) * (1 - gladko(PCHA, PCHA + 0.4, t)) * (0.80 + 0.12 * sin(t * 5))
				r = 3.3 * sprezyscie(udzial(st, st + 0.5, t))
			else
				kr = if y <= 0 or y >= 1 then 0 else min(1, y * 10) * (1 - gladko(0.4, 1, y))
				r = ({ 7.5, 0, 6.5, 8.5, 6.0 })[i] * (0.12 + 0.88 * wyjscie(math.clamp(y, 0, 1), 3))
			end
			if widac(k, kr) then
				local sr = if i <= 2 then STOI elseif i <= 4 then LAPA.Position else (rece[1] or STOI)
				k.m.Size = k.b * r * V3(1, 1, 0.85)
				k.m.CFrame = CF(sr * V3(1, 0, 1) + V3(0, 0.075 + 0.003 * i, 0)) * CFrame.Angles(0, -0.8 * t + i, 0)
			end
	end

	-- 2. ZŁOTE WSTĘGI wokół bramkarza, posąg i łapa-ściana
	for i, j in self.zlWir do
		local a, b = los(i, 25), los(i, 26)
		local kr = gladko(KL, KL + 0.3, t) * (1 - gladko(4.25, 4.60, t))
		if kr < 0.01 then
			j:schowaj()
		else
			local z = if i % 2 == 0 then 1 else -1
			local f0 = i * 1.26 + z * (t - KL) * 4.2
			local pkt = {}
			for q = 0, 20 do
				local s = q / 20
				local f = f0 - z * 2.2 * s
				local r = (2.0 + 0.5 * a) * sprezyscie(udzial(KL, KL + 0.5, t))
				pkt[q] = STOI + V3(cos(f) * r, 0.5 + 0.85 * i + 0.35 * sin(f * 2 + b * 6), sin(f) * r * 0.85)
			end
			j:pokaz(pkt, 0.075 + 0.03 * b, function(s) return kr * min(1, s * 12) * (1 - s) ^ 0.6, 1 - 0.7 * s end)
		end
	end
	do
		local wst = udzial(PSTART, PSTART + 1.25, t)
		local zap = if GOL then gladko(11.80, 12.85, t) else gladko(13.75, 15.1, t)
		local widoczny = wst > 0 and zap < 1
		local y, ps = -37 * (1 - sprezyscie(wst)) - 37 * zap ^ 1.4, PS
		if LUSTRO then y, ps = 0, PS * max(0.02, 1 + y / 37) end
		local szok = GOL and t > PCHA
		local rad1 = if GOL then 0 else gladko(TE, TE + 0.3, t) * (1 - gladko(13.4, 13.9, t)) -- podskakuje z radości
		local drz = if szok then 0.5 * exp(-3 * (t - PCHA)) * sin(40 * (t - PCHA)) else 0
		local cf = POSAG * CF(drz, y + 1.3 * rad1 * abs(sin((t - TE) * 6.5)), 0) * CFrame.Angles(0, 0, rad(4 * rad1 * sin((t - TE) * 6.5)))
		local kiwa = 0.5 - 0.5 * cos((t - 3.15) * TAU / 0.60)
		local mach = (if t > 3.15 and t < 4.35 then kiwa else 0) + rad1 * (0.5 - 0.5 * cos((t - TE) * TAU / 0.46))
		local gl = cf * CF(N.SZYJA * ps) * CFrame.Angles(rad(if szok then -7 * gladko(PCHA, PCHA + 0.12, t) else 2 * sin(t * 2.5)), 0, rad(3 * sin(t * 2.1) * (1 - zap))) * CF(-N.SZYJA * ps)
		for nazwa, k in self.posag do
			local jest = widoczny and (nazwa ~= "szok" or szok) and (nazwa ~= "usmiech" or not szok)
			poloz(k, jest, ps, if nazwa == "lapka" then cf * CF(N.NADGARSTEK * ps) * CFrame.Angles(rad(-12 + 62 * mach - (if szok then 25 else 0)), 0, 0) elseif nazwa == "glowa" or nazwa == "usmiech" or nazwa == "szok" then gl else cf)
		end
	end
	local lapa, jest, sk = lapaCF(t)
	poloz(self.lapa, jest, sk, lapa)
	for i, j in self.jPek do -- pęknięcia biegną od piłki po całej łapie
		local kr = gladko(PEK - 0.05, PEK, t) * (if t < PCHA then 1 else 0)
		local x = wyjscie(udzial(PEK + 0.04 * (i % 4), PCHA - 0.05, t), 2)
		if kr < 0.01 or x < 0.02 then
			j:schowaj()
		else
			local f = (i + 0.5 * los(i, 91)) / 11 * TAU
			local dl = (1.6 + 2.4 * los(i, 92)) * x * (1 + 0.5 * max(0, sin(f)))
			local A = lapa * V3(0, 3.5, 1.72)
			local kie = lapa:VectorToWorldSpace(V3(cos(f), sin(f), 0))
			j:pokaz(L.zygzak(A + kie * 0.3, A + kie * dl, i * 4.1, 0.24, 0, 10), 0.15, function(s) return kr, 1 - 0.75 * s end)
		end
	end
	for i, k in self.odlamki do
		local o = ODL[i]
		local d = t - PCHA
		local zy = 1.7 + 0.8 * o.a
		if d < 0 or d > zy then
			k.m.Transparency = 1
		else
			local kie = V3(o.p.X * 1.5, (o.p.Y - 0.83) * 0.9 + 0.25, 0)
			local v = LAPA:VectorToWorldSpace(V3(kie.X * 9 + 3 * (o.b - 0.5), 4 + kie.Y * 8 + 4 * o.a, -3 + 12 * o.c))
			local p0 = LAPA * (o.p * LS)
			local h = (1 - exp(-0.8 * d)) / 0.8
			local r = 0.108 * LS * o.r
			local wys, tl = skoki(p0.Y, v.Y, 20, r, d, 0.30)
			local kr = min(d, (tl or d) + 0.25) -- po upadku przestaje się kręcić
			k.m.Transparency = 0
			k.m.Size = k.b * (0.205 * LS * o.r * (1 - gladko(zy - 0.5, zy, d)))
			k.m.CFrame = CF(p0.X + v.X * h, wys, p0.Z + v.Z * h) * BRAMA.Rotation * CFrame.Angles((o.a - 0.5) * (0.9 + 11 * kr), (o.b - 0.5) * (1.4 + 11 * kr), (o.c - 0.5) * 9 * kr + o.a * 6)
		end
	end
	for i, k in self.monety do
		local q, ob, w = moneta(i, t)
		if q and w > 0.02 then
			k.m.Transparency = 0
			k.m.Size, k.m.CFrame = k.b * w, CF(q) * ob
		else
			k.m.Transparency = 1
		end
	end

	-- 3. ZŁOTE PĘKNIĘCIA w powietrzu, gdy piłka wbija się w łapę i gdy łapa się na niej zamyka
	do
		local pierwsze = t < PCHA - 1
		local cel, dt, sk = PK + BRAMA.ZVector * (if pierwsze then 0.5 else 0.4), if pierwsze then dk elseif GOL then -1 else d2, if pierwsze then 0.55 else 0.72
		local ku = (kcf.Position - cel).Unit
		for i, j in self.zygzak do
			local a, b = los(i, 81), los(i, 82)
			local y = (dt - 0.04 - 0.05 * a) / 0.62
			if y <= 0 or y >= 1 then
				j:schowaj()
			else
				local f = (i + 0.6 * a) / 7 * TAU
				local dl = (4.2 + 3.6 * b) * wyjscie(min(1, y * 2.4), 3) * (0.3 + 0.7 * sk)
				local A = cel + ku * 1.2
				j:pokaz(L.zygzak(A, A + (prawo * cos(f) + Y * sin(f)) * dl, i * 5.3, 0.55, t, 12), 0.14, function(s) return zanik(y, 0.35) * (1 - 0.4 * s), 1 - 0.7 * s end)
			end
		end
	end

	-- 4. ZŁOTE KROPLE spod rękawic
	for i, k in self.krople do
		local q, w = kropla(i, t)
		if not q or w < 0.02 then
			k.m.Transparency = 1
		else
			local wst = kropla(i, t - 0.012)
			local q2 = wst or kropla(i, t + 0.012)
			local v = if not q2 then Y elseif wst then q - q2 else q2 - q
			local pr = v.Magnitude / 0.012
			local wyd = 1 + 0.045 * min(22, pr)
			k.m.Transparency = 0
			k.m.Size = V3(k.b.X * w, k.b.Y * w * wyd, k.b.Z * w)
			k.m.CFrame = wzdluz(q, if pr > 0.1 then -v.Unit else Y) -- czubek ciągnie się z tyłu
		end
	end

	-- 5. POŚWIATY I ŚWIATŁO
	local Q = self.blask
	local function blysk(d, szybko) return if d < -0.05 then 0 elseif d < 0 then gladko(-0.05, 0, d) else exp(-d * szybko) end
	local wybK, wybL, klasn, wybP = blysk(dk, 6), blysk(t - LAP, 6), blysk(t - KL, 7), if GOL then blysk(t - PCHA, 7) else 0
	local pcha = gladko(KON, KON + 0.1, t) * (1 - gladko(PCHA, PCHA + 0.1, t))
	local ki = (kcf.Position - PK).Unit
	Q[1]:dysk(PK + ki * 1.2, prawo, 1.6 + 3.6 * max(wybK, wybP) + 0.3 * sin(t * 31) * pcha, max(0.9 * wybK, 0.6 * pcha, wybP)) -- żar między łapą a piłką
	Q[2]:dysk(STOI + V3(0, 2.4, 0) + BRAMA.ZVector * 1.6, prawo, 1.2 + 2.4 * klasn, if t < KL + 1 then 0.95 * klasn else 0)
	Q[3]:dysk((rece[1] or PK) + ki * 1.3, prawo, 1.0 + 2.6 * wybL, if t < LAP + 1 then 0.95 * wybL else 0)
	self.lampa.a.CFrame = CF(STOI + V3(0, 3, 0) + BRAMA.ZVector * 3)
	self.lampa.l.Brightness = 0.7 * gladko(KL - 0.05, KL + 0.1, t) * (1 - gladko(PCHA, PCHA + 0.4, t)) + 0.9 * klasn + 1.0 * wybL
end

function M:sila(t) -- 0–1: jak mocno świeci ta chwila
	local function blysk(d, szybko) return if d < -0.05 then 0 elseif d < 0 then gladko(-0.05, 0, d) else exp(-d * szybko) end
	return max(blysk(t - KON, 6), 0.6 * blysk(t - KL, 7), if GOL then blysk(t - PCHA, 7) else max(blysk(t - TE, 7), 0.6 * blysk(t - LAP, 6)))
end
return M
