--!native
--!optimize 2
-- OBRONA „CARDBOARD TITAN”: arkusze tektury składają się w wielkiego kota-robota, łapy łapią kłębek, a potem pudło (obrona) albo rozpad (gol).
-- Właściciel: agent od obrony (razem z Bramkarz.luau, DaneBramkarza.luau, bramkarz_dane.py i SiatkiObrony.luau). Umowa z init.luau:
--   nowy(dom, sc) → obiekt; ustaw(t, r) gdy widać boisko; schowaj() raz, gdy wjadą plansze; plansza(t, uk, kcf) pod planszami; sila(t) 0–1 do bloom
--   Obrona.pilka(t, bramkarz) → środek piłki od SM do WRACA (tylko obrona); Obrona.WSTRZASY
--   Dla strzału, wszystko w świecie: lapy(t) → {prawa, lewa} CFrame dłoni; nadgarstki(t) → {{cf, bok, dl}, …} przedramion; tulow(t) → CFrame tułowia
-- Wszystko liczy się w układzie bramki (U.BRAMA): +X w prawo na ekranie, +Z ku strzelcowi. „Prawa” dłoń tytana jest po lewej stronie ekranu.
local L = require(script.Parent.Klocki)
local Czas = require(script.Parent.Czas)
local U = require(script.Parent.Uklad)
local S = require(script.Parent.SiatkiObrony)
local Sceneria = require(script.Parent.Sceneria)
local udzial, gladko, klucze, mix, los, wyjscie = L.udzial, L.gladko, L.klucze, L.mix, L.los, L.wyjscie
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, rad, max, min, abs, exp, pi, sqrt = math.sin, math.cos, math.rad, math.max, math.min, math.abs, math.exp, math.pi, math.sqrt
local Y, TAU, ZERO = Vector3.yAxis, 2 * math.pi, Vector3.zero
local BRAMA, K = U.BRAMA, U.KARTON
local M = {}
M.__index = M
M.BRYLA = U.TYTAN.tulow -- wymiary tułowia: strzał owija go nitkami
local GOL = Czas.GOL
local PCHA = if GOL then Czas.KR else Czas.SM -- koniec siłowania
local LAD = 11.33 -- (obrona) pudło uderza o posadzkę przed bramką
local HOP = 11.46 -- (obrona) piłka wyskakuje spod klap
local ZRZUT = if GOL then Czas.OTRZ + 0.24 else 1e3 -- (gol) pudło zlatuje z głowy bramkarza
local function lok(p) return BRAMA:PointToObjectSpace(p) end
local function lokCF(cf) return BRAMA:ToObjectSpace(cf) end

---------------------------------------------------------------- szkielet tytana: jedno miejsce prawdy dla rysowania i dla nitek strzału
-- Dłoń: +Y od nadgarstka ku palcom, +Z wewnętrzna strona (ku piłce), środek w środku śródręcza.
local PKL = lok(U.PK)
local CHWYT = CF(PKL) * KAT(0, rad(27), 0) -- obrócony ku kamerze, żeby kłębek było widać między palcami
local DLON = 1.45 -- wielkość dłoni tytana (połowa wysokości śródręcza)
local KOSC1, KOSC2 = 3.6, 3.6 -- ramię i przedramię; gdy sięga dalej, rozsuwają się jak pudła wsunięte jedno w drugie
local PRZED_BOK, PRZED_DL = 1.22, 3.0 -- pudło przedramienia: pół boku i długość

-- Pudła tytana: wymiary i chwila, w której wskakują na miejsce; str: z której strony nadlatuje arkusz
local BRYLY = {
	biodra = { r = V3(7.2, 3.2, 3.8), T = 2.98, str = 1, wz = "tulow", waga = 1, lot = 0.54 },
	tulow = { r = U.TYTAN.tulow, T = 3.20, str = -1, wz = "tulow", waga = 1, lot = 0.72 },
	bark1 = { r = V3(2.9, 2.9, 3.1), T = 3.36, str = -1, wz = "male1", waga = 0.5 },
	bark2 = { r = V3(2.9, 2.9, 3.1), T = 3.44, str = 1, wz = "male3", waga = 0.5 },
	ramie1 = { r = V3(2.1, 2.9, 2.1), T = 3.52, str = -1, wz = "male2", waga = 0.25 },
	ramie2 = { r = V3(2.1, 2.9, 2.1), T = 3.58, str = 1, wz = "male2", waga = 0.25 },
	przed1 = { r = V3(2 * PRZED_BOK, PRZED_DL, 2 * PRZED_BOK), T = 3.66, str = -1, wz = "male3", waga = 0.25 },
	przed2 = { r = V3(2 * PRZED_BOK, PRZED_DL, 2 * PRZED_BOK), T = 3.72, str = 1, wz = "male1", waga = 0.25 },
	dlon1 = { r = V3(2.0, 1.5, 0.9) * DLON, T = 3.80, str = -1, wz = "dlon", waga = 0.3 },
	dlon2 = { r = V3(2.0, 1.5, 0.9) * DLON, T = 3.86, str = 1, wz = "dlon", waga = 0.3 },
	glowa = { r = U.TYTAN.glowa, T = 4.02, str = -1, wz = "glowa", waga = 1.2 },
}
local UCHO = { 4.10, 4.16 }

-- czas, x, y, z środka tułowia, pochylenie do przodu, obrót ku kamerze, przechył
local TUL = {
	{ 2.60, 1.2, 6.2, -5.4, 0, 8, 0 },
	{ 3.98, 1.2, 6.2, -5.4, 0, 8, 0 },
	{ 4.08, 1.2, 5.9, -5.4, 3, 8, 0 },
	{ 4.32, 1.2, 6.5, -5.5, -5, 10, 0 }, -- prostuje się i pręży
	{ 4.58, 1.4, 6.6, -6.0, -13, 13, -2 }, -- zamach
	{ 4.86, 0.9, 8.3, -3.7, 20, 12, 0 },
	{ 5.00, 0.7, 8.6, -3.2, 25, 12, 0 }, -- łapy zamykają się na kłębku
	{ 5.13, 1.0, 8.2, -4.0, 18, 14, 2 }, -- odrzut
	{ 5.42, 0.7, 8.6, -3.3, 24, 12, 0 },
	{ 10.30, 0.7, 8.6, -3.3, 24, 12, 0 },
}
-- czas, wysunięcie z tułowia, pochylenie, obrót, przechył głowy
local GLOWA = {
	{ 2.60, 0, 0, 0, 0 }, { 4.02, 0, 0, 0, 0 }, { 4.10, -0.12, 6, 0, 0 }, { 4.32, 0, -6, 4, 0 }, { 4.58, 0, 6, 6, 4 }, { 4.90, 0, -8, 6, 0 },
	{ 5.00, 0.1, -6, 6, 0 }, { 5.13, 0, -14, 6, -5 }, { 5.42, 0, -8, 6, 2 }, { 10.30, 0, -8, 6, 2 },
}
local function dodaj(tab, nowe) for _, w in nowe do table.insert(tab, w) end end
if GOL then
	dodaj(TUL, { { 10.56, 0.7, 8.5, -3.4, 23, 12, 1 }, { 10.74, 1.0, 8.2, -4.0, 14, 14, -2 }, { 10.90, 1.1, 8.6, -4.3, 8, 15, 0 } }) -- nitki ściągają go jak paczkę
	dodaj(GLOWA, { { 10.54, 0, -8, 6, 2 }, { 10.72, 0.25, -14, 8, -6 }, { 10.90, 0.45, -8, 8, 5 } })
else
	dodaj(TUL, { { 10.52, 0.7, 8.6, -3.3, 25, 12, 0 }, { 10.78, 0.8, 7.7, -3.9, 27, 12, 0 }, { 11.00, 0.6, 9.3, -3.0, 16, 8, 0 }, -- przysiada i wybija się nad poprzeczką
		{ 11.10, 0.6, 10.3, -1.2, 8, 4, 0 }, { 11.19, 0.6, 9.5, 1.2, 3, 0, 0 }, { LAD, 0.6, 2.7, 2.6, 0, 0, 0 } })
	dodaj(GLOWA, { { 10.52, 0, -8, 6, 2 }, { 10.78, 0, 2, 6, 0 }, { 11.00, 0, -4, 2, 0 }, { 11.08, -0.6, 0, 0, 0 }, { 11.24, -4.7, 0, 0, 0 } })
end
local function wstrzas(t) -- każde pudło, które siada na miejscu, przygniata całość
	local y = 0
	for _, b in BRYLY do
		local e = t - b.T
		if e > 0 and e < 0.6 and b.T > 3.0 then y -= 0.22 * b.waga * exp(-9 * e) * sin(24 * e) end
	end
	return y
end
local function tulow(t)
	local k = {}
	for i = 2, 7 do k[i] = klucze(TUL, t, i) end
	local W = TAU / Czas.D
	local luz = if GOL then 1 else 1 - gladko(10.8, 11.1, t) -- pudło na posadzce stoi, oddycha tylko nad nią
	local nap = gladko(5.0, 5.2, t) * (1 - gladko(PCHA - 0.05, PCHA, t)) -- drży z wysiłku
	return CF(k[2] + luz * 0.05 * sin(t * W * 11), k[3] + luz * 0.09 * sin(t * W * 14) + wstrzas(t) + nap * 0.03 * sin(t * 41), k[4])
		* KAT(0, rad(k[6] + luz * 1.2 * sin(t * W * 9)), 0) * KAT(rad(k[5]), 0, rad(k[7] + luz * 0.8 * sin(t * W * 13 + 1) + nap * 0.35 * sin(t * 37)))
end
local function glowa(t, tu)
	local k = {}
	for i = 2, 5 do k[i] = klucze(GLOWA, t, i) end
	local W = TAU / Czas.D
	return tu * CF(0, 3.2, 0.15) * KAT(0, rad(k[4] + 1.6 * sin(t * W * 12)), 0) * KAT(rad(k[3]), 0, rad(k[5] + 1.2 * sin(t * W * 10))) * CF(0, 2.32 + k[2], 0)
end
-- nacisk: szczęki łap drżą pod naporem kłębka; k: 1 dłoń prawa tytana (lewa strona ekranu), −1 lewa
local function drzy(t, k)
	local sil = gladko(4.98, 5.02, t) * (1 - gladko(PCHA - 0.02, PCHA + 0.05, t))
	return sil * (0.045 * sin(t * 47 + k) + 0.03 * sin(t * 79 + 2 * k) + 0.05 * sin(t * 13 + k))
end
local OSIE = {}
for i, k in { 1, -1 } do OSIE[i] = CFrame.fromMatrix(ZERO, Y * k, Vector3.zAxis, Vector3.xAxis * k) * KAT(rad(3), 0, 0) end
local function dlon(t, i, tu)
	local k = if i == 1 then 1 else -1
	-- złożona przy boku, podniesiona pięść, zamach szeroko, chwyt
	local bok = tu * CF(-6.0 * k, 0.2, 2.6) * KAT(rad(-18), 0, 0)
	local gora = tu * CF(-6.5 * k, 5.4, 2.2) * KAT(rad(-6), rad(16 * k), rad(5 * k))
	local szer = tu * CF(-8.2 * k, 6.4, 0.6) * KAT(rad(-14), rad(30 * k), rad(16 * k))
	local d = drzy(t, k)
	local otw = 2.6 * (1 - gladko(4.62, 5.0, t)) + 0.16 * exp(-9 * max(0, t - 5)) * sin(30 * max(0, t - 5))
	local chw = CHWYT * OSIE[i] * CF(0.10 * d, -1.25 + d, -(U.RP + 0.53 * DLON) - otw - 0.4 * abs(d))
	local w1 = gladko(4.06 + 0.04 * i, 4.34, t)
	local w2 = gladko(4.38, 4.62, t)
	local w3 = gladko(4.60, 4.94, t)
	local q = bok:Lerp(gora, w1):Lerp(szer, w2)
	local luk = Y * (4.8 * w3 * (1 - w3)) -- łapa idzie górą, nad poprzeczką
	local cf = CF(q.Position:Lerp(chw.Position, w3) + luk) * q.Rotation:Lerp(chw.Rotation, w3)
	if not GOL and t > PCHA then -- wrzuca kłębek do środka i sama się tam chowa
		local w4, w5 = gladko(PCHA, PCHA + 0.16, t), gladko(PCHA + 0.12, PCHA + 0.28, t)
		local nad = tu * CF(-(U.RP + 0.6) * k, 3.8, 1.2) * OSIE[i].Rotation
		cf = cf:Lerp(nad, w4):Lerp(tu * CF(-1.4 * k, 0, 0) * OSIE[i].Rotation, w5)
	end
	return cf, w3
end
local function zwin(t) return if GOL then 0 else gladko(PCHA + 0.02, PCHA + 0.26, t) end -- ręce wsuwają się do pudła
-- bark, łokieć, nadgarstek; łokieć z odwrotnej kinematyki, przy dalekim sięgnięciu kości się rozsuwają
local function reka(t, i, tu)
	local k = if i == 1 then 1 else -1
	local dl, w3 = dlon(t, i, tu)
	local zw = zwin(t)
	local bark = tu * V3(-4.9 * k * (1 - 0.8 * zw), 2.0 * (1 - zw), 0.3)
	local nad = dl * V3(0, -0.95 * DLON * (1 - zw), 0)
	local v = nad - bark
	local m = max(0.05, v.Magnitude)
	local e = v / m
	local roz = max(1 - 0.85 * zw, m * 1.03 / (KOSC1 + KOSC2))
	local a, b = KOSC1 * roz, KOSC2 * roz
	local x = (a * a - b * b + m * m) / (2 * m)
	local kier = V3(-k, mix(-0.7, 1.3, w3), mix(-0.2, 0.15, w3) - 4.5 * w3 * (1 - w3)) -- w zamachu łokieć idzie do tyłu
	local h = (kier - e * kier:Dot(e)).Unit
	return { dlon = dl, bark = bark, nad = nad, lok = bark + e * x + h * sqrt(max(0, a * a - x * x)), bok = e:Cross(h) * k } -- bok: prostopadle do obu kości
end
local pam = { t = -1 }
local function szkielet(t) -- zapamiętany dla tej samej chwili: pyta rysowanie i strzał
	if pam.t ~= t then
		local tu = tulow(t)
		pam = { t = t, tul = tu, gl = glowa(t, tu), [1] = reka(t, 1, tu), [2] = reka(t, 2, tu) }
	end
	return pam
end
local function wzdluz(a, b, bok) -- +Y od a do b, X jak najbliżej `bok`
	local d = b - a
	local y = if d.Magnitude > 1e-3 then d.Unit else Y
	local x = bok - y * bok:Dot(y)
	return CFrame.fromMatrix((a + b) / 2, if x.Magnitude > 1e-3 then x.Unit else y:Cross(Vector3.zAxis).Unit, y)
end
local function przedramie(r) -- pudło przedramienia: zaczyna się tuż za nadgarstkiem
	local d = r.lok - r.nad
	local y = if d.Magnitude > 1e-3 then d.Unit else Y
	return wzdluz(r.nad + y * 0.10, r.nad + y * (0.10 + PRZED_DL), r.bok)
end
-- Dłonie tytana w świecie, po obu stronach piłki; strzał owija wokół nich nitki. Od KON do końca siłowania stoją przy PK.
function M.lapy(t)
	local s = szkielet(t)
	return { BRAMA * s[1].dlon, BRAMA * s[2].dlon }
end
-- Środek bryły tułowia w świecie (wymiary U.TYTAN.tulow), do nitek ściskających tytana jak paczkę.
function M.tulow(t) return BRAMA * szkielet(t).tul end
-- Przedramiona dla zwojów nitki: cf (+Y od dłoni do łokcia), bok = pół boku pudła, dl = długość pudła. To samo pudło rysuje `ustaw`.
function M.nadgarstki(t)
	local s, w = szkielet(t), {}
	for i = 1, 2 do w[i] = { cf = BRAMA * przedramie(s[i]), bok = PRZED_BOK, dl = PRZED_DL } end
	return w
end

---------------------------------------------------------------- piłka po obronie: w łapach do pudła, wyskok spod klap w rękawice, wyrzut
local rece -- gdzie bramkarz trzyma piłkę: chwyt i wyrzut
function M.pilka(t, bramkarz)
	rece = rece or { bramkarz:pilka(Czas.LAP), bramkarz:pilka(Czas.RZUT) }
	if t < HOP then
		local tu = szkielet(t).tul
		return BRAMA * PKL:Lerp(tu * V3(0, 3.9, 1.2), gladko(Czas.SM, Czas.SM + 0.16, t)):Lerp(tu * V3(-1.2, -0.4, 0.2), gladko(Czas.SM + 0.13, LAD - 0.02, t))
	elseif t < Czas.LAP then
		local x = udzial(HOP, Czas.LAP, t)
		return (BRAMA * V3(-0.7, 3.4, 3.4)):Lerp(rece[1], x) + Y * (4 * 2.1 * x * (1 - x))
	elseif t <= Czas.RZUT then
		return bramkarz:pilka(t)
	end
	local x = udzial(Czas.RZUT, Czas.WRACA, t)
	return rece[2]:Lerp(V3(U.B0.X, U.RP, U.B0.Z), x) + Y * (4 * 2.6 * x * (1 - x))
end
M.WSTRZASY = { { BRYLY.biodra.T, 0.07 }, { BRYLY.tulow.T, 0.08 }, { BRYLY.glowa.T, 0.13 } }
dodaj(M.WSTRZASY, if GOL then { { Czas.KR, 0.36 }, { Czas.PUDLO, 0.12 } } else { { LAD, 0.36 }, { Czas.WIEKO, 0.12 } })

---------------------------------------------------------------- części: pokazanie, chowanie, odbicie w posadzce
-- Bryły są nieprzezroczyste: rosną i maleją, nigdy nie bledną. `s` to skala: liczba albo Vector3.
local function ukryj(x)
	if not x.wid then return end
	x.wid = false
	x.m.Transparency = 1
	if x.odb then x.odb.Transparency = 1 end
end
local function pokaz(x, cf, s) -- cf w układzie bramki
	s = s or 1
	if (if type(s) == "number" then s else min(s.X, s.Y, s.Z)) < 0.008 then return ukryj(x) end
	if x.s ~= s then
		x.s = s
		x.m.Size = x.b * s
		if x.odb then x.odb.Size = x.b * s end
	end
	local w = BRAMA * cf
	x.m.CFrame = w
	if x.odb then x.odb.CFrame = Sceneria.odbij(w) end
	if not x.wid then
		x.wid = true
		x.m.Transparency = 0
		if x.odb then x.odb.Transparency = 0 end
	end
end
local function skoki(y, vy, g, r, cz, odb) -- pionowy ruch z odbiciami od posadzki
	for _ = 1, 4 do
		local l = (vy + sqrt(max(0, vy * vy + 2 * g * (y - r)))) / g
		if cz <= l then break end
		cz -= l
		vy, y = (g * l - vy) * odb, r
		if vy < 0.5 then return r end
	end
	return max(r, y + vy * cz - g / 2 * cz * cz)
end
-- płachta albo pudło spłaszczone na posadzce: wiatr porywa je w prawo i w górę, za kadr; q: sekundy od oderwania, 0.8 s
local function odlot(cf, q, i, nisko) -- nisko: wielkie ściany najpierw suną tuż nad posadzką, żeby nie zasłonić bramkarza
	local a, b, c = los(i, 41), los(i, 42), los(i, 43)
	local s = 1.5 * q + 24 * q * q
	local k = if nisko then gladko(4.5, 11, s) else 1
	return CF(cf.Position + V3(0.86 * s + 0.8 * sin(q * 7 + i) * min(1, 4 * q), (0.10 * s + (0.42 + 0.3 * a) * s * min(1, q * 2.2)) * mix(0.16, 1, k), -(0.10 + 0.5 * b) * s)) * cf.Rotation
		* KAT((a - 0.5) * 9 * q * q * k + 1.2 * q * k, (b - 0.5) * 7 * q * q * k, (c - 0.3) * 10 * q * q * k), 1 - gladko(0.42, 0.80, q)
end

---------------------------------------------------------------- budowa
function M.nowy(dom, sc)
	local s = setmetatable({ sc = sc, pole = {}, pl = {}, dom = dom }, M)
	local wzory = {
		tulow = S.tulow(), glowa = S.glowa(), male1 = S.male(1), male2 = S.male(2), male3 = S.male(3), dlon = S.dlon(), palec = S.palec(), ucho = S.ucho(),
		arkusz = S.arkusz(), oko = S.oko(), otwor = S.otwor(), tasma = S.tasma(), wst1 = S.wstazka(1), wst2 = S.wstazka(2), skr1 = S.skrawek(1), skr2 = S.skrawek(2),
	}
	local function daj(m, lista, odb)
		m.Transparency, m.Parent = 1, dom
		local x = { m = m, b = m.Size, wid = false, s = 1 }
		if odb then
			x.odb = m:Clone()
			x.odb.Name, x.odb.Parent = "KartonOdbicie", dom
		end
		table.insert(lista or s.pole, x)
		return x
	end
	local function kopia(n, odb, lista) return daj(wzory[n]:Clone(), lista, odb) end
	local function klocek(kolor, lista)
		local p = Instance.new("Part")
		p.Name, p.Material, p.Color, p.Size = "Karton", Enum.Material.SmoothPlastic, kolor, V3(1, 1, 1)
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		return daj(p, lista)
	end
	local function kilka(n, f)
		local w = {}
		for i = 1, n do w[i] = f(i) end
		return w
	end
	local function palce(lista) return kilka(10, function() return kopia("palec", false, lista) end) end -- cztery palce po dwa człony i kciuk
	s.bryly, s.siatki = {}, {}
	for n, b in BRYLY do
		s.bryly[n] = kopia(b.wz, n == "biodra" or n == "tulow" or n == "glowa")
		s.siatki[n] = kilka(6, function() return kopia("arkusz") end)
	end
	s.pas = kopia("tulow")
	s.rekawy = kilka(4, function() return klocek(K.ciemny) end) -- węższe pudła wsunięte w ramię i przedramię
	s.lokcie = kilka(2, function(i) return kopia("male" .. i + 1) end)
	s.palce = { palce(), palce() }
	s.uszy = kilka(2, function() return kopia("ucho", true) end)
	s.oczy = kilka(2, function() return kopia("oko", true) end)
	s.otwory = kilka(2, function() return kopia("otwor") end)
	s.usta = kilka(16, function() return klocek(K.marker) end)
	s.wasy = kilka(6, function() return klocek(K.marker) end)
	s.tasmy = kilka(6, function() return kopia("tasma") end)
	s.wstazki = kilka(22, function(i) return kopia("wst" .. i % 2 + 1) end)
	s.skrawki = kilka(28, function(i) return kopia("skr" .. i % 2 + 1) end)
	s.krazace = kilka(10, function(i) return kopia("skr" .. i % 2 + 1) end)
	s.blaski = kilka(2, function() return L.Smuga.nowa(sc.kotwica, K.mieta, K.mieta, 0, true, 1) end)
	s.kurz = kilka(9, function() return L.Smuga.nowa(sc.kotwica, K.jasny, K.jasny, 0, true, 0.5) end)
	local wloczka = require(script.Parent.Strzal).NITKI == true -- resztki włóczki zostają tylko po strzale, który leci na nitkach
	if GOL then
		s.pudla = {}
		s:_rozpad(function(cf, r, zm) -- pudło z rozpadu: skąd rusza, wymiary, do jakiej części maleje w locie
			table.insert(s.pudla, { x = kopia("male" .. #s.pudla % 3 + 1), cf = cf, r = r, zm = zm })
		end)
		s.czapka = daj(S.czapka(), nil, true)
		s.petle = kilka(if wloczka then 4 else 0, function(i) return daj(S.petla(i)) end)
		s.konce = kilka(if wloczka then 2 else 0, function() return daj(S.nitka(2)) end)
	else
		s.wielkie = daj(S.wielkie(), nil, true)
		s.klapy = kilka(2, function() return kopia("arkusz") end)
		s.oslony = kilka(4, function() return kopia("arkusz") end)
		s.szpara = klocek(K.marker) -- otwór na oczy w rozłożonej ścianie
		s.nitki = {}
		if wloczka then
			wzory.nitka = S.nitka(1)
			s.nitki = kilka(4, function() return kopia("nitka") end)
			table.insert(s.nitki, daj(S.nitka(2)))
		end
	end
	-- łapa na planszy: ta sama dłoń w innej wielkości, z przedramieniem i taśmą
	s.lapa = { dlon = kopia("dlon", false, s.pl), palce = palce(s.pl), przed = kopia("male2", false, s.pl), rekaw = klocek(K.ciemny, s.pl), tasma = kopia("tasma", false, s.pl) }
	return s
end

---------------------------------------------------------------- dłoń: palce zginane w dwóch stawach
-- zg: 0 otwarta, 1 zaciśnięta; kc: strona kciuka (+1 ku +X dłoni); wys(j): 0–1, ile palca już jest
local function rysujDlon(pal, cf, w, zg, kc, wys)
	for j = 1, 4 do
		local u = j - 2.5
		local sk = w * (if wys then wys(j) else 1)
		local p = cf * CF(u * 0.50 * w, 0.70 * w, 0.05 * w) * KAT(0, 0, rad(-3.5 * u * (1 - zg))) * KAT(rad(8 + 42 * zg + 3 * abs(u)), 0, 0)
		pokaz(pal[2 * j - 1], p, sk)
		pokaz(pal[2 * j], p * CF(0, 0.74 * sk, 0) * KAT(rad(16 + 62 * zg), 0, 0), sk * 0.96)
	end
	local sk = w * (if wys then wys(5) else 1)
	local p = cf * CF(kc * 0.92 * w, -0.25 * w, 0.12 * w) * KAT(rad(24 + 14 * zg), 0, rad(-kc * (48 - 14 * zg)))
	pokaz(pal[9], p, sk)
	pokaz(pal[10], p * CF(0, 0.74 * sk, 0) * KAT(rad(22 + 30 * zg), 0, rad(kc * 24)), sk * 0.92)
end

---------------------------------------------------------------- arkusz składany w pudło: sześć ścian na zawiasach, x: 0 płasko, 1 zamknięte
local PI2 = pi / 2
local function rozloz(p, cf, r, x, sk, bezWieka)
	local w, h, d = r.X * sk, r.Y * sk, r.Z * sk
	local q = PI2 * (1 - x)
	local g = 0.06
	local function plat(i, c, a, b) pokaz(p[i], c, V3(a / 4, b / 4, 1)) end
	local dno = cf * CF(0, -h / 2, 0)
	local tyl = dno * CF(0, 0, -d / 2) * KAT(-q, 0, 0)
	plat(1, dno * CF(0, g, 0) * KAT(PI2, 0, 0), w, d)
	plat(2, dno * CF(0, 0, d / 2) * KAT(q, 0, 0) * CF(0, h / 2, -g), w, h)
	plat(3, tyl * CF(0, h / 2, g), w, h)
	plat(4, dno * CF(w / 2, 0, 0) * KAT(0, 0, -q) * CF(-g, h / 2, 0) * KAT(0, PI2, 0), d, h)
	plat(5, dno * CF(-w / 2, 0, 0) * KAT(0, 0, q) * CF(g, h / 2, 0) * KAT(0, PI2, 0), d, h)
	if bezWieka then ukryj(p[6]) else plat(6, tyl * CF(0, h, 0) * KAT(PI2 * x, 0, 0) * CF(0, d / 2, -g), w, d) end
end
local DALEKO = { [-1] = lok(V3(-34, 12, -58)), [1] = lok(V3(66, 15, -50)) } -- skąd nadlatują: daleko w tle, z obu stron
local LOT = 0.86 -- pierwsze dwa mają krótszy lot (`lot`), bo ruszają dopiero na klaśnięcie
-- lot arkusza: z dali po łuku nad miejsce, składa się w powietrzu, zawis i uderzenie z góry
function M:_nadlot(n, b, cel, t)
	local lot = b.lot or LOT
	local q = (t - (b.T - lot)) / lot
	local p = self.siatki[n]
	if q <= 0 or q >= 1 then
		for _, x in p do ukryj(x) end
		return
	end
	local reka1 = b.waga < 1
	local e = gladko(0, 0.76, q) ^ 0.8
	local zaw = cel.Position + V3(if reka1 then b.str * 2.4 else 0, 2.4 + 0.5 * gladko(0.72, 0.86, q), if reka1 then 0.8 else 0)
	local a, c = cel.Position:Lerp(DALEKO[b.str], lot / LOT) + V3(0, 7 * los(b.T * 100, 3), 0), cel.Position + V3(b.str * 9, 8, -3)
	local pz = a * (1 - e) ^ 2 + c * (2 * e * (1 - e)) + zaw * (e * e)
	local sp = 1 - gladko(0.05, 0.78, q)
	local rot = cel.Rotation * KAT(b.str * 5.5 * sp, 3.4 * sp * b.str, 2.6 * sp)
	rozloz(p, CF(pz:Lerp(cel.Position, udzial(0.86, 1, q) ^ 2)) * rot, b.r, gladko(0.44, 0.84, q), mix(0.30, 1, gladko(0.10, 0.80, q)) * gladko(-0.02, 0.12, q))
end
local function siada(e) return if e < 0 or e > 0.6 then 0 else 0.15 * exp(-9 * e) * cos(27 * e) end -- zgniot i dobicie po uderzeniu
local function wyskok(a, b, t) return L.sprezyscie(udzial(a, b, t)) end -- wysuwa się z przestrzeleniem

---------------------------------------------------------------- twarz: miętowe oczy i markerowy pyszczek, który przechodzi od uśmiechu do „o”
function M:_twarz(t, r)
	local gl, tu = szkielet(t).gl, szkielet(t).tul
	local koniec = GOL and t >= PCHA
	local zdz = if GOL then gladko(10.50, 10.66, t) else 0 -- zdziwienie
	local wys = gladko(4.62, 4.9, t) * (1 - zdz) * (if GOL then 1 else 1 - gladko(10.86, 11.0, t)) -- wysiłek
	local rys = gladko(4.30, 4.52, t) -- marker rysuje się od lewej do prawej
	local zap = if t < Czas.OCZY then 0 else wyskok(Czas.OCZY, Czas.OCZY + 0.16, t)
	local mrug = 1 - 0.95 * max(0, 1 - abs(t - 4.52) / 0.06)
	local PR = 2.33 -- przód głowy
	local wsz = if GOL then 0 else gladko(PCHA + 0.06, PCHA + 0.24, t) -- oczy zjeżdżają do otworu pudła
	for i, z in { -1, 1 } do
		local o = gl * CF(1.72 * z, 0.45, PR)
		if t >= BRYLY.glowa.T and wsz < 0.4 and not koniec then pokaz(self.otwory[i], o, 0.80 * (0.92 + 0.12 * zdz) * (1 - 2.4 * wsz)) else ukryj(self.otwory[i]) end
		if zap <= 0 or koniec then
			ukryj(self.oczy[i])
			self.blaski[i]:schowaj()
			continue
		end
		local sx = 0.74 * zap * (1 + 0.16 * zdz)
		local sy = sx * mrug * (1 - 0.38 * wys)
		local cf = o * CF(0, 0, 0.03) * KAT(0, 0, rad(-13 * z * wys))
		if wsz > 0 then
			-- w pudle: mruga po zatrzaśnięciu, potem zerka na boki i w górę
			local m = 1
			for _, c in { 11.45, 11.62, 12.55, 13.30, 13.42 } do m = min(m, 1 - max(0, 1 - abs(t - c) / 0.06)) end
			m *= 1 - gladko(14.36, 14.50, t)
			local pat = 0.34 * gladko(11.9, 12.1, t) * (1 - gladko(12.5, 12.6, t)) - 0.34 * gladko(12.6, 12.8, t) * (1 - gladko(13.2, 13.35, t))
			cf = cf:Lerp(tu * CF(0.95 * z + pat, S.OTWOR.y + 0.10 * gladko(11.9, 12.2, t) * (1 - gladko(13.2, 13.3, t)), U.PUDLO.bryla.Z / 2 - 0.42), wsz)
			sx, sy = mix(sx, 0.50, wsz), mix(sy, 0.50, wsz) * m * (1 - 0.98 * gladko(0.02, 0.22, wsz) * (1 - gladko(0.80, 1, wsz)))
		end
		pokaz(self.oczy[i], cf, V3(sx, sy, max(0.05, sx)))
		r.przod(self.blaski[i], BRAMA * cf.Position, (if wsz > 0 then 1.3 else 2.0) * (1 + 0.6 * exp(-7 * (t - Czas.OCZY))), 0.34 * min(1, zap) * (if wsz > 0 then sy / 0.5 else 1), 0.4)
	end
	local widac = rys > 0 and wsz < 0.4 and not koniec
	local function pkt(s)
		local x, y = (s * 2 - 1) * 0.98, -0.40 * abs(sin(TAU * s)) ^ 0.8 * (1 - 0.45 * wys) + 0.05 * wys * sin(s * 25) -- „ω”
		local a = PI2 + TAU * s
		return V3(mix(x, 0.42 * cos(a), zdz), mix(y, 0.52 * sin(a) - 0.2, zdz) - 0.80, PR + 0.02)
	end
	for i, x in self.usta do
		local a, b = (i - 1) / #self.usta, min(i / #self.usta, rys)
		if not widac or a >= b then
			ukryj(x)
		else
			local p, q = pkt(a), pkt(b)
			local d = q - p
			local m = d.Magnitude
			local u = if m > 1e-3 then d / m else Vector3.xAxis
			pokaz(x, gl * CFrame.fromMatrix((p + q) / 2, u, V3(-u.Y, u.X, 0)), V3(m + 0.10, 0.15, 0.05))
		end
	end
	for i, x in self.wasy do
		local z, j = if i <= 3 then -1 else 1, (i - 1) % 3 - 1
		local d = 1.0 * gladko(4.36 + 0.03 * i, 4.44 + 0.03 * i, t)
		if not widac or d <= 0.02 then
			ukryj(x)
		else
			pokaz(x, gl * CF(2.42 * z, -0.62 - 0.34 * j, PR + 0.02) * KAT(0, 0, rad(z * (-11 * j + 3 * sin(t * 6 + i)))) * CF(d / 2 * z, 0, 0), V3(d, 0.10, 0.05))
		end
	end
end

---------------------------------------------------------------- tytan od pierwszego arkusza do końca siłowania
local function uchoTytana(t, i, gl, lot)
	local z = if i == 1 then -1 else 1
	local strz = 5 * sin(t * 5.1 + i) + 16 * exp(-12 * abs(t - 5.02)) - (if GOL then 22 * gladko(10.5, 10.62, t) else 0)
	return gl * CF(2.25 * z + 5 * z * lot, 2.30 + 7 * lot, -0.3) * KAT(lot * 7, lot * 5 * z, rad(-9 * z - z * strz * 0.35))
end
function M:_tytan(t, r)
	local s = szkielet(t)
	local tu, gl = s.tul, s.gl
	local jest = t < (if GOL then PCHA else LAD) -- uszy jadą z pudłem do lądowania
	local cialo = t < (if GOL then PCHA else 11.27) -- reszta jest już wtedy schowana w pudle
	local zw = zwin(t)
	local sk = 1 - 0.55 * zw -- pudła maleją, gdy wsuwają się jedno w drugie
	local bio = CF(1.2, 1.6, -5.4) * KAT(0, rad(8), 0)
	if not GOL and t > PCHA - 0.02 then bio = bio:Lerp(tu, gladko(PCHA - 0.02, PCHA + 0.14, t)) end -- podskakuje razem z tułowiem i chowa się w nim
	local miejsce = { biodra = bio, tulow = tu, glowa = gl }
	for i = 1, 2 do
		local a = s[i]
		miejsce["bark" .. i] = CF(a.bark) * tu.Rotation
		miejsce["ramie" .. i] = wzdluz(a.bark, a.lok, a.bok)
		miejsce["przed" .. i] = przedramie(a)
		miejsce["dlon" .. i] = a.dlon
	end
	for n, b in BRYLY do
		local x, cel = self.bryly[n], miejsce[n]
		if t < 5 or self.skladane then self:_nadlot(n, b, cel, t) end
		if not cialo or t < b.T or (n == "tulow" and not GOL and t >= PCHA + 0.16) then -- od PCHA + 0.16 rysuje się wielkie pudło
			ukryj(x)
			continue
		end
		local e = siada(t - b.T)
		local baza = if b.wz == "tulow" then b.r / U.TYTAN.tulow elseif b.wz == "glowa" then V3(1, 1, 1) elseif b.wz == "dlon" then V3(DLON, DLON, DLON) else b.r / 2
		if n == "tulow" then
			if not GOL then baza = baza:Lerp(U.PUDLO.bryla / U.TYTAN.tulow, gladko(PCHA, PCHA + 0.16, t)) end
		else
			baza *= if n == "glowa" then 1 - 0.36 * zw elseif n == "biodra" then 1 - 0.45 * zw else sk
		end
		pokaz(x, cel * CF(0, -b.r.Y * e / 2, 0), baza * V3(1 + 0.5 * e, 1 - e, 1 + 0.5 * e))
	end
	self.skladane = t < 5
	-- pas: pudło wsunięte między biodra a tułów, zakrywa szczelinę, gdy tytan się podnosi
	if cialo and t > BRYLY.tulow.T and zw < 0.6 then
		local a, b = bio * V3(0, 0.4, 0), tu * V3(0, -2.4, 0)
		local w = wzdluz(a, b, tu.XVector)
		pokaz(self.pas, CF(w.Position) * (if zw > 0.12 then tu.Rotation else w.Rotation:Lerp(tu.Rotation, zw / 0.12)), V3(6.3 / 8.2, max(3.4, (b - a).Magnitude + 1.6) / 6.4, 3.4 / 4.6) * (1 - 0.4 * zw))
	else
		ukryj(self.pas)
	end
	for i = 1, 2 do
		local a = s[i]
		local w1 = wyskok(BRYLY["ramie" .. i].T, BRYLY["ramie" .. i].T + 0.14, t)
		local w2 = wyskok(BRYLY["przed" .. i].T, BRYLY["przed" .. i].T + 0.12, t)
		if cialo and w1 > 0 then
			pokaz(self.lokcie[i], CF(a.lok) * przedramie(a).Rotation, 1.16 * w1 * sk)
			pokaz(self.rekawy[2 * i - 1], wzdluz(a.bark, a.lok, a.bok), V3(1.55 * sk, max(0.1, (a.lok - a.bark).Magnitude * w1), 1.55 * sk))
		else
			ukryj(self.lokcie[i])
			ukryj(self.rekawy[2 * i - 1])
		end
		if cialo and w2 > 0 then
			pokaz(self.rekawy[2 * i], wzdluz(a.lok, a.nad, a.bok), V3(1.7 * sk, max(0.1, (a.lok - a.nad).Magnitude * w2), 1.7 * sk))
		else
			ukryj(self.rekawy[2 * i])
		end
		local T = BRYLY["dlon" .. i].T
		if cialo and t > T then
			-- pięść przy prężeniu, otwarta w locie do piłki, zaciśnięta na kłębku
			local zg = mix(mix(0.25, 0.85, gladko(4.08, 4.32, t)), 0.05, gladko(4.52, 4.76, t))
			zg = mix(zg, 0.10, gladko(4.93, 5.03, t)) + 0.5 * drzy(t, i)
			if not GOL then zg = mix(zg, 0.3, gladko(PCHA, PCHA + 0.1, t)) end
			rysujDlon(self.palce[i], a.dlon, DLON * sk, zg, if i == 1 then 1 else -1, function(j) return wyskok(T + 0.02 + 0.04 * j, T + 0.14 + 0.04 * j, t) end)
		else
			for _, p in self.palce[i] do ukryj(p) end
		end
		-- uszy: płaskie trójkąty spadają z góry i nabierają grubości; po rozstrzygnięciu rządzą nimi pudło albo rozpad
		local u, z = self.uszy[i], if i == 1 then -1 else 1
		local q = udzial(UCHO[i] - 0.42, UCHO[i], t)
		if q <= 0 then
			ukryj(u)
		elseif jest then
			local e = siada(t - UCHO[i])
			local cf = uchoTytana(t, i, gl, 1 - gladko(0, 1, q))
			if not GOL then cf = cf:Lerp(tu * CF(3.0 * z, U.PUDLO.bryla.Y / 2 + 0.06, -0.9) * KAT(rad(-5), 0, rad(-6 * z)), gladko(PCHA + 0.05, LAD - 0.06, t)) end
			pokaz(u, cf, V3(1.08 * (1 + 0.5 * e), 1.08 * (1 - e), 1.08 * mix(0.12, 1, gladko(0.55, 1, q))) * gladko(0, 0.2, q))
		end
	end
	self:_twarz(t, r)
	-- taśma przyklejana w biegu: tułów (szew i w poprzek), głowa (przez wierzch i kawałek czoła)
	local ZT = 2.35
	for i, d in {
		{ tu, V3(0, 3.0, ZT), KAT(0, 0, 0), 0.95, 5.4, 3.40, 3.54 },
		{ tu, V3(-2.6, 0.5, ZT + 0.02), KAT(0, 0, rad(94)), 0.85, 5.2, 3.60, 3.74 },
		{ gl, V3(0, 2.43, -2.2), KAT(-PI2, 0, 0) * KAT(0, 0, pi), 0.85, 4.5, 4.10, 4.20 },
		{ gl, V3(0, 2.36, ZT - 0.02), KAT(0, 0, 0), 0.85, 1.05, 4.20, 4.26 },
	} do
		local w = wyjscie(udzial(d[6], d[7], t), 2)
		if jest and w > 0.02 and zw < 0.5 and t < PCHA + (if GOL then 0 else 0.12) then
			pokaz(self.tasmy[i], d[1] * CF(d[2]) * d[3] * CF(0, -d[5] * w / 2, 0), V3(d[4], d[5] * w / 3, 1))
		else
			ukryj(self.tasmy[i])
		end
	end
end

---------------------------------------------------------------- (obrona) wielkie pudło: spada, zatrzaskuje klapy, wypuszcza piłkę, rozkłada się i odlatuje
function M:_wielkiePudlo(t)
	local od, ro = PCHA + 0.16, Czas.ROZKLAD
	local net = self.siatki.tulow
	if t < od then
		for _, w in { { self.wielkie, self.szpara }, self.klapy, self.oslony, self.nitki } do for _, x in w do ukryj(x) end end
		for i = 5, 6 do ukryj(self.tasmy[i]) end
		return
	end
	local r = U.PUDLO.bryla
	local e = t - LAD
	local zg = if e > 0 then 0.17 * exp(-8 * e) * cos(24 * e) else -0.06 * gladko(od, od + 0.1, t) -- w locie lekko wyciągnięte, po uderzeniu zgniot
	if t > HOP then zg -= 0.05 * exp(-9 * (t - HOP)) * sin(26 * (t - HOP)) end -- wyrzuca piłkę
	if t > 11.64 then zg += 0.07 * exp(-9 * (t - 11.64)) * sin(22 * (t - 11.64)) end -- siada na nim bramkarz
	zg += 0.006 * sin(t * 4.3) * gladko(12, 12.4, t) + 0.05 * gladko(ro - 0.16, ro - 0.02, t) -- przysiad przed rozłożeniem
	local cf = szkielet(t).tul * CF(0, -r.Y * zg / 2, 0)
	local kk = V3(1 + 0.45 * zg, 1 - zg, 1 + 0.45 * zg)
	local gora = r.Y / 2 * (1 - zg)
	local roz = t >= ro
	if roz then ukryj(self.wielkie) else pokaz(self.wielkie, cf, kk) end
	local od2 = max(0, t - ro - 0.27)
	local plask = 1 - udzial(ro, ro + 0.27, t) ^ 1.7 + 0.10 * exp(-8 * od2) * abs(sin(19 * od2)) -- 1 pudło stoi, 0 ściany leżą
	local otw = PI2 * (1 - plask)
	local ros = max(0.02, wyskok(od - 0.005, od + 0.17, t))
	-- dwie klapy wieka: zatrzask, a wyskakująca piłka uchyla je jeszcze raz
	for i, z in { -1, 1 } do
		local f = max(0, t - Czas.WIEKO)
		local kat = 118 * (1 - gladko(LAD - 0.03, Czas.WIEKO, t)) + 10 * exp(-10 * f) * abs(sin(26 * f))
			+ (if i == 1 then 74 else 7) * gladko(HOP - 0.03, HOP + 0.04, t) * (1 - gladko(HOP + 0.07, 11.61, t))
		local dl = r.X / 2 + 0.02
		local p = cf * CF(z * r.X / 2 * kk.X, gora + 0.05, 0) * KAT(0, 0, rad(-z * kat)) * CF(-z * dl / 2, 0, 0) * KAT(-PI2, 0, 0)
		local s2 = 1
if roz then -- klapa otwiera się na zawiasie ściany, kładzie się z nią na posadzce i dopiero wtedy odlatuje
			p = CF(U.PUDLO.stoi + V3(z * r.X / 2, 0, 0)) * KAT(0, 0, -z * otw) * CF(0, r.Y, 0) * KAT(0, 0, -z * rad(90 * gladko(ro, ro + 0.16, t))) * CF(-z * dl / 2, 0.05, 0) * KAT(-PI2, 0, 0)
			p, s2 = odlot(p, max(0, t - ro - 0.33 - 0.05 * i), 60 + i)
		end
		pokaz(self.klapy[i], p, V3(dl / 4 * ros, (r.Z + 0.1) / 4, 1) * s2)
	end
	-- osłony dookoła wieka: w locie podwiane, po uderzeniu opadają i trzepoczą
	for i, b in { { V3(0, 0, r.Z / 2 * kk.Z), 0, r.X + 0.5 }, { V3(0, 0, -r.Z / 2 * kk.Z), pi, r.X + 0.5 }, { V3(r.X / 2 * kk.X, 0, 0), PI2, r.Z + 0.4 }, { V3(-r.X / 2 * kk.X, 0, 0), -PI2, r.Z + 0.4 } } do
		local f = max(0, e)
		local kat = 24 + 84 * (1 - gladko(LAD, LAD + 0.12, t)) + 26 * exp(-7 * f) * abs(sin(17 * f + i)) * gladko(LAD + 0.08, LAD + 0.14, t) + 2.0 * sin(t * 5 + i * 1.7)
			+ 16 * exp(-8 * abs(t - 11.66)) + 60 * gladko(ro - 0.10, ro, t)
		local wy = 1.12
		local p = cf * CF(b[1] + Y * (gora + 0.02)) * KAT(0, b[2], 0) * KAT(rad(-kat), 0, 0) * CF(0, -wy / 2, 0.05)
		local s2 = 1
		if roz then
			p = CF(U.PUDLO.stoi + V3(b[1].X / kk.X, 0, b[1].Z / kk.Z)) * KAT(0, b[2], 0) * KAT(otw, 0, 0) * CF(0, r.Y, 0) * KAT(rad(-mix(84, 180, gladko(ro, ro + 0.2, t))), 0, 0) * CF(0, -wy / 2, 0.05)
			p, s2 = odlot(p, max(0, t - ro - 0.34 - 0.04 * i), 70 + i)
		end
		pokaz(self.oslony[i], p, V3(b[3] / 4, wy / 4 * ros, 1) * s2)
	end
	if t >= LAD then -- uszy na wieku
		for i, u in self.uszy do
			local z = if i == 1 then -1 else 1
			local strz = 26 * exp(-7 * e) * sin(20 * e) + 5 * sin(t * 4.1 + i * 2) + 14 * max(0, 1 - abs(t - (12.9 + 0.5 * i)) / 0.09)
			local p, s2 = cf * CF(3.0 * z, gora + 0.06, -0.9) * KAT(rad(-5), 0, rad(-6 * z - z * strz * 0.4)), 1
			if t > ro + 0.04 * i then p, s2 = odlot(p, t - ro - 0.04 * i, 80 + i) end
			pokaz(u, p, 1.08 * s2)
		end
	end
	-- taśma zamyka wieko: przez środek i na przednią osłonę
	for i = 5, 6 do
		local w = wyjscie(udzial(11.72 + 0.10 * (i - 5), 11.82 + 0.10 * (i - 5), t), 2) * (1 - udzial(ro - 0.05, ro, t))
		if w <= 0.02 then
			ukryj(self.tasmy[i])
		elseif i == 5 then
			pokaz(self.tasmy[i], cf * CF(0, gora + 0.13, -r.Z / 2) * KAT(-PI2, 0, 0) * KAT(0, 0, pi) * CF(0, -(r.Z + 0.1) * w / 2, 0), V3(0.95, (r.Z + 0.1) * w / 3, 1))
		else
			pokaz(self.tasmy[i], cf * CF(0, gora + 0.02, r.Z / 2 * kk.Z) * KAT(rad(-24 - 2.0 * sin(t * 5 + 1.7)), 0, 0) * CF(0, -0.54 * w, 0.13), V3(0.95, 1.08 * w / 3, 1))
		end
	end
	-- różowe nitki spod wieka i jedna na posadzce
	for i, x in self.nitki do
		local w = wyskok(11.40 + 0.05 * i, 11.66 + 0.05 * i, t) * (1 - gladko(14.30, 14.52, t))
		if i == 5 then
			pokaz(x, CF(U.PUDLO.stoi + V3(-r.X / 2 - 0.1, 0.02, r.Z / 2 + 0.3)) * KAT(0, rad(196 + 3 * sin(t * 2)), 0), w)
		else
			local f = max(0, t - 11.45)
			local wia = 7 * sin(t * 3.1 + i * 1.9) + 34 * exp(-4 * f) * sin(13 * f + i)
			pokaz(x, cf * CF(({ -3.75, -2.95, 3.55, 3.05 })[i], gora - 0.30, r.Z / 2 + 0.10) * KAT(rad(-0.6 * wia - 4), i * 1.7, 0) * KAT(0, 0, rad(wia)), V3(1, ({ 1.0, 0.62, 1.12, 0.7 })[i], 1) * w)
		end
	end
	-- rozłożenie: ściany padają na boki, podskakują i kolejno odlatują
	if roz then
		self.skladane = true -- arkusze trzeba potem schować
		rozloz(net, CF(U.PUDLO.stoi + V3(0, r.Y / 2, 0)), r, plask, 1, true)
		for j, i in { 4, 5, 2, 3, 1 } do
			local q = t - (ro + 0.30 + 0.055 * j)
			if q > 0 then
				local p, s2 = odlot(lokCF(net[i].m.CFrame), q, 90 + i, true)
				pokaz(net[i], p, net[i].s * s2)
			end
		end
		local f, s2 = lokCF(net[2].m.CFrame), if net[2].wid then net[2].s.X * 4 / r.X else 0
		pokaz(self.szpara, f * CF(0, S.OTWOR.y * s2, 0.03), V3(S.OTWOR.sz, S.OTWOR.wy, 0.12) * s2)
		pokaz(self.tasmy[1], f * CF(-2.9 * s2, -1.5 * s2, 0.09) * KAT(0, 0, rad(-7)), V3(0.62, 1.9 / 3, 1) * s2)
		pokaz(self.tasmy[2], f * CF(3.2 * s2, -0.25 * s2, 0.09) * KAT(0, 0, rad(86)), V3(0.60, 0.5, 1) * s2)
	end
end

---------------------------------------------------------------- (gol) rozpad: tytan pocięty na pudła, każde ma swoje miejsce na dachu
function M:_rozpad(pudlo)
	local s = szkielet(Czas.KR - 1e-3)
	local tu = s.tul
	self.ucho0 = { uchoTytana(Czas.KR - 1e-3, 1, s.gl, 0), uchoTytana(Czas.KR - 1e-3, 2, s.gl, 0) }
	local function siatka(cf, r, nx, ny, nz, zm)
		for a = 0, nx - 1 do
			for b = 0, ny - 1 do
				for c = 0, nz - 1 do
					pudlo(cf * CF(((a + 0.5) / nx - 0.5) * r.X, ((b + 0.5) / ny - 0.5) * r.Y, ((c + 0.5) / nz - 0.5) * r.Z), V3(r.X / nx, r.Y / ny, r.Z / nz), zm)
				end
			end
		end
	end
	siatka(tu, U.TYTAN.tulow, 2, 2, 2, 0.56)
	siatka(s.gl, U.TYTAN.glowa, 2, 2, 2, 0.58)
	siatka(CF(1.2, 1.6, -5.4), BRYLY.biodra.r, 2, 1, 1, 0.54)
	for i = 1, 2 do
		local a = s[i]
		pudlo(CF(a.bark) * tu.Rotation, BRYLY.bark1.r, 0.66)
		pudlo(wzdluz(a.bark, a.lok, a.bok), BRYLY.ramie1.r, 0.72)
		pudlo(CF(a.lok), V3(2.3, 2.3, 2.3), 0.75)
		pudlo(przedramie(a), BRYLY.przed1.r, 0.70)
		pudlo(a.dlon, BRYLY.dlon1.r, 0.8)
	end
	for i = 1, 14 do -- drobne pudełka ze środka
		local a, b, c = los(i, 51), los(i, 52), los(i, 53)
		local w = mix(0.8, 1.5, los(i, 54))
		pudlo(tu * CF((a - 0.5) * 6, (b - 0.3) * 8, (c - 0.5) * 3), V3(w, w * mix(0.7, 1.1, a), w * mix(0.8, 1.2, b)), 1)
	end
	local ile = #self.pudla
	for i, p in self.pudla do
		local a, b, c, d = los(i, 61), los(i, 62), los(i, 63), los(i, 64)
		p.cel = V3(mix(-13, 13, (i * 0.618 + 0.3 * a) % 1), 0, mix(-8.5, 7, b))
		p.h = p.r * p.zm / 2
		p.vy = mix(5, 14, c) * (if p.cf.Position.Y > 9 then 0.8 else 1)
		local l = (p.vy + sqrt(p.vy ^ 2 + 2 * 25 * max(0, p.cf.Position.Y - p.h.Y))) / 25
		p.stan = l + 2 * (25 * l - p.vy) * 0.40 / 25 * (1 + 0.40 + 0.16) -- po tylu sekundach leży
		p.obr = pi * (if i % 3 == 0 then 3 elseif i % 3 == 1 then -2 else 2)
		p.yaw = mix(-0.7, 0.7, d)
		p.idzie = max(12.95 + 1.75 * ((i * 0.381) % 1), Czas.KR + p.stan + 0.05) -- kiedy składa się na płask i odlatuje
		p.pr = max(p.h.X, p.h.Z) * 1.08
	end
	-- pudła rozsuwają się, żeby leżały obok siebie, a wolne zostają: bramkarz i widok na niego, słupki z siatką i droga piłki do strzelca
	for _ = 1, 60 do
		for i, p in self.pudla do
			for j = i + 1, ile do
				local q = self.pudla[j]
				local d = q.cel - p.cel
				local m, chce = d.Magnitude, p.pr + q.pr
				if m < chce then
					local w = (if m > 1e-3 then d / m else Vector3.xAxis) * ((chce - m) / 2)
					p.cel, q.cel = p.cel - w, q.cel + w
				end
			end
			local x, y = p.cel.X, p.cel.Z
			local os = 3.0 + 0.45 * (y - 1.5) -- prosta od siedzącego bramkarza do kamery
			local wol = 2.5 + p.pr
			if y > -0.4 and abs(x - os) < wol then x = if x < os then os - wol else os + wol end
			local pil = 0.3 - 0.39 * (y + 1) -- piłka wraca z siatki do strzelca
			if y > -2 and y < 8 and abs(x - pil) < 1.1 + p.pr then x = if x < pil then pil - 1.1 - p.pr else pil + 1.1 + p.pr end
			if abs(x) < 6.4 + p.pr and y > -3.8 - p.pr and y < 0.5 + p.pr then y = if y < -1.7 then -3.8 - p.pr else 0.5 + p.pr end
			p.cel = V3(math.clamp(x, -15, 15), 0, math.clamp(y, -10, 8))
		end
	end
end
function M:_rozpadKlatka(t)
	local q = t - PCHA
	for i, p in self.pudla do
		if q < 0 or t > p.idzie + 1.1 then
			ukryj(p.x)
			continue
		end
		local th = p.obr * (1 - (1 - min(1, q / p.stan)) ^ 1.5)
		local h, p0 = p.h, p.cf.Position
		local e = t - p.idzie
		if e > 0 then -- na końcu pudło składa się na płask i wiatr zabiera arkusz
			local pl = gladko(0, 0.24, e)
			local cf, s2 = CF(p.cel.X, mix(h.Y, 0.08, pl), p.cel.Z) * KAT(0, p.yaw, 0) * KAT(p.obr, 0, 0), 1
			if e > 0.24 then cf, s2 = odlot(cf, e - 0.24, i) end
			pokaz(p.x, cf, V3(h.X * (1 + 0.16 * pl), max(0.05, h.Y * (1 - 0.95 * pl)), h.Z * (1 + 0.16 * pl)) * s2)
		else
			local pod = h.Y * abs(cos(th)) + h.Z * abs(sin(th)) -- jak wysoko stoi środek obracającego się pudła
			local u = (1 - exp(-2.0 * min(q, p.stan))) / (1 - exp(-2.0 * p.stan))
			local rot = p.cf.Rotation:Lerp(KAT(0, p.yaw, 0), gladko(0, 0.5, q)) * KAT(th, 0, 0)
			pokaz(p.x, CF(mix(p0.X, p.cel.X, u), skoki(p0.Y, p.vy, 25, pod, q, 0.40), mix(p0.Z, p.cel.Z, u)) * rot, p.r * (mix(1, p.zm, gladko(0, 0.22, q)) / 2))
		end
	end
	if q >= 0 then -- uszy lecą osobno i spadają jak liście
		for i, u in self.uszy do
			local p0, z = self.ucho0[i], if i == 1 then -1 else 1
			pokaz(u, CF(p0.Position.X + z * 6.5 * (1 - exp(-1.4 * q)), skoki(p0.Position.Y, 9, 22, 0.6, q, 0.25), p0.Position.Z - 2 * q / (1 + q)) * p0.Rotation * KAT(4 * q * z, 2.2 * q, 3 * q), 1.08 * (1 - gladko(1.5, 2.0, q)))
		end
	end
	-- włóczka na bramkarzu: pętle spadają z rozpadu, zaciskają się na tułowiu, przy otrząsaniu rozchodzą się i zjeżdżają do strzelca
	local br = self.sc.bramkarz
	local tul = lokCF(br.R.UpperTorso)
	for i, x in self.petle do
		local a, b = PCHA + 0.30 + 0.07 * i, PCHA + 0.92 + 0.08 * i
		if t < a or t > 15.0 then
			ukryj(x)
			continue
		end
		local w = gladko(a, b, t)
		local zr = Czas.OTRZ + 0.05 * i
		local puszcza = gladko(zr + 0.16, zr + 0.62, t)
		local ucieka = gladko(zr + 0.62, 14.95, t)
		local na = tul * CF(0, ({ 0.10, 0.42, 0.74, -0.18 })[i], 0) * KAT(rad(({ 14, -12, 9, -7 })[i]), i * 1.3, rad(({ -13, 11, 8, 15 })[i]))
		local skad = CF(1 + 2 * (i % 2), 8.5 + 0.8 * i, -1) * KAT(0.5 * i, 2 * i, 0.4)
		local ziemia = CF(na.Position.X, 0.14 + 0.05 * i, na.Position.Z + 0.2 * i) * KAT(0, pi + i * 1.3, 0)
		local cf = CF(skad.Position:Lerp(na.Position, w) + Y * (3 * w * (1 - w))) * skad.Rotation:Lerp(na.Rotation, w)
		cf = CF(cf.Position:Lerp(ziemia.Position, puszcza ^ 1.4) + V3(-9, 0, 14) * ucieka ^ 1.8) * cf.Rotation:Lerp(ziemia.Rotation, puszcza)
		local sc = mix(1.35, 1, w) * (1 + 0.10 * exp(-10 * max(0, t - b)) * sin(26 * max(0, t - b))) * (1 + 0.55 * puszcza) * (1 - gladko(0.45, 1, ucieka))
		pokaz(x, cf, V3(1.66, 1.5, 1.72) * sc * gladko(a, a + 0.12, t))
	end
	for i, x in self.konce do
		local w = gladko(11.86 + 0.1 * i, 12.3 + 0.1 * i, t) * (1 - gladko(13.95, 14.4, t))
		pokaz(x, CF(tul.Position.X + (if i == 1 then -1.1 else 1.0), 0.02, tul.Position.Z + 0.9) * KAT(0, rad(if i == 1 then 200 + 4 * sin(t * 2.3) else -24 + 4 * sin(t * 1.9)), 0), w)
	end
	self:_naGlowie(t)
end
-- ostatnie pudło: wyrzucone przy rozpadzie wysoko w górę, spada bramkarzowi na głowę, potem je zrzuca
local OBROT = KAT(0, pi, 0) -- kości kota patrzą w −Z, siatki pudeł w +Z
local function naGlowe(R, t) -- pudło siedzące na głowie: ugięcie po uderzeniu, zerkanie spod brzegu, kołysanie
	local e = max(0, t - Czas.PUDLO)
	local uch = gladko(13.14, 13.30, t) * (1 - gladko(13.52, 13.66, t))
	return lokCF(R.Head) * OBROT * CF(0, 1.30 - 0.10 * exp(-9 * e) * cos(25 * e), -1.5) * KAT(rad(-25 * uch - 3 * sin(e * 9) * exp(-3 * e)), 0, rad(5 * sin(e * 11) * exp(-2.4 * e))) * CF(0, 1.0, 1.5)
end
function M:_naGlowie(t)
	local x, br = self.czapka, self.sc.bramkarz
	local T, q = Czas.PUDLO, t - PCHA
	if q < 0.04 or t > 15.75 then return ukryj(x) end
	if not self.cel then self.cel, self.zrz = naGlowe(br:_poza(T), T), naGlowe(br:_poza(ZRZUT), ZRZUT) end
	if t < T then
		local p0, p1 = V3(1.5, 11, -3), self.cel.Position
		local cz, g = T - PCHA, 17
		local vy = (p1.Y - p0.Y + g / 2 * cz * cz) / cz
		local u = q / cz
		local obr = (1 - u) ^ 1.3
		pokaz(x, CF(mix(p0.X, p1.X, u), p0.Y + vy * q - g / 2 * q * q, mix(p0.Z, p1.Z, u)) * self.cel.Rotation * KAT(TAU * 2 * obr, 1.5 * obr, TAU * obr), gladko(0.03, 0.16, q))
	elseif t < ZRZUT then
		local sq = 0.12 * exp(-10 * (t - T)) * cos(26 * (t - T))
		pokaz(x, naGlowe(br.R, t), V3(1 + 0.4 * sq, 1 - sq, 1 + 0.4 * sq))
	else
		local e = t - ZRZUT
		local p0, r = self.zrz.Position, S.CZAPKA / 2
		local th = TAU * min(1, e / 0.95) ^ 0.8
		local od = 14.95 -- wtedy odlatuje złożone na płask
		local h = 1 - exp(-2.6 * e)
		local pl, s2 = gladko(od - 0.22, od, t), 1
		local rot = self.zrz.Rotation:Lerp(KAT(0, 0.5, 0), gladko(0, 0.7, e)) * KAT(0, 0, -th)
		local y = skoki(p0.Y, 6.5, 25, mix(r.Y + 0.25, r.Y * abs(cos(th)) + r.X * abs(sin(th)), gladko(0, 0.2, e)), e, 0.36)
		local cf = CF(p0.X + 4.6 * h, mix(y, 0.12, pl), p0.Z + 1.2 * h) * rot
		if t > od then cf, s2 = odlot(cf, t - od, 7) end
		pokaz(x, cf, V3(1 + 0.15 * pl, 1 - 0.94 * pl, 1 + 0.15 * pl) * s2)
	end
end

---------------------------------------------------------------- drobiny: skrawki tektury i wstążki taśmy
-- chwila, skąd, rozrzut, w górę, ile skrawków
local WYBUCHY = { { Czas.KON, PKL, 7, 4, 28 } }
if GOL then
	dodaj(WYBUCHY, { { Czas.KR, V3(0.6, 8.5, 0.5), 11, 7, 28 }, { Czas.PUDLO, V3(3.6, 4.6, 1.6), 4, 3, 9 } })
else
	dodaj(WYBUCHY, { { Czas.SM, PKL, 5, 3, 10 }, { LAD, V3(0.6, 0.3, 3.4), 12, 2.0, 28 }, { Czas.ROZKLAD, V3(0.6, 3.5, 2.8), 9, 5, 22 } })
end
function M:_drobiny(t)
	local w = nil
	for _, d in WYBUCHY do if t >= d[1] and t < d[1] + 1.7 then w = d end end
	for i, x in self.skrawki do
		local zy = mix(0.9, 1.6, los(i, 74))
		if not w or i > w[5] or t - w[1] >= zy then
			ukryj(x)
			continue
		end
		local q = t - w[1]
		local a, b, c = los(i, 71 + w[4]), los(i, 72 + w[4]), los(i, 73)
		local h = (1 - exp(-3.0 * q)) / 3.0
		local zas = w[3] * 1.9 * h
		local y = max(0.12, w[2].Y + w[4] * mix(0.3, 2.4, c) * h * 1.6 - 2.6 * q * q + 0.25 * sin(q * 9 + i) * q)
		pokaz(x, CF(w[2].X + cos(a * TAU) * mix(0.5, 1, b) * zas, y, w[2].Z + sin(a * TAU) * mix(0.3, 0.8, b) * zas) * KAT(q * mix(3, 9, a) + i, q * mix(-6, 6, b), q * mix(2, 7, c)), mix(0.55, 1.15, c) * min(1, q * 14) * (1 - gladko(zy - 0.4, zy, q)))
	end
	-- skrawki krążące wokół tytana, zanim stanie i gdy stoi
	for i, x in self.krazace do
		local a, b, c = los(i, 81), los(i, 82), los(i, 83)
		local zyje = gladko(2.75 + 0.1 * i, 3.2 + 0.1 * i, t) * (1 - gladko(PCHA - 0.10, PCHA + 0.02, t))
		if zyje <= 0.01 then
			ukryj(x)
			continue
		end
		local f = TAU * (a + i / 10) + t * mix(0.35, 0.8, b) * (if i % 2 == 0 then 1 else -1)
		local pr = mix(7.0, 10.0, c)
		pokaz(x, CF(1.2 + cos(f) * pr, mix(3.5, 14.5, (i * 0.618) % 1) + 0.7 * sin(t * 1.3 + i), -3.5 + sin(f) * pr * 0.55) * KAT(t * mix(1, 2.4, a), i + t * 0.8, t * mix(0.6, 1.8, b)), mix(0.7, 1.2, a) * zyje)
	end
	-- wstążki: najpierw kilka owija się wokół rosnącego tytana, po rozstrzygnięciu sypią się jak konfetti
	local T, P0 = if GOL then Czas.KR else HOP, if GOL then V3(0.8, 9, -1) else V3(0.8, 5.8, 3.2)
	for i, x in self.wstazki do
		local a, b, c, d = los(i, 91), los(i, 92), los(i, 93), los(i, 94)
		if t < 5 then
			local q = (t - 3.05 - 0.13 * i) / 0.75
			if i > 7 or q <= 0 or q >= 1 then
				ukryj(x)
				continue
			end
			local f = TAU * (a + 1.3 * q)
			local pr = mix(8.5, 4.6, gladko(0, 1, q))
			pokaz(x, CF(1.2 + cos(f) * pr, mix(2.5, 11.5, i / 7) + 1.6 * q, -5 + sin(f) * pr * 0.75) * KAT(0, PI2 - f, 0.4 * sin(f * 2)), gladko(0, 0.25, q) * (1 - gladko(0.75, 1, q)) * 1.1)
			continue
		end
		local q = t - T - 0.25 * d * d - (if GOL then 0 else 0.10 * (i % 3))
		if (GOL and i > 12) or q <= 0 or t > 14.5 then
			ukryj(x)
			continue
		end
		local h = 1 - exp(-3.2 * q)
		local y = P0.Y + mix(3.0, 7.6, b) * h - mix(1.9, 2.9, c) * q
		local p = V3(P0.X + (if i % 2 == 0 then 1 else -1) * mix(3.2, 8.2, d) * h + 0.7 * sin(q * 2.1 + i) * h, y, P0.Z + sin(a * TAU) * mix(1.5, 4.5, c) * h + 0.5 * cos(q * 1.7 + i) * h)
		pokaz(x, CF(p) * KAT(q * mix(1.2, 2.8, a) + i, q * mix(-2, 2, b) + 2 * i, 0.8 * sin(q * 2.6 + i)), mix(0.62, 1.0, a) * min(1, q * 7) * gladko(0.05, 1.3, y) * (1 - gladko(14.1, 14.45, t)))
	end
end
-- obłoczek kurzu przy ciężkich uderzeniach o dach
local KURZ = { { BRYLY.biodra.T, V3(1.2, 0.3, -4.6), 4.6 } }
dodaj(KURZ, if GOL then { { Czas.KR + 0.95, V3(-1, 0.3, 0), 8 } } else { { LAD, V3(0.6, 0.3, 3.0), 6.4 } })
function M:_kurz(t, r)
	local w = nil
	for _, d in KURZ do if t >= d[1] and t < d[1] + 0.9 then w = d end end
	for i, b in self.kurz do
		if not w then
			b:schowaj()
			continue
		end
		local q = (t - w[1]) / 0.9
		local f = i / #self.kurz * TAU + 0.4
		local h = wyjscie(q, 3)
		local pr = w[3] * mix(0.55, 1.15, h)
		r.przod(b, BRAMA * (w[2] + V3(cos(f) * pr, 0.5 + 0.9 * h, sin(f) * 0.55 * pr)), mix(0.9, 2.3, h), 0.30 * (1 - q) ^ 1.6 * min(1, q * 12), 0.3)
	end
end

---------------------------------------------------------------- jedna chwila
function M:ustaw(t, r)
	if self.naPlanszy then
		self.naPlanszy = false
		for _, x in self.pl do ukryj(x) end
	end
	self:_tytan(t, r)
	if GOL then self:_rozpadKlatka(t) else self:_wielkiePudlo(t) end
	self:_drobiny(t)
	self:_kurz(t, r)
end
function M:schowaj()
	for _, x in self.pole do ukryj(x) end
	for _, w in { self.blaski, self.kurz } do for _, b in w do b:schowaj() end end
end
-- wielka łapa z pudeł na planszy bramkarza
function M:plansza(t, uk, kcf)
	local cf, sk, jest = U.lapaNaPlanszy(1, t, uk, kcf, Czas)
	self.naPlanszy = true
	if not jest then
		for _, x in self.pl do ukryj(x) end
		return
	end
	sk *= 0.68
	cf = lokCF(cf * CF(0, -0.42 * sk, 0)) -- niżej niż łapa z włóczki, żeby palce mieściły się w kadrze
	local e = max(0, t - Czas.WALKA)
	local zg = 0.16 + 0.54 * gladko(Czas.WALKA - 0.05, Czas.WALKA + 0.08, t) + 0.10 * uk.zryw + 0.05 * sin(t * 6.3) + 0.12 * exp(-6 * e) * sin(24 * e)
	local l = self.lapa
	pokaz(l.dlon, cf, sk)
	rysujDlon(l.palce, cf, sk, zg, 1)
	local p = cf * CF(0, -1.08 * sk, 0) * KAT(rad(-7 + 2 * sin(t * 5)), 0, 0)
	pokaz(l.rekaw, p * CF(0, -0.35 * sk, 0), V3(1.25, 0.9, 0.95) * sk)
	pokaz(l.przed, p * CF(0, -1.62 * sk, 0), V3(0.92, 1.0, 0.72) * sk)
	pokaz(l.tasma, p * CF(-0.30 * sk, -1.5 * sk, 0.75 * sk) * KAT(0, 0, PI2), V3(0.42, 0.52, 1) * sk)
end
function M:sila(t)
	local function imp(T, h, k) return if t < T then 0 else h * exp(-k * (t - T)) end
	return max(imp(Czas.OCZY, 0.55, 4), imp(Czas.KON, 0.6, 4), if GOL then imp(Czas.KR, 0.8, 3.5) else imp(LAD, 0.5, 4))
end
return M
