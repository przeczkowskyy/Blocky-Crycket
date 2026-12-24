--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): „Zero Hour” według arkusza z 24.12.2026 (../../arkusz.jpg, sześć kadrów). Kopie kotek.
-- Klik zegarka zatrzymuje świat → złote echa kotka kopią zamrożoną piłkę (obok plansza z nazwą) → prawdziwe kopnięcie, wszystko stoi
-- → wybija dwunasta i wszystkie kopnięcia odpalają naraz: tunel zegarów, wskazówka jak włócznia, gol i pęknięta wielka tarcza
-- → drugi klik: czas się cofa, tarcza składa się z powrotem, piłka wraca pod łapę (dlatego pętla zamyka się sama).
-- Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera. Piłka, siatka, włócznia, tarcza i iskry liczą się z czasu świata tau(t),
-- który po drugim kliknięciu biegnie wstecz: cofanie nie ma ani jednej osobnej animacji.
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local S = require(script.Siatki)
local Kot = require(script.Kot)
local Bramka = require(script.Bramka)
local Wstawka = require(script.Wstawka)
local Sceneria = require(script.Sceneria)
local Zegar = require(script.Zegar)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Smuga = L.Smuga

local Atak = {}
Atak.__index = Atak
Atak.DLUGOSC = 11.0
Atak.NAZWA, Atak.KOLEJNOSC = "Zero Hour", 9 -- przycisk w odtwarzaczu
Atak.KAMERA = { Vector3.new(1.0, 5.6, 24.5), Vector3.new(1.4, 5.3, 0), 43 }

local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.abs, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local TAU, D = 2 * pi, Atak.DLUGOSC
local X, Y, ZERO = Vector3.xAxis, Vector3.yAxis, Vector3.zero
local KLIK, KLIK2 = 1.30, 6.92 -- zatrzymanie czasu i cofnięcie
local U1, U15, U2, U3 = 3.7, 4.12, 5.17, 5.27 -- łapa na piłce, dwunasta, gol, włócznia w tarczy
local TK = { 1.95, 2.35, 2.75, 3.15, U15 } -- tyknięcia; cztery pierwsze to kopnięcia ech
local RP = 0.90 -- promień piłki
local RT = 5.2 -- promień tarczy na posadzce
local B0 = V3(-5.2, RP + 0.92, 3.2) -- zatrzymana piłka wisi na wysokości kopnięcia
local BRAMA = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Y)
local HIT = V3(0.3, 3.9, Bramka.tyl(3.9))
local T = BRAMA * (HIT + V3(0, 0, RP))
local F = V3(T.X - B0.X, 0, T.Z - B0.Z).Unit -- kierunek strzału
local R = V3(-F.Z, 0, F.X)
local O = V3(B0.X, 0, B0.Z) - R * (0.3 * Kot.SKALA) -- prawa łapa trafia w środek piłki
local IMP = BRAMA * V3(HIT.X, HIT.Y + 0.2, 0.2)
local KAM = CFrame.lookAt(Atak.KAMERA[1], Atak.KAMERA[2])
local TG = math.tan(rad(Atak.KAMERA[3] / 2))

---------------------------------------------------------------- czas świata
-- piłka i wszystko, co się z nią dzieje: biegnie, staje, cofa się aż przed dwunastą
local CZAS = { { -1, -1 }, { 6.5, 6.5 }, { 6.95, 6.78 }, { 7.3, 6.78 }, { 7.7, 6.45 }, { 9.1, 4.30 }, { 9.5, 3.9 }, { 11.5, 3.9 } }
local function swiat(t) return if t <= 6.5 then t else klucze(CZAS, t, 2) end
-- liście i ptaki: stają razem ze światem, ruszają o dwunastej, a na końcu wracają na miejsca z początku pętli
local WIATR = { { -0.5, -0.5 }, { 0, 0 }, { 1.25, 1.25 }, { 1.5, 1.36 }, { 3.7, 1.36 }, { 4.0, 1.55 }, { 6.8, 4.35 }, { 7.05, 4.45 }, { 7.3, 4.45 }, { 9.6, -0.75 }, { 9.9, -0.75 }, { 11, 0 }, { 11.5, 0.5 } }
local function wiatr(t) return klucze(WIATR, t, 2) end
-- wskazówka na posadzce: 0° = kierunek strzału, czyli dwunasta
local function kat(t)
	local k = -150
	for _, c in TK do k += 30 * sprezyscie(udzial(c - 0.05, c + 0.16, t)) end
	return k - 510 * gladko(9.35, 10.25, t)
end

---------------------------------------------------------------- tory: lista punktów mierzona długością
local function krzywa(W, okno) -- okno: na jakim odcinku uśredniamy kierunek
	local sur, dl = {}, { 0 }
	for i = 2, #W - 2 do
		local a, b, c, d = W[i - 1], W[i], W[i + 1], W[i + 2]
		for q = 0, 39 do
			local x = q / 40
			table.insert(sur, 0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ^ 3))
		end
	end
	table.insert(sur, W[#W - 1])
	for i = 2, #sur do dl[i] = dl[i - 1] + (sur[i] - sur[i - 1]).Magnitude end
	local cala = dl[#dl]
	local K = 0.25
	local tab, i = {}, 1
	local n = math.ceil(cala / K)
	for q = 0, n do
		local s = min(cala, q * K)
		while i < #sur - 1 and dl[i + 1] < s do i += 1 end
		tab[q] = sur[i]:Lerp(sur[i + 1], math.clamp((s - dl[i]) / (dl[i + 1] - dl[i]), 0, 1))
	end
	local function f(s)
		local x = math.clamp(s / K, 0, n)
		local j = min(n - 1, x // 1)
		return tab[j]:Lerp(tab[j + 1], x - j)
	end
	return f, cala, function(s) return (f(min(cala, s + okno)) - f(max(0, s - okno))).Unit end
end
local tor, DT, kierunek = krzywa({ B0 - F * 4, B0, V3(-2.0, 2.5, 1.75), V3(2.2, 3.2, -0.9), V3(6.6, 3.6, -3.7), V3(11.0, 3.9, -6.5), T, T + F * 4 }, 0.5)
local WYKL = 1.25 -- piłka rozpędza się od zera, dzięki czemu w cofaniu łagodnie dochodzi do łapy
local function lot(w) return DT * udzial(U15, U2, w) ^ WYKL end
local function kiedy(s) return U15 + (U2 - U15) * (s / DT) ^ (1 / WYKL) end -- kiedy piłka mija punkt toru

-- włócznia: wskazówka z posadzki wzbija się nad boisko, zatacza łuk i spada z lewej w sam środek tarczy (bokiem do kamery, więc widać ją całą)
local WSK = 4.4 -- długość wskazówki na posadzce
local OSTRZE0 = V3(B0.X, 0.11, B0.Z) + F * WSK
local CEL = Zegar.CFR * V3(0, 0, 0.3)
local torW, DW, kierW = krzywa({ OSTRZE0 - F * 4, OSTRZE0, V3(0.2, 3.8, 0.0), V3(-2.4, 9.0, -3.6), V3(0.2, 12.9, -9.6), CEL, CEL + V3(7, -3.6, -3) }, 3.2)
local KONCOWY = kierW(DW)
local function wlocznia(w) -- czubek, kierunek, długość
	local q = w - U15
	if q <= 0 then return OSTRZE0, F, WSK end
	if w <= U3 then
		local s = DW * udzial(U15, U3, w) ^ 1.45
		local cz, ki, dl = torW(s), F:Lerp(kierW(s), gladko(0, 0.34, q)).Unit, mix(WSK, 12.5, gladko(0.30, 1.0, q))
		return cz + Y * max(0, 0.12 - (cz.Y - ki.Y * dl)), ki, dl -- tylny koniec nie wchodzi w posadzkę
	end
	local e = w - U3
	return CEL + KONCOWY * (2.3 * (1 - exp(-5 * e))), KONCOWY, 12.5
end

local UGI = { { U2, 0 }, { U2 + 0.10, 1.45 }, { U2 + 0.28, 1.95 }, { U2 + 0.62, 0.10 }, { U2 + 0.90, 0.24 }, { U2 + 1.30, 0 } }
local function pilka(w, t) -- w: czas świata
	if w <= U15 then
		return V3(B0.X, mix(RP, B0.Y, gladko(1.35, 1.9, t) * (1 - gladko(9.7, 10.3, t))), B0.Z)
	elseif w <= U2 then
		return tor(lot(w))
	end
	local q = w - U2 -- siatka łapie piłkę, potem opad i niskie odbicie
	local u = klucze(UGI, min(w, U2 + 0.28), 2)
	local z = HIT.Z + RP - u + 1.8 * wyjscie(udzial(0.28, 1.5, q), 2)
	local y, vy, g, cz = HIT.Y, 0, 17, max(0, q - 0.26)
	for _ = 1, 4 do
		local l = (vy + sqrt(vy * vy + 2 * g * (y - RP))) / g
		if cz <= l then break end
		cz -= l
		vy, y = (g * l - vy) * 0.42, RP
		if vy < 0.7 then vy, cz = 0, 0 end
	end
	return BRAMA * V3(HIT.X + 0.7 * wyjscie(udzial(0.3, 2.2, q), 2), max(RP, y + vy * cz - g / 2 * cz * cz), z)
end
local OBR = { { U15, 0 }, { U15 + 0.2, 4 }, { U2, 27 }, { U2 + 0.25, 29 }, { U2 + 1.8, 26 } }

---------------------------------------------------------------- iskry: numer, chwila i czas świata → położenie, wielkość
local function iskra(i, t, w)
	local a, b, c, e = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
	if i <= 30 then -- z każdego kopnięcia echa sześć iskier; wylatują i zastygają w powietrzu, a przed dwunastą wpadają w piłkę
		local d = t - (TK[(i - 1) // 6 + 1] or 0)
		if i > 24 then d = t - U1 end
		if d <= 0 or t > U15 then return nil end
		local f, h = (i + a) * 2.4, 0.15 + 0.85 * b
		local n = V3(cos(f) * (1 - 0.5 * h), h, sin(f) * (1 - 0.5 * h)).Unit
		local x = gladko(U1 - 0.05 + 0.2 * a, U15 - 0.02, t)
		return B0 + n * ((1.5 + 2.4 * c) * (1 - exp(-6 * d)) * (1 - x) + 0.6), (0.30 + 0.34 * e) * min(1, d * 14) * (1 - 0.6 * x), n
	end
	local function rzut(p0, v, d, zycie, wl, g)
		if d <= 0 or d >= zycie then return nil end
		local h = (1 - exp(-1.5 * d)) / 1.5
		local p = p0 + v * h - V3(0, g / 2 * d * d, 0)
		if p.Y < 0.06 then return nil end
		return p, wl * min(1, d * 16) * (1 - gladko(0.62 * zycie, zycie, d)), v * exp(-1.5 * d) - V3(0, g * d, 0)
	end
	if i <= 54 then -- dwunasta: wachlarz do przodu
		local n = (F * (0.35 + 0.9 * a) + Y * (0.15 + 0.95 * b) + R * (c - 0.45) * 1.3).Unit
		return rzut(B0 + n * 0.8, n * (12 + 20 * e), w - U15 - 0.04 * c, 0.6 + 0.7 * b, 0.42 + 0.40 * e, 9)
	elseif i <= 72 then -- gubi je piłka w locie
		local s = DT * (i - 54) / 19
		local z = if i % 2 == 0 then 1 else -1
		return rzut(tor(s), kierunek(s) * (4 + 6 * b) + Y * (2.2 + 3 * a) + R * (z * (2 + 4 * c)), w - kiedy(s), 0.7 + 0.6 * e, 0.34 + 0.34 * e, 6)
	end
	local f = c * TAU -- gol; żyją długo, więc przy drugim kliknięciu jeszcze wiszą w powietrzu
	local n = (BRAMA.ZVector * (0.5 + 0.8 * a) + X * (cos(f) * 0.95) + Y * (sin(f) * 0.8 + 0.45)).Unit
	return rzut(IMP + n, n * (8 + 15 * e), w - U2 - 0.06 * b, 1.6 + 1.6 * a, 0.36 + 0.42 * e, 5)
end
local NI = 104
local LISC = { S.E(RGB(246, 150, 54)), S.E(RGB(232, 112, 50)), S.E(RGB(250, 186, 80)), S.E(RGB(84, 168, 170)) } -- trzy jesienne barwy i jedna zatrzymana

---------------------------------------------------------------- echa: chwila pojawienia, przesunięcie, obrót wokół piłki
local ECHA = {
	{ -5.6, 0.9, -2.6, 14, 0 }, { -1.6, 5.2, -3.6, -8, 10 }, { 4.3, 4.6, -4.2, -24, -8 }, { 4.4, 0.4, -4.0, -12, 0 },
}
local function echoX(i) -- sztywne przestawienie całej pozy
	local d = ECHA[i]
	return CF(B0 + V3(d[1], d[2], d[3])) * CFrame.Angles(0, rad(d[4]), 0) * CFrame.fromAxisAngle(R, rad(d[5])) * CF(-B0)
end

---------------------------------------------------------------- pierścienie tunelu: droga po torze, promień, obroty na sekundę
local TUNEL = {}
for i = 1, 8 do TUNEL[i] = { s = 3.5 + (DT - 6.2) * (i - 1) / 7, r = mix(2.9, 2.0, (i - 1) / 7), o = (if i % 2 == 0 then -1 else 1) * (0.35 + 0.25 * los(i, 91)) } end
local OSIE = {} -- obręcze wokół zamrożonej piłki: oś i promień
for i = 1, 5 do OSIE[i] = { CFrame.Angles(los(i, 95) * 6, los(i, 96) * 6, i * 1.3), 1.32 + 0.17 * i, if i % 2 == 0 then 1 else -1 } end

---------------------------------------------------------------- budowa
local PROFIL = { bok = { -1, -0.45, 0, 0.45, 1 }, kr = { 0, 0.72, 1, 0.72, 0 }, mieszaj = 0.45 }
function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicZeroHour"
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
	s.swiat = Sceneria.nowa(tlo, B0)
	s.kot = Kot.nowy(dom, Kot.SKALA)
	s.kot:ustaw_miejsce(O, F, R)
	s.echa = {}
	local wzor = Kot.nowy(dom, Kot.SKALA, nil, true)
	for i = 1, #ECHA do
		s.echa[i] = if i == 1 then wzor else Kot.nowy(dom, Kot.SKALA, wzor, true)
		s.echa[i]:ustaw_miejsce(O, F, R)
	end
	s.bramka = Bramka.nowa(dom, BRAMA)
	s.pilka, s.szwy = siatka(S.pilka(false), "Pilka"), siatka(S.pilka(true), "PilkaSzwy")
	s.minutowa, s.godzinowa = siatka(S.wskazowka(false), "Wlocznia"), siatka(S.wskazowka(true), "WskazowkaGodzinowa")
	s.zegar = Zegar.nowy(dom, s.minutowa.m, s.godzinowa.m)
	local lu = S.luna()
	s.luny = { siatka(lu, "Luna1"), siatka(lu:Clone(), "Luna2"), siatka(lu:Clone(), "Luna3") } -- środek tarczy, gol, dwunasta
	s.podloga = siatka(S.tarczaPodlogi(), "TarczaPodlogi")
	local pier = S.pierscien(0.24, 0.10, true)
	s.tunel = {}
	for i = 1, #TUNEL do s.tunel[i] = siatka(if i == 1 then pier else pier:Clone(), "Pierscien" .. i) end
	local ob = S.obrecz(0.028)
	s.obrecze = {}
	for i = 1, 5 do s.obrecze[i] = siatka(if i == 1 then ob else ob:Clone(), "Obrecz" .. i) end
	local kop, wie = S.zegarek()
	s.zegarek, s.wieczko = siatka(kop, "Zegarek"), siatka(wie, "Wieczko")
	local fa = S.fala(0.06)
	s.fale = {}
	for i = 1, 8 do s.fale[i] = siatka(if i == 1 then fa else fa:Clone(), "Fala" .. i) end
	local ci = S.cien()
	s.cienie = { siatka(ci, "Cien1"), siatka(ci:Clone(), "Cien2"), siatka(ci:Clone(), "Cien3") }

	local li = S.lisc()
	s.liscie = {}
	for i = 1, 26 do s.liscie[i] = siatka(if i == 1 then li else li:Clone(), "Lisc" .. i) end
	local tu, sk = S.ptak()
	s.ptaki = {}
	for i = 1, 3 do s.ptaki[i] = { siatka(if i == 1 then tu else tu:Clone(), "Ptak" .. i), siatka(if i == 1 then sk else sk:Clone(), "SkrzydloP" .. i), siatka(sk:Clone(), "SkrzydloL" .. i) } end
	local wz = S.iskra()
	s.iskry = {}
	for i = 1, NI do s.iskry[i] = siatka(if i == 1 then wz else wz:Clone(), "Iskra" .. i) end

	-- języki światła. Zmieniona siatka wysyła się do karty graficznej w całości, więc osobno trzymamy to, co rusza się w innym czasie
	local ZL, JA, PO = S.E(RGB(238, 158, 44)), S.E(RGB(255, 240, 190)), S.E(RGB(255, 206, 110))
	local siec
	local function jezyki(n, pkt, a, b, koniec)
		local t = {}
		for i = 1, n do t[i] = siec:piorun(pkt, a, b, false, PROFIL, koniec) end
		return t
	end
	local function nowaSiec() siec = L.Siec.nowa(100, V3(0, 0, 2)) end
	nowaSiec() -- łańcuszek rusza się zawsze, więc jest sam
	s.lancuszek = siec:piorun(10, ZL, PO, false, PROFIL)
	siec:gotowe("Lancuszek", dom)
	nowaSiec()
	s.jLuk, s.jWir = jezyki(4, 14, ZL, JA), jezyki(6, 16, ZL, JA)
	siec:gotowe("SwiatloZamach", dom)
	nowaSiec()
	s.jOgon, s.jPed = jezyki(7, 20, ZL, JA, ZL), jezyki(16, 4, ZL, JA)
	s.jKop, s.jGol = jezyki(16, 5, ZL, JA), jezyki(18, 5, ZL, JA)
	siec:gotowe("SwiatloLot", dom)
	nowaSiec()
	s.jProm = jezyki(14, 5, PO, JA, PO)
	siec:gotowe("SwiatloTarcza", dom)
	nowaSiec()
	s.jSlad = jezyki(24, 8, ZL, JA)
	siec:gotowe("SwiatloSlady", dom)
	-- ślady lecą za kawałkami tarczy, najpierw za dużymi
	s.slad = {}
	for _, k in s.zegar.k do
		if k.rodzaj == "plyta" and #s.slad < 16 or k.rodzaj == "zebatka" then table.insert(s.slad, k) end
	end

	s.blask = {}
	for i, c in { RGB(255, 190, 80), RGB(255, 236, 190), RGB(255, 214, 130), RGB(255, 236, 190), RGB(255, 206, 110), RGB(255, 246, 220), RGB(255, 236, 190), RGB(255, 200, 100) } do
		s.blask[i] = Smuga.nowa(o, c, c, if i == 5 then -1 else 0.5, true, 1)
		s.blask[i].b.LightEmission = 0.35 -- na jasnym niebie samo dodawanie światła znika w bieli
	end
	s.lampy = {}
	for i = 1, 3 do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Range, l.Parent = RGB(255, 206, 120), false, 0, if i == 3 then 15 else 6, a
		s.lampy[i] = { a = a, l = l }
	end
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Parent = "BloomSzkicu", Lighting
	s.wstawka = Wstawka.nowa(dom, s.kot)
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
-- prosty promień światła: cienki na końcach
local function promien(j, n, A, kier, od, dl, szer, kr)
	if kr < 0.01 or dl < 0.05 then return j:schowaj() end
	local pkt = {}
	for q = 0, n do pkt[q] = A + kier * (od + dl * q / n) end
	j:pokaz(pkt, szer, function(s) return kr * min(1, 0.3 + s * 6), (1 - s) ^ 0.7 end)
end

---------------------------------------------------------------- jedna chwila
function Atak:ustaw(t, kamera)
	t = t % D
	local kcf = kamera or KAM
	self.wstawka:ustaw(t - (U1 - Wstawka.PEKA), kcf, TG) -- plansza leci równolegle z zamachem i pęka, gdy łapa dotyka piłki
	local prawo = kcf.RightVector
	L.kamera(kcf.Position)
	local w = swiat(t) -- czas świata: po drugim kliknięciu maleje
	local pr = if t < 6.4 then 1 else (swiat(t + 0.01) - swiat(t - 0.01)) / 0.02 -- jak szybko płynie i w którą stronę
	local wstecz = t > KLIK2 + 0.2
	local zn = if wstecz then -1 else 1
	local d1, d15, d2, d3 = t - U1, w - U15, w - U2, w - U3
	local p = pilka(w, t)
	local kon = 1 - gladko(9.45, 10.25, t) -- złoty zegar zwija się na końcu pętli
	local K = Kot.SKALA

	-- 0. ŚWIAT: fala od zegarka zabiera kolory, dwunasta je oddaje
	if t < KLIK or t > U15 + 1.3 then
		self.swiat:ustaw(-20, -20)
	else
		self.swiat:ustaw(Sceneria.DALEKO * udzial(KLIK, KLIK + 1.15, t) ^ 1.8, if t < U15 then -20 else Sceneria.DALEKO * udzial(U15, U15 + 1.2, t) ^ 1.5)
	end

	-- 1. KOTEK, ZEGAREK, ECHA
	self.kot:ustaw(t)
	do
		local lapa, bio = self.kot.lapa, self.kot.bio
		local hip = bio * CF(-0.62 * K, 0.10 * K, -0.42 * K)
		local dl = lapa * V3(0, -0.10 * K, -0.30 * K)
		local ku = ((kcf.Position - dl).Unit * 0.62 + (bio * V3(0, 2.4 * K, -0.4 * K) - dl).Unit * 0.38).Unit
		local wrece = CFrame.lookAlong(dl, -ku) * CF(0, 0.16 * K, 0)
		local schow = gladko(1.52, 1.92, t) * (1 - gladko(5.90, 6.35, t))
		local cf = wrece:Lerp(hip * CFrame.Angles(0, pi, 0), schow)
		local wst = max(1 - gladko(0, 0.10, abs(t - KLIK)), 1 - gladko(0, 0.12, abs(t - KLIK2))) -- wciśnięcie
		local d = K * mix(0.86, 0.46, schow) * (1 - 0.06 * wst)
		local otw = gladko(0.32, 0.56, t) * (1 - gladko(1.52, 1.70, t)) + gladko(6.35, 6.58, t) * (1 - gladko(9.80, 9.92, t))
		for i, x in { self.zegarek, self.wieczko } do
			x.m.Transparency = 0
			x.m.Size = x.b * d
			x.m.CFrame = if i == 1 then cf else cf * CF(0, 0.5 * d, 0.07 * d) * CFrame.Angles(-rad(128) * otw, 0, 0) * CF(0, -0.5 * d, 0)
		end
		local A, B = cf * V3(0, 0.74 * d, 0), bio * V3(-0.10 * K, 0.18 * K, -0.52 * K)
		local pkt = {}
		for q = 0, 10 do pkt[q] = A:Lerp(B, q / 10) - Y * (0.34 * K * sin(pi * q / 10) * (1 - 0.7 * schow)) end
		self.lancuszek:pokaz(pkt, 0.055 * K, function(x) return 1, 1 + 0.45 * sin(x * 60) end)
		self.sr = cf.Position
	end
	for i, e in self.echa do
		local x = t - TK[i]
		local zlacz = gladko(3.40 + 0.03 * i, 3.68, t)
		local kr = gladko(-0.22, -0.02, x) * (1 - gladko(0.55, 1, zlacz)) * 0.62 + 0.30 * exp(-14 * abs(x))
		if x < -0.24 or t > 3.72 then
			e:echo(0, nil, 0)
		else
			local kt = mix(2.72, 3.10, udzial(-0.24, 0.02, x)) + 0.05 * (1 - exp(-3 * max(0, x)))
			e:echo(mix(kt, Kot.czas(t), zlacz), echoX(i):Lerp(CFrame.identity, zlacz), kr)
		end
		local j = self.jLuk[i] -- łuk światła od łapy echa do piłki
		local y = (x + 0.03) / 0.50
		if y <= 0 or y >= 1 or x < -0.2 then
			j:schowaj()
		else
			local A, pkt = e.X * self.echa[i].stopa, {}
			local bok = (B0 - A):Cross(kcf.Position - B0).Unit * (if i % 2 == 0 then 1 else -1)
			local c0, c1 = gladko(0.35, 1, y), wyjscie(min(1, y * 2.6), 2)
			for q = 0, 14 do
				local s = mix(c0, c1, q / 14)
				pkt[q] = A:Lerp(B0, s) + bok * (1.1 * sin(pi * s))
			end
			j:pokaz(pkt, 0.30, function(s) return zanik(y, 0.5), 0.3 + 0.7 * s end)
		end
	end

	-- 2. PIŁKA, BRAMKA, cienie
	do
		local dr, zgn = 0, 1 -- drżenie i zgniot: tylko gdy czas biegnie do przodu
		if not wstecz then
			for i = 1, 4 do
				local e = t - TK[i]
				if e > 0 then dr += 0.09 * exp(-11 * e) * sin(52 * e + i) end
			end
			if d1 > 0 and t < U15 then dr += 0.035 * sin(t * 95) * gladko(0, 0.40, d1) end
			zgn = 1 - 0.30 * gladko(-0.03, 0.05, d1) * (1 - gladko(U15 - 0.02, U15 + 0.04, t)) + (if d15 > 0 then 0.34 * exp(-9 * d15) * min(1, d15 * 25) else 0) - (if d2 > 0 then 0.22 * exp(-10 * d2) else 0)
		end
		local kier = if d15 > 0 and d2 < 0 then kierunek(lot(w)) else F
		local os = CFrame.lookAlong(p + F * dr, kier)
		local obr = CFrame.fromAxisAngle(os:VectorToObjectSpace(R), -klucze(OBR, w, 2)) * CFrame.Angles(0.35, 0.5, 0.2)
		-- MeshPart skaluje się tylko w swoich osiach: zgniatamy, gdy piłka się nie obraca, a w locie wyciągamy wzdłuż najbliższej osi
		local a, b = self.pilka, self.szwy
		local prz = 1 / sqrt(zgn)
		local v = obr:VectorToObjectSpace(Vector3.zAxis)
		local sk = V3(mix(prz, zgn, v.X ^ 2), mix(prz, zgn, v.Y ^ 2), mix(prz, zgn, v.Z ^ 2))
		a.m.Transparency = 0
		a.m.Size, a.m.CFrame = a.b * sk * (2 * RP), os * obr
		local moc = 0
		for i = 1, 4 do moc += 0.2 * gladko(TK[i] - 0.02, TK[i] + 0.08, t) end
		moc += 0.2 * gladko(U1 - 0.02, U1 + 0.1, t)
		moc *= mix(1, 0.35, gladko(U2 + 0.3, U2 + 1.2, t) * (1 - gladko(7.3, 7.7, t))) * (1 - gladko(9.4, 10.1, t))
		if widac(b, moc * (0.88 + 0.12 * sin(t * 10))) then b.m.Size, b.m.CFrame = b.b * sk * (2.012 * RP), os * obr end
		local kx = O + F * Kot.przod(t)
		for i, d in { { V3(kx.X, 0, kx.Z), 2.5, 1 }, { V3(p.X, 0, p.Z), 1.55, exp(-0.30 * max(0, p.Y - RP)) }, { BRAMA * V3(0, 0, -1.6), 6.4, 0.55 } } do
			local k = self.cienie[i]
			if widac(k, d[3]) then
				k.m.Size = k.b * d[2] * V3(1.15, 1, if i == 3 then 0.55 else 0.8)
				k.m.CFrame = (if i == 3 then BRAMA.Rotation else CFrame.identity) + d[1] + V3(0, 0.030 + 0.002 * i, 0)
			end
		end
		self.bramka:ustaw(HIT, if d2 < 0 then 0 else klucze(UGI, w, 2), if d2 < 0 then 0 else 0.26 * min(1, d2 * 12) * exp(-2.0 * d2) * (1 - gladko(1.2, 1.6, d2)), d2 * 13)
		self.bramka:swiec(if d2 < 0 then 0 else 0.65 * gladko(0, 0.12, d2) * (1 - gladko(0.6, 1.5, d2)))
	end

	-- 3. ZEGAR NA POSADZCE i fale
	local kt = kat(t)
	do
		local jest = gladko(KLIK + 0.05, KLIK + 0.50, t) * (1 - gladko(U15 + 0.15, U15 + 0.75, t)) + gladko(8.75, 9.25, t) * kon
		local puls = 0
		for _, c in TK do
			if t > c then puls += exp(-7 * (t - c)) end
		end
		if t > 8 then puls = 0 end
		local k = self.podloga
		local r = RT * (0.35 + 0.65 * jest) * (1 + 0.025 * puls + 0.35 * gladko(U15, U15 + 0.75, t) * (1 - gladko(8, 8.1, t)))
		if widac(k, jest * (0.80 + 0.2 * min(1, puls))) then
			k.m.Size = k.b * r
			k.m.CFrame = CFrame.lookAlong(V3(B0.X, 0.055, B0.Z), F) * CFrame.Angles(0, 1.8 * (1 - jest) * (if t < 5 then 1 else -1), 0)
		end
		local g = self.godzinowa
		if jest < 0.05 then
			g.m.Transparency = 1
		else
			g.m.Transparency = 0
			g.m.Size = g.b * V3(1.25, 1, 1) * (2.7 * jest)
			g.m.CFrame = CFrame.lookAlong(V3(B0.X, 0.10, B0.Z), F) * CFrame.Angles(0, -rad(kt / 12 - 0.4), 0)
		end
		-- fale: klik, cztery tyknięcia, dwunasta, drugi klik, gol (ta ostatnia stoi w bramce)
		for i, f in self.fale do
			local kiedyT = ({ KLIK, TK[1], TK[2], TK[3], TK[4], U15, KLIK2, U2 })[i]
			local zy = ({ 1.0, 0.7, 0.7, 0.7, 0.7, 0.9, 1.1, 0.7 })[i]
			local y = ((if i == 8 then w else t) - kiedyT) / zy
			local R1 = ({ 17, RT, RT, RT, RT, 20, 15, 7.5 })[i]
			if widac(f, if y <= 0 or y >= 1 then 0 else min(1, y * 12) * (1 - gladko(0.35, 1, y)) * (if i == 8 then 0.8 else 0.9)) then
				local rr = R1 * (0.06 + 0.94 * wyjscie(y, 2.4))
				f.m.Size = f.b * V3(rr, 1, rr)
				if i == 8 then
					f.m.CFrame = BRAMA.Rotation * CFrame.Angles(pi / 2, 0, 0) + IMP
				else
					local sr = if i == 1 or i == 7 then self.sr else B0
					f.m.CFrame = CF(sr.X, 0.07 + 0.002 * i, sr.Z)
				end
			end
		end
	end

	-- 4. OBRĘCZE: jedna z każdego kopnięcia, krążą wokół piłki; o dwunastej wystrzeliwują razem z nią
	for i, k in self.obrecze do
		local c = if i <= 4 then TK[i] else U1 - 0.02
		local x = sprezyscie(udzial(c - 0.02, c + 0.30, t))
		local os = OSIE[i]
		local ob = os[1] * CFrame.Angles(0, os[3] * (1.6 * min(t, U15) + 2.4 * gladko(c, c + 0.5, t)), 0)
		local r = os[2] * (0.4 + 0.6 * x) * (1 - 0.26 * gladko(U1 - 0.02, U15, t) * (1 - gladko(9.1, 9.4, t)))
		local kr, poz = x * kon * (1 - gladko(9.5, 10.1, t)), p
		if d15 > 0 then
			local op = 0.055 * i
			local e = max(0, d15 - op)
			local s = lot(w - op)
			poz = tor(s)
			ob = ob:Lerp(CFrame.lookAlong(ZERO, kierunek(s)), gladko(0, 0.12, d15))
			r *= 1 + 1.1 * wyjscie(udzial(0, 0.75, e), 2)
			kr *= 1 - gladko(0.35, 0.85, e)
		end
		if widac(k, kr) then
			k.m.Size = k.b * V3(r, r, 1.2)
			k.m.CFrame = ob.Rotation + poz
		end
	end
	for i, j in self.jWir do -- energia zwija się w piłkę, gdy łapa już na niej leży
		local a, b = los(i, 21), los(i, 22)
		local y = (t - (U1 - 0.34 + 0.06 * i)) / 0.42
		if y <= 0 or y >= 1.5 then
			j:schowaj()
		else
			local o = CFrame.Angles(a * 6, b * 6, i)
			local function Q(q)
				q = math.clamp(q, 0, 1)
				local f, r = 5.2 * q, 0.75 + (2.9 + 0.9 * a) * (1 - q) ^ 1.3
				return p + o * V3(cos(f) * r, 0.5 * sin(3 * q), sin(f) * r)
			end
			local pkt = {}
			for q = 0, 16 do pkt[q] = Q(y - 0.5 * q / 16) end
			j:pokaz(pkt, 0.20, function(s)
				local q = y - 0.5 * s
				return if q <= 0 or q >= 1 then 0 else min(1, q * 7) * min(1, (1 - q) * 9), 1 - 0.7 * s end)
		end
	end

	-- 5. TUNEL ZEGARÓW: czeka na piłkę, rozbłyska i rozchodzi się, gdy przez niego przelatuje
	for i, k in self.tunel do
		local d = TUNEL[i]
		local x = sprezyscie(udzial(3.18 + 0.06 * i, 3.52 + 0.06 * i, t)) * (1 - gladko(9.25, 9.8, t))
		local e = w - kiedy(d.s) + 0.03
		local kr = min(1, x) * (1 - gladko(0.10, 0.62, e))
		if widac(k, kr * (if e > 0 then 1 else 0.90)) then
			local r = d.r * max(0.02, x) * (1 + (if e > 0 then 0.60 * wyjscie(udzial(0, 0.62, e), 2.5) else 0))
			k.m.Size = k.b * V3(r, r, 1.6)
			k.m.CFrame = CFrame.lookAlong(tor(d.s), kierunek(d.s)) * CFrame.Angles(0, 0, d.o * t * 2 + 2.2 * (1 - x) + (if e > 0 then d.o * 6 * e else 0))
			k.m.Color = RGB(214, 206, 200):Lerp(RGB(255, 255, 255), exp(-8 * abs(e)))
		end
	end

	-- 6. WŁÓCZNIA ze wskazówki
	do
		local cz, kier, dl = wlocznia(w)
		local jest = gladko(KLIK + 0.15, KLIK + 0.55, t) * (1 - gladko(9.75, 10.25, t))
		local k = self.minutowa
		if jest < 0.03 then
			k.m.Transparency = 1
		else
			k.m.Transparency = 0
			k.m.Size = k.b * V3(mix(1.2, 2.0, gladko(0.05, 0.6, d15)), mix(1, 2.2, gladko(0.05, 0.6, d15)), 1) * (dl * jest)
			if d15 <= 0 then
				k.m.CFrame = CFrame.lookAlong(V3(B0.X, 0.12, B0.Z), F) * CFrame.Angles(0, -rad(kt), 0)
			else
				local dr = if d3 > 0 and not wstecz then rad(2.2) * exp(-6 * d3) * sin(44 * d3) else 0
				k.m.CFrame = CFrame.lookAlong(cz - kier * dl, kier, Y:Lerp((kcf.Position - cz).Unit, gladko(0, 0.30, d15))) * CFrame.Angles(dr, 0, 0) -- płasko do kamery
			end
		end
	end

	-- 7. PIŁKA W LOCIE: smugi splecione wokół toru; w cofaniu ciągną się z drugiej strony
	do
		local sB = lot(w)
		local leci = if d15 > 0 and d2 < 0.35 then min(1, abs(pr)) else 0
		for i, j in self.jOgon do
			local a, b = los(i, 31), los(i, 32)
			local dl = (4.5 + 6.5 * a) * min(1, d15 * 5) * min(1, max(0.2, (DT - sB) / 4 + 0.4))
			local kr = leci * (1 - gladko(0, 0.32, d2)) * (if i <= 2 then 1 else 0.85)
			if kr < 0.01 or dl < 0.1 then
				j:schowaj()
				continue
			end
			local pkt = {}
			for q = 0, 20 do
				local s = sB - zn * (0.2 + dl * q / 20)
				local pp, ki = tor(math.clamp(s, 0, DT)), kierunek(math.clamp(s, 0.6, DT - 0.6))
				local f = i / 7 * TAU + s * 0.55
				local r = (if i <= 2 then 0.12 else 0.62 + 0.42 * b) * min(1, 0.55 + q / 12)
				local u = ki:Cross(Y).Unit
				pkt[q] = pp + u * (cos(f) * r) + u:Cross(ki) * (sin(f) * r)
			end
			j:pokaz(pkt, if i <= 2 then 0.62 else 0.15 + 0.13 * b, function(s)
				local ss = sB - zn * dl * s
				return kr * (1 - s) ^ 0.6 * (if ss < 0 or ss > DT then 0 else 1), 1 - 0.75 * s end)
		end
		for i, j in self.jKop do -- dwunasta: gwiazda promieni w poprzek strzału
			local a, b = los(i, 41), los(i, 42)
			local y = (d15 - 0.02 * a) / (0.34 + 0.22 * b)
			if y <= 0 or y >= 1 or wstecz then
				j:schowaj()
			else
				local f = (i + 0.6 * a) / 16 * TAU
				local kier = (R * cos(f) + Y * sin(f) + F * (0.35 + 0.6 * b)).Unit -- do przodu, żeby nie zasłaniały twarzy
				promien(j, 5, B0, kier, 0.7 + 3.4 * wyjscie(y, 2), (1.6 + 3.2 * b) * sin(pi * min(1, y * 1.1 + 0.08)), 0.18 + 0.16 * a, zanik(y, 0.4))
			end
		end
		for i, j in self.jPed do -- linie pędu nad posadzką, równolegle do strzału
			local a, b, c = los(i, 45), los(i, 46), los(i, 47)
			local y = (d15 - 0.05 - 0.55 * a) / 0.50
			if y <= 0 or y >= 1 or wstecz then
				j:schowaj()
			else
				local A = B0 * V3(1, 0, 1) + F * (1.5 + 20 * y + 3 * b) + R * (-4.5 + 9.5 * c) + Y * (0.15 + 5.2 * b * b)
				promien(j, 4, A, -F, 0, min(1.5 + 20 * y, 4 + 5 * a), 0.07 + 0.09 * b, sin(pi * y) ^ 0.7 * 0.9)
			end
		end
		for i, j in self.jGol do
			local a, b = los(i, 51), los(i, 52)
			local y = (d2 - 0.04 * a) / (0.42 + 0.30 * b)
			if y <= 0 or y >= 1 then
				j:schowaj()
			else
				local f = (i + 0.6 * a) / 18 * TAU
				local kier = (BRAMA.XVector * cos(f) + Y * sin(f) + BRAMA.ZVector * (0.35 + 0.5 * b)).Unit
				promien(j, 5, IMP, kier, 0.8 + 3.6 * wyjscie(y, 2.4), (2.0 + 4.2 * b) * sin(pi * min(1, y * 1.1 + 0.08)), 0.22 + 0.20 * a, zanik(y, 0.4))
			end
		end
	end

	-- 8. WIELKA TARCZA: pęka od włóczni, stoi w powietrzu, składa się z powrotem
	do
		self.zegar:ustaw(d3, gladko(2.80, 3.50, t) * (1 - gladko(9.40, 10.25, t)), kt, kt / 12 - 0.4, t)
		local C0 = Zegar.C
		local ku = (kcf.Position - C0).Unit
		local u, v = Zegar.CFR.XVector, Y
		for i, j in self.jProm do
			local a, b = los(i, 61), los(i, 62)
			local kr = if d3 <= 0 then 0 else gladko(0, 0.10, d3) * mix(0.12, 0.95, exp(-2.6 * d3)) * (0.75 + 0.25 * sin(3 * w + i))
			if kr < 0.02 then
				j:schowaj()
			else
				local f = (i + 0.7 * a) / 14 * TAU + 0.10 * d3
				local kier = u * cos(f) + v * sin(f)
				local dl = (7 + 9 * b) * wyjscie(udzial(0, 0.45, d3), 3)
				local pkt = {}
				for q = 0, 5 do pkt[q] = C0 + ku * 0.9 + kier * (0.6 + dl * q / 5) end
				j:pokaz(pkt, 1.1 + 0.9 * a, function(s) return kr * (1 - s) ^ 1.2, 0.25 + 1.2 * s end)
			end
		end
		for i, j in self.jSlad do -- złote ślady za kawałkami; kierunek zależy od biegu czasu
			local k = self.slad[i]
			local kr = if d3 <= k.op + 0.02 then 0 else min(1, abs(pr) * 1.3) * (if wstecz then 0.95 else 0.75 * (1 - gladko(0.5, 1.1, d3)))
			if kr < 0.02 then
				j:schowaj()
			else
				local pkt = {}
				for q = 0, 8 do pkt[q] = Zegar.miejsce(k, max(0, d3 - zn * (if wstecz then 0.62 else 0.30) * min(1, abs(pr)) * q / 8)) - ku * 0.3 end
				j:pokaz(pkt, 0.24, function(s) return kr * (1 - s) ^ 0.7, 1 - 0.6 * s end)
			end
		end
	end

	-- 9. ISKRY, LIŚCIE, PTAKI
	for i, k in self.iskry do
		local q, wl, v = iskra(i, t, w)
		if not q or wl < 0.02 then
			k.m.Transparency = 1
		else
			local sz = v.Magnitude
			k.m.Transparency = 0
			k.m.Size = V3(k.b.X * wl, k.b.Y * wl * (0.8 + 0.09 * min(22, sz)), k.b.Z * wl)
			k.m.CFrame = wzdluz(q, if sz > 0.05 then v.Unit else Y)
		end
	end
	local wi = wiatr(t)
	for i, k in self.liscie do
		local a, b, c, e = los(i, 71), los(i, 72), los(i, 73), los(i, 74)
		local q = V3(-15 + 27 * (i - 0.5 + 0.7 * (a - 0.5)) / 26, 1.1 + 9.4 * b, -9 + 10.5 * c) + V3(1.5 + 1.3 * e, -0.45 - 0.35 * a, 0.5 * (b - 0.5)) * wi
			+ V3(0.35 * sin(wi * 2.1 + a * 9), 0.30 * sin(wi * 2.7 + b * 9), 0)
		k.m.Transparency = 0
		k.m.Size = k.b * (0.80 + 0.50 * c)
		k.m.CFrame = CF(q) * CFrame.Angles(a * 6 + wi * (1.2 + 1.6 * b), b * 6 + wi * (c - 0.5) * 4, c * 6 + wi * 1.4)
		k.m.Color = LISC[i % 3 + 1]:Lerp(LISC[4], self.swiat:stan(q))
	end
	for i, k in self.ptaki do
		local d = ({ { -12.5, 9.4, -8, 3.0, 0.45, 1.5 }, { -8.4, 11.6, -12, 3.3, 0.2, 1.7 }, { -2.6, 10.2, -10, 2.8, 0.6, 1.35 } })[i]
		local v = V3(d[4], d[5], -0.5)
		local q = V3(d[1], d[2] + 0.22 * sin(wi * 7 + i), d[3]) + v * wi
		local cf = CFrame.lookAlong(q, v)
		local al = rad(12 + 46 * sin(wi * 13 + i * 1.9))
		local kol = RGB(255, 250, 244):Lerp(RGB(150, 204, 204), self.swiat:stan(q))
		for h, x in k do
			x.m.Transparency, x.m.Color = 0, kol
			x.m.Size = x.b * d[6]
			x.m.CFrame = if h == 1 then cf elseif h == 2 then cf * CF(0.08 * d[6], 0.05 * d[6], 0) * CFrame.Angles(0, 0, al) else cf * CF(-0.08 * d[6], 0.05 * d[6], 0) * CFrame.Angles(0, 0, pi - al)
		end
	end

	-- 10. POŚWIATY, ŚWIATŁO, BLOOM
	local Q = self.blask
	local ku = (kcf.Position - p).Unit
	local function wyb(d, g) return if d < -0.05 then 0 elseif d < 0 then gladko(-0.05, 0, d) else exp(-d * g) end
	local w1, w15, w2, w3 = wyb(d1, 9), wyb(t - U15, 7), wyb(d2, 7), wyb(d3, 4)
	local lec = if d15 > 0 and d2 < 0.5 then 1 - gladko(0, 0.5, d2) else 0
	local moc = gladko(TK[1], U1, t) * (1 - gladko(U2, U2 + 0.6, t))
	Q[1]:dysk(p - ku * 0.9, prawo, 1.9 + 0.12 * sin(t * 6), max(0.55 * moc, 0.6 * lec * kon))
	Q[2]:dysk(B0 + ku * 1.0, prawo, 0.8 + 1.0 * w1, if t < 6 then 0.8 * w1 else 0)
	Q[3]:dysk(B0 + F * 0.4 + ku * 1.2, prawo, 1.2 + 3.4 * w15, if t < 6 then 0.95 * w15 else 0)
	Q[4]:dysk(IMP + (kcf.Position - IMP).Unit * 1.6, prawo, 1.2 + 3.2 * w2, 0.90 * w2)
	local kz = (kcf.Position - Zegar.C).Unit
	Q[5]:dysk(Zegar.C - kz * 1.2, prawo, 6.5 + 3 * w3, if d3 > 0 then 0.60 + 0.40 * w3 else 0) -- światło ze środka pękniętej tarczy
	Q[6]:dysk(Zegar.C + kz * 1.8, prawo, 2.4 + 5.6 * w3, if d3 > 0 then 0.35 + 0.65 * w3 else w3)
	for i, k in self.luny do
		local d = ({ { Zegar.C - kz * 0.9, if d3 > 0 then 6.5 + 5.5 * w3 + 0.3 * sin(w * 5) else 0, if d3 > 0 then min(1, d3 * 14) * (0.62 + 0.38 * w3) else 0 },
			{ IMP + (kcf.Position - IMP).Unit * 1.2, 1.4 + 3.4 * w2, if d2 > 0 then w2 else 0 },
			{ B0 + F * 0.6 + (kcf.Position - B0).Unit * 0.4, 1.2 + 3.2 * w15, if t < 6 and t > U15 then w15 else 0 } })[i]
		if widac(k, d[3]) then
			k.m.Size = k.b * V3(d[2], d[2], 1)
			k.m.CFrame = CFrame.lookAlong(d[1], -(kcf.Position - d[1]).Unit)
		end
	end
	local kl = max(wyb(t - KLIK, 5), wyb(t - KLIK2, 5))
	local sr = self.sr + (kcf.Position - self.sr).Unit * 0.7
	Q[7]:dysk(sr, prawo, 0.5 + 1.3 * kl, 0.95 * kl)
	Q[8]:dysk(sr, prawo, 1.0 + 2.6 * (1 - kl), 0.5 * kl)
	self.lampy[1].a.CFrame, self.lampy[1].l.Brightness = CF(p + V3(0, 0.3, 1.8)), 0.32 * max(moc, lec)
	self.lampy[2].a.CFrame, self.lampy[2].l.Brightness = CF(IMP + BRAMA.ZVector * 3), 1.3 * w2
	self.lampy[3].a.CFrame, self.lampy[3].l.Brightness = CF(Zegar.C + kz * 6), 1.0 * w3 + 1.9 * gladko(2.8, 3.5, t) * (1 - gladko(9.4, 10.2, t))
	local sila = max(w1 * 0.6, if t < 6 then w15 else 0, w2, w3, 0.35 * lec, 0.5 * kl)
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.07 + 0.17 * sila, 16 + 8 * sila, 1.9
end

-- Kamera stoi; drga przy kliknięciach, dwunastej i golu, podjeżdża do zamrożonej piłki, a potem leci za strzałem. Działa tylko w Play.
local function drgania(t)
	local x, y = 0, 0
	for _, d in { { KLIK, 0.06 }, { TK[1], 0.04 }, { TK[2], 0.05 }, { TK[3], 0.06 }, { TK[4], 0.08 }, { U15, 0.24 }, { U2, 0.34 }, { KLIK2, 0.08 } } do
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
	local bl = gladko(U1 - 0.05, U15 - 0.02, t) * (1 - gladko(U15 + 0.02, U15 + 0.55, t))
	local dj = gladko(U15 + 0.05, U2 + 0.15, t) * (1 - gladko(7.2, 9.2, t))
	workspace.CurrentCamera.CFrame = CFrame.lookAt(Atak.KAMERA[1] + V3(-0.9, -0.2, -1.8) * bl + V3(1.3, 0.5, -1.6) * dj, Atak.KAMERA[2] + V3(-0.9, -0.2, 0) * bl + V3(1.5, 0.7, 0) * dj)
		* CF(x, y, 0) * CFrame.Angles(0, 0, 0.012 * x)
end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
