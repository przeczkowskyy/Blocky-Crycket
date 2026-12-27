--!nonstrict
-- Kocia armia: części z siatek (ReplicatedStorage.ArmiaModele). Złoty i tęczowy kot to ta sama siatka z inną paletą.
local RS = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")
local DM = require(script.Parent.DaneModeli) :: any
local D = require(RS:WaitForChild("Armia"):WaitForChild("Dane"))
-- drugi świat ma osobny plik z danymi (narzedzia/lazienka.py)
local lazienka = script.Parent:FindFirstChild("DaneLazienki")
if lazienka then
	for _, kat in { "rzeczy", "kuchnia" } do for id, d in (require(lazienka) :: any)[kat] do DM[kat][id] = d end end
end
-- koty z dwóch późniejszych pudeł (narzedzia/koty2.py)
local koty2 = script.Parent:FindFirstChild("DaneKotow2")
if koty2 then
	for _, kat in { "koty", "armia", "rzeczy" } do for id, d in (require(koty2) :: any)[kat] or {} do DM[kat][id] = d end end
end
-- kot albo pudło bez modelu pożycza cudzy, żeby gra nigdy nie stanęła
for _, id in D.kolejnosc do
	if not DM.koty[id] then warn("[modele] brak kota", id); DM.koty[id] = DM.koty.loaf end
	if not DM.armia[id] then DM.armia[id] = DM.armia.loaf end
end
for _, s in D.skrzynki do if not DM.rzeczy[s.id] then warn("[modele] brak pudla", s.id); DM.rzeczy[s.id] = DM.rzeczy.kosmos end end
local M = {}
local zrodlo = RS:WaitForChild("ArmiaModele", 30)
local siatki = zrodlo and zrodlo:WaitForChild("Siatki", 30)
local palety = zrodlo and zrodlo:WaitForChild("Palety", 30)
M.dane = DM

local brak = {}
local teczowe = {} :: any -- słaba tabela gubiłaby żywe części, więc zniszczone usuwa krok
M.teczowe = teczowe

-- jedna część: wzór siatki + rozmiar z danych; war 1 zwykły, 2 złoty, 3 tęczowy
function M.czesc(opis, war: number?, s: number?, rodzic: Instance?): BasePart
	local nazwa = opis[1]
	local t = siatki and siatki:FindFirstChild(nazwa)
	local p: BasePart
	if t then
		p = t:Clone()
	else
		if not brak[nazwa] then brak[nazwa] = true; warn("[modele] brak siatki", nazwa) end
		p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Color = Color3.fromRGB(200, 170, 150)
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	end
	p.Size = Vector3.new(opis[5], opis[6], opis[7]) * (s or 1)
	if war and war > 1 and palety then
		local sa = p:FindFirstChildOfClass("SurfaceAppearance")
		if sa then
			sa:Destroy()
			local n = palety:FindFirstChild(if war == 2 then "zloto" else "tecza")
			if n then
				local c = n:Clone()
				c.Parent = p
				if war == 3 then teczowe[c] = math.random() end
			end
		end
	end
	if rodzic then p.Parent = rodzic end
	return p
end
-- ta sama siatka w jednym jasnym kolorze (jasna paleta tęczowych kotów z wybraną barwą); t = kolor zmienia się sam
function M.barwna(opis, kolor: Color3?, s: number?, rodzic: Instance?): BasePart
	local p = M.czesc(opis, 3, s, rodzic)
	local sa: any = p:FindFirstChildOfClass("SurfaceAppearance")
	if sa and kolor then teczowe[sa] = nil; sa.Color = kolor end
	return p
end
-- gładki krążek jednego koloru: podesty, woda, dywany
function M.krag(srednica: number, gr: number, kolor: Color3, rodzic: Instance?): BasePart
	local t = siatki and siatki:FindFirstChild("krag")
	local p: any = if t then t:Clone() else Instance.new("Part")
	if not t then p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth end
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material, p.Color, p.Size = Enum.Material.SmoothPlastic, kolor, Vector3.new(srednica, gr, srednica)
	if rodzic then p.Parent = rodzic end
	return p
end
-- Roblox wczytał siatki obrócone o pół obrotu względem danych, stąd stały obrót każdej części
local POL = CFrame.Angles(0, math.pi, 0)
M.POL = POL
function M.przesun(opis, s: number?): CFrame
	local q = s or 1
	return CFrame.new(opis[2] * q, opis[3] * q, opis[4] * q) * POL
end
-- cała rzecz złożona w spoczynku: { czesci = { nazwa = {p, kosc, off} }, kosci = { nazwa = {rodzic, CFrame} } }
function M.rzecz(id: string, s: number?, rodzic: Instance?, war: number?)
	-- sprzęt bez własnego modelu wygląda jak jego wzór, a reszta jak kubek, żeby gra nigdy nie stanęła
	local d = DM.rzeczy[id] or DM.kuchnia[id] or DM.rzeczy[D.jak(id)] or DM.kuchnia.kubek
	local q = s or 1
	local w = { id = id, s = q, cz = {}, kosci = {}, war = war or 1 }
	for nazwa, k in d.kosci or {} do
		w.kosci[nazwa] = { rodzic = k[1], c0 = CFrame.new(k[2] * q, k[3] * q, k[4] * q), t = CFrame.identity }
	end
	for nazwa, o in d.cz do
		local kosc = (string.gsub(nazwa, "_szklo$", ""))
		w.cz[nazwa] = { p = M.czesc(o, war, q, rodzic), kosc = kosc, off = M.przesun(o, q), size = Vector3.new(o[5], o[6], o[7]) * q }
		-- kość bez przesunięcia nie trafia do danych, ale animacje i tak się do niej odwołują
		if not w.kosci[kosc] then w.kosci[kosc] = { rodzic = "", c0 = CFrame.identity, t = CFrame.identity } end
	end
	return w
end
local swiatK = {}
local function kosc(w, nazwa, cf)
	local c = swiatK[nazwa]
	if c then return c end
	local k = w.kosci[nazwa]
	if not k then return cf end
	c = (if k.rodzic == "" then cf else kosc(w, k.rodzic, cf)) * k.c0 * k.t
	swiatK[nazwa] = c
	return c
end
-- ustawia części rzeczy; ruch kości w w.kosci[nazwa].t. Dopisuje do list zbiorczego przesuwania
function M.ustaw(w, cf: CFrame, lista, cele)
	table.clear(swiatK)
	for _, c in w.cz do
		local x = kosc(w, c.kosc, cf) * c.off
		if lista then
			table.insert(lista, c.p)
			table.insert(cele, x)
		else
			c.p.CFrame = x
		end
	end
	return swiatK
end
function M.koscSwiat(w, nazwa: string, cf: CFrame): CFrame
	table.clear(swiatK)
	return kosc(w, nazwa, cf)
end
function M.zniszcz(w)
	for _, c in w.cz do c.p:Destroy() end
end
-- tęczowe koty mienią się w czasie gry
function M.krok(t: number)
	for c, f in teczowe do
		if c.Parent then c.Color = Color3.fromHSV((t * 0.22 + f) % 1, 0.62, 1) else teczowe[c] = nil end
	end
end
-- wczytuje siatki z wyprzedzeniem, żeby nic nie „wskakiwało” w kadr
-- calosc = { Kuchnia } całe zbiory do wczytania razem z siatkami; postep(ile, zIlu) po każdym zasobie
function M.wczytaj(nazwy: { string }, calosc: { Instance }?, postep: ((number, number) -> ())?)
	if not siatki then return end
	local l: { any } = {}
	for _, n in nazwy do
		local x = siatki:FindFirstChild(n)
		if x then table.insert(l, x) end
	end
	local razem, jest = #l, 0
	for _, r in calosc or {} do
		table.insert(l, r)
		for _, x in r:GetDescendants() do if x:IsA("MeshPart") or x:IsA("Decal") then razem += 1 end end
	end
	if calosc then
		-- jedna paleta barw dla wszystkich modeli: PreloadAsync sam jej z siatek nie bierze
		pcall(function()
			local sa = siatki:FindFirstChildWhichIsA("SurfaceAppearance", true)
			if sa and sa.ColorMap ~= "" then table.insert(l, 1, sa.ColorMap); razem += 1 end
		end)
	end
	pcall(function() ContentProvider:PreloadAsync(l, if postep then function() jest += 1; postep(math.min(jest, razem), razem) end else nil) end)
end
function M.nazwyKota(kat: string, id: string): { string }
	local l = {}
	for _, o in (DM[kat][id] or { cz = {} }).cz do table.insert(l, o[1]) end
	return l
end
return M
