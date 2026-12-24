--!native
--!optimize 2
-- SZKIC (nie jest częścią gry): POJEDYNEK 3 „Galaxy Yarn” kontra „Cardboard Titan” według arkusza (../../arkusz.jpg).
-- Ten plik skleja całość: boisko, piłkę, koty, kamerę i starcie plansz. Strzał jest w Strzal.luau, obrona w Obrona.luau.
-- Wynik zależy od nazwy modułu (Czas.luau): „…Obrona” albo „…Gol”. Cały efekt jest funkcją czasu: `ustaw(t)` liczy każdy element od zera.
local Lighting = game:GetService("Lighting")
local L = require(script.Klocki)
local S = require(script.Siatki)
local Czas = require(script.Czas)
local U = require(script.Uklad)
local Kot = require(script.Kot)
local Bramkarz = require(script.Bramkarz)
local Bramka = require(script.Bramka)
local Starcie = require(script.Starcie)
local Sceneria = require(script.Sceneria)
local Strzal = require(script.Strzal)
local Obrona = require(script.Obrona)
local gladko = L.gladko

local Atak = {}
Atak.__index = Atak
local GOL = Czas.GOL
Atak.DLUGOSC = Czas.D
Atak.NAZWA, Atak.KOLEJNOSC = if GOL then "Pojedynek 3: GOL" else "Pojedynek 3: OBRONA", if GOL then 15 else 14
Atak.KAMERA = U.KAMERA

local V3, CF = Vector3.new, CFrame.new
local sin, max, min, exp = math.sin, math.max, math.min, math.exp
local D, ZERO = Czas.D, Vector3.zero
local U1, KON, PEK = Czas.U1, Czas.KON, Czas.PEK
local PCHA = if GOL then Czas.KR else Czas.SM -- do tej chwili piłka tkwi między łapami tytana

-- Czyja jest piłka: strzał niesie ją do łap, trzyma w siłowaniu, a po golu do końca; po obronie rządzi nią obrona, aż wróci do strzelca (WRACA).
local function pilka(t, s)
	if GOL or t <= PCHA or t >= Czas.WRACA then return Strzal.pilka(t) end
	return Obrona.pilka(t, s.bramkarz)
end

-- Jeden agent może mieć chwilowo zepsuty moduł, a drugi musi widzieć swój: błąd wypisz raz i graj bez tej części.
local zgloszone = {}
local function probuj(kto, f, ...)
	local w = table.pack(pcall(f, ...))
	if w[1] then return table.unpack(w, 2, w.n) end
	if not zgloszone[kto] then
		zgloszone[kto] = true
		warn("Pojedynek 3, " .. kto .. ": " .. tostring(w[2]))
	end
	return nil
end

function Atak.nowy(rodzic)
	local s = setmetatable({}, Atak)
	local dom = Instance.new("Folder")
	dom.Name = "SzkicPojedynek3"
	dom:SetAttribute("Wygenerowane", true)
	s.dom = dom
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.Transparency, o.Size = "Kotwica", true, false, false, 1, V3(1, 1, 1)
	o.CFrame, o.Parent = CFrame.identity, dom
	s.kot = Kot.nowy(dom, Kot.SKALA)
	s.kot:ustaw_miejsce(U.O, U.F, U.R)
	s.bramkarz = Bramkarz.nowy(dom, Kot.SKALA)
	s.bramkarz:ustaw_miejsce(U.STOI)
	s.bramka = Bramka.nowa(dom, U.BRAMA)
	for _, r in s.bramka.slupki do -- odbicie bramki w posadzce
		local m = r.p:Clone()
		m.Name, m.CFrame, m.Parent = "BramkaOdbicie", Sceneria.odbij(r.p.CFrame), dom
	end
	local pm = S.pilka()
	pm.Name, pm.Transparency, pm.Parent = "Pilka", 1, dom
	s.pilka = { m = pm, b = pm.Size }
	s.bloom = Lighting:FindFirstChild("BloomSzkicu") or Instance.new("BloomEffect")
	s.bloom.Name, s.bloom.Parent = "BloomSzkicu", Lighting
	local sc = { kot = s.kot, bramkarz = s.bramkarz, bramka = s.bramka, pilka = s.pilka, kotwica = o }
	for nazwa, modul in { strzal = Strzal, obrona = Obrona } do
		local f = Instance.new("Folder")
		f.Name, f.Parent = nazwa, dom
		s[nazwa] = probuj(nazwa .. ".nowy", modul.nowy, f, sc)
	end
	s.starcie = Starcie.nowe(dom, s.kot, s.bramkarz, U.KAM)
	dom.Parent = rodzic
	return s
end

function Atak:_czesc(nazwa, metoda, ...)
	local x = self[nazwa]
	if x and x[metoda] then return probuj(nazwa .. ":" .. metoda, x[metoda], x, ...) end
	return nil
end

function Atak:ustaw(t, kamera)
	t = t % D
	local kcf = kamera or U.KAM
	L.kamera(kcf.Position)
	local uk = self.starcie:ustaw(t, kcf, U.TG)
	local zakryte = Starcie.zakryte(t)
	if zakryte ~= self.bylo then -- pod planszami boisko stoi; krople i błyski mogłyby wyjść przed nie
		self.bylo = zakryte
		if zakryte then
			self:_czesc("strzal", "schowaj")
			self:_czesc("obrona", "schowaj")
		end
	end
	if zakryte then
		self:_czesc("strzal", "plansza", t, uk, kcf)
		self:_czesc("obrona", "plansza", t, uk, kcf)
		local sila = max(0.25 * uk.zryw, 0.30 * exp(-6 * (t - Czas.ZD)))
		self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.10 + 0.16 * sila, 18 + 8 * sila, 1.8
		return
	end
	local prawo = kcf.RightVector
	local r = { kcf = kcf, prawo = prawo, uk = uk }
	r.p = pilka(t, self) or U.B0
	r.p0 = pilka((t - 1 / 60) % D, self) or r.p -- klatkę wcześniej: kierunek lotu
	r.naKamere = CFrame.lookAlong(ZERO, -(kcf.Position - V3(0, 5, 0)).Unit) -- +Z patrzy w kamerę
	function r.przod(b, q, wielkosc, k, bliz) -- miękka poświata (Smuga) w punkcie q, wysunięta ku kamerze o `bliz`
		local ku = kcf.Position - q
		local m = ku.Magnitude
		b:dysk(q + ku * (bliz / m), prawo, wielkosc * (m - bliz) / m, k)
	end
	self.kot:ustaw(t)
	self.bramkarz:ustaw(t)
	self.pilka.m.Transparency = 0
	self.pilka.m.Size, self.pilka.m.CFrame = self.pilka.b * (2 * U.RP), CF(r.p) * (Strzal.obrot(t) or CFrame.identity)
	self:_czesc("strzal", "ustaw", t, r)
	self:_czesc("obrona", "ustaw", t, r)
	local sila = max(self:_czesc("strzal", "sila", t) or 0, self:_czesc("obrona", "sila", t) or 0) -- 0–1: jak mocno świeci ta chwila
	self.bloom.Intensity, self.bloom.Size, self.bloom.Threshold = 0.12 + 0.18 * sila, 20 + 9 * sila, 1.7
end

-- Kamera stoi; odjeżdża, gdy składa się tytan, drga przy uderzeniach, a na rozstrzygnięcie łagodnie dojeżdża do bramki. Działa tylko w Play.
local WSTRZASY = {}
for _, m in { Strzal, Obrona } do for _, w in m.WSTRZASY or {} do table.insert(WSTRZASY, w) end end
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
function Atak.ujecie(t)
	local dj = gladko(PEK - 1.2, PEK, t) * (1 - gladko(13.6, 15.0, t))
	local wys = gladko(2.75, 3.85, t) * (1 - gladko(PEK - 1.2, PEK, t)) -- miejsce na tytana
	local wys2 = gladko(PEK - 1.2, PEK, t) * (1 - gladko(PCHA + 0.15, PCHA + 1.0, t)) * 0.75
	local zb = if GOL then 0.42 * gladko(12.15, 12.75, t) * (1 - gladko(12.95, 13.55, t)) else gladko(11.10, 11.72, t) * (1 - gladko(12.45, 13.45, t))
	local f = wys + wys2
	-- na węższym ekranie (16:9, tablet) kamera cofa się, żeby strzelec i bramka mieścili się w kadrze
	local vp = workspace.CurrentCamera.ViewportSize
	local tyl = 13.5 * math.clamp(2.16 / (Starcie.ASP or vp.X / max(1, vp.Y)) - 1, 0, 0.8)
	return CFrame.lookAt(U.KAMERA[1] + V3(2.0, 0.2, -3.2) * dj + V3(-0.6, 1.0, 4.0) * f + (if GOL then V3(1.5, 0.4, -3.4) else V3(3.4, -0.5, -5.6)) * zb, U.KAMERA[2] + V3(2.4, 0.1, 0) * dj + V3(0.5, 2.0, 0) * f + (if GOL then V3(1.1, 1.15, 0) else V3(3.0, -0.2, 0)) * zb) * CF(0, 0, tyl)
end

function Atak:usun()
	self.dom:Destroy()
	self.bloom:Destroy()
end

return Atak
