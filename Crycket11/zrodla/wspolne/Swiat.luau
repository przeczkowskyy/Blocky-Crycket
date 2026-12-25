--!optimize 2
-- ŚWIAT U GRACZA: gdzie teraz stoi korytarz, wspólne niebo i to, co znika z drogi kamery. Liczby (układ, kolizje) są w LobbyDane.
-- Skille grają zawsze w BoiskoDane.CF, więc przed strzałem na innym pasie przesuwa się cały świat: Swiat.kotwicz(nr).
--   Swiat.nr, Swiat.Z[nr], Swiat.pas(nr) → CFrame, Swiat.lobby() → CFrame    -- układy zmieniają się po kotwiczeniu, więc nie zapamiętuj ich
--   Swiat.gdzie(p) → 0–3, Swiat.wypchnij(p, r) → p                            -- p w układzie lobby
--   Swiat.dodaj(folder | funkcja(v) | { cz, cf, uklad }) → odłącz()           -- co jedzie ze światem
--   Swiat.kotwicz(nr) → o ile się przesunął (Vector3 w świecie)
--   Swiat.ustaw(p, dt)                                                       -- co klatkę: niebo, dalekie drobiazgi, ściany między kamerą a kotkiem
--   Swiat.swiatlo(z) → jasność, barwa otoczenia (Lighting ustawia pętla gry)
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local S = require(Wspolne:WaitForChild("Siatki"))
local D = require(script.Parent.LobbyDane)
local BD = require(script.Parent.BoiskoDane)
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local pi, max, min, abs, clamp, floor = math.pi, math.max, math.min, math.abs, math.clamp, math.floor
local NEON, WALEC = Enum.Material.Neon, Enum.PartType.Cylinder
local W = { nr = 1, Z = D.Z, wypchnij = D.wypchnij }

---------------------------------------------------------------- układy
local lobby, pasy = nil, {}
local function licz(nr)
	W.nr = nr
	lobby = BD.CF * CF(0, 0, -D.Z[nr])
	for i, z in D.Z do pasy[i] = BD.CF * CF(0, 0, z - D.Z[nr]) end
end
licz(1)
function W.lobby() return lobby end
function W.pas(nr) return pasy[nr] end
function W.gdzie(p) -- 0: plac z zagrodami
	for i = #D.Z, 1, -1 do if p.Z <= D.Z[i] + BD.TYL then return i end end
	return 0
end

---------------------------------------------------------------- przesuwanie świata
local listy, foldery, funkcje = {}, {}, {}
function W.dodaj(x)
	local gdzie = if type(x) == "function" then funkcje elseif type(x) == "table" and x.cz then listy else foldery
	table.insert(gdzie, x)
	return function()
		local i = table.find(gdzie, x)
		if i then table.remove(gdzie, i) end
	end
end
function W.kotwicz(nr)
	if nr == W.nr or not D.Z[nr] then return Vector3.zero end
	local stary = lobby.Position
	licz(nr)
	local v = lobby.Position - stary
	local cz, cf = {}, {}
	local function daj(p, q)
		if p:IsDescendantOf(workspace) then
			table.insert(cz, p)
			table.insert(cf, q)
		else
			p.CFrame = q -- schowane na czas skilla: BulkMoveTo rusza tylko to, co jest w świecie
		end
	end
	for _, l in listy do -- części świata mają zapisane miejsce w swoim układzie, więc nic się nie rozjeżdża po wielu przesunięciach
		local u = l.uklad()
		for i, p in l.cz do daj(p, u * l.cf[i]) end
	end
	for _, f in foldery do for _, p in f:GetDescendants() do if p:IsA("BasePart") then daj(p, p.CFrame + v) end end end
	workspace:BulkMoveTo(cz, cf, Enum.BulkMoveMode.FireCFrameChanged)
	for _, f in funkcje do f(v) end
	W.niebo(W.p.Z) -- niebo i słońce od razu, nie w następnej klatce
	return v
end

---------------------------------------------------------------- niebo: jedno na cały świat, barwa zależy od pasa. Pod światem morze chmur w barwie horyzontu.
-- barwy z ekranu; jasne: przeliczone na Neon, inaczej wychodzą białe
local NIEBA = {
	[0] = { jasne = true, { 0, RGB(178, 116, 224) }, { 0.34, RGB(222, 126, 214) }, { 0.49, RGB(246, 158, 212) }, { 0.55, RGB(170, 176, 248) }, { 0.64, RGB(96, 152, 246) }, { 1, RGB(56, 98, 222) } },
	{ jasne = true, { 0, RGB(150, 200, 230) }, { 0.46, RGB(178, 218, 236) }, { 0.5, RGB(190, 230, 252) }, { 0.56, RGB(124, 198, 252) }, { 0.68, RGB(74, 160, 246) }, { 1, RGB(40, 108, 224) } },
	{ jasne = true, { 0, RGB(238, 176, 104) }, { 0.45, RGB(250, 200, 136) }, { 0.5, RGB(255, 222, 160) }, { 0.535, RGB(255, 206, 140) }, { 0.59, RGB(166, 212, 204) }, { 0.70, RGB(74, 180, 220) }, { 1, RGB(34, 116, 204) } },
	{ { 0, RGB(120, 92, 214) }, { 0.36, RGB(186, 104, 214) }, { 0.5, RGB(236, 128, 206) }, { 0.60, RGB(150, 104, 222) }, { 0.74, RGB(84, 88, 212) }, { 1, RGB(58, 74, 190) } },
	noc = { { 0, RGB(26, 18, 62) }, { 0.40, RGB(44, 28, 96) }, { 0.5, RGB(112, 52, 146) }, { 0.56, RGB(58, 34, 118) }, { 0.70, RGB(32, 24, 84) }, { 1, RGB(18, 14, 48) } },
	papier = { { 0, RGB(150, 128, 98) }, { 0.46, RGB(176, 152, 116) }, { 0.5, RGB(204, 180, 142) }, { 0.58, RGB(186, 160, 122) }, { 1, RGB(140, 114, 84) } },
}
for _, n in NIEBA do if n.jasne then for _, q in n do if type(q) == "table" then q[2] = S.E(q[2]) end end end end
local SWIATLO = { [0] = { 1.35, RGB(158, 146, 168) }, { 1.4, RGB(156, 158, 158) }, { 1.4, RGB(166, 150, 150) }, { 1.35, RGB(158, 146, 168) } }
local R, DYM = 920, -17 -- promień nieba i wysokość morza chmur
local GDZIE = { -52, D.Z[1] + D.DO, D.Z[2] + D.DO } -- między którymi pasami zmienia się barwa (z lobby)
local function miks(z) -- → numer nieba, ile już następnego (0–1)
	for i = #GDZIE, 1, -1 do
		local x = (GDZIE[i] + 26 - z) / 52
		if x > 0 then
			x = min(1, x)
			return i - 1, x * x * (3 - 2 * x)
		end
	end
	return 0, 0
end
local function barwa(n, x)
	local c = n[1][2]
	for q = 2, #n do
		local a, b = n[q - 1][1], n[q][1]
		local u = clamp((x - a) / (b - a), 0, 1)
		c = c:Lerp(n[q][2], u * u * (3 - 2 * u))
	end
	return c
end
local kopuly, dymy, gory = nil, {}, {}
local morze, wieko, slonce
local nocx, nocr = 0, nil -- noc albo papier na czas skilla
local gz, gn, gnoc = nil, nil, nil -- dla czego niebo jest już ustawione
function W.niebo(z) -- niebo dla gracza stojącego na z (układ lobby)
	if not kopuly then return end
	if not gz or abs(z - gz) > 3 or gn ~= W.nr then -- jedzie za graczem; jest tak daleko, że kroku nie widać
		gz, gn = z, W.nr
		-- środek leży daleko z przodu: przezroczyste siatki rysują się od najdalszego środka, więc efekty zostają przed niebem
		local cf = lobby * CF(0, 0, z - 300)
		for _, m in kopuly do m.CFrame = cf end
		morze.CFrame, wieko.CFrame = cf * CF(0, DYM, 0) * KAT(0, 0, pi / 2), cf * CF(0, R - 2, 0) * KAT(0, 0, pi / 2)
		if slonce then for _, p in slonce do p.CFrame = lobby * CF(250, 118, z - 640) end end
	elseif gnoc == nocx then
		return
	end
	gnoc = nocx
	local i, x = miks(z)
	for j = 0, 3 do kopuly[j].Transparency = 1 - (1 - (if j == i then x elseif j == i + 1 and x > 0 then 0 else 1)) * (1 - nocx) end
	for _, n in { "noc", "papier" } do kopuly[n].Transparency = if n == nocr and nocx > 0 then 0 else 1 end
	local d, g = dymy[i]:Lerp(dymy[min(3, i + 1)], x), gory[i]:Lerp(gory[min(3, i + 1)], x)
	if nocr then d, g = d:Lerp(dymy[nocr], nocx), g:Lerp(gory[nocr], nocx) end
	morze.Color, wieko.Color = d, g
	if slonce then
		local w = (if i == 2 then 1 - x elseif i == 1 then x else 0) * (1 - nocx)
		for _, p in slonce do p.Transparency = if w > 0.98 then 0.02 else 1 - w end
	end
end
function W.nastroj(rodzaj, x) -- noc albo papier zastępuje zwykłe niebo (woła Boisko:fala)
	nocr, nocx = rodzaj, x
	if gz then W.niebo(gz) end
end
function W.slonce(cz) -- części słońca pustyni (stawia je strefa)
	slonce, gz = cz, nil
	W.niebo(W.p.Z)
end
function W.swiatlo(z)
	local i, x = miks(z)
	local a, b = SWIATLO[i], SWIATLO[min(3, i + 1)]
	return a[1] + (b[1] - a[1]) * x, a[2]:Lerp(b[2], x)
end
function W.postaw(rodzic) -- niebo; woła je Lobby.nowe i Boisko.nowe, buduje się raz
	if W.dom then return end
	W.dom = Instance.new("Folder")
	W.dom.Name, W.dom.Parent = "Niebo", rodzic
	local k = {}
	for j, n in NIEBA do
		local m = S.niebo(230, -230, 230, n, true)
		m.Name, m.Transparency = "Niebo_" .. j, 1
		m.Size *= R / 230 * (if type(j) == "number" then 1 + 0.01 * j else 1.05) -- następne niebo leży za poprzednim, nocne za wszystkimi
		k[j], dymy[j], gory[j] = m, barwa(n, 0.5 + DYM / (2 * R)), n[#n][2]
		m.Parent = W.dom
	end
	local function tarcza()
		local p = Instance.new("Part")
		p.Name, p.Shape, p.Size, p.Material = "Tarcza", WALEC, V3(1, 2 * R, 2 * R), NEON
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Parent = true, false, false, false, false, W.dom
		return p
	end
	morze, wieko = tarcza(), tarcza()
	kopuly = k
	W.niebo(W.p.Z)
end

---------------------------------------------------------------- co widać: dalekie drobiazgi gasną, a to, co stanęło między kamerą a kotkiem, robi się przezroczyste
W.p = D.START -- ostatnie miejsce gracza
local drobne, zaslony = {}, {}
local DALEKO, ZNIKA = 190, 30
function W.drobne(cz, z) table.insert(drobne, { cz = cz, z = z, t = 0 }) end -- z: gdzie stoją (układ lobby)
function W.zaslona(cz, bryly, gui) table.insert(zaslony, { cz = cz, bryly = bryly, gui = gui, t = 0, jest = 0 }) end -- bryly: { { róg, róg }, … } w układzie lobby
function W.sprzataj() -- po usunięciu pasa albo lobby: wyrzuca z obu list to, czego już nie ma
	for _, l in { drobne, zaslony } do
		for i = #l, 1, -1 do if #l[i].cz == 0 or not l[i].cz[1].Parent then table.remove(l, i) end end
	end
end
function W.blisko(z0, z1) return W.p.Z > z0 - 45 and W.p.Z < z1 + 45 end -- czy warto animować to, co stoi między z0 a z1
local function przecina(a, b, k, d) -- czy odcinek k → k + d przechodzi przez bryłę o rogach a, b
	local u0, u1 = 0, 1
	for o = 1, 3 do
		local p, q, x, y
		if o == 1 then p, q, x, y = k.X, d.X, a.X, b.X elseif o == 2 then p, q, x, y = k.Y, d.Y, a.Y, b.Y else p, q, x, y = k.Z, d.Z, a.Z, b.Z end
		if abs(q) < 1e-4 then
			if p < x or p > y then return false end
		else
			local s, e = (x - p) / q, (y - p) / q
			if s > e then s, e = e, s end
			u0, u1 = max(u0, s), min(u1, e)
			if u0 > u1 then return false end
		end
	end
	return true
end
function W.ustaw(p, dt)
	W.p = p
	W.niebo(p.Z)
	local k = lobby:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position)
	for _, g in drobne do
		local t = floor(clamp((abs(g.z - k.Z) - DALEKO) / ZNIKA, 0, 1) * 6 + 0.5) / 6
		if t ~= g.t then
			g.t = t
			for _, c in g.cz do c.Transparency = t end
		end
	end
	local d = p + V3(0, 3, 0) - k
	for _, z in zaslony do
		local cel = 0
		for _, q in z.bryly do if przecina(q[1], q[2], k, d) then cel = 0.86 end end
		if z.t ~= cel then
			z.t = if z.t < cel then min(cel, z.t + dt * 5) else max(cel, z.t - dt * 4)
			if abs(z.t - z.jest) > 0.05 or z.t == cel then
				z.jest = z.t
				for _, c in z.cz do c.Transparency = z.t end
				if z.gui then for _, g in z.gui do g.Enabled = z.t < 0.4 end end
			end
		end
	end
end
return W
