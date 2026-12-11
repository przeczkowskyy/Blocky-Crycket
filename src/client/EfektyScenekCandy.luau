--!nonstrict
--[[
	EfektyScenekCandy — wspólne klocki efektów scenek kowala (ScenkaKowala) i maga (ScenkaMaga) w stylu Candy Sky
	(D-265; Paweł 11.12.2026: „Wgraj je do gry, żeby kucie i enchant działy się w nowych wnętrzach”). Wzór wyglądu:
	podglądy Pawła swiat/kucie_candy/scenka.luau i swiat/enchant_candy/scenka.luau — gwiazdki-iskry, kule, promienie
	i krążki z Neonu, ciemna kreska obrysu (Highlight), pierścienie z ciemnymi krawędziami.

	Podglądy co klatkę stawiają wszystkie części od nowa; w grze (telefon) byłoby to za drogie, więc tu jest pula:
	klatka rysuje się „od zera” tymi samymi wywołaniami co we wzorze (kula, blok, walec, krazek, slup, gwiazdka,
	pierscien), ale części bierze z puli i tylko przestawia, a czego klatka nie użyła, chowa. Po pierwszych klatkach
	nie powstają już nowe części, a limit puli pilnuje, żeby scena nigdy nie urosła ponad miarę.

	Użycie (co klatkę):  w:klatka()  …rysowanie…  w:koniec()
	Warstwa z obrysem (kolor kreski w M.warstwa) albo bez — poświaty, promienie, słupy. Pierścienie (SurfaceGui na
	płaskiej niewidocznej części) mają własną ciemną kreskę, więc warto je rysować w warstwie bez obrysu.
	Wszystko lokalne: bez kolizji, zapytań i cieni, bez świateł; znika razem z folderem scenki (KinoLosowania).
]]
local M = {}

local UKRYTE = CFrame.new(0, -400, 0) -- schowek nieużytych części (zakotwiczone, więc nie spadają)
local LIMIT = 140 -- najwięcej części jednego kształtu i materiału w warstwie
local LIMIT_PIERSCIENI = 6
local PPS = 32 -- piksele na stud w pierścieniach
local NEON = Enum.Material.Neon
local KULA, BLOK, WALEC = Enum.PartType.Ball, Enum.PartType.Block, Enum.PartType.Cylinder
local PION = CFrame.Angles(0, 0, math.rad(90)) -- oś walca (X) obrócona w pion ramki
local BIEL = Color3.new(1, 1, 1)

------------------------------------------------------------ krzywe czasu (jak we wzorach)
function M.gladko(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

function M.backOut(x: number): number
	x = math.clamp(x, 0, 1)
	return 1 + 2.7 * (x - 1) ^ 3 + 1.7 * (x - 1) ^ 2
end

function M.odc(t: number, a: number, b: number): number
	return math.clamp((t - a) / (b - a), 0, 1)
end

function M.hasz(i: number): number -- stała „losowość” z numeru (te same iskry co klatkę)
	local x = math.sin(i * 12.9898 + 4.1414) * 43758.5453
	return x - math.floor(x)
end

function M.bezier(p0: Vector3, c0: Vector3, c1: Vector3, p1: Vector3, u: number): Vector3
	local a = 1 - u
	return p0 * (a * a * a) + c0 * (3 * a * a * u) + c1 * (3 * a * u * u) + p1 * (u * u * u)
end

------------------------------------------------------------ warstwa
local W = {}
W.__index = W

-- obrys: kolor kreski (Highlight na całej warstwie) albo nil (warstwa poświat)
function M.warstwa(rodzic: Instance, nazwa: string, obrys: Color3?)
	local model = Instance.new("Model")
	model.Name = nazwa
	local w = setmetatable({ model = model, pule = {}, pier = { lista = {}, n = 0, widac = 0 },
		kam = Vector3.new(0, 0, 0), kreska = obrys or Color3.fromRGB(40, 20, 30) }, W)
	if obrys then
		local h = Instance.new("Highlight")
		h.Name = "Obrys"
		h.Adornee = model
		h.OutlineColor = obrys
		h.OutlineTransparency = 0
		h.FillTransparency = 1
		h.DepthMode = Enum.HighlightDepthMode.Occluded
		h.Parent = model
	end
	model.Parent = rodzic
	return w
end

-- początek klatki: kamera (części „do kamery”) i wyzerowane liczniki puli
function W:klatka(kolorKreski: Color3?)
	local kam = workspace.CurrentCamera
	if kam then
		self.kam = kam.CFrame.Position
	end
	if kolorKreski then
		self.kreska = kolorKreski
	end
	for _, wg in self.pule do
		for _, p in wg do
			p.n = 0
		end
	end
	self.pier.n = 0
end

-- koniec klatki: chowa części i pierścienie, których ta klatka nie użyła
function W:koniec()
	for _, wg in self.pule do
		for _, p in wg do
			for i = p.n + 1, p.widac do
				local c = p.czesci[i]
				c.Transparency = 1
				c.CFrame = UKRYTE
			end
			p.widac = p.n
		end
	end
	local pp = self.pier
	for i = pp.n + 1, pp.widac do
		local r = pp.lista[i]
		r.sg[1].Enabled = false
		r.sg[2].Enabled = false
		r.p.CFrame = UKRYTE
	end
	pp.widac = pp.n
end

function W:usun()
	self.model:Destroy()
end

local function wez(self, ksztalt: Enum.PartType, mat: Enum.Material): Part?
	local wg = self.pule[ksztalt]
	if not wg then
		wg = {}
		self.pule[ksztalt] = wg
	end
	local p = wg[mat]
	if not p then
		p = { czesci = {}, n = 0, widac = 0 }
		wg[mat] = p
	end
	if p.n >= LIMIT then
		return nil
	end
	p.n += 1
	local c = p.czesci[p.n]
	if not c then
		c = Instance.new("Part")
		c.Name = "Fx"
		c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
		c.Shape = ksztalt
		c.Material = mat
		c.TopSurface, c.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		c.Transparency = 1
		c.CFrame = UKRYTE
		c.Parent = self.model
		p.czesci[p.n] = c
	end
	return c
end

------------------------------------------------------------ kształty
function W:kula(poz: Vector3, d: number, kolor: Color3, przezr: number?, mat: Enum.Material?)
	local c = wez(self, KULA, mat or NEON)
	if c then
		d = math.max(d, 0.02)
		c.Size = Vector3.new(d, d, d)
		c.CFrame = CFrame.new(poz)
		c.Color = kolor
		c.Transparency = przezr or 0
	end
end

function W:blok(cf: CFrame, rozmiar: Vector3, kolor: Color3, przezr: number?, mat: Enum.Material?)
	local c = wez(self, BLOK, mat or NEON)
	if c then
		c.Size = Vector3.new(math.max(rozmiar.X, 0.02), math.max(rozmiar.Y, 0.02), math.max(rozmiar.Z, 0.02))
		c.CFrame = cf
		c.Color = kolor
		c.Transparency = przezr or 0
	end
end

-- walec wzdłuż osi X ramki cf (rozmiar: długość, średnica, średnica)
function W:walec(cf: CFrame, rozmiar: Vector3, kolor: Color3, przezr: number?)
	local c = wez(self, WALEC, NEON)
	if c then
		c.Size = Vector3.new(math.max(rozmiar.X, 0.02), math.max(rozmiar.Y, 0.02), math.max(rozmiar.Z, 0.02))
		c.CFrame = cf
		c.Color = kolor
		c.Transparency = przezr or 0
	end
end

-- płaski krążek w płaszczyźnie XZ ramki cf
function W:krazek(cf: CFrame, r: number, grub: number, kolor: Color3, przezr: number?)
	self:walec(cf * PION, Vector3.new(grub, 2 * r, 2 * r), kolor, przezr)
end

-- pionowy słup światła od punktu dol w górę
function W:slup(dol: Vector3, wys: number, srednica: number, kolor: Color3, przezr: number?)
	self:walec(CFrame.new(dol + Vector3.new(0, wys / 2, 0)) * PION, Vector3.new(wys, srednica, srednica), kolor, przezr)
end

-- ramka zwrócona do kamery (−Z patrzy w kamerę, jak doKamery we wzorach)
function W:doKamery(poz: Vector3): CFrame
	if (self.kam - poz).Magnitude < 0.01 then
		return CFrame.new(poz)
	end
	return CFrame.lookAt(poz, self.kam)
end

-- osie kadru w poziomie: „w bok” (jak RightVector ramki doKamery) i „do kamery”
function W:osie(poz: Vector3): (Vector3, Vector3)
	local d = (self.kam - poz) * Vector3.new(1, 0, 1)
	local doK = if d.Magnitude > 0.01 then d.Unit else Vector3.new(0, 0, 1)
	return doK:Cross(Vector3.yAxis), doK
end

-- czteroramienna gwiazdka-iskra zwrócona do kamery, z białym środkiem
function W:gwiazdka(poz: Vector3, d: number, kolor: Color3, obrot: number?, przezr: number?)
	if d < 0.03 then
		return
	end
	local cf = self:doKamery(poz) * CFrame.Angles(0, 0, obrot or 0)
	local pr = przezr or 0
	self:blok(cf, Vector3.new(d * 0.24, d, 0.05), kolor, pr)
	self:blok(cf, Vector3.new(d, d * 0.24, 0.05), kolor, pr)
	self:kula(poz, d * 0.32, BIEL, pr)
end

------------------------------------------------------------ pierścień (SurfaceGui z obu stron płaskiej części)
local function kolo(sg: SurfaceGui, z: number)
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.5)
	f.BackgroundTransparency = 1
	f.ZIndex = z
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = f
	local s = Instance.new("UIStroke")
	s.Parent = f
	f.Parent = sg
	return { f = f, s = s }
end

local function nowyPierscien(self)
	local p = Instance.new("Part")
	p.Name = "Pierscien"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(1, 0.05, 1)
	p.CFrame = UKRYTE
	local r = { p = p, sg = {}, kreska = {}, pas = {} }
	for i, sciana in { Enum.NormalId.Top, Enum.NormalId.Bottom } do
		local sg = Instance.new("SurfaceGui")
		sg.Face = sciana
		sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		sg.PixelsPerStud = PPS
		sg.LightInfluence = 0
		sg.Brightness = 1.5
		sg.Enabled = false
		sg.Parent = p
		r.sg[i] = sg
		r.kreska[i] = kolo(sg, 1)
		r.pas[i] = kolo(sg, 2)
	end
	p.Parent = self.model
	return r
end

-- pierścień w płaszczyźnie XZ ramki cf: promień i szerokość pasa w studach; kreska = ciemne krawędzie
function W:pierscien(cf: CFrame, promien: number, szer: number, kolor: Color3, przezr: number?, kreska: boolean?)
	local pp = self.pier
	if pp.n >= LIMIT_PIERSCIENI then
		return
	end
	pp.n += 1
	local r = pp.lista[pp.n]
	if not r then
		r = nowyPierscien(self)
		pp.lista[pp.n] = r
	end
	local pr = math.clamp(przezr or 0, 0, 1)
	local k = if kreska then 0.05 else 0
	local D = 2 * (promien + szer + k) + 0.2
	r.p.Size = Vector3.new(D, 0.05, D)
	r.p.CFrame = cf
	-- UIStroke leży na zewnątrz ramki: ramka o średnicy 2R − szer daje pas wyśrodkowany na promieniu R
	local dPas = math.max((2 * promien - szer) * PPS, 1)
	local dKr = math.max((2 * promien - szer - 2 * k) * PPS, 1)
	for i = 1, 2 do
		r.sg[i].Enabled = true
		local pas, kr = r.pas[i], r.kreska[i]
		pas.f.Size = UDim2.fromOffset(dPas, dPas)
		pas.s.Thickness = math.max(szer * PPS, 1)
		pas.s.Color = kolor
		pas.s.Transparency = pr
		kr.f.Visible = kreska == true
		if kreska then
			kr.f.Size = UDim2.fromOffset(dKr, dKr)
			kr.s.Thickness = math.max((szer + 2 * k) * PPS, 1)
			kr.s.Color = self.kreska
			kr.s.Transparency = pr
		end
	end
end

return M
