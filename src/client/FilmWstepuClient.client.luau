--!nonstrict
--[[
	FilmWstepuClient — kto i kiedy ogląda film otwarcia (moduł FilmWstepu). Karol 2.01.2027: „Rób filmik wdł planu. Chce
	go zobaczyć” — film czeka na jego ocenę, więc dla graczy jest WYŁĄCZONY (WLACZONY = false). W Studio uruchamia go
	haczyk prób: BindableFunction „Sterowanie” w tym skrypcie:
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

if not WLACZONY then
	return
end
