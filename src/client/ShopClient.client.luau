--[[
	ShopClient — okno sklepu (ScreenGui „Shop”, src/gui/Shop.model.json, generator tools/shop_build_gui.py).
	Dwa wyglądy w jednym oknie: sklep z bronią (Blocky za ladą) i sklep magiczny (Crycket za ladą).
	Projekt: B&C/UI/Sklepy i bronie startowe — prompty.md (propozycja).

	LEWA STRONA = kopia okna ekwipunku (Paweł 23.11: „żeby to EQ jakby się kopiowało po prostu do tych sklepów”):
	te same przedmioty w tych samych slotach i na tych samych miejscach plecaka, poziom i pasek doświadczenia,
	znaczek klasy w portrecie. Stan bierzemy ze wspólnego modułu EkwipunekStan (ten sam co EquipmentPanelClient),
	więc każda zmiana w EQ od razu widać w sklepie i odwrotnie. Zakładki WEAPONS / ARMOR / AMULETS / OTHERS
	przełączają stronę plecaka (sklep pokazuje sloty 1–15 strony, czyli trzy górne rzędy plecaka z EQ).

	PRAWA STRONA = towar zbrojmistrza z serwera sklepu Karola (swiat/sklep_proba, D-106): RemoteFunction
	Workspace/SklepProba/Zdalne/Sklep — "oferta" → widok { oferta, zloto, poziom, klasa }, "kup", id, "zaloz", id.
	O cenie, poziomie, klasie i Złocie decyduje serwer (kowal); klient wysyła tylko akcję i id. Sześć slotów
	pokazuje sześć pozycji LOSOWANYCH z oferty przy każdym otwarciu i każdym odświeżeniu (Paweł 26.11 — zamiast
	przewijania stałej listy); oferta przychodzi już przefiltrowana według klasy gracza (kowal Karola), a klient
	dodatkowo odrzuca przedmioty innych klas z katalogu (Shared.IndeksPrzedmioty). Kliknięcie slotu → karta przedmiotu
	z przyciskiem BUY (albo EQUIP dla posiadanego). Przedmioty posiadane trafiają też do EQ (EkwipunekStan.zKowala).
	Sklep magiczny nie ma jeszcze towaru (serwer obsługuje tylko zbrojownię) — tabliczka „COMING SOON”.

	Okno tymczasowe Karola (SklepProba/KlientSklepu) też słucha E przy zbrojowni i chowało to okno (stąd 23.11
	„nie działa”). Bez zmian w jego plikach: wyłączamy u siebie jego chowanie (atrybut ChowajOknoShop = false,
	tylko po stronie klienta — tak przewidział jego README) i zamykamy jego okno jego haczykiem
	Sygnaly/SterowanieKlienta "zamknij".

	Otwieranie: E przy sprzedawcy (OknoMiejsca z pakietu bazaru: zbrojownia, sklep_magiczny) albo kliknięcie /
	dotknięcie sprzedawcy z bliska. Zamyka X, Esc, kliknięcie obok albo odejście od miejsca otwarcia.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")
local RunService = game:GetService("RunService")

local Stan = require(script.Parent:WaitForChild("EkwipunekStan"))
local Podpowiedz = require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu"))

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("Shop")
local panel = gui:WaitForChild("Panel")
local backdrop = gui:WaitForChild("Backdrop")
local panelScale = panel:WaitForChild("UIScale")
local card = panel:WaitForChild("Card")
local plate = panel:WaitForChild("Plate")

local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local ZASIEG_KLIKU = 22 -- studów: sprzedawcę klika się z bliska (jak E)
local ZASIEG_OKNA = 26 -- studów od miejsca otwarcia: dalej okno się zamyka (u Karola 20 od stoiska)
local SLOTY_PLECAKA = 15
local ZAKLADKI = { "Weapons", "Others" } -- Paweł 26.11: jak w oknie ekwipunku (pierwsza strona plecaka)
local KOLOR_ZAKLADKI = Color3.fromRGB(255, 255, 255)
local KOLOR_ZAKLADKI_NIE = Color3.fromRGB(150, 150, 150)
local NAZWY_STOPNI = { start = "STARTER", las = "FOREST", bagno = "SWAMP", dzungla = "JUNGLE" }

local SKLEPY = {
	zbrojownia = { art = "ArtBron", tytul = "WEAPON SHOP", model = "Zbrojmistrz", budynek = "Zbrojownia", towar = true },
	sklep_magiczny = { art = "ArtMagia", tytul = "MAGIC SHOP", model = "Mag", budynek = "SklepMagiczny", towar = false },
}

local function bindable(name: string): BindableEvent
	local e = RS:FindFirstChild(name)
	if not e then
		e = Instance.new("BindableEvent")
		e.Name = name
		e.Parent = RS
	end
	return e :: BindableEvent
end

-- okno zgłasza się pakietowi bazaru: przy E nie pokaże dymku „sklep w budowie”
local okna = bindable("OknoMiejsca")
okna:SetAttribute("zbrojownia", true)
okna:SetAttribute("sklep_magiczny", true)
okna:SetAttribute("enchanter", true) -- miejsce z danych Karola (wygaszenie.sklepMagiczny.oknoMiejsca)

------------------------------------------------------------ serwer sklepu Karola (SklepProba)
local function sklepProba(): Instance?
	return workspace:FindFirstChild("SklepProba")
end

local function zdalneSklepu(): RemoteFunction?
	local k = sklepProba()
	local z = k and k:FindFirstChild("Zdalne")
	local f = z and z:FindFirstChild("Sklep")
	return if f and f:IsA("RemoteFunction") then f else nil
end

-- jego klient nie chowa już naszego okna (atrybut ustawiony tylko u nas, na kopii kontenera po stronie klienta)
task.spawn(function()
	local k = workspace:WaitForChild("SklepProba", 30)
	if k then
		k:SetAttribute("ChowajOknoShop", false)
	end
end)

local function zamknijOknoKarola()
	local k = sklepProba()
	local s = k and k:FindFirstChild("Sygnaly")
	local f = s and s:FindFirstChild("SterowanieKlienta")
	if f and f:IsA("BindableFunction") then
		pcall(function()
			(f :: BindableFunction):Invoke("zamknij")
		end)
	end
end

------------------------------------------------------------ stan okna
local otwarte: string? = nil
local zamykanie = false
local miejsceOtwarcia: Vector3? = nil
local zakladka = "Weapons"
local stronaPlecaka = 0 -- Paweł 26.11: strony plecaka po lewej (po SLOTY_PLECAKA slotów)
local oferta: { any } = {}
local lada: { string } = {} -- id przedmiotów wylosowanych na ladę (do następnego odświeżenia)
local wybrany: any = nil -- wiersz oferty na karcie
local czeka = false
local zloto: number? = nil

------------------------------------------------------------ tabliczka: Złoto albo komunikat
local komunikatDo = 0

-- Paweł 28.11: przy kwocie rybka PRZED liczbą (bez słowa „FISH”). Ikona jest dzieckiem tabliczki; odstęp z lewej
-- (UIPadding) przesuwa napis tak, żeby para „rybka + liczba” stała na środku tabliczki. Komunikaty: bez rybki, środek.
local rybkaTabliczki = plate:FindFirstChild("FishIcon") :: ImageLabel?
local odstepTabliczki = plate:FindFirstChildOfClass("UIPadding")
local rybkaWidac = false
local function ulozTabliczke()
	if not (rybkaTabliczki and odstepTabliczki) then
		return
	end
	if not rybkaWidac then
		rybkaTabliczki.Visible = false
		odstepTabliczki.PaddingLeft = UDim.new(0, 0)
		plate.TextXAlignment = Enum.TextXAlignment.Center
		return
	end
	local wys = plate.AbsoluteSize.Y
	local ikona = wys * 1.3 -- Paweł 28.11: rybka mniej więcej tak duża jak cyfry (obrazek ma puste marginesy)
	local przerwa = wys * 0.04
	local razem = ikona + przerwa + plate.TextBounds.X
	local lewo = math.max(0, (plate.AbsoluteSize.X - razem) / 2 + ikona + przerwa)
	-- UIPadding liczymy w ułamku szerokości tabliczki: okno ma UIScale, więc piksele ekranu ≠ piksele układu
	odstepTabliczki.PaddingLeft = UDim.new(lewo / math.max(1, plate.AbsoluteSize.X), 0)
	plate.TextXAlignment = Enum.TextXAlignment.Left
	local tresc = math.max(1, plate.AbsoluteSize.X - lewo) -- szerokość pola napisu po odjęciu odstępu
	rybkaTabliczki.Size = UDim2.new(ikona / tresc, 0, 1.3, 0)
	rybkaTabliczki.Position = UDim2.new(-(ikona + przerwa) / tresc, 0, 0.5, 0)
	rybkaTabliczki.Visible = true
end
function ustawRybkeTabliczki(widac: boolean)
	rybkaWidac = widac
	ulozTabliczke()
	task.defer(ulozTabliczke) -- po przeliczeniu szerokości nowego napisu
end
plate:GetPropertyChangedSignal("TextBounds"):Connect(ulozTabliczke)
plate:GetPropertyChangedSignal("AbsoluteSize"):Connect(ulozTabliczke)
local function rysujTabliczke()
	if os.clock() < komunikatDo then
		return
	end
	local s = otwarte and SKLEPY[otwarte]
	if s and not s.towar then
		plate.Text = "COMING SOON"
	elseif zloto then
		plate.Text = tostring(zloto) -- Paweł 28.11: sama liczba, rybka stoi przed nią (ustawRybkeTabliczki)
	else
		plate.Text = "NEW GOODS"
	end
	plate.TextColor3 = Color3.fromRGB(252, 227, 176)
	ustawRybkeTabliczki(zloto ~= nil and not (s and not s.towar))
end

local function komunikat(tekst: string, blad: boolean)
	plate.Text = tekst
	plate.TextColor3 = if blad then Color3.fromRGB(255, 120, 100) else Color3.fromRGB(140, 232, 101)
	komunikatDo = os.clock() + 2.6
	task.delay(2.7, rysujTabliczke)
end

------------------------------------------------------------ lewa strona: kopia EQ
local equipFolder = panel:WaitForChild("EquipSlots")
local bagFolder = panel:WaitForChild("BackpackGrid")

local function rysujEkwipunek()
	for _, s in ipairs(equipFolder:GetChildren()) do
		if s:IsA("GuiButton") then
			local id = Stan.equip[s.Name]
			Stan.rysujIkone(s:WaitForChild("Icon"), id)
			local cover = s:FindFirstChild("Cover")
			if cover then
				cover.Visible = id ~= nil
			end
		end
	end
	local page = Stan.bag[zakladka]
	local stron = math.max(1, math.ceil(Stan.ROZMIAR_PLECAKA / SLOTY_PLECAKA))
	stronaPlecaka = stronaPlecaka % stron
	for i = 1, SLOTY_PLECAKA do
		local s = bagFolder:FindFirstChild(string.format("BagSlot%02d", i))
		if s then
			Stan.rysujIkone(s:WaitForChild("Icon"), page[i + stronaPlecaka * SLOTY_PLECAKA])
		end
	end
	local strony = panel:FindFirstChild("Pages")
	local napis = strony and strony:FindFirstChild("PageLabel") and strony.PageLabel:FindFirstChild("Text")
	if napis then
		napis.Text = string.format("%d / %d", stronaPlecaka + 1, stron)
	end
	for _, nazwa in ipairs(ZAKLADKI) do
		local t = panel.Tabs:FindFirstChild("Tab" .. nazwa)
		if t and t:IsA("ImageButton") then
			t.ImageColor3 = if nazwa == zakladka then KOLOR_ZAKLADKI else KOLOR_ZAKLADKI_NIE
			local l = t:FindFirstChild("Label") :: TextLabel?
			if l then
				l.TextColor3 = if nazwa == zakladka then KOLOR_ZAKLADKI else KOLOR_ZAKLADKI_NIE
			end
		end
	end
end
Stan.Zmiana.Event:Connect(function()
	if gui.Enabled then
		rysujEkwipunek()
	end
end)

local fill = panel:WaitForChild("ExpBar"):WaitForChild("Fill")
local function rysujPoziom()
	panel.Level.Text = "LV " .. tostring(player:GetAttribute("Level") or 1)
	local xp = player:GetAttribute("XP") or 0
	local maxXp = math.max(player:GetAttribute("XPMax") or 100, 1)
	fill.Size = UDim2.fromScale(math.clamp(xp / maxXp, 0, 1), 1)
	local ok, ClassData = pcall(function()
		return require(RS:WaitForChild("Shared"):WaitForChild("ClassData"))
	end)
	local ok2, Icons = pcall(function()
		return require(RS:WaitForChild("Shared"):WaitForChild("ClassSelectIcons"))
	end)
	local c = ok and ok2 and ClassData.byId(player:GetAttribute("Class") or "")
	panel.ClassEmblem.Image = c and Icons[c.emblem] or ""
end
-- portret rasy w ramce bohatera (Paweł 23.11); emblemat klasy tylko wtedy, gdy portretu nie ma
pcall(function()
	-- ramka z portretem rasy w miejscu starej ramki bohatera (wymazanej z grafiki sklepu w tools/sklep_okno.py)
	panel.ExpBar.BackgroundTransparency = 1
	for _, d in ipairs(panel.ExpBar:GetDescendants()) do
		if d:IsA("UICorner") then
			d.CornerRadius = UDim.new(0.25, 0) -- jak w EQ: końce lekko zaokrąglone
		end
	end
	local c0 = panel.ExpBar:FindFirstChildOfClass("UICorner")
	if c0 then
		c0.CornerRadius = UDim.new(0.25, 0) -- jak w EQ: końce lekko zaokrąglone
	end
	local granica = panel.Level:FindFirstChildOfClass("UITextSizeConstraint")
	if granica then
		granica.MaxTextSize = 60 -- napis skaluje się do wysokości paska jak w EQ
	end
	require(RS:WaitForChild("Shared"):WaitForChild("RacePortraitUI")).attach({
		rodzic = panel,
		prostokat = { 0.1908, 0.1959, 0.1629, 0.2419 }, -- px 916–1698 × 702–1569 z 4800 × 3584
		zindex = 2,
		nad = { panel.ExpBar, panel.Level, panel.ClassEmblem },
		-- pasek i „LV” w torze ramki WYBRANEJ rasy — wymiary z Figmy (Shared.RacePortraits.Tor), jak w EQ
		pasek = {
			{ obj = panel.ExpBar, ramka = { 0.1908, 0.1959, 0.1629, 0.2419 } },
			{ obj = panel.Level, ramka = { 0.1908, 0.1959, 0.1629, 0.2419 }, wnetrze = { 0.03, 0.2, 0.94, 0.75 } },
		},
		zastepstwo = panel.ClassEmblem,
	})
end)
for _, a in ipairs({ "Level", "XP", "XPMax", "Class" }) do
	player:GetAttributeChangedSignal(a):Connect(function()
		if gui.Enabled then
			rysujPoziom()
		end
	end)
end

------------------------------------------------------------ prawa strona: towar
local KOLEJNOSC_STANU = { kup = 1, za_drogie = 2, za_niski_poziom = 3, masz = 4, zalozone = 5 }

-- Paweł 29.11 (D-182: „żeby tych starych itemów w ogóle nie było, tylko same te nowe”, „ikonki 2D, a nie 3D”):
-- nowe przedmioty mają wpis z ikoną 2D w Shared.Items (bronie puli Karola i zbroje zestawów z Shared.StrojeKota).
-- Gdy oferta klasy gracza zawiera nowe zbroje, lada pokazuje TYLKO nowe przedmioty; stary katalog (rendery 3D)
-- zostaje w danych serwera, ale gracz go nie widzi. Klasa bez nowych zbroi (dziś Wojownik) widzi sklep jak dotąd.
local okNowe, ItemsNowe = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("Items"))
end)
local function nowyPrzedmiot(id: any): boolean
	return okNowe and type(id) == "string" and (ItemsNowe :: any)[id] ~= nil
end
local function klasaMaNoweZbroje(): boolean
	for _, w in ipairs(oferta) do
		if type(w) == "table" and w.slot ~= "Weapon" and nowyPrzedmiot(w.id) then
			return true
		end
	end
	return false
end

local function towarNaLadzie(): { any }
	local s = otwarte and SKLEPY[otwarte]
	if not (s and s.towar) then
		return {}
	end
	local lista = {}
	local tylkoNowe = klasaMaNoweZbroje()
	for _, w in ipairs(oferta) do
		if type(w) == "table" and type(w.id) == "string" and (w.cena or 0) > 0 and (not tylkoNowe or nowyPrzedmiot(w.id)) then
			table.insert(lista, w)
		end
	end
	table.sort(lista, function(a, b)
		local ka, kb = KOLEJNOSC_STANU[a.stan] or 9, KOLEJNOSC_STANU[b.stan] or 9
		if ka ~= kb then
			return ka < kb
		end
		if (a.nrStopnia or 0) ~= (b.nrStopnia or 0) then
			return (a.nrStopnia or 0) < (b.nrStopnia or 0)
		end
		return (a.cena or 0) < (b.cena or 0)
	end)
	return lista
end

local function definicjaTowaru(w: any)
	local okIk, Ikony = pcall(function()
		return require(RS:WaitForChild("Shared"):WaitForChild("IkonyPrzedmiotow"))
	end)
	return {
		name = if nowyPrzedmiot(w.id) then tostring((ItemsNowe :: any)[w.id].name) else tostring(w.nazwa or w.id),
		slot = w.slot,
		category = Stan.kategoriaSlotu(w.slot or ""),
		icon = (if nowyPrzedmiot(w.id) then (ItemsNowe :: any)[w.id].icon else nil) or (okIk and Ikony[w.id]) or "", -- 2D przed renderem 3D
		kolor = Stan.KOLORY_STOPNI[w.stopien or ""] or Stan.KOLORY_STOPNI.start,
		poziom = tonumber(w.ulepszenie) or 0,
		rzadkosc = if type(w.rzadkosc) == "string" and w.rzadkosc ~= "" then w.rzadkosc else nil, -- ramka rzadkości (5.12)
	}
end

local naLadzie: { any } = {}
local okDane, DaneIndeksu = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("IndeksPrzedmioty"))
end)
local klasyPrzedmiotu: { [string]: { string } } = {}
if okDane and type(DaneIndeksu) == "table" then
	for _, p in ipairs((DaneIndeksu :: any).przedmioty) do
		klasyPrzedmiotu[p.id] = p.klasy
	end
end

local function dlaMojejKlasy(id: string): boolean
	local k = klasyPrzedmiotu[id]
	local moja = Players.LocalPlayer:GetAttribute("Class")
	return k == nil or type(moja) ~= "string" or table.find(k, moja) ~= nil
end

-- Paweł 26.11: towar losowany przy każdym odświeżeniu. Najpierw to, co gracz może kupić albo na co go prawie stać
-- (stan „kup” / „za_drogie”), potem przedmioty na wyższy poziom; posiadane i założone tylko na dopełnienie.
local function losujLade()
	local pule: { { any } } = { {}, {}, {} }
	for _, w in ipairs(towarNaLadzie()) do
		if dlaMojejKlasy(w.id) then
			local nr = if w.stan == "kup" or w.stan == "za_drogie" then 1 elseif w.stan == "za_niski_poziom" then 2 else 3
			table.insert(pule[nr], w)
		end
	end
	lada = {}
	for _, pula in ipairs(pule) do
		for i = #pula, 2, -1 do
			local j = math.random(i)
			pula[i], pula[j] = pula[j], pula[i]
		end
		for _, w in ipairs(pula) do
			if #lada < 6 then
				table.insert(lada, w.id)
			end
		end
	end
	-- na ladzie w kolejności ceny, żeby łatwiej porównać
	local cena: { [string]: number } = {}
	for _, w in ipairs(oferta) do
		if type(w) == "table" and type(w.id) == "string" then
			cena[w.id] = w.cena or 0
		end
	end
	table.sort(lada, function(a, b)
		return (cena[a] or 0) < (cena[b] or 0)
	end)
end

local function rysujTowar()
	local wgId: { [string]: any } = {}
	for _, w in ipairs(towarNaLadzie()) do
		wgId[w.id] = w
	end
	if #lada == 0 then
		losujLade()
	end
	naLadzie = {}
	for i = 1, 6 do
		local slot = panel:FindFirstChild("ShopSlot" .. i)
		if not slot then
			continue
		end
		local w = lada[i] and wgId[lada[i]]
		naLadzie[i] = w
		local icon = slot:WaitForChild("Icon")
		local rybka = slot:FindFirstChild("FishIcon") :: ImageLabel?
		if w then
			-- ten sam rysunek co w EQ (ikona albo kafelek stopnia z nazwą)
			Stan.rysujDefinicje(icon, definicjaTowaru(w) :: any)
			local cenaWidac = not (w.stan == "masz" or w.stan == "zalozone")
			slot.Price.Text = if cenaWidac then tostring(w.cena) else ""
			if rybka then
				rybka.Visible = cenaWidac
			end
			slot.Price.TextColor3 = if w.stan == "za_drogie" then Color3.fromRGB(255, 120, 100) else Color3.fromRGB(255, 214, 90)
			slot.Lock.Text = if w.stan == "za_niski_poziom" then "LV " .. tostring(w.poziom) else ""
			slot.Owned.Text = if w.stan == "zalozone" then "EQUIPPED" elseif w.stan == "masz" then "OWNED" else ""
			icon.ImageTransparency = if w.stan == "za_niski_poziom" then 0.5 else 0
		else
			Stan.rysujIkone(icon, nil)
			slot.Price.Text = ""
			if rybka then
				rybka.Visible = false
			end
			slot.Lock.Text = ""
			slot.Owned.Text = ""
		end
	end
end

------------------------------------------------------------ karta przedmiotu
local function pokazKarte(w: any, zLewej: boolean)
	wybrany = w
	card.ItemName.Text = tostring(w.nazwa or w.name or "?")
	card.Tier.Text = NAZWY_STOPNI[w.stopien or ""] or ""
	card.Tier.TextColor3 = Stan.KOLORY_STOPNI[w.stopien or ""] or Color3.new(1, 1, 1)
	card.Stats.Text = tostring(w.staty or "")
	if (w.ulepszenie or w.poziomUlepszenia or 0) > 0 then
		card.Stats.Text = card.Stats.Text .. "  (+" .. tostring(w.ulepszenie or w.poziomUlepszenia) .. ")"
	end
	card.Req.Text = if w.poziom then "REQUIRES LV " .. tostring(w.poziom) else ""
	card.Req.TextColor3 = if w.stan == "za_niski_poziom" then Color3.fromRGB(255, 120, 100) else Color3.new(1, 1, 1)
	local cenaKarty = w.cena and w.cena > 0 and w.stan ~= "masz" and w.stan ~= "zalozone"
	card.Price.Text = if cenaKarty then tostring(w.cena) else ""
	local rybkaKarty = card:FindFirstChild("FishIcon") :: ImageLabel?
	if rybkaKarty then
		rybkaKarty.Visible = cenaKarty == true
	end
	card.Price.TextColor3 = if w.stan == "za_drogie" then Color3.fromRGB(255, 120, 100) else Color3.fromRGB(255, 214, 90)
	local b = card.BuyButton
	if zLewej or w.stan == "zalozone" then
		b.Visible = false
	else
		b.Visible = true
		local kup = w.stan ~= "masz"
		b.Text = if kup then "BUY" else "EQUIP"
		local mozna = w.stan == "kup" or w.stan == "masz"
		b.BackgroundColor3 = if not mozna
			then Color3.fromRGB(90, 96, 112)
			elseif kup then Color3.fromRGB(63, 155, 85)
			else Color3.fromRGB(62, 123, 224)
	end
	card.Visible = true
end

local function schowajKarte()
	wybrany = nil
	card.Visible = false
end

------------------------------------------------------------ rozmowa z serwerem
local function przyjmij(r: any)
	if type(r) ~= "table" then
		komunikat("SHOP CLOSED", true)
		return
	end
	local widok = r.widok
	if type(widok) == "table" and type(widok.oferta) == "table" then
		oferta = widok.oferta
		zloto = tonumber(widok.zloto)
		Stan.zKowala(oferta)
	end
	if type(r.tekst) == "string" and r.tekst ~= "" then
		komunikat(r.tekst, r.ok ~= true)
	else
		rysujTabliczke()
	end
	if gui.Enabled then
		rysujTowar()
		if wybrany then
			-- odśwież kartę wybranego (stan po kupnie)
			for _, w in ipairs(oferta) do
				if type(w) == "table" and w.id == wybrany.id then
					pokazKarte(w, false)
					break
				end
			end
		end
	end
end

local function prosba(akcja: string, id: string?)
	local f = zdalneSklepu()
	if not f then
		if akcja ~= "oferta" then
			komunikat("SHOP CLOSED", true)
		end
		return
	end
	if czeka then
		return
	end
	czeka = true
	local ok, r = pcall(function()
		return (f :: RemoteFunction):InvokeServer(akcja, id)
	end)
	czeka = false
	if ok then
		przyjmij(r)
	elseif akcja ~= "oferta" then
		komunikat("TRY AGAIN", true)
	end
end

------------------------------------------------------------ otwieranie i zamykanie
local function open(id: string)
	-- 2.12.2026 (D-214): sklep maga zastępuje enchanter — E przy magu otwiera okno enchantera (OknoEnchanteraClient)
	if id == "sklep_magiczny" then
		okna:Fire("enchanter")
		return
	end
	local s = SKLEPY[id]
	if not s then
		return
	end
	otwarte = id
	zamykanie = false
	lada = {} -- nowe otwarcie = nowe losowanie towaru
	schowajKarte()
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	miejsceOtwarcia = root and root.Position or nil
	for _, k in pairs(SKLEPY) do
		panel[k.art].Visible = k == s
		local lata = panel:FindFirstChild("TabErase" .. string.sub(k.art, 4)) -- zamazane stare zakładki z tła (28.11)
		if lata then
			lata.Visible = k == s
		end
		local okladka = panel:FindFirstChild("TabCover" .. string.sub(k.art, 4)) -- krawędź ramki nad zakładkami plecaka
		if okladka then
			okladka.Visible = k == s
		end
	end
	panel.TitleRight.Text = s.tytul
	rysujPoziom()
	rysujEkwipunek()
	rysujTowar()
	rysujTabliczke()
	gui.Enabled = true
	-- Paweł 24.11: okno od razu, bez wjazdu
	backdrop.BackgroundTransparency = 0.45
	panelScale.Scale = 1
	if s.towar then
		-- tymczasowe okno Karola otwiera się na to samo E: zamykamy je (kolejność słuchaczy jest nieustalona)
		task.spawn(function()
			for _ = 1, 4 do
				zamknijOknoKarola()
				task.wait(0.1)
			end
		end)
		task.spawn(prosba, "oferta")
	end
end

local function close()
	if zamykanie or not gui.Enabled then
		return
	end
	zamykanie = true
	otwarte = nil
	schowajKarte()
	TS:Create(backdrop, TweenInfo.new(0.15), { BackgroundTransparency = 1 }):Play()
	local t = TS:Create(panelScale, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.85 })
	t.Completed:Connect(function()
		if zamykanie then
			gui.Enabled = false
		end
	end)
	t:Play()
end

okna.Event:Connect(function(id)
	if typeof(id) == "string" and SKLEPY[id] then
		open(id)
	end
end)

------------------------------------------------------------ przyciski
-- przyciski wypalone w grafice: cień przy najechaniu / wciśnięciu
local function hitButton(btn: GuiButton, onClick: () -> ())
	local shade = Instance.new("Frame")
	shade.Name = "Shade"
	shade.Size = UDim2.fromScale(1, 1)
	shade.BackgroundColor3 = Color3.new(0, 0, 0)
	shade.BackgroundTransparency = 1
	shade.BorderSizePixel = 0
	shade.ZIndex = btn.ZIndex + 5
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.2, 0)
	c.Parent = shade
	shade.Parent = btn
	btn.MouseEnter:Connect(function()
		TS:Create(shade, QUICK, { BackgroundTransparency = 0.85 }):Play()
	end)
	btn.MouseLeave:Connect(function()
		TS:Create(shade, QUICK, { BackgroundTransparency = 1 }):Play()
	end)
	btn.MouseButton1Down:Connect(function()
		TS:Create(shade, QUICK, { BackgroundTransparency = 0.7 }):Play()
	end)
	btn.Activated:Connect(function()
		TS:Create(shade, QUICK, { BackgroundTransparency = 1 }):Play()
		onClick()
	end)
end

hitButton(panel:WaitForChild("CloseButton"), close)
hitButton(panel:WaitForChild("RerollButton"), function()
	losujLade()
	schowajKarte()
	rysujTowar()
end)
for i = 1, 6 do
	local s = panel:FindFirstChild("ShopSlot" .. i)
	if s then
		hitButton(s, function()
			local w = naLadzie[i]
			if w then
				pokazKarte(w, false)
			else
				schowajKarte()
			end
		end)
	end
end
card.BuyButton.Activated:Connect(function()
	local w = wybrany
	if not w then
		return
	end
	if w.stan == "kup" then
		prosba("kup", w.id)
	elseif w.stan == "masz" then
		prosba("zaloz", w.id)
	elseif w.stan == "za_drogie" then
		komunikat("NOT ENOUGH FISH", true)
	elseif w.stan == "za_niski_poziom" then
		komunikat("NEED LV " .. tostring(w.poziom), true)
	end
end)
card.CloseCard.Activated:Connect(schowajKarte)

-- lewa strona: zakładki i podgląd przedmiotu (bez przeciągania — przekłada się w oknie ekwipunku)
for _, nazwa in ipairs(ZAKLADKI) do
	local t = panel.Tabs:FindFirstChild("Tab" .. nazwa)
	if t then
		t.Activated:Connect(function()
			zakladka = nazwa
			stronaPlecaka = 0
			rysujEkwipunek()
		end)
	end
end
local function podgladPrzedmiotu(id: string?)
	local d = Stan.definicja(id)
	if not d then
		schowajKarte()
		return
	end
	pokazKarte({ nazwa = d.name, stopien = d.stopien, poziomUlepszenia = d.poziom, staty = "" }, true)
end
for _, s in ipairs(equipFolder:GetChildren()) do
	if s:IsA("GuiButton") then
		hitButton(s, function()
			podgladPrzedmiotu(Stan.equip[s.Name])
		end)
	end
end
for i = 1, SLOTY_PLECAKA do
	local s = bagFolder:FindFirstChild(string.format("BagSlot%02d", i))
	if s then
		hitButton(s, function()
			podgladPrzedmiotu(Stan.bag[zakladka][i + stronaPlecaka * SLOTY_PLECAKA])
		end)
	end
end

backdrop.Activated:Connect(close)
UIS.InputBegan:Connect(function(input, processed)
	if not processed and gui.Enabled and input.KeyCode == Enum.KeyCode.Escape then
		close()
	end
end)

-- odejście od miejsca otwarcia zamyka okno
local licznik = 0
RunService.Heartbeat:Connect(function(dt)
	if not (gui.Enabled and otwarte and miejsceOtwarcia) then
		return
	end
	licznik += dt
	if licznik < 0.25 then
		return
	end
	licznik = 0
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if root and (root.Position - miejsceOtwarcia).Magnitude > ZASIEG_OKNA then
		close()
	end
end)

-- przedmioty kupione wcześniej (zapis kowala) pojawiają się w EQ od wejścia do gry, nie dopiero po otwarciu sklepu
task.spawn(function()
	while not player:GetAttribute("Class") do
		player:GetAttributeChangedSignal("Class"):Wait()
	end
	local k = workspace:WaitForChild("SklepProba", 30)
	if k and k:WaitForChild("Zdalne", 10) then
		task.wait(2)
		prosba("oferta")
	end
end)

-- agent Pawła, 14.12 (playtest #6: „po kilku walkach goblin dostał szary hełm, a w EQ go nie ma”): łup kowala z walki
-- (i każdy przedmiot dany przez serwer) zakłada się sam w pusty slot przez przymierzalnię — model kota go pokazywał,
-- ale EQ znał przedmioty kowala tylko z oferty pobranej przy wejściu albo przy otwarciu sklepu (sklepy wycofane).
-- Teraz oferta odświeża się, gdy serwer zmieni posiadane przedmioty kowala (KowalDostepne) albo strój klasy
-- (StrojProba_<klasa>) — wtedy EQ pokazuje to samo, co ma na sobie kot.
do
	local zaplanowane = false
	local function odswiezOferte()
		if zaplanowane then
			return
		end
		zaplanowane = true
		task.delay(0.4, function()
			while czeka do
				task.wait(0.2)
			end
			zaplanowane = false
			prosba("oferta")
		end)
	end
	player.AttributeChanged:Connect(function(nazwa)
		-- 22.12: kolejna sztuka tego samego przedmiotu (KowalZapasy) zmienia cenę sprzedaży całego stosu w EQ
		if nazwa == "KowalDostepne" or nazwa == "KowalZapasy" or string.sub(nazwa, 1, 11) == "StrojProba_" then
			odswiezOferte()
		end
	end)
end

------------------------------------------------------------ kliknięcie na sprzedawcę
local function sklepZModelu(inst: Instance?): string?
	local bazar = workspace:FindFirstChild("MiasteczkoBazar")
	if not (inst and bazar) then
		return nil
	end
	for id, s in pairs(SKLEPY) do
		local b = bazar:FindFirstChild(s.budynek)
		local m = b and b:FindFirstChild(s.model)
		if m and inst:IsDescendantOf(m) then
			return id
		end
	end
	return nil
end

local function kliknij(pos: Vector2)
	if gui.Enabled then
		return
	end
	local cam = workspace.CurrentCamera
	local ray = cam:ScreenPointToRay(pos.X, pos.Y) -- pozycja z InputObject jest bez paska u góry
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { player.Character }
	local hitR = workspace:Raycast(ray.Origin, ray.Direction * 200, params)
	local id = hitR and sklepZModelu(hitR.Instance)
	if not id then
		return
	end
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	if root and (root.Position - hitR.Position).Magnitude <= ZASIEG_KLIKU then
		open(id)
	end
end

UIS.InputEnded:Connect(function(input, processed)
	if processed then
		return
	end
	local t = input.UserInputType
	if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
		kliknij(Vector2.new(input.Position.X, input.Position.Y))
	end
end)

------------------------------------------------------------ podpowiedź przy najechaniu i porównanie (Paweł 26.11)
-- Towar: nazwa, rzadkość, statystyki, poziom i cena z rybką. Lewa strona (kopia EQ): to samo bez ceny.
for i = 1, 6 do
	local s = panel:FindFirstChild("ShopSlot" .. i)
	if s and s:IsA("GuiObject") then
		Podpowiedz.podepnij(s, function()
			local w = naLadzie[i]
			if not w then
				return nil
			end
			local cenaW = if w.stan == "masz" or w.stan == "zalozone" then nil else w.cena
			return w.id, { cena = cenaW, ulepszenie = tonumber(w.ulepszenie) or 0, zalozony = w.stan == "zalozone" }
		end)
	end
end
for _, s in ipairs(equipFolder:GetChildren()) do
	if s:IsA("GuiObject") then
		Podpowiedz.podepnij(s, function()
			return Stan.equip[s.Name], { zalozony = true }
		end)
	end
end
for i = 1, SLOTY_PLECAKA do
	local s = bagFolder:FindFirstChild(string.format("BagSlot%02d", i))
	if s and s:IsA("GuiObject") then
		Podpowiedz.podepnij(s, function()
			return Stan.bag[zakladka][i + stronaPlecaka * SLOTY_PLECAKA], nil
		end)
	end
end

local porownaj = panel:FindFirstChild("CompareButton") :: ImageButton?
if porownaj then
	local function pokazStan()
		local on = porownaj:FindFirstChild("On") :: GuiObject?
		if on then
			on.Visible = Podpowiedz.porownanie
		end
	end
	hitButton(porownaj, function()
		Podpowiedz.ustawPorownanie(not Podpowiedz.porownanie)
		komunikat(if Podpowiedz.porownanie then "COMPARE ON" else "COMPARE OFF", false)
	end)
	Podpowiedz.Zmiana.Event:Connect(pokazStan)
	pokazStan()
end

-- strzałki stron plecaka (Paweł 26.11)
local stronyPlecaka = panel:FindFirstChild("Pages")
if stronyPlecaka then
	hitButton(stronyPlecaka:WaitForChild("PrevPage"), function()
		stronaPlecaka -= 1
		rysujEkwipunek()
	end)
	hitButton(stronyPlecaka:WaitForChild("NextPage"), function()
		stronaPlecaka += 1
		rysujEkwipunek()
	end)
end
