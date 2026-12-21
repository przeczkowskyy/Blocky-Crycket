--!strict
-- Aktorzy: klony postaci z ReplicatedStorage/FilmAktorzy na scenie klienta i pozy na stawach Motor6D.
-- Poza = { [nazwa części albo motoru] = {rx, ry, rz, dy?} } w stopniach (konwencja KotScenki z gry:
-- rx > 0 unosi zwisającą kończynę do przodu, rx głowy > 0 = patrzy w górę, rx tułowia < 0 = pochyla się).
-- Klip = { {t, poza}, ... } z wygładzeniem sześciennym między kluczami; `petla` = długość pętli w sekundach.
local RS = game:GetService("ReplicatedStorage")

local Aktorzy = {}

export type Poza = { [string]: { number } }
export type Klip = { petla: number?, [number]: { any } }

local function scena(): Folder
	local w = workspace:FindFirstChild("FilmZapowiedz") :: Folder
	local s = w:FindFirstChild("Scena") :: Folder?
	if not s then
		local f = Instance.new("Folder")
		f.Name = "Scena"
		f.Parent = w
		s = f
	end
	return s :: Folder
end
Aktorzy.scena = scena

function Aktorzy.wyczysc()
	scena():ClearAllChildren()
end

local function gladko3(u: number): number
	u = math.clamp(u, 0, 1)
	return if u < 0.5 then 4 * u * u * u else 1 - (-2 * u + 2) ^ 3 / 2
end
Aktorzy.gladko3 = gladko3

-- poza klipu w chwili t (klucze posortowane po t)
function Aktorzy.klip(k: Klip, t: number): Poza
	local n = #k
	if n == 0 then
		return {}
	end
	if k.petla then
		t = t % (k.petla :: number)
	end
	if t <= k[1][1] then
		return k[1][2]
	end
	if t >= k[n][1] then
		return k[n][2]
	end
	local i = 1
	while i < n and k[i + 1][1] < t do
		i += 1
	end
	local a, b = k[i], k[i + 1]
	local u = gladko3((t - a[1]) / math.max(1e-6, b[1] - a[1]))
	return Aktorzy.miesz(a[2], b[2], u)
end

function Aktorzy.miesz(a: Poza, b: Poza, u: number): Poza
	local w: Poza = {}
	for nazwa, va in a do
		local vb = b[nazwa] or { 0, 0, 0, 0 }
		w[nazwa] = {
			va[1] + ((vb[1] or 0) - va[1]) * u,
			(va[2] or 0) + ((vb[2] or 0) - (va[2] or 0)) * u,
			(va[3] or 0) + ((vb[3] or 0) - (va[3] or 0)) * u,
			(va[4] or 0) + ((vb[4] or 0) - (va[4] or 0)) * u,
		}
	end
	for nazwa, vb in b do
		if not a[nazwa] then
			w[nazwa] = { vb[1] * u, (vb[2] or 0) * u, (vb[3] or 0) * u, (vb[4] or 0) * u }
		end
	end
	return w
end

-- suma póz (warstwy: oddech na wierzchu pozy głównej)
function Aktorzy.dodaj(...: Poza): Poza
	local w: Poza = {}
	for _, p in { ... } do
		for nazwa, v in p do
			local s = w[nazwa] or { 0, 0, 0, 0 }
			w[nazwa] = { s[1] + (v[1] or 0), s[2] + (v[2] or 0), s[3] + (v[3] or 0), s[4] + (v[4] or 0) }
		end
	end
	return w
end

-- Wartość stawu jako CFrame: kąty {rx, ry, rz, dy} albo gotowy CFrame (klipy z gry zapisane obrotami)
local function naCF(v: any): CFrame
	if typeof(v) == "CFrame" then
		return v
	end
	return CFrame.new(0, v[4] or 0, 0) * CFrame.Angles(math.rad(v[1] or 0), math.rad(v[2] or 0), math.rad(v[3] or 0))
end
Aktorzy.naCF = naCF

-- mieszanie dwóch póz po stawach jako CFrame (poza z kątów ↔ klatka klipu z gry); brak stawu = spoczynek
function Aktorzy.mieszCF(a: any, b: any, u: number): any
	local w = {}
	for nazwa, va in a do
		w[nazwa] = naCF(va):Lerp(if b[nazwa] ~= nil then naCF(b[nazwa]) else CFrame.identity, u)
	end
	for nazwa, vb in b do
		if a[nazwa] == nil then
			w[nazwa] = CFrame.identity:Lerp(naCF(vb), u)
		end
	end
	return w
end

-- warstwa na wierzch: obrót `b` dokładany po obrocie `a` (np. oddech i ogon na klatce klipu z gry)
function Aktorzy.zlozCF(a: any, b: any): any
	local w = {}
	for nazwa, va in a do
		w[nazwa] = if b[nazwa] ~= nil then naCF(va) * naCF(b[nazwa]) else naCF(va)
	end
	for nazwa, vb in b do
		if a[nazwa] == nil then
			w[nazwa] = naCF(vb)
		end
	end
	return w
end

local Aktor = {}
Aktor.__index = Aktor

-- Migotanie ścianek (z-fighting). W rigach z gry drobne bryły (podeszwa, czubek buta, szelka, zęby, ucho) mają
-- ścianki w jednej płaszczyźnie z bryłą, na której leżą: karta rysuje wtedy raz jedną, raz drugą. W grze tego nie
-- widać (spód buta stoi na ziemi, kamera jest daleko), a kamera filmu potrafi patrzeć prosto na takie miejsce —
-- śpiący król pokazywał podeszwy w ujęciu 2. Lekarstwo: w każdej parze brył tej samej kości (ten sam rodzic, więc
-- ich wzajemne położenie nie zależy od pozy) mniejsza bryła rośnie o włos na osi wspólnej ścianki i wychodzi przed
-- większą. Wołane dla każdego klonu aktora i potwora; kontrola całego filmu: swiat/zapowiedz_film/migotanie.py.
function Aktorzy.odmigotaj(m: Instance): number
	local EPS, WLOS, POLE = 0.004, 0.016, 0.02
	local grupy: { [Instance]: { Part } } = {}
	local function doGrupy(klucz: Instance, p: Part)
		local g = grupy[klucz]
		if not g then
			g = {}
			grupy[klucz] = g
		end
		table.insert(g, p)
	end
	for _, d in m:GetDescendants() do
		if d:IsA("Part") and d.Shape == Enum.PartType.Block and d.Transparency < 0.5
			and not d:FindFirstChildWhichIsA("SpecialMesh") then
			doGrupy(d, d)
			if d.Parent then
				doGrupy(d.Parent, d)
			end
		end
	end
	local function osie(p: Part): { Vector3 }
		local c = p.CFrame
		return { c.XVector, c.YVector, c.ZVector }
	end
	local function wym(p: Part, i: number): number
		return if i == 1 then p.Size.X elseif i == 2 then p.Size.Y else p.Size.Z
	end
	local function pol(p: Part, ox: { Vector3 }, u: Vector3): number
		return (math.abs(ox[1]:Dot(u)) * p.Size.X + math.abs(ox[2]:Dot(u)) * p.Size.Y + math.abs(ox[3]:Dot(u)) * p.Size.Z) / 2
	end
	local rosnie: { [Part]: { boolean } } = {}
	for _, g in grupy do
		for i = 1, #g do
			for j = i + 1, #g do
				local a, b = g[i], g[j]
				if a.Color ~= b.Color or a.Material ~= b.Material then
					local oa, ob = osie(a), osie(b)
					local rowne = true
					for k = 1, 3 do
						if math.max(math.abs(oa[k]:Dot(ob[1])), math.abs(oa[k]:Dot(ob[2])), math.abs(oa[k]:Dot(ob[3]))) < 0.9995 then
							rowne = false
							break
						end
					end
					if rowne then
						for k = 1, 3 do
							for _, znak in { 1, -1 } do
								local nrm = oa[k] * znak
								local sa = a.Position:Dot(nrm) + wym(a, k) / 2
								local sb = b.Position:Dot(nrm) + pol(b, ob, nrm)
								if math.abs(sa - sb) < EPS then
									local pole = 1
									for o = 1, 3 do
										if o ~= k then
											local u = oa[o]
											local ca, cb = a.Position:Dot(u), b.Position:Dot(u)
											local ha, hb = wym(a, o) / 2, pol(b, ob, u)
											pole *= math.max(0, math.min(ca + ha, cb + hb) - math.max(ca - ha, cb - hb))
										end
									end
									if pole >= POLE then
										local va, vb = a.Size.X * a.Size.Y * a.Size.Z, b.Size.X * b.Size.Y * b.Size.Z
										local mala, osM = a, k
										if vb <= va then
											mala = b
											local naj = -1
											for o = 1, 3 do
												local zg = math.abs(ob[o]:Dot(nrm))
												if zg > naj then
													naj, osM = zg, o
												end
											end
										end
										local r = rosnie[mala]
										if not r then
											r = { false, false, false }
											rosnie[mala] = r
										end
										r[osM] = true
									end
								end
							end
						end
					end
				end
			end
		end
	end
	local ile = 0
	for p, r in rosnie do
		p.Size += Vector3.new(if r[1] then WLOS else 0, if r[2] then WLOS else 0, if r[3] then WLOS else 0)
		ile += 1
	end
	return ile
end

-- Klonuje szablon `nazwa` z FilmAktorzy. Zwraca aktora z polami model, korzen, stawy, wys (korzeń nad ziemią).
function Aktorzy.nowy(nazwa: string, imie: string?): any
	local wzor = RS.FilmAktorzy:FindFirstChild(nazwa) :: Model
	assert(wzor, "brak aktora " .. nazwa)
	local m = wzor:Clone()
	m.Name = imie or nazwa
	Aktorzy.odmigotaj(m)
	local korzen = (m.PrimaryPart or m:FindFirstChild("HumanoidRootPart") or m:FindFirstChild("Korzen")) :: BasePart
	assert(korzen, "brak korzenia w " .. nazwa)
	local stawy: { [string]: Motor6D } = {}
	for _, d in m:GetDescendants() do
		if d:IsA("Motor6D") then
			stawy[d.Name] = d
			if d.Part1 then
				stawy[d.Part1.Name] = stawy[d.Part1.Name] or d
			end
		elseif d:IsA("BasePart") then
			d.CanCollide = false
			d.CanTouch = false
			d.CanQuery = false
			d.Anchored = (d == korzen)
			d.Massless = true
		elseif d:IsA("Script") or d:IsA("LocalScript") then
			d:Destroy()
		end
	end
	-- wysokość korzenia nad najniższym punktem modelu w pozie spoczynkowej
	local cf, rozmiar = m:GetBoundingBox()
	local dol = cf.Position.Y - rozmiar.Y / 2
	local self = setmetatable({
		model = m,
		korzen = korzen,
		stawy = stawy,
		wys = korzen.Position.Y - dol,
		rozmiar = rozmiar,
		baza = CFrame.new(),
		przypiete = {},
	}, Aktor)
	self:przelicz()
	m.Parent = scena()
	return self
end

-- Liczy `wys` (korzeń nad podłożem) od najniższego widocznego punktu postaci — podeszew, po założeniu zbroi butów —
-- a nie od spodu niewidocznego korzenia (kot stał przez to 0,22 nad ziemią). Wołać w pozie spoczynkowej.
function Aktor.przelicz(self: any)
	local dol = math.huge
	for _, d in self.model:GetDescendants() do
		if d:IsA("BasePart") and d ~= self.korzen and d.Transparency < 1 then
			local cf, r = d.CFrame, d.Size / 2
			dol = math.min(dol, cf.Position.Y - (math.abs(cf.RightVector.Y) * r.X + math.abs(cf.UpVector.Y) * r.Y
				+ math.abs(cf.LookVector.Y) * r.Z))
		end
	end
	if dol < math.huge then
		self.wys = self.korzen.Position.Y - dol
	end
end

-- Stawia aktora: `poz` = punkt na ziemi pod nim, `patrz` = punkt, w którego stronę patrzy (przód = −Z)
function Aktor.ustaw(self: any, poz: Vector3, patrz: Vector3?, dy: number?)
	local cel = patrz or (poz + Vector3.new(0, 0, -1))
	cel = Vector3.new(cel.X, poz.Y, cel.Z)
	local p = poz + Vector3.new(0, self.wys + (dy or 0), 0)
	self.baza = CFrame.lookAt(p, cel + Vector3.new(0, self.wys + (dy or 0), 0))
	self.korzen.CFrame = self.baza
end

-- Pozycja korzenia względem bazy (np. skok, przysiad, przesunięcie w biegu)
function Aktor.przesun(self: any, cf: CFrame)
	self.korzen.CFrame = self.baza * cf
end

-- Ustawia pozę; stawy spoza pozy wracają do spoczynku, chyba że `zostaw` = true
function Aktor.poza(self: any, p: Poza, zostaw: boolean?)
	local uzyte: { [Motor6D]: boolean } = {}
	for nazwa, v in p do
		local s = self.stawy[nazwa]
		if s and not uzyte[s] then
			uzyte[s] = true
			s.Transform = naCF(v)
		end
	end
	if not zostaw then
		for _, s in self.stawy do
			if not uzyte[s] then
				s.Transform = CFrame.new()
			end
		end
	end
end

-- Przypina rekwizyt (Part albo Model) do części aktora spawem; `cf` = położenie względem tej części
function Aktor.przypnij(self: any, rekwizyt: Instance, czesc: string, cf: CFrame): Instance
	local cz = self.model:FindFirstChild(czesc, true) :: BasePart
	assert(cz, "brak części " .. czesc)
	local glowna: BasePart
	if rekwizyt:IsA("Model") then
		glowna = (rekwizyt.PrimaryPart or rekwizyt:FindFirstChildWhichIsA("BasePart", true)) :: BasePart
		for _, d in rekwizyt:GetDescendants() do
			if d:IsA("BasePart") and d ~= glowna then
				local s = Instance.new("WeldConstraint")
				s.Part0 = glowna
				s.Part1 = d
				s.Parent = d
			end
		end
	else
		glowna = rekwizyt :: BasePart
	end
	for _, d in rekwizyt:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = false
			d.Massless = true
			d.CanCollide = false
			d.CanQuery = false
		end
	end
	if rekwizyt:IsA("BasePart") then
		rekwizyt.Anchored = false
		rekwizyt.Massless = true
		rekwizyt.CanCollide = false
	end
	if rekwizyt:IsA("Model") then
		rekwizyt:PivotTo(cz.CFrame * cf)
	else
		(rekwizyt :: BasePart).CFrame = cz.CFrame * cf
	end
	local w = Instance.new("Weld")
	w.Name = "Przypiety"
	w.Part0 = cz
	w.Part1 = glowna
	w.C0 = cz.CFrame:ToObjectSpace(glowna.CFrame)
	w.C1 = CFrame.new()
	w.Parent = glowna
	rekwizyt.Parent = self.model
	table.insert(self.przypiete, rekwizyt)
	return rekwizyt
end

function Aktor.czesc(self: any, nazwa: string): BasePart
	return self.model:FindFirstChild(nazwa, true) :: BasePart
end

function Aktor.usun(self: any)
	self.model:Destroy()
end

-- Rekwizyt sztywny z FilmRekwizyty (klon całego modelu, zakotwiczony) albo z planu
function Aktorzy.rekwizyt(nazwa: string, skala: number?): Model
	local m = (RS.FilmRekwizyty:FindFirstChild(nazwa) :: Model):Clone()
	if skala and skala ~= 1 then
		m:ScaleTo(skala)
	end
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanTouch = false
			d.CanQuery = false
		elseif d:IsA("Script") or d:IsA("LocalScript") then
			d:Destroy()
		end
	end
	m.Parent = scena()
	return m
end

return Aktorzy
