-- Wykrywacz przenikania brył w ujęciach filmu (szablon dla kolizje.py; uruchamiany w Play, po stronie klienta).
-- Dla każdej pary {ujęcie, czas} ustawia stopklatkę i szuka brył sceny wchodzących w mapę, plan filmu i w siebie
-- nawzajem (głębokość liczona próbkowaniem pudełek — siatki mają pudełka większe niż kształt, więc mały wynik przy
-- hełmie czy rękawicy bywa fałszywy: potwierdzaj stopklatką). `luz` = najniższy punkt modelu względem podłoża.
local LISTA = __LISTA__
local PROG = __PROG__
local POMIN = { Gwiazdka = true, Blysk = true, Iskry = true, Kurz = true, Pylki = true, SwiatloZaBrama = true, Kropla = true, Powieka = true,
	Ryba = true, Kopiec = true }
local F = game.ReplicatedStorage.FilmZapowiedz
local U = require(F.__MODUL__)
local A = require(F.Aktorzy)
local RunService = game:GetService("RunService")
__PRZED__
local scena = A.scena()
local film = workspace:FindFirstChild("FilmZapowiedz")
local function korzenModelu(p)
	local x = p
	while x.Parent and x.Parent ~= scena and x.Parent ~= workspace and not (x.Parent.Parent == workspace and x.Parent:IsA("Folder")) do
		x = x.Parent
	end
	return x
end
local function sciezka(p)
	local t, x = {}, p
	while x and x ~= workspace and #t < 3 do table.insert(t, 1, x.Name) x = x.Parent end
	return table.concat(t, "/")
end
local function gleb(a, b)
	local N, maxd = 4, 0
	for i = 0, N do for j = 0, N do for k = 0, N do
		local pt = a.CFrame * Vector3.new((i / N - 0.5) * a.Size.X, (j / N - 0.5) * a.Size.Y, (k / N - 0.5) * a.Size.Z)
		local l = b.CFrame:PointToObjectSpace(pt)
		local dx, dy, dz = b.Size.X / 2 - math.abs(l.X), b.Size.Y / 2 - math.abs(l.Y), b.Size.Z / 2 - math.abs(l.Z)
		if dx > 0 and dy > 0 and dz > 0 then
			maxd = math.max(maxd, math.min(dx, dy, dz))
		end
	end end end
	return maxd
end
local function aabb(p)
	local cf, s = p.CFrame, p.Size / 2
	local r = Vector3.new(math.abs(cf.RightVector.X) * s.X + math.abs(cf.UpVector.X) * s.Y + math.abs(cf.LookVector.X) * s.Z,
		math.abs(cf.RightVector.Y) * s.X + math.abs(cf.UpVector.Y) * s.Y + math.abs(cf.LookVector.Y) * s.Z,
		math.abs(cf.RightVector.Z) * s.X + math.abs(cf.UpVector.Z) * s.Y + math.abs(cf.LookVector.Z) * s.Z)
	return cf.Position - r, cf.Position + r
end
local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Exclude
rp.FilterDescendantsInstances = { film }
local wyn = {}
for _, para in LISTA do
	local n, t = para[1], para[2]
	U.stopklatka(n, t)
	for _ = 1, 4 do RunService.PreRender:Wait() RunService.Heartbeat:Wait() end
	local pary, widziane = {}, {}
	local lista = {}
	for _, a in scena:GetDescendants() do
		if a:IsA("BasePart") and a.Transparency < 0.95 and a.Size.Magnitude < 30 and a.Position.Y > -400 then
			local ma = korzenModelu(a)
			if not POMIN[ma.Name] and not POMIN[a.Name] then
				local lo, hi = aabb(a)
				table.insert(lista, { a = a, m = ma, lo = lo, hi = hi })
			end
		end
	end
	-- ruchome części planu: kłódka i ogniwa
	local brama = film and film:FindFirstChild("Plany") and film.Plany:FindFirstChild("A") and film.Plany.A:FindFirstChild("Brama")
	if brama then
		for _, a in brama:GetDescendants() do
			if a:IsA("BasePart") and a.Transparency < 0.95 and (a.Name == "Klodka" or (a.Parent and string.sub(a.Parent.Name, 1, 7) == "Lancuch")) then
				local lo, hi = aabb(a)
				table.insert(lista, { a = a, m = if a.Name == "Klodka" then a else a.Parent, lo = lo, hi = hi, plan = true })
			end
		end
	end
	local function dodaj(d, a, ma, b, opisB)
		if d >= PROG then
			table.insert(pary, { d, ma.Name .. "/" .. a.Name, opisB })
		end
	end
	for i, x in lista do
		local a, ma = x.a, x.m
		-- z mapą i planem (bryły z CanQuery)
		local op = OverlapParams.new()
		op.FilterType = Enum.RaycastFilterType.Exclude
		op.FilterDescendantsInstances = if x.plan then { brama } else { ma }
		op.RespectCanCollide = false
		for _, b in workspace:GetPartsInPart(a, op) do
			if b.Transparency < 0.95 and not b:IsA("Terrain") then
				local klucz = a:GetFullName() .. "|" .. b:GetFullName()
				if not widziane[klucz] then
					widziane[klucz] = true
					dodaj(math.max(gleb(a, b), gleb(b, a)), a, ma, b, sciezka(b))
				end
			end
		end
		-- własna łapa we własnej głowie albo tułowiu (kot z podniesionymi łapami)
		if a.Name == "Lapka" then
			for _, y in lista do
				if y.m == ma and (y.a.Name == "Glowa" or y.a.Name == "Mordka" or y.a.Name == "Koszulka") then
					dodaj(math.max(gleb(a, y.a), gleb(y.a, a)), a, ma, y.a, "WŁASNA " .. y.a.Name)
				end
			end
		end
		-- z innymi aktorami i rekwizytami (bez CanQuery)
		for j = i + 1, #lista do
			local y = lista[j]
			if y.m ~= ma and not (x.plan and y.plan) and x.lo.X < y.hi.X and y.lo.X < x.hi.X and x.lo.Y < y.hi.Y and y.lo.Y < x.hi.Y and x.lo.Z < y.hi.Z and y.lo.Z < x.hi.Z then
				local klucz = a:GetFullName() .. "|" .. y.a:GetFullName()
				if not widziane[klucz] then
					widziane[klucz] = true
					dodaj(math.max(gleb(a, y.a), gleb(y.a, a)), a, ma, y.a, y.m.Name .. "/" .. y.a.Name)
				end
			end
		end
	end
	table.sort(pary, function(x, y) return x[1] > y[1] end)
	local linie = {}
	for i = 1, math.min(#pary, __ILE__) do
		table.insert(linie, ("%.2f %s <> %s"):format(pary[i][1], pary[i][2], pary[i][3]))
	end
	-- luz nad podłożem: najniższy punkt każdego modelu sceny względem prawdziwego podłoża pod nim
	local doly = {}
	for _, x in lista do
		local d = doly[x.m]
		if not d or x.lo.Y < d.y then
			doly[x.m] = { y = x.lo.Y, p = x.a.Position, n = x.a.Name }
		end
	end
	local luzy = {}
	for m, d in doly do
		local r = workspace:Raycast(Vector3.new(d.p.X, d.y + 1.2, d.p.Z), Vector3.new(0, -4, 0), rp)
		if r then
			local luz = d.y - r.Position.Y
			if math.abs(luz) >= 0.05 and math.abs(luz) < 1.0 then
				table.insert(luzy, ("%s/%s %+.2f"):format(m.Name, d.n, luz))
			end
		end
	end
	table.sort(luzy)
	table.insert(wyn, ("== %d:%.2f (%d par, blad=%s)\n%s\n  luz: %s"):format(n, t, #pary, tostring(require(F.Film).blad), table.concat(linie, "\n"), table.concat(luzy, "; ")))
end
return table.concat(wyn, "\n")
