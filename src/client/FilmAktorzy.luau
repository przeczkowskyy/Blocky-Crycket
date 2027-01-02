--!nonstrict
--[[
	FilmAktorzy — aktorzy filmu otwarcia (ModuleScript; używa go FilmWstepu): koty składane z tych samych modeli co
	w grze, pozy na stawach liczone wprost z czasu filmu, rysowane twarze i rekwizyty.

		A.nowy(rodzic, wzor, skala, nazwa) → aktor { model, hrp, stawy, wys, ustaw(cf), poza(p) }
		A.klatka(klip, t) → { [kość] = CFrame }          klatka klipu kota z ReplicatedStorage.Shared.KlipyKota
		A.miesz(a, b, w)  A.dodaj(a, b)                   przejście między pozami, warstwa na wierzch
		A.bohater / A.zwykly / A.czarodziej / A.kotka      gotowe postacie filmu
		A.kawalki(aktor, id zbroi…)                        części zbroi jako osobne, swobodne rekwizyty

	Poza = { [nazwa kości] = {rx, ry, rz, dy?} w stopniach albo CFrame }. Znaki jak w scenkach gry: rx > 0 unosi
	zwisającą kończynę do przodu i podnosi wzrok, rx tułowia < 0 pochyla do przodu, rz prawej łapy > 0 odsuwa ją w bok.
	Wszystko jest lokalne, bez fizyki i bez animacji Robloxa: ta sama chwila filmu daje zawsze ten sam obraz.
]]
local RS = game:GetService("ReplicatedStorage")

local A = {}

A.TWARZE = "rbxassetid://135371379523676" -- atlas rysowanych oczu, brwi i pysków (assets/processed/FilmWstepu/FilmTwarze.png)
A.POLA = { -- { x, y, szerokość, wysokość } w atlasie 1024 × 1024
	czarOkoL = { 0, 0, 256, 256 }, czarOkoP = { 256, 0, 256, 256 }, szok = { 512, 0, 256, 256 }, spirala = { 768, 0, 256, 256 },
	kotkaOkoL = { 0, 256, 256, 256 }, kotkaOkoP = { 256, 256, 256, 256 }, lza = { 512, 256, 128, 256 }, kreski = { 640, 256, 128, 256 },
	gwiazdka = { 768, 256, 256, 256 }, usmiech = { 0, 512, 512, 256 }, smiech = { 512, 512, 512, 256 },
	kotkaPysk = { 0, 768, 256, 256 }, kotkaKrzyk = { 256, 768, 256, 256 }, czarBrewL = { 512, 768, 256, 128 }, czarBrewP = { 768, 896, 256, 128 },
	kotkaBrew = { 768, 768, 256, 128 }, czarNos = { 512, 896, 128, 128 }, rumieniec = { 640, 896, 128, 128 },
}

local FPS = 30
local TUSZ = Color3.fromRGB(14, 8, 16)
local ZLOTO = Color3.fromRGB(255, 200, 70)

local function znajdz(od: Instance?, ...: string): any
	local x: Instance? = od
	for _, n in { ... } do
		x = x and x:FindFirstChild(n)
	end
	return x
end

------------------------------------------------------------------ bryły
function A.czesc(rodzic: Instance?, nazwa: string, rozmiar: Vector3, kolor: Color3, mat: Enum.Material?, ksztalt: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.CastShadow = false
	if ksztalt then
		p.Shape = ksztalt
	end
	p.Size, p.Color = rozmiar, kolor
	p.Material = mat or Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = rodzic
	return p
end

local function klin(rodzic: Instance?, nazwa: string, rozmiar: Vector3, kolor: Color3, mat: Enum.Material?): WedgePart
	local p = Instance.new("WedgePart")
	p.Name = nazwa
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Size, p.Color = rozmiar, kolor
	p.Material = mat or Enum.Material.SmoothPlastic
	p.Parent = rodzic
	return p
end
A.klin = klin

-- przyklej bryłę do innej (cf w układzie bryły `do_`)
function A.przyklej(p: BasePart, do_: BasePart, cf: CFrame)
	p.Anchored, p.Massless = false, true
	p.CFrame = do_.CFrame * cf
	local w = Instance.new("Weld")
	w.Part0, w.Part1, w.C0 = do_, p, cf
	w.Parent = p
end

local function bezFizyki(m: Instance)
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.CanCollide, d.CanQuery, d.CanTouch, d.Massless = false, false, false, true
		elseif d:IsA("BaseScript") or d:IsA("ProximityPrompt") or d:IsA("Sound") or d:IsA("AnimationController") or d:IsA("Humanoid") then
			d:Destroy()
		end
	end
end

------------------------------------------------------------------ pozy
local function naCF(v: any): CFrame
	if typeof(v) == "CFrame" then
		return v
	end
	return CFrame.new(0, v[4] or 0, 0) * CFrame.Angles(math.rad(v[1] or 0), math.rad(v[2] or 0), math.rad(v[3] or 0))
end

A.naCF = naCF

local klipy: { [string]: any } = {}
local function klip(nazwa: string): any
	local k = klipy[nazwa]
	if k == nil then
		k = false
		local mod = znajdz(RS, "Shared", "KlipyKota", nazwa)
		local ok, d = pcall(require, mod)
		if ok and type(d) == "table" and type(d.klatki) == "table" then
			local klatki = table.create(#d.klatki)
			for f, w in d.klatki do
				local poza, i = {}, 1
				for j, tryb in d.tryb do
					if tryb ~= 0 then
						local p = Vector3.zero
						if tryb == 2 then
							p = Vector3.new(w[i], w[i + 1], w[i + 2])
							i += 3
						end
						local r = Vector3.new(w[i], w[i + 1], w[i + 2])
						i += 3
						local kat = r.Magnitude
						poza[d.kosci[j]] = CFrame.new(p) * (if kat > 1e-6 then CFrame.fromAxisAngle(r / kat, kat) else CFrame.identity)
					end
				end
				klatki[f] = poza
			end
			k = { dl = d.dl, petla = d.petla == true, klatki = klatki }
		end
		klipy[nazwa] = k
	end
	return k or nil
end

-- klatka klipu kota w chwili t (pętla zawija czas, zwykły klip zatrzymuje się na końcu)
function A.klatka(nazwa: string, t: number, petla: boolean?): { [string]: CFrame }
	local k = klip(nazwa)
	if not k then
		return {}
	end
	local f = math.max(0, t * FPS)
	if petla == true or (petla == nil and k.petla) then
		f = f % k.dl
	else
		f = math.min(f, k.dl)
	end
	local i = math.floor(f)
	local u = f - i
	local a = k.klatki[i + 1] or k.klatki[#k.klatki]
	local b = k.klatki[i + 2] or a
	if u < 1e-3 then
		return a
	end
	local w = {}
	for n, cf in a do
		w[n] = cf:Lerp(b[n] or CFrame.identity, u)
	end
	for n, cf in b do
		if not a[n] then
			w[n] = CFrame.identity:Lerp(cf, u)
		end
	end
	return w
end

-- przejście z pozy a do b tylko na kościach, które b wymienia (reszta zostaje z a)
function A.miesz(a: any, b: any, w: number): any
	if w <= 0 then
		return a
	end
	local r = table.clone(a)
	for n, v in b do
		local cel = naCF(v)
		r[n] = if w >= 1 then cel else (if a[n] then naCF(a[n]) else CFrame.identity):Lerp(cel, w)
	end
	return r
end

-- warstwa: obrót b dokładany po obrocie a (oddech, drżenie, machnięcie ogonem), z wagą
function A.dodaj(a: any, b: any, w: number?): any
	local r = table.clone(a)
	for n, v in b do
		local cf = naCF(v)
		if w and w < 1 then
			cf = CFrame.identity:Lerp(cf, w)
		end
		r[n] = if a[n] then naCF(a[n]) * cf else cf
	end
	return r
end

------------------------------------------------------------------ aktor
local function wysHRP(wzor: Instance?): number
	local folder = RS:FindFirstChild("KotyRasSwiat")
	return (wzor and wzor:GetAttribute("WysHRP") or 0.75) * (folder and folder:GetAttribute("Skala") or 1)
end

-- kopia kota bez skryptów i fizyki; zakotwiczony jest tylko korzeń, resztę niosą stawy
function A.nowy(rodzic: Instance, wzor: Model, skala: number, nazwa: string, ubierz: ((Model) -> ())?): any
	local zb = wzor:FindFirstChild("AnimSaves")
	local arch = wzor.Archivable
	wzor.Archivable = true
	local m = wzor:Clone()
	wzor.Archivable = arch
	if zb then
		local z = m:FindFirstChild("AnimSaves")
		if z then
			z:Destroy()
		end
	end
	m.Name = nazwa
	bezFizyki(m)
	local hrp = m:FindFirstChild("HumanoidRootPart") :: BasePart
	local stawy: { [string]: Motor6D } = {}
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = d == hrp
			d.LocalTransparencyModifier = 0
		elseif d:IsA("Motor6D") and d.Part1 then
			stawy[d.Part1.Name] = d
		end
	end
	m.Parent = rodzic
	if ubierz then
		ubierz(m)
	end
	if math.abs(skala - 1) > 1e-3 then
		m:ScaleTo(m:GetScale() * skala)
	end
	local a = { model = m, hrp = hrp, stawy = stawy, skala = skala, wys = wysHRP(wzor) * skala, pisane = {} }
	-- cf = punkt na ziemi pod kotem, przód −Z
	function a.ustaw(cf: CFrame)
		a.cf = cf
		hrp.CFrame = cf * CFrame.new(0, a.wys, 0)
	end
	function a.poza(p: any)
		for n, staw in stawy do
			local v = p[n]
			if v then
				staw.Transform = naCF(v)
				a.pisane[n] = true
			elseif a.pisane[n] then
				staw.Transform = CFrame.identity
				a.pisane[n] = nil
			end
		end
	end
	function a.pokaz(widac: boolean)
		m.Parent = if widac then rodzic else nil
	end
	-- miejsce kości w świecie policzone ze stawów (Transform dociera do brył dopiero w następnym kroku silnika)
	function a.kosc(n: string): CFrame
		local lancuch = {}
		local x = n
		while stawy[x] and #lancuch < 12 do
			table.insert(lancuch, 1, stawy[x])
			x = (stawy[x].Part0 :: BasePart).Name
		end
		local cf = hrp.CFrame
		for _, j in lancuch do
			cf = cf * j.C0 * j.Transform * j.C1:Inverse()
		end
		return cf
	end
	return a
end

-- ustaw prawą łapę tak, żeby ostrze miecza pokazywało kierunek d (układ postaci: −Z przód, +X jej prawa strona)
function A.ostrze(p: any, d: Vector3, gora: Vector3?)
	local r = CFrame.identity
	for _, n in { "LowerTorso", "UpperTorso", "RightUpperArm", "RightLowerArm" } do
		if p[n] then
			r *= naCF(p[n]).Rotation
		end
	end
	p.RightHand = r:Inverse() * CFrame.lookAt(Vector3.zero, d, gora or Vector3.zAxis)
	return p
end

function A.wzorRasy(rasa: string?): Model?
	return znajdz(RS, "KotyRasSwiat", "Race_" .. tostring(rasa or "")) or znajdz(RS, "KotyRasSwiat", "Race_Human")
end

-- czarny kontur jak w komiksie
function A.kontur(a: any, przezr: number): Highlight
	local h = Instance.new("Highlight")
	h.Name = "KonturTuszem"
	h.FillTransparency = 1
	h.OutlineColor = Color3.new(0, 0, 0)
	h.OutlineTransparency = przezr
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Adornee = a.model
	h.Parent = a.model
	return h
end

------------------------------------------------------------------ twarze: rysunki na cienkiej, niewidocznej płytce przed głową
-- zwraca { plotno, obraz(nazwa, x, y, szer, wys) → ImageLabel }; x, y, szer, wys w ułamkach płytki (0–1, środek obrazu)
function A.twarz(a: any, rozmiar: Vector2, przes: Vector3, swieci: boolean?): any
	local glowa = a.model:FindFirstChild("Head") :: BasePart
	local sk = a.skala
	local p = A.czesc(a.model, "TwarzFilmu", Vector3.new(rozmiar.X * sk, rozmiar.Y * sk, 0.05 * sk), TUSZ)
	p.Transparency = 1
	A.przyklej(p, glowa, CFrame.new(przes * sk))
	local g = Instance.new("SurfaceGui")
	g.Name = "Rysunek"
	g.Face = Enum.NormalId.Front
	g.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	g.CanvasSize = Vector2.new(800, 800 * rozmiar.Y / rozmiar.X)
	g.LightInfluence = if swieci then 0 else 0.35
	g.Brightness = if swieci then 1.35 else 1
	g.Adornee = p
	g.Parent = p
	local t = { gui = g, czesc = p, el = {} }
	function t.obraz(nazwa: string, pole: string, x: number, y: number, szer: number, wys: number, z: number?): ImageLabel
		local w = A.POLA[pole]
		local i = Instance.new("ImageLabel")
		i.Name = nazwa
		i.BackgroundTransparency = 1
		i.AnchorPoint = Vector2.new(0.5, 0.5)
		i.Position, i.Size = UDim2.fromScale(x, y), UDim2.fromScale(szer, wys)
		i.Image = A.TWARZE
		i.ImageRectOffset, i.ImageRectSize = Vector2.new(w[1], w[2]), Vector2.new(w[3], w[4])
		i.ZIndex = z or 1
		i.Parent = g
		t.el[nazwa] = i
		return i
	end
	function t.pole(nazwa: string, pole: string)
		local i, w = t.el[nazwa], A.POLA[pole]
		i.ImageRectOffset, i.ImageRectSize = Vector2.new(w[1], w[2]), Vector2.new(w[3], w[4])
	end
	return t
end

local function przemaluj(m: Instance, f: (BasePart) -> (Color3?, Enum.Material?))
	for _, d in m:GetDescendants() do
		if d:IsA("Decal") or d:IsA("SurfaceAppearance") then
			d:Destroy()
		elseif d:IsA("BasePart") and d.Transparency < 1 then
			local kolor, mat = f(d)
			if kolor then
				if d:IsA("MeshPart") then
					(d :: any).TextureID = ""
				end
				d.Color = kolor
				d.Material = mat or Enum.Material.SmoothPlastic
			end
		end
	end
end

local function usun(m: Instance, nazwy: { string })
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") and table.find(nazwy, d.Name) then
			d:Destroy()
		end
	end
end

------------------------------------------------------------------ bohater: kot rasy gracza w smoczej zbroi z komiksu, z mieczem gromu
A.ZBROJA = { "unique_smok_helm", "unique_smok_klata", "unique_smok_rekawice", "unique_smok_pas", "unique_smok_buty" }
A.BRON = "unique_smok"

function A.stroje(): any
	local mod = znajdz(RS, "Shared", "StrojeKotaSiatki")
	local ok, S = pcall(require, mod)
	return if ok then S else nil
end

-- miecz przyspawany do prawej łapy; obr = ustawienie ostrza względem dłoni
function A.miecz(a: any, obr: CFrame): BasePart?
	local uchwyt = znajdz(RS, "BronieKlas", A.BRON, "Handle")
	local lapa = a.model:FindFirstChild("RightHand")
	local zaczep = uchwyt and uchwyt:FindFirstChild("RightGripAttachment")
	if not (uchwyt and lapa and zaczep) then
		return nil
	end
	local h = uchwyt:Clone()
	h.Name = "MieczFilmu"
	for _, x in h:GetDescendants() do
		if x:IsA("JointInstance") or x:IsA("WeldConstraint") or x:IsA("LuaSourceContainer") then
			x:Destroy()
		end
	end
	for _, x in h:GetDescendants() do
		if x:IsA("BasePart") then -- świecące części ostrza: Weld z miejscem zapisanym wprost (WeldConstraint gubił je poza światem)
			x.CanCollide, x.CanQuery, x.CanTouch = false, false, false
			A.przyklej(x, h, h.CFrame:ToObjectSpace(x.CFrame))
		end
	end
	h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.Massless = false, false, false, false, true
	local c0 = obr * zaczep.CFrame:Inverse()
	h.CFrame = lapa.CFrame * c0
	local w = Instance.new("Weld")
	w.Name = "ChwytFilmu"
	w.Part0, w.Part1, w.C0 = lapa, h, c0
	w.Parent = h
	h.Parent = a.model
	return h
end

function A.bohater(rodzic: Instance, rasa: string?): any
	local wzor = A.wzorRasy(rasa)
	if not wzor then
		error("brak modelu kota")
	end
	local S = A.stroje()
	local a = A.nowy(rodzic, wzor, 1, "BohaterFilmu", function(m)
		if S then
			for _, id in A.ZBROJA do
				if S.ma(id) then
					S.zaloz(m, id, 1)
				end
			end
			-- łuk elektryczny między rogami hełmu z kamery zza pleców wygląda jak przypadkowa kreska
			local helm = m:FindFirstChild("unique_smok_helm", true)
			local zaczep = helm and helm:FindFirstChild("Efekt_Luk0", true)
			if zaczep then
				zaczep:Destroy()
			end
		end
	end)
	a.miecz = A.miecz(a, CFrame.Angles(math.rad(-90), 0, 0))
	return a
end

-- ten sam kot bez niczego: po upadku
function A.zwykly(rodzic: Instance, rasa: string?): any
	local wzor = A.wzorRasy(rasa)
	if not wzor then
		error("brak modelu kota")
	end
	return A.nowy(rodzic, wzor, 1, "KotFilmu")
end

-- duże rysowane oczy na wierzchu twarzy rasy (szok, zawrót głowy); skala 0 = schowane
function A.oczyNaWierzch(a: any, pole: string): any
	local t = A.twarz(a, Vector2.new(1.66, 1.3), Vector3.new(0, 0.05, -0.92))
	t.obraz("L", pole, 0.27, 0.42, 0.44, 0.56, 2)
	t.obraz("P", pole, 0.73, 0.42, 0.44, 0.56, 2)
	t.obraz("Pysk", "kotkaKrzyk", 0.5, 0.83, 0.2, 0.3, 2)
	function t.skala(u: number)
		for _, n in { "L", "P" } do
			t.el[n].Size = UDim2.fromScale(0.44 * u, 0.56 * u)
			t.el[n].Visible = u > 0.02
		end
		t.el.Pysk.Size = UDim2.fromScale(0.2 * u, 0.28 * u)
		t.el.Pysk.Visible = u > 0.02
	end
	-- groźne brwi na zwykłych oczach rasy: spadają z góry (0–1); sk = wielkość (bez hełmu mniejsze, bo nie ma ich co obciąć)
	t.obraz("BrewL", "czarBrewL", 0.26, 0.2, 0.44, 0.24, 3)
	t.obraz("BrewP", "czarBrewP", 0.74, 0.2, 0.44, 0.24, 3)
	function t.brwi(u: number, sk: number?)
		local w = sk or 1
		for n, zn in { BrewL = 1, BrewP = -1 } do
			local i = t.el[n]
			i.Visible = u > 0.02
			i.Size = UDim2.fromScale(0.44 * w, 0.24 * w)
			i.Position = UDim2.fromScale(0.5 - zn * (0.24 - 0.08 * (1 - w)), 0.02 + (0.19 + 0.14 * (1 - w)) * u)
			i.Rotation = zn * 9 * u
			i.ImageTransparency = 1 - math.min(1, u * 2)
		end
	end
	t.skala(0)
	t.brwi(0)
	return t
end

-- części zbroi jako osobne rekwizyty: lista { nazwa, czesci = {{p, rel}}, r (promień), ustaw(cf) }; wzięte z ubranego kota
function A.kawalki(rodzic: Instance, a: any): { any }
	local wynik = {}
	local stroj = a.model:FindFirstChild("StrojKota")
	local function dodaj(nazwa: string, lista: { BasePart })
		local min, max = Vector3.one * math.huge, Vector3.one * -math.huge
		for _, p in lista do
			local h = p.Size / 2
			min = min:Min(p.Position - h)
			max = max:Max(p.Position + h)
		end
		local srodek = CFrame.new((min + max) / 2) * a.hrp.CFrame.Rotation
		local m = Instance.new("Model")
		m.Name = "Kawalek_" .. nazwa
		local k = { nazwa = nazwa, model = m, czesci = {}, r = (max - min).Y / 2, srodek = srodek }
		for _, p in lista do
			local c = p:Clone()
			for _, x in c:GetDescendants() do
				if not x:IsA("SurfaceAppearance") then
					x:Destroy()
				end
			end
			for _, tag in c:GetTags() do
				c:RemoveTag(tag)
			end
			c.Anchored, c.CastShadow = true, true
			c.Parent = m
			table.insert(k.czesci, { c, srodek:ToObjectSpace(p.CFrame) })
		end
		function k.ustaw(cf: CFrame)
			for _, w in k.czesci do
				w[1].CFrame = cf * w[2]
			end
		end
		m.Parent = rodzic
		table.insert(wynik, k)
	end
	if stroj then
		for _, przedmiot in stroj:GetChildren() do
			local lewe, prawe, srodkowe = {}, {}, {}
			for _, p in przedmiot:GetDescendants() do
				if p:IsA("BasePart") and p.Transparency < 1 then
					local x = a.hrp.CFrame:PointToObjectSpace(p.Position).X
					local para = przedmiot.Name:find("rekawice") or przedmiot.Name:find("buty")
					table.insert(if para and x < -0.1 then lewe elseif para and x > 0.1 then prawe else srodkowe, p)
				end
			end
			for n, l in { L = lewe, P = prawe, [""] = srodkowe } do
				if #l > 0 then
					dodaj(przedmiot.Name:gsub("unique_smok_", "") .. n, l)
				end
			end
		end
	end
	if a.miecz then
		local l = { a.miecz }
		for _, p in a.miecz:GetDescendants() do
			if p:IsA("BasePart") and p.Transparency < 1 then
				table.insert(l, p)
			end
		end
		dodaj("miecz", l)
	end
	return wynik
end

------------------------------------------------------------------ czarnoksiężnik: czarny kot w fioletowej szacie, zielone oczy, kostur z kryształem
local CZERN = Color3.fromRGB(44, 42, 54)
local CZERN2 = Color3.fromRGB(34, 32, 42)
local ZIELEN = Color3.fromRGB(96, 255, 84)

local function krysztal(rodzic: Instance, sk: number, kolor: Color3, mat: Enum.Material): { any }
	-- ośmiościan wydłużony: cztery kliny w górę i cztery w dół (każdy z dwóch skosów)
	local w = {}
	local r, g, d = 0.27 * sk, 0.72 * sk, 0.46 * sk
	for i = 0, 3 do
		for _, gora in { true, false } do
			local c = Instance.new("CornerWedgePart")
			c.Name = "Krysztal"
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
			local h = if gora then g else d
			c.Size = Vector3.new(r, h, r)
			c.Color = if (i + (if gora then 0 else 1)) % 2 == 0 then kolor else kolor:Lerp(Color3.new(1, 1, 1), 0.45)
			c.Material = mat
			c.Parent = rodzic
			-- CornerWedge: najwyższy narożnik nad (−x, +z)… obracamy tak, żeby szczyt był na osi
			local cf = CFrame.Angles(0, i * math.pi / 2, 0) * CFrame.new(r / 2, h / 2, r / 2) * CFrame.Angles(0, math.pi, 0)
			if not gora then
				cf = CFrame.Angles(math.pi, 0, 0) * cf
			end
			table.insert(w, { c, cf })
		end
	end
	return w
end

-- kostur: kręta gałąź (krótkie walce), trzy szpony i kryształ; kostur.ustaw(cf) — cf w miejscu chwytu, oś Y w górę
function A.kostur(rodzic: Instance, sk: number): any
	local m = Instance.new("Model")
	m.Name = "KosturCzarnoksieznika"
	local k = { model = m, czesci = {} }
	local KORA, KORA2 = Color3.fromRGB(92, 66, 52), Color3.fromRGB(70, 48, 42)
	local function odcinek(a: Vector3, b: Vector3, gr: number, kolor: Color3)
		local d = b - a
		local p = A.czesc(m, "Galaz", Vector3.new(d.Magnitude + gr * 0.5, gr, gr), kolor, Enum.Material.Wood, Enum.PartType.Cylinder)
		table.insert(k.czesci, { p, CFrame.lookAt(a + d / 2, b) * CFrame.Angles(0, math.pi / 2, 0) })
	end
	local pkt = {}
	for i = 0, 13 do
		local u = i / 13
		table.insert(pkt, Vector3.new(math.sin(u * 9) * 0.10 + math.sin(u * 3.1) * 0.06, -2.3 + u * 4.1, math.cos(u * 7) * 0.08) * sk)
	end
	for i = 1, #pkt - 1 do
		odcinek(pkt[i], pkt[i + 1], (0.17 + 0.10 * (i / #pkt)) * sk, if i % 3 == 0 then KORA2 else KORA)
	end
	local top = pkt[#pkt]
	for i = 0, 2 do
		local kat = i * math.pi * 2 / 3 + 0.5
		local r = Vector3.new(math.cos(kat), 0, math.sin(kat)) * sk
		local a1, a2, a3 = top + r * 0.10, top + r * 0.36 + Vector3.yAxis * 0.28 * sk, top + r * 0.30 + Vector3.yAxis * 0.72 * sk
		odcinek(a1, a2, 0.17 * sk, KORA)
		odcinek(a2, a3, 0.12 * sk, KORA2)
		odcinek(a3, top + r * 0.12 + Vector3.yAxis * 1.0 * sk, 0.07 * sk, KORA)
	end
	k.czubek = CFrame.new(top + Vector3.yAxis * 0.62 * sk)
	for _, w in krysztal(m, 1.05 * sk, ZIELEN, Enum.Material.Neon) do
		table.insert(k.czesci, { w[1], k.czubek * w[2] })
	end
	local s = A.czesc(m, "SwiatloKostura", Vector3.one * 0.2, ZIELEN)
	s.Transparency = 1
	table.insert(k.czesci, { s, k.czubek })
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness = ZIELEN, 9 * sk, 1.6
	l.Parent = s
	k.swiatlo, k.zrodlo = l, s
	m.Parent = rodzic
	function k.ustaw(cf: CFrame)
		k.cf = cf
		for _, w in k.czesci do
			w[1].CFrame = cf * w[2]
		end
	end
	return k
end

function A.czarodziej(rodzic: Instance, skala: number): any
	local wzor = A.wzorRasy("Human")
	if not wzor then
		error("brak modelu kota")
	end
	local S = A.stroje()
	local a = A.nowy(rodzic, wzor, skala, "Czarnoksieznik", function(m)
		usun(m, { "Twarz", "Pregi", "Pregi reki L", "Pregi reki P", "Ucho kepka L", "Ucho kepka P" })
		przemaluj(m, function(d)
			if d.Name:find("srodek [LP]$") then
				return Color3.fromRGB(150, 92, 104)
			elseif d.Name == "Wasy" then
				return Color3.fromRGB(104, 100, 120)
			elseif d.Name == "Koszulka" or d.Name == "Spodenki" or d.Name == "Rekaw" or d.Name == "Nogawka" then
				return Color3.fromRGB(58, 34, 92)
			end
			return if d.Name:find("Lap") then CZERN2 else CZERN
		end)
		if S then
			for _, id in { "unique_arcykot_klata", "unique_arcykot_pas" } do
				if S.ma(id) then
					S.zaloz(m, id, 1)
				end
			end
		end
	end)
	-- pazury
	for _, lapa in { "LeftHand", "RightHand", "LeftFoot", "RightFoot" } do
		local h = a.model:FindFirstChild(lapa) :: BasePart
		for i = -1, 1 do
			local stopa = lapa:find("Foot") ~= nil
			local p = klin(a.model, "Pazur", Vector3.new(0.07, 0.10, 0.17) * skala, Color3.fromRGB(222, 214, 200))
			A.przyklej(p, h, CFrame.new(Vector3.new(i * 0.12, if stopa then -0.02 else -0.14, if stopa then -0.40 else -0.17) * skala) * CFrame.Angles(if stopa then 0 else math.rad(-70), math.pi, 0))
		end
	end
	local t = A.twarz(a, Vector2.new(1.66, 1.42), Vector3.new(0, 0.09, -0.84), true)
	t.obraz("OkoL", "czarOkoL", 0.27, 0.40, 0.37, 0.42, 1)
	t.obraz("OkoP", "czarOkoP", 0.73, 0.40, 0.37, 0.42, 1)
	t.obraz("BrewL", "czarBrewL", 0.25, 0.215, 0.44, 0.24, 3)
	t.obraz("BrewP", "czarBrewP", 0.75, 0.215, 0.44, 0.24, 3)
	t.obraz("Nos", "czarNos", 0.5, 0.555, 0.15, 0.17, 2)
	t.obraz("Usta", "usmiech", 0.5, 0.76, 0.66, 0.36, 2)
	a.twarz = t
	-- mina: zlosc 0–1 (brwi w dół), smiech 0–1 (otwarte usta), mrug 0–1 (oczy przymknięte)
	function a.mina(zlosc: number, smiech: number, mrug: number?)
		local e = t.el
		local dy = zlosc * 0.045
		e.BrewL.Position, e.BrewP.Position = UDim2.fromScale(0.25, 0.20 + dy), UDim2.fromScale(0.75, 0.20 + dy)
		e.BrewL.Rotation, e.BrewP.Rotation = zlosc * 7, -zlosc * 7
		local w = 0.42 * (1 - 0.9 * (mrug or 0))
		e.OkoL.Size, e.OkoP.Size = UDim2.fromScale(0.37, w), UDim2.fromScale(0.37, w)
		t.pole("Usta", if smiech > 0.35 then "smiech" else "usmiech")
		local u = if smiech > 0.35 then smiech else 1
		e.Usta.Size = UDim2.fromScale(0.60 + 0.08 * u, if smiech > 0.35 then 0.30 + 0.14 * u else 0.36)
	end
	a.mina(0.3, 0, 0)
	return a
end

------------------------------------------------------------------ kotka króla: biała, z koroną i różową kokardą
local BIEL = Color3.fromRGB(246, 242, 252)
function A.kotka(rodzic: Instance, skala: number): any
	local wzor = A.wzorRasy("Human")
	if not wzor then
		error("brak modelu kota")
	end
	local a = A.nowy(rodzic, wzor, 1, "KotkaKrola", function(m)
		usun(m, { "Twarz", "Pregi", "Pregi reki L", "Pregi reki P", "Wasy" })
		przemaluj(m, function(d)
			if d.Name:find("srodek [LP]$") then
				return Color3.fromRGB(255, 168, 196)
			end
			return if d.Name:find("Koszulka") or d.Name:find("Spodenki") then Color3.fromRGB(236, 230, 246) else BIEL
		end)
	end)
	local glowa = a.model:FindFirstChild("Head") :: BasePart
	local tulow = a.model:FindFirstChild("UpperTorso") :: BasePart
	-- kokarda pod brodą
	local ROZ, ROZ2 = Color3.fromRGB(255, 120, 184), Color3.fromRGB(226, 70, 146)
	for _, zn in { -1, 1 } do
		local w = klin(a.model, "Kokarda", Vector3.new(0.20, 0.50, 0.46), ROZ)
		A.przyklej(w, tulow, CFrame.new(zn * 0.30, 0.26, -0.68) * CFrame.Angles(0, zn * math.pi / 2, 0) * CFrame.Angles(math.rad(-90), 0, 0))
		local o = A.czesc(a.model, "KokardaWstazka", Vector3.new(0.15, 0.42, 0.08), ROZ2)
		A.przyklej(o, tulow, CFrame.new(zn * 0.15, -0.06, -0.66) * CFrame.Angles(0, 0, math.rad(zn * 20)))
	end
	A.przyklej(A.czesc(a.model, "KokardaWezel", Vector3.one * 0.26, ROZ2, nil, Enum.PartType.Ball), tulow, CFrame.new(0, 0.26, -0.72))
	-- korona: obręcz, pięć zębów i kamień
	local obr = A.czesc(a.model, "Korona", Vector3.new(0.16, 0.86, 0.86), ZLOTO, Enum.Material.Metal, Enum.PartType.Cylinder)
	A.przyklej(obr, glowa, CFrame.new(0, 0.88, -0.28) * CFrame.Angles(0, 0, math.pi / 2))
	for i = 0, 6 do
		local kat = math.rad(-90 + (i - 3) * 30)
		local wys = if i == 3 then 0.44 elseif i % 2 == 1 then 0.30 else 0.22
		for _, zn in { -1, 1 } do
			local z = klin(a.model, "KoronaZab", Vector3.new(0.09, wys, 0.11), ZLOTO, Enum.Material.Metal)
			A.przyklej(z, glowa, CFrame.new(math.cos(kat) * 0.38, 0.95 + wys / 2, -0.28 + math.sin(kat) * 0.38) * CFrame.Angles(0, -kat + math.pi / 2, 0)
				* CFrame.new(zn * 0.055, 0, 0) * CFrame.Angles(0, zn * math.pi / 2, 0))
		end
	end
	local kam = A.czesc(a.model, "KoronaKamien", Vector3.new(0.17, 0.17, 0.10), Color3.fromRGB(216, 84, 255), Enum.Material.Neon)
	A.przyklej(kam, glowa, CFrame.new(0, 1.04, -0.70) * CFrame.Angles(0, 0, math.pi / 4))
	local t = A.twarz(a, Vector2.new(1.66, 1.42), Vector3.new(0, 0.09, -0.83), true)
	t.gui.Brightness = 1
	t.obraz("RumL", "rumieniec", 0.17, 0.70, 0.24, 0.24, 1)
	t.obraz("RumP", "rumieniec", 0.83, 0.70, 0.24, 0.24, 1)
	t.obraz("OkoL", "kotkaOkoL", 0.265, 0.45, 0.40, 0.50, 2)
	t.obraz("OkoP", "kotkaOkoP", 0.735, 0.45, 0.40, 0.50, 2)
	t.obraz("BrewL", "kotkaBrew", 0.25, 0.15, 0.27, 0.15, 3)
	t.obraz("BrewP", "kotkaBrew", 0.75, 0.15, 0.27, 0.15, 3).Rotation = 52
	t.obraz("Pysk", "kotkaPysk", 0.5, 0.76, 0.28, 0.34, 2)
	t.obraz("Lza", "lza", 0.16, 0.66, 0.11, 0.24, 4)
	a.twarz = t
	if math.abs(skala - 1) > 1e-3 then
		a.model:ScaleTo(a.model:GetScale() * skala)
		a.skala = skala
		a.wys = wysHRP(wzor) * skala
	end
	-- mina: krzyk 0–1 (otwarty pyszczek), lza 0–1 (łza spływa po policzku), mrug 0–1
	function a.mina(krzyk: number, lza: number, mrug: number?)
		local e = t.el
		t.pole("Pysk", if krzyk > 0.3 then "kotkaKrzyk" else "kotkaPysk")
		e.Pysk.Size = UDim2.fromScale(0.28, 0.34) + UDim2.fromScale(0.08 * krzyk, 0.10 * krzyk)
		local w = 0.50 * (1 - 0.92 * (mrug or 0))
		e.OkoL.Size, e.OkoP.Size = UDim2.fromScale(0.40, w), UDim2.fromScale(0.40, w)
		e.Lza.Visible = lza > 0.01 and lza < 0.99
		e.Lza.Position = UDim2.fromScale(0.16 - 0.02 * lza, 0.62 + 0.34 * lza)
		e.Lza.ImageTransparency = math.clamp((lza - 0.75) * 4, 0, 1)
	end
	a.mina(0, 0, 0)
	return a
end

-- kotka siedzi: tylne łapy przed siebie, przednie na udach; oddech i ogon z czasu
function A.pozaSiedzi(t: number): any
	local o = math.sin(t * 2.4)
	return {
		LowerTorso = { 0, 0, 0 }, UpperTorso = { 2 + o * 1.2, 0, 0 }, Head = { -4 + o * 1.5, 0, 0 },
		LeftUpperLeg = { 84, 14, 0 }, RightUpperLeg = { 84, -14, 0 }, LeftLowerLeg = { -4, 0, 0 }, RightLowerLeg = { -4, 0, 0 },
		LeftFoot = { 16, 0, 0 }, RightFoot = { 16, 0, 0 },
		LeftUpperArm = { 34 + o, 0, 10 }, RightUpperArm = { 34 + o, 0, -10 }, LeftLowerArm = { 26, 0, 0 }, RightLowerArm = { 26, 0, 0 },
		LeftEar = { 0, 0, 12 + o * 2 }, RightEar = { 0, 0, -12 - o * 2 }, Tail = { 0, math.sin(t * 1.7) * 18, 0 }, TailTip = { 0, 0, math.sin(t * 1.7 - 0.8) * 16 },
	}
end

return A
