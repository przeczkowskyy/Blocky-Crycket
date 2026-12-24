--!native
--!optimize 2
-- Dwa żywe kształty efektu: ślad cięcia (ciągnie się za prawdziwym torem kosy) i rozdarcie rzeczywistości.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local S = require(script.Parent.Siatki)
local gladko, mix, los = L.gladko, L.mix, L.los
local V3, RGB = Vector3.new, Color3.fromRGB
local sin, cos, pi, min, max, abs = math.sin, math.cos, math.pi, math.min, math.max, math.abs
local K = {}

local function siatka(n, m, zasieg, barwa) -- n+1 wierszy po m punktów
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, zasieg)
	local v, k = {}, {}
	for i = 0, n do
		v[i], k[i] = {}, {}
		for j = 1, m do
			local c, a = barwa(i, j)
			v[i][j], k[i][j] = em:AddVertex(V3(i * 0.01, j * 0.01, 0)), em:AddColor(S.E(c), a)
		end
	end
	return em, v, k
end
local function sciany(em, v, k, n, od, do_)
	for i = 0, n - 1 do
		for j = od, do_ - 1 do
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i + 1][j], v[i][j + 1]), { k[i][j], k[i + 1][j], k[i][j + 1] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i + 1][j + 1], v[i][j + 1]), { k[i + 1][j], k[i + 1][j + 1], k[i][j + 1] })
		end
	end
end

---------------------------------------------------------------- ślad cięcia
-- przekrój: promień, wysokość, krycie, barwa na czole i na ogonie
local FI, MA, KA, RO, BI, CI = RGB(120, 40, 230), RGB(250, 50, 200), RGB(224, 20, 70), RGB(255, 150, 230), RGB(255, 236, 255), RGB(34, 12, 70)
local PRZ = {
	{ 3.4, 0.10, 0.00, CI, CI }, { 4.7, 0.05, 0.40, FI, CI }, { 5.9, 0.00, 0.62, KA, CI }, { 6.9, 0.00, 0.80, MA, KA }, { 7.6, 0.00, 0.95, RO, KA },
	{ 8.0, 0.00, 1.00, BI, MA }, { 8.3, 0.03, 0.95, RO, MA }, { 8.8, 0.06, 0.55, MA, FI }, { 9.6, 0.10, 0.00, FI, FI },
	-- stojąca ścianka na krawędzi: łuk ma grubość także z boku
	{ 7.95, 0.00, 0.95, BI, MA }, { 8.10, 0.42, 0.55, RO, KA }, { 8.30, 1.05, 0.22, MA, FI }, { 8.55, 1.90, 0.00, FI, FI },
}
local WIERSZE = 64
function K.slad(dom)
	local em, v, k = siatka(WIERSZE, #PRZ, 14, function(i, j)
		local x = i / WIERSZE
		local p = PRZ[j]
		return p[4]:Lerp(p[5], gladko(0, 0.62, x)), p[3] * (1 - gladko(0.35, 1, x)) * gladko(-0.02, 0.05, x)
	end)
	sciany(em, v, k, WIERSZE, 1, 9)
	sciany(em, v, k, WIERSZE, 10, 13)
	em = L.zywa(em)
	local m = L.czesc(em, Enum.Material.Neon, 1, true)
	m.Name, m.DoubleSided, m.CFrame, m.Parent = "SladCiecia", true, CFrame.identity, dom
	return {
		m = m,
		-- kat(t) → kąt ostrza, rama: płaszczyzna cięcia, dl: długość śladu w sekundach
		-- start: kąt, od którego ruszyło cięcie (tam ślad zwęża się do zera)
		pokaz = function(t, moc, dl, kat, rama, skala, start)
			if moc < 0.01 then
				m.Transparency = 1
				return
			end
			m.Transparency = 1 - 0.98 * min(1, moc)
			for i = 0, WIERSZE do
				local wiek = i / WIERSZE
				local f = kat(t - wiek * dl)
				local rosnie = 1 + 0.24 * wiek
				local c, s = cos(f), sin(f)
				local pe = gladko(0, 1.3, f - start)
				for j, p in PRZ do
					local strzep = if j == 1 or j == 9 or j == 13 then (sin(f * 9 + j) + 0.6 * sin(f * 23 + 2 * j)) * 0.55 * wiek else 0
					local r = mix(7.95, p[1] * rosnie + strzep, pe) * skala
					local h = (p[2] * (1 + 1.1 * wiek) + 0.25 * sin(f * 3) * wiek + (if j == 13 then strzep else 0)) * skala * pe
					em:SetPosition(v[i][j], rama * V3(s * r, h, c * r))
				end
			end
		end,
	}
end

---------------------------------------------------------------- rozdarcie
local KOL, POL = 84, 17.5
local POPRZ = { { FI, 0 }, { MA, 0.42 }, { BI, 1 }, { MA, 1 }, { RGB(92, 22, 170), 1 }, { RGB(12, 5, 28), 1 }, { RGB(92, 22, 170), 1 }, { KA, 1 }, { BI, 1 }, { KA, 0.42 }, { FI, 0 } }
function K.rozdarcie(dom)
	local em, v, k = siatka(KOL, #POPRZ, 24, function(i, j)
		local c = POPRZ[j][1]
		-- mgławica: barwa zmienia się łagodnie wzdłuż szczeliny (losowana dla każdej kolumny dawała prążki)
		local m1, m2 = 0.5 + 0.5 * sin(i * 0.23 + j * 1.7), 0.5 + 0.5 * sin(i * 0.41 - j * 2.3 + 1)
		if j == 5 or j == 7 then c = c:Lerp(RGB(176, 36, 190), 0.55 * m1):Lerp(RGB(30, 10, 70), 0.55 * m2) end
		if j == 6 then c = c:Lerp(RGB(58, 18, 124), 0.75 * m1 * m2) end
		return c, POPRZ[j][2]
	end)
	sciany(em, v, k, KOL, 1, #POPRZ)
	em = L.zywa(em)
	local m = L.czesc(em, Enum.Material.Neon, 1, true)
	m.Name, m.DoubleSided, m.Parent = "Rozdarcie", true, dom
	-- kształt stały: kolumny, zęby po obu stronach i linia środka
	local X, G, D, C = {}, {}, {}, {}
	-- brzeg z trzech wielkości: szerokie zatoki, średnie załamania i pojedyncze długie kolce (równe zęby wyglądają jak piła)
	local function zab(i, z)
		local function w(krok, q)
			local a = i // krok
			return mix(los(a, z + q), los(a + 1, z + q), i / krok - a)
		end
		return 0.16 + 0.62 * w(9, 0.1) + 0.36 * w(3, 0.4) + (if los(i, z + 0.7) > 0.80 then 0.35 + 0.65 * los(i, z + 0.9) else 0)
	end
	for i = 0, KOL do
		local x = i / KOL * 2 - 1
		X[i] = (x + (if i == 0 or i == KOL then 0 else (los(i, 2) - 0.5) * 0.017)) * POL
		local e = max(0, 1 - abs(x) ^ 1.7) ^ 0.85
		G[i] = e * zab(i, 3)
		D[i] = e * zab(i, 5)
		C[i] = 0.85 * sin(x * 3.1 + 0.6) + 0.30 * (los(i, 7) - 0.5)
	end
	-- wygładzony brzeg: ciemne wnętrze nie powtarza każdego kolca
	local function wygladz(T)
		local W = {}
		for i = 0, KOL do
			local x, n = 0, 0
			for q = max(0, i - 6), min(KOL, i + 6) do x += T[q] n += 1 end
			W[i] = min(x / n, T[i] + 0.25)
		end
		return W
	end
	local GW, DW = wygladz(G), wygladz(D)
	local o = { m = m, POL = POL }
	-- punkt na brzegu (u: −1…1, strona ±1) w układzie rozdarcia
	function o.brzeg(u, strona, roz, wys)
		local i = math.clamp((u + 1) / 2 * KOL, 0, KOL - 0.001)
		local a = math.floor(i)
		local w = i - a
		local h = if strona > 0 then mix(G[a], G[a + 1], w) else mix(D[a], D[a + 1], w)
		return V3(mix(X[a], X[a + 1], w) * roz, mix(C[a], C[a + 1], w) + strona * h * wys(u), 0)
	end
	-- linia(u): czy kosa już tu przeszła (0–1), wys(u): rozwarcie w studach, roz: długość
	function o.pokaz(cf, t, krycie, roz, linia, wys, blask)
		if krycie < 0.01 then
			m.Transparency = 1
			return
		end
		m.Transparency = 1 - 0.98 * min(1, krycie)
		m.CFrame = cf
		for i = 0, KOL do
			local u = i / KOL * 2 - 1
			local g = linia(u)
			local h = wys(u)
			local drz = 1 + 0.05 * sin(t * 5 + i * 1.9)
			local e = max(0.02, 1 - abs(u) ^ 4)
			local gT, gD = G[i] * h * drz, D[i] * h * (2 - drz)
			local br, po = 0.12 * g * e * blask, 0.85 * g * e * blask
			local x, c = X[i] * roz, C[i]
			local w = v[i]
			local wT, wD = min(gT, 0.42 * g), min(gD, 0.42 * g)
			em:SetPosition(w[1], V3(x, c + gT + 1.35 * po, 0))
			em:SetPosition(w[2], V3(x, c + gT + 0.46 * po, 0.01))
			em:SetPosition(w[3], V3(x, c + gT + br * 0.4, 0.02))
			em:SetPosition(w[4], V3(x, c + gT - br * 0.5 - wT * 0.25, 0.02))
			em:SetPosition(w[5], V3(x, c + max(0, min(GW[i] * h * 0.62, gT - wT * 0.5)), 0.01))
			em:SetPosition(w[6], V3(x, c, 0))
			em:SetPosition(w[7], V3(x, c - max(0, min(DW[i] * h * 0.62, gD - wD * 0.5)), 0.01))
			em:SetPosition(w[8], V3(x, c - gD + br * 0.5 + wD * 0.25, 0.02))
			em:SetPosition(w[9], V3(x, c - gD - br * 0.4, 0.02))
			em:SetPosition(w[10], V3(x, c - gD - 0.46 * po, 0.01))
			em:SetPosition(w[11], V3(x, c - gD - 1.35 * po, 0))
		end
	end
	return o
end
return K
