--[[
	WalkaKlient — „Fight” przy potworach Gór (tylko Studio; swiat/gory_potwory/do_gry/walka.py).

	Dopisuje U TEGO KLIENTA aktorów Gór do modułów walki z TestWalki2 (tabela, dane klipów, szablony, nazwy, wygląd
	umiejętności z EfektyGor.luau). Góry nie mają jeszcze własnej areny walk, więc scena staje w zagrodzie potwora
	na szkicu pasa. Wspólne pliki walk bez zmian.
]]
if not game:GetService("RunService"):IsStudio() then
	return
end
local Players = game:GetService("Players")
local gracz = Players.LocalPlayer
local baza = script.Parent
local D = require(baza:WaitForChild("DaneWalki")) :: any
local kontener = workspace:WaitForChild("GoryWalka", 90)
local test = workspace:WaitForChild("TestWalki2", 60)
local moduly = test and test:WaitForChild("Moduly", 30)
local areny = workspace:WaitForChild("ArenyWalki", 30)
local modulAren = areny and areny:WaitForChild("Moduly", 30) and areny.Moduly:WaitForChild("DaneAren", 30)
if not (kontener and moduly and modulAren) then
	warn("[GoryWalka] brak modułów walki — próbne walki wyłączone")
	return
end

local Tabela = require(moduly:WaitForChild("TabelaAktorow")) :: any
local Ch = require(moduly:WaitForChild("Choreografie")) :: any
local Interfejs = require(moduly:WaitForChild("InterfejsWalki2")) :: any
local Odtwarzacz = require(moduly:WaitForChild("OdtwarzaczWalki2")) :: any
local Areny = require(modulAren) :: any
local szablony, dane = test:WaitForChild("Aktorzy"), moduly:WaitForChild("DaneAktorow")
-- własne efekty umiejętności Gór (EfektyGor.luau): nowe nazwy w rejestrach Efekty3D tego klienta
local Efekty = require(moduly:WaitForChild("Efekty3D")) :: any
local EfektyGor = require(baza:WaitForChild("EfektyGor"))
EfektyGor.zarejestruj(Efekty)

for id, wpis in D.aktorzy do
	Tabela.aktorzy[id] = wpis
	Interfejs.NAZWY_AKTOROW[id] = D.nazwy[id]
	-- wygląd umiejętności: wpis ogólny odtwarzacza + nasze zmiany
	local wyglad = {}
	for um, zmiany in D.wyglad[id] do
		local w = table.clone(Ch.UMIEJETNOSCI[um])
		for k, v in zmiany do
			w[k] = v
		end
		wyglad[um] = w
		for pole, rejestr in { pocisk = Efekty.POCISKI, wybuch = Efekty.WYBUCHY, aura = Efekty.WYBUCHY } do
			if w[pole] and not rejestr[w[pole]] then
				warn("[GoryWalka] brak efektu " .. pole .. " = " .. tostring(w[pole]) .. " (" .. id .. "." .. um .. ")")
			end
		end
	end
	Ch.UMIEJETNOSCI_AKTORA[id] = wyglad
	local klipy = baza.Dane[id]:Clone()
	klipy.Parent = dane
	local m = baza.Aktorzy[id]:Clone()
	for nazwa, zaczep in D.punkty[id] do
		local z = m:FindFirstChild(zaczep, true)
		local a = Instance.new("Attachment")
		a.Name = "Punkt_" .. nazwa
		a.Position = z.Position
		a.Parent = z.Parent
	end
	m:PivotTo(CFrame.new(0, -80, 214)) -- szablon do klonowania; widać dopiero klon w scenie
	m.Parent = szablony
	-- arena = zagroda na mapie; na czas walki znika to, co wystaje ponad posadzkę blisko sceny (słupki, kopczyki, płot),
	-- bo stałoby między kamerą a walką
	local sc = D.sceny[id]
	local arena = Instance.new("Model")
	arena.Name = "Gory_" .. id
	for _, n in { "Scena", "Scena2" } do
		local p = Instance.new("Part")
		p.Name = n
		p.Size = Vector3.one
		p.Transparency = 1
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
		p.CFrame = CFrame.lookAt(Vector3.new(sc[1], sc[2], sc[3]), Vector3.new(sc[1], sc[2], sc[3] + sc[4]))
		p.Parent = arena
	end
	arena.Parent = areny
	Areny.areny[arena.Name] = { nazwa = "Whipcream Peaks", model = arena.Name, biom = arena.Name, czesci = 1,
		pudloRozmiar = { 72, 117, 72 }, detale = {}, kotwice = {} }
end

local KLASY = { Mage = "mag", Warrior = "wojownik", Scout = "zwiadowca", Ranger = "zwiadowca" }
local function walcz(id: string, klasa: string?, opcje: any?)
	if Odtwarzacz.czyTrwa() then
		return
	end
	-- Góry nie mają jeszcze areny walk: scena staje w zagrodzie potwora na szkicu pasa
	kontener:SetAttribute("BiomAreny", "Gory_" .. id)
	baza:SetAttribute("Walka", true) -- pokaz na mapie znika na czas walki
	local k = klasa or KLASY[tostring(gracz:GetAttribute("Class"))] or "mag"
	-- próbna posadzka: gdy pod sceną nic nie ma (mapa niewczytana albo jeszcze jej brak), walka wisiałaby w powietrzu —
	-- bez ziemi nie widać cieni, nor ani sopli wyrastających „z ziemi”
	local sc = D.sceny[id]
	local podloga = nil
	if not workspace:Raycast(Vector3.new(sc[1], sc[2] + 2, sc[3]), Vector3.new(0, -4, 0)) then
		podloga = Instance.new("Part")
		podloga.Name = "PodlogaProbna"
		podloga.Size = Vector3.new(400, 10, 400)
		podloga.CFrame = CFrame.new(sc[1], sc[2] - 5, sc[3])
		podloga.Color = Color3.fromRGB(112, 150, 200)
		podloga.Material = Enum.Material.SmoothPlastic
		podloga.TopSurface = Enum.SurfaceType.Smooth
		podloga.Anchored, podloga.CanCollide, podloga.CanTouch = true, false, false
		-- w modelu areny: odtwarzacz chowa na czas walki obce części w pudle sceny, a arena jest „nasza”
		podloga.Parent = areny:FindFirstChild("Gory_" .. id) or kontener
	end
	Odtwarzacz.uruchom(kontener, { klasa = k, przeciwnik = id, poziom = "auto" }, opcje)
	while Odtwarzacz.czyTrwa() do
		task.wait(0.2)
	end
	if podloga then
		podloga:Destroy()
	end
	baza:SetAttribute("Walka", nil)
end

-- jedna podpowiedź, zawsze przy najbliższym potworze (modele pokazu znikają i wracają z odległością)
local podp = Instance.new("ProximityPrompt")
podp.Name = "WalkaGor"
podp.ObjectText = ""
podp.ActionText = "Fight"
podp.HoldDuration = 0
podp.RequiresLineOfSight = false
podp.Triggered:Connect(function()
	local m = podp:FindFirstAncestorOfClass("Model")
	local id = m and string.match(m.Name, "^(.-)_%d+$")
	if id and D.aktorzy[id] then
		walcz(id)
	end
end)
-- próby z narzędzi: Zacznij:Fire(id, klasa, opcje)
local zacznij = Instance.new("BindableEvent")
zacznij.Name = "Zacznij"
zacznij.Event:Connect(walcz)
zacznij.Parent = kontener
local zamknij = Instance.new("BindableEvent") -- próby z narzędzi: zamyka kartę wyniku, żeby zacząć kolejną walkę
zamknij.Name = "Zamknij"
zamknij.Event:Connect(function()
	Odtwarzacz.zamknij()
end)
zamknij.Parent = kontener
-- próby z narzędzi: Proba:Invoke("stan" | "przewin" | "przewinDo" | "wstrzymaj" | "czyTrwa", wartość) na PRAWDZIWYM odtwarzaczu
-- (konsola Studio dostaje z require osobną kopię modułu, więc sama sceną nie steruje)
local proba = Instance.new("BindableFunction")
proba.Name = "Proba"
proba.OnInvoke = function(co: string, x: any)
	if co == "stan" then
		return Odtwarzacz.stan()
	elseif co == "przewin" then
		Odtwarzacz.przewin(x)
	elseif co == "przewinDo" then
		Odtwarzacz.przewinDo(x)
	elseif co == "wstrzymaj" then
		Odtwarzacz.wstrzymaj(x)
	elseif co == "czyTrwa" then
		return Odtwarzacz.czyTrwa()
	end
	return true
end
proba.Parent = kontener
kontener:SetAttribute("KlientGotowy", true)

while true do
	task.wait(0.3)
	local widok, postac = workspace:FindFirstChild("GoryPotworyWidok"), gracz.Character
	local naj, odl = nil, 60
	if widok and postac and not baza:GetAttribute("Walka") then
		for _, m in widok:GetChildren() do
			local d = (m:GetPivot().Position - postac:GetPivot().Position).Magnitude
			if d < odl then
				naj, odl = m, d
			end
		end
	end
	local id = naj and string.match(naj.Name, "^(.-)_%d+$")
	if naj and D.aktorzy[id] then
		podp.ObjectText = D.nazwy[id] .. "  LV " .. D.poziomy[id]
		podp.MaxActivationDistance = math.clamp(D.aktorzy[id].promien * 2 + 8, 14, 26)
		podp.Parent = naj.PrimaryPart
	else
		podp.Parent = nil
	end
end
