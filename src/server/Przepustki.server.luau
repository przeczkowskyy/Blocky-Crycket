--[[
	Przepustki — przepustki za Robuxy, które odblokowują coś w grze atrybutem gracza (D-291, Karol 16.12.2026;
	agent Karola). Dziś: AUTO PASS (atrybut AutoPass — seria auto-walki bez limitu, src/server/AutoWalka) i SKIP PASS
	(atrybut SkipPass — pomijanie walk w krainach, swiat/test_walki2/zrodla/SerwerWalki2).

	Pozycje bierze z src/shared/SklepRobuxDane (Dane.Sekcje i Dane.Wkrotce): każda z polem `atrybut` i numerem
	Game Passa w `produkt`. `produkt = 0` = Game Passa jeszcze nie ma w Roblox (D-288) — wtedy ten skrypt nic nie
	robi, a atrybut ustawia tylko próba w Studio (tools/proba_auto_walki.py). Atrybut ustawia wyłącznie serwer
	(klient nie zmieni atrybutu, który widzą inne skrypty serwera).
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local MarketplaceService = game:GetService("MarketplaceService")

local P = "[Przepustki] "

-- { [numer Game Passa] = atrybut gracza }
local function wczytaj(): { [number]: string }
	local ok, Dane = pcall(function()
		return require(RS:WaitForChild("Shared"):WaitForChild("SklepRobuxDane"))
	end)
	local mapa: { [number]: string } = {}
	if not ok or type(Dane) ~= "table" then
		warn(P .. "brak SklepRobuxDane: " .. tostring(Dane))
		return mapa
	end
	local listy = { Dane.Wkrotce or {} }
	for _, s in Dane.Sekcje or {} do
		table.insert(listy, s.pozycje or {})
	end
	for _, lista in listy do
		for _, p in lista do
			if type(p.atrybut) == "string" and p.atrybut ~= "" and type(p.produkt) == "number" and p.produkt > 0 then
				mapa[p.produkt] = p.atrybut
			end
		end
	end
	return mapa
end
local PRZEPUSTKI = wczytaj()

local function sprawdz(gracz: Player)
	for numer, atrybut in PRZEPUSTKI do
		local ok, ma = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, gracz.UserId, numer)
		if ok and ma == true and gracz.Parent then
			gracz:SetAttribute(atrybut, true)
		elseif not ok then
			warn(P .. "UserOwnsGamePassAsync: " .. tostring(ma))
		end
	end
end

MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(gracz: Player, numer: number, kupil: boolean)
	local atrybut = PRZEPUSTKI[numer]
	if kupil and atrybut then
		gracz:SetAttribute(atrybut, true)
	end
end)

if next(PRZEPUSTKI) ~= nil then
	Players.PlayerAdded:Connect(function(g)
		task.spawn(sprawdz, g)
	end)
	for _, g in Players:GetPlayers() do
		task.spawn(sprawdz, g)
	end
end
