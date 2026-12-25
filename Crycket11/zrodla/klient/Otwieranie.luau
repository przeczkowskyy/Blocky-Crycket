--!native
--!optimize 2
-- Otwieranie kapsuły po golu. Cała scena jest funkcją czasu:
-- piłka odskakuje od nogi i dostaje złoty pas → trzy coraz mocniejsze wstrząsy → wieko pęka na dwie połówki → orb światła leci łukiem i spada
-- → sylwetka z pytajnikiem i losowanie coraz wolniej, a szansa rośnie → odsłonięcie → (duże rosną skokami) → zwierzak wraca jako światło do kotka.
--   Otwieranie.przygotuj(strefa)          -- wcześniej, np. przy wejściu na boisko: buduje siatki, potem graj startuje od razu
--   local o = Otwieranie.graj({ wynik, pilka = CFrame, kotek = CFrame, kamera, napis = function(co, dane) end })   -- nie oddaje klatek
--   o:ustaw(dt) → koniec?    o:kamera() → CFrame, FOV    o:przyspiesz()    o:usun()    o.CH: chwile (sekundy z o.t), np. do dźwięku
local Lighting = game:GetService("Lighting")
local RS = game:GetService("ReplicatedStorage")
local Wspolne = RS:WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local Crycket = RS:WaitForChild("Crycket")
local L = require(Wspolne:WaitForChild("Klocki"))
local S = require(Wspolne:WaitForChild("Siatki"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Boisko = require(Crycket:WaitForChild("BoiskoDane"))
local Zwierzaki = require(Crycket:WaitForChild("Zwierzaki"))
local Siatka = require(Crycket.Zwierzaki:WaitForChild("Siatka"))
local V3, CF, KAT, RGB = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB
local sin, cos, pi, max, min, clamp, abs, exp, floor, sqrt = math.sin, math.cos, math.pi, math.max, math.min, math.clamp, math.abs, math.exp, math.floor, math.sqrt
local TAU, Y, BIEL = 2 * pi, Vector3.yAxis, Color3.new(1, 1, 1)
local gladko, mix, los, wyjscie, sprezyscie = L.gladko, L.mix, L.los, L.wyjscie, L.sprezyscie
local O = {}
O.__index = O

-- barwa światła według szansy (te same progi co napis w Pokaz.luau)
local BARWY = { RGB(196, 222, 255), RGB(84, 230, 104), RGB(62, 162, 255), RGB(255, 84, 206), RGB(255, 178, 30) }
local BARWA_WAR = { gold = RGB(255, 190, 44), rainbow = RGB(255, 96, 190), diamond = RGB(120, 214, 255) }
local CIEPLE = RGB(255, 196, 64) -- orb przy pospolitym świetle: biały ginie na tle nieba
local CUKIERKI = { RGB(255, 96, 170), RGB(72, 190, 255), RGB(255, 204, 52), RGB(110, 226, 120), RGB(176, 120, 255) }
local function stopien(n) return if n >= 500 then 5 elseif n >= 80 then 4 elseif n >= 12 then 3 elseif n >= 4 then 2 else 1 end

---------------------------------------------------------------- przygotowanie siatek
local wzorKr -- krąg na ziemi
local function krag()
	if not wzorKr then wzorKr = S.obrecz(BIEL, 0.20, 0) end
	return wzorKr:Clone()
end
function O.przygotuj(strefa)
	Zwierzaki.przygotuj("kapsula")
	Zwierzaki.przygotuj("znak")
	if not wzorKr then krag() end
	for _, p in Katalog.PETY do if not strefa or p.strefa == strefa then Zwierzaki.przygotuj(p.id, "cien") end end
end

---------------------------------------------------------------- oś czasu
local ZAT, LAD = 0.42, 0.62 -- zatrzask pasa, lądowanie kapsuły
local WST = { { 0.86, 0.24, 0.16 }, { 1.24, 0.28, 0.30 }, { 1.66, 0.36, 0.50 } } -- wstrząsy: start, długość, siła (radiany)
local OTW, ORB, SPAD = 2.18, 2.28, 3.00 -- wieko, wylot orba, uderzenie w ziemię
local LOS0 = 3.12
local function osCzasu(s, w)
	local n = max(1, w.szansa or 1)
	local lg = math.log10(n)
	s.rz = max(stopien(n), (Katalog.RZADKOSCI[Katalog.wg.PETY[w.id].rzadkosc] or { nr = 1 }).nr)
	-- kroki losowania: na początku wszystkie wyniki wyglądają tak samo, potem szansa ucieka w górę coraz większymi skokami
	local ile = clamp(floor(8.5 + 2.1 * lg), 8, 22)
	local D = min(2.7, 1.15 + 0.32 * lg)
	s.kroki = {}
	local los4, ost = s.losowe, nil
	for i = 1, ile do
		local u = i / ile
		local v = if i == ile then n else max(1, floor(n ^ (u ^ 1.6) + 0.5))
		local id
		if i == ile then
			id = w.id
		else
			local k = floor(los(i, 3.1 + s.z) * #los4) + 1
			id = los4[k]
			if id == ost then id = los4[k % #los4 + 1] end
			if i == ile - 1 and id == w.id then
				for _, q in los4 do if q ~= w.id and q ~= ost then id = q end end
			end
		end
		ost = id
		s.kroki[i] = { t = LOS0 + D * (0.32 * (u - 1 / ile) + 0.68 * (u - 1 / ile) ^ 2.6), szansa = v, id = id, st = stopien(v) }
	end
	s.LK = s.kroki[ile].t
	s.ODS = s.LK + 0.42 + 0.10 * s.rz
	-- wielkość rośnie skokami
	s.wzrost = {}
	local kon = Katalog.wg.ROZMIARY[w.rozmiar] or Katalog.wg.ROZMIARY.normal
	s.kk = kon.skala
	local t = s.ODS + 0.50
	for _, r in Katalog.ROZMIARY do
		if (r.skala > 1 and r.skala <= kon.skala) or (r.skala < 1 and kon.skala < 1) then
			table.insert(s.wzrost, { t = t, k = r.skala })
			t += 0.30
		end
	end
	s.KY = max(s.ODS + 0.75 + 0.18 * s.rz, (if #s.wzrost > 0 then s.wzrost[#s.wzrost].t + 0.62 + 0.08 * s.rz else 0)) -- zwierzak zmienia się w światło
	s.KON = s.KY + 0.62
	s.CH = { zatrzask = ZAT, ladowanie = LAD, wstrzasy = { WST[1][1], WST[2][1], WST[3][1] }, otwarcie = OTW, spadek = SPAD, kroki = s.kroki, odsloniecie = s.ODS, wzrost = s.wzrost, powrot = s.KY, koniec = s.KON }
end

---------------------------------------------------------------- ustawienie sceny: gdzie stanie kapsuła, zwierzak i kamera
-- F: od sceny do widza, P: w prawo na ekranie. Wybiera kąt najbliższy obecnej kamerze, przy którym nic nie wypada poza boisko i kotek nie zasłania.
local function ulozenie(s, a, kam)
	local B, K = a.pilka.Position, a.kotek.Position
	local plasko = V3(1, 0, 1)
	s.y = K.Y
	local f0 = (kam.Position - B) * plasko
	f0 = if f0.Magnitude > 0.5 then f0.Unit else (-kam.LookVector * plasko).Unit
	local CI = Boisko.CF:Inverse()
	local bp = CI * B
	local naBoisku = abs(bp.X) < Boisko.SZER + 6 and bp.Z > -Boisko.DL - 6 and bp.Z < Boisko.TYL + 6
	local function poza(p, m) -- o ile studów punkt wystaje poza boisko
		if not naBoisku then return 0 end
		local q = CI * p
		return max(0, abs(q.X) - (Boisko.SZER - m)) + max(0, q.Z - (Boisko.TYL - m)) + max(0, 4 + m - Boisko.DL - q.Z)
	end
	local r1 = Zwierzaki.dane(a.wynik.id).r
	local rk = r1 * max(1, s.kk)
	local wys = Zwierzaki.dane(a.wynik.id).wys * s.kk
	s.fovK = if s.kk > 3 then 56 else 50 -- kolosalny: trochę szerszy kadr zamiast cofania się za trybuny
	local dal = clamp(wys / (1.04 * math.tan(math.rad(s.fovK / 2))), 9.0, 19)
	s.wysL = 0 -- najwyższa sylwetka w losowaniu
	for _, id in s.losowe do s.wysL = max(s.wysL, Zwierzaki.dane(id).wys) end
	-- o ile kotek nachodzi na coś szerokiego na w, widziane z punktu P (0: wcale)
	local function zaslania(P, F, R, X, w)
		local a, b = K - P, X - P
		local da, db = -a:Dot(F), -b:Dot(F)
		if da > db or da < 0.5 then return if da > db then 0 else 1 end
		return max(0, 1.9 / da + w / db - abs(a:Dot(R) / da - b:Dot(R) / db))
	end
	local naj, wyn = 1e9, nil
	for kat = -180, 160, 20 do
		local F = KAT(0, math.rad(kat), 0) * f0
		local R = Y:Cross(F)
		for _, st in { 1, -1 } do
			for _, dod in { 0, 1.6 } do -- dod: kapsuła odskakuje dalej w bok, gdy przy linii boiska nie da się inaczej
				local C = B + R * (st * (1.7 + dod)) + F * 1.5
				local Q = C + R * (st * 3.4) + F * 1.2
				local Q2 = Q + R * (st * (rk - r1) * 0.95) - F * ((rk - r1) * 0.45)
				local P1, P2, P3 = C + F * 9, Q + F * 8.2, Q2 + F * dal
				local kara = abs(kat) * 0.018 + dod * 0.5 + 1.5 * (poza(P3, 1.5) + poza(P1, 1.0) + poza(P2, 1.0)) + 3 * poza(Q2, rk + 1) + 2 * poza(C, 3)
				-- kotek: z boku w tle, twarzą do kapsuły, po drugiej stronie niż zwierzak, nigdy przed tym, na co patrzymy
				kara += max(0, 2.6 + (K - C):Dot(R) * st) * 0.9 + max(0, (K - C):Dot(F) + 3.0) * 1.2
				local zas = zaslania(P1, F, R, C, 1.6) + zaslania(P2, F, R, Q, 1.4) + 0.6 * zaslania(P2, F, R, C, 1.6) + zaslania(P3, F, R, Q2, rk)
				if zas > 0 then kara += 2 + 14 * zas end
				if kara < naj then naj, wyn = kara, { F = F, R = R, st = st, C = C, Q = Q, Q2 = Q2 } end
			end
		end
	end
	for k, v in wyn do s[k] = v end
	local function naZiemi(p) return V3(p.X, s.y, p.Z) end
	s.C, s.Q, s.Q2 = naZiemi(s.C), naZiemi(s.Q), naZiemi(s.Q2)
	s.B, s.K, s.dal, s.wysK, s.rk = B, K, dal, wys, rk
	s.kam0 = kam
	s.przod = CFrame.lookAlong(Vector3.zero, s.F).Rotation -- przodem do widza
end

---------------------------------------------------------------- budowa
local function smuga(s, k0, z, dysk, le)
	local x = L.Smuga.nowa(s.kotwica, k0, k0, z, dysk)
	x.b.LightEmission = le or 0.35 -- w dziennym świetle pełna emisja robi z każdej barwy biel
	return x
end
local function barwa(x, c)
	if x.kol ~= c then
		x.kol = c
		x.b.Color = ColorSequence.new(c)
	end
end
local function kula(dom, kolor, mat)
	local p = Instance.new("Part")
	p.Shape, p.Color, p.Material, p.Size = Enum.PartType.Ball, kolor, mat or Enum.Material.SmoothPlastic, V3(0.3, 0.3, 0.3)
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency, p.Parent = true, false, false, false, false, 1, dom
	return p
end
local ISKRY, PROM, KONF = 26, 12, 22
local function zbuduj(s, a)
	local dom = s.dom
	local o = kula(dom, BIEL)
	o.Name, o.CFrame, s.kotwica = "Kotwica", CF(), o -- smugi mają położenia świata, więc ta część nie rusza się z zera
	s.kaps = {}
	for _, w in Siatka.wzor(Zwierzaki.dane("kapsula"), "zwykly") do
		local m = w.m:Clone()
		m.Parent = dom
		s.kaps[w.kosc] = { m = m, b = m.Size }
	end
	s.zar = Instance.new("Part") -- światło w misce
	s.zar.Shape, s.zar.Material, s.zar.Color = Enum.PartType.Cylinder, Enum.Material.Neon, RGB(255, 244, 206)
	s.zar.Anchored, s.zar.CanCollide, s.zar.CanTouch, s.zar.CanQuery, s.zar.CastShadow, s.zar.Transparency, s.zar.Parent = true, false, false, false, false, 1, dom
	s.kregi = {}
	for i = 1, 4 do -- 1–2: krąg pod sylwetką, 3–4: fale
		local m = krag()
		m.Transparency, m.Parent = 1, dom
		s.kregi[i] = { m = m, b = m.Size }
	end
	s.luna, s.luna2, s.blysk = smuga(s, BIEL, -2.5, true), smuga(s, BIEL, -1.5, true), smuga(s, BIEL, 2.0, true, 0.8)
	s.slup = { smuga(s, BIEL, -0.6), smuga(s, BIEL, -0.3, nil, 0.7) }
	s.prom, s.isk, s.konf = {}, {}, {}
	for i = 1, PROM do s.prom[i] = smuga(s, BIEL, -3) end
	for i = 1, ISKRY do s.isk[i] = smuga(s, BIEL, 0.5, nil, 0.6) end
	for i = 1, KONF do s.konf[i] = kula(dom, CUKIERKI[i % #CUKIERKI + 1]) end
	s.orb, s.orbL, s.orbB = kula(dom, RGB(255, 250, 226), Enum.Material.Neon), smuga(s, BIEL, -0.3, true, 0.08), smuga(s, BIEL, 0.8, true, 0.5)
	s.ogon = L.Wstega.nowa(o, 6, { { k0 = BIEL, w = 1, a = 0.75, le = 0.08, z = -0.1 }, { k0 = BIEL, w = 0.42, a = 0.95, le = 0.4 } })
	s.latarnia = kula(dom, BIEL)
	s.lampa = Instance.new("PointLight")
	s.lampa.Range, s.lampa.Brightness, s.lampa.Shadows, s.lampa.Parent = 16, 0, false, s.latarnia
	s.syl = {}
	for _, id in s.losowe do s.syl[id] = Zwierzaki.sama(id) end
	if s.po then return end -- usunięte w trakcie budowy: nic nie może zostać w Lighting ani w Workspace
	s.cc = Instance.new("ColorCorrectionEffect")
	s.cc.Name, s.cc.Enabled, s.cc.Parent = "SwiatloOtwierania", false, Lighting
	dom.Parent = workspace
	s.gotowe = true
end

function O.graj(a)
	local w = a.wynik
	local s = setmetatable({ t = 0, tempo = 1, wynik = w, napis = a.napis or function() end, dom = Instance.new("Folder"), z = (os.clock() * 7.13) % 50, nrKroku = 0, czeka = 0 }, O)
	s.dom.Name = "Otwieranie"
	local pet = Katalog.wg.PETY[w.id]
	s.losowe = {}
	for _, p in Katalog.PETY do if p.strefa == pet.strefa then table.insert(s.losowe, p.id) end end
	osCzasu(s, w)
	local kam = a.kamera
	kam = if typeof(kam) == "Instance" then kam.CFrame elseif typeof(kam) == "CFrame" then kam else workspace.CurrentCamera.CFrame
	ulozenie(s, a, kam)
	s.pilka = a.pilka
	-- barwa światła w szparach daje nadzieję, ale nie zdradza: może pokazać trochę więcej albo mniej, niż wypadnie
	local h = clamp(s.rz + floor(los(1, s.z) * 3) - 1, 1, 5)
	s.nadzieja = { 1, max(1, floor((1 + h) / 2)), h }
	task.spawn(function()
		zbuduj(s, a)
		if s.po then s:usun() end
	end)
	task.spawn(function() -- właściwy zwierzak buduje się w czasie wstrząsów
		local z = Zwierzaki.nowy(w.id, w.wariant, 1)
		if s.po then return z:usun() end
		s.pet = z
	end)
	return s
end
function O:usun()
	self.po = true
	if self.cc then self.cc:Destroy() end
	for _, z in self.syl or {} do z:usun() end
	if self.pet then self.pet:usun() end
	self.dom:Destroy()
end
function O:przyspiesz() -- reszta w ok. 1,5 s: krótko do wyniku, a sam wynik da się jeszcze przeczytać
	if self.szybko then return end
	self.szybko = true
end

---------------------------------------------------------------- kapsuła
function O:_kapsula(t)
	local s = self
	local x = min(1, t / LAD)
	local k = mix(1.8, 2.7, gladko(0.15, LAD, t))
	-- skok od nogi kotka: łuk, dwa obroty i lądowanie przodem do widza
	local p0, p1 = s.B, s.C + Y * (0.5 * 2.7)
	local p = p0:Lerp(p1, gladko(0, 1, x)) + Y * (4 * x * (1 - x) * 2.0)
	local rot = CFrame.fromAxisAngle(s.R, -2 * TAU * (1 - wyjscie(1 - x, 1.6)) * (if x < 1 then 1 else 0)) * s.pilka.Rotation:Lerp(s.przod, gladko(0.1, 0.95, x))
	local e = t - LAD
	local zgn = if e > 0 then 0.26 * exp(-7 * e) * cos(e * 21) else 0
	-- wstrząsy
	local ziem = CF()
	for i, w in WST do
		local u = (t - w[1]) / w[2]
		if u > 0 and u < 1 then
			local ob = sin(pi * u) ^ 0.7
			ziem = CF(s.R * (0.16 * i * sin(TAU * 2 * u) * ob) + Y * (0.16 * i * i * 0.5 * max(0, sin(pi * u)))) * CFrame.fromAxisAngle(s.F, w[3] * sin(TAU * (1.5 + 0.5 * i) * u) * ob)
			zgn += 0.05 * i * sin(TAU * 2 * u)
		elseif u >= 1 and u < 2 then
			zgn += 0.05 * i * exp(-4 * (u - 1)) * cos((u - 1) * 12)
		end
	end
	-- skupienie tuż przed otwarciem: przysiad i drżenie
	local sk = gladko(OTW - 0.22, OTW - 0.03, t) * (1 - gladko(OTW - 0.03, OTW + 0.06, t))
	zgn += 0.20 * sk
	local od = t - OTW
	if od > 0 then zgn -= 0.24 * exp(-6 * od) * cos(od * 17) end
	local zn = 1 - gladko(s.KY - 0.05, s.KY + 0.30, t) -- na końcu znika razem ze zwierzakiem
	k *= zn
	local sy = V3(1 + zgn * 0.55, 1 - zgn, 1 + zgn * 0.55)
	local dol = V3(0, -0.5 * k * zgn, 0)
	local M = ziem.Rotation
	local G = CF(p + ziem.Position + dol + Y * (0.5 * k - 0.5 * mix(1.8, 2.7, gladko(0.15, LAD, t))) * (if t > LAD then 1 else 0)) * M * rot
	local function czesc(n, cf, sk2)
		local c = s.kaps[n]
		c.m.CFrame = cf
		c.m.Size = c.b * sy * k * (sk2 or 1)
		c.m.Transparency = if zn < 0.02 or sk2 == 0 then 1 else 0
	end
	czesc("Dol", G)
	-- wieko: połówki na zawiasach po bokach
	local kat = if od > 0 then 1.80 * (1 - exp(-7 * od) * cos(od * 13)) else 0.05 * sk
	for q, n in { [-1] = "GoraL", [1] = "GoraP" } do
		czesc(n, G * CF(V3(q * 0.5, 0, 0) * k * sy) * KAT(0, 0, -q * kat))
	end
	-- pas zaciska się z rozmachu, medal wskakuje z przodu
	local u = (t - 0.22) / (ZAT - 0.22)
	czesc("Pas", G, if u <= 0 then 0 else 1 + 0.55 * (1 - min(1, u)) ^ 1.5 + (if u > 1 then -0.05 * exp(-(t - ZAT) * 14) else 0))
	local v = clamp((t - ZAT + 0.05) / 0.13, 0, 1)
	local zam = G * CF(V3(0, 0, -0.55 - 0.9 * (1 - v)) * k * sy)
	if od > 0 then -- przy otwarciu medal odskakuje ku widzowi i spada na trawę
		local d = min(od, 0.62)
		local wys = 0.5 * k + 4.6 * d - 0.5 * 26 * d * d
		zam = CF(s.C + s.F * (0.55 * k + 2.1 * d) - s.R * (s.st * 1.5 * d) + Y * max(0.10, wys)) * s.przod * KAT(-pi / 2 * min(1, d / 0.62) - TAU * (d / 0.62), 0, 0)
	end
	czesc("Zamek", zam, if v <= 0 then 0 else sprezyscie(v) * 1.0)
	-- światło w środku
	local sw = if od > 0 then gladko(0, 0.10, od) * (1 - 0.55 * gladko(0.5, 1.6, od)) * zn else 0
	s.zar.Transparency = 1 - sw
	s.zar.Size = V3(0.05, 0.86 * k + 0.01, 0.86 * k + 0.01)
	s.zar.CFrame = G * CF(0, -0.10 * k, 0) * KAT(0, 0, pi / 2)
	return p + ziem.Position, k
end

---------------------------------------------------------------- jedna chwila
function O:_orb(t) -- wylot z kapsuły, wysoki łuk, szybki spadek w miejsce zwierzaka
	local x = clamp((t - ORB) / (SPAD - ORB), 0, 1)
	local a, b = self.C + Y * 1.2, self.Q + Y * 0.35
	local w = mix(x, x * x, 0.35)
	return a:Lerp(b, w) + Y * (4.4 * 4 * w * (1 - w))
end
function O:_powrot(t) -- światło wraca do kotka
	local x = gladko(self.KY + 0.18, self.KON - 0.04, t)
	local a, b = self.Q2 + Y * (0.5 * self.wysK), self.K + Y * 2.6
	return a:Lerp(b, x) + Y * (2.6 * 4 * x * (1 - x))
end
local function skala(s, t) -- wielkość zwierzaka po odsłonięciu
	local k = 1
	for _, w in s.wzrost do
		if t > w.t then k = mix(k, w.k, sprezyscie(min(1, (t - w.t) / 0.26))) end
	end
	return k
end
function O:_rysuj(t)
	local s = self
	local kam, _ = s:kamera()
	L.kamera(kam.Position)
	local bok = kam.RightVector
	local kp, kk = s:_kapsula(t)
	local ODS, KY = s.ODS, s.KY
	local cw = BARWA_WAR[s.wynik.wariant]
	local wynB = BARWY[s.rz]
	local od, eo = t - OTW, t - ODS

	-- który krok losowania trwa
	local nr = 0
	for i, k in s.kroki do if t >= k.t then nr = i end end
	local krok = s.kroki[nr]
	local ek = if krok then t - krok.t else 0
	local stk = if krok then krok.st else 1
	local kolL = BARWY[stk]

	-- przygaszenie świata, żeby światło było widać w dzień
	local ciemno = gladko(1.5, OTW, t) * (1 - gladko(KY, s.KON - 0.05, t))
	s.cc.Enabled = ciemno > 0.01
	s.cc.Brightness, s.cc.Contrast, s.cc.Saturation = -0.07 * ciemno, 0.04 * ciemno, 0.06 * ciemno
	s.cc.TintColor = BIEL:Lerp(RGB(222, 216, 250), ciemno)

	-- łuna kapsuły: rośnie z każdym wstrząsem, szczyt przy otwarciu
	local moc, kolK = 0, BARWY[1]
	for i, w in WST do
		local u = (t - w[1]) / w[2]
		if u > 0 then
			moc = max(moc, (0.16 + 0.16 * i) * (if u < 1 then sin(pi * min(1, u)) ^ 0.6 else 0) + 0.07 * i * (if t < OTW then 1 else 0))
			kolK = BARWY[s.nadzieja[i]]
		end
	end
	if od > 0 then moc = 0.85 * exp(-1.4 * od) end
	moc *= 1 - gladko(KY - 0.4, KY, t)
	local jas = kolK:Lerp(BIEL, 0.35)
	barwa(s.luna, kolK)
	s.luna:dysk(kp - kam.LookVector * -0.4, bok, 2.6 + 2.2 * moc, min(0.8, moc))
	-- słup światła z miski
	for i, x in s.slup do
		local a = if od > 0 then gladko(0, 0.09, od) * (1 - gladko(0.28 + 0.12 * i, 0.95 + 0.15 * i, od)) else 0
		barwa(x, if i == 1 then kolK else jas)
		x:pokaz(s.C + Y * 0.9, s.C + Y * (1.2 + 7.5 * wyjscie(clamp(od / 0.35, 0, 1), 3)), (if i == 1 then 2.0 else 0.9), (if i == 1 then 4.6 else 1.8), a * (if i == 1 then 0.75 else 0.9), 0)
	end

	-- orb: najpierw z kapsuły, na końcu do kotka
	local lot = t >= ORB and t < SPAD + 0.02
	local pow = t > KY + 0.14 and t < s.KON
	if lot or pow then
		local f = if lot then function(q) return s:_orb(q) end else function(q) return s:_powrot(q) end
		local p = f(t)
		local wl = if lot then gladko(ORB, ORB + 0.10, t) else gladko(KY + 0.14, KY + 0.28, t) * (1 - gladko(s.KON - 0.07, s.KON, t))
		local r = (0.40 + 0.05 * sin(t * 24)) * wl
		local kb = if lot then (if kolK == BARWY[1] then CIEPLE else kolK) else (cw or (if s.rz == 1 then CIEPLE else wynB))
		s.orb.Transparency, s.orb.Size, s.orb.CFrame = 0, V3(1, 1, 1) * max(0.05, 2 * r), CF(p)
		barwa(s.orbL, kb)
		s.orbL:dysk(p, bok, 2.6 * wl, wl)
		s.orbB:dysk(p, bok, 0.85 * wl, 0.8 * wl)
		s.orb.Color = kb:Lerp(BIEL, 0.35)
		if s.ogonK ~= kb then
			s.ogonK = kb
			for q, d in s.ogon.warstwy do for _, b in d.seg do b.Color = ColorSequence.new(if q == 1 then kb else kb:Lerp(BIEL, 0.6)) end end
		end
		s.ogon:pokaz(function(u) return f(t - 0.26 * u) end, function(u) return (1 - u) * 1.25 + 0.05, wl * (1 - u) end)
	else
		s.orb.Transparency = 1
		s.orbL:schowaj()
		s.orbB:schowaj()
		s.ogon:schowaj()
	end

	-- krąg pod sylwetką i fale: lądowanie orba, zmiana barwy przy progu szansy, odsłonięcie, wzrost
	local kolW = if eo > 0 then cw or wynB else kolL
	local kP = if t > ODS then skala(s, t) else 1
	local Qt = s.Q:Lerp(s.Q2, if #s.wzrost > 0 and s.kk > 1 then clamp((kP - 1) / (s.kk - 1), 0, 1) else (if s.kk < 1 then gladko(ODS + 0.5, ODS + 0.8, t) else 0))
	local widK = gladko(SPAD, SPAD + 0.15, t) * (1 - gladko(KY + 0.05, KY + 0.35, t))
	local puls = if krok and eo < 0 then exp(-9 * ek) else 0
	for i = 1, 2 do
		local c = s.kregi[i]
		local r = (if i == 1 then 1.55 else 1.95) * max(1, kP * 0.92) * (1 + 0.10 * puls + 0.03 * sin(t * 4 + i)) * sprezyscie(clamp((t - SPAD) / 0.3, 0, 1))
		c.m.Transparency = 1 - widK * (if i == 1 then 0.95 else 0.45)
		c.m.Color = if i == 1 then kolW:Lerp(BIEL, 0.25 + 0.4 * puls) else kolW
		c.m.Size = V3(c.b.X * r, c.b.Y, c.b.Z * r)
		c.m.CFrame = CF(Qt + Y * (0.07 + 0.02 * i))
	end
	local fale = {}
	local function fala(t0, r, dl, kol, miejsce) if t >= t0 and t < t0 + dl then table.insert(fale, { (t - t0) / dl, r, kol, miejsce or Qt }) end end
	fala(ZAT, 2.2, 0.35, RGB(255, 200, 70), kp - Y * 0.0)
	fala(OTW, 5.0, 0.55, jas, s.C)
	fala(SPAD, 4.2, 0.45, jas)
	local st0 = 1
	for _, k in s.kroki do
		if k.st > st0 then
			st0 = k.st
			if t < ODS then fala(k.t, 3.0 + 0.5 * k.st, 0.40, BARWY[k.st]) end
		end
	end
	fala(ODS, 5.5 + 1.2 * s.rz, 0.60, kolW)
	if s.rz >= 3 then fala(ODS + 0.12, 7.5 + 1.4 * s.rz, 0.75, BIEL:Lerp(kolW, 0.5)) end
	for _, w in s.wzrost do fala(w.t, 2.2 + 2.4 * w.k, 0.45, kolW) end
	for i = 3, 4 do
		local c, f = s.kregi[i], fale[#fale - (i - 3)]
		if f then
			local r = 0.6 + f[2] * wyjscie(f[1], 3)
			c.m.Transparency = 1 - 0.95 * (1 - f[1]) ^ 1.4
			c.m.Color = f[3]
			c.m.Size = V3(c.b.X * r, c.b.Y, c.b.Z * r)
			c.m.CFrame = CF(f[4].X, s.y + 0.14 + 0.02 * i, f[4].Z)
		else
			c.m.Transparency = 1
		end
	end

	-- sylwetki
	local pokazS = krok or (t >= SPAD and s.kroki[1])
	local jaki = if t >= SPAD and eo < 0 and pokazS then pokazS.id else nil
	if s.bylS ~= jaki then
		if s.bylS then s.syl[s.bylS]:pokaz(false) end
		if jaki then s.syl[jaki]:pokaz(true, s.dom) end
		s.bylS = jaki
	end
	local napiecie = gladko(s.LK + 0.10, ODS - 0.10, t) -- ostatnia sylwetka drży, światło się zbiera
	if jaki then
		local z = s.syl[jaki]
		local wej = sprezyscie(clamp((t - SPAD) / 0.24, 0, 1))
		local pod = if krok then exp(-11 * ek) else 0
		local ost = nr == #s.kroki
		z:rozmiar(max(0.05, 1.0 * wej * (1 + 0.16 * pod * (if ost then 1.6 else 1) - 0.14 * gladko(ODS - 0.14, ODS, t))))
		local dr = napiecie * 0.055
		z:ustaw(CF(s.Q + s.R * (dr * sin(t * 71)) + Y * (0.25 * pod)) * s.przod * KAT(0, -0.30 * s.st + 0.5 * pod * (if nr % 2 == 0 then 1 else -1), dr * 0.8 * sin(t * 63)), { t = t, oko = kam.Position })
	end

	-- właściwy zwierzak
	if s.pet then
		local widP = eo >= 0 and t < KY + 0.30
		if s.bylP ~= widP then
			s.pet:pokaz(widP, s.dom)
			s.bylP = widP
		end
		if widP then
			local wy = 1 - gladko(KY + 0.08, KY + 0.28, t)
			local k = kP * (0.55 + 0.45 * sprezyscie(clamp(eo / 0.24, 0, 1))) * max(0.03, wy)
			s.pet:rozmiar(k)
			-- radosny skok z obrotem, przy każdym wzroście przysiad i kolejny podskok
			local sk, zg, kr = 0, 0, 0
			local x = eo / 0.62
			if x < 1 then sk, kr = 4 * x * (1 - x) * 1.7, TAU * gladko(0, 1, x) end
			zg = max(0, exp(-9 * abs(eo - 0.66)) * (if eo > 0.60 then 1 else 0))
			for _, w in s.wzrost do
				local q = (t - w.t) / 0.28
				if q > 0 and q < 1 then sk += 4 * q * (1 - q) * 0.45 * w.k end
				if q > 1 and q < 2 then zg = max(zg, sin(pi * (q - 1))) end
			end
			local ostT = if #s.wzrost > 0 then s.wzrost[#s.wzrost].t + 0.35 else ODS + 0.8
			local q = (t - ostT) / 0.5
			if q > 0 and q < 1 and t < KY then sk += 4 * q * (1 - q) * 0.55 * sqrt(kP) end
			if t > KY then sk += 1.2 * gladko(KY, KY + 0.25, t) * kP end
			s.pet:ustaw(CF(Qt) * s.przod * KAT(0, -0.30 * s.st + kr, 0), { t = t, skok = sk, zgniot = zg, radosc = max(0, 1 - max(0, eo - 0.7) * 0.6), patrz = 0.12 * s.st })
		end
	end

	-- światło za zwierzakiem: przed odsłonięciem zbiera się, potem promienie według rzadkości
	local srP = Qt + Y * (0.52 * Zwierzaki.dane(s.wynik.id).wys * kP)
	local lun = if t < SPAD then 0 elseif eo < 0 then 0.22 + 0.10 * stk * 0.6 + 0.20 * puls + 0.35 * napiecie else (0.45 + 0.08 * s.rz) * exp(-0.55 * eo)
	lun *= widK
	barwa(s.luna2, kolW)
	s.luna2:dysk(srP + kam.LookVector * 1.2, bok, (2.6 + 0.35 * s.rz * (if eo > 0 then 1 else 0)) * max(1, kP) * (1 + 0.15 * puls), min(0.9, lun))
	barwa(s.blysk, if t < ODS then jas else (cw or wynB):Lerp(BIEL, 0.6))
	local bl, br, bp = 0, 1, srP
	if od > 0 and od < 0.30 then bl, br, bp = 0.9 * (1 - od / 0.30) ^ 1.5, 1.6 + 2.6 * wyjscie(od / 0.30, 3), s.C + Y * 1.6 end
	if t > SPAD and t < SPAD + 0.25 then local q = (t - SPAD) / 0.25 bl, br, bp = 0.8 * (1 - q) ^ 1.5, 1.2 + 1.6 * q, s.Q + Y * 0.9 end
	if eo > -0.03 and eo < 0.34 then local q = clamp(eo / 0.34, 0, 1) bl, br = (1 - q) ^ 1.6, 2.2 + (1.6 + 0.35 * s.rz) * wyjscie(q, 3) end
	s.blysk:dysk(bp, bok, br, bl)
	local ilePr = if s.rz <= 1 then 0 elseif s.rz == 2 then 6 elseif s.rz == 3 then 8 else PROM
	local gora = kam.UpVector
	for i, x in s.prom do
		local a = if eo > 0 and i <= ilePr then gladko(0, 0.12, eo) * widK * (if s.rz >= 4 then 0.42 + 0.35 * exp(-1.2 * eo) else 0.55 * exp(-2.6 * eo)) else 0
		if a < 0.01 then
			x:schowaj()
		else
			local f = i / ilePr * TAU + t * 0.35 + 0.15 * sin(t * 0.9 + i)
			local d = bok * cos(f) + gora * sin(f)
			local dl = (3.4 + 0.5 * s.rz + 0.8 * los(i, 5)) * max(1, kP * 0.8) * wyjscie(min(1, eo / 0.4), 3)
			local sr = srP + kam.LookVector * 1.6
			barwa(x, if s.wynik.wariant == "rainbow" then CUKIERKI[i % 5 + 1] elseif i % 2 == 0 then kolW else kolW:Lerp(BIEL, 0.4))
			x:pokaz(sr + d * 0.6, sr + d * dl, 0.25, 0.42 * dl, a, 0)
		end
	end

	-- iskry: przy otwarciu tryskają z miski, przed odsłonięciem lecą do środka, potem rozpryskują się
	for i, x in s.isk do
		local a1, a2, a3 = los(i, 1), los(i, 2), los(i, 3)
		local f = TAU * (i / ISKRY + 0.05 * a1)
		if t > OTW and od < 0.8 then
			local v = V3(cos(f) * (1.2 + 2.2 * a2), 6.5 + 4.5 * a3, sin(f) * (1.2 + 2.2 * a2))
			local q = od - 0.10 * a1
			local function m(q2) return s.C + Y * 1.2 + v * q2 - Y * (9 * q2 * q2) end
			barwa(x, if i % 3 == 0 then BIEL else jas)
			x:pokaz(m(q), m(max(0, q - 0.045)), 0.20, 0.05, if q > 0 then sin(pi * clamp(q / 0.70, 0, 1)) ^ 0.7 else 0, 0)
		elseif eo < 0 and t > s.LK then
			local cz = ODS - 0.10 - s.LK
			local q = ((t - s.LK) / cz * 1.6 + a1) % 1
			local wid = sin(pi * q) * gladko(s.LK, s.LK + 0.2, t) * (1 - gladko(ODS - 0.16, ODS - 0.06, t))
			local d = V3(cos(f + q * 1.6), 0.10 + 0.6 * a2, sin(f + q * 1.6))
			local r = 0.6 + (2.0 + 0.8 * a3) * (1 - q) ^ 1.4
			barwa(x, kolW:Lerp(BIEL, 0.3 * a2))
			x:pokaz(srP + d * r, srP + d * (r + 0.45 * (1.2 - q)), 0.16, 0.30, wid * (0.5 + 0.1 * s.rz), 0)
		elseif eo > 0 and eo < 1.0 and i <= 6 + 4 * s.rz then
			local d = V3(cos(f), 0.25 + 1.1 * a2, sin(f)).Unit
			local v = (4.0 + 0.8 * s.rz) * (0.6 + 0.6 * a3)
			local function m(q) return srP + d * (0.8 + v * (1 - exp(-3.2 * q)) / 2.0) - Y * (2.2 * q * q) end
			barwa(x, if s.wynik.wariant == "rainbow" then CUKIERKI[i % 5 + 1] else kolW:Lerp(BIEL, 0.5 * a2))
			x:pokaz(m(eo), m(max(0, eo - 0.05)), 0.24, 0.05, (1 - clamp(eo / (0.6 + 0.4 * a1), 0, 1)) ^ 1.2, 0)
		else
			x:schowaj()
		end
	end
	-- cukrowe konfetti przy rzadkich wynikach: kulki odbijają się od trawy
	local ileK = if s.rz >= 5 then KONF elseif s.rz == 4 then 14 else (if s.rz == 3 then 7 else 0)
	for i, p in s.konf do
		local q = eo - 0.04 * los(i, 9)
		local zycie = 1.5 + 0.5 * los(i, 8)
		if q <= 0 or q > zycie or i > ileK then
			if p.Transparency < 1 then p.Transparency = 1 end
		else
			local f = TAU * (i / ileK + 0.06 * los(i, 4))
			local v, vy = 2.0 + 3.4 * los(i, 5), 8 + 5 * los(i, 6)
			local g, h, tt = 24, 0, q
			local y0 = 0.5
			-- pierwszy lot, potem dwa niższe odbicia
			local t1 = (vy + sqrt(vy * vy + 2 * g * y0)) / g
			if tt < t1 then
				h = y0 + vy * tt - g / 2 * tt * tt
			else
				tt -= t1
				local vb = (g * t1 - vy) * 0.42
				if tt > 2 * vb / g then
					tt -= 2 * vb / g
					vb *= 0.4
				end
				h = max(0, vb * tt - g / 2 * tt * tt)
			end
			local r = (0.16 + 0.12 * los(i, 7)) * min(1, q / 0.08) * (1 - gladko(zycie - 0.35, zycie, q))
			p.Transparency = 0
			p.Size = V3(1, 1, 1) * max(0.05, 2 * r)
			p.CFrame = CF(s.Q + V3(cos(f), 0, sin(f)) * (1.2 + v * (1 - exp(-1.1 * q))) + Y * (h + r))
		end
	end

	-- lampa idzie za światłem
	local lm, lp, lk = moc * 0.8, s.C + Y * 1.8, kolK
	if t > SPAD then lm, lp, lk = lun * 2.4 + (if eo > 0 then 2.5 * exp(-5 * eo) else 0), Qt + Y * 2.2 + s.F * 1.6, kolW end
	s.latarnia.CFrame = CF(lp)
	s.lampa.Brightness, s.lampa.Color = lm, lk
end

---------------------------------------------------------------- kamera: spokojny dojazd do kapsuły, przejście na zwierzaka, odjazd przy odsłonięciu dużego
-- Górna trzecia część ekranu jest na szansę i nazwę: zwraca wysokość, na którą patrzy kamera z wysokości h i odległości dal,
-- żeby czubek zwierzaka (wys) był najwyżej 25% połowy ekranu nad środkiem.
local function celuj(h, dal, wys, fov)
	local tg = math.tan(math.rad(fov / 2))
	local czubek = math.atan((wys - h) / dal) - math.atan(0.25 * tg)
	local srodek = math.atan((0.5 * wys - h) / dal) + math.atan(0.24 * tg)
	return h + dal * math.tan(max(czubek, srodek))
end
function O:kamera()
	local s, t = self, self.t
	local a = s.kam0
	local function widok(cel, dal, h, wys, fov) return cel + s.F * dal + Y * h, cel + Y * celuj(h, dal, wys, fov) end
	local p1, c1 = widok(s.C + s.R * (s.st * 0.2), mix(9.6, 8.2, gladko(0.6, OTW, t)), 3.6, 3.2, 50)
	local d2 = mix(9.0, 8.0, gladko(SPAD, s.LK, t)) - 0.7 * gladko(s.LK, s.ODS - 0.05, t)
	local p2, c2 = widok(s.Q - s.R * (s.st * 0.35), d2, 3.3, s.wysL + 0.25, 50)
	local p3, c3 = widok(s.Q2, s.dal, 2.4 + 0.30 * s.wysK, s.wysK, s.fovK)
	local w2 = gladko(OTW + 0.05, SPAD + 0.10, t)
	local w3 = gladko(s.ODS - 0.02, s.ODS + (if s.kk > 1.2 then 0.95 else 0.45), t)
	local p, c = p1:Lerp(p2, w2):Lerp(p3, w3), c1:Lerp(c2, w2):Lerp(c3, w3)
	c += Y * (1.3 * sin(pi * clamp((t - ORB) / (SPAD - ORB), 0, 1)) ^ 2) -- za orbem w powietrzu
	local w1 = gladko(0, 1.45, t)
	if w1 < 1 then -- dojazd po łuku dookoła kapsuły, żeby nie przejechać przez kotka
		local v0, v1 = a.Position - s.C, p - s.C
		local r0, r1 = sqrt(v0.X * v0.X + v0.Z * v0.Z), sqrt(v1.X * v1.X + v1.Z * v1.Z)
		local k0 = math.atan2(v0.X, v0.Z)
		local d = (math.atan2(v1.X, v1.Z) - k0 + pi) % TAU - pi
		if r0 < 1 then d, k0 = 0, k0 + d end
		local k, r = k0 + d * w1, mix(r0, r1, w1)
		p = s.C + V3(sin(k) * r, mix(v0.Y, v1.Y, w1), cos(k) * r)
		c = (a.Position + a.LookVector * v0.Magnitude):Lerp(c, gladko(0, 0.9, t))
	end
	local fov = mix(50, s.fovK, w3) - 1.8 * exp(-7 * max(0, t - s.ODS)) * (if t > s.ODS then 1 else 0)
	return CFrame.lookAt(p, c), fov
end

function O:ustaw(dt)
	local s = self
	if s.po then return true end
	if not s.gotowe then -- pierwsze użycie: siatki jeszcze się budują, scena czeka na pierwszej klatce
		s.czeka += dt
		if s.czeka > 6 then
			s.napis("wynik", s.wynik)
			s.napis("koniec")
			s:usun()
			return true
		end
		return false
	end
	local tempo = 1
	if s.szybko then tempo = if s.t < s.ODS then max(1, (s.ODS - (s.tS or s.t)) / 0.5) else max(1, (s.KON - max(s.ODS, s.tS or 0)) / 0.95) end
	if s.szybko and not s.tS then s.tS = s.t end
	local t = s.t + dt * tempo
	if s.t < s.ODS and t >= s.ODS and not s.pet then t = s.ODS - 0.001 end -- zwierzak jeszcze się buduje
	s.t = t
	-- napisy: "tasma" przy każdej nowej sylwetce, "wynik" przy odsłonięciu, "koniec" na końcu
	local nr = s.nrKroku
	while s.kroki[nr + 1] and t >= s.kroki[nr + 1].t do nr += 1 end
	if nr > s.nrKroku then
		s.nrKroku = nr
		if t < s.ODS then s.napis("tasma", { szansa = s.kroki[nr].szansa, nazwa = "???", nr = nr, ile = #s.kroki }) end
	end
	if t >= s.ODS and not s.bylWynik then
		s.bylWynik = true
		s.napis("wynik", s.wynik)
	end
	if t >= s.KON then
		s.napis("koniec")
		s:usun()
		return true
	end
	s:_rysuj(t)
	return false
end
return O
