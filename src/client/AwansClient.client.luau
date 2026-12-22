--!strict
--[[
	AwansClient — awans na poziom przy kocie (Paweł 23.12.2026, arkusz ośmiu klatek): krąg światła, skok z obrotem,
	LEVEL UP! ze strzałką, pod nim „+N” i Diament. Efekt i napis: AwansEfekt; ruch kota: klip „awans” przez
	KotyRasSwiatLokalne.EmotkaKota (KotRasySwiatClient). Dawna złota wstęga z konfetti (26.11) wypadła na polecenie
	Pawła; pusty ekran StarterGui.Awans zostaje jako warstwa na napis i znak dla stanu gracza, żeby nie pokazywał
	własnego banera (DaneStanu.baner.ustap_gui).

	Nasłuchuje atrybutu gracza „Level” (ustawia go stan gracza Karola). Wczytanie zapisu przy wejściu (skok z 1 na
	zapisany poziom) nie odpala animacji — liczymy dopiero po ekranie ładowania (atrybut LoadingDone) i krótkiej chwili
	spokoju. Awans przychodzi zwykle w trakcie scenki walki, która chowa HUD i kota (przegląd gry 30.11.2026), więc
	czekamy, aż znów je widać (najwyżej 60 s), i pokazujemy raz: Diamenty za wszystkie poziomy razem.
]]
local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")
local AwansEfekt = require(script.Parent:WaitForChild("AwansEfekt")) :: any

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local gui = playerGui:WaitForChild("Awans") :: ScreenGui

-- Dźwięk awansu (retro, tools/awans_dzwiek.py; wgrany 23.12 za zgodą Pawła). 0 = bez własnego, wtedy gra dotychczasowy
-- dźwięk ze stanu gracza (Workspace/StanGracza, SoundService.StanGraczaAwans); po wpisaniu tamten jest wyciszany.
local DZWIEK_ID, DZWIEK_GLOSNOSC = 105436001813896, 0.6
local SPOKOJ_PO_WCZYTANIU = 4 -- s po ekranie ładowania, zanim liczymy awanse
local CZEKAJ_NA_KOTA = 60

------------------------------------------------------------------ kot, Diamenty, dźwięk
-- Ile Diamentów daje poziom, mówią dane stanu gracza (D-099: gemy.za_poziom) — te same, z których płaci serwer.
local zaPoziom = 0
task.spawn(function()
	local stan = workspace:WaitForChild("StanGracza", 60)
	local moduly = stan and stan:WaitForChild("Moduly", 30)
	local dane = moduly and moduly:WaitForChild("DaneStanu", 30)
	if dane and dane:IsA("ModuleScript") then
		local ok, d = pcall(require, dane)
		local g = ok and type(d) == "table" and (d :: any).gemy
		zaPoziom = if type(g) == "table" and type(g.za_poziom) == "number" then g.za_poziom else 0
	end
end)

-- ziemia pod kotem; nil, gdy kota albo HUD nie widać (walka, scenka, pierwsza osoba, odrodzenie)
local function punktKota(): Vector3?
	local hud = playerGui:FindFirstChild("HUD")
	if not gui.Enabled or (hud ~= nil and hud:IsA("ScreenGui") and not hud.Enabled) then
		return nil
	end
	local char = player.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local glowa = char and char:FindFirstChild("Head")
	if not (hrp and hrp:IsA("BasePart") and hum and hum.Health > 0) then
		return nil
	end
	if glowa and glowa:IsA("BasePart") and glowa.LocalTransparencyModifier > 0.5 then
		return nil
	end
	return hrp.Position - Vector3.new(0, hum.HipHeight + hrp.Size.Y / 2, 0)
end

local dzwiek: Sound? = nil
if DZWIEK_ID ~= 0 then
	local s = Instance.new("Sound") -- jeden na całą grę i wczytany z góry, żeby zagrał równo ze skokiem
	s.Name = "AwansRetro"
	s.SoundId = "rbxassetid://" .. tostring(DZWIEK_ID)
	s.Volume = DZWIEK_GLOSNOSC
	s.Parent = SoundService -- grupę głośności „Sounds” dokłada OknoOpcjiClient
	dzwiek = s
	task.spawn(function()
		ContentProvider:PreloadAsync({ s })
	end)
	SoundService.ChildAdded:Connect(function(stary)
		if stary:IsA("Sound") and stary.Name == "StanGraczaAwans" then
			stary.Volume = 0 -- dawny dźwięk awansu: zastępuje go AwansRetro
		end
	end)
end
local function zagrajDzwiek()
	if dzwiek then
		dzwiek.TimePosition = 0
		dzwiek:Play()
	end
end

local efekt: any = nil
local function pokazAwans(diamenty: number)
	if efekt then
		efekt.stop()
	end
	local koty = workspace:FindFirstChild("KotyRasSwiatLokalne")
	local emotka = koty and koty:FindFirstChild("EmotkaKota")
	if emotka and emotka:IsA("BindableEvent") then
		emotka:Fire(player, "awans")
	end
	zagrajDzwiek()
	efekt = AwansEfekt.graj({ gui = gui, diamenty = diamenty, punkt = punktKota })
end

------------------------------------------------------------------ nasłuch poziomu
local function poziom(): number
	local l = player:GetAttribute("Level")
	return if type(l) == "number" then l else 0
end

local gotowy = false
local ostatni = 0
local najwyzszy = 0 -- Diamenty są tylko za poziomy powyżej najwyższego dotąd (tak płaci serwer)
local doPokazania = 0 -- za ile nowych poziomów pokazać Diamenty
local czeka = false

player:GetAttributeChangedSignal("Level"):Connect(function()
	local teraz = poziom()
	if gotowy and teraz > ostatni then
		doPokazania += math.max(0, teraz - najwyzszy)
		if not czeka then
			czeka = true
			task.spawn(function()
				local t0 = os.clock()
				while not punktKota() and os.clock() - t0 < CZEKAJ_NA_KOTA do
					task.wait(0.25)
				end
				local ile = doPokazania
				czeka, doPokazania = false, 0
				if punktKota() then
					pokazAwans(ile * zaPoziom)
				end
			end)
		end
	end
	ostatni = teraz
	najwyzszy = math.max(najwyzszy, teraz)
end)

task.spawn(function()
	local t0 = os.clock()
	while not player:GetAttribute("LoadingDone") and os.clock() - t0 < 60 do
		task.wait(0.5)
	end
	task.wait(SPOKOJ_PO_WCZYTANIU)
	ostatni = poziom()
	najwyzszy = math.max(najwyzszy, ostatni)
	gotowy = true
end)
