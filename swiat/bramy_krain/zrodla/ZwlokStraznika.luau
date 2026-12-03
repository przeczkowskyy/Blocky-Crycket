--[[
	ZwlokStraznika — pokonany strażnik krainy leży w scence otwarcia bramy (ModuleScript; używa go ScenkaKrainy).
	3.12.2026, uwaga Karola po filmie z próby: „boss został pokonany, więc powinien leżeć w animacji” (wcześniej strażnik
	w scence stał, a w grze po wygranej znika).

	Zwłoki to lokalny klon szablonu strażnika (ReplicatedStorage/<Stale_NAZWA_SZABLONOW kontenera gry krainy>/<gatunek z
	DanePasa.straznik> — ten sam, z którego klient potworów buduje widoki). Padają klipem „upadek” z prototypu walki
	(Workspace/TestWalki2/Moduly: Klipy, TabelaAktorow, DaneAktorow) — tym samym, który odtwarzacz walki gra na finale
	strażnika — i zostają w jego ostatniej pozie (Strażnik Gaju i Topieli kładą się na plecy, wysokość ok. 4 studów).
	Gdy klipu nie da się wczytać (brak prototypu, zepsute dane): proste przewrócenie bryły modelu na plecy z odbiciem —
	bez nowych animacji szkieletu. W obu przypadkach zwłoki są tylko u klienta, bez kolizji i zapytań, pojawiają się
	płynnie (0,3 s) i z upadkiem ciemnieją (neony gasną). Strażnik pada przodem do kota, więc leży tyłem do niego.

		Z.schowajZywego(b) → funkcja przywracająca. W próbie strażnik nie jest naprawdę pokonany i jego widok stoi w
		    kontenerze gry krainy (Widoki, konfiguracja z atrybutem Straznik) — na czas scenki chowamy go (lokalnie, bez
		    kolizji); po prawdziwej walce widoku już nie ma i nic się nie dzieje.
		Z.nowy(b, folder, ziemia, ku) → zwłoki (stoją i niewidoczne do z:pad) albo nil; `ziemia` — punkt na gruncie pod
		    stopami, `ku` — poziomy kierunek, w którym strażnik patrzy (na kota)
		z:pad(czas) → rusza upadek trwający `czas` s; z:krok(a) → a od 0 do 1 (przyciemnienie, pojawianie się, bryła);
		z:srodek() → środek leżącego ciała (stąd wypada klucz); z:wysokosc() → rozstęp pionowy części (stoi ok. 12, leży ok. 4);
		z:opis() → napis do atrybutu BramaKrainyZwlok; z:usun()
]]
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Z = {}
Z.__index = Z

local UP = Vector3.yAxis
local CIEMNY = Color3.fromRGB(44, 46, 44)
local PRZYCIEMNIENIE = 0.45 -- o tyle (0–1) kolory schodzą ku ciemnej szarości po upadku
local WYSTEP = 0.3 -- s: zwłoki pojawiają się płynnie (bez pstryknięcia w pierwszej klatce)
local KAT_LEZY = math.rad(88)

------------------------------------------------------------------ szablon i klipy
local function szukaj(b)
	local straznik = b.DP and b.DP.straznik
	local gatunek = if type(straznik) == "table" then straznik.gatunek else nil
	local gra = workspace:FindFirstChild(b.cfg.gra)
	if type(gatunek) ~= "string" or not gra then
		return nil
	end
	local nazwa = gra:GetAttribute("Stale_NAZWA_SZABLONOW")
	local folder = ReplicatedStorage:FindFirstChild(if type(nazwa) == "string" then nazwa else b.cfg.gra .. "Szablony")
	local szablon = folder and folder:FindFirstChild(gatunek)
	if szablon and szablon:IsA("Model") and szablon:FindFirstChild("HumanoidRootPart") then
		return gra, gatunek, szablon
	end
	return nil
end

-- klipy prototypu walki (jak w KlientPotworow.przygotujAktorow); nil, gdy czegoś brakuje albo moduł Klipy jest pusty
local function wczytajKlipy(gra, gatunek)
	local nazwaProt = gra:GetAttribute("Stale_NAZWA_PROTOTYPU")
	local prot = workspace:FindFirstChild(if type(nazwaProt) == "string" then nazwaProt else "TestWalki2")
	local m = prot and prot:FindFirstChild("Moduly")
	local mKlipy = m and m:FindFirstChild("Klipy")
	local mTabela = m and m:FindFirstChild("TabelaAktorow")
	local fDanych = m and m:FindFirstChild("DaneAktorow")
	local mDane = fDanych and fDanych:FindFirstChild(gatunek)
	if not (mKlipy and mTabela and mDane) then
		return nil
	end
	local ok1, Klipy = pcall(require, mKlipy)
	local ok2, Tabela = pcall(require, mTabela)
	local ok3, dane = pcall(require, mDane)
	if not (ok1 and ok2 and ok3) or type(Klipy) ~= "table" or type(Klipy.nowy) ~= "function" or type(Tabela) ~= "table"
		or type(dane) ~= "table" then
		return nil
	end
	local wpis = if type(Tabela.aktorzy) == "table" then Tabela.aktorzy[gatunek] else nil
	local klipy = if type(wpis) == "table" then wpis.klipy else nil
	if type(klipy) ~= "table" or type(klipy.upadek) ~= "string" then
		return nil
	end
	return { Klipy = Klipy, dane = dane, upadek = klipy.upadek, spoczynek = klipy.spoczynek }
end

------------------------------------------------------------------ żywy widok strażnika (próba) — chowany na czas scenki
function Z.schowajZywego(b)
	local gra = workspace:FindFirstChild(b.cfg.gra)
	local stan = gra and gra:FindFirstChild("Stan")
	local widoki = gra and gra:FindFirstChild("Widoki")
	local stare = {}
	if stan and widoki then
		for _, c in stan:GetChildren() do
			if c:GetAttribute("Straznik") == true then
				local m = widoki:FindFirstChild(c.Name)
				if m then
					for _, d in m:GetDescendants() do
						if d:IsA("BasePart") then
							stare[d] = { d.LocalTransparencyModifier, d.CanCollide }
							d.LocalTransparencyModifier = 1
							d.CanCollide = false
						end
					end
				end
			end
		end
	end
	return function()
		for d, s in stare do
			if d.Parent then
				d.LocalTransparencyModifier = s[1]
				d.CanCollide = s[2]
			end
		end
		stare = {}
	end
end

------------------------------------------------------------------ zwłoki
local function zbuduj(model, gra, gatunek, folder, ziemia, ku)
	local hrp = model:FindFirstChild("HumanoidRootPart")
	local czesci = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
			d.LocalTransparencyModifier = 1
			table.insert(czesci, { p = d, kolor = d.Color, neon = d.Material == Enum.Material.Neon })
		elseif d:IsA("Light") or d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") or d:IsA("Fire")
			or d:IsA("Smoke") or d:IsA("Sparkles") then
			d:Destroy() -- zgaszony: pokonany strażnik nie świeci i nie iskrzy
		end
	end
	hrp.Anchored = true
	local cf0 = CFrame.lookAt(ziemia, ziemia + ku)
	model:PivotTo(cf0) -- punkt obrotu szablonu to grunt pod stopami (korzeń 5 studów wyżej), jak w KlientPotworow
	local z = setmetatable({ model = model, czesci = czesci, cf0 = cf0, ziemia = ziemia, ku = ku, czas = 1, wystep = 0,
		krokCiem = -1, tryb = "stoi" }, Z)
	z.wysStoi = z:wysokosc()
	model.Parent = folder
	local kl = wczytajKlipy(gra, gatunek)
	if kl then
		local ok, klipy = pcall(kl.Klipy.nowy, model, kl.dane)
		if ok and klipy then
			z.klipy, z.klipUpadku = klipy, kl.upadek
			if type(kl.spoczynek) == "string" then
				pcall(function()
					klipy:graj(kl.spoczynek, { petla = true, przejscie = 0 })
				end)
			end
		end
	end
	return z
end

function Z.nowy(b, folder, ziemia, ku)
	local gra, gatunek, szablon = szukaj(b)
	if not szablon then
		return nil
	end
	local model = szablon:Clone()
	model.Name = "ZwlokStraznika"
	local ok, wynik = pcall(zbuduj, model, gra, gatunek, folder, ziemia, ku)
	if not ok then
		model:Destroy()
		warn("[BramyKrain] zwłoki strażnika: " .. tostring(wynik))
		return nil
	end
	return wynik
end

-- rozstęp pionowy środków części (nie zależy od obrotu osi modelu): stoi ok. 12 studów, leży ok. 4
function Z:wysokosc(): number
	local lo, hi = math.huge, -math.huge
	for _, c in self.czesci do
		local y = c.p.Position.Y
		lo, hi = math.min(lo, y), math.max(hi, y)
	end
	return if hi > lo then hi - lo else 0
end

-- rusza upadek na `czas` s: klip „upadek” (zostaje ostatnia poza) albo — bez klipu — przewrócenie bryły
function Z:pad(czas: number)
	self.czas = math.max(0.2, czas)
	if self.klipy then
		local ok, tor = pcall(function()
			return self.klipy:graj(self.klipUpadku, { przejscie = 0.08, petla = false, dlugosc = self.czas })
		end)
		if ok and tor then
			self.tryb = "klip " .. self.klipUpadku
			return
		end
		pcall(function()
			self.klipy:zniszcz()
		end)
		self.klipy = nil
	end
	self.tryb = "bryla"
	for _, c in self.czesci do
		c.p.Anchored = true -- model obracamy w całości (PivotTo), stawy szkieletu nie grają
	end
end

-- kąt przewrócenia bryły: opada przyspieszając do ~88°, odbija się ~9° w górę i opada z powrotem
local function katBryly(a: number): number
	local opad = 0.62
	if a < opad then
		local u = a / opad
		return KAT_LEZY * u * u
	end
	local u = (a - opad) / (1 - opad)
	return KAT_LEZY - math.rad(9) * math.sin(math.pi * u) * (1 - u)
end

function Z:krok(a: number)
	a = math.clamp(a, 0, 1)
	if self.wystep < 1 then
		self.wystep = math.min(1, a * self.czas / WYSTEP)
		local m = 1 - self.wystep
		for _, c in self.czesci do
			c.p.LocalTransparencyModifier = m
		end
	end
	-- przyciemnienie co 1/8 upadku (ponad tysiąc części — co klatkę byłoby zbędne)
	local krok = math.floor(a * 8)
	if krok ~= self.krokCiem then
		self.krokCiem = krok
		local f = PRZYCIEMNIENIE * krok / 8
		for _, c in self.czesci do
			c.p.Color = c.kolor:Lerp(CIEMNY, if c.neon then math.min(1, f * 2) else f)
			if c.neon and f >= 0.3 then
				c.p.Material = Enum.Material.SmoothPlastic
			end
		end
	end
	if self.tryb == "bryla" then
		local o = self.ziemia - self.ku * 2.4 -- tylna krawędź stóp: plecy lądują na ziemi
		self.model:PivotTo(CFrame.new(o) * CFrame.fromAxisAngle(self.ku:Cross(UP), katBryly(a)) * CFrame.new(-o) * self.cf0)
	end
end

-- środek leżącego ciała: tu wyskakuje klucz (nie niżej niż metr nad ziemią)
function Z:srodek(): Vector3
	local ok, cf = pcall(function()
		return (self.model:GetBoundingBox())
	end)
	local p = if ok and cf then cf.Position else self.ziemia + UP * 2
	return Vector3.new(p.X, math.max(p.Y, self.ziemia.Y + 1.4), p.Z)
end

function Z:opis(): string
	return string.format("%s, wysokość %.1f z %.1f", self.tryb, self:wysokosc(), self.wysStoi)
end

function Z:usun()
	if self.klipy then
		pcall(function()
			self.klipy:zniszcz()
		end)
		self.klipy = nil
	end
	if self.model then
		self.model:Destroy()
		self.model = nil
	end
end

return Z
