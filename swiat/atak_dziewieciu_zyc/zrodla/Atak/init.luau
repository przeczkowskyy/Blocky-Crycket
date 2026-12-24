--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): „Nine Lives” według arkusza z 24.12.2026 (../../arkusz.jpg, sześć kadrów). Kopie Crycket w szaliku taty.
-- Dziewięć ognistych żyć krąży → wpadają w piłkę (obok plansza z nazwą) → kopnięcie → kometa z dziewięcioma ogonami
-- → wielka ognista łapa wbija piłkę w bramkę → odcisk łapy nad bramką → życia wracają do kota.
-- Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera. Nie ma emiterów.
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local S = require(script.Siatki)
local Kot = require(script.Kot)
local Bramka = require(script.Bramka)
local Wstawka = require(script.Wstawka)
local Sceneria = require(script.Sceneria)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Wstega, Smuga = L.Wstega, L.Smuga

local Atak = {}
Atak.__index = Atak
Atak.DLUGOSC = 9.8
Atak.NAZWA, Atak.KOLEJNOSC = "Nine Lives", 7 -- przycisk w odtwarzaczu
Atak.KAMERA = { Vector3.new(1.0, 5.6, 24.5), Vector3.new(1.4, 5.1, 0), 43 }

local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, max, min, exp, pi, sqrt, rad = math.sin, math.cos, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad
local TAU, D = 2 * pi, Atak.DLUGOSC
local X, Y, Z, ZERO = Vector3.xAxis, Vector3.yAxis, Vector3.zAxis, Vector3.zero
local K = { -- barwy wstęg i smug (świecą dodawaniem)
	biel = RGB(255, 246, 214), krem = RGB(255, 226, 140), zloto = RGB(255, 184, 70), pomar = RGB(255, 116, 34), czerw = RGB(240, 54, 30), karmin = RGB(206, 24, 60), mag = RGB(196, 26, 84),
}
local N9 = 9
local U1, U2 = 3.6, 5.1 -- kopnięcie i gol
local LP = 4.40 -- z komety zaczyna wyrastać łapa
local RP = 0.90 -- promień piłki
local B0 = V3(-5.2, RP + 0.12, 3.2)
local BRAMA = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Y)
local HIT = V3(0.3, 3.9, Bramka.tyl(3.9))
local T = BRAMA * (HIT + V3(0, 0, RP))
local F = V3(T.X - B0.X, 0, T.Z - B0.Z).Unit -- kierunek strzału
local R = V3(-F.Z, 0, F.X)
local O = V3(B0.X, 0, B0.Z) - R * (0.3 * Kot.SKALA) -- prawa łapa trafia w środek piłki
local IMP = BRAMA * V3(HIT.X, HIT.Y + 0.3, 0.4) -- środek uderzenia łapy
local ODC = BRAMA * V3(-0.8, 11.9, 2.0) -- odcisk łapy nad bramką
local KAM = CFrame.lookAt(Atak.KAMERA[1], Atak.KAMERA[2])
local TG = math.tan(rad(Atak.KAMERA[3] / 2))

---------------------------------------------------------------- tor piłki
local C1, C2 = B0 + F * 6 + V3(0, 5.4, 0) + R * 1.6, T - F * 6 + V3(0, 3.6, 0) + R * 1.2
local function tor(x)
	local q = 1 - x
	return B0 * (q * q * q) + C1 * (3 * q * q * x) + C2 * (3 * q * x * x) + T * (x * x * x)
end
local function kierunek(x) return (tor(min(1, x + 0.01)) - tor(max(0, x - 0.01))).Unit end
local function lot(t)
	local x = udzial(U1, U2, t)
	return mix(x, 0.5 + 0.5 * (2 * x - 1) ^ 3, 0.24)
end
local UGI = { { U2, 0 }, { U2 + 0.10, 1.35 }, { U2 + 0.26, 1.75 }, { U2 + 0.56, 0.10 }, { U2 + 0.84, 0.22 }, { U2 + 1.20, 0 } }
local function pilka(t)
	if t <= U1 then
		return V3(B0.X, mix(RP, B0.Y, gladko(1.4, 3.0, t)), B0.Z)
	elseif t <= U2 then
		return tor(lot(t))
	elseif t < 8.45 then -- siatka łapie piłkę, potem opad i dwa niskie odbicia
		local q = t - U2
		local w = klucze(UGI, min(t, U2 + 0.26), 2)
		local z = HIT.Z + RP - w + 1.7 * wyjscie(udzial(0.26, 1.5, q), 2)
		local y, vy, g, cz = HIT.Y, 0, 17, max(0, q - 0.24)
		for _ = 1, 4 do
			local l = (vy + sqrt(vy * vy + 2 * g * (y - RP))) / g
			if cz <= l then break end
			cz -= l
			vy, y = (g * l - vy) * 0.42, RP
			if vy < 0.7 then vy, cz = 0, 0 end
		end
		return BRAMA * V3(HIT.X + 0.7 * wyjscie(udzial(0.3, 2.2, q), 2), max(RP, y + vy * cz - g / 2 * cz * cz), z)
	end
	return V3(B0.X, RP, B0.Z)
end
local OBR = { { 0, 0 }, { 1.4, 0 }, { 3.2, 0.8 }, { U1, 1.1 }, { U1 + 0.25, 6 }, { U2, 24 }, { U2 + 0.25, 26 }, { U2 + 1.4, 24 }, { U2 + 2.4, 8 * pi }, { D, 8 * pi } }
local function rozmiar(t) return (1 - gladko(7.95, 8.3, t)) + sprezyscie(udzial(8.6, 9.1, t)) end

---------------------------------------------------------------- dziewięć żyć: jeden tor od orbity do ogona komety i z powrotem
local function T1(i) return 1.72 + 0.075 * i end -- rusza do piłki
local WPAD = 0.86 -- tyle leci
local function T2(i) return U2 + 2.05 + 0.075 * i end -- wychodzi z odcisku i wraca do kota
local function orbita(i, t)
	local a = i / N9 * TAU + 3 * TAU * t / D
	local c = O + F * Kot.przod(t) + V3(0, 3.35 + 0.16 * sin(TAU * t / D * 5 + i * 2.1), 0)
	return c + X * (3.65 * cos(a)) + (Y * 0.74 - Z * 0.67) * (3.9 * sin(a))
end
local LAPA = S.PALCE
local function miejsceOdcisku(i) -- życie rodzi się w jednej z pięciu poduszek
	local k = i % 5
	if k == 0 then return V3(0, -0.2, 0.3) end
	return V3(LAPA[k][1], LAPA[k][2], 0.3)
end
local ODC_CF = CFrame.lookAt(ODC, KAM.Position) * CFrame.Angles(0, pi, 0) * CFrame.Angles(0, 0, rad(7))
local ODC_SK = 3.5
local function duch(i, t)
	t %= D
	local a = T1(i)
	if t < a then return orbita(i, t) end
	if t < U1 then
		local x = udzial(a, a + WPAD, t)
		local u = x ^ 1.35
		local f = i / N9 * TAU * 2 + 5.4 * u
		local r = 2.5 * (1 - u) ^ 0.75
		local sp = pilka(t) + V3(cos(f) * r, 6.4 * (1 - u) ^ 1.25, sin(f) * r)
		return orbita(i, t):Lerp(sp, gladko(a, a + 0.48, t))
	elseif t < U2 then
		return tor(lot(t))
	end
	local b = T2(i)
	local zr = ODC_CF * (miejsceOdcisku(i) * ODC_SK)
	if t < b then return T:Lerp(zr, gladko(U2 + 0.7, U2 + 1.5, t)) end
	local w = gladko(b, b + 1.25, t)
	return zr:Lerp(orbita(i, t), w) + V3(0, 1.9 * sin(pi * w), 3.0 * sin(pi * w))
end
local function duchSkala(i, t)
	local a, b = T1(i), T2(i)
	if t < U1 then return mix(1, 0.62, gladko(a, a + WPAD, t)) * (1 - gladko(a + WPAD - 0.16, a + WPAD, t)) end
	return sprezyscie(udzial(b, b + 0.45, t))
end
local function moc(t) -- ile żyć jest już w piłce, 0–1
	local m = 0
	for i = 1, N9 do m += gladko(T1(i) + WPAD - 0.14, T1(i) + WPAD + 0.06, t) / N9 end
	return m
end

---------------------------------------------------------------- wielka łapa
local ZAMACH = { { LP, 34 }, { LP + 0.36, 58 }, { U2, -8 }, { U2 + 0.12, -17 }, { U2 + 0.45, -9 }, { U2 + 1.2, -5 } }
local LSK = 4.7
local function lapaCF(t)
	local p = if t < U2 then tor(lot(t)) else T
	local ku = ((KAM.Position - p) * V3(1, 0, 1)).Unit
	local n = (ku * 0.86 + F * 0.42 + V3(0, 0.10, 0)).Unit
	local c = (p - F * 1.7 + V3(0, 0.5, 0) - ku * 1.5):Lerp(IMP - F * 0.8 + V3(0, 0.4, 0), gladko(LP + 0.2, U2, t))
	local pr = Y:Cross(n).Unit
	local cf = CFrame.fromMatrix(c, pr, n:Cross(pr), n) * CFrame.Angles(0, 0, rad(klucze(ZAMACH, t, 2)))
	local d = t - U2
	local sk = LSK * sprezyscie(udzial(LP, LP + 0.46, t)) * (1 + (if d > 0 then 0.12 * exp(-7 * d) * sin(26 * d) else 0))
	return cf, sk
end

---------------------------------------------------------------- budowa
local PROFIL = { bok = { -1, -0.52, 0, 0.52, 1 }, kr = { 0, 0.52, 0.92, 0.52, 0 }, mieszaj = 0.45 }
local TASMA = { bok = { -1, -0.62, 0, 0.62, 1 }, kr = { 0, 0.78, 0.96, 0.78, 0 }, mieszaj = 0.30 }
function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicNineLives"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, dom
	local function siatka(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		return { m = m, b = m.Size }
	end
	local function kopie(wz, nazwa, n)
		local t = {}
		for i = 1, n do t[i] = siatka(wz:Clone(), nazwa .. i) end
		wz:Destroy()
		return t
	end
	s.kot = Kot.nowy(dom, Kot.SKALA)
	s.kot:ustaw_miejsce(O, F, R)
	s.bramka = Bramka.nowa(dom, BRAMA)
	for _, r in s.bramka.slupki do -- odbicie bramki w posadzce
		local m = r.p:Clone()
		m.Name, m.CFrame, m.Parent = "BramkaOdbicie", Sceneria.odbij(r.p.CFrame), dom
	end
	s.pilka = siatka(S.pilka(), "Pilka")

	s.duchy = kopie(S.duch(), "Duch", N9)
	-- wstęga każdego życia: na orbicie jego ślad, w locie jeden z dziewięciu ogonów
	s.ogony = {}
	for i = 1, N9 do
		local c = ({ K.pomar, K.czerw, K.karmin })[i % 3 + 1]
		s.ogony[i] = Wstega.nowa(o, 11, {
			{ w = 3.6, k0 = c, k1 = K.mag, a = 0.62, z = -0.4, le = 0.55 },
			{ w = 1.9, k0 = K.zloto, k1 = c, a = 0.85, z = -0.2, le = 0.6 },
			{ w = 0.42, k0 = K.krem, k1 = K.pomar, a = 0.95, j = 1.2, le = 0.8 },
		})
	end

	-- pieczęć
	s.pKrag = siatka(S.kragPieczeci(), "PieczecKrag")
	s.pLapa = { [0] = siatka(S.odcisk(0), "PieczecPoduszka") }
	for i, m in kopie(S.odcisk(1), "PieczecPalec", 4) do s.pLapa[i] = m end
	s.pZar = kopie(S.odcisk(1), "PieczecZycie", N9)

	-- łapa
	s.dlon, s.podu = siatka(S.dlon(), "LapaDlon"), siatka(S.poduszka(), "LapaPoduszka")
	s.palce, s.opus = kopie(S.palec(), "LapaPalec", 4), {}
	for i = 1, 4 do s.opus[i] = siatka(S.opuszek(i), "LapaOpuszek" .. i) end

	-- płomienie
	local siec = L.Siec.nowa(100, V3(0, 0, -60)) -- środek daleko: płomienie rysują się przed łapą, czyli za nią
	local function jezyki(n, tab)
		local t = {}
		for i = 1, n do
			local b = tab[i % #tab + 1]
			t[i] = siec:piorun(8, S.E(b[1]), S.E(b[2]), false, PROFIL)
		end
		return t
	end
	local OG = { { K.czerw, K.zloto }, { K.karmin, K.pomar }, { K.pomar, K.krem }, { K.mag, K.czerw } }
	s.jPil, s.jLap, s.jWyb, s.jOdc = jezyki(12, OG), jezyki(26, OG), jezyki(18, OG), jezyki(20, OG)
	siec:gotowe("Ogien", dom)
	local siecT = L.Siec.nowa(100, V3(0, 0, -66)) -- płomienne taśmy dziewięciu ogonów
	s.tasmy = {}
	for i = 1, N9 do
		local b = ({ { K.pomar, K.krem }, { K.czerw, K.zloto }, { RGB(255, 90, 30), RGB(255, 200, 90) } })[i % 3 + 1]
		s.tasmy[i] = siecT:piorun(18, S.E(b[1]), S.E(b[2]), false, TASMA, S.E(RGB(206, 28, 62)))
		s.tasmy[i].pelny = true
	end
	siecT:gotowe("Tasmy", dom)

	s.luki = {}
	for i = 1, 4 do s.luki[i] = siatka(S.luk(i), "Luk" .. i) end
	s.fale, s.plask = {}, {}
	local fw = S.falaOgnia()
	for i = 1, 4 do s.fale[i], s.plask[i] = siatka(fw:Clone(), "Fala" .. i), siatka(fw:Clone(), "Plask" .. i) end
	fw:Destroy()
	s.plamy = kopie(S.plama(), "Plama", 3)
	s.chm = { siatka(S.chmura(200, 1), "Chmura1"), siatka(S.chmura(200, 2), "Chmura2") }
	local wz = { S.krysztal(1), S.krysztal(2), S.krysztal(3) }
	s.zar, s.tlo = {}, {}
	for i = 1, 30 do s.zar[i] = siatka(wz[i % 3 + 1]:Clone(), "Zar" .. i) end
	for i = 1, 18 do s.tlo[i] = siatka(wz[i % 3 + 1]:Clone(), "ZarTla" .. i) end
	for _, w in wz do w:Destroy() end

	s.noga = Wstega.nowa(o, 12, { { w = 3.6, k0 = K.czerw, k1 = K.karmin, a = 0.5, z = -0.3 }, { w = 1.8, k0 = K.zloto, k1 = K.pomar, a = 0.7 }, { w = 0.7, k0 = K.biel, k1 = K.krem, a = 1, z = 0.2, j = 1.3 } })
	s.blask = {}
	for i, c in { K.krem, K.pomar, K.czerw, K.krem, K.pomar, K.czerw, K.zloto } do s.blask[i] = Smuga.nowa(o, c, c, 0.5, true, 1.1) end
	s.blaskD = {}
	for i = 1, N9 do s.blaskD[i] = Smuga.nowa(o, K.pomar, K.pomar, -0.3, true, 1) end
	s.iskry = {}
	for i = 1, 120 do s.iskry[i] = Smuga.nowa(o, K.biel, ({ K.zloto, K.pomar, K.krem, K.czerw })[i % 4 + 1], 0.1, false, 1.4) end
	s.swiatla = {}
	for i = 1, 3 do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Parent = RGB(255, 150, 70), false, 0, a
		s.swiatla[i] = { a = a, l = l }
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
local function wKadrze(cf) -- okruch lecący ku widzowi nie wypada za dolny brzeg: od 60% wysokości miękko zwalnia
	local q = KAM:PointToObjectSpace(cf.Position)
	local g = -q.Z * TG
	if q.Y > -0.6 * g then return cf end
	return CF(KAM:PointToWorldSpace(V3(q.X, -g * (0.6 + 0.16 * (1 - exp(-(-q.Y / g - 0.6) / 0.16))), q.Z))) * cf.Rotation
end
local function okruch(x, cf, dl, gr) -- rośnie i maleje, nigdy nie blednie
	if dl < 0.02 then
		x.m.Transparency = 1
		return
	end
	x.m.Transparency = 0.02
	x.m.Size, x.m.CFrame = V3(x.b.X * gr, x.b.Y * dl, x.b.Z * gr), wKadrze(cf)
end
local function wzdluz(p, kier) return CF(p) * CFrame.fromRotationBetweenVectors(Y, kier) end
local function zanik(y, a) return min(1, y * 14) * (1 - gladko(a, 1, y)) end
-- język ognia: fala biegnie od podstawy ku czubkowi
local function jezyk(j, A, kier, dl, szer, kr, faza, t, ku)
	if kr < 0.01 or dl < 0.05 then return j:schowaj() end
	local u = kier:Cross(ku)
	u = if u.Magnitude > 0.05 then u.Unit else X
	local pkt = {}
	for q = 0, 8 do
		local s = q / 8
		pkt[q] = A + kier * (dl * s) + u * (dl * 0.17 * s ^ 0.9 * sin(5.0 * s - t * 9.5 + faza)) + Y * (dl * 0.12 * s * s)
	end
	j:pokaz(pkt, szer, function(s) return kr * (1 - s) ^ 0.7 * min(1, 0.35 + s * 5), (1 - s) ^ 0.6 * (0.75 + 0.45 * sin(pi * min(1, s * 1.6))) end)
end

---------------------------------------------------------------- jedna chwila
function Atak:ustaw(t, kamera)
	t = t % D
	local kcf = kamera or KAM
	self.wstawka:ustaw(t - (U1 - Wstawka.PEKA), kcf, TG) -- plansza leci równolegle z zamachem i pęka w chwili kopnięcia
	local prawo = kcf.RightVector
	L.kamera(kcf.Position)
	local d1, d2 = t - U1, t - U2
	local p = pilka(t)
	local x = lot(t)
	local en = moc(t)
	local naKamere = CFrame.lookAlong(ZERO, -(kcf.Position - V3(0, 4, 0)).Unit) -- +Z patrzy w kamerę
	local function przod(b, q, r, k, bliz)
		local ku = kcf.Position - q
		local m = ku.Magnitude
		b:dysk(q + ku * (bliz / m), prawo, r * (m - bliz) / m, k)
	end
	local grzeje = en * (1 - gladko(U1, U1 + 0.15, t)) -- ogień w stojącej piłce
	local leci = gladko(U1, U1 + 0.08, t) * (1 - gladko(U2, U2 + 0.25, t))
	local lcf, lsk = lapaCF(t)
	local cialo = gladko(LP, LP + 0.22, t) * (1 - gladko(U2 + 0.32, U2 + 0.95, t)) -- ciało łapy; poduszki żyją dłużej
	local spala = gladko(U2 + 0.25, U2 + 0.95, t)
	local przel = gladko(U2 + 0.42, U2 + 1.25, t) -- poduszki lecą z łapy w odcisk nad bramką
	local gasnie = gladko(U2 + 2.10, U2 + 2.90, t)
	local odcisk = przel * (1 - gasnie)

	-- 0. CRYCKET, PIŁKA, BRAMKA
	self.kot:ustaw(t)
	do
		local r = rozmiar(t)
		local cf = CF(p) * CFrame.fromAxisAngle(R, -klucze(OBR, t, 2)) * CFrame.Angles(0.35, 0.5, 0.2)
		self.pilka.m.Transparency = if r < 0.02 then 1 else 0
		self.pilka.m.Size, self.pilka.m.CFrame = self.pilka.b * (2 * RP * max(0.02, r)), cf
		self.pilka.m.Color = Color3.new(1, 1, 1):Lerp(RGB(255, 206, 120), max(grzeje, leci) * 0.8)
		self.bramka:ustaw(HIT, if d2 < 0 then 0 else klucze(UGI, t, 2), if d2 < 0 then 0 else 0.24 * min(1, d2 * 12) * exp(-2.0 * d2) * (1 - gladko(1.7, 2.6, d2)), d2 * 13)
		self.bramka:swiec(max(0.45 * gladko(4.5, U2, t) * (1 - spala), if d2 < 0 then 0 else exp(-2.2 * d2) * (1 - gladko(1.5, 2.2, d2)), 0.30 * odcisk))
	end

	-- 1. DZIEWIĘĆ ŻYĆ i ich wstęgi
	for i, k in self.duchy do
		local sk = duchSkala(i, t)
		local q = duch(i, t)
		local a, b = los(i, 11), los(i, 12)
		if widac(k, if sk > 0.02 then 1 else 0) then
			k.m.Size = k.b * (1.18 * sk * (1 + 0.05 * sin(TAU * t / D * 11 + i)))
			k.m.CFrame = CF(q) * naKamere * CFrame.Angles(0.12 * sin(TAU * t / D * 6 + i * 1.7), 0.42 * sin(TAU * t / D * 4 + i * 1.3), 0.16 * sin(TAU * t / D * 7 + i * 2.3))
		end
		przod(self.blaskD[i], q, 1.25 * sk, 0.40 * min(1, sk), -0.4)

		local t1, t2 = T1(i), T2(i)
		local wLocie = t >= U1 and t < t2
		local dlug, kr
		if t < U1 then
			dlug = 0.03 + 0.38 * (1 - gladko(t1 + WPAD - 0.10, t1 + WPAD + 0.16, t))
			kr = 0.85 * (1 - gladko(t1 + WPAD - 0.10, t1 + WPAD + 0.12, t))
		elseif wLocie then
			dlug = 0.01 + min(1.0, 0.96 * max(0, d1)) -- nigdy nie sięga przed kopnięcie, inaczej koniec ogona się zwija
			kr = gladko(U1 + 0.02, U1 + 0.18, t) * (1 - gladko(U2 + 0.02, U2 + 0.55, t))
		else
			dlug = 0.03 + 0.38 * gladko(t2, t2 + 0.6, t)
			kr = 0.85 * gladko(t2 + 0.06, t2 + 0.36, t)
		end
		local w, ta = self.ogony[i], self.tasmy[i]
		if kr < 0.01 or not wLocie then ta:schowaj() end
		if kr < 0.01 then
			w:schowaj()
		elseif wLocie then
			local przyp = gladko(LP + 0.05, U2 - 0.2, t)
			local za = lcf * (V3(cos(i / N9 * TAU) * 0.55, sin(i / N9 * TAU) * 0.55 - 0.15, -0.35) * lsk) - p -- pod łapą ogony wychodzą zza dłoni
			local function ogon(s)
				local xx = lot(math.clamp(t - dlug * s, U1, U2))
				local pt, n = tor(xx), kierunek(xx)
				local bok = n:Cross(Y).Unit
				local gora = bok:Cross(n)
				local od = min(1, (p - pt).Magnitude / 8) -- ogony rozchodzą się dopiero za piłką
				local f = i / N9 * TAU + 1.5 * d1 + (if i % 2 == 0 then 1.7 else -1.5) * s
				local r = od ^ 1.15 * (2.3 + 2.2 * b) + 0.30 * od * sin(7 * s - t * 9 + i * 2)
				local wyn = pt + (bok * cos(f) + gora * sin(f)) * r + Y * (0.5 * od)
				return wyn + za * (przyp * (1 - math.clamp(s, 0, 1)) ^ 2)
			end
			local pkt = {}
			for q = 0, 18 do pkt[q] = ogon(q / 18) end
			ta:pokaz(pkt, 0.62 + 0.30 * a, function(s)
				return kr * mix(gladko(-0.03, 0.12, s), gladko(0.04, 0.30, s), przyp) * (1 - s) ^ 0.45, sin(pi * min(1, 0.08 + 0.92 * s)) ^ 0.8 * (1 + 0.22 * sin(9 * s - t * 8 + i))
			end)
			w:pokaz(ogon, function(s)
				s = math.clamp(s, 0, 1)
				return (1.55 + 0.6 * a) * sin(pi * min(1, 0.10 + 0.90 * s)) ^ 0.75, 0.50 * (1 - 0.8 * przyp) * kr * mix(gladko(-0.05, 0.08, s), gladko(0.04, 0.30, s), przyp) * (1 - s) ^ 0.7
			end)
		else
			local od = if t < U1 then -9 else t2
			w:pokaz(function(s) return duch(i, max(od, t - 0.03 - dlug * s)) end, function(s)
				s = math.clamp(s, 0, 1)
				return 0.46 * (1 - 0.72 * s) * (0.5 + 0.5 * gladko(0, 0.2, s)), kr * gladko(0.04, 0.24, s) * (1 - s) ^ 0.6
			end)
		end
	end

	-- 2. PIECZĘĆ Z ŁAPĄ pod piłką; każde życie zapala jeden odcisk na kręgu
	do
		local m = gladko(0.5, 1.4, t) * (1 - gladko(U1 + 0.02, U1 + 0.42, t))
		local roz = 2.75 * (0.6 + 0.4 * gladko(0.5, 1.5, t)) * (1 + 0.9 * wyjscie(udzial(U1, U1 + 0.42, t), 3))
		local puls = 0.82 + 0.18 * sin(t * 5)
		local c = CF(B0.X, 0.05, B0.Z + 0.7)
		if widac(self.pKrag, m * (0.70 + 0.30 * en)) then
			self.pKrag.m.Size = self.pKrag.b * roz
			self.pKrag.m.CFrame = c * CFrame.Angles(0, t * 0.5, 0)
		end
		for i = 0, 4 do
			local k = self.pLapa[i]
			local ml = m * gladko(0.7 + 0.12 * i, 1.2 + 0.12 * i, t)
			if widac(k, ml * puls) then
				local w = if i == 0 then V3(0, 0, 0.18) else V3(LAPA[i][1] * 0.86, 0, -LAPA[i][2] * 0.86)
				k.m.Size = k.b * (roz * 0.62 * (if i == 0 then 1 else LAPA[i][4]) * mix(0.6, 1, ml))
				k.m.CFrame = c * CF(w * roz * 0.62 + V3(0, 0.01 + 0.004 * i, 0)) * CFrame.Angles(0, if i == 0 then 0 else rad(LAPA[i][3]), 0)
			end
		end
		for i, k in self.pZar do
			local zap = gladko(T1(i) + WPAD - 0.12, T1(i) + WPAD + 0.10, t)
			if widac(k, m * zap) then
				local f = i / N9 * TAU + t * 0.5
				k.m.Size = k.b * (roz * mix(0.9, 0.42, zap))
				k.m.CFrame = c * CF(cos(f) * roz * 0.885, 0.03, sin(f) * roz * 0.885) * CFrame.Angles(0, -f - pi / 2, 0)
			end
		end
	end

	-- 3. OGIEŃ PIŁKI
	do
		local n = if t > U1 then kierunek(x) else Y
		local moj = max(grzeje, leci * (1 - 0.6 * gladko(LP + 0.1, U2, t)))
		local stoi = 1 - gladko(U1 - 0.02, U1 + 0.12, t)
		for i, j in self.jPil do
			local a, b, c = los(i, 21), los(i, 22), los(i, 23)
			local f = i / 12 * TAU + a
			local ku = (kcf.Position - p).Unit
			local od = (prawo * cos(f) + Y * sin(f)) * 0.86 + ku * (0.5 * (c - 0.3))
			local kier = ((Y * 1.0 + od * 0.55) * stoi + (-n + od * 0.42) * (1 - stoi)).Unit
			jezyk(j, p + od * (RP * 0.72) - V3(0, 0.25 * stoi, 0), kier, moj * mix(2.2 + 1.7 * b, 2.3 + 2.0 * b, 1 - stoi) * (0.85 + 0.15 * sin(t * 8 + i * 2)), 0.52 + 0.26 * c, 0.95 * min(1, moj * 1.4), a * TAU + i, t, ku)
		end
	end

	-- 4. KOPNIĘCIE: ognisty sierp za nogą, płomienne łuki, okruchy żaru
	local nm = gladko(3.36, 3.48, t) * (1 - gladko(3.82, 4.2, t))
	if nm < 0.01 then
		self.noga:schowaj()
	else
		self.noga:pokaz(function(q) return self.kot:but(max(3.34, min(t, 3.84) - 0.22 * q)) end, function(q)
			q = math.clamp(q, 0, 1)
			return 0.80 * (1 - 0.7 * q), nm * (1 - q) ^ 0.8
		end)
	end
	for i, k in self.luki do
		local y = (d1 - 0.07 * (i - 1)) / (0.62 + 0.10 * i)
		if widac(k, if y <= 0 or y >= 1 then 0 else zanik(y, 0.25) * 0.95) then
			local h = wyjscie(y, 4)
			k.m.Size = k.b * (1.2 + (2.2 + 0.95 * i) * h)
			local n = (F + V3(0, 0.12, 0)).Unit
			k.m.CFrame = wzdluz(B0 + V3(0, 0.8 + 0.25 * i, 0) + F * ((0.4 + 1.55 * i) * h), n) * CFrame.Angles(0, -pi / 2 + 0.5 - 1.1 * h + 0.35 * i, 0)
		end
	end
	for i, k in self.chm do
		local st = (if i == 1 then U1 else U2) + 0.01
		local y = udzial(st, st + 1.1, t)
		if widac(k, if y <= 0 then 0 else min(1, y * 26) * (1 - gladko(0.30, 1, y))) then
			k.m.Size = k.b * (0.8 + (if i == 1 then 5.5 else 9.0) * wyjscie(y, 3.4)) * V3(1, 0.85, 0.85)
			k.m.CFrame = CF((if i == 1 then B0 + F * (4.5 * wyjscie(y, 3)) else IMP) + V3(0, 0.6 - 0.8 * y * y, 0)) * CFrame.Angles(0.3 * i, i + 0.6 * wyjscie(y, 2), 0)
		end
	end
	for i, k in self.zar do
		local a, b, c, e = los(i, 31), los(i, 32), los(i, 33), los(i, 34)
		local gol = i > 12
		local y = (if gol then d2 else d1) / (0.9 + 0.9 * b)
		if y <= 0 or y >= 1 then
			okruch(k, CFrame.identity, 0, 0)
		else
			local z, f = c * 1.5 - 0.4, a * TAU
			local s = sqrt(max(0, 1 - z * z))
			local kier = (V3(cos(f) * s, z, sin(f) * s) + (if gol then BRAMA.ZVector * 0.7 else F * 0.8)).Unit
			local h = (1.6 + 5 * e + 6 * b) * (1 - exp(-3.6 * y))
			local dl = (0.45 + 1.1 * e * e) * min(1, y * 14) * (1 - gladko(0.45, 1, y))
			okruch(k, wzdluz((if gol then IMP else B0) + kier * (1.2 + h) - V3(0, 2.0 * y * y, 0), kier) * CFrame.Angles(2.2 * y * a, 4 * y, 2 * y * c), dl, dl * 0.34)
		end
	end

	-- 5. WIELKA ŁAPA: rośnie z komety, bierze zamach i wbija piłkę; poduszki zostają jako odcisk nad bramką
	do
		local odcf = ODC_CF * CFrame.Angles(0, 0, 0.05 * sin(t * 2.2)) + V3(0, 0.25 * sin(t * 1.7), 0)
		local rosnie = gladko(LP, LP + 0.25, t)
		local rozst = mix(0.82, 1.10, gladko(LP + 0.1, LP + 0.5, t)) - 0.20 * (if d2 > -0.06 then exp(-((d2 - 0.06) / 0.16) ^ 2) else 0) -- palce rozcapierza i zaciska
		if widac(self.dlon, 0.92 * cialo) then
			self.dlon.m.Size = self.dlon.b * (lsk * (1 + 0.28 * spala))
			self.dlon.m.CFrame = lcf
		end
		for i, k in self.palce do
			local l = LAPA[i]
			if widac(k, 0.92 * cialo) then
				k.m.Size = k.b * (lsk * l[4] * (1 + 0.28 * spala))
				k.m.CFrame = lcf * CF(V3(l[1] * rozst, l[2] * rozst, 0.03) * lsk * (1 + 0.20 * spala)) * CFrame.Angles(0, 0, rad(l[3]))
			end
		end
		for i = 0, 4 do
			local k = if i == 0 then self.podu else self.opus[i]
			local a = los(i + 1, 41)
			local w = gladko(U2 + 0.42 + 0.07 * i, U2 + 1.15 + 0.07 * i, t)
			local g = gladko(U2 + 2.05 + 0.09 * i, U2 + 2.68 + 0.09 * i, t)
			if widac(k, rosnie * (1 - g)) then
				local l = if i == 0 then { 0, -0.17, 0, 1.12 } else LAPA[i]
				local mn = mix(0.80, 1.08, w) -- w łapie poduszki są mniejsze, żeby było widać ciało
				local mr = if i == 0 then 1 else rozst
				local zl = lcf * CF(V3(l[1] * mr, l[2] * mr, 0.27) * lsk) * CFrame.Angles(0, 0, rad(l[3]))
				local zo = odcf * CF(V3(l[1], l[2], 0) * ODC_SK) * CFrame.Angles(0, 0, rad(l[3]) + 0.05 * sin(t * 3 + a * 9))
				k.m.Size = k.b * (mix(lsk, ODC_SK, w) * l[4] * mn * (1 + 0.06 * sin(t * 6 + a * 9) * w) * (1 - 0.55 * g))
				k.m.CFrame = zl:Lerp(zo, w) + V3(0, 0.8, 1.2) * sin(pi * w)
			end
		end
		-- ogień wokół łapy zwiewa do tyłu, za lotem
		local ku = (kcf.Position - lcf.Position).Unit
		for i, j in self.jLap do
			local a, b, c = los(i, 51), los(i, 52), los(i, 53)
			local f = mix(0.10, 1.32, (i - 0.5) / 26) * pi + 0.15 * a -- od czubków palców przez tył do nadgarstka
			local od = lcf.RightVector * cos(f) + lcf.UpVector * sin(f)
			local r = (0.95 + 0.12 * b) * lsk * (0.80 + 0.20 * sin(f))
			local m = gladko(LP + 0.12, LP + 0.42, t) * (1 - gladko(U2 + 0.25 + 0.2 * a, U2 + 0.75 + 0.3 * a, t))
			local kier = (od * mix(0.45, 1.0, gladko(U2 - 0.05, U2 + 0.3, t)) - F * mix(1.0, 0.30, gladko(U2 - 0.05, U2 + 0.3, t)) + Y * 0.25).Unit
			jezyk(j, lcf.Position + od * (r * 0.86) - ku * 0.5, kier, m * lsk * (0.55 + 0.75 * b), (0.62 + 0.5 * c), 0.85 * m, a * 9 + i, t, ku)
		end
		-- ogień odcisku
		for i, j in self.jOdc do
			local a, b, c = los(i, 61), los(i, 62), los(i, 63)
			local m = gladko(U2 + 0.85 + 0.25 * a, U2 + 1.35 + 0.25 * a, t) * (1 - gladko(U2 + 2.0 + 0.4 * b, U2 + 2.65 + 0.4 * b, t))
			local f = i / 20 * TAU + 0.3 * a
			local od = odcf.RightVector * (cos(f) * 1.02) + odcf.UpVector * (sin(f) * 0.98 + 0.12)
			jezyk(j, odcf.Position + od * (ODC_SK * 0.92) - ku * 0.6, (od * 0.5 + Y * 0.9).Unit, m * (2.0 + 2.2 * b), 0.46 + 0.28 * c, 0.92 * m, a * 9 + i, t, ku)
		end
	end

	-- 6. UDERZENIE: wieniec płomieni i fale
	do
		local ku = (kcf.Position - IMP).Unit
		for i, j in self.jWyb do
			local a, b = los(i, 71), los(i, 72)
			local m = if d2 <= 0 then 0 else min(1, d2 * 16) * (1 - gladko(0.18 + 0.25 * a, 0.75 + 0.35 * b, d2))
			local f = (i + 0.7 * a) / 18 * TAU
			local kier = (prawo * cos(f) + Y * sin(f) + ku * 0.2).Unit
			jezyk(j, IMP + kier * (1.2 + 5.5 * wyjscie(udzial(0, 0.8, d2), 3)), kier, (2.2 + 3.4 * b) * m ^ 0.5, 0.75 + 0.4 * a, m, a * 9, t, ku)
		end
		for i, k in self.fale do -- 1–2 przodem do kamery przy golu, 3–4 na torze lotu
			local gol = i <= 2
			local t0 = if gol then U2 + 0.12 * (i - 1) else U1 + 0.10 + 0.16 * (i - 3)
			local y = (t - t0) / (if gol then 0.95 else 0.8)
			if widac(k, if y <= 0 or y >= 1 then 0 else zanik(y, 0.22) * (if gol then 0.85 else 0.8)) then
				local h = wyjscie(y, 3.4)
				if gol then
					k.m.Size = k.b * (1 + (9.5 - 2.5 * i) * h)
					k.m.CFrame = wzdluz(IMP, (ku + V3(0.18 * i, 0.1, 0)).Unit)
				else
					local x0 = lot(t0)
					k.m.Size = k.b * (0.9 + (2.2 + 0.5 * (i - 3)) * h)
					k.m.CFrame = wzdluz(tor(x0) + kierunek(x0) * (1.2 * h), kierunek(x0))
				end
			end
		end
		for i, k in self.plask do
			local gol = i > 2
			local d = if gol then d2 - 0.14 * (i - 3) else d1 - 0.12 * (i - 1)
			local y = d / (if gol then 1.4 else 0.85)
			if widac(k, if y <= 0 or y >= 1 then 0 else zanik(y, 0.25) * 0.8) then
				k.m.Size = k.b * (0.5 + (if gol then 12 - 2 * (i - 3) else 6.5 - 1.5 * (i - 1)) * wyjscie(y, 3))
				k.m.CFrame = CF((if gol then IMP else B0) * V3(1, 0, 1) + V3(0, 0.08 + 0.01 * i, 0))
			end
		end
	end

	-- 7. ŁUNA NA POSADZCE I ŻAR W POWIETRZU
	local krazy = 1 - gladko(2.2, 3.2, t) + gladko(7.4, 8.6, t)
	local plon = max(cialo, if d2 < 0 then 0 else exp(-1.8 * d2) * (1 - gladko(1.6, 2.4, d2)), 0.75 * odcisk)
	do
		local kx = O + F * Kot.przod(t)
		local dane = {
			{ V3(p.X, 0.035, p.Z + 0.6), 4.2 + 2.0 * leci, 0.75 * max(grzeje, 0.8 * leci * (1 - gladko(LP, U2, t))) },
			{ V3(lcf.X, 0.045, lcf.Z + 1.0), 11, 0.8 * plon },
			{ V3(kx.X, 0.040, kx.Z + 0.8), 6.0, 0.36 * krazy },
		}
		for i, k in self.plamy do
			if widac(k, dane[i][3]) then
				k.m.Size = V3(k.b.X, k.b.Y, k.b.Z * 1.25) * dane[i][2]
				k.m.CFrame = CF(dane[i][1])
			end
		end
	end
	for i, k in self.tlo do -- kilka iskier żaru zawsze unosi się nad boiskiem
		local a, b, c = los(i, 91), los(i, 92), los(i, 93)
		local y = (t / D * (1 + i % 2) + a) % 1
		local dl = (0.16 + 0.20 * c) * sin(pi * y) ^ 0.6
		okruch(k, CF((b - 0.5) * 32 + 1.6 * sin(TAU * y + a * 9), 0.6 + 9 * los(i, 94) + 3.4 * y, 2 - 13 * c) * CFrame.Angles(TAU * y * 2 + a, a * 6, TAU * y), dl, dl * 0.42)
	end

	-- 8. ISKRY
	local function iskra(i, tt)
		local a, b, c, e = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
		if i <= 26 then -- ładowanie: spiralą do piłki
			local y = (tt - 2.0 - 1.0 * a) / (0.38 + 0.18 * b)
			if y <= 0 or y >= 1 then return nil end
			local f = c * TAU + 2.6 * y * y
			local r = (3.2 + 2.0 * e) * (1 - y ^ 1.6) + 0.6
			return pilka(tt) + V3(cos(f) * r, 0.2 + math.abs(sin(f)) * r * 0.8, (b - 0.5) * r), sin(pi * y), 0.17
		elseif i <= 52 then -- kopnięcie: stożek do przodu
			local y = (tt - U1 - 0.04 * a) / (0.4 + 0.5 * b)
			if y <= 0 or y >= 1 then return nil end
			local f = c * TAU
			local h = (5 + 9 * e) * (1 - exp(-3.4 * y))
			return B0 + (F * (0.75 + 0.4 * a) + (R * cos(f) + V3(0, math.abs(sin(f)), 0)) * (0.25 + 0.95 * b)).Unit * h, (1 - y) ^ 1.2 * min(1, y * 14), 0.24
		elseif i <= 76 then -- sypią się z komety
			local t0 = U1 + 0.1 + (U2 - U1 - 0.15) * (i - 52.5) / 24
			local y = (tt - t0) / (0.6 + 0.7 * b)
			if y <= 0 or y >= 1 then return nil end
			local x0 = lot(t0)
			local n = kierunek(x0)
			local bok = n:Cross(Y).Unit
			local f = c * TAU
			return tor(x0) + (bok * cos(f) + Y * sin(f)) * (0.7 + 2.4 * e * wyjscie(y, 2)) + n * (3.4 * wyjscie(y, 2)) - V3(0, 2.2 * y * y, 0), (1 - y) * min(1, y * 10), 0.20
		elseif i <= 100 then -- gol
			local y = (tt - U2 - 0.06 * a) / (0.6 + 0.8 * b)
			if y <= 0 or y >= 1 then return nil end
			local f = c * TAU
			local h = (5 + 8 * los(i, 105)) * (1 - exp(-3.2 * y))
			return IMP + V3(cos(f), sin(f) * 0.9 + 0.2, (e - 0.2) * 0.9).Unit * h - V3(0, 2.4 * y * y, 0), (1 - y) ^ 1.2 * min(1, y * 14), 0.28
		end
		local y = (tt - U2 - 0.9 - 1.0 * a) / (0.7 + 0.6 * b) -- z odcisku w górę
		if y <= 0 or y >= 1 then return nil end
		return ODC + V3((c - 0.5) * 6 + 0.6 * sin(5 * y + a * 9), (e - 0.5) * 4 + 3.0 * y, 0.6), sin(pi * y) ^ 0.7, 0.16
	end
	for i, w in self.iskry do
		local q, k, sz = iskra(i, t)
		local q2 = if q then iskra(i, t - 0.032) else nil
		if q and q2 then w:pokaz(q, q2, sz * (0.7 + 0.8 * los(i, 106)), 0.02, k, 0) else w:schowaj() end
	end

	-- 9. POŚWIATY, ŚWIATŁO, BLOOM
	local Q = self.blask
	local ku = (kcf.Position - p).Unit
	local wyb1 = if d1 < 0 then gladko(U1 - 0.05, U1, t) else exp(-d1 * 9)
	local wyb2 = if d2 < 0 then gladko(U2 - 0.05, U2, t) else exp(-d2 * 6)
	Q[1]:dysk(p - ku * 0.6, prawo, 1.5 + 0.12 * sin(t * 4), 0.55 * grzeje + 0.5 * leci)
	Q[2]:dysk(p - ku * 0.8, prawo, 2.1 + 1.0 * grzeje + 0.2 * sin(t * 3), 0.55 * grzeje + 0.6 * leci)
	Q[3]:dysk(p - ku * 1.2, prawo, 3.4 + 1.6 * grzeje, 0.34 * grzeje + 0.35 * leci)
	local kop = t < 4.35
	przod(Q[4], if kop then B0 + F * 0.4 else IMP, if kop then 1.4 + 3.4 * wyb1 else 1.6 + 4.0 * wyb2, if kop then 0.95 * wyb1 else 0.90 * wyb2, 2)
	przod(Q[5], if kop then B0 + F * 0.4 else IMP, if kop then 5.0 else 7.5, if kop then 0.42 * exp(-max(0, d1) * 5) * gladko(U1 - 0.04, U1 + 0.02, t) else 0.34 * plon, -1.5)
	przod(Q[6], ODC, 6.0, 0.34 * odcisk, -1.5)
	local zn = gladko(7.9, 8.15, t) * (1 - gladko(8.2, 8.42, t)) + gladko(8.5, 8.78, t) * (1 - gladko(8.9, 9.3, t)) -- piłka zmienia się w światło i z niego wraca
	przod(Q[7], p, 1.8, 0.8 * zn, 1)
	local sw = self.swiatla
	sw[1].a.CFrame, sw[1].l.Range, sw[1].l.Brightness = CF(p + V3(-0.6, 0.8, 1.5)), 14, 0.9 * grzeje + 0.8 * leci + 1.4 * (if d1 > -0.05 and d1 < 1 then wyb1 else 0)
	sw[2].a.CFrame, sw[2].l.Range, sw[2].l.Brightness = CF(IMP + BRAMA.ZVector * 2.5), 24, 1.3 * plon + 0.8 * (if d2 > -0.05 then wyb2 else 0)
	sw[3].a.CFrame, sw[3].l.Range, sw[3].l.Brightness = CF(O + F * (Kot.przod(t) + 0.8) + V3(2.6, 4.4, 3.6)), 13, 0.45 + 0.50 * krazy
	local sila = max(0.35 * grzeje, if d1 > -0.05 then wyb1 else 0, 0.40 * leci, if d2 > -0.05 then wyb2 else 0, 0.45 * plon)
	local czyt = gladko(U1 - 2.15, U1 - 1.75, t) * (1 - gladko(U1 - 0.04, U1 + 0.02, t)) -- gdy na planszy są napisy, bloom słabnie
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = (0.12 + 0.20 * sila) * (1 - 0.6 * czyt), (20 + 10 * sila) * (1 - 0.4 * czyt), 1.7 + 0.3 * czyt
end

-- Emiterów nie ma celowo; odtwarzacz woła tę funkcję przy każdym efekcie.
function Atak:pylDo() end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
