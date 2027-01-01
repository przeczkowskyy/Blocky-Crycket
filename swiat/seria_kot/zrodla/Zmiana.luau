--!strict
-- Zmiana: awatar gracza → kot (seria „Day N of turning you into a cat”).
-- Szablony awatarów: ReplicatedStorage.FilmAktorzy.Awatar_<id> (awatary.luau, tryb Edit). Tu: klon na scenie,
-- kot przemalowany w kolory awatara, jego włosy albo czapka na głowie kota, buzia („o”, język) i obłok zamiany.
local RS = game:GetService("ReplicatedStorage")
local F = RS:WaitForChild("FilmZapowiedz")
local A = require(F:WaitForChild("Aktorzy")) :: any
local UF = require(F:WaitForChild("Ujecia")) :: any
local H = UF.pomoc

local Z = {}

local sin, cos, rad, clamp = math.sin, math.cos, math.rad, math.clamp
local V, CF = Vector3.new, CFrame.new

-- aktor schowany czeka głęboko pod mapą (wykrywacze pomijają wszystko poniżej −400)
Z.SCHOWEK = CF(0, -450, 0)

-- kolory rudego kota z gry (te same bryły, inny kolor)
local KOLORY_KOTA = { futro = "F28A2E", pregi = "D9601C", mordka = "FFD9A6", koszulka = "EFE3C2", spodenki = "2F6FD6",
	ucho = "E88A78", poduszki = "F29AAA", nos = "F5879F", rumieniec = "F08F8F" }

-- postacie filmu 1: kolory kota po zamianie; `dodatek` = skala {x, y, z} i przesunięcie {x, y, z} włosów albo czapki
-- z głowy awatara (1,2 studa) na głowę kota (1,7 × 1,5 × 1,5)
Z.POSTACIE = {
	boczek = { kolory = { futro = "B9482C", pregi = "F6CFA6", mordka = "FBE0C0", koszulka = "24407A", spodenki = "2C4A36",
		ucho = "EFA58F" }, dodatek = { 1.46, 1.3, 1.34, 0, 0.05, 0.02 } },
	noob = { kolory = { futro = "F5CD30", pregi = "DDAE22", mordka = "FFF0B0", koszulka = "0D69AC", spodenki = "8DB03E",
		ucho = "F2A65A" } },
	gosc = { kolory = { futro = "9A9CA6", pregi = "6E707C", mordka = "E4E5EA", koszulka = "26272E", spodenki = "3A4A66",
		ucho = "E3A3A3" }, dodatek = { 1.46, 1.3, 1.34, 0, 0.05, 0.02 } },
	-- film 2: „999 ping” (kolczasty blond), „robux beggar” (brązowe włosy, zielona bluza), „emote spammer” (długie rude)
	lag = { kolory = { futro = "F0C255", pregi = "D59E32", mordka = "FFF1CF", koszulka = "4C6C9E", spodenki = "33363F",
		ucho = "F0A48C" }, dodatek = { 1.46, 1.3, 1.34, 0, 0.05, 0.02 } },
	zebrak = { kolory = { futro = "8A5B3E", pregi = "68432C", mordka = "EBD3B4", koszulka = "2F9A56", spodenki = "5E80AC",
		ucho = "D49A86" }, dodatek = { 1.46, 1.3, 1.34, 0, 0.05, 0.02 } },
	tancerka = { kolory = { futro = "D8562E", pregi = "B23F20", mordka = "FFE4CE", koszulka = "F2A6C4", spodenki = "5A7CB4",
		ucho = "F2A08E" }, dodatek = { 1.46, 1.3, 1.34, 0, 0.05, 0.02 } },
	-- widzowie, którzy sami podali nick (wdroz.py --nick <nick>=widz1): szara skóra, czerwona czapka, niebieski sweter z pizzą
	widz1 = { kolory = { futro = "A6A5AB", pregi = "767581", mordka = "EFEEF2", koszulka = "3F6283", spodenki = "2B2B31",
		ucho = "E3A3A3" }, dodatek = { 1.46, 1.3, 1.34, 0, 0.05, 0.02 } },
	-- trzy koty z sąsiedztwa (wąchają i gonią)
	szary = { kolory = { futro = "8C93A3", pregi = "666D7E", mordka = "DDE1EA", koszulka = "D7534B", spodenki = "3B3F52",
		ucho = "D99A9A" } },
	kremowy = { kolory = { futro = "F3DFC0", pregi = "DDBB8E", mordka = "FFF8EA", koszulka = "5BA36B", spodenki = "6B4B36",
		ucho = "F0A8A8" } },
	czarny = { kolory = { futro = "3A3644", pregi = "56506A", mordka = "8E889E", koszulka = "E8B23A", spodenki = "2C3E63",
		ucho = "A9788A" } },
} :: any

function Z.przemaluj(k: any, kolory: { [string]: string }): number
	local mapa: { [string]: Color3 } = {}
	for nazwa, stary in KOLORY_KOTA do
		if kolory[nazwa] then
			mapa[string.lower(stary)] = Color3.fromHex(kolory[nazwa])
		end
	end
	local ile = 0
	for _, d in k.model:GetDescendants() do
		if d:IsA("BasePart") then
			local n = mapa[string.lower(d.Color:ToHex())]
			if n then
				d.Color = n
				ile += 1
			end
		end
	end
	return ile
end

-- włosy i czapki awatara na głowę kota: to samo miejsce względem głowy, większa skala, spaw do kości głowy
-- `opis` (film z wieloma osobami): `pomin` = wzorce nazw rzeczy, których kot nie nosi; `zmiany` = {wzorzec = {skala x, y, z,
-- przesunięcie x, y, z}} dla pojedynczej rzeczy; `tulow` = to samo dla rzeczy na plecach (bez tego kot nosi tylko to, co na głowie)
function Z.zalozDodatki(k: any, awatar: Model, d: { number }, opis: any?): number
	local function wzorzec(lista: any, nazwa: string): any
		for w, v in lista or {} do
			-- „=nazwa” to cała nazwa, bez „=” wystarcza kawałek
			local wz = if type(v) == "string" then v else w
			if (string.sub(wz, 1, 1) == "=" and string.sub(wz, 2) == nazwa) or string.find(nazwa, wz, 1, true) then
				return v
			end
		end
		return nil
	end
	local glA = awatar:FindFirstChild("Head") :: BasePart
	local kosc = k:czesc("Head") :: BasePart
	local ile = 0
	for _, akc in awatar:GetChildren() do
		local u = akc:IsA("Accessory") and akc:FindFirstChild("Handle") :: BasePart?
		local d, glA, kosc, wys = d, glA, kosc, 0.1
		if u and opis then
			local s = u:FindFirstChild("AccessoryWeld")
			local cialo = if s and s:IsA("Weld") then (if s.Part0 == u then s.Part1 else s.Part0) else nil
			local t = wzorzec(opis.tulow, akc.Name)
			if wzorzec(opis.pomin, akc.Name) then
				u = nil
			elseif t then
				d, wys = t, 0
				glA, kosc = (cialo or awatar:FindFirstChild("UpperTorso")) :: BasePart, k:czesc("UpperTorso") :: BasePart
			elseif cialo and cialo ~= glA then
				u = nil
			else
				d = wzorzec(opis.zmiany, akc.Name) or d
			end
		end
		if u then
			local sk = V(d[1], d[2], d[3])
			-- położenie bierzemy ze spawu: w szablonie (poza światem) same CFrame'y włosów nie nadążają za głową
			local spaw = u:FindFirstChild("AccessoryWeld")
			local wzgl = glA.CFrame:ToObjectSpace(u.CFrame)
			if spaw and spaw:IsA("Weld") then
				wzgl = if spaw.Part0 == u then spaw.C1 * spaw.C0:Inverse() else spaw.C0 * spaw.C1:Inverse()
			end
			local c = u:Clone()
			for _, x in c:GetDescendants() do
				if x:IsA("JointInstance") or x:IsA("WeldConstraint") or x:IsA("LuaSourceContainer") or x:IsA("WrapLayer") then
					x:Destroy()
				end
			end
			-- skala podana w osiach głowy → osie uchwytu
			local function os(v: Vector3): number
				return math.abs(v.X) * sk.X + math.abs(v.Y) * sk.Y + math.abs(v.Z) * sk.Z
			end
			local s = V(os(wzgl.XVector), os(wzgl.YVector), os(wzgl.ZVector))
			local siatka = c:FindFirstChildWhichIsA("SpecialMesh")
			if siatka then
				siatka.Scale *= s
				siatka.Offset *= s
			else
				c.Size = u.Size * s
			end
			c.Name = "Dodatek"
			c:SetAttribute("Rzecz", akc.Name)
			c.Anchored, c.CanCollide, c.CanTouch, c.CanQuery, c.Massless = false, false, false, false, true
			-- środek bryły głowy kota leży 0,1 nad środkiem kości
			local c0 = CF(wzgl.Position * sk + V(d[4], d[5] + wys, d[6])) * wzgl.Rotation
			c.CFrame = kosc.CFrame * c0
			local w = Instance.new("Weld")
			w.Part0, w.Part1, w.C0 = kosc, c, c0
			w.Parent = c
			c.Parent = k.model
			ile += 1
		end
	end
	return ile
end

-- opis postaci: z tabeli wyżej albo (widzowie z komentarzy) z atrybutu „Kot” szablonu, żeby dane osób nie trafiały do repo
function Z.postac(id: string): any
	local p = Z.POSTACIE[id]
	if not p then
		local aw = RS.FilmAktorzy:FindFirstChild("Awatar_" .. id)
		local j = aw and aw:GetAttribute("Kot")
		if type(j) == "string" then
			p = game:GetService("HttpService"):JSONDecode(j)
			p.dodatek = p.dodatek or { 1.46, 1.3, 1.34, 0, 0.05, 0.02 }
			p.opis = { pomin = p.pomin, zmiany = p.zmiany, tulow = p.tulow }
			Z.POSTACIE[id] = p
		end
	end
	return p
end

-- szczegóły koszulki kota (od Day 4: „You got my shirt wrong”), wszystko z opisu osoby:
-- `detale` = {{x, y, szerokość, wysokość, kolor, obrót}} cienkie paski i łatki na piersi (układ widza: x w prawo, y w górę,
-- środek piersi 0, 0; pierś 1,42 × 0,91), `nadruk` = {{tekst, x, y, wysokość liter, kolor, obrót}}, `kaptur` = kolor kaptura
function Z.koszulka(k: any, p: any)
	local tors = k:czesc("UpperTorso") :: BasePart
	local PRZOD = -0.535
	local function czesc(roz: Vector3, c0: CFrame, kolor: string): Part
		local b = H.blok(k.model, "Nadruk", roz, tors.CFrame * c0, kolor, Enum.Material.SmoothPlastic)
		b.Anchored, b.Massless, b.CastShadow = false, true, false
		local w = Instance.new("Weld")
		w.Part0, w.Part1, w.C0 = tors, b, c0
		w.Parent = b
		return b
	end
	if p.kaptur then
		-- kaptur leży na karku, kołnierz obejmuje szyję
		local b = czesc(V(1.3, 0.62, 0.62), CF(0, 0.24, 0.6), p.kaptur)
		local m = Instance.new("SpecialMesh")
		m.MeshType, m.Parent = Enum.MeshType.Sphere, b
		czesc(V(1.5, 0.13, 1.15), CF(0, 0.415, 0), p.kaptur)
	end
	for i, q in p.detale or {} do
		-- każda kolejna łatka ciut bliżej widza: bez migotania nakładających się ścianek
		local g = 0.03 + 0.012 * i
		czesc(V(q[3], q[4], g), CF(-q[1], q[2], PRZOD - g / 2 + 0.01) * CFrame.Angles(0, 0, rad(q[6] or 0)), q[5])
	end
	if p.nadruk then
		local b = czesc(V(1.4, 0.9, 0.02), CF(0, 0, PRZOD - 0.05 - 0.012 * #(p.detale or {})), "FFFFFF")
		b.Transparency = 1
		local s = Instance.new("SurfaceGui")
		s.Face, s.SizingMode, s.PixelsPerStud = Enum.NormalId.Front, Enum.SurfaceGuiSizingMode.PixelsPerStud, 300
		s.LightInfluence, s.Parent = 1, b
		for _, q in p.nadruk do
			local l = Instance.new("TextLabel")
			l.BackgroundTransparency, l.AnchorPoint = 1, Vector2.new(0.5, 0.5)
			l.Position = UDim2.fromScale(0.5 + q[2] / 1.4, 0.5 - q[3] / 0.9)
			l.Size = UDim2.fromOffset(420, q[4] * 300)
			l.Text, l.TextScaled, l.TextColor3, l.Rotation = q[1], true, Color3.fromHex(q[5]), q[6] or 0
			l.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
			local o = Instance.new("UIStroke")
			o.Thickness, o.Color, o.Parent = 7, Color3.fromHex(q[7] or "26201C"), l
			l.Parent = s
		end
	end
end

-- kot postaci `id`: przemalowany, z włosami albo czapką awatara; `gola` = jeszcze bez szczegółów koszulki
function Z.kot(id: string, poz: Vector3, patrz: Vector3, gola: boolean?): any
	local k = H.kot(poz, patrz, "brak")
	local p = Z.postac(id)
	if p and not gola then
		Z.koszulka(k, p)
	end
	if p then
		k.przemalowane = Z.przemaluj(k, p.kolory)
		local aw = RS.FilmAktorzy:FindFirstChild("Awatar_" .. id) :: Model?
		if p.dodatek and aw then
			k.dodatki = Z.zalozDodatki(k, aw, p.dodatek, p.opis)
		end
	end
	return k
end

-- awatar gracza na scenie: poza stawia go zawsze stopami na ziemi
function Z.awatar(id: string, poz: Vector3, patrz: Vector3): any
	local a = A.nowy("Awatar_" .. id)
	a:przelicz()
	a:ustaw(poz, patrz)
	a.grunt = poz.Y
	local poza0 = a.poza
	a.poza = function(self: any, p: any, zostaw: boolean?)
		poza0(self, p, zostaw)
		local dol = math.huge
		for _, n in { "LeftFoot", "RightFoot" } do
			dol = math.min(dol, H.dolBryly(H.fk(self, n), (self:czesc(n) :: BasePart).Size / 2))
		end
		self.korzen.CFrame += V(0, self.grunt + 0.01 - dol, 0)
	end
	return a
end

-- włosy i czapki kota jako lista: można je na chwilę zdjąć, zostawić w powietrzu albo założyć innemu kotu
function Z.wlosy(k: any): any
	local l = {}
	for _, d in k.model:GetChildren() do
		if d.Name == "Dodatek" then
			local w = d:FindFirstChildOfClass("Weld")
			if w then
				table.insert(l, { cz = d, w = w, c0 = w.C0, rzecz = d:GetAttribute("Rzecz") or "" })
			end
		end
	end
	return l
end
-- `cf` = położenie głowy, na której mają siedzieć włosy (nil = na swojej); wołać po ustawieniu pozy kota
function Z.postawWlosy(l: any, k: any, cf: CFrame?, widac: boolean)
	local gl = H.fk(k, "Head") :: CFrame
	for _, q in l do
		q.w.C0 = if cf then gl:ToObjectSpace(cf * q.c0) else q.c0
		q.cz.Transparency = if widac then 0 else 1
	end
end

-- „niewczytany” kot: szary jak awatar, zanim Roblox dociągnie kolory; zwraca funkcję (futro wczytane, ubranie wczytane)
local SZARY = Color3.fromRGB(163, 162, 165)
function Z.wczytywanie(k: any, id: string): (boolean, boolean) -> ()
	local kol = Z.POSTACIE[id].kolory
	local ubr = { [string.lower(kol.koszulka)] = true, [string.lower(kol.spodenki)] = true }
	local lista = {}
	for _, d in k.model:GetDescendants() do
		if d:IsA("BasePart") and d.Name ~= "Dodatek" then
			local n = d.Name
			local oko = string.sub(n, 1, 3) == "Oko" or string.sub(n, 1, 5) == "Blysk" or string.sub(n, 1, 7) == "Zrenica"
				or string.sub(n, 1, 8) == "Teczowka" or string.sub(n, 1, 5) == "Usta " or n == "BuziaO" or n == "Jezyk"
			if not oko then
				table.insert(lista, { d, d.Color, ubr[string.lower(d.Color:ToHex())] == true })
			end
		end
	end
	return function(futro: boolean, ubranie: boolean)
		for _, q in lista do
			local jest = if q[3] then ubranie else futro
			q[1].Color = if jest then q[2] else SZARY
		end
	end
end

-- gwiazdki błysku mają własne lampki; przy pełnej jakości grafiki zalewają ziemię żółcią, więc w tej serii nie świecą
function Z.zgasLampki()
	for _, d in A.scena():GetDescendants() do
		if d:IsA("PointLight") and d.Parent and d.Parent.Name == "Gwiazdka" then
			d.Enabled = false
		end
	end
end

-- lekkie rozmycie tła (filmowy wygląd): {odległość ostrości, promień ostrości, siła rozmycia dali}
function Z.glebia(d: { number }?)
	local swiatlo = game:GetService("Lighting")
	local e = swiatlo:FindFirstChild("FilmGlebia") :: DepthOfFieldEffect?
	if not e then
		local n = Instance.new("DepthOfFieldEffect")
		n.Name, n.NearIntensity, n.Parent = "FilmGlebia", 0, swiatlo
		e = n
	end
	local x = e :: DepthOfFieldEffect
	x.Enabled = d ~= nil
	if d then
		x.FocusDistance, x.InFocusRadius, x.FarIntensity = d[1], d[2], d[3]
	end
end

function Z.schowaj(a: any)
	a.korzen.CFrame = Z.SCHOWEK
end

-- buzia kota: `o` 0..1 = otwarta w „o” (zdziwienie, strach, ziewanie), `jezyk` 0..1 = wysunięty język, `bok` −1..1 =
-- po której stronie oblizuje wargę. Elipsy to klony oka kota (ta sama bryła i ustawienie na mordce).
function Z.buzia(k: any): (number, number?, number?) -> ()
	local kosc = k:czesc("Head") :: BasePart
	local oko: BasePart? = nil
	local usta: { BasePart } = {}
	for _, d in k.model:GetDescendants() do
		if d:IsA("BasePart") then
			if string.sub(d.Name, 1, 9) == "Oko obrys" then
				oko = d
			elseif string.sub(d.Name, 1, 5) == "Usta " then
				table.insert(usta, d)
			end
		end
	end
	local wzor = oko :: BasePart
	local obrot = kosc.CFrame:ToObjectSpace(wzor.CFrame).Rotation
	local function elipsa(nazwa: string, kolor: string): (BasePart, Weld)
		local c = wzor:Clone()
		c.Name = nazwa
		for _, x in c:GetDescendants() do
			if x:IsA("JointInstance") or x:IsA("WeldConstraint") then
				x:Destroy()
			end
		end
		c.Color = Color3.fromHex(kolor)
		c.Anchored = false
		local w = Instance.new("Weld")
		w.Part0, w.Part1, w.C0 = kosc, c, CF(0, -0.27, -0.7) * obrot
		c.CFrame = kosc.CFrame * w.C0
		w.Parent = c
		c.Parent = k.model
		c.Transparency = 1
		return c, w
	end
	local dziura, wd = elipsa("BuziaO", "5A1A28")
	local jezyk, wj = elipsa("Jezyk", "F2708F")
	return function(o: number, j: number?, bok: number?)
		o = clamp(o, 0, 1)
		local jj = clamp(j or 0, 0, 1)
		dziura.Transparency = if o > 0.04 then 0 else 1
		dziura.Size = V(0.05, 0.05 + 0.34 * o, 0.12 + 0.2 * o)
		wd.C0 = CF(0, -0.29 - 0.05 * o, -0.792) * obrot
		for _, u in usta do
			u.Transparency = if o > 0.04 then 1 else 0
		end
		jezyk.Transparency = if jj > 0.04 then 0 else 1
		jezyk.Size = V(0.05, 0.06 + 0.26 * jj, 0.2)
		wj.C0 = CF(0.16 * (bok or 0), -0.31 - 0.13 * jj, -0.808) * CFrame.Angles(0, 0, rad(-28 * (bok or 0))) * obrot
	end
end

-- obłok zamiany: kule rosną, zasłaniają całą postać (najgęściej 0,13–0,24 s od startu), rozchodzą się i znikają;
-- zwraca funkcję czasu od startu obłoku
local BIEL = { "FFFFFF", "FFF4E0", "FFE6F0", "E6F3FF", "FFFFFF" }
function Z.oblok(srodek: Vector3, wys: number, prom: number, ziarno: number?, ile: number?): (number) -> ()
	local r = Random.new(ziarno or 7)
	local n = ile or 24
	local kule = {}
	for i = 1, n do
		local kat = i * 2.39996 + r:NextNumber(-0.35, 0.35)
		local b = H.blok(A.scena(), "Blysk", V(1, 1, 1), Z.SCHOWEK, BIEL[(i % #BIEL) + 1], Enum.Material.SmoothPlastic, Enum.PartType.Ball)
		b.CastShadow = false
		table.insert(kule, { b = b, kier = V(cos(kat), 0, sin(kat)), h = (i - 0.5) / n, r = r:NextNumber(0.82, 1.2),
			op = r:NextNumber(0, 0.05), wyl = r:NextNumber(0.75, 1.3), odl = r:NextNumber(0.25, 0.6) })
	end
	local gw = {}
	for i = 1, 4 do
		gw[i] = { f = H.gwiazdka(0.55 + 0.12 * i, if i % 2 == 0 then "FFF6C8" else "FFD6EC"), kat = i * 1.7 + 0.4,
			h = 0.25 + 0.2 * i, op = 0.12 + 0.07 * i }
	end
	return function(dt: number)
		for _, q in kule do
			local t = dt - q.op
			if t <= 0 or t >= 0.8 then
				q.b.CFrame = Z.SCHOWEK
			else
				local s = 2 * prom * q.r * H.back(clamp(t / 0.14, 0, 1), 1.1) * (1 - H.g(H.przedz(t, 0.22, 0.8)))
				local odl = prom * (q.odl + 1.15 * q.wyl * H.wyj(t / 0.7))
				q.b.Size = V(s, s, s)
				q.b.CFrame = CF(srodek + q.kier * odl + V(0, q.h * wys + 0.8 * H.wyj(t / 0.8), 0))
			end
		end
		for _, q in gw do
			local u = (dt - q.op) / 0.55
			q.f(u, srodek + V(cos(q.kat), 0, sin(q.kat)) * prom * (1.3 + 1.1 * H.wyj(u)) + V(0, q.h * wys + 0.5 * u, 0))
		end
	end
end

return Z
