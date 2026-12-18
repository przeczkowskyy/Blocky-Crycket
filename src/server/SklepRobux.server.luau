--[[
	SklepRobux — zakupy za Robuxy po stronie serwera (Karol 18.12.2026, zadanie: „sklep Robux, tak aby faktycznie już
	można było w nim kupić”; agent Karola). Oferta: src/shared/SklepRobuxDane.

	• Prośba o zakup: ReplicatedStorage/SklepRobuxZdalna (RemoteFunction) — klient podaje TYLKO `id` pozycji:
	    "kup", id → { ok = true } | { ok = false, powod = "nieznana" | "za_szybko" | "masz_juz" | "region" | "profil" }
	  Numer produktu, cenę i to, co gracz dostanie, bierze serwer z SklepRobuxDane; okno zakupu otwiera serwer
	  (PromptGamePassPurchase / PromptProductPurchase).
	    "region" — Diamenty kupują węzły drzewka, wśród nich LUCKY FIND (szansa na dodatkowy składnik = „probability
	    modifier” w zasadach Roblox o płatnych losowaniach). Graczom z PolicyService.ArePaidRandomItemsRestricted (albo
	    gdy usługa nie odpowie) paczek Diamentów nie sprzedajemy — wtedy żaden ich Diament nie jest kupiony za Robuxy.
	    "profil" — profil gracza jeszcze się wczytuje albo gra bez zapisu: Diamentów nie dałoby się bezpiecznie zapisać.
	• Podziękowanie: ReplicatedStorage/SklepRobuxZdarzenie (RemoteEvent, serwer → klient) "przyznano", id, ile.
	• Diamenty: JEDYNY MarketplaceService.ProcessReceipt w grze (sprawdzone 18.12: żaden inny skrypt miejsca go nie
	  ustawia; Telemetria tylko liczy zakup). Idempotentnie, według zasad Roblox:
	    1. gracza nie ma na serwerze → NotProcessedYet (Roblox poda paragon znowu przy jego wejściu);
	    2. nieznany produkt → NotProcessedYet (nic nie przepada, ostrzeżenie w konsoli);
	    3. profil niegotowy (Workspace/StanGracza: StanGraczaWczytany ≠ true albo StanGraczaZapis ≠ "aktywny") →
	       czekamy do 20 s, potem NotProcessedYet;
	    4. PurchaseId już w profilu (pakiet "sklep_robux" w DanePakietu) → bez drugiego przyznania;
	       inaczej Diamenty + PurchaseId w profilu w JEDNYM kroku bez przerwy (jeden rekord zapisu);
	    5. zapis profilu TERAZ (StanGracza/Sygnaly/ZapiszTeraz) — PurchaseGranted dopiero po udanym zapisie; błąd zapisu
	       → NotProcessedYet (Diamenty i PurchaseId zostają w pamięci i pójdą z następnym zapisem; następny paragon
	       znajdzie PurchaseId i nie doda drugi raz).
	  W Studio bez zapisu (próby ze znacznikiem ZapisProbaDo) krok 3 i 5 przepuszcza zakup testowy bez zapisu.
	• Próba w Studio: ServerStorage/SklepRobux/ProbaParagonu (BindableFunction, tylko Studio) — Invoke(paragon) woła ten
	  sam kod co ProcessReceipt i zwraca nazwę decyzji (zakupów testowych narzędzie nie kliknie).
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local RunService = game:GetService("RunService")
local MarketplaceService = game:GetService("MarketplaceService")
local PolicyService = game:GetService("PolicyService")

local Dane = require(RS:WaitForChild("Shared"):WaitForChild("SklepRobuxDane")) :: any
local okT, Telemetria = pcall(function()
	return require(script.Parent:WaitForChild("Telemetria", 10))
end)
if not okT then
	Telemetria = nil
end

local P = "[SklepRobux] "
local PAKIET = "sklep_robux"
local MAKS_PARAGONOW = 100
local ODSTEP_PROSB = 1
local PROFIL_S = 20
local STUDIO = RunService:IsStudio()

------------------------------------------------------------ obiekty
local function obiekt(rodzic: Instance, klasa: string, nazwa: string): any
	local o = rodzic:FindFirstChild(nazwa)
	if not o then
		o = Instance.new(klasa)
		o.Name = nazwa
		o.Parent = rodzic
	end
	return o
end
local zdalna: RemoteFunction = obiekt(RS, "RemoteFunction", "SklepRobuxZdalna")
local zdarzenie: RemoteEvent = obiekt(RS, "RemoteEvent", "SklepRobuxZdarzenie")

-- { [numer Developer Product] = pozycja }
local PRODUKTY: { [number]: any } = {}
for _, s in Dane.Sekcje do
	for _, p in s.pozycje do
		if p.rodzaj == "produkt" and type(p.produkt) == "number" and p.produkt > 0 and type(p.gemy) == "number" then
			PRODUKTY[p.produkt] = p
		end
	end
end

------------------------------------------------------------ stan gracza (Workspace/StanGracza, pakiet Karola)
local function sygnal(nazwa: string): BindableFunction?
	local k = workspace:FindFirstChild("StanGracza")
	if not k or k:GetAttribute("Wygenerowane") ~= true or k:GetAttribute("SerwerStanuGotowy") ~= true then
		return nil
	end
	local sy = k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function wolaj(nazwa: string, ...: any): (boolean, any)
	local f = sygnal(nazwa)
	if not f then
		return false, "brak_sygnalu"
	end
	local args = table.pack(...)
	return pcall(function()
		return (f :: BindableFunction):Invoke(table.unpack(args, 1, args.n))
	end)
end

-- "gotowy" (profil wczytany, zapis aktywny) | "bez_zapisu" (wczytany, ale gra bez zapisu) | "czeka" (wczytuje się)
-- | "brak" (atrybutu StanGraczaWczytany nie ma: serwer stanu bez zapisu — np. próba ze znacznikiem ZapisProbaDo)
local function stanProfilu(gracz: Player): string
	if not sygnal("DanePakietu") then
		return "czeka"
	end
	local w = gracz:GetAttribute("StanGraczaWczytany")
	if w == false then
		return "czeka"
	elseif w == nil then
		return "brak"
	end
	return if gracz:GetAttribute("StanGraczaZapis") == "aktywny" then "gotowy" else "bez_zapisu"
end

-- zakup bez trwałego zapisu tylko w Studio (zakupy testowe, próby bez zapisu)
local function profilPrzyjmie(gracz: Player): boolean
	local s = stanProfilu(gracz)
	return s == "gotowy" or (STUDIO and (s == "bez_zapisu" or s == "brak"))
end

------------------------------------------------------------ PolicyService (płatne losowania)
local polityka: { [Player]: boolean } = {} -- true = wolno sprzedać Diamenty
local function wolnoDiamenty(gracz: Player): boolean
	if polityka[gracz] ~= nil then
		return polityka[gracz]
	end
	local ok, info = pcall(PolicyService.GetPolicyInfoForPlayerAsync, PolicyService, gracz)
	if not ok or type(info) ~= "table" then
		warn(P .. "PolicyService: " .. tostring(info))
		return false -- nie wiadomo: ostrożnie (bez zapamiętania — następna prośba zapyta znowu)
	end
	local wolno = info.ArePaidRandomItemsRestricted ~= true
	polityka[gracz] = wolno
	return wolno
end

------------------------------------------------------------ prośba o zakup (klient podaje tylko id pozycji)
local ostatnio: { [Player]: number } = {}
zdalna.OnServerInvoke = function(gracz: Player, polecenie: any, id: any)
	if polecenie ~= "kup" then
		return { ok = false, powod = "nieznana" }
	end
	local teraz = os.clock()
	if ostatnio[gracz] and teraz - ostatnio[gracz] < ODSTEP_PROSB then
		return { ok = false, powod = "za_szybko" }
	end
	ostatnio[gracz] = teraz
	local p = Dane.pozycja(id)
	if not p or type(p.produkt) ~= "number" or p.produkt <= 0 then
		return { ok = false, powod = "nieznana" }
	end
	if p.rodzaj == "pass" then
		if type(p.atrybut) == "string" and gracz:GetAttribute(p.atrybut) == true then
			return { ok = false, powod = "masz_juz" }
		end
		MarketplaceService:PromptGamePassPurchase(gracz, p.produkt)
		return { ok = true }
	elseif p.rodzaj == "produkt" then
		if not wolnoDiamenty(gracz) then
			return { ok = false, powod = "region" }
		end
		if not profilPrzyjmie(gracz) then
			return { ok = false, powod = "profil" }
		end
		MarketplaceService:PromptProductPurchase(gracz, p.produkt)
		return { ok = true }
	end
	return { ok = false, powod = "nieznana" }
end

------------------------------------------------------------ paragony Developer Products (jedyny ProcessReceipt)
local zajety: { [Player]: boolean } = {}

local function przetworz(info: any): Enum.ProductPurchaseDecision
	if type(info) ~= "table" then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local gracz = Players:GetPlayerByUserId(info.PlayerId)
	if not gracz then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local p = PRODUKTY[info.ProductId]
	if not p then
		warn(P .. "nieznany produkt " .. tostring(info.ProductId) .. " — paragon czeka")
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local idZakupu = tostring(info.PurchaseId or "")
	if idZakupu == "" or #idZakupu > 200 then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	-- 3. profil gotowy (wejście gracza: wczytywanie trwa kilka sekund)
	local t0 = os.clock()
	while gracz.Parent and os.clock() - t0 < PROFIL_S do
		local s = stanProfilu(gracz)
		-- „brak” tuż po wejściu bywa chwilą przed ustawieniem StanGraczaWczytany — czekamy 3 s
		if s ~= "czeka" and not (s == "brak" and os.clock() - t0 < 3) then
			break
		end
		task.wait(0.5)
	end
	if not gracz.Parent or not profilPrzyjmie(gracz) then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	-- jeden paragon gracza naraz (odczyt → dopisanie → zapis)
	local t1 = os.clock()
	while zajety[gracz] and gracz.Parent and os.clock() - t1 < 30 do
		task.wait(0.2)
	end
	if zajety[gracz] or not gracz.Parent then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	zajety[gracz] = true
	local ok, decyzja = pcall(function(): Enum.ProductPurchaseDecision
		-- 4. odczyt pakietu i przyznanie bez przerwy (bez task.wait między odczytem a zapisem w pamięci)
		local okC, pakiet = wolaj("DanePakietu", "czytaj", gracz, PAKIET)
		if not okC then
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end
		pakiet = if type(pakiet) == "table" then pakiet else {}
		local paragony = if type(pakiet.p) == "table" then pakiet.p else {}
		local nowy = paragony[idZakupu] == nil
		if nowy then
			paragony[idZakupu] = os.time()
			-- najwyżej MAKS_PARAGONOW najnowszych (stary, już potwierdzony paragon Roblox nie poda drugi raz)
			local lista = {}
			for k, t in paragony do
				table.insert(lista, { k, if type(t) == "number" then t else 0 })
			end
			if #lista > MAKS_PARAGONOW then
				table.sort(lista, function(a, b)
					return a[2] > b[2]
				end)
				for i = MAKS_PARAGONOW + 1, #lista do
					paragony[lista[i][1]] = nil
				end
			end
			local nowyPakiet = { p = paragony, n = (tonumber(pakiet.n) or 0) + 1, g = (tonumber(pakiet.g) or 0) + p.gemy }
			local okZ, w = wolaj("DanePakietu", "zapisz", gracz, PAKIET, nowyPakiet)
			if not okZ or type(w) ~= "table" or w.ok ~= true then
				warn(P .. "zapis pakietu: " .. tostring(if type(w) == "table" then w.powod else w))
				return Enum.ProductPurchaseDecision.NotProcessedYet
			end
			local gemy = gracz:GetAttribute("Gems")
			gracz:SetAttribute("Gems", (if type(gemy) == "number" then gemy else 0) + p.gemy)
			print(string.format("%s+%d Diamentów (%s)", P, p.gemy, p.id))
		end
		-- 5. trwały zapis przed potwierdzeniem (także dla paragonu już w pamięci — mógł jeszcze nie trafić do zapisu)
		if stanProfilu(gracz) == "gotowy" then
			local okS, w = wolaj("ZapiszTeraz", gracz)
			if not okS or type(w) ~= "table" or w.ok ~= true then
				warn(P .. "zapis po zakupie nie wyszedł (" .. tostring(if type(w) == "table" then w.powod else w)
					.. ") — paragon czeka, Diamenty pójdą z następnym zapisem")
				return Enum.ProductPurchaseDecision.NotProcessedYet
			end
		elseif not STUDIO then
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end
		if nowy then
			if Telemetria and type(Telemetria.zakup) == "function" then
				pcall(Telemetria.zakup, gracz, info.ProductId, info.CurrencySpent, p.nazwa)
			end
			zdarzenie:FireClient(gracz, "przyznano", p.id, p.gemy)
		end
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end)
	zajety[gracz] = nil
	if not ok then
		warn(P .. "paragon: " .. tostring(decyzja))
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	return decyzja
end

MarketplaceService.ProcessReceipt = przetworz

Players.PlayerRemoving:Connect(function(g)
	polityka[g] = nil
	ostatnio[g] = nil
end)

-- haczyk próby (tylko Studio): paragon tą samą ścieżką co ProcessReceipt
if STUDIO then
	local folder = obiekt(ServerStorage, "Folder", "SklepRobux")
	local f: BindableFunction = obiekt(folder, "BindableFunction", "ProbaParagonu")
	f.OnInvoke = function(info: any)
		return przetworz(info).Name
	end
end
