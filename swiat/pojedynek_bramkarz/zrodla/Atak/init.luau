--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): POJEDYNEK „Inkborn Dragon” kontra „Lucky Fortress” według arkusza (../../arkusz.jpg).
-- Strzelec zaczyna, chwilę później rusza umiejętność bramkarza: klaśnięcie, monety, posąg kota szczęścia i łapa-ściana. Smok uderza w łapę,
-- na ekran wjeżdżają dwie skośne plansze, przepychają się siłą ataku i obrony (Starcie.luau), a potem widać wynik na boisku.
-- Wynik zależy od nazwy modułu (Czas.luau): „…Obrona” albo „…Gol”. Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera.
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local S = require(script.Siatki)
local Czas = require(script.Czas)
local Kot = require(script.Kot)
local Bramkarz = require(script.Bramkarz)
local Bramka = require(script.Bramka)
local Starcie = require(script.Starcie)
local Sceneria = require(script.Sceneria)
local Cielsko = require(script.Cielsko)
local Zloto = require(script.Zloto)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Smuga = L.Smuga

local Atak = {}
Atak.__index = Atak
local GOL = Czas.GOL
Atak.DLUGOSC = Czas.D
Atak.NAZWA, Atak.KOLEJNOSC = if GOL then "Pojedynek: GOL" else "Pojedynek: OBRONA", if GOL then 11 else 10 -- przycisk w odtwarzaczu
Atak.KAMERA = { Vector3.new(1.0, 5.6, 24.5), Vector3.new(1.4, 5.3, 0), 43 }

local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.abs, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local TAU, D = 2 * pi, Atak.DLUGOSC
local X, Y, Z, ZERO = Vector3.xAxis, Vector3.yAxis, Vector3.zAxis, Vector3.zero
local U1, KL, KON, PEK = Czas.U1, Czas.KL, Czas.KON, Czas.PEK
local PCHA = if GOL then Czas.KR else Czas.SM -- do tej chwili smok i łapa się siłują
local TE = if GOL then Czas.U2 else Czas.SM -- koniec smoka: siatka albo zgnieciony w łapie
local PIEC, ZNIKA, STRZ = Czas.PIEC or 1e3, Czas.ZNIKA or 1e3, Czas.STRZ or 1e3
local RP = 0.90 -- promień piłki
local HS = 4.3 -- wielkość głowy smoka
local LB = 27 -- długość ciała
local B0 = V3(-5.2, RP + 0.12, 3.2)
local BRAMA = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Y)
local HIT = V3(0.3, 3.9, Bramka.tyl(3.9))
local T = BRAMA * (HIT + V3(0, 0, RP))
local F = V3(T.X - B0.X, 0, T.Z - B0.Z).Unit -- kierunek strzału
local R = V3(-F.Z, 0, F.X)
local O = V3(B0.X, 0, B0.Z) - R * (0.3 * Kot.SKALA) -- prawa łapa trafia w środek piłki
local LAPA, LS = BRAMA * CF(-0.8, 0, 4.6), 4.2 -- łapa-ściana: podstawa i skala
local PK = LAPA * V3(0, 3.5, 2.36) -- tu smok wbija piłkę w łapę
local IMP = if GOL then BRAMA * V3(HIT.X, HIT.Y + 0.2, 0.2) else PK + BRAMA.ZVector * 0.4
local ODC = BRAMA * V3(-3.4, 9.7, 3.4) -- pieczęć nad bramką, od strony boiska
local POSAG, PS = CF(23.0, -8.5, -34) * CFrame.Angles(0, rad(-17), 0), 8.8
local STOI = BRAMA * V3(2.0, 0, 1.3) -- bramkarz
local KAM = CFrame.lookAt(Atak.KAMERA[1], Atak.KAMERA[2])
local TG = math.tan(rad(Atak.KAMERA[3] / 2))

---------------------------------------------------------------- tor smoka: łuk, pętla, uderzenie w łapę (PK) i dalej do siatki; mierzony długością
local TOR, NOR, KROK, DT, DK = {}, {}, 0.25, 0, 0
do
	local W = { B0 - F * 3, B0, V3(-0.9, 2.3, 1.2), V3(2.6, 4.6, -1.2), V3(4.6, 8.2, -2.4), V3(2.2, 11.6, -2.2), V3(-2.8, 11.6, -1.3), V3(-5.6, 9.0, -0.6), V3(-3.4, 6.4, -0.4), V3(2.0, 4.9, -0.9), PK, T, T + (T - PK) }
	local surowe, dl = {}, { 0 }
	for i = 2, #W - 2 do
		local a, b, c, d = W[i - 1], W[i], W[i + 1], W[i + 2]
		for q = 0, 59 do
			local x = q / 60
			table.insert(surowe, 0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ^ 3))
		end
	end
	table.insert(surowe, T)
	for i = 2, #surowe do dl[i] = dl[i - 1] + (surowe[i] - surowe[i - 1]).Magnitude end
	DT, DK = dl[#dl], dl[9 * 60 + 1]
	local i = 1
	for q = 0, DT // KROK do
		local s = q * KROK
		while dl[i + 1] < s do i += 1 end
		TOR[q] = surowe[i]:Lerp(surowe[i + 1], (s - dl[i]) / (dl[i + 1] - dl[i]))
	end
	TOR[#TOR + 1] = T
	for q = 0, #TOR do
		local st = TOR[min(#TOR, q + 2)] - TOR[max(0, q - 2)]
		NOR[q] = (KAM.Position - TOR[q]):Cross(st).Unit -- grzbiet smoka: po lewej stronie lotu, patrząc z kamery
	end
end
local DE = if GOL then DT else DK -- gdzie kończy się droga smoka
local function zTablicy(tab, s)
	local x = math.clamp(s / KROK, 0, #TOR)
	local i = min(#TOR - 1, x // 1)
	return tab[i]:Lerp(tab[i + 1], x - i)
end
local function tor(s) return zTablicy(TOR, s) end
local function kierunek(s) return (tor(min(DT, s + 0.4)) - tor(max(0, s - 0.4))).Unit end
local function lot(t) -- droga piłki: mocny start, wolniejsza pętla, uderzenie w łapę; po jej pęknięciu dalej do bramki
	local x = udzial(U1, KON, t)
	local s = DK * mix(x, 0.5 + 0.5 * (2 * x - 1) ^ 3, 0.34)
	if GOL and t > PCHA then s += (DT - DK) * udzial(PCHA, TE, t) ^ 1.25 end
	return s
end
local rece = {} -- gdzie bramkarz trzyma piłkę: chwyt i wyrzut (liczone raz, przy budowie)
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
local UGI = { { TE, 0 }, { TE + 0.10, 1.45 }, { TE + 0.28, 1.95 }, { TE + 0.62, 0.10 }, { TE + 0.90, 0.24 }, { TE + 1.30, 0 } }
local function pilka(t, kto)
	if t <= U1 then
		return V3(B0.X, mix(RP, B0.Y, gladko(1.1, 2.5, t)), B0.Z)
	elseif t <= KON then
		return tor(lot(t))
	elseif t <= PCHA then
		return PK + X * (0.05 * sin(t * 61)) + Y * (0.05 * sin(t * 53 + 1)) + kierunek(DK) * (0.10 * sin(t * 23))
	elseif GOL then
		if t <= TE then return tor(lot(t)) end
		if t < 14.9 then -- siatka łapie piłkę, potem opad i niskie odbicia; na końcu piłka tonie w kałuży tuszu
			local q = t - TE
			local w = klucze(UGI, min(t, TE + 0.28), 2)
			local z = HIT.Z + RP - w + 1.8 * wyjscie(udzial(0.28, 1.5, q), 2)
			return BRAMA * V3(HIT.X + 0.7 * wyjscie(udzial(0.3, 2.2, q), 2), skoki(HIT.Y, 0, 17, RP, max(0, q - 0.26), 0.42) - 2.1 * gladko(14.07, 14.67, t), z)
		end
		return V3(B0.X, mix(-1.2, RP, sprezyscie(udzial(15.0, 15.6, t))), B0.Z)
	end
	local LAP, RZUT, WR = Czas.LAP, Czas.RZUT, Czas.WRACA
	if t < LAP then -- wyskakuje z tuszu i szybuje ku bramce
		local x = udzial(PCHA, LAP, t)
		return PK:Lerp(rece[1] or PK, x) + Y * (4 * 2.3 * x * (1 - x))
	elseif t <= RZUT then
		return kto:pilka(t)
	end
	local C = V3(B0.X, RP, B0.Z)
	if t < WR then
		local x = udzial(RZUT, WR, t)
		return (rece[2] or C):Lerp(C, x) + Y * (4 * 2.6 * x * (1 - x))
	end
	return C + Y * (skoki(0, 4.2, 26, 0, t - WR, 0.40))
end
local OBR = if GOL
	then { { 0, 0 }, { 1.0, 0 }, { 2.6, 0.8 }, { U1, 1.1 }, { U1 + 0.25, 6 }, { KON, 30 }, { PCHA, 62 }, { TE, 70 }, { TE + 0.25, 72 }, { TE + 1.4, 70 }, { TE + 2.4, 22 * pi }, { D, 22 * pi } }
	else { { 0, 0 }, { 1.0, 0 }, { 2.6, 0.8 }, { U1, 1.1 }, { U1 + 0.25, 6 }, { KON, 30 }, { PCHA, 62 }, { Czas.LAP, 67 }, { Czas.RZUT, 67 }, { Czas.WRACA, 74.5 }, { 15.7, 24 * pi }, { D, 24 * pi } }

---------------------------------------------------------------- smok
local function ozywa(t) return gladko(U1 + 0.30, U1 + 0.85, t) end -- pociągnięcie pędzla zmienia się w smoka
local function kark(t) -- droga karku po torze; za piłką zostaje miejsce na głowę
	local za = mix(0.8, 1.02 * HS + 2.1, ozywa(t))
	if t <= TE then return lot(t) - za end
	return DE - za + (if GOL then 40 else 75) * (t - TE)
end
local PEDZEL = { { 0, 0.42 }, { 0.10, 1.15 }, { 0.38, 1.95 }, { 0.72, 1.55 }, { 1, 0.75 } }
local SMOK = { { 0, 1.10 }, { 0.10, 1.26 }, { 0.32, 1.86 }, { 0.62, 1.40 }, { 0.88, 0.52 }, { 1, 0.06 } }
local function glowaCF(t)
	local s = kark(min(t, TE)) + 0.45 * HS + 26 * max(0, t - TE)
	local p = tor(min(s, DE - 0.6))
	local n = zTablicy(NOR, min(s, DE))
	local napor = if t > KON and t <= PCHA then 1 else 0
	p += n * ((0.30 * sin(-t * 9 + 0.4) * ozywa(t) * (1 - 0.7 * napor)) * (1 - gladko(TE - 0.35, TE, t))) + kierunek(DK) * (napor * 0.16 * sin(t * 23))
	local cel = if t < TE then (if t <= PCHA then pilka(t) else tor(lot(t))) else tor(DE) + kierunek(DE) * 3
	return CFrame.lookAt(p, cel, n) * CFrame.Angles(rad(3 * sin(t * 6)), rad(-9), rad(4 * sin(t * 5 + 1)))
end

---------------------------------------------------------------- krople: numer i chwila → położenie, wielkość
local DLON = {}
local KRAG = 23 -- tyle świata wokół bramki broni się przed papierem
local G = 15
local function kropla(i, t)
	local a, b, c, e = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
	local function rzut(p0, v, d, zycie, w)
		if d <= 0 or d >= zycie then return nil end
		local p = p0 + v * ((1 - exp(-1.1 * d)) / 1.1) - V3(0, G / 2 * d * d, 0)
		if p.Y < 0.05 then return nil end
		return p, w * min(1, d * 16) * (1 - gladko(0.62 * zycie, zycie, d))
	end
	if i <= 8 then -- pierwsza kropla rozpryskuje się na piłce
		local f = (i + a) / 8 * TAU
		return rzut(B0 + V3(0, 0.9, 0), V3(cos(f) * (2 + 2 * b), 2.6 + 2.4 * c, sin(f) * (2 + 2 * b)), t - 1.0, 0.9, 0.16 + 0.12 * e)
	elseif i <= 36 then -- kopnięcie: wachlarz za pociągnięciem pędzla
		local n = (F * (0.55 + 0.7 * a) + Y * (0.35 + 1.0 * b) + R * (c - 0.45) * 0.9).Unit
		return rzut(B0 + n * 0.8, n * (9 + 14 * e), t - U1 - 0.05 * c, 0.75 + 0.55 * b, 0.26 + 0.46 * e * e)
	elseif i <= 62 then -- odrywają się od ciała w locie
		local t0 = U1 + 0.14 + (KON - U1 - 0.22) * (i - 36.5) / 26
		local s = max(0, lot(t0) - 0.6 - 2.5 * a)
		local z = if i % 2 == 0 then 1 else -1
		return rzut(tor(s) + zTablicy(NOR, s) * (z * 1.3), kierunek(s) * (5 + 7 * b) + zTablicy(NOR, s) * (z * (3 + 5 * c)) + Z * (4 * (e - 0.3)), t - t0, 0.7 + 0.5 * e, 0.22 + 0.42 * los(i, 105) ^ 2)
	elseif i <= 100 then -- uderzenie w łapę, a potem wielki rozbryzg na końcu drogi smoka
		local f = c * TAU
		local n = (BRAMA.ZVector * (0.45 + 0.7 * a) + X * (cos(f) * 0.95) + Y * (sin(f) * 0.8 + 0.40)).Unit
		if t < PCHA - 1 then return rzut(PK + n * 0.8, n * (6 + 10 * e), t - KON - 0.06 * b, 0.6 + 0.4 * a, 0.18 + 0.36 * los(i, 105) ^ 2) end
		return rzut(IMP + n * 1.5, n * (8 + 15 * e), t - TE - 0.10 * b, 0.95 + 0.6 * a, 0.28 + 0.62 * los(i, 105) ^ 2)
	elseif i <= 110 then -- strzepnięte z łapy
		if not GOL then return nil end
		local q = (i - 101) / 9
		return rzut(DLON[1 + q * 9 // 1] or B0, V3(-3.2 - 3.4 * q + a, 4.4 - 5.0 * q + 1.4 * b, 3.0 * (c - 0.2)), t - STRZ - 0.10 * q, 0.95, 0.15 + 0.17 * e)
	end
	local f = (i - 110 + a) / 14 * TAU
	if GOL then -- czerwone spod pieczęci
		return rzut(ODC + V3(cos(f) * 3.6, sin(f) * 3.4, 0.2), V3(cos(f) * (3 + 4 * b), sin(f) * (3 + 4 * b) + 2, 2 * e), t - PIEC, 0.9 + 0.3 * c, 0.16 + 0.24 * e)
	end
	-- złote spod rękawic w chwili złapania piłki
	return rzut((rece[1] or PK) + V3(cos(f) * 0.9, sin(f) * 0.9, 0.3), V3(cos(f) * (4 + 6 * b), sin(f) * (4 + 6 * b) + 2, 3 * e), t - Czas.LAP, 0.6 + 0.4 * c, 0.20 + 0.22 * e)
end
local NK = 124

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

---------------------------------------------------------------- budowa
local PROFIL = { bok = { -1, -0.62, 0, 0.62, 1 }, kr = { 0, 0.90, 1, 0.90, 0 }, mieszaj = 0.30 }
function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicPojedynek"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, dom
	local function siatka(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		return { m = m, b = m.Size }
	end
	local tlo = Instance.new("Folder")
	tlo.Name, tlo.Parent = "Sceneria", dom
	s.swiat = Sceneria.nowa(tlo, B0, T)
	s.kot = Kot.nowy(dom, Kot.SKALA)
	s.kot:ustaw_miejsce(O, F, R)
	s.bramkarz = Bramkarz.nowy(dom, Kot.SKALA)
	s.bramkarz:ustaw_miejsce(BRAMA)
	if GOL and #DLON == 0 then -- skąd lecą krople przy strzepnięciu
		for q = 0, 9 do
			s.kot:ustaw(STRZ + 0.010 * q)
			DLON[q + 1] = s.kot.dlon
		end
	elseif not GOL then
		rece[1], rece[2] = s.bramkarz:pilka(Czas.LAP), s.bramkarz:pilka(Czas.RZUT)
	end
	s.bramka = Bramka.nowa(dom, BRAMA)
	s.pilka, s.pilkaT, s.szwy = siatka(S.pilka(1), "Pilka"), siatka(S.pilka(2), "PilkaTusz"), siatka(S.pilka(3), "PilkaSzwy")

	s.cialo = Cielsko.nowe(dom)
	s.glowa = {}
	for nazwa, m in S.smok() do s.glowa[nazwa] = siatka(m, "Smok_" .. nazwa) end
	-- złote modele bramkarza
	s.posag = {}
	for nazwa, m in Zloto.posag() do s.posag[nazwa] = siatka(m, "Posag_" .. nazwa) end
	s.lapa = siatka(Zloto.lapa(), "Lapa")
	local mon = Zloto.moneta()
	s.monety = {}
	for i = 1, NM do s.monety[i] = siatka(mon:Clone(), "Moneta" .. i) end
	mon:Destroy()
	s.odlamki = {}
	if GOL then
		local wz = { Zloto.odlamek(1), Zloto.odlamek(2), Zloto.odlamek(3) }
		for i = 1, NO do s.odlamki[i] = siatka(wz[i % 3 + 1]:Clone(), "Odlamek" .. i) end
		for _, w in wz do w:Destroy() end
	end

	-- języki tuszu i złota: jedna siatka, środek bliżej kamery niż ciało, więc rysują się na nim
	local CZ, SR, JA, CY, ZL = S.E(S.TUSZ), S.E(S.SREDNI), S.E(S.SZARY), S.E(S.CYNOBER), S.E(S.ZLOTO)
	local ZJ = S.E(RGB(255, 236, 170))
	local siec = L.Siec.nowa(100, V3(0, 0, 6))
	local function jezyki(n, pkt, a, b, koniec)
		local t = {}
		for i = 1, n do t[i] = siec:piorun(pkt, a, if i % 3 == 0 then b:Lerp(JA, 0.5) else b, false, PROFIL, koniec) end
		return t
	end
	s.jGol, s.jGolC = jezyki(20, 17, CZ, SR), jezyki(5, 17, CY, S.E(RGB(250, 120, 70)))
	s.jKop, s.jWir, s.jWlos = jezyki(16, 8, CZ, SR), jezyki(6, 18, CZ, SR), jezyki(30, 8, CZ, SR)
	s.jGrz = jezyki(26, 10, CZ, SR)
	s.jWas = jezyki(4, 18, CZ, CZ)
	s.jStrz = jezyki(2, 10, CZ, SR)
	s.zlote = jezyki(4, 22, ZL, ZJ)
	s.zygzak = jezyki(7, 12, ZL, ZJ)
	s.zlWir = jezyki(5, 20, ZL, ZJ) -- złote wstęgi wokół bramkarza
	s.jPek = jezyki(if GOL then 11 else 0, 10, CZ, CZ) -- pęknięcia łapy
	siec:gotowe("Tusz", dom)

	s.kregi = {}
	for i, d in { { 1.3, 0.34, 0.30 }, { 3.1, 0.22, 0.34 }, { 4.7, 0.30, 0.38 }, { 6.2, 0.18, 0.40 }, { 2.2, 0.40, 0.42 }, { 5.5, 0.30, 0.46 }, { 0.7, 0.26, 0.50 } } do s.kregi[i] = siatka(S.krag(d[1], d[2], S.TUSZ, d[3]), "Krag" .. i) end
	s.zlKregi = {}
	for i, d in { { 1.9, 0.10, 0.08 }, { 3.3, 0.05, 0.02 }, { 4.4, 0.12, 0.10 }, { 5.2, 0.08, 0.06 }, { 2.7, 0.10, 0.08 } } do s.zlKregi[i] = siatka(S.krag(d[1], d[2], RGB(255, 200, 70), d[3]), "ZlotyKrag" .. i) end
	local kal = S.plama(S.TUSZ, 1, true)
	s.kaluza = { siatka(kal, "Kaluza1"), siatka(kal:Clone(), "Kaluza2") }
	local cien = S.plama(RGB(70, 58, 66), 0.42, false)
	s.cienie = { siatka(cien, "Cien1"), siatka(cien:Clone(), "Cien2"), siatka(cien:Clone(), "Cien3"), siatka(cien:Clone(), "Cien4"), siatka(cien:Clone(), "Cien5") }
	s.kleks = { siatka(S.kleks(2.3, S.CYNOBER), "KleksCzerwony"), siatka(S.kleks(5.9, S.TUSZ), "Kleks1"), siatka(S.kleks(8.1, S.TUSZ), "Kleks2") }
	s.mgly = {}
	for i = 1, 7 do s.mgly[i] = siatka(S.mgla(i * 1.7, RGB(92, 86, 92), 0.62), "Mgielka" .. i) end
	s.pieczec = {}
	if GOL then
		local cz, tl = S.pieczec()
		s.pieczec = { siatka(tl, "PieczecPapier"), siatka(cz, "PieczecCzerwien") }
	end

	local wz = { S.kropla(RGB(22, 20, 25), RGB(236, 230, 236)), S.kropla(RGB(206, 44, 28), RGB(255, 196, 170)), S.kropla(RGB(255, 190, 60), RGB(255, 248, 200)) }
	s.krople = {}
	for i = 1, NK do s.krople[i] = siatka(wz[if i > 110 then (if GOL then 2 else 3) elseif i > 62 and i <= 100 and i % 6 == 0 then 2 else 1]:Clone(), "Kropla" .. i) end
	s.pierwsza = {}
	for i = 1, 4 do s.pierwsza[i] = siatka(wz[1]:Clone(), "Pierwsza" .. i) end
	for _, w in wz do w:Destroy() end

	s.blask = {}
	for i, c in { RGB(236, 64, 30), RGB(255, 120, 60), RGB(255, 236, 200), RGB(255, 90, 40), RGB(255, 214, 130), RGB(255, 206, 90), RGB(255, 226, 140), RGB(255, 200, 80) } do
		s.blask[i] = Smuga.nowa(o, c, c, 0.5, true, 1)
		s.blask[i].b.LightEmission = 0.25 -- na jasnym tle samo dodawanie światła znika w bieli
	end
	s.lampy = {}
	for i = 1, 3 do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Range, l.Parent = if i == 3 then RGB(255, 206, 110) else RGB(255, 90, 50), false, 0, 12, a
		s.lampy[i] = { a = a, l = l }
	end
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Parent = "BloomSzkicu", Lighting
	s.starcie = Starcie.nowe(dom, s.kot, s.bramkarz, KAM)
	dom.Parent = rodzic
	return s
end

---------------------------------------------------------------- pomocnicze
local function widac(x, w)
	x.m.Transparency = if w < 0.01 then 1 else 1 - 0.98 * min(1, w)
	return w >= 0.01
end
local function zanik(y, a) return min(1, y * 14) * (1 - gladko(a, 1, y)) end
local function wzdluz(p, kier) return CF(p) * CFrame.fromRotationBetweenVectors(Y, kier) end
-- język tuszu: gruby u nasady, zawinięty, fala biegnie ku czubkowi
local function jezyk(j, n, A, kier, dl, szer, kr, zwiniecie, faza, t, ku, opad)
	if kr < 0.01 or dl < 0.05 then return j:schowaj() end
	local u = kier:Cross(ku)
	u = if u.Magnitude > 0.05 then u.Unit else X
	local pkt = {}
	for q = 0, n do
		local s = q / n
		pkt[q] = A + kier * (dl * (s - 0.18 * abs(zwiniecie) * s * s)) + u * (dl * (zwiniecie * s * s + 0.07 * s * sin(5 * s - t * 6 + faza))) - Y * ((opad or 0) * dl * s * s)
	end
	j:pokaz(pkt, szer, function(s) return kr * min(1, 0.4 + s * 6), (1 - s) ^ 0.75 * (0.8 + 0.5 * sin(pi * min(1, s * 1.5))) end)
end

-- Smok: ciało, włoski, łuski, głowa, grzywa i wąsy. Ta sama siatka lata nad boiskiem i warczy na planszy strzelca.
-- d: jest (krycie ciała), oz (0 pociągnięcie pędzla, 1 smok), tor(u), szer(u), gl, hs, kat (rozwarcie paszczy), sk (skala włosków), wid(u), widoczna, zl
function Atak:_smok(d, t, kam)
	local C, jest, oz, sk = self.cialo, d.jest, d.oz, d.sk
	if jest > 0 then C:licz(d.tor, d.szer, kam) end
	C:rysuj(jest, oz * (0.86 + 0.14 * sin(t * 6)))
	for i, j in self.jWlos do -- luźne włoski pędzla po obu brzegach, na smoku grzebień
		local a, b, c = los(i, 31), los(i, 32), los(i, 33)
		if jest < 0.01 then
			j:schowaj()
		else
			local z = if i % 3 == 0 then -1 else 1
			local u0 = 0.05 + 0.86 * (i - 0.5) / 30
			local du = (0.05 + 0.06 * b) * mix(3.4, 1, oz)
			local pkt = {}
			for q = 0, 8 do
				local s = q / 8
				pkt[q] = C:punkt(u0 + du * s, z * (0.80 + (0.35 + 0.75 * c) * mix(0.20, 1, oz) * s ^ 1.3 + 0.10 * sin(4 * s - t * 10 + a * 9) * s), 0.04 * sk)
			end
			local wid = d.wid(u0)
			j:pokaz(pkt, (0.16 + 0.17 * b) * (1.2 - 0.6 * u0) * sk, function(s) return jest * wid * (if i % 2 == 0 then oz else 1) * min(1, s * 7), (1 - s) ^ 0.7 end)
		end
	end
	for i, j in self.zlote do -- złote żyłki w tuszu
		local a = los(i, 41)
		local kr = jest * d.zl
		if kr < 0.01 then
			j:schowaj()
		else
			local pkt = {}
			local u0, u1 = 0.05 + 0.10 * a + 0.08 * i, 0.55 + 0.10 * i
			for q = 0, 22 do
				local s = q / 22
				pkt[q] = C:punkt(mix(u0, u1, s), -0.55 + 0.30 * i + 0.12 * L.szumPioruna(q, i * 3.7), 0.06 * sk)
			end
			j:pokaz(pkt, (0.055 + 0.045 * a) * sk, function(s) return kr * sin(pi * s) ^ 0.5, 0.35 + 0.65 * abs(sin(7 * s + i)) end)
		end
	end
	local gl, hs, widoczna = d.gl, d.hs, d.widoczna
	local zu = gl * CF(V3(0, -0.10, 0.18) * hs) * CFrame.Angles(rad(-d.kat), 0, 0) * CF(V3(0, 0.10, -0.18) * hs)
	for nazwa, k in self.glowa do
		k.m.Transparency = if widoczna then 0 else 1
		if widoczna then k.m.Size, k.m.CFrame = k.b * hs, if nazwa:find("zuchwa") then zu else gl end
	end
	local pelna = if widoczna then gladko(0.35, 0.8, hs / (HS * sk)) else 0
	for i, j in self.jGrz do
		if not widoczna or jest < 0.01 then
			j:schowaj()
		else
			local a, b, c = los(i, 51), los(i, 52), los(i, 53)
			local f = (i - 0.5) / 26 * TAU
			local w = V3(cos(f) * 0.27, 0.06 + sin(f) * 0.25, 0.24 + 0.22 * a) -- nasada wokół potylicy
			local dl = (0.55 + 0.75 * b) * (1 + 0.35 * max(0, sin(f)))
			local pkt = {}
			for q = 0, 10 do
				local s = q / 10
				local od = 1 + (0.9 + 0.7 * c) * s ^ 1.2
				local zg = gl * (V3(w.X * od, w.Y * od + 0.05 * sin(5 * s - t * 10 + a * 9) * s, w.Z + dl * s) * hs)
				local nc = C:punkt(0.24 * dl * s, math.clamp(w.Y * od * 3.0, -1.9, 1.9) + 0.14 * sin(5 * s - t * 10 + a * 9) * s, 0.35 * w.X * hs)
				pkt[q] = zg:Lerp(nc, 0.85 * gladko(0.15, 1, s))
			end
			j:pokaz(pkt, (0.052 + 0.050 * c) * hs, function(s) return min(1, 0.5 + s * 5) * pelna, (1 - s) ^ 0.7 * (0.7 + 0.5 * sin(pi * min(1, s * 1.6))) end)
		end
	end
	for i, j in self.jWas do
		if not widoczna then
			j:schowaj()
		else
			local z = if i % 2 == 0 then 1 else -1
			local dol = i > 2
			local pkt = {}
			for q = 0, 18 do
				local s = q / 18
				local fa = sin(6.0 * s - t * 7 + i * 1.3) * s
				pkt[q] = if dol
					then zu * (V3(z * (0.10 + 0.22 * s), -0.18 - 0.30 * sin(2.4 * s) - 0.08 * fa, -0.46 + 1.15 * s) * hs)
					else gl * (V3(z * (0.13 + 0.34 * s ^ 0.7), 0.02 + 0.52 * sin(2.7 * s) + 0.12 * fa, -0.66 - 0.36 * sin(pi * min(1, 1.9 * s)) + 1.55 * s ^ 1.5) * hs)
			end
			j:pokaz(pkt, (if dol then 0.022 else 0.030) * hs, function(s) return pelna, 1 - 0.65 * s end)
		end
	end
end

-- Plansze: głowa smoka po stronie strzelca napiera na łapę po stronie bramkarza.
function Atak:_naPlanszach(t, uk, kcf)
	local M, ks = uk.M, uk.ks
	local jest = t > Czas.WALKA - 0.42 and t < PEK
	local wj = 1 - udzial(Czas.WALKA - 0.42, Czas.WALKA, t) ^ 2 -- wpadają z obu stron i zderzają się na krawędzi
	local n = uk.walka * (0.010 * sin(t * 43) + 0.007 * sin(t * 71 + 1))
	local odb = 0.10 * exp(-7 * max(0, t - Czas.WALKA)) * sin(26 * max(0, t - Czas.WALKA))
	do
		local ex = uk.eA + 0.09 - 1.7 * wj - odb + n
		local gx, gy, gd = ex - 0.38 * ks, 0.31 + n, 5.0 + 2.6 * wj ^ 0.6 -- wlatuje zza kotka
		local kier = kcf:VectorToWorldSpace(V3(0.93, -0.05, 0.34).Unit)
		local gl = CFrame.lookAlong(M(gx, gy, gd), kier, kcf.UpVector) * CFrame.Angles(rad(2 * sin(t * 6)), 0, rad(3 * sin(t * 5)))
		local W = { V3(gx - 0.16, gy + 0.02, gd + 0.2), V3(gx - 0.55, gy + 0.24, max(gd + 0.2, 5.9)), V3(gx - 1.05, gy + 0.50, max(gd + 0.2, 6.7)), V3(gx - 1.60, gy + 0.28, 7.2), V3(gx - 2.10, gy - 0.25, 7.6), V3(gx - 2.70, gy - 0.80, 7.8) }
		local P = {}
		for i, w in W do P[i] = M(w.X, w.Y, w.Z) end
		self:_smok({
			jest = if jest then 1 else 0, oz = 1, sk = 0.33, zl = 0.35, gl = gl, hs = 1.42 * ks, widoczna = jest,
			kat = 27 + 7 * sin(t * 17) + 6 * uk.zryw,
			tor = function(u) -- gładka krzywa przez punkty
				local x = math.clamp(u, 0, 1) * (#P - 1)
				local i = min(#P - 2, x // 1)
				x -= i
				local a, b, c, d = P[max(1, i)], P[i + 1], P[i + 2], P[min(#P, i + 3)]
				local p = 0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ^ 3)
				return p + kcf.UpVector * (0.10 * sin(u * 11 - t * 8) * gladko(0, 0.2, u))
			end,
			szer = function(u) return 0.40 * klucze(SMOK, u, 2) + 0.05 end,
			wid = function() return 1 end,
		}, t, kcf.Position)
	end
	do
		local ex = uk.eB + 0.02 + 1.7 * wj + odb + n
		local k = self.lapa
		k.m.Transparency = if jest then 0 else 1
		if jest then
			local sk = 1.22 * ks
			local cf = CF(M(ex + 0.27 * ks, 0.33, 5.0 + 2.6 * wj ^ 0.6)) * kcf.Rotation * CFrame.Angles(0, rad(-52), 0) * CFrame.Angles(rad(-4 - 5 * uk.zryw), 0, rad(-3)) * CF(0, -1.0 * sk, 0)
			k.m.Size, k.m.CFrame = k.b * sk, cf
		end
	end
end

---------------------------------------------------------------- jedna chwila
function Atak:ustaw(t, kamera)
	t = t % D
	local kcf = kamera or KAM
	L.kamera(kcf.Position)
	local uk = self.starcie:ustaw(t, kcf, TG)
	local zakryte = Starcie.zakryte(t)
	if zakryte ~= self.bylo then -- pod planszami boisko stoi; krople i błyski mogłyby wyjść przed nie
		self.bylo = zakryte
		if zakryte then
			for _, k in self.krople do k.m.Transparency = 1 end
			for _, k in self.monety do k.m.Transparency = 1 end
			for _, b in self.blask do b:schowaj() end
			for _, l in self.lampy do l.l.Brightness = 0 end
			for _, g in { self.jGol, self.jGolC, self.jKop, self.jWir, self.jStrz, self.zygzak, self.zlWir, self.jPek } do for _, j in g do j:schowaj() end end
		end
	end
	if zakryte then
		self:_naPlanszach(t, uk, kcf)
		local sila = max(0.25 * uk.zryw, 0.30 * exp(-6 * (t - Czas.ZD)))
		self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.06 + 0.16 * sila, 16 + 8 * sila, 1.9
		return
	end

	local prawo = kcf.RightVector
	local d1, d2, dk = t - U1, t - TE, t - KON
	local p = pilka(t, self.bramkarz)
	local naKamere = CFrame.lookAlong(ZERO, -(kcf.Position - V3(0, 5, 0)).Unit) -- +Z patrzy w kamerę
	local tuszP = gladko(1.65, 2.45, t) * (if GOL then 1 - gladko(TE + 0.9, TE + 1.5, t) else 1 - gladko(TE, TE + 0.30, t)) -- piłka nasiąknięta tuszem

	-- 0. ŚWIAT: papier rozlewa się od piłki, bramkarz trzyma wokół bramki krąg zwykłych barw
	do
		local dal = Sceneria.DALEKO
		local rp = if t < 1.08 then -20 else dal * udzial(1.08, 2.60, t) ^ 2.1
		local rk
		if GOL then
			rk = mix(-20, KRAG, gladko(KL, KL + 1.0, t)) - (KRAG + 20) * gladko(PCHA, PCHA + 0.30, t)
			if t > TE + 0.12 then rk = -20 + (dal + 20) * udzial(TE + 0.12, TE + 1.75, t) ^ 1.45 end
			if t > TE + 1.75 then rp, rk = -20, -20 end
		else
			rk = mix(-20, KRAG, gladko(KL, KL + 1.0, t))
			if t > TE then rk = KRAG + (dal - KRAG) * udzial(TE, TE + 1.8, t) ^ 1.6 end
			if t > TE + 1.8 then rp, rk = -20, -20 end
		end
		if rp < 0 then rk = -20 end
		self.swiat:ustaw(rp, rk)
	end

	-- 1. KOTKI, PIŁKA, BRAMKA, cienie
	self.kot:ustaw(t)
	self.bramkarz:ustaw(t)
	do
		local cf = CF(p) * CFrame.fromAxisAngle(R, -klucze(OBR, t, 2)) * CFrame.Angles(0.35, 0.5, 0.2)
		local a, b, c = self.pilka, self.pilkaT, self.szwy
		a.m.Transparency = if tuszP > 0.995 then 1 else 0
		a.m.Size, a.m.CFrame = a.b * (2 * RP), cf
		b.m.Transparency = if tuszP < 0.005 then 1 else 1 - tuszP
		b.m.Size, b.m.CFrame = b.b * (2.012 * RP), cf
		local puls = 0.86 + 0.14 * sin(t * 9)
		if widac(c, tuszP ^ 2 * puls) then c.m.Size, c.m.CFrame = c.b * (2.012 * RP), cf end
		local kx = O + F * Kot.przod(t)
		local _, kb, _, sk = self.bramkarz:_poza(t)
		local bx = BRAMA * V3(kb[2], 0, kb[3])
		local jl = gladko(Czas.WSTAJE, Czas.WSTAJE + 0.3, t) * (1 - (if GOL then gladko(PCHA, PCHA + 0.1, t) else gladko(TE + 0.35, TE + 0.65, t)))
		for i, d in {
			{ V3(kx.X, 0, kx.Z), 2.5, 1 }, { V3(p.X, 0, p.Z), 1.55, exp(-0.30 * max(0, p.Y - RP)) * (if p.Y < 0 then 0 else gladko(0, RP, p.Y)) }, { BRAMA * V3(0, 0, -1.6), 6.4, 0.55 },
			{ bx, 2.5 + 0.9 * abs(sin(rad(kb[7]))), exp(-0.35 * max(0, kb[4] + sk - 1.1)) }, { LAPA * V3(0, 0, 0.3), 4.6, jl },
		} do
			local k = self.cienie[i]
			if widac(k, d[3]) then
				k.m.Size = k.b * d[2] * V3(1.15, 1, if i == 3 or i == 5 then 0.55 else 0.8)
				k.m.CFrame = (if i == 3 or i == 5 then BRAMA.Rotation else CFrame.identity) + d[1] + V3(0, 0.030 + 0.002 * i, 0)
			end
		end
		local gol = GOL and d2 >= 0
		self.bramka:ustaw(HIT, if gol then klucze(UGI, t, 2) else 0, if gol then 0.26 * min(1, d2 * 12) * exp(-2.0 * d2) * (1 - gladko(1.7, 2.6, d2)) else 0, d2 * 13)
		self.bramka:swiec(if gol then 0.55 * gladko(0, 0.12, d2) * (1 - gladko(0.5, 1.5, d2)) else 0)
	end

	-- 2. PIERWSZA KROPLA, kałuża i kręgi na posadzce
	for i, k in self.pierwsza do
		local op = 0.05 * (i - 1)
		local r = gladko(0.12 + op, 0.50 + op, t)
		local y = max(0, (t - 0.50 - op) / 0.50)
		local h = 9.4 + 0.55 * (i - 1) - 7.5 * y * y
		if r < 0.02 or h < 1.75 then
			k.m.Transparency = 1
		else
			local w = ({ 0.92, 0.30, 0.20, 0.13 })[i] * r
			k.m.Transparency = 0
			k.m.Size = V3(k.b.X * w * (1 - 0.25 * min(1, y)), k.b.Y * w * (1 + 0.8 * min(1, y)), k.b.Z * w * (1 - 0.25 * min(1, y)))
			k.m.CFrame = CF(B0.X, h, B0.Z)
		end
	end
	do
		local sprysk = 1 + 0.35 * wyjscie(udzial(U1, U1 + 0.4, t), 3)
		local r1 = 2.0 * gladko(0.98, 2.6, t) * sprysk * (1 - gladko(U1 + 0.45, U1 + 1.35, t))
		local r2 = 0
		if GOL then
			r1 += 1.45 * gladko(14.60, 15.0, t) * (1 - gladko(15.30, 15.9, t))
			r2 = 1.75 * gladko(13.55, 14.05, t) * (1 - gladko(14.60, 15.15, t))
		end
		self.koniec = self.koniec or (if GOL then pilka(13.9) else B0)
		for i, d in { { B0, r1, 0.75 }, { self.koniec, r2, 0.75 } } do
			local k = self.kaluza[i]
			if widac(k, if d[2] < 0.03 then 0 else 0.97) then
				k.m.Size, k.m.CFrame = k.b * d[2] * V3(1, 1, d[3]), CF(d[1].X, 0.045, d[1].Z + 0.15) * CFrame.Angles(0, i, 0)
			end
		end
		for i, k in self.kregi do
			local st = ({ 1.02, 1.32, 1.70, 2.15, U1, KON, TE + 0.06 })[i]
			local zy = if i <= 4 then 2.4 else ({ 1.5, 1.0, if GOL then 1.7 else 0.9 })[i - 4]
			local y = (t - st) / zy
			local kr = if y <= 0 or y >= 1 then 0 else min(1, y * 9) * (1 - gladko(0.45, 1, y)) * (if i <= 4 then 1 - gladko(U1 + 0.1, U1 + 0.7, t) else 1)
			if widac(k, 0.95 * kr) then
				local r = if i <= 4 then 0.7 + (4.6 + 0.3 * i) * wyjscie(y, 1.9) else ({ 9.0, 6.5, if GOL then 10.5 else 7.5 })[i - 4] * (0.10 + 0.90 * wyjscie(y, 3.2))
				k.m.Size = k.b * r * V3(1, 1, 0.80)
				k.m.CFrame = CF((if i <= 5 then B0 elseif i == 6 then PK else IMP) * V3(1, 0, 1) + V3(0, 0.050 + 0.003 * i, 0)) * CFrame.Angles(0, i * 1.3 + 0.35 * t, 0)
			end
		end
		for i, k in self.zlKregi do -- złote kręgi bramkarza: klaśnięcie, trwały krąg pod nogami, łapa, uderzenie, parada
			local st = ({ KL, KL + 0.10, Czas.WSTAJE, KON, Czas.LAP or 1e3 })[i]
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
	end

	-- 3. TUSZ SIĘ ZBIERA: wstęgi wstają z kałuży, okrążają nogę i wpadają w piłkę
	for i, j in self.jWir do
		local a, b = los(i, 21), los(i, 22)
		local y = (t - 1.12 - 0.20 * i) / 0.95 -- czoło wstęgi 0–1, ogon 0,6 za nim
		if y <= 0 or y >= 1.6 then
			j:schowaj()
		else
			local f0 = i * 2.4 + a
			local function Q(q)
				q = math.clamp(q, 0, 1)
				local f = f0 - 5.6 * q
				local r = (1.7 + 0.5 * b) * (1 - q) ^ 0.55 + 0.25
				local sr = B0 + F * (1.9 * sin(pi * min(1, 1.15 * q))) + Z * 0.5
				return V3(sr.X + cos(f) * r, 0.08 + (2.6 + 2.1 * a) * sin(pi * q ^ 0.85) + (B0.Y + 0.3) * q, sr.Z + sin(f) * r * 0.8)
			end
			local pkt = {}
			for q = 0, 18 do pkt[q] = Q(y - 0.6 * q / 18) end
			j:pokaz(pkt, 0.34 + 0.20 * b, function(s)
				local q = y - 0.6 * s
				return if q <= 0 or q >= 1 then 0 else min(1, q * 9) * min(1, (1 - q) * 9), 0.35 + 0.65 * sin(pi * min(1, 0.1 + 0.9 * s))
			end)
		end
	end

	-- 4. LUCKY FORTRESS: złote wstęgi wokół bramkarza, posąg i łapa-ściana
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
		local wst = udzial(Czas.POSAG, Czas.POSAG + 1.25, t)
		local zap = if GOL then gladko(11.80, 12.85, t) else gladko(13.75, 15.1, t)
		local widoczny = wst > 0 and zap < 1
		local y = -37 * (1 - sprezyscie(wst)) - 37 * zap ^ 1.4
		local szok = GOL and t > PCHA
		local rad1 = if GOL then 0 else gladko(TE, TE + 0.3, t) * (1 - gladko(13.4, 13.9, t)) -- podskakuje z radości
		local drz = if szok then 0.5 * exp(-3 * (t - PCHA)) * sin(40 * (t - PCHA)) else 0
		local cf = POSAG * CF(drz, y + 1.3 * rad1 * abs(sin((t - TE) * 6.5)), 0) * CFrame.Angles(0, 0, rad(4 * rad1 * sin((t - TE) * 6.5)))
		local kiwa = 0.5 - 0.5 * cos((t - 3.15) * TAU / 0.60)
		local mach = (if t > 3.15 and t < 4.35 then kiwa else 0) + rad1 * (0.5 - 0.5 * cos((t - TE) * TAU / 0.46))
		local gl = cf * CF(Zloto.SZYJA * PS) * CFrame.Angles(rad(if szok then -7 * gladko(PCHA, PCHA + 0.12, t) else 2 * sin(t * 2.5)), 0, rad(3 * sin(t * 2.1) * (1 - zap))) * CF(-Zloto.SZYJA * PS)
		for nazwa, k in self.posag do
			local jest = widoczny and (nazwa ~= "szok" or szok) and (nazwa ~= "usmiech" or not szok)
			k.m.Transparency = if jest then 0 else 1
			if jest then
				k.m.Size = k.b * PS
				k.m.CFrame = if nazwa == "lapka" then cf * CF(Zloto.NADGARSTEK * PS) * CFrame.Angles(rad(-12 + 62 * mach - (if szok then 25 else 0)), 0, 0)
					elseif nazwa == "glowa" or nazwa == "usmiech" or nazwa == "szok" then gl
					else cf
			end
		end
	end
	local lapaCF
	do
		local W0 = Czas.WSTAJE
		local wst = sprezyscie(udzial(W0, W0 + 0.36, t))
		local y = -10 * (1 - wst)
		local kat, jest = 0, t > W0
		if dk > 0 then kat -= 9 * exp(-5 * dk) * cos(16 * dk) end
		if t > KON and t < PCHA then kat += 0.8 * sin(t * 47) end
		if GOL then
			kat -= 9 * gladko(PEK, PCHA, t)
			jest = jest and t < PCHA
		else
			kat += mix(0, -8, gladko(TE - 0.34, TE - 0.12, t)) * (1 - gladko(TE - 0.10, TE, t)) + 30 * gladko(TE - 0.10, TE, t) * (1 - gladko(TE + 0.14, TE + 0.34, t))
			y -= 10 * gladko(TE + 0.24, TE + 0.62, t)
			jest = jest and t < TE + 0.62
		end
		lapaCF = LAPA * CF(0, y, 0) * CFrame.Angles(rad(kat), 0, 0)
		local k = self.lapa
		k.m.Transparency = if jest then 0 else 1
		if jest then k.m.Size, k.m.CFrame = k.b * LS, lapaCF end
	end
	for i, j in self.jPek do -- pęknięcia biegną od piłki po całej łapie
		local kr = gladko(PEK - 0.05, PEK, t) * (if t < PCHA then 1 else 0)
		local x = wyjscie(udzial(PEK + 0.04 * (i % 4), PCHA - 0.05, t), 2)
		if kr < 0.01 or x < 0.02 then
			j:schowaj()
		else
			local f = (i + 0.5 * los(i, 91)) / 11 * TAU
			local dl = (1.6 + 2.4 * los(i, 92)) * x * (1 + 0.5 * max(0, sin(f)))
			local A = lapaCF * V3(0, 3.5, 1.72)
			local kie = lapaCF:VectorToWorldSpace(V3(cos(f), sin(f), 0))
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

	-- 5. JEDNO POCIĄGNIĘCIE → SMOK
	do
		local oz = ozywa(t)
		local sK = kark(t)
		local dlug = min(LB, max(0.05, sK))
		local jest = if d1 <= 0.02 or sK - dlug > DE - 0.5 then 0 else gladko(0.02, 0.07, d1)
		local hs = HS * sprezyscie(udzial(U1 + 0.40, U1 + 0.88, t)) * (1 - gladko(TE + 0.03, TE + 0.24, t))
		local faza = t * 9
		self.gl, self.hs = glowaCF(t), hs
		self:_smok({
			jest = jest, oz = oz, sk = 1, gl = self.gl, hs = hs, widoczna = hs > 0.05 and t > U1 and t < TE + 0.3,
			zl = gladko(0.05, 0.20, d1) * (1 - 0.85 * oz) * (1 - gladko(TE - 0.2, TE, t)),
			kat = (6 + 27 * gladko(U1 + 0.70, U1 + 1.15, t) + 5 * sin(t * 7) * oz) * (1 - 0.45 * gladko(KON - 0.10, KON + 0.04, t)),
			tor = function(u)
				local a = sK - u * dlug
				local q = tor(math.clamp(a, 0, DE))
				local fala = 0.55 * oz * gladko(0, 0.22, u) * (1 - gladko(DE - 9, DE - 2, a)) * gladko(0, 5, a)
				return if fala > 0.001 then q + zTablicy(NOR, math.clamp(a, 0, DE)) * (fala * sin(u * 13 - faza)) else q
			end,
			szer = function(u)
				local a = sK - u * dlug
				local w = mix(klucze(PEDZEL, u, 2) * min(1, dlug / 9 + 0.25), klucze(SMOK, u, 2), oz)
				return w * (0.30 + 0.70 * gladko(-0.5, 4, a)) * (1 - gladko(DE - 2.4, DE - 0.2, a)) + 0.001
			end,
			wid = function(u) return 1 - gladko(DE - 3.5, DE - 1.0, sK - u * dlug) end,
		}, t, kcf.Position)
	end

	-- 6. KOPNIĘCIE: języki tuszu z kałuży
	do
		local ku = (kcf.Position - B0).Unit
		for i, j in self.jKop do
			local a, b, c = los(i, 61), los(i, 62), los(i, 63)
			local x = (i - 0.5) / 16 * 2 - 1
			local y = (d1 - 0.03 * a) / (0.62 + 0.35 * b)
			local m = if y <= 0 or y >= 1 then 0 else min(1, y * 9) * (1 - gladko(0.45, 1, y))
			local kier = (F * (x * 1.15) + Y * (0.55 + 0.5 * a) + R * (0.35 * (c - 0.3))).Unit
			jezyk(j, 8, V3(B0.X, 0.1, B0.Z) + F * (x * 1.3), kier, (1.8 + 3.2 * b) * wyjscie(math.clamp(y, 0, 1), 3) * m ^ 0.4, 0.42 + 0.35 * c, m, 0.22 * (if x > 0 then -1 else 1), a * 9, t, ku, 0.18 * max(0, y))
		end
	end

	-- 7. UDERZENIE W ŁAPĘ (KON) i KONIEC SMOKA (TE): kleks, języki tuszu, złote pęknięcia
	do
		local pierwsze = t < PCHA - 1
		local cel, dt, sk = if pierwsze then PK + BRAMA.ZVector * 0.5 else IMP, if pierwsze then dk else d2, if pierwsze then 0.55 elseif GOL then 1 else 0.72
		local zycie = if pierwsze then 0.78 elseif GOL then 1 else 0.50 -- w obronie tusz znika, zanim bramkarz złapie piłkę
		local ku = (kcf.Position - cel).Unit
		for i, k in self.kleks do
			local op = ({ 0.05, 0, 0.09 })[i]
			local y = (d2 - op) * (if GOL then 1 else 1.7)
			local kr = if y <= 0 then 0 else min(1, y * 22) * (1 - gladko(0.36 + 0.06 * i, 0.86 + 0.06 * i, y))
			if widac(k, kr) then
				local r = ({ 5.4, 9.2, 6.6 })[i] * (if GOL then 1 else 0.70) * (0.12 + 0.88 * wyjscie(udzial(0, 0.55, y), 4)) * (1 + 0.10 * y)
				k.m.Size = k.b * r
				k.m.CFrame = CF(IMP + ku * (-1.4 + 0.5 * i) + V3(({ 1.0, 0, -1.2 })[i], ({ 1.0, 0, 0.6 })[i] - 0.8 * y * y, 0)) * CFrame.lookAlong(ZERO, -ku) * CFrame.Angles(0, 0, i * 1.9 + 0.25 * wyjscie(udzial(0, 0.6, y), 3))
			end
		end
		local function wieniec(tab, n0, dl0, dl1, sz) -- korona rozbryzgu: strugi w górę i na boki, zawijają się i opadają
			local pkt = {}
			for i, j in tab do
				local a, b, c, e = los(i + n0, 71), los(i + n0, 72), los(i + n0, 73), los(i + n0, 74)
				local cz = dt - 0.16 * a * sk
				local y = cz / ((0.95 + 0.45 * b) * zycie)
				if y <= 0 or y >= 1 then
					j:schowaj()
					continue
				end
				local f = -0.45 + (pi + 0.90) * (i - 0.5 + 2.2 * (a - 0.5)) / #tab -- od prawej, przez górę, do lewej
				local kier = (prawo * (cos(f) * 1.25) + Y * (sin(f) * 0.95 + 0.10) + ku * (0.9 * (c - 0.2))).Unit
				local bok = kier:Cross(ku).Unit * (if cos(f) > 0 then 1 else -1) -- zawija się na zewnątrz i w dół
				local dl = (dl0 + dl1 * b) * wyjscie(y, 3.2) * sk
				local skret = (0.9 + 2.8 * e) * (0.35 + 0.65 * y)
				local odr = 0.50 * gladko(0.30, 1, y) -- struga odrywa się od środka i leci dalej
				local P0, kat = cel + kier * (dl * odr) + V3(0, -0.6, 0), 0.25 * sin(a * 9 + cz * 4)
				for q = 0, 17 do -- łuk o rosnącej krzywiźnie, więc koniec skręca się w haczyk
					local x = q / 17
					pkt[q] = P0 - Y * (4.2 * cz * cz * (0.2 + 0.8 * x))
					kat += skret * (0.25 + 2.0 * x * x) / 17
					P0 += (kier * cos(kat) + bok * sin(kat)) * (dl * (1 - odr) / 17)
				end
				local m = min(1, y * 12) * (1 - gladko(0.55, 1, y))
				local chud = 1 - 0.55 * gladko(0.2, 0.9, y)
				j:pokaz(pkt, sz * (0.55 + 0.9 * c) * (0.4 + 0.6 * sk), function(x)
					local kula = exp(-((x - 0.91) / 0.06) ^ 2)
					return m * min(1, 0.4 + x * 6), ((1 - x) ^ 0.8 * chud * (1 + 0.25 * sin(8 * x + a * 9)) + (0.35 + 0.35 * e) * kula) * min(1, (1 - x) * 16)
				end)
			end
		end
		wieniec(self.jGol, 0, 5.0, 8.5, 0.95)
		wieniec(self.jGolC, 50, 6.0, 7.0, 0.55)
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
	for i, k in self.mgly do -- rozwodniony tusz
		local d = ({
			{ B0 + V3(1.5, 1.4, -1), U1 + 0.03, 1.5, 4.6 }, { V3(3.4, 8.6, -3.0), U1 + 0.65, 1.5, 4.2 }, { V3(-2.6, 10.8, -2.6), U1 + 0.95, 1.5, 4.0 },
			{ IMP + V3(-2, 2, 1), TE + 0.02, 1.9, 8.0 }, { IMP + V3(2, 4, 0), TE + 0.12, 2.2, 7.0 }, { IMP + V3(-5, 0.5, 2.5), TE + 0.18, 2.0, 5.5 },
			{ if GOL then ODC + V3(1.5, -2.5, -0.8) else PK + V3(-2, 1, 0), if GOL then ZNIKA + 0.05 else KON, 1.2, 4.6 },
		})[i]
		local slabo = not GOL and i > 3 and i < 7
		local y = (t - d[2]) / (d[3] * (if slabo then 0.45 else 1))
		if widac(k, if y <= 0 or y >= 1 then 0 else min(1, y * 7) * (1 - gladko(0.25, 1, y)) * (if slabo then 0.5 else 0.85)) then
			k.m.Size = k.b * (d[4] * (0.35 + 0.65 * wyjscie(y, 2.6)))
			k.m.CFrame = naKamere * CFrame.Angles(0, 0, i * 0.8 + 0.3 * y) + d[1] + V3(0.8 * y, 0.9 * y, 0)
		end
	end

	-- 8. PIECZĘĆ po golu: spada na papier powietrza, drga i zostaje, potem schnie
	if GOL then
		local e = t - PIEC
		local kr = gladko(-0.13, -0.02, e) * (1 - gladko(ZNIKA, ZNIKA + 0.62, t))
		local sk = 4.15 * (1 + 0.85 * (1 - udzial(-0.15, 0, e)) ^ 1.5) * (1 + (if e > 0 then 0.06 * exp(-9 * e) * sin(34 * e) else 0)) * (1 + 0.05 * gladko(ZNIKA, ZNIKA + 0.62, t))
		local cf = CFrame.lookAt(ODC, KAM.Position) * CFrame.Angles(0, pi, 0) * CFrame.Angles(0, rad(-6), rad(6 + (if e > 0 then 3 * exp(-8 * e) * sin(30 * e) else 0) + 0.6 * sin(t * 1.6))) + V3(0, 0.10 * sin(t * 1.9), 0)
		for i, k in self.pieczec do
			if widac(k, kr * (if i == 1 then 0.92 else 1)) then
				k.m.Size = V3(k.b.X * sk, k.b.Y * sk, k.b.Z)
				k.m.CFrame = cf * CF(0, 0, 0.25 * i)
			end
		end
	end

	-- 9. KROPLE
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
	for i, j in self.jStrz do -- smuga tuszu za łapą
		local y = (t - STRZ + 0.04 - 0.05 * i) / 0.42
		if y <= 0 or y >= 1 or not DLON[1] then
			j:schowaj()
		else
			local pkt = {}
			for q = 0, 10 do
				local s = q / 10
				local d = 0.46 * y * (1 - 0.75 * s)
				pkt[q] = DLON[3] + V3(-6.5 * d, (3.8 - 1.2 * i) * d - 5.5 * d * d, 1.4 * d)
			end
			j:pokaz(pkt, 0.17, function(s) return zanik(y, 0.35), 0.35 + 0.65 * sin(pi * s) end)
		end
	end

	-- 10. POŚWIATY, ŚWIATŁO, BLOOM
	local Q = self.blask
	local ku = (kcf.Position - p).Unit
	local function blysk(d, szybko) return if d < 0 then gladko(-0.05, 0, d) else exp(-d * szybko) end
	local wyb1, wyb2, wybK, wybL = blysk(d1, 10), blysk(d2, 7), blysk(dk, 6), blysk(t - (Czas.LAP or 1e3), 6)
	local klasn = blysk(t - KL, 7)
	local pcha = gladko(KON, KON + 0.1, t) * (1 - gladko(PCHA, PCHA + 0.1, t))
	local wybP = if GOL then blysk(t - PCHA, 7) else 0
	Q[1]:dysk(p - ku * 0.9, prawo, 1.75 + 0.10 * sin(t * 6), 0.52 * tuszP * (1 - 0.6 * pcha))
	Q[2]:dysk(self.gl * (V3(0.30, 0.15, -0.17) * self.hs), prawo, 0.24 * self.hs, if self.hs > 0.2 and t > U1 then 0.60 * ozywa(t) else 0) -- żar oka
	Q[3]:dysk(B0 + F * 0.5 + ku * 1.2, prawo, 1.0 + 2.2 * wyb1, if d1 > -0.05 and d1 < 0.7 then 0.85 * wyb1 else 0)
	local ki = (kcf.Position - IMP).Unit
	Q[4]:dysk(IMP + ki * 1.6, prawo, 2.0 + 3.4 * wyb2, if d2 > -0.05 and d2 < 1 then 0.75 * wyb2 else 0)
	Q[5]:dysk(IMP + ki * 1.9, prawo, 0.9 + 1.8 * wyb2, if d2 > -0.05 and d2 < 1 then 0.95 * wyb2 else 0)
	Q[6]:dysk(PK + ki * 1.2, prawo, 1.6 + 3.6 * max(wybK, wybP) + 0.3 * sin(t * 31) * pcha, max(if dk > -0.05 then 0.9 * wybK else 0, 0.6 * pcha, if t > PCHA - 0.05 then wybP else 0)) -- żar między łapą a smokiem
	Q[7]:dysk(STOI + V3(0, 2.4, 0) + BRAMA.ZVector * 1.6, prawo, 1.2 + 2.4 * klasn, if t > KL - 0.05 and t < KL + 1 then 0.95 * klasn else 0)
	Q[8]:dysk((rece[1] or PK) + ki * 1.3, prawo, 1.0 + 2.6 * wybL, if not GOL and t > Czas.LAP - 0.05 and t < Czas.LAP + 1 then 0.95 * wybL else 0)
	self.lampy[1].a.CFrame, self.lampy[1].l.Brightness = CF(p + V3(0, 0.3, 1.8)), 0.55 * tuszP
	self.lampy[2].a.CFrame, self.lampy[2].l.Brightness = CF(IMP + BRAMA.ZVector * 3), if d2 > -0.05 and d2 < 1.2 then 1.4 * wyb2 else 0
	self.lampy[3].a.CFrame = CF(STOI + V3(0, 3, 0) + BRAMA.ZVector * 3)
	self.lampy[3].l.Brightness = 0.7 * gladko(KL - 0.05, KL + 0.1, t) * (1 - gladko(PCHA, PCHA + 0.4, t)) + (if t > KL - 0.05 then 0.9 * klasn else 0) + (if not GOL and t > Czas.LAP - 0.05 then 1.0 * wybL else 0)
	local leci = if d1 > 0 and d2 < 0.5 then 1 - gladko(0, 0.5, d2) else 0
	local sila = max(if d1 > -0.05 then wyb1 else 0, 0.35 * leci, if d2 > -0.05 then wyb2 else 0, if dk > -0.05 then wybK else 0, if t > KL - 0.05 then 0.6 * klasn else 0, if t > PCHA - 0.05 then wybP else 0)
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.06 + 0.16 * sila, 16 + 8 * sila, 1.9
end

-- Kamera stoi; drga przy uderzeniach, a na rozstrzygnięcie łagodnie dojeżdża do bramki. Działa tylko w Play.
local WSTRZASY = if GOL
	then { { U1, 0.16 }, { Czas.WSTAJE + 0.12, 0.10 }, { KON, 0.30 }, { PCHA, 0.30 }, { TE, 0.34 }, { PIEC, 0.13 } }
	else { { U1, 0.16 }, { Czas.WSTAJE + 0.12, 0.10 }, { KON, 0.30 }, { TE, 0.38 }, { Czas.LAP, 0.14 }, { 12.12, 0.08 } }
local function drgania(t)
	local x, y = 0, 0
	for _, d in WSTRZASY do
		local e = t - d[1]
		if e > 0 and e < 1.2 then
			x += d[2] * exp(-7 * e) * sin(38 * e)
			y += d[2] * exp(-6 * e) * sin(46 * e + 0.6) - d[2] * exp(-6 * e) * sin(0.6) * (1 - min(1, e * 20))
		end
	end
	return x, y
end
function Atak:pylDo(_, t)
	if not game:GetService("RunService"):IsRunning() then return end
	t %= D
	local x, y = drgania(t)
	workspace.CurrentCamera.CFrame = Atak.ujecie(t) * CF(x, y, 0) * CFrame.Angles(0, 0, 0.012 * x)
end
-- dojazd do bramki, a przy paradzie krótkie zbliżenie na bramkarza
function Atak.ujecie(t)
	local dj = gladko(PEK - 1.2, PEK, t) * (1 - gladko(13.7, 15.2, t))
	local zb = if GOL then 0 else gladko(11.10, 11.72, t) * (1 - gladko(12.35, 13.35, t))
	return CFrame.lookAt(Atak.KAMERA[1] + V3(2.0, 0.2, -3.2) * dj + V3(3.6, -0.5, -7.0) * zb, Atak.KAMERA[2] + V3(2.4, 0.1, 0) * dj + V3(3.4, -0.3, 0) * zb)
end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
