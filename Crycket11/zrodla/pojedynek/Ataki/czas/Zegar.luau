--!native
--!optimize 2
-- Wielki zegar za bramką: płyty z godzinami, rama, wskazówki, zębatki i odłamki.
-- Położenie każdego kawałka zależy tylko od `tau` (czas świata), więc cofnięcie tau samo składa tarczę z powrotem.
local L = require(script.Parent.Klocki)
local S = require(script.Parent.SiatkiCzasu)
local U = require(script.Parent.Uklad)
local gladko, mix, los, wyjscie, udzial = L.gladko, L.mix, L.los, L.wyjscie, L.udzial
local V3, CF = Vector3.new, CFrame.new
local sin, cos, exp, pi, max, min, rad = math.sin, math.cos, math.exp, math.pi, math.max, math.min, math.rad
local TAU = 2 * pi
local Z = {}
Z.__index = Z
Z.R = 8.2
-- Stoi za bramką obok obrony, +Z patrzy na strzelca. Przy wysokiej obronie (odjazd kamery) z lewej, bo prawą stronę zajmują jej ramię albo fala;
-- przy niskiej z prawej, bo z lewej za bramką siedzi posąg Lucky Fortress.
Z.STRONA = if (require(script.Parent.StylObrony).odjazd or 0.6) < 0.5 then 1 else -1
Z.CFR = U.BRAMA * (if Z.STRONA < 0 then CF(-7.8, 9.8, -7.6) else CF(7.0, 9.8, -7.6)) * CFrame.Angles(0, rad(-10 * Z.STRONA), 0)
Z.C = Z.CFR.Position

local ZEBATKI = { -- x, y, z w tarczy, promień, zęby, obrót na sekundę (przed pęknięciem widać je w szczelinach i na obrzeżu)
	{ -2.6, 1.9, -0.7, 2.2, 14, 0.5 }, { 1.7, -2.4, -0.8, 2.6, 16, -0.42 }, { 2.9, 2.3, -0.7, 1.7, 11, 0.64 }, { -1.7, -3.0, -0.6, 1.4, 10, -0.8 },
	{ 0.4, 3.9, -0.6, 1.3, 10, 0.86 }, { -4.6, -0.7, -0.7, 1.5, 11, -0.7 }, { 4.6, -0.5, -0.6, 1.3, 10, 0.8 }, { -0.8, 0.6, -0.9, 1.9, 13, -0.55 },
}

function Z.nowy(dom, wzWsk, wzGodz)
	local s = setmetatable({ k = {}, prz = -1 }, Z)
	local nr = 0
	local function dodaj(m, nazwa, c, r, rodzaj, d)
		nr += 1
		m.Name, m.Parent = nazwa, dom
		local a, b, e, g = los(nr, 501), los(nr, 502), los(nr, 503), los(nr, 504)
		local f = math.atan2(c.Y, c.X) + 0.7 * (a - 0.5)
		local rr = c.Magnitude / Z.R
		local przod = if rodzaj == "rama" then 1.5 + 3 * b else 7 + 30 * b * b
		local x = {
			m = m, b = m.Size, c = c, r = r, rodzaj = rodzaj,
			v = V3(cos(f), sin(f) + 0.12, 0) * (if rodzaj == "rama" then 1.2 + 4 * e else 5 + 12 * e) + V3(0, 0, przod),
			os = V3(a - 0.5, e - 0.5, 0.6 * (g - 0.5)).Unit,
			kat = (if rodzaj == "rama" then 0.35 else 1.6 + 2.6 * g) * (if a > 0.5 then 1 else -1),
			op = 0.05 * rr + 0.03 * g, g = 1.0 + 1.8 * g,
		}
		for i, w in d or {} do x[i] = w end
		table.insert(s.k, x)
		return x
	end
	for _, d in S.tarcza(Z.R) do dodaj(d.m, "Tarcza", d.c, d.r, if d.c.Magnitude > 0.95 * Z.R then "rama" else "plyta") end
	local wz = {}
	for _, d in ZEBATKI do
		wz[d[5]] = wz[d[5]] or S.zebatka(d[5])
		local m = wz[d[5]]:Clone()
		m.Size *= d[4]
		dodaj(m, "Zebatka", V3(d[1], d[2], d[3]), d[4], "zebatka", { obr = d[6] })
	end
	for _, w in wz do w:Destroy() end
	local od = {}
	for i = 1, 5 do od[i] = S.odlamek(i) end
	for i = 1, 34 do -- drobne odłamki: rodzą się dopiero przy pęknięciu
		local f, r = i * 2.4, 1 + 6.5 * los(i, 511)
		local m = od[i % 5 + 1]:Clone()
		m.Size *= 0.45 + 1.0 * los(i, 512) ^ 2
		dodaj(m, "Odlamek", V3(cos(f) * r, sin(f) * r, 0.2), 0.5, "drobny")
	end
	for _, w in od do w:Destroy() end
	s.wsk = {}
	for i, d in { { wzWsk, 0.92 * Z.R, 0.62, "WskMinutowa" }, { wzGodz, 0.62 * Z.R, 0.50, "WskGodzinowa" } } do
		local m = d[1]:Clone()
		m.Size *= d[2]
		s.wsk[i] = dodaj(m, d[4], V3(0, 0, d[3]), d[2], "wskazowka", { nr = i })
	end
	return s
end

-- gdzie jest kawałek w chwili e sekund po pęknięciu (względem tarczy), bez obrotu własnego
local function lot(k, e)
	if e <= 0 then return k.c end
	local h = (1 - exp(-2.6 * e)) / 2.6
	return k.c + k.v * h - V3(0, k.g * e * e, 0)
end
function Z.miejsce(k, e)
	local p = Z.CFR * lot(k, e - k.op)
	return V3(p.X, max(p.Y, 0.35 + 0.35 * min(k.r, 1.2)), p.Z)
end
function Z:schowaj()
	self.prz = 1
	for _, k in self.k do k.m.Transparency = 1 end
end
-- e: sekundy od pęknięcia; jest: 0–1 (składanie się i zwijanie tarczy); katy: wskazówki w stopniach; t: do spokojnego obrotu zębatek
function Z:ustaw(e, jest, katM, katG, t)
	local prz = if jest < 0.01 then 1 else 0
	if prz == 1 and self.prz == 1 then return end
	self.prz = prz
	local R0 = Z.CFR
	for _, k in self.k do
		local wl = prz == 0 and not (k.rodzaj == "drobny" and e < k.op + 0.02)
		k.m.Transparency = if wl then 0 else 1
		if wl then
			local ee = max(0, e - k.op)
			local obr = CFrame.identity
			if k.rodzaj == "zebatka" then
				obr = CFrame.Angles(0, 0, k.obr * (t + 6 * (1 - exp(-1.5 * ee))))
			elseif k.rodzaj == "wskazowka" then
				obr = CFrame.Angles(0, 0, -rad(if k.nr == 1 then katM else katG)) * CFrame.Angles(pi / 2, 0, 0) -- ostrze w górę tarczy, płasko na niej
			end
			if ee > 0 then
				obr = CFrame.fromAxisAngle(k.os, k.kat * (1 - exp(-1.7 * ee)) * 1.6) * obr
				local w = if k.rodzaj == "drobny" then min(1, ee * 14) else 1
				k.m.Size = k.b * w
				k.m.CFrame = L.W(CF(Z.miejsce(k, e)) * R0.Rotation * obr)
			else
				-- kawałki zlatują się spiralą do środka, zewnętrzne ostatnie
				local x = if jest > 0.999 then 1 else gladko(0, 1, math.clamp(jest * 1.7 - 0.7 * k.c.Magnitude / Z.R, 0, 1))
				k.m.Transparency = if x < 0.02 then 1 else 0
				k.m.Size = k.b * max(0.02, x)
				local c = CFrame.Angles(0, 0, 2.4 * (1 - x)) * k.c
				k.m.CFrame = L.W(R0 * CF(c * V3(mix(0.25, 1, x), mix(0.25, 1, x), 1)) * CFrame.Angles(0, 0, 2.4 * (1 - x)) * obr)
			end
		end
	end
end
return Z
