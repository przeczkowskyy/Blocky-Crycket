--!native
--!optimize 2
-- Zwierzaki: model, ruch, wariant (zwykly, gold, rainbow, diamond) i wielkość z Katalogu.
--   local z = Zwierzaki.nowy(id, wariant, rozmiar)       -- przy pierwszym takim samym może oddać kilka klatek
--   z:ustaw(cf, { t, bieg = 0–1, skok = studa, … })      -- cf: miejsce na ziemi, przód −Z
--   z:sylwetka(tak)   z:pokaz(tak, rodzic)   z:rozmiar(k)   z:usun()   Zwierzaki.sama(id): tylko sylwetka z pytajnikiem
-- z.r: promień na ziemi, z.wys: wysokość (oba z wielkością), z.k: skala.
local Katalog = require(script.Parent:WaitForChild("Katalog"))
local L = require(game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne"):WaitForChild("Klocki"))
local Siatka = require(script:WaitForChild("Siatka"))
local Dane = script:WaitForChild("Dane")
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, max, min, clamp, abs = math.sin, math.cos, math.pi, math.max, math.min, math.clamp, math.abs
local TAU = 2 * pi
local los, gladko = L.los, L.gladko
local BM = Enum.BulkMoveMode.FireCFrameChanged
local Z = {}
Z.__index = Z

-- jak kto chodzi: skok (cztery łapy w podskokach), dwa (kołysze się na dwóch łapach), owad (drobi), babeczka (skacze cała)
local STYL = { kaczka = "dwa", mis = "dwa", smoczek = "dwa", skarabeusz = "owad", chomik = "babeczka" }
local dane = {}
local function wez(id)
	if not dane[id] then dane[id] = require(Dane:WaitForChild(id)) end
	return dane[id]
end
Z.dane = wez
local ilu = 0

function Z.skala(rozmiar) return if type(rozmiar) == "number" then rozmiar else (Katalog.wg.ROZMIARY[rozmiar or "normal"] or Katalog.wg.ROZMIARY.normal).skala end
function Z.przygotuj(id, wariant) Siatka.wzor(wez(id), wariant or "zwykly") end -- buduje siatki z wyprzedzeniem

function Z.nowy(id, wariant, rozmiar)
	local d = wez(id)
	wariant = wariant or "zwykly"
	local dom = Instance.new("Folder")
	dom.Name = "Zwierzak"
	ilu += 1
	local s = setmetatable({ dom = dom, id = id, wariant = wariant, d = d, styl = STYL[id] or "skok", ziarno = ilu * 1.37, k = 1, m = {}, cz = {}, cf = {}, mrug = 1 }, Z)
	local gdzie = {}
	for _, k in d.kosci do gdzie[k[1]] = { p = V3(k[3], k[4], k[5]), r = k[2] } end
	for i, w in Siatka.wzor(d, wariant) do
		local m = w.m:Clone()
		m.Parent = dom
		s.m[i] = m
		s.cf[i] = CFrame.identity
		s.cz[i] = { kosc = w.kosc, b = m.Size }
		if w.kosc == "Oczy" then s.oczy = i end
	end
	s.st = {} -- staw względem rodzica
	for n, g in gdzie do s.st[n] = if g.r == "" then g.p else g.p - gdzie[g.r].p end
	s.rodz = {}
	for n, g in gdzie do s.rodz[n] = g.r end
	s:rozmiar(Z.skala(rozmiar))
	return s
end
function Z:rozmiar(k)
	if k == self.k and self.r then return end
	self.k, self.r, self.wys = k, self.d.r * k, self.d.wys * k
	for i, c in self.cz do self.m[i].Size = c.b * k end
	if self.oczy and self.mrug < 1 then self.m[self.oczy].Size = self.cz[self.oczy].b * V3(k, k * self.mrug, k) end
	if self.cien then
		self.cien.Size = self.cienB * k
		self.znak.Size = self.znakB * k
	end
end
function Z:pokaz(tak, rodzic)
	self.dom.Parent = if tak then rodzic or self.rodzic or workspace else nil
	if rodzic then self.rodzic = rodzic end
end
function Z:usun() self.dom:Destroy() end

-- ciemna bryła ze znakiem zapytania zamiast zwierzaka
local function dajCien(self)
	self.cien = Siatka.wzor(self.d, "cien")[1].m:Clone()
	self.znak = Siatka.wzor(wez("znak"), "zwykly")[1].m:Clone()
	self.znak.Material = Enum.Material.Neon
	self.znak.Color = Color3.fromRGB(214, 214, 224)
	self.cienB, self.znakB = self.cien.Size, self.znak.Size * 0.95
	self.cien.Size, self.znak.Size = self.cienB * self.k, self.znakB * self.k
end
function Z.sama(id) -- sama sylwetka (dwie części), bez budowania kolorowego modelu
	local d = wez(id)
	local dom = Instance.new("Folder")
	dom.Name = "Sylwetka"
	ilu += 1
	local s = setmetatable({ dom = dom, id = id, wariant = "zwykly", d = d, ziarno = ilu * 1.37, k = 1, r = d.r, wys = d.wys, m = {}, cz = {}, cf = {}, mrug = 1, st = {}, jest = true }, Z)
	for _, k in d.kosci do if k[1] == "Tulow" then s.st.Tulow = V3(k[3], k[4], k[5]) end end
	dajCien(s)
	s.cien.Parent, s.znak.Parent = dom, dom
	return s
end
function Z:sylwetka(tak)
	if tak and not self.cien then dajCien(self) end
	if self.jest == tak then return end
	self.jest = tak
	for _, m in self.m do m.Parent = if tak then nil else self.dom end
	if self.cien then
		self.cien.Parent = if tak then self.dom else nil
		self.znak.Parent = if tak then self.dom else nil
	end
end

-- Podskok w marszu: faza 0–1 → wysokość (0–1), wgniecenie (0–1), pęd w górę (1…−1). Zagroda przesuwa zwierzaka w tym samym rytmie.
local ZIEMIA = 0.30
function Z.podskok(faza)
	local x = faza % 1
	if x < ZIEMIA then return 0, sin(pi * x / ZIEMIA), 0 end
	local a = (x - ZIEMIA) / (1 - ZIEMIA)
	return 4 * a * (1 - a), 0, cos(pi * a)
end
function Z.tempo(k) return 2.3 / math.sqrt(max(k, 0.3)) end -- podskoków na sekundę: duży skacze wolniej

-- s: t, bieg (0–1), skok (studa nad ziemią, z wymachem łap), faza (podskoku; bez niej liczy się z t), patrz (obrót głowy, radiany),
-- zgniot (0–1), radosc (0–1: łapy i skrzydła w górę), oko (sylwetka: skąd patrzymy; bez tego kamera gracza)
function Z:ustaw(cf, s)
	local k, t = self.k, s.t + self.ziarno
	if self.jest then -- sylwetka: jedna bryła, lekko oddycha i się buja
		local b = cf * CF(0, (s.skok or 0) + 0.02 * k * sin(t * 3), 0) * KAT(0, 0, 0.03 * sin(t * 2.1))
		self.cien.CFrame = b
		-- znak zapytania stoi przed bryłą od strony patrzącego i zawsze jest do niego przodem
		local p = b * V3(0, self.d.wys * 0.44 * k, self.st.Tulow.Z * k)
		local o = (s.oko or workspace.CurrentCamera.CFrame.Position) - p
		local pl = V3(o.X, 0, o.Z)
		pl = if pl.Magnitude > 0.1 then pl.Unit else b.LookVector
		self.znak.CFrame = CFrame.lookAlong(p + pl * (self.d.r * 1.15 * k), pl) * KAT(0, 0, 0.10 * sin(t * 2.1))
		return
	end
	local bieg, skok, styl = s.bieg or 0, (s.skok or 0) / k, self.styl
	local h, zgn, v = 0, 0, 0
	local kolys, krok = 0, 0
	if bieg > 0.001 then
		local f = s.faza or t * Z.tempo(k)
		if styl == "dwa" or styl == "owad" then
			krok = sin(TAU * f) * bieg
			h = abs(sin(TAU * f)) * (if styl == "dwa" then 0.10 else 0.05) * bieg
			kolys = krok * (if styl == "dwa" then 0.11 else 0.04)
			v = cos(2 * TAU * f) * 0.35 * bieg
		else
			local a, b, c = Z.podskok(f)
			h, zgn, v = a * 0.34 * bieg, b * bieg, c * bieg
		end
	end
	local lot = clamp(skok / 0.5, 0, 1)
	zgn = min(1, zgn + (s.zgniot or 0))
	local radosc = max(s.radosc or 0, lot * 0.8)
	local spok = 1 - bieg * 0.8
	local odd = sin(t * 2.4)
	local poch = v * 0.15

	local w, st = {}, self.st
	local T = cf * CF(0, (h + skok - 0.07 * zgn) * k, 0) * KAT(0, 0, kolys)
	w.Tulow = T * CF(st.Tulow * k) * KAT(poch, 0, 0)
	-- głowa: rozgląda się, oddycha, przy lądowaniu wjeżdża w tułów
	local rozgl = (sin(t * 0.43) + 0.6 * sin(t * 0.91 + 1)) * 0.22 * spok
	local przech = max(0, sin(t * 0.37 + 2)) ^ 6 * 0.20 * spok
	w.Glowa = w.Tulow * CF((st.Glowa + V3(0, 0.014 * odd * spok - 0.10 * zgn + 0.03 * lot, 0)) * k) * KAT(-poch * 0.7 + 0.03 * odd * spok + 0.10 * lot, (s.patrz or 0) + rozgl, przech - kolys * 0.6)
	local strzyg = max(0, sin(t * 0.83 + 0.7)) ^ 24 * sin(t * 26) * 0.16
	for i, c in self.cz do
		local n = c.kosc
		local cfn = w[n]
		if not cfn then
			local r = w[self.rodz[n]]
			local str = string.sub(n, -1)
			local z = if str == "L" or string.find(n, "L", 5) then -1 else 1
			local o
			if n == "Oczy" then
				o = CFrame.identity
			elseif string.sub(n, 1, 4) == "Ucho" then
				o = KAT(v * 0.38 + 0.05 * odd * spok - 0.25 * lot * 0.6, 0, -z * (0.05 * sin(t * 1.7 + z) + 0.16 * zgn + 0.10 * v) + (if z > 0 then strzyg else 0))
			elseif n == "Ogon" then
				o = KAT(-v * 0.35 - 0.2 * lot, sin(t * (4 + 5 * radosc)) * (0.10 + 0.22 * max(radosc, przech * 2)), 0.05 * sin(t * 2.2))
			elseif string.sub(n, 1, 4) == "Noga" then
				local nr = string.sub(n, -1)
				if styl == "dwa" then
					o = KAT(krok * z * 0.65 - 0.25 * lot, 0, z * 0.12 * lot)
				elseif styl == "owad" then
					o = KAT(krok * z * (if nr == "2" then -0.5 else 0.5), 0, z * 0.25 * lot)
				elseif nr == "1" then
					o = KAT((if v ~= 0 then 0.10 - 0.45 * v else 0) * bieg + 0.55 * lot + (if h > 0 then 0.35 * bieg * (1 - abs(v)) else 0), 0, 0)
				else
					o = KAT(-0.75 * v - 0.55 * lot, 0, 0)
				end
			elseif string.sub(n, 1, 4) == "Reka" then
				if styl == "babeczka" then
					o = KAT(0.25 * radosc, 0, 0)
				else
					o = KAT(-krok * z * 0.45 + 0.06 * odd + 1.5 * radosc, 0, z * (0.05 + 0.35 * radosc + 0.03 * odd))
				end
			else -- skrzydła
				local mach = max(bieg * 0.7, radosc)
				o = KAT(0, 0, z * (0.06 + 0.05 * odd + mach * (0.35 + 0.45 * sin(t * 19))))
			end
			cfn = r * CF(st[n] * k) * o
			w[n] = cfn
		end
		self.cf[i] = cfn
	end
	workspace:BulkMoveTo(self.m, self.cf, BM)
	-- mruganie: oczy spłaszczają się w pionie; rozmiar zmienia się tylko w chwili mrugnięcia
	if self.oczy then
		local q = (t * 0.29 + 0.13 * sin(t * 0.21)) % 1
		local b = if q < 0.012 or (q > 0.024 and q < 0.036) then 0.45 elseif q <= 0.024 then 0.10 else 1
		if (s.zgniot or 0) > 0.7 then b = 0.10 end
		if b ~= self.mrug then
			self.mrug = b
			self.m[self.oczy].Size = self.cz[self.oczy].b * V3(k, k * b, k)
		end
	end
	if self.wariant ~= "zwykly" then Siatka.ozyw(self.wariant, s.t) end
end
return Z
