--!nocheck
-- Scenka „król daje klucz” gra przy KAŻDYM uruchomieniu gry — ustawienie tymczasowe (Paweł 29.11: „daj bazowo na
-- razie, że jest ona odgrywana za każdym uruchomieniem”).
-- Jak: po wczytaniu profilu gracza (atrybut BramaGotowa pakietu bramy Karola) wołamy jego haczyki testowe
-- Workspace/BramaKlodka/Sygnaly/SterowanieSerwera: „reset” (brama znów zamknięta, bez klucza) i „dajKlucz”.
-- Plików Karola nie zmieniamy; UWAGA: to nadpisuje zapisany stan bramy gracza przy każdym wejściu, więc przed
-- publikacją trzeba to wyłączyć. Wyłączenie: atrybut Workspace ScenkaBramyZaKazdymRazem = false.
-- Tylko w Studio — pakiet bramy też działa dziś tylko w Studio.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
if not RunService:IsStudio() then
	return
end
local brama = workspace:WaitForChild("BramaKlodka", 60)
local sygnaly = brama and brama:WaitForChild("Sygnaly", 10)
local sterowanie = sygnaly and sygnaly:WaitForChild("SterowanieSerwera", 10)
if not sterowanie then
	return
end

local function przygotuj(gracz: Player)
	local t0 = os.clock()
	while gracz.Parent and gracz:GetAttribute("BramaGotowa") ~= true and os.clock() - t0 < 90 do
		task.wait(0.5)
	end
	if not gracz.Parent or gracz:GetAttribute("BramaGotowa") ~= true then
		return
	end
	if workspace:GetAttribute("ScenkaBramyZaKazdymRazem") == false then
		return
	end
	-- Pierwsza próba 29.11: „reset” zaraz po BramaGotowa nie zostawał (stan z profilu wracał), więc czekamy chwilę
	-- i ponawiamy, aż gracz ma klucz i zamkniętą bramę (najwyżej 5 razy).
	task.wait(3)
	for _ = 1, 5 do
		if not gracz.Parent then
			return
		end
		if gracz:GetAttribute("BramaOtwarta") ~= true and gracz:GetAttribute("BramaKlucz") == true then
			return
		end
		pcall(function()
			sterowanie:Invoke("reset", gracz)
		end)
		task.wait(0.6)
		pcall(function()
			sterowanie:Invoke("dajKlucz", gracz)
		end)
		task.wait(1.5)
	end
end

Players.PlayerAdded:Connect(function(gracz)
	task.spawn(przygotuj, gracz)
end)
for _, gracz in ipairs(Players:GetPlayers()) do
	task.spawn(przygotuj, gracz)
end
