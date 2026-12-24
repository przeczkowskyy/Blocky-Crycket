--[[
	Przepustki — karnety (Game Passy) za Robuxy, które odblokowują coś w grze atrybutem gracza (D-291, Karol 16.12.2026;
	agent Karola). AUTO PASS (atrybut AutoPass — auto-walka, src/server/AutoWalka) i SKIP PASS (atrybut SkipPass —
	pomijanie walk w krainach, swiat/test_walki2/zrodla/SerwerWalki2).

	Karol 18.12.2026 (zadanie: sklep Robux — prawdziwe zakupy): karnety są już w Roblox (numery w
	src/shared/SklepRobuxDane, pozycje z polem `atrybut`). Jedno miejsce przyznawania (nadaj):
	  • przy wejściu: UserOwnsGamePassAsync dla każdego karnetu; błąd usługi = „nie wiadomo” (nie „nie ma”) — ponowienie
	    po 5 / 15 / 45 s;
	  • po zakupie w grze: PromptGamePassPurchaseFinished (zdarzenie serwera — wynik ostateczny) → nadaj + podziękowanie
	    w oknie sklepu (ReplicatedStorage/SklepRobuxZdarzenie, „przyznano”).
	Atrybut ustawia wyłącznie serwer (klient nie zmieni atrybutu, który widzą inne skrypty serwera). Nadanie jest
	idempotentne (atrybut = true), nic się nie dodaje drugi raz.
	Próba w Studio: ServerStorage/SklepRobux/ProbaPrzepustki (BindableFunction, tylko Studio) — Invoke(gracz, numer)
	przechodzi tę samą ścieżkę co zakup (zakupy w Studio są testowe, a okna zakupu narzędzie nie kliknie).
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local RunService = game:GetService("RunService")
local MarketplaceService = game:GetService("MarketplaceService")

local P = "[Przepustki] "
local PONOWIENIA = { 5, 15, 45 }

-- { [numer Game Passa] = pozycja }
local function wczytaj(): { [number]: any }
	local ok, Dane = pcall(function()
		return require(RS:WaitForChild("Shared"):WaitForChild("SklepRobuxDane"))
	end)
	local mapa: { [number]: any } = {}
	if not ok or type(Dane) ~= "table" then
		warn(P .. "brak SklepRobuxDane: " .. tostring(Dane))
		return mapa
	end
	local listy = { Dane.Wkrotce or {}, Dane.Rasy or {}, Dane.Sety or {} } -- Rasy: Demigod (D-080, Paweł 24.12.2026); Sety: D-333
	for _, s in Dane.Sekcje or {} do
		table.insert(listy, s.pozycje or {})
	end
	for _, lista in listy do
		for _, p in lista do
			if type(p.atrybut) == "string" and p.atrybut ~= "" and type(p.produkt) == "number" and p.produkt > 0 then
				mapa[p.produkt] = p
			end
		end
	end
	return mapa
end
local PRZEPUSTKI = wczytaj()

local function zdarzenie(): RemoteEvent?
	local e = RS:FindFirstChild("SklepRobuxZdarzenie")
	return if e and e:IsA("RemoteEvent") then e else nil
end

-- jedyne miejsce, które daje korzyść karnetu (idempotentne)
local function nadaj(gracz: Player, numer: number, zakup: boolean): boolean
	local p = PRZEPUSTKI[numer]
	if not p or not gracz.Parent then
		return false
	end
	local juz = gracz:GetAttribute(p.atrybut) == true
	gracz:SetAttribute(p.atrybut, true)
	if zakup and not juz then
		print(string.format("%skarnet %s przyznany po zakupie", P, p.id))
		-- set klasy (pole `przedmioty`, D-333): „przyznano” wysyła src/server/SklepRobux dopiero, gdy części są w plecaku
		local e = if p.przedmioty == nil then zdarzenie() else nil
		if e then
			e:FireClient(gracz, "przyznano", p.id)
		end
	end
	return true
end

local function sprawdzJeden(gracz: Player, numer: number)
	for proba = 0, #PONOWIENIA do
		if not gracz.Parent then
			return
		end
		local ok, ma = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, gracz.UserId, numer)
		if ok then
			if ma == true then
				nadaj(gracz, numer, false)
			end
			return
		end
		warn(P .. "UserOwnsGamePassAsync (" .. tostring(numer) .. "): " .. tostring(ma))
		local czekaj = PONOWIENIA[proba + 1]
		if not czekaj then
			return
		end
		task.wait(czekaj)
	end
end

-- Karol 23.12.2026 (zadanie: regresja): konto twórcy ma wszystkie karnety, więc próby gry dostawały 2X EXP, VIP
-- i STARTER PACK, a sprawdzają zwykłego gracza. W Studio, gdy trwa próba (znacznik z tools/zapis_prob.py), karnetów
-- z konta nie sprawdzamy; haczyk ProbaPrzepustki i atrybuty ustawione przez próbę działają jak dotąd. W grze bez zmian.
local function probaGry(): boolean
	if not RunService:IsStudio() then
		return false
	end
	local k = workspace:FindFirstChild("StanGracza")
	local d = k and k:GetAttribute("ZapisProbaDo")
	return type(d) == "number" and d > os.time()
end

local function sprawdz(gracz: Player)
	if probaGry() then
		return
	end
	for numer in PRZEPUSTKI do
		task.spawn(sprawdzJeden, gracz, numer)
	end
end

MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(gracz: Player, numer: number, kupil: boolean)
	local p = PRZEPUSTKI[numer]
	if not p then
		return
	end
	if kupil then
		nadaj(gracz, numer, true)
	elseif gracz:GetAttribute(p.atrybut) ~= true then
		-- okno zamknięte bez zakupu, a karnetu nie ma: gracz mógł go już mieć („You already own this item”), tylko
		-- sprawdzenie przy wejściu nie odpowiedziało — sprawdzamy jeszcze raz
		task.spawn(sprawdzJeden, gracz, numer)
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

-- haczyk próby (tylko Studio): zakup karnetu tą samą ścieżką co PromptGamePassPurchaseFinished
if RunService:IsStudio() then
	local folder = ServerStorage:FindFirstChild("SklepRobux")
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "SklepRobux"
		folder.Parent = ServerStorage
	end
	local f = folder:FindFirstChild("ProbaPrzepustki") or Instance.new("BindableFunction")
	f.Name = "ProbaPrzepustki"
	f.Parent = folder
	;(f :: BindableFunction).OnInvoke = function(gracz: any, numer: any)
		if typeof(gracz) ~= "Instance" or not gracz:IsA("Player") or type(numer) ~= "number" then
			return false
		end
		return nadaj(gracz, numer, true)
	end
end
