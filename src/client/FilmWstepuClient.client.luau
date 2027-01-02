--!nonstrict
--[[
	FilmWstepuClient — kto i kiedy ogląda film otwarcia (moduł FilmWstepu). Karol 2.01.2027: „Rób filmik wdł planu. Chce
	go zobaczyć” — film czeka na jego ocenę, więc dla graczy jest WYŁĄCZONY (WLACZONY = false). Włączony gra raz, nowemu
	graczowi, zaraz po wyborze postaci (koniec pliku). W Studio uruchamia go haczyk prób: BindableFunction „Sterowanie”:
		("graj", opcje)      film od początku; wraca od razu, wynik w ("ostatnie")
		("pomin") · ("ruszaj", t) · ("czas") · ("trwa") · ("gotowy") · ("ostatnie") · ("ustaw", pole, wartosc) · ("przeladuj")
]]
local RunService = game:GetService("RunService")

local WLACZONY = false

local Film = require(script.Parent:WaitForChild("FilmWstepu")) :: any

if RunService:IsStudio() then
	local f = Instance.new("BindableFunction")
	f.Name = "Sterowanie"
	f.OnInvoke = function(co: string, a: any, b: any): any
		if co == "graj" then
			if Film.trwa() then
				return "trwa"
			end
			Film.ostatnie = nil
			task.spawn(Film.graj, a)
			return "start"
		elseif co == "pomin" then
			return Film.pomin()
		elseif co == "ruszaj" then
			Film.ruszaj(a)
			return "ok"
		elseif co == "czas" then
			return Film.czas()
		elseif co == "trwa" then
			return Film.trwa()
		elseif co == "gotowy" then
			return Film.gotowy()
		elseif co == "ostatnie" then
			return Film.ostatnie
		elseif co == "ustaw" then
			Film[a] = b
			return "ok"
		elseif co == "przeladuj" then
			-- próby: nowa treść modułów filmu (Source podmienione w trwającym Play) bez ponownego startu gry
			local stary = script:FindFirstChild("Swieze")
			if stary then
				stary:Destroy()
			end
			local f = Instance.new("Folder")
			f.Name = "Swieze"
			for _, n in { "FilmAktorzy", "FilmSala", "FilmKomiks", "FilmWstepu" } do
				script.Parent:FindFirstChild(n):Clone().Parent = f
			end
			f.Parent = script
			Film = require(f:FindFirstChild("FilmWstepu")) :: any
			return "ok"
		end
		return nil
	end
	f.Parent = script
end

-- Próby w Studio: atrybut „WProbie” tego skryptu włącza film, a sam znacznik próby poradnika go wyłącza (starsze próby
-- filmu nie znają). W opublikowanej grze oba nic nie znaczą.
local wlaczony = WLACZONY
if RunService:IsStudio() then
	local poradnik = workspace:FindFirstChild("Poradnik")
	if script:GetAttribute("WProbie") == true then
		wlaczony = true
	elseif poradnik and poradnik:GetAttribute("PoradnikWProbie") then
		wlaczony = false
	end
end
if not wlaczony then
	return
end

-- Film ogląda nowy gracz: ten, kto wszedł bez klasy i bez rasy. Gra raz, zaraz po PLAY na ekranie wyboru postaci
-- (ClassSelectClient), jeszcze w czerni, którą ten ekran się zamyka. Nasza zasłona nazywa się „BramaKino”: na tę nazwę
-- czekają poradnik i podpowiedzi, a Kot.kino() zdejmuje ją w tej samej klatce, w której film stawia swoją.
local CZEKAJ_S = 4 -- najdłuższe czekanie w czerni na kota i króla; potem gra zaczyna się bez filmu
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local gracz = Players.LocalPlayer
local ekrany = gracz:WaitForChild("PlayerGui")

-- zapis gracza wczytuje serwer; do tego czasu nie wiadomo, czy gracz jest nowy (tak samo czeka ekran wyboru)
local t0 = os.clock()
while os.clock() - t0 < 60 do
	local w = gracz:GetAttribute("StanGraczaWczytany")
	if w == true or (w == nil and os.clock() - t0 > 2) then
		break
	end
	task.wait(0.05)
end
if gracz:GetAttribute("Class") or gracz:GetAttribute("Race") then
	return
end

-- obrazy filmu wczytują się, gdy gracz wybiera postać
local wybor = ekrany:WaitForChild("ClassSelect", 30) :: ScreenGui?
if not wybor then
	return
end
local widziany = false
while not (gracz:GetAttribute("Class") and gracz:GetAttribute("Race")) or (wybor.Parent and wybor.Enabled) do
	if wybor.Enabled and not widziany then
		widziany = true
		Film.wczytaj()
	end
	RunService.RenderStepped:Wait()
end
if not widziany then
	return -- ekran wyboru się nie pokazał (np. brak modeli: gra sama przydzieliła klasę)
end

local zaslona = Instance.new("ScreenGui")
zaslona.Name, zaslona.IgnoreGuiInset, zaslona.ResetOnSpawn, zaslona.DisplayOrder = "BramaKino", true, false, 101
pcall(function()
	zaslona.ScreenInsets = Enum.ScreenInsets.None
end)
local czern = Instance.new("Frame")
czern.Size, czern.BorderSizePixel, czern.BackgroundColor3 = UDim2.fromScale(1, 1), 0, Color3.new(0, 0, 0)
czern.Parent = zaslona
zaslona.Parent = ekrany

t0 = os.clock()
local gotowy, brak = Film.gotowy()
while not gotowy and os.clock() - t0 < CZEKAJ_S do
	task.wait(0.1)
	gotowy, brak = Film.gotowy()
end
script:SetAttribute("CzekanieS", math.floor((os.clock() - t0) * 100 + 0.5) / 100)
if gotowy then
	task.spawn(Film.graj)
	zaslona:Destroy()
else
	warn("[FilmWstepu] bez filmu: " .. tostring(brak))
	Film.zwolnij()
	local tw = TweenService:Create(czern, TweenInfo.new(0.4), { BackgroundTransparency = 1 })
	tw:Play()
	tw.Completed:Wait()
	zaslona:Destroy()
end
