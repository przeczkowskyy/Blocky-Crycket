--!nonstrict
-- Zakupy za Robuxy na udawanym Roblox: każdy paragon daje nagrodę dokładnie raz, a oszust nie dostaje nic. Uruchamia go sklep.py.
local DANE, RACH = require("../gra/wspolne/Dane"), require("../gra/wspolne/Rachunki")
local prawdziwy = os
local zegar = 0
local os = { clock = function() return zegar end, time = prawdziwy.time }
local czekaja = {} -- co ma się stać po chwili
local task = { wait = function(s) zegar += s; for i = #czekaja, 1, -1 do if czekaja[i][1] <= zegar then local f = czekaja[i][2]; table.remove(czekaja, i); f() end end; return s end }
local warn = function(...) end
local Enum = { ProductPurchaseDecision = { NotProcessedYet = "nie", PurchaseGranted = "tak" } }
local naKarnet, okna, karnetyRoblox, gracze = nil, {}, {}, {}
local MS = {
	PromptGamePassPurchaseFinished = { Connect = function(_, f) naKarnet = f end },
	PromptGamePassPurchase = function(_, _, nr) table.insert(okna, nr) end,
	PromptProductPurchase = function(_, _, nr) table.insert(okna, nr) end,
	UserOwnsGamePassAsync = function(_, uid, nr) return karnetyRoblox[uid .. ":" .. nr] == true end,
}
local USLUGI = {
	MarketplaceService = MS,
	RunService = { IsStudio = function() return false end },
	ReplicatedStorage = { WaitForChild = function() return { WaitForChild = function(_, n) return if n == "Dane" then DANE else RACH end } end },
	Players = { GetPlayerByUserId = function(_, id) for p in gracze do if p.UserId == id then return p end end; return nil end },
}
local game = { GetService = function(_, n) return USLUGI[n] end }
local zapisDziala, zapisow = true, 0
local script = { Parent = { Zapis = { zapisz = function() zapisow += 1; return zapisDziala end } } }
local function require(x) return x end

local function modul()
--@SKLEP@
end
local K = modul()

-- udawana gra: liczy, co dała
local dane = {}
local function licz(k, n) dane[k] = (dane[k] or 0) + n end
local G = { gracze = {} }
function G.najPudlo() return 3 end
function G.wygrana() return 100 end
function G.dajPudlo(pr, nr, ile) licz("pudla", ile) end
function G.dajRybki(pr, ile) pr.rybki += ile; licz("rybki", ile); return ile end
function G.losuj(g, nr, ile, szczescie) licz("losowan", ile); return { ile = ile } end
function G.wlaczSzczescieSerwera(minut) licz("serwer", minut) end
local wiesci = 0
K.start(G, { FireClient = function() wiesci += 1 end })

local zle, ile = 0, 0
local function spr(co, warunek) ile += 1; if not warunek then zle += 1; print("ŹLE: " .. co) end end
local uid = 0
local function gracz(o)
	uid += 1
	local p = { UserId = uid, Parent = true, DisplayName = "x" }
	gracze[p] = true
	local pr = RACH.nowyProfil()
	RACH.nowaOferta(pr, 100 + uid)
	local g = { plr = p, uid = uid, pr = pr, zapis = true, losowaniaOk = true }
	if o then for k, v in o do g[k] = v end end
	if not (o and o.pozniej) then G.gracze[p] = g end
	return p, g
end
local function paragon(p, nr, id) return MS.ProcessReceipt({ PlayerId = p.UserId, ProductId = nr, PurchaseId = id }) end
local function produkt(id) for _, x in DANE.produkty do if x.id == id then return x.nr end end; return nil end

-- numery z Roblox: każdy inny i żaden pusty
local byl = {}
for _, l in { DANE.karnety, DANE.produkty } do for _, x in l do spr("numer " .. x.id, x.nr > 0 and not byl[x.nr]); byl[x.nr] = true end end
-- każdy produkt: raz daje, a ten sam paragon drugi raz nie daje nic
for _, x in DANE.produkty do
	dane = {}
	local p, g = gracz()
	local w0 = wiesci
	spr(x.id .. " przyjęty", paragon(p, x.nr, "a") == "tak")
	local po = {}
	for k, v in dane do po[k] = v end
	local kotow = 0
	for _, n in g.pr.koty do kotow += n end
	spr(x.id .. " coś dał", next(dane) ~= nil or kotow > 0)
	spr(x.id .. " ogłoszony raz", wiesci == w0 + 1)
	spr(x.id .. " drugi raz ten sam", paragon(p, x.nr, "a") == "tak")
	for k, v in dane do spr(x.id .. " nie dał dwa razy " .. k, po[k] == v) end
	local kotow2 = 0
	for _, n in g.pr.koty do kotow2 += n end
	spr(x.id .. " nie dał drugiego kota", kotow == kotow2)
	spr(x.id .. " bez drugiego ogłoszenia", wiesci == w0 + 1)
	-- nowy zakup to nowa nagroda
	paragon(p, x.nr, "b")
	spr(x.id .. " drugi zakup też działa", wiesci == w0 + 2)
end
-- zapis padł: Roblox ma przysłać paragon jeszcze raz, a nagroda i tak jest jedna
do
	dane = {}
	local p = gracz()
	zapisDziala = false
	spr("bez zapisu paragon czeka", paragon(p, produkt("rybkiM"), "c") == "nie")
	zapisDziala = true
	spr("po naprawie przyjęty", paragon(p, produkt("rybkiM"), "c") == "tak")
	spr("rybki raz", dane.rybki == 2500)
end
-- nieznany produkt, gracz wyszedł, gra bez zapisu
do
	local p, g = gracz()
	spr("nieznany produkt", paragon(p, 123, "d") == "nie")
	spr("gracza nie ma", MS.ProcessReceipt({ PlayerId = 999999, ProductId = produkt("rybkiM"), PurchaseId = "e" }) == "nie")
	g.zapis = nil
	local t = zegar
	spr("bez zapisu nie bierzemy pieniędzy", paragon(p, produkt("rybkiM"), "f") == "nie")
	spr("czeka najwyżej 40 s", zegar - t <= 41)
end
-- zakup ze strony Roblox: paragon przychodzi przed wczytaniem postępu
do
	dane = {}
	local p, g = gracz({ pozniej = true })
	table.insert(czekaja, { zegar + 6, function() G.gracze[p] = g end })
	spr("poczekał na postęp", paragon(p, produkt("rybkiD"), "g") == "tak" and dane.rybki == 12000)
end
-- karnet: samo zdarzenie nie wystarcza
do
	local p, g = gracz()
	local x = DANE.karnety[1]
	naKarnet(p, x.nr, true)
	spr("podrobiony karnet odrzucony", not g.pr.karnety[x.id])
	naKarnet(p, x.nr, false)
	spr("anulowany karnet", not g.pr.karnety[x.id])
	karnetyRoblox[p.UserId .. ":" .. x.nr] = true
	naKarnet(p, x.nr, true)
	spr("kupiony karnet działa", g.pr.karnety[x.id] == true)
	spr("drugi raz nie sprzedajemy", K.kup(G, g, x.id).mam)
	g.pr.karnety = {}
	K.karnety(G, g)
	spr("po powrocie karnet jest", g.pr.karnety[x.id] == true)
	g.tester = true
	K.karnety(G, g)
	spr("twórca gra bez karnetów, póki ich nie włączy", not g.pr.karnety[x.id])
end
-- kraje, w których płatne losowania są zabronione
do
	local _, g = gracz({ losowaniaOk = false })
	for id in K.LOSOWE do spr("ukryte: " .. id, K.kup(G, g, id) == nil) end
	okna = {}
	spr("karnet bez losu dozwolony", K.kup(G, g, "vip") ~= nil and #okna == 1)
end
-- pakiet startowy raz, śmieci od klienta odrzucone
do
	local p, g = gracz()
	paragon(p, produkt("zestaw"), "h")
	spr("pakiet tylko raz", K.kup(G, g, "zestaw").mam)
	spr("śmieci", K.kup(G, g, 5) == nil and K.kup(G, g, "nic") == nil and K.kup(G, g, nil) == nil)
end
print(string.format("sklep: %d sprawdzeń, %s", ile, if zle == 0 then "wszystko dobrze" else zle .. " ŹLE"))
if zle > 0 then error("zakupy") end
