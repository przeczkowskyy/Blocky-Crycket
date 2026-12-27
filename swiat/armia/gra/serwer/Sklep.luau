--!nonstrict
-- Sklep za Robuxy: przepustki na zawsze i produkty kupowane wiele razy.
local MarketplaceService = game:GetService("MarketplaceService")
local STUDIO = game:GetService("RunService"):IsStudio()
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, R = require(W:WaitForChild("Dane")), require(W:WaitForChild("Rachunki"))
local Zapis = require(script.Parent.Zapis)
local K = {}
local DAJ = {}
function DAJ.zestaw(G, g)
	-- drugi raz można go kupić tylko poza grą, na stronie Roblox: pudła i rybki należą się także wtedy
	g.pr.zestaw = true
	R.dodaj(g.pr, "bucket", 1)
	G.dajPudlo(g.pr, G.najPudlo(g.pr), 5)
	G.dajRybki(g.pr, math.max(2500, G.wygrana(g.pr) * 8), "IAP")
	if g.pr.ustaw.najlepsze ~= false then g.pr.talia = R.najlepszaTalia(g.pr) end
	return { zestaw = true }
end
function DAJ.pudla3(G, g) return { losowanie = G.losuj(g, G.najPudlo(g.pr), 3, 5) } end
function DAJ.pudla10(G, g) return { losowanie = G.losuj(g, G.najPudlo(g.pr), 10, 5) } end
function DAJ.rybkiM(G, g) return { rybki = G.dajRybki(g.pr, G.wygrana(g.pr) * 25, "IAP") } end
function DAJ.rybkiD(G, g) return { rybki = G.dajRybki(g.pr, G.wygrana(g.pr) * 120, "IAP") } end
function DAJ.serwer(G, g) G.wlaczSzczescieSerwera(15, g.plr.DisplayName); return { serwer = true } end
-- kot dnia: raz dziennie, bez losowania. Paragon może przyjść już po północy, wtedy dajemy innego kota tej samej rzadkości
for rzadkosc, id in D.KOT_DNIA.produkt do
	DAJ[id] = function(G, g)
		local pr = g.pr
		local o = pr.oferta
		if o.kupiony or R.produktOferty(o) ~= id then
			o = { kot = nil, pudlo = 1 }
			for i, s in D.skrzynki do
				for _, q in s.koty do if D.koty[q.kot].rzadkosc == rzadkosc and (o.kot == nil or not pr.ksiega[q.kot .. D.KOT_DNIA.odmiana]) then o = { kot = q.kot, pudlo = i } end end
			end
		else
			o.kupiony = true
		end
		local war = D.KOT_DNIA.odmiana
		local nowy, ile, gw = R.zPudla(pr, o.kot, war)
		if pr.ustaw.najlepsze ~= false then pr.talia = R.najlepszaTalia(pr) else R.poprawTalie(pr) end
		local ks = 0
		for _ in pr.ksiega do ks += 1 end
		return { losowanie = { pudlo = o.pudlo, kupiony = true, ksiega = ks, koty = { { kot = o.kot, war = war, nowy = nowy, ile = ile, gw = gw, szansa = D.koty[o.kot].szansa * D.odmiany[war].szansa } } } }
	end
end

local function znajdz(id)
	for _, x in D.karnety do if x.id == id then return x, true end end
	for _, x in D.produkty do if x.id == id then return x, false end end
	return nil
end
-- rzeczy z losem za Robuxy są ukryte tam, gdzie Roblox tego wymaga
local KOT_ID = {}
for _, id in D.KOT_DNIA.produkt do table.insert(KOT_ID, id) end
K.LOSOWE = { pudla3 = true, pudla10 = true, luck2 = true, serwer = true, rybkiM = true, rybkiD = true, zestaw = true }
function K.kup(G, g, id)
	if type(id) ~= "string" then return nil end
	local x, karnet = znajdz(id)
	if not x or (not g.losowaniaOk and K.LOSOWE[id]) then return nil end
	if karnet and g.pr.karnety[id] then return { mam = true } end
	if id == "zestaw" and g.pr.zestaw then return { mam = true } end
	if table.find(KOT_ID, id) and (g.pr.oferta.kupiony or R.produktOferty(g.pr.oferta) ~= id) then return { mam = true } end
	if x.nr == 0 then return nil end
	if karnet and g.tester then return { tester = true } end
	if karnet then MarketplaceService:PromptGamePassPurchase(g.plr, x.nr) else MarketplaceService:PromptProductPurchase(g.plr, x.nr) end
	return { okno = true }
end
function K.karnety(G, g)
	for _, x in D.karnety do
		if x.nr > 0 then
			local ok, ma = pcall(function() return MarketplaceService:UserOwnsGamePassAsync(g.uid, x.nr) end)
			-- twórca ma wszystkie przepustki z urzędu i grałby w łatwiejszą grę niż gracze, więc włącza je sobie w ustawieniach
			if g.tester then ma = ma and g.pr.testKarnety end
			if ok then g.pr.karnety[x.id] = ma or nil end
		end
	end
end
function K.start(G, Stan)
	MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(plr, nr, kupil)
		local g = G.gracze[plr]
		if not kupil or not g then return end
		-- samemu zdarzeniu nie wierzymy, bo potrafi je wywołać oszust: pytamy Roblox, czy karnet naprawdę jest (w Studio zakup jest udawany)
		local jest = STUDIO
		for _ = 1, 5 do
			if jest then break end
			local ok, ma = pcall(function() return MarketplaceService:UserOwnsGamePassAsync(plr.UserId, nr) end)
			jest = ok and ma
			if not jest then task.wait(1) end
		end
		if not jest or G.gracze[plr] ~= g then return end
		for _, x in D.karnety do
			if x.nr == nr then
				g.pr.karnety[x.id] = true
				g.pelny = true
				Stan:FireClient(plr, { zakup = { karnet = x.id }, zakupId = x.id })
			end
		end
	end)
	-- zakup potwierdzamy dopiero po zapisie; ten sam paragon nigdy nie daje nagrody dwa razy
	MarketplaceService.ProcessReceipt = function(par)
		local plr = game:GetService("Players"):GetPlayerByUserId(par.PlayerId)
		-- zakup ze strony Roblox przychodzi zaraz po wejściu, zanim wczyta się postęp: czekamy, zamiast odsyłać go na następne wejście
		local t0 = os.clock()
		while plr and plr.Parent and not (G.gracze[plr] and (G.gracze[plr].zapis or STUDIO)) and os.clock() - t0 < 40 do task.wait(0.5) end
		local g = plr and G.gracze[plr]
		if not g or not (g.zapis or STUDIO) then return Enum.ProductPurchaseDecision.NotProcessedYet end
		g.pr.paragony = g.pr.paragony or {}
		if not g.pr.paragony[par.PurchaseId] then
			local x
			for _, y in D.produkty do if y.nr == par.ProductId then x = y end end
			if not x then return Enum.ProductPurchaseDecision.NotProcessedYet end
			local ok, w = pcall(DAJ[x.id], G, g)
			if not ok then warn("[sklep]", w); return Enum.ProductPurchaseDecision.NotProcessedYet end
			g.pr.paragony[par.PurchaseId] = os.time()
			g.pelny = true
			Stan:FireClient(plr, { zakup = w or { mam = true }, zakupId = x.id })
		end
		if g.zapis and not Zapis.zapisz(g.uid, g.pr) then return Enum.ProductPurchaseDecision.NotProcessedYet end
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
end
return K
