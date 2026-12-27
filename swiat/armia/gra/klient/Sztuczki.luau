--!nonstrict
-- Kocia armia: sztuczki z łazienki. Rolka papieru tocząca się po torze, kleks pasty, powódź Króla Sedesa i bańki.
local M = require(script.Parent.Modele)
local E = require(script.Parent.Efekty)
local K = require(script.Parent.Kamera)
local Dz = require(script.Parent.Dzwiek)
local S = {}
local V3, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, abs, min, max, clamp, rnd, pi = math.sin, math.cos, math.abs, math.min, math.max, math.clamp, math.random, math.pi
local hex = Color3.fromHex
local PODLOGA = 0.32 -- wierzch toru
local zywe = {} -- { krok = (dt, lista, cele) -> czy trwa dalej }

local function klocek(rozmiar: Vector3, kolor: Color3, przezr: number?, ksztalt)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface, p.Material = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth, Enum.Material.SmoothPlastic
	if ksztalt then p.Shape = ksztalt end
	p.Size, p.Color, p.Transparency, p.Parent = rozmiar, kolor, przezr or 0, workspace
	return p
end
local function sprezyna(u: number): number -- dochodzi do 1 z małym przeskokiem
	local q = u - 1
	return 1 + 2.7 * q * q * q + 1.7 * q * q
end

------------------------------------------------------------------ rolka: ten sam czas i droga co w Bitwa.STRZAL.rolka
function S.rolka(x0: number, pw: number, pk: number, bok: number, czas: number, wlasna: boolean)
	local d = M.dane.rzeczy.p_rolka
	local o = d and d.cz.Rzecz
	local s, r, szer = 1.5, 2.5, 6
	local p: BasePart?
	if o then
		r, szer = o[6] * s / 2, o[5] * s
		p = M.czesc(o, nil, s, workspace)
	else p = klocek(V3(szer, r * 2, r * 2), hex("#FFFDF5"), 0, Enum.PartType.Cylinder) end
	(p :: BasePart).CastShadow = wlasna
	local pas = klocek(V3(szer * 0.86, 0.08, 0.1), hex("#FFFDF5"))
	local x, z0, z1 = x0 + bok, -(pw - 4), -pk
	local t, pyl = 0, 0
	table.insert(zywe, { krok = function(dt, lista, cele)
		t += dt
		if t < czas then
			local u = clamp((t - 0.3) / (czas - 0.3), 0, 1)
			local z = z0 + (z1 - z0) * u
			local y = r + PODLOGA + (if t < 0.3 then (1 - (t / 0.3) ^ 2) * 7 else abs(sin(z * 0.3)) * 0.45)
			table.insert(lista, p)
			table.insert(cele, CF(x, y, z) * ANG((z - z0) / r, 0, 0) * M.POL)
			if z - z0 > 0.3 then
				pas.Size = V3(szer * 0.86, 0.08, z - z0)
				pas.CFrame = CF(x, PODLOGA + 0.06, (z + z0) / 2)
				pyl -= dt
				if pyl <= 0 then pyl = 0.09; E.pyl("kurz", V3(x + (rnd() - 0.5) * szer, 0.8, z), { ile = 0.35, kolor = hex("#FFFFFF") }); if wlasna then K.wstrzasnij(0.22, 0.12) end end
			end
			return true
		end
		if p then
			E.odlamek({ { p = p, off = CFrame.identity } }, p.CFrame, { v = V3(rnd() * 14 - 7, 26, 24), av = V3(12, 3, 2), czas = 0.8, ziemia = r })
			p = nil
		end
		local u = (t - czas) / 0.8
		pas.Transparency = min(1, u)
		if u >= 1 then pas:Destroy(); return false end
		return true
	end })
end

------------------------------------------------------------------ kleks pasty: lepi łapy przez kilka sekund
local KLEKS = { { 0, 0, 16, "#38CDBB" }, { 0, 0, 11.6, "#FFFFFF" }, { 0.6, 0.5, 6.4, "#38CDBB" }, { 7.2, 3.4, 4.6, "#FFFFFF" }, { -7.6, -2.2, 4, "#38CDBB" }, { -4, 6.8, 3.4, "#FFFFFF" }, { 4.4, -6.8, 3.8, "#38CDBB" } }
function S.kleks(poz: Vector3, czas: number)
	local l = {}
	for i, q in KLEKS do l[i] = { p = M.krag(q[3], 0.3, hex(q[4]), workspace), x = q[1], z = q[2], s = q[3], y = PODLOGA - 0.1 + i * 0.045 } end
	local t, ost = 0, -1
	table.insert(zywe, { krok = function(dt)
		t += dt
		if t >= czas then
			for _, c in l do c.p:Destroy() end
			return false
		end
		local u = if t < 0.28 then max(0.05, sprezyna(t / 0.28)) elseif t > czas - 0.4 then max(0.05, (czas - t) / 0.4) else 1
		if u ~= ost then
			ost = u
			for _, c in l do
				c.p.Size = V3(c.s * u, 0.3, c.s * u)
				c.p.CFrame = CF(poz.X + c.x * u, c.y, poz.Z + c.z * u)
			end
		end
		return true
	end })
end

------------------------------------------------------------------ powódź: wał wody z pianą przetacza się przez tor (Bitwa.powodz)
-- kier: 1 = w stronę startu (Król Sedes), -1 = w stronę bazy (Tryton); v = szybkość w studach na sekundę
local function woda(x0: number, zStart: number, kier: number, v: number, czas: number, wlasna: boolean)
	local Walec, Kula = Enum.PartType.Cylinder, Enum.PartType.Ball
	local wal = klocek(V3(31, 9, 9), hex("#3FB4F2"), 0.18, Walec)
	local grzbiet = klocek(V3(31, 6, 6), hex("#8FE0FF"), 0.1, Walec)
	local tafla = klocek(V3(31, 1.6, 26), hex("#5CC4FF"), 0.3)
	local piana = {}
	for i = 1, 9 do local s = 3.4 + (i * 7 % 5) * 0.5; piana[i] = { p = klocek(V3(s, s, s), hex("#FFFFFF"), 0, Kula), x = (i - 5) * 3.5, f = i * 1.7 } end
	local t, pr = 0, 0
	if wlasna then K.wstrzasnij(0.8, czas); Dz.graj("plusk", { tempo = 0.55, glosnosc = 1.5 }); Dz.graj("wiatr", { tempo = 0.7 }) end
	table.insert(zywe, { krok = function(dt, lista, cele)
		t += dt
		local z = zStart + kier * v * t
		-- wał wyrasta z podłogi i na końcu w nią wsiąka
		local w = min(1, t / 0.25) * clamp((czas + 0.35 - t) / 0.35, 0, 1)
		if t > czas + 0.35 then
			wal:Destroy(); grzbiet:Destroy(); tafla:Destroy()
			for _, c in piana do c.p:Destroy() end
			return false
		end
		local dol = (1 - w) * -10
		for _, q in { { wal, CF(x0, 2.6 + dol, z) }, { grzbiet, CF(x0, 6.2 + dol, z + 1.8 * kier) }, { tafla, CF(x0, 0.2 + dol * 0.4, z - 15 * kier) } } do
			table.insert(lista, q[1])
			table.insert(cele, q[2])
		end
		for _, c in piana do
			table.insert(lista, c.p)
			table.insert(cele, CF(x0 + c.x, 7.4 + dol + sin(t * 13 + c.f) * 0.9, z + (3.4 + cos(t * 11 + c.f) * 0.8) * kier))
		end
		pr -= dt
		if pr <= 0 and t < czas then
			pr = 0.045
			E.pyl("woda", V3(x0 + (rnd() - 0.5) * 30, 5 + rnd() * 4, z + 4 * kier), { skala = 1.7, kier = V3(0, 0.7, kier) })
		end
		return true
	end })
end
function S.powodz(x0: number, p: number, czas: number, wlasna: boolean) woda(x0, -(p - 6), 1, 60, czas, wlasna) end
-- fala Trytona rusza po chwili i sunie do bazy (Bitwa, MOCE.triton)
function S.fala(x0: number, p: number, czas: number, wlasna: boolean)
	task.delay(0.35, function() woda(x0, -p, -1, 60, czas, wlasna) end)
end

------------------------------------------------------------------ bańka: szkło z odblaskiem; rozmiar i miejsce ustawia Armia
-- bryła lodu, w której siedzi zamrożony kot
function S.lod(rodzic: Instance): BasePart
	local b = klocek(V3(1, 1, 1), hex("#A8E8FF"), 0.45)
	b.Material, b.Reflectance, b.Parent = Enum.Material.Glass, 0.18, rodzic
	return b
end
function S.banka(rodzic: Instance, kolor: Color3?): BasePart
	local b = klocek(V3(1, 1, 1), kolor or hex("#BFF1FF"), 0.62, Enum.PartType.Ball)
	b.Material, b.Reflectance, b.Parent = Enum.Material.Glass, 0.12, rodzic
	return b
end

function S.krok(dt: number, lista, cele)
	for i = #zywe, 1, -1 do
		local ok, dalej = pcall(zywe[i].krok, dt, lista, cele)
		if not ok then warn("[sztuczki]", dalej) end
		if not ok or not dalej then table.remove(zywe, i) end
	end
end
return S
