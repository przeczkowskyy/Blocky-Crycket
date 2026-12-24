--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): „Prism Overdrive” według arkusza Pawła z 24.12.2026 (osiem kadrów), bez tła.
-- Poświata piłki → orbity kryształów → pryzmat → ładowanie → kopnięcie → rozszczepione tory → trafienie → spokój.
-- Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera. Nie ma emiterów, więc każdą klatkę da się
-- nagrać osobno na dwóch tłach i złożyć film z przezroczystością (tools/szkic_vfx.py alfa).
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local S = require(script.Siatki)
local Postac = require(script.Postac)
local Bramka = require(script.Bramka)
local Wstawka = require(script.Wstawka)
local gladko, udzial, wyjscie, sprezyscie, mix, los, klucze = L.gladko, L.udzial, L.wyjscie, L.sprezyscie, L.mix, L.los, L.klucze
local Wstega, Smuga = L.Wstega, L.Smuga

local Atak = {}
Atak.__index = Atak
Atak.DLUGOSC = 10.4
Atak.FILM = 8.7 -- tu kończy się film: dalej jest już tylko powrót do początku pętli
Atak.NAZWA, Atak.KOLEJNOSC = "Prism Overdrive", 5 -- przycisk w odtwarzaczu
Atak.KAMERA = { Vector3.new(1.0, 4.8, 24.5), Vector3.new(1.4, 4.0, 0), 43.5 }

local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, max, min, exp, pi, sqrt, rad, abs = math.sin, math.cos, math.max, math.min, math.exp, math.pi, math.sqrt, math.rad, math.abs
local TAU, D = 2 * pi, Atak.DLUGOSC
local K = { -- barwy wstęg i smug (świecą dodawaniem)
	cyjan = RGB(60, 196, 255), blekit = RGB(44, 104, 255), lod = RGB(190, 238, 255), biel = RGB(240, 250, 255), law = RGB(156, 140, 255), fiolet = RGB(112, 74, 255),
}
local TECZA = { RGB(255, 96, 96), RGB(255, 190, 80), RGB(110, 255, 140), RGB(70, 200, 255), RGB(150, 100, 255) }
local U1, U2 = 5.15, 6.30 -- kopnięcie i trafienie
local RP = 0.75 -- promień piłki
local B0 = V3(-5.4, 2.40, 3.2) -- piłka zawisa na wysokości uderzenia
local BRAMA = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Vector3.yAxis)
local HIT = V3(0.3, 4.3, Bramka.tyl(4.3))
local T = BRAMA * (HIT + V3(0, 0, RP))
local F = V3(T.X - B0.X, 0, T.Z - B0.Z).Unit -- kierunek strzału
local R = V3(-F.Z, 0, F.X)
local STOPY = V3(B0.X, 0, B0.Z) - F * 3.0 - R * 0.5
local IMP = BRAMA * (V3(HIT.X, HIT.Y, HIT.Z) + V3(0, 0, 2.2)) -- środek wybuchu: w świetle bramki, przed siatką

---------------------------------------------------------------- tor piłki
local C1, C2 = B0 + F * 7 + V3(0, 3.6, 0) + R * 2.6, T - F * 6 + V3(0, 2.4, 0) + R * 1.6
local function tor(x)
	local q = 1 - x
	return B0 * (q * q * q) + C1 * (3 * q * q * x) + C2 * (3 * q * x * x) + T * (x * x * x)
end
local function kierunek(x) return (tor(min(1, x + 0.01)) - tor(max(0, x - 0.01))).Unit end
local function lot(t) -- udział drogi: mocny start, lekkie zwolnienie w środku, przyspieszenie do bramki
	local x = udzial(U1, U2, t)
	return mix(x, 0.5 + 0.5 * (2 * x - 1) ^ 3, 0.30)
end
local UGI = { { U2, 0 }, { U2 + 0.10, 1.25 }, { U2 + 0.24, 1.55 }, { U2 + 0.52, -0.10 }, { U2 + 0.80, 0.14 }, { U2 + 1.10, 0 } }
local function pilka(t)
	if t <= U1 then
		local w = gladko(0.55, 2.3, t)
		return V3(B0.X, mix(RP, B0.Y, w) + 0.10 * sin((t - 2.3) * 2.2) * gladko(2.3, 3, t) * (1 - gladko(4.3, 4.9, t)), B0.Z)
	elseif t <= U2 then
		return tor(lot(t))
	elseif t < 9.45 then -- siatka łapie piłkę, potem opad i dwa niskie odbicia
		local q = t - U2
		local w = klucze(UGI, min(t, U2 + 0.24), 2)
		local z = HIT.Z + RP - w + 1.5 * wyjscie(udzial(0.24, 1.5, q), 2)
		local y, vy, g, cz = HIT.Y, 0, 17, max(0, q - 0.22)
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
local OBR = { { 0, 0 }, { 0.6, 0 }, { 2.3, 0.9 }, { 4.9, 3.6 }, { U1, 3.9 }, { U1 + 0.3, 10 }, { U2, 27 }, { U2 + 0.25, 29 }, { U2 + 1.4, 26 }, { U2 + 2.4, 8 * pi }, { D, 8 * pi } }
local function rozmiar(t) return (1 - gladko(8.95, 9.4, t)) + sprezyscie(udzial(9.6, 10.1, t)) end -- znika w bramce, składa się przy nodze

---------------------------------------------------------------- pryzmat
local function promien(t) return 3.05 - 0.38 * gladko(3.9, 4.95, t) + 0.05 * sin(t * 2.6) end
local function ksztalt(t, w) -- obrót warstwy; drży miękko, coraz szybciej, gdy rośnie ładunek
	local l = max(0, t - 2.4)
	local kat = 0.35 * t + 0.16 * l ^ 2.05
	local dr = 0.022 * gladko(3.9, 4.8, t)
	local r = CFrame.Angles(0, kat * w[1], 0) * CFrame.Angles(kat * w[2] + dr * sin(t * 31), 0.4, kat * w[3] + dr * sin(t * 27 + 1))
	return CF(pilka(min(t, U1))) * r
end
local WAR = { { 0.55, 0.22, 0.10 }, { -0.80, 0.30, -0.25 }, { 1.20, -0.45, 0.35 } }

---------------------------------------------------------------- budowa
function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicPrismOverdrive"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, dom
	local function siatka(m, nazwa)
		m.Name, m.Transparency, m.Parent = nazwa, 1, dom
		return { m = m, b = m.Size }
	end
	local kolec = S.kolec()
	s.postac = Postac.nowy(dom, kolec, STOPY, F, R)
	kolec:Destroy()
	s.bramka = Bramka.nowa(dom, BRAMA)
	local pi_ = S.pilka()
	s.pilka = siatka(pi_, "Pilka")
	s.widma = {} -- złudzenia optyczne: ta sama piłka, ale przejrzysta
	for i = 1, 6 do
		local w = siatka(pi_:Clone(), "Widmo" .. i)
		w.m.Color, w.m.Material = if i % 2 == 0 then RGB(190, 176, 255) else RGB(150, 226, 255), Enum.Material.Neon
		s.widma[i] = w
	end

	-- kryształy: 1–12 dokują w narożach pryzmatu, reszta krąży; potem okruchy, szpice i opadające
	local wz = { S.krysztal(1), S.krysztal(2), S.krysztal(3) }
	local function krysztaly(nazwa, n)
		local t = {}
		for i = 1, n do t[i] = siatka(wz[i % 3 + 1]:Clone(), nazwa .. i) end
		return t
	end
	s.orb, s.odl, s.szpic, s.pada, s.slad = krysztaly("Krysztal", 30), krysztaly("Odlamek", 40), krysztaly("Szpic", 34), krysztaly("Pada", 46), krysztaly("Slad", 26)
	for _, w in wz do w:Destroy() end
	for i, k in s.szpic do k.m.Color = if i % 3 == 0 then RGB(176, 168, 244) else RGB(136, 196, 240) end -- duże ściany świecą mocniej, więc są o ton ciemniejsze
	s.bryly = { siatka(S.bryla(1), "Bryla1"), siatka(S.bryla(2), "Bryla2"), siatka(S.bryla(3), "Bryla3") }
	s.ostrz = siatka(s.bryly[3].m:Clone(), "OstrzePilki")
	s.kraw = {}
	for i in S.IKO_KRAWEDZIE do s.kraw[i] = { Smuga.nowa(o, K.biel, K.biel, 0.2, false, 1.4), Smuga.nowa(o, if i % 3 == 0 then K.law else K.cyjan, if i % 2 == 0 then K.cyjan else K.fiolet, 0.1, false, 1) } end
	s.obr = {}
	for i = 1, 4 do s.obr[i] = siatka(S.pierscien((i - 1) % 3 + 1), "Obrecz" .. i) end
	s.wst = {}
	for i = 1, 5 do
		local c = if i % 2 == 0 then K.law else K.cyjan
		s.wst[i] = Wstega.nowa(o, 14, { { w = 3, k0 = c, a = 0.35 }, { w = 0.8, k0 = K.biel, k1 = c, a = 0.95, z = 0.2, j = 1.2 } })
	end
	s.promP = {}
	for i = 1, 15 do s.promP[i] = Smuga.nowa(o, if i % 3 == 0 then K.lod else TECZA[i % 5 + 1], TECZA[i % 5 + 1], -0.5, false, 1) end

	-- kopnięcie i lot
	s.chm = { siatka(S.chmura(260, 1), "Chmura1"), siatka(S.chmura(260, 2), "Chmura2"), siatka(S.chmura(260, 3), "Chmura3") }
	s.promK = {}
	for i = 1, 30 do s.promK[i] = Smuga.nowa(o, K.biel, ({ K.cyjan, K.law, K.blekit })[i % 3 + 1], 0, false, 1.2) end
	s.noga = Wstega.nowa(o, 12, { { w = 3.4, k0 = K.cyjan, k1 = K.fiolet, a = 0.5 }, { w = 1, k0 = K.biel, k1 = K.cyjan, a = 1, z = 0.2, j = 1.3 } })
	s.ogon = Wstega.nowa(o, 14, { { w = 3.6, k0 = K.blekit, k1 = K.fiolet, a = 0.42, z = -0.4 }, { w = 1.7, k0 = K.cyjan, k1 = K.law, a = 0.65, z = -0.2 }, { w = 0.55, k0 = K.biel, k1 = K.lod, a = 1, j = 1.4 } })
	s.widOg = {}
	for i = 1, 6 do
		local c = if i % 2 == 0 then K.law else K.cyjan
		s.widOg[i] = Wstega.nowa(o, 12, { { w = 3, k0 = c, k1 = if i % 2 == 0 then K.fiolet else K.blekit, a = 0.40 }, { w = 0.8, k0 = K.biel, k1 = c, a = 0.9, z = 0.2, j = 1.2 } })
	end
	s.tecza = {}
	for i = 1, 5 do s.tecza[i] = Wstega.nowa(o, 12, { { w = 1, k0 = TECZA[i], a = 1 } }) end

	-- fale, wzory, tęcze
	s.fale = {
		siatka(S.fala(RGB(60, 150, 255), RGB(130, 224, 255)), "Fala1"), siatka(S.fala(RGB(120, 90, 250), RGB(186, 170, 255), 12), "Fala2"),
		siatka(S.fala(RGB(60, 150, 255), RGB(130, 224, 255)), "Fala3"), siatka(S.fala(RGB(120, 90, 250), RGB(186, 170, 255), 12), "Fala4"), siatka(S.fala(RGB(70, 170, 255), RGB(170, 236, 255), 6), "Fala5"),
	}
	s.halo = {}
	for i = 1, 4 do s.halo[i] = siatka(s.obr[i % 3 + 1].m:Clone(), "Halo" .. i) end
	s.wzor = { siatka(S.wzor(), "Wzor1") }
	s.wzor[2] = siatka(s.wzor[1].m:Clone(), "Wzor2")
	s.luki = { siatka(S.tecza(), "Tecza1") }
	s.luki[2], s.luki[3] = siatka(s.luki[1].m:Clone(), "Tecza2"), siatka(s.luki[1].m:Clone(), "Tecza3")

	-- poświaty, iskry, drobinki
	s.blask = {}
	for i, c in { K.biel, K.cyjan, K.blekit, K.biel, K.cyjan, K.fiolet, K.cyjan } do s.blask[i] = Smuga.nowa(o, c, c, 0.5, true, 1.1) end
	s.iskry = {}
	for i = 1, 100 do s.iskry[i] = Smuga.nowa(o, K.biel, ({ K.cyjan, K.lod, K.law, K.fiolet })[i % 4 + 1], 0.1, false, 1.4) end
	s.drob = {}
	for i = 1, 60 do
		local c = ({ K.cyjan, K.lod, K.law })[i % 3 + 1]
		s.drob[i] = Smuga.nowa(o, c, c, 0.2, true, 1.5)
	end
	s.swiatla = {}
	for i, c in { RGB(130, 214, 255), RGB(170, 200, 255) } do
		local a = L.zaczep(o)
		local l = Instance.new("PointLight")
		l.Color, l.Shadows, l.Brightness, l.Parent = c, false, 0, a
		s.swiatla[i] = { a = a, l = l }
	end
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Parent = "BloomSzkicu", Lighting
	s.wstawka = Wstawka.nowa(dom)
	dom.Parent = rodzic
	return s
end

---------------------------------------------------------------- pomocnicze
local function widac(x, w)
	x.m.Transparency = if w < 0.01 then 1 else 1 - 0.98 * min(1, w)
	return w >= 0.01
end
local KAM = CFrame.lookAt(Atak.KAMERA[1], Atak.KAMERA[2])
local TG = math.tan(math.rad(Atak.KAMERA[3] / 2))
local function wKadrze(cf) -- odłamek lecący ku widzowi nie wypada za dolny brzeg: od 58% wysokości miękko zwalnia
	local q = KAM:PointToObjectSpace(cf.Position)
	local g = -q.Z * TG
	if q.Y > -0.58 * g then return cf end
	local nad = -q.Y / g - 0.58
	return CFrame.new(KAM:PointToWorldSpace(Vector3.new(q.X, -g * (0.58 + 0.16 * (1 - math.exp(-nad / 0.16))), q.Z))) * cf.Rotation
end
local function krysztal(x, cf, dl, gr) -- rośnie i maleje, nigdy nie blednie
	cf = wKadrze(cf)
	if dl < 0.02 then
		x.m.Transparency = 1
		return
	end
	x.m.Transparency = 0.02
	x.m.Size, x.m.CFrame = V3(x.b.X * gr, x.b.Y * dl, x.b.Z * gr), cf
end
local function wzdluz(p, kier) -- oś Y kryształu w stronę `kier`
	return CF(p) * CFrame.fromRotationBetweenVectors(Vector3.yAxis, kier)
end

-- orbita kryształu i (bez doku)
local function orbita(i, t, c)
	local a, b, e, g = los(i, 1), los(i, 2), los(i, 3), los(i, 4)
	local r = (2.1 + 1.7 * a) * (0.35 + 0.65 * gladko(0.3 + 0.04 * i, 1.7 + 0.04 * i, t))
	local tempo = (0.9 + 0.8 * b) * (if i % 4 == 0 then -1 else 1)
	local f = g * TAU + tempo * (t + 0.35 * max(0, t - 1.6) ^ 1.7)
	local pl = CFrame.Angles((e - 0.5) * 1.7, 0, (los(i, 5) - 0.5) * 1.5)
	return c + pl * V3(cos(f) * r, 0.25 * sin(f * 2 + i), sin(f) * r)
end

---------------------------------------------------------------- jedna chwila
function Atak:ustaw(t, kamera)
	t = t % D
	local kcf = kamera or CFrame.lookAt(Atak.KAMERA[1], Atak.KAMERA[2])
	self.wstawka:ustaw(t - (U1 - Wstawka.PEKA), kcf, TG) -- plansza leci równolegle z zamachem i pęka w chwili kopnięcia
	local prawo = kcf.RightVector
	L.kamera(kcf.Position)
	local d1, d2 = t - U1, t - U2
	local p = pilka(t)
	local function przod(b, q, r, k, bliz)
		local ku = kcf.Position - q
		local m = ku.Magnitude
		b:dysk(q + ku * (bliz / m), prawo, r * (m - bliz) / m, k)
	end
	local ladun = gladko(3.6, 5.0, t) * (1 - gladko(U1, U1 + 0.25, t))
	local caly = gladko(2.9, 3.7, t) * (1 - gladko(U1 - 0.01, U1 + 0.07, t)) -- złożony pryzmat
	local x = lot(t)
	local leci = gladko(U1, U1 + 0.08, t) * (1 - gladko(U2, U2 + 0.25, t))

	-- 0. ZAWODNIK, PIŁKA, BRAMKA
	self.postac:ustaw(t, D)
	do
		local r = rozmiar(t)
		self.pilka.m.Transparency = if r < 0.02 then 1 else 0
		self.pilka.m.Size = self.pilka.b * (2 * RP * max(0.02, r))
		self.pilka.m.CFrame = CF(p) * CFrame.fromAxisAngle(R, -klucze(OBR, t, 2)) * CFrame.Angles(0.35, 0.5, 0.2)
		self.bramka:ustaw(HIT, if d2 < 0 then 0 else klucze(UGI, t, 2), if d2 < 0 then 0 else 0.20 * min(1, d2 * 12) * exp(-2.2 * d2) * (1 - gladko(1.6, 2.4, d2)), d2 * 13)
	end

	-- 1–2. KRYSZTAŁY: pojawiają się, krążą, dokują w narożach; kopnięcie je rozrzuca
	local rp = promien(t)
	local rama = ksztalt(t, WAR[1])
	local function krP(i, tt) -- miejsce kryształu przed kopnięciem
		local q = orbita(i, tt, pilka(tt))
		if i <= 12 then
			local w = gladko(2.30 + 0.05 * i, 3.15 + 0.05 * i, tt)
			if w > 0 then q = q:Lerp(ksztalt(tt, WAR[1]) * (S.IKO[i] * promien(tt)), w) end
		end
		return q
	end
	for i, k in self.orb do
		local a, b, c = los(i, 6), los(i, 7), los(i, 8)
		local we = sprezyscie(udzial(0.35 + 0.05 * i, 0.95 + 0.05 * i, t))
		local dl = (if i <= 12 then 1.15 else 0.45 + 0.55 * a) * we
		local gr = dl * (if i <= 12 then 0.44 else 0.40)
		if t < U1 then
			local q = krP(i, t)
			local w = if i <= 12 then gladko(2.30 + 0.05 * i, 3.15 + 0.05 * i, t) else 0
			local s = 1 - w -- przy dokowaniu własny obrót gaśnie, a oś przechodzi z pionu na promień pryzmatu
			local wl = CFrame.Angles(0.45 * sin(t * 1.1 + a * 9) * s, t * (0.8 + b), 0.45 * cos(t * 0.9 + c * 9) * s)
			if i <= 12 then
				local od = rama:VectorToWorldSpace(S.IKO[i])
				if k.znak == nil then -- kryształ ma dwa czubki: raz na zawsze wybierz bliższy pionu w chwili dokowania
					k.znak = if ksztalt(2.75 + 0.05 * i, WAR[1]):VectorToWorldSpace(S.IKO[i]).Y < 0 then -1 else 1
				end
				od *= k.znak
				wl = wzdluz(Vector3.zero, Vector3.yAxis:Lerp(od, w).Unit) * wl
			end
			krysztal(k, CF(q) * wl, dl * (1 + 0.25 * ladun * (if i <= 12 then 1 else 0)), gr)
		else
			local q0 = krP(i, U1)
			local kier = ((q0 - B0).Unit + F * (0.5 + 0.6 * a) + V3(0, 0.25, 0)).Unit
			if kier.Y < 0.12 then kier = V3(kier.X, 0.12 + 0.1 * kier.Y, kier.Z * 0.6) end -- żaden kryształ nie wypada dołem z kadru
			local h = 1 - exp(-2.7 * d1)
			local gas = 1 - gladko(0.45 + 0.35 * b, 0.95 + 0.5 * b, d1)
			if t > 9 then gas = 0 end
			krysztal(k, wzdluz(q0 + kier * ((6 + 8 * b) * h) - V3(0, 0.55 * d1 * d1, 0), kier) * CFrame.Angles(d1 * (1 + 3 * a), d1 * 2, d1 * c * 3), dl * gas, gr * gas)
		end
	end
	for i, w in self.wst do -- smugi orbit
		local a = los(i, 11)
		local m = gladko(0.8 + 0.16 * i, 1.7 + 0.16 * i, t) * (1 - gladko(4.7, U1, t)) * 0.85
		if m < 0.01 then
			w:schowaj()
		else
			local f0 = i / 5 * TAU + (0.9 + 0.35 * a) * (t + 0.34 * max(0, t - 1.6) ^ 1.8) * (if i % 2 == 0 then -1 else 1)
			local pl = CFrame.Angles(0.55 * sin(i * 2.1), 0, 0.60 * cos(i * 1.7))
			local r = mix(2.3 + 0.35 * i, 3.3 + 0.28 * i, gladko(2.4, 3.6, t))
			local kr = if i % 2 == 0 then 1 else -1
			w:pokaz(function(q)
				local f = f0 + kr * q * (2.6 + 0.8 * a)
				return p + pl * V3(cos(f) * r, 0.22 * sin(2 * f + i), sin(f) * r)
			end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.17 * (1 - 0.8 * q) + 0.02, m * gladko(0, 0.08, q) * (1 - q)
			end)
		end
	end

	-- 3–4. PRYZMAT: krawędzie rysują się jedna po drugiej, potem ściany, gwiazda i ośmiościan
	for i, e in S.IKO_KRAWEDZIE do
		local w = self.kraw[i]
		local a = los(i, 15)
		local g = gladko(2.75 + 0.022 * i, 3.20 + 0.022 * i, t)
		local kr = g * (1 - gladko(U1, U1 + 0.07, t))
		if kr < 0.01 then
			w[1]:schowaj() w[2]:schowaj()
		else
			local A = if t < 3.8 then krP(e[1], t) else rama * (S.IKO[e[1]] * rp)
			local B = if t < 3.8 then krP(e[2], t) else rama * (S.IKO[e[2]] * rp)
			local C = A:Lerp(B, g)
			local mi = 0.58 + 0.18 * sin(t * (2 + a) + a * 9) + 0.22 * ladun
			w[1]:pokaz(A, C, 0.12, 0.12, kr * mi, kr * mi)
			w[2]:pokaz(A, C, 0.46, 0.46, kr * mi * 0.55, kr * mi * 0.55)
		end
	end
	for i, b in self.bryly do
		local m = gladko(3.0 + 0.22 * (i - 1), 3.7 + 0.22 * (i - 1), t) * (1 - gladko(U1 - 0.01, U1 + 0.06, t))
		if widac(b, m * (({ 0.70, 0.75, 0.80 })[i] + 0.10 * ladun)) then
			b.m.Size = b.b * (rp * ({ 1, 0.86, 0.56 })[i] * mix(0.35, 1, wyjscie(m, 2)))
			b.m.CFrame = if i == 1 then rama else ksztalt(t, WAR[i])
		end
	end
	for i, k in self.obr do
		local m = gladko(3.35 + 0.18 * i, 4.05 + 0.18 * i, t) * (1 - gladko(U1, U1 + 0.12, t))
		if widac(k, m * (0.62 + 0.3 * ladun)) then
			local pr = 0.5 * t + 0.32 * max(0, t - 3.2) ^ 2.1
			local r = (rp + 0.35 + 0.30 * i) * mix(1.7, 1, wyjscie(m, 2)) * (1 + 0.10 * gladko(U1, U1 + 0.16, t))
			k.m.Size = k.b * r
			k.m.CFrame = CF(pilka(min(t, U1))) * CFrame.Angles(0.5 + 0.55 * i + 0.25 * sin(t * 0.9 + i), 0, 0.75 * i + 0.35 * t * (if i % 2 == 0 then 1 else -1)) * CFrame.Angles(0, pr * (if i % 2 == 0 then -1 else 1), 0)
		end
	end
	for i, w in self.promP do -- światło załamane w pryzmacie: rozchodzi się na barwy
		local a, b = los(i, 21), los(i, 22)
		local m = gladko(3.7, 4.7, t) * (1 - gladko(U1 - 0.02, U1 + 0.10, t)) * (0.55 + 0.3 * sin(t * (2 + a) + b * 9))
		local g = i // 5
		local f = g * TAU / 3 + 0.5 + 0.35 * (t - 3.7) + (i % 5 - 2) * 0.11
		local kier = prawo * cos(f) + V3(0, sin(f), 0)
		local dl = (4.6 + 1.6 * a) * (if kier.Y < -0.2 then 0.7 else 1)
		w:pokaz(p + kier * (rp * 0.5), p + kier * (rp + dl * gladko(3.7, 4.9, t)), 0.22, 1.15, 0.50 * m, 0)
	end

	-- 5. KOPNIĘCIE
	local nm = gladko(4.96, 5.06, t) * (1 - gladko(5.32, 5.70, t))
	if nm < 0.01 then
		self.noga:schowaj()
	else
		self.noga:pokaz(function(q) return self.postac:but(max(4.93, min(t, 5.36) - 0.20 * q)) end, function(q)
			q = math.clamp(q, 0, 1)
			return 0.62 * (1 - 0.75 * q), nm * (1 - q) ^ 0.9
		end)
	end
	for i, k in self.chm do -- setki okruchów: raz z pryzmatu, raz z bramki
		local drugi = t > U2 - 0.02
		local st = (if drugi then U2 else U1) + 0.02 * (i - 1)
		local y = udzial(st, st + (if drugi then 1.75 else 0.80) + 0.2 * i, t)
		if widac(k, if y <= 0 then 0 else min(1, y * 26) * (1 - gladko(0.30, 1, y))) then
			local r0 = if drugi then 1.0 else rp * 0.9
			local r = r0 + ({ 9, 6.6, 4.6 })[i] * (if drugi then 1.1 else 0.74) * wyjscie(y, 3.4)
			local c = if drugi then IMP else B0 + F * (5.0 * wyjscie(y, 3) * (1.3 - 0.25 * i))
			k.m.Size = k.b * r * (if drugi then Vector3.one else V3(1, 0.66, 0.80)) -- obłok kopnięcia mieści się w kadrze
			k.m.CFrame = CF(c - V3(0, (if drugi then 1.6 else 0.7) * y * y, 0)) * CFrame.Angles(0.3 * i, i + (0.5 + 0.2 * i) * wyjscie(y, 2), 0)
		end
	end
	for i, k in self.odl do
		local a, b, c, e = los(i, 31), los(i, 32), los(i, 33), los(i, 34)
		local y = d1 / (0.9 + 0.9 * b)
		if y <= 0 or y >= 1 then
			krysztal(k, CFrame.identity, 0, 0)
		else
			local z, f = c * 2 - 1, a * TAU
			local s = sqrt(1 - z * z)
			local kier = (V3(cos(f) * s, if z < 0 then z * 0.25 else z * 0.85, sin(f) * s) + F * 0.75).Unit
			local h = (1.6 + 5 * e + 9 * b) * (1 - exp(-3.6 * y))
			local dl = (0.55 + 1.5 * e * e) * min(1, y * 14) * (1 - gladko(0.45, 1, y))
			krysztal(k, wzdluz(B0 + kier * (1.2 + 0.85 * h) - V3(0, 0.6 * y * y, 0), kier) * CFrame.Angles(2.2 * y * a, 4 * y, 2 * y * c), dl, dl * 0.34)
		end
	end
	local function blysk(d, zycie, a) return if d < 0 then 0 else min(1, d * 30) * (1 - gladko(0.15 + 0.2 * a, zycie * (0.7 + 0.5 * a), d)) end
	for i, w in self.promK do
		local a, b = los(i, 41), los(i, 42)
		local drugi = t > U2 - 0.02
		local d = if drugi then d2 else d1
		local c = if drugi then IMP else B0
		local m = blysk(d, if drugi then 1.25 else 0.55, b)
		local f = (i + 0.6 * a) / 30 * TAU + 0.12 * d
		local kier = prawo * cos(f) + V3(0, sin(f), 0)
		if not drugi then kier = (kier + F * 0.45).Unit end
		local l = (3.5 + 6.5 * a) * (0.3 + 0.7 * wyjscie(udzial(0, 0.4, d), 3)) * (if drugi then 1.15 else 0.9)
		w:pokaz(c + kier * 0.05, c + kier * l, 0.25, 1.0 + 1.1 * b, 0.62 * m, 0)
	end

	-- 6. LOT: jedna prawdziwa piłka, sześć złudzeń na własnych torach
	local function widmo(i, tt)
		local xx = lot(tt)
		local a, b = los(i, 51), los(i, 52)
		local n = kierunek(xx)
		local bok = n:Cross(Vector3.yAxis).Unit
		local gora = bok:Cross(n)
		local f = i / 6 * TAU + 0.4 + (1.5 + 0.9 * a) * xx * (if i % 2 == 0 then 1 else -1)
		local r = (2.0 + 1.9 * b) * sin(pi * xx ^ 0.85) ^ 1.15
		local q = tor(xx) + (bok * cos(f) + gora * sin(f)) * r - n * ((0.5 + 2.6 * a) * sin(pi * xx))
		return V3(q.X, max(0.5, q.Y), q.Z)
	end
	for i, w in self.widma do
		local m = gladko(U1 + 0.05, U1 + 0.22, t) * (1 - gladko(U2 - 0.10, U2, t))
		w.m.Transparency = if m < 0.01 then 1 else 1 - 0.42 * m
		if m >= 0.01 then
			w.m.Size = w.b * (1.15 - 0.25 * los(i, 53))
			w.m.CFrame = CF(widmo(i, t)) * CFrame.fromAxisAngle(R, -t * (9 + i))
		end
		local og = gladko(U1 + 0.03, U1 + 0.16, t) * (1 - gladko(U2 + 0.02, U2 + 0.40, t))
		if og < 0.01 then
			self.widOg[i]:schowaj()
		else
			self.widOg[i]:pokaz(function(q) return widmo(i, math.clamp(t - 0.42 * q, U1, U2)) end, function(q)
				q = math.clamp(q, 0, 1)
				return 0.30 * (1 - 0.8 * q), og * gladko(-0.05, 0.06, q) * (1 - q) ^ 0.9
			end)
		end
	end
	do
		local og = gladko(U1 + 0.02, U1 + 0.12, t) * (1 - gladko(U2 + 0.02, U2 + 0.50, t))
		local function sciezka(q) return tor(lot(math.clamp(t - 0.55 * q, U1, U2))) end
		if og < 0.01 then
			self.ogon:schowaj()
			for _, w in self.tecza do w:schowaj() end
		else
			self.ogon:pokaz(sciezka, function(q)
				q = math.clamp(q, 0, 1)
				return 0.95 * (1 - 0.72 * q), og * gladko(-0.05, 0.05, q) * (1 - q) ^ 0.9
			end)
			for i, w in self.tecza do -- pięć barw tuż obok siebie: rozszczepiona smuga
				w:pokaz(function(q)
					local s = sciezka(q)
					return s + V3(0, (i - 3) * 0.17 + 0.95 + 0.5 * q, 0) + R * (0.5 * sin(q * 4 + t * 3))
				end, function(q)
					q = math.clamp(q, 0, 1)
					return 0.24, 0.42 * og * gladko(0.02, 0.2, q) * (1 - q)
				end)
			end
		end
	end
	for i, k in self.slad do -- kryształy zrywane pędem piłki
		local a, b, c, e = los(i, 61), los(i, 62), los(i, 63), los(i, 64)
		local t0 = U1 + 0.08 + (U2 - U1 - 0.14) * (i - 0.5) / 26
		local y = (t - t0) / (0.7 + 0.9 * b)
		if y <= 0 or y >= 1 then
			krysztal(k, CFrame.identity, 0, 0)
		else
			local x0 = lot(t0)
			local n = kierunek(x0)
			local bok = n:Cross(Vector3.yAxis).Unit
			local f = a * TAU
			local od = bok * cos(f) + bok:Cross(n) * sin(f)
			local h = 1 - exp(-2.6 * y)
			local dl = (0.45 + 0.75 * e) * min(1, y * 9) * (1 - gladko(0.45, 1, y))
			krysztal(k, wzdluz(tor(x0) + od * (0.5 + (1.4 + 2.2 * c) * h) + n * (2.6 * h) - V3(0, 1.1 * y * y, 0), (n + od * 0.6).Unit) * CFrame.Angles(3 * y * a, 5 * y, 3 * y * c), dl, dl * 0.36)
		end
	end
	for i, k in self.halo do -- pierścienie, przez które przeleciała piłka
		local x0 = 0.16 + 0.19 * (i - 1)
		local t0 = U1 + (U2 - U1) * x0
		local y = (t - t0) / 0.75
		if widac(k, if y <= 0 or y >= 1 then 0 else min(1, y * 10) * (1 - gladko(0.25, 1, y)) * 0.8) then
			k.m.Size = k.b * (0.7 + 2.1 * wyjscie(y, 3))
			k.m.CFrame = wzdluz(tor(lot(t0)), kierunek(lot(t0))) * CFrame.Angles(0, 1.6 * y + i, 0)
		end
	end
	do -- zbieżność: ostry pryzmat zaciska się na piłce
		local m = gladko(U1 + 0.55, U2 - 0.12, t) * (1 - gladko(U2 - 0.01, U2 + 0.07, t))
		if widac(self.ostrz, m) then
			self.ostrz.m.Size = self.ostrz.b * V3(1.3, 2.5, 1.3) * mix(1.9, 1, m)
			self.ostrz.m.CFrame = wzdluz(p + kierunek(x) * 0.3, kierunek(x)) * CFrame.Angles(0, t * 11, 0)
		end
	end

	-- 7. TRAFIENIE: szpice, fale, wzór geometryczny, tęcze
	local ku = (kcf.Position - IMP).Unit
	local tarcza = CFrame.fromRotationBetweenVectors(Vector3.yAxis, (ku + BRAMA.ZVector * 0.7).Unit) -- wzory leżą w XZ
	for i, k in self.szpic do
		local a, b, c = los(i, 71), los(i, 72), los(i, 73)
		local st = 0.03 * a
		local r = sprezyscie(udzial(st, 0.30 + st, d2)) * (1 - gladko(0.75 + 0.55 * b, 1.35 + 0.65 * b, d2))
		if d2 <= 0 or r < 0.02 then
			krysztal(k, CFrame.identity, 0, 0)
		else
			local f = (i + 0.7 * (a - 0.5)) / 34 * TAU * 3 -- trzy obiegi: krótkie i długie na przemian
			local od = 0.25 + 1.1 * c
			local kier = (tarcza * V3(cos(f), od * 0.55, sin(f))).Unit
			local dl = (2.2 + 4.2 * b) * r
			local ucieka = 2.4 * gladko(0.6, 2, d2)
			krysztal(k, wzdluz(IMP + kier * (dl * 0.42 + 0.35 + ucieka), kier) * CFrame.Angles(0, 0.7 * d2 + i, 0), dl, 0.30 + 0.12 * dl * (0.6 + 0.6 * a))
		end
	end
	for i, k in self.fale do
		local drugi = i > 2
		local d = if drugi then d2 - 0.13 * (i - 3) else d1 - 0.07 * (i - 1)
		local y = d / (if drugi then 1.15 + 0.15 * i else 0.62)
		if widac(k, if y <= 0 or y >= 1 then 0 else min(1, y * 18) * (1 - gladko(0.22, 1, y)) * (if i == 1 or i == 3 then 0.85 else 0.65)) then
			k.m.Size = k.b * (0.5 + (if drugi then 9.2 - 1.1 * (i - 3) else 6.2 - 1.6 * i) * wyjscie(y, 3.4))
			k.m.CFrame = if drugi then CF(IMP) * tarcza * CFrame.Angles(0, 0.5 * y + i, 0) else wzdluz(B0 + F * 0.8, F) * CFrame.Angles(0, i, 0)
		end
	end
	for i, k in self.wzor do
		local y = udzial(0.02 * i, 0.9, d2)
		local m = if d2 <= 0 then 0 else min(1, d2 * 14) * (1 - gladko(0.9 + 0.4 * i, 2.2 + 0.4 * i, d2))
		if widac(k, m * (if i == 1 then 0.9 else 0.6)) then
			k.m.Size = k.b * ((if i == 1 then 5.2 else 3.2) * wyjscie(y, 3) + 0.35 * d2)
			k.m.CFrame = CF(IMP + ku * (0.2 * i)) * tarcza * CFrame.Angles(0, (if i == 1 then 0.35 else -0.5) * (d2 + wyjscie(y, 3)), 0)
		end
	end
	for i, k in self.luki do
		local d = if i == 3 then d1 - 0.05 else d2 - 0.10 * i
		local y = d / (if i == 3 then 0.9 else 2.5)
		if widac(k, if y <= 0 or y >= 1 then 0 else min(1, y * 9) * (1 - gladko(0.30, 1, y)) * 0.55) then
			k.m.Size = k.b * (0.8 + ({ 8.6, 6.0, 4.6 })[i] * wyjscie(y, 3))
			k.m.CFrame = if i == 3 then wzdluz(B0, (F + R * 0.6).Unit) else CF(IMP - ku * 0.6) * tarcza * CFrame.Angles(0.10 * i, 2 * i + 0.3 * y, 0)
		end
	end

	-- 8. OPADAJĄCE OKRUCHY
	for i, k in self.pada do
		local a, b, c, e = los(i, 81), los(i, 82), los(i, 83), los(i, 84)
		local y = (d2 - 0.12 - 0.5 * a) / (1.5 + 1.1 * b)
		if y <= 0 or y >= 1 then
			krysztal(k, CFrame.identity, 0, 0)
		else
			local f = c * TAU
			local h = 1 - exp(-3 * y)
			local q = IMP + V3(cos(f) * (2 + 7.5 * e) * h, (1.2 + 3.6 * a) * h - 3.6 * y * y, sin(f) * 3.2 * h + 1.5 * h)
			q += V3(0.5 * sin(t * 1.4 + a * 9), 0, 0.4 * cos(t * 1.2 + b * 9)) * y
			local dl = (0.30 + 0.55 * e) * min(1, y * 7) * (1 - gladko(0.5, 1, y))
			krysztal(k, CF(q) * CFrame.Angles(1.3 * sin(t * 1.5 + a * 9), t * (1 + b), 1.2 * cos(t * 1.3 + c * 9)), dl, dl * 0.40)
		end
	end
	local function iskra(i, tt)
		local a, b, c, e = los(i, 91), los(i, 92), los(i, 93), los(i, 94)
		if i <= 30 then -- ładowanie: spiralą do piłki
			local y = (tt - 3.55 - 1.15 * a) / (0.38 + 0.18 * b)
			if y <= 0 or y >= 1 then return nil end
			local f = c * TAU + 2.6 * y * y
			local r = (4.2 + 2.6 * e) * (1 - y ^ 1.6) + 0.6
			return pilka(tt) + V3(cos(f) * r, sin(f) * r * 0.85, (b - 0.5) * r), sin(pi * y), 0.17
		elseif i <= 60 then -- kopnięcie: stożek do przodu
			local y = (tt - U1 - 0.04 * a) / (0.4 + 0.5 * b)
			if y <= 0 or y >= 1 then return nil end
			local f = c * TAU
			local bok = R * cos(f) + V3(0, sin(f), 0)
			local h = (5 + 9 * e) * (1 - exp(-3.4 * y))
			return B0 + (F * (0.75 + 0.4 * a) + bok * (0.25 + 0.95 * b)).Unit * h - V3(0, 1.5 * y * y, 0), (1 - y) ^ 1.2 * min(1, y * 14), 0.24
		end
		local y = (tt - U2 - 0.06 * a) / (0.6 + 0.8 * b)
		if y <= 0 or y >= 1 then return nil end
		local f, z = c * TAU, e * 1.2 - 0.2
		local h = (5 + 8 * los(i, 95)) * (1 - exp(-3.2 * y))
		return IMP + (tarcza * V3(cos(f), z, sin(f))).Unit * h - V3(0, 2.4 * y * y, 0), (1 - y) ^ 1.2 * min(1, y * 14), 0.26
	end
	for i, w in self.iskry do
		local q, k, sz = iskra(i, t)
		local q2 = if q then iskra(i, t - 0.032) else nil
		if q and q2 then w:pokaz(q, q2, sz * (0.7 + 0.8 * los(i, 96)), 0.02, k, 0) else w:schowaj() end
	end
	for i, w in self.drob do -- drobne światełka: przy piłce, potem przy bramce
		local a, b, c, e = los(i, 101), los(i, 102), los(i, 103), los(i, 104)
		local q, m, r0
		if i <= 32 then
			local y = (t * (0.45 + 0.2 * a) + b) % 1
			local f, r = c * TAU + 0.8 * t, 0.9 + 2.6 * e
			q = p + V3(cos(f) * r, -0.9 + 2.8 * y, sin(f) * r)
			m = sin(pi * y) * gladko(0.10, 0.9, t) * (1 - gladko(U1 - 0.05, U1 + 0.05, t))
		else
			local y = ((t - U2) * (0.38 + 0.2 * a) + b) % 1
			q = IMP + V3((c - 0.5) * 13, -2.6 + 5.5 * e - 1.6 * y, (b - 0.5) * 4)
			m = sin(pi * y) * gladko(0.15, 0.9, d2) * (1 - gladko(7.9, 8.8, t))
		end
		w:dysk(q, prawo, 0.10 + 0.14 * los(i, 105), 0.9 * m)
	end

	-- 9. POŚWIATY, ŚWIATŁO, BLOOM
	local Q = self.blask
	local budzi = gladko(0.12, 1.1, t) * (1 - gladko(U1, U1 + 0.1, t))
	local wyb1 = if d1 < 0 then gladko(U1 - 0.05, U1, t) else exp(-d1 * 10)
	local wyb2 = if d2 < 0 then gladko(U2 - 0.05, U2, t) else exp(-d2 * 6)
	local wol2 = if d2 < 0 then 0 else min(1, d2 * 20) * exp(-1.15 * d2) * (1 - gladko(1.6, 2.6, d2))
	Q[1]:dysk(p - ku * 0.6, prawo, 1.35 + 0.12 * sin(t * 4), (0.50 * budzi + 0.5 * leci) * (1 - 0.3 * ladun))
	Q[2]:dysk(p - ku * 0.8, prawo, 1.9 + 1.5 * ladun + 0.2 * sin(t * 3), 0.55 * budzi + 0.55 * leci)
	Q[3]:dysk(p - ku * 1.2, prawo, 3.4 + 2.4 * ladun, 0.30 * budzi * gladko(1.2, 3, t) + 0.35 * leci)
	przod(Q[4], if t < 5.7 then B0 + F * 0.4 else IMP, if t < 5.7 then 1.5 + 4.2 * wyb1 else 1.6 + 4.6 * wyb2, if t < 5.7 then 0.95 * wyb1 else 0.95 * wyb2, 2)
	przod(Q[5], if t < 5.7 then B0 + F * 0.4 else IMP, if t < 5.7 then 5.5 else 6.5, if t < 5.7 then 0.42 * exp(-max(0, d1) * 5) * gladko(U1 - 0.04, U1 + 0.02, t) else 0.50 * wol2, 1.5)
	przod(Q[6], IMP, 9.5, 0.22 * wol2, 1)
	local zn = gladko(8.95, 9.2, t) * (1 - gladko(9.35, 9.55, t)) + gladko(9.55, 9.8, t) * (1 - gladko(10.0, 10.35, t)) -- piłka zmienia się w światło i z niego wraca
	przod(Q[7], p, 1.5, 0.8 * zn, 1)
	local sw = self.swiatla
	sw[1].a.CFrame, sw[1].l.Range, sw[1].l.Brightness = CF(p + V3(-0.6, 0.6, 1.5)), 13, 0.45 * budzi + 0.75 * ladun + 0.5 * leci + 1.4 * (if d1 > -0.05 and d1 < 1 then wyb1 else 0)
	sw[2].a.CFrame, sw[2].l.Range, sw[2].l.Brightness = CF(IMP + BRAMA.ZVector * 2), 22, 1.5 * wol2 + 0.8 * wyb2 * (if d2 > -0.05 then 1 else 0)
	local en = max(0.35 * caly + 0.4 * ladun, if d1 > -0.05 then wyb1 else 0, 0.45 * leci, if d2 > -0.05 then max(wyb2, wol2) else 0)
	local czyt = gladko(3.0, 3.4, t) * (1 - gladko(U1 - 0.04, U1 + 0.02, t)) -- gdy na planszy są napisy, bloom słabnie
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = (0.12 + 0.22 * en) * (1 - 0.6 * czyt), (20 + 10 * en) * (1 - 0.4 * czyt), 1.6 + 0.3 * czyt
end

-- Emiterów nie ma celowo (patrz góra pliku); odtwarzacz woła tę funkcję przy każdym efekcie.
function Atak:pylDo() end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
