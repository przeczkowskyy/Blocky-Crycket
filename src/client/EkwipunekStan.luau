--!strict
--[[
	EkwipunekStan — wspólny stan ekwipunku gracza po stronie klienta (ModuleScript w StarterPlayerScripts.Client).
	Ten sam stan czytają okno ekwipunku (EquipmentPanelClient) i okno sklepu (ShopClient), więc sklep po lewej
	pokazuje dokładnie to samo co EQ: te same przedmioty w tych samych slotach i na tych samych miejscach plecaka.

	Stan (TEST, jak dotąd — tylko po stronie klienta, bez zapisu):
		Stan.equip[nazwaSlotu]            -- "Slot_Helmet" … "Slot_Weapon" -> id przedmiotu
		Stan.bag[kategoria][numer 1–75]   -- kategorie: Items, Others (Paweł 26.11: 3 strony po 25 slotów)
	Zakładka plecaka jest osobna w każdym oknie. Kto zmienia stan, woła Stan.zmieniono() — wtedy oba okna rysują się od nowa (Stan.Zmiana.Event).

	Przedmioty: Shared.Items (przedmioty testowe i bronie startowe) + przedmioty kowala Karola
	(swiat/kowal_proba, katalog swiat/postacie/sklep_przedmioty.json), które gracz posiada — dopisuje je
	Stan.zKowala(oferta) z oferty sklepu (SklepProba/Zdalne/Sklep "oferta"). Ikony przedmiotów kowala:
	Shared.IkonyPrzedmiotow (puste, dopóki ikony z Blendera nie są wgrane) — bez ikony okna rysują kolorowy
	kafelek stopnia z nazwą.

	Projekt: B&C/UI/Okno ekwipunku.md, B&C/UI/Sklepy i bronie startowe — prompty.md.
]]

local RS = game:GetService("ReplicatedStorage")

local Items = require(RS:WaitForChild("Shared"):WaitForChild("Items"))
local okIkony, Ikony = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("IkonyPrzedmiotow"))
end)
if not okIkony then
	Ikony = {}
end

export type Definicja = {
	name: string,
	slot: string,
	category: string,
	icon: string,
	stopien: string?,
	kolor: Color3?,
	poziom: number?, -- poziom ulepszenia u kowala (+N)
	kowal: boolean?,
	-- egzemplarz wykuty w kuźni (Stan.zKuzni): rzadkość, wylosowane statystyki i id przedmiotu z katalogu
	rzadkosc: string?,
	staty: { [string]: number }?,
	bazaId: string?,
	egz: any?, -- ten sam egzemplarz co w kuźni i u enchantera (zaklęcie nałożone u maga widać od razu w EQ)
	mnoznik: number?, -- łączny mnożnik z ulepszacza kuźni (×2, ×4 …): złote „xN” w slocie i przedrostek nazwy
	-- składnik kuźni z łupu (Stan.zeSkladnikow): stos w zakładce OTHERS, liczba sztuk na kafelku
	ile: number?,
	skladnik: boolean?,
	-- biżuteria z sakiew (Stan.zBizuterii): oceny F…SSS i premie z łączenia duplikatów po id statystyki
	oceny: { [string]: string }?,
	plusy: { [string]: number }?,
	bizuteria: boolean?,
	potwierdz: boolean?, -- sprzedaż wymaga potwierdzenia (serwer: Epic+, zaklęcie, ocena S+, plus biżuterii)
	cena: number?, -- cena sprzedaży w Rybkach od serwera kuźni / biżuterii (D-277, MULTI SELL w EQ); kowal: cenaSprzedazy
	-- Karol 16.12 (D-292): składnik — cena sztuki (sprzedaż całego stosu), id w kuźni, kraina i pozycja (I–V) do dymka
	cenaSztuki: number?,
	skladnikId: string?,
	kraina: string?,
	pozycja: number?,
}

local Stan = {}
-- sloty (nazwa bez „Slot_”), w których kowal ma w stroju przedmiot, a EQ trzyma tam egzemplarz kuźni albo biżuterię
-- (Stan.zKowala) — synchronizacja EQ (KuzniaSerwer) wysyła dla nich strój jeszcze raz i czyści wpis
Stan.strojDoPoprawy = {} :: { [string]: boolean }

-- Okno Candy Sky (D-255, Paweł 8.12.2026): plecak ma cztery zakładki boczne — broń, pancerz, naszyjnik (biżuteria)
-- i torbę na resztę — każda ze STRONY stron po 18 slotów (siatka 6 × 3). Wcześniej (26.11): ITEMS i OTHERS po 25.
-- Układ plecaka żyje tylko u klienta (przedmioty wracają z serwerów kuźni i kowala przy każdym wejściu), więc zmiana
-- kategorii nie dotyka zapisu gracza.
Stan.KATEGORIE = { "Weapons", "Armor", "Jewelry", "Others" }
Stan.NA_STRONE = 18
Stan.STRONY = 3
Stan.ROZMIAR_PLECAKA = Stan.NA_STRONE * Stan.STRONY

Stan.equip = {} :: { [string]: string }
Stan.bag = { Weapons = {}, Armor = {}, Jewelry = {}, Others = {} } :: { [string]: { [number]: string } }

local zmiana = Instance.new("BindableEvent")
Stan.Zmiana = zmiana

-- kolory stopni jak w sklepie Karola (swiat/sklep_proba/ustawienia.json, kolory_stopni)
local KOLORY_STOPNI = {
	start = Color3.fromHex("9AA3B5"),
	las = Color3.fromHex("5FB85A"),
	bagno = Color3.fromHex("4FA39A"),
	dzungla = Color3.fromHex("E0A030"),
	pustynia = Color3.fromHex("F0C45C"), -- Karol 17.12 (zadanie: kuźnia Pustyni)
	gory = Color3.fromHex("6EBEFF"), -- 23.12: Góry otwarte
}
Stan.KOLORY_STOPNI = KOLORY_STOPNI

-- przedmioty kowala, które gracz posiada: id -> definicja
local zKowala: { [string]: Definicja } = {}
-- egzemplarze wykute w kuźni: id egzemplarza -> definicja (Stan.zKuzni)
local wykute: { [string]: Definicja } = {}

-- katalog przedmiotów (slot i kraina) po id — czytany przy pierwszym wykuciu
local katalog: { [string]: any }? = nil
local function katalogPoId(): { [string]: any }
	if not katalog then
		local k: { [string]: any } = {}
		local ok, Dane = pcall(function()
			return require(RS:WaitForChild("Shared"):WaitForChild("IndeksPrzedmioty")) :: any
		end)
		if ok and type(Dane) == "table" then
			for _, p in ipairs(Dane.przedmioty or {}) do
				k[p.id] = p
			end
		end
		katalog = k
	end
	return katalog :: { [string]: any }
end

local skladniki: { [string]: Definicja } = {}
-- biżuteria z sakiew maga (Stan.zBizuterii): uid egzemplarza z serwera biżuterii -> definicja
local bizuteria: { [string]: Definicja } = {}
function Stan.definicja(id: string?): Definicja?
	if id == nil then
		return nil
	end
	local i = (Items :: any)[id]
	if i then
		-- 5.12.2026 (Karol: ramka rzadkości na każdym przedmiocie): wpis Shared.Items (ikona 2D) nie zna rzadkości, a
		-- zasłania przedmiot kowala o tym samym id — rzadkość bierzemy od kowala
		local k = zKowala[id]
		-- Paweł 22.12 (uwaga Karola: „Wszystkie itemy powinny być sprzedawalne”): od kowala także właściciel, cena
		-- sprzedaży i statystyki — bez nich zbroi z łupu z ikoną 2D (np. Bark Jacket) nie dało się sprzedać
		if k then
			local c = table.clone(i)
			c.rzadkosc = i.rzadkosc or k.rzadkosc
			c.kowal, c.cena, c.staty = k.kowal, k.cena, k.staty
			c.poziom, c.stopien = k.poziom, k.stopien
			return c
		end
		return i
	end
	return zKowala[id] or wykute[id] or skladniki[id] or bizuteria[id]
end

--[[
	Paweł 1.12: „wykute przedmioty mają trafiać do ekwipunku gracza”. Kuźnia (dziś atrapa KuzniaAtrapa, docelowo
	serwer Karola) daje egzemplarz { id, nazwa, rzadkosc, statystyki = { { nazwa, wartosc } }, ikona }. Ten sam
	przedmiot może wypaść wiele razy z inną rzadkością i statystykami, więc każdy egzemplarz dostaje własne id
	(„kuznia_<id>_<n>”) i ląduje w plecaku (ITEMS). Slot i kraina z katalogu (Shared.IndeksPrzedmioty).
	Zwraca id egzemplarza albo nil, gdy plecak jest pełny. Tylko po stronie klienta, jak reszta tego stanu (TEST).
]]
-- egzemplarz zniszczony (nieudane ulepszenie w kuźni, 3.12.2026): znika ze slotu albo plecaka i z definicji
function Stan.usunWykuty(uid: string)
	if wykute[uid] then
		Stan.wyjmij(uid)
		wykute[uid] = nil
		Stan.zmieniono()
	end
end

local licznikWykutych = 0
function Stan.zKuzni(egz: any, bezZmiany: boolean?): string?
	if type(egz) ~= "table" or type(egz.id) ~= "string" then
		return nil
	end
	local kat = katalogPoId()[egz.id]
	-- slot z egzemplarza (serwer kuźni go podaje), inaczej z katalogu
	local slot = egz.slot or (if kat then kat.slot else "Weapon")
	local stopien = if kat then kat.stopien else nil
	local staty: { [string]: number } = {}
	if type(egz.staty) == "table" then -- serwer: słownik statystyk egzemplarza
		for k, v in pairs(egz.staty) do
			if type(v) == "number" then
				staty[k] = v
			end
		end
	else
		for _, s in ipairs(egz.statystyki or {}) do
			local k = s.id or s.nazwa
			local v = if type(s.liczba) == "number" then s.liczba else s.wartosc
			if type(k) == "string" and type(v) == "number" then
				staty[k] = (staty[k] or 0) + v
			end
		end
	end
	-- egzemplarz z serwera ma własne uid: ten sam przedmiot wczytany drugi raz tylko odświeża definicję
	local uid = egz.uid
	if type(uid) ~= "string" then
		licznikWykutych += 1
		uid = "kuznia_" .. egz.id .. "_" .. licznikWykutych
	end
	local juzByl = wykute[uid] ~= nil
	-- Paweł 5.12: ulepszony przedmiot ma w EQ to samo oznaczenie co w ulepszaczu (×N) i statystyki po ulepszeniu
	local mnoznik = tonumber(egz.mnoznik) or 1
	wykute[uid] = {
		name = (if mnoznik > 1 then "x" .. mnoznik .. " " else "") .. tostring(egz.nazwa or egz.id),
		mnoznik = mnoznik,
		slot = slot,
		category = Stan.kategoriaSlotu(slot),
		icon = egz.ikona or (Ikony :: any)[egz.id] or (if (Items :: any)[egz.id] then (Items :: any)[egz.id].icon else nil) or "",
		stopien = stopien,
		kolor = KOLORY_STOPNI[stopien or ""] or KOLORY_STOPNI.start,
		poziom = 0,
		rzadkosc = egz.rzadkosc,
		staty = staty,
		bazaId = egz.id,
		egz = egz,
		cena = tonumber(egz.cena), -- cena sprzedaży od serwera (D-277), suma w MULTI SELL
	}
	if not juzByl or Stan.gdzieJest(uid) == nil then
		if not Stan.doPlecaka(uid) then
			if not juzByl then
				wykute[uid] = nil
			end
			return nil
		end
	end
	if not bezZmiany then
		Stan.zmieniono()
	end
	return uid
end

local KATEGORIA_SLOTU: { [string]: string } = {
	Weapon = "Weapons", OffHand = "Weapons",
	Helmet = "Armor", Chest = "Armor", Gloves = "Armor", Boots = "Armor", Belt = "Armor",
	Amulet = "Jewelry", Ring = "Jewelry", Trinket = "Jewelry",
}
function Stan.kategoriaSlotu(slot: string): string
	-- broń i tarcza / hełm, zbroja, rękawice, buty, pas / naszyjnik, pierścień, talizman; reszta do torby
	return KATEGORIA_SLOTU[slot] or "Others"
end

-- zakładka plecaka przedmiotu: według slotu, w który się go zakłada; składniki i rzeczy bez slotu — torba (OTHERS)
function Stan.zakladka(d: Definicja?): string
	if not d or d.category == "Others" then
		return "Others"
	end
	return KATEGORIA_SLOTU[d.slot] or "Others"
end

function Stan.zmieniono()
	zmiana:Fire()
end

--[[
	Rysuje przedmiot w ikonie slotu (ImageLabel „Icon” w slocie EQ albo sklepu). Bez ikony w Roblox: kolorowy
	kafelek stopnia z nazwą (dziecko „Kafelek”). Poziom ulepszenia u kowala > 0: plakietka „+N” (dziecko „Plus”).
]]
local CZCIONKA = Font.new("rbxasset://fonts/families/LuckiestGuy.json")

local function napis(rodzic: Instance, nazwa: string, tekst: string, rozmiar: UDim2, pozycja: UDim2, z: number): TextLabel
	local t = rodzic:FindFirstChild(nazwa) :: TextLabel?
	if not t then
		local n = Instance.new("TextLabel")
		n.Name = nazwa
		n.BackgroundTransparency = 1
		n.FontFace = CZCIONKA
		n.TextScaled = true
		n.TextColor3 = Color3.new(1, 1, 1)
		n.TextWrapped = true
		local s = Instance.new("UIStroke")
		s.Color = Color3.fromRGB(26, 20, 16)
		s.Thickness = 1.5
		s.Parent = n
		n.Parent = rodzic
		t = n
	end
	local l = t :: TextLabel
	l.Text = tekst
	l.Size = rozmiar
	l.Position = pozycja
	l.ZIndex = z
	return l
end

function Stan.rysujIkone(icon: ImageLabel, id: string?)
	Stan.rysujDefinicje(icon, Stan.definicja(id))
end

--[[
	Paweł 1.12: przedmiot w EQ ma ramkę swojej rzadkości (te same grafiki LosRamka<Rzadkość> co kuźnia, D-195) i — gdy
	jest zaklęty — ikonkę zaklęcia w prawym dolnym rogu, jak w oknie enchantera. Ramka jest rodzeństwem ikony w slocie
	(pod ikoną, bo jej wnętrze jest ciemne), dopasowana tak, żeby jej okno pokryło pudełko ikony; ikona idzie o warstwę
	wyżej. Ikonka zaklęcia to dziecko ikony. Przedmioty bez rzadkości (startowe, sklepowe) wyglądają jak dotąd.
]]
local okGrafiki, Grafiki = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("SkillTreeIcons"))
end)
if not okGrafiki then
	Grafiki = {}
end
-- Geometria grafiki ramki 512 × 512 (pomiar 6.12.2026, wszystkie pięć rzadkości): korpus ramki x 14–497, y 33–511
-- (nad korpus wystaje tylko klejnot), wnętrze (okno ikony) x 75–438, y 98–446, klejnot w pasie y 0–140.
local RAMKA = { lewo = 14, prawo = 497, gora = 33, dol = 511, wx0 = 75, wx1 = 438, wy0 = 98, wy1 = 446, pas = 140 }
-- Paweł 6.12 (zrzut): „ramki dalej nie zakrywają całych slotów… zróbmy, żeby były cieńsze, na razie są strasznie
-- grube”. Ramka jest teraz 9-slice: narożniki z ozdobami w skali CIENKOSC, boki rozciągane — KORPUS ramki (bez
-- klejnotu) leży dokładnie na slocie z małym zapasem, więc brzeg slotu nie wystaje z żadnej strony, a obwódka ma
-- ok. 65% dawnej grubości. Klejnot z górnego pasa byłby rozciągnięty, więc górny pas przykrywa gładki pasek ramki,
-- a klejnot jest osobnym obrazkiem w tej samej skali.
local CIENKOSC = 0.65
-- narożnik (px grafiki) i zakres x klejnotu: Epic ma dłuższe zawijasy w rogach, Legendary skrzydła przy klejnocie
local RAMKA_CIECIE: { [string]: { rog: number, kx0: number, kx1: number } } = {
	Common = { rog = 140, kx0 = 206, kx1 = 306 }, Rare = { rog = 140, kx0 = 206, kx1 = 306 },
	Epic = { rog = 156, kx0 = 206, kx1 = 306 }, Legendary = { rog = 140, kx0 = 145, kx1 = 367 },
	Unique = { rog = 140, kx0 = 206, kx1 = 306 },
}

-- układa ramkę i ikonę w slocie według jego bieżącego rozmiaru w pikselach (woła też zmiana rozmiaru slotu)
local function ulozRamke(slot: GuiObject, rm: ImageLabel, icon: ImageLabel)
	local sw, sh = slot.AbsoluteSize.X, slot.AbsoluteSize.Y
	if sw < 4 or sh < 4 then
		return
	end
	local c = RAMKA_CIECIE[rm:GetAttribute("Rzadkosc") :: string] or RAMKA_CIECIE.Common
	-- zapas wokół slotu: plecak 2% (sam przycisk), sloty założonego ekwipunku 11% (tło okna ma tam szerszą drewnianą
	-- obwódkę niż przycisk — Paweł 2.12: „ramka ma zasłaniać naszą normalną w całości”); atrybut slotu nadpisuje
	local K = slot:GetAttribute("RamkaKrawedz")
	if type(K) ~= "number" then
		K = if string.match(slot.Name, "^Slot_") then 1.22 else 1.04
	end
	local zx, zy = (K - 1) / 2 * sw, (K - 1) / 2 * sh
	local R = RAMKA
	local u = CIENKOSC * math.min(sw + 2 * zx, sh + 2 * zy) / (R.prawo - R.lewo) -- px ekranu na px grafiki w narożniku
	local x0, x1 = -zx - R.lewo * u, sw + zx + (512 - R.prawo) * u
	local y0, y1 = -zy - R.gora * u, sh + zy + (512 - R.dol) * u
	rm.AnchorPoint = Vector2.zero
	rm.Position = UDim2.fromScale(x0 / sw, y0 / sh)
	rm.Size = UDim2.fromScale((x1 - x0) / sw, (y1 - y0) / sh)
	rm.SliceCenter = Rect.new(c.rog, R.pas, 512 - c.rog, 512 - R.pas)
	rm.SliceScale = u
	local W, H = x1 - x0, y1 - y0
	local pasek = rm:FindFirstChild("Pasek") :: ImageLabel
	pasek.ImageRectOffset, pasek.ImageRectSize = Vector2.new(c.rog, 0), Vector2.new(4, R.pas)
	pasek.Position = UDim2.fromScale((c.rog * u - 0.5) / W, 0)
	pasek.Size = UDim2.fromScale(1 - (2 * c.rog * u - 1) / W, R.pas * u / H)
	local klejnot = rm:FindFirstChild("Klejnot") :: ImageLabel
	klejnot.ImageRectOffset, klejnot.ImageRectSize = Vector2.new(c.kx0, 0), Vector2.new(c.kx1 - c.kx0, R.pas)
	klejnot.Position = UDim2.fromScale(0.5 + ((c.kx0 + c.kx1) / 2 - 256) * u / W, 0)
	klejnot.Size = UDim2.fromScale((c.kx1 - c.kx0) * u / W, R.pas * u / H)
	-- ikona w oknie ramki (z marginesem), w ułamkach slotu
	local m = 0.03 * math.min(sw, sh)
	local ix0, ix1 = x0 + R.wx0 * u + m, x1 - (512 - R.wx1) * u - m
	local iy0, iy1 = y0 + R.wy0 * u + m, y1 - (512 - R.wy1) * u - m
	icon.AnchorPoint = Vector2.zero
	icon.Position = UDim2.fromScale(ix0 / sw, iy0 / sh)
	icon.Size = UDim2.fromScale((ix1 - ix0) / sw, (iy1 - iy0) / sh)
end

local okKit, Kit = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("CandyKit", 5))
end)

-- slot okna Candy Sky (tools/eq_candy_build_gui.py): „Tlo” = pusty kafelek, „Sylwetka” = podpowiedź, co tu się zakłada,
-- „RamkaRzadkosci” = cienka ramka 9-polowa (D-257). Przedmiot bez rzadkości dostaje ramkę zwykłą (szarą).
local function ramkaCandy(slot: GuiObject, d: Definicja?): boolean
	if not (okKit and type(Kit) == "table" and slot:FindFirstChild("Tlo")) then
		return false
	end
	local rm = slot:FindFirstChild("RamkaRzadkosci")
	if rm and rm:IsA("ImageLabel") then
		local klucz = if d and d.rzadkosc then string.lower(d.rzadkosc) else "common"
		rm.Image = if d then ((Kit :: any).Ramka[klucz] or (Kit :: any).Ramka.common) else ""
		rm.Visible = d ~= nil
	end
	local syl = slot:FindFirstChild("Sylwetka")
	if syl and syl:IsA("GuiObject") then
		syl.Visible = d == nil
	end
	return true
end

local function ramkaIZaklecie(icon: ImageLabel, d: Definicja?)
	local slot = icon.Parent
	if not slot or not slot:IsA("GuiObject") then
		return
	end
	local candy = ramkaCandy(slot, d)
	local bazaZ = icon:GetAttribute("BazowyZIndex")
	if type(bazaZ) ~= "number" then
		bazaZ = icon.ZIndex
		icon:SetAttribute("BazowyZIndex", bazaZ)
	end
	local z0 = bazaZ :: number
	local obraz = if d and d.rzadkosc and not candy then (Grafiki :: any)["LosRamka" .. d.rzadkosc] else nil
	local ramka = slot:FindFirstChild("RamkaRzadkosci") :: ImageLabel?
	if candy then
		icon.ZIndex = z0
	elseif obraz then
		if not ramka then
			local r = Instance.new("ImageLabel")
			r.Name = "RamkaRzadkosci"
			r.BackgroundTransparency = 1
			r.ScaleType = Enum.ScaleType.Slice
			r.Active = false
			for _, nazwa in { "Pasek", "Klejnot" } do
				local k = Instance.new("ImageLabel")
				k.Name = nazwa
				k.BackgroundTransparency, k.BorderSizePixel = 1, 0
				k.ScaleType = Enum.ScaleType.Stretch
				k.AnchorPoint = if nazwa == "Klejnot" then Vector2.new(0.5, 0) else Vector2.zero
				k.Active = false
				k.Parent = r
			end
			-- okno ekwipunku przygasza ramkę przy przeciąganiu (ImageTransparency) — pasek i klejnot idą za nią
			r:GetPropertyChangedSignal("ImageTransparency"):Connect(function()
				for _, k in r:GetChildren() do
					if k:IsA("ImageLabel") then
						k.ImageTransparency = r.ImageTransparency
					end
				end
			end)
			r.Parent = slot
			ramka = r
			-- rozmiar slotu zmienia się z oknem (telefon, obrót) — narożniki ramki są w pikselach, więc układamy od nowa
			slot:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
				local ik = slot:FindFirstChild(icon.Name)
				if r.Visible and ik and ik:IsA("ImageLabel") then
					ulozRamke(slot, r, ik)
				end
			end)
		end
		local rm = ramka :: ImageLabel
		if icon:GetAttribute("BazowaPozycja") == nil then
			icon:SetAttribute("BazowaPozycja", icon.Position)
			icon:SetAttribute("BazowyRozmiar", icon.Size)
			icon:SetAttribute("BazowaKotwica", icon.AnchorPoint)
		end
		rm:SetAttribute("Rzadkosc", (d :: Definicja).rzadkosc)
		rm.Image = obraz
		rm.ZIndex = z0
		rm.Visible = true
		for _, k in rm:GetChildren() do
			if k:IsA("ImageLabel") then
				k.Image = obraz
				k.ZIndex = z0
			end
		end
		icon.ZIndex = z0 + 1
		ulozRamke(slot, rm, icon)
	else
		if ramka then
			ramka.Visible = false
		end
		local poz, roz, kot = icon:GetAttribute("BazowaPozycja"), icon:GetAttribute("BazowyRozmiar"), icon:GetAttribute("BazowaKotwica")
		if typeof(poz) == "UDim2" and typeof(roz) == "UDim2" then
			icon.Position, icon.Size = poz, roz
		end
		if typeof(kot) == "Vector2" then
			icon.AnchorPoint = kot
		end
		icon.ZIndex = z0
	end
	local zakl = if d and d.egz then d.egz.zaklecie else nil
	local zi = icon:FindFirstChild("Zaklecie") :: ImageLabel?
	if zakl and type(zakl) == "table" then
		if not zi then
			local n = Instance.new("ImageLabel")
			n.Name = "Zaklecie"
			n.BackgroundTransparency = 1
			n.ScaleType = Enum.ScaleType.Fit
			n.Position = UDim2.fromScale(0.56, 0.56)
			n.Size = UDim2.fromScale(0.42, 0.42)
			n.Parent = icon
			zi = n
		end
		local zl = zi :: ImageLabel
		zl.Image = (Grafiki :: any)[zakl.ikona or ""] or ""
		zl.ZIndex = icon.ZIndex + 3
		zl.Visible = true
	elseif zi then
		zi.Visible = false
	end
end

-- to samo z gotowej definicji (sklep rysuje tak towar, którego gracz jeszcze nie ma)
-- Paweł 5.12 („nie ma ikonek przedmiotów w ekwipunku”): część danych (składniki kuźni) podaje nazwę grafiki z
-- Shared.SkillTreeIcons („KuzniaSklKielWilka”), a nie numer zasobu — taki napis ImageLabel pokazywał jako pusty obraz
local function obrazIkony(i: string?): string
	if type(i) ~= "string" or i == "" then
		return ""
	end
	if string.find(i, "://", 1, true) then
		return i
	end
	local g = (Grafiki :: any)[i] or (Ikony :: any)[i]
	return if type(g) == "string" then g else ""
end

function Stan.rysujDefinicje(icon: ImageLabel, d: Definicja?)
	ramkaIZaklecie(icon, d)
	local obraz = obrazIkony(d and d.icon)
	icon.Image = obraz
	local kafelek = icon:FindFirstChild("Kafelek") :: Frame?
	local bezIkony = d ~= nil and obraz == ""
	if bezIkony and d then
		if not kafelek then
			local k = Instance.new("Frame")
			k.Name = "Kafelek"
			k.Size = UDim2.fromScale(1, 1)
			k.BorderSizePixel = 0
			local c = Instance.new("UICorner")
			c.CornerRadius = UDim.new(0.18, 0)
			c.Parent = k
			local s = Instance.new("UIStroke")
			s.Color = Color3.fromRGB(26, 20, 16)
			s.Thickness = 2
			s.Parent = k
			k.Parent = icon
			kafelek = k
		end
		local k = kafelek :: Frame
		k.Visible = true
		k.ZIndex = icon.ZIndex
		k.BackgroundColor3 = d.kolor or Color3.fromRGB(154, 163, 181)
		napis(k, "Nazwa", d.name, UDim2.fromScale(0.92, 0.8), UDim2.fromScale(0.04, 0.1), icon.ZIndex + 1)
	elseif kafelek then
		kafelek.Visible = false
	end
	local plus = d and d.poziom and d.poziom > 0
	local p = icon:FindFirstChild("Plus") :: TextLabel?
	if plus and d then
		local l = napis(icon, "Plus", "+" .. tostring(d.poziom), UDim2.fromScale(0.5, 0.34), UDim2.fromScale(0.52, -0.04), icon.ZIndex + 2)
		l.TextColor3 = Color3.fromRGB(255, 214, 90)
		l.TextXAlignment = Enum.TextXAlignment.Right
		l.Visible = true
	elseif p then
		p.Visible = false
	end
	-- ulepszony w kuźni: złote „xN” w prawym górnym rogu (jak w ulepszaczu; prawy dolny róg zajmuje ikonka zaklęcia)
	local mn = icon:FindFirstChild("Mnoznik") :: TextLabel?
	if d and d.mnoznik and d.mnoznik > 1 then
		local l = napis(icon, "Mnoznik", "x" .. tostring(d.mnoznik), UDim2.fromScale(0.62, 0.36), UDim2.fromScale(0.4, -0.04), icon.ZIndex + 3)
		l.TextColor3 = Color3.fromRGB(255, 214, 90)
		l.TextXAlignment = Enum.TextXAlignment.Right
		l.Visible = true
	elseif mn then
		mn.Visible = false
	end
	-- liczba sztuk składnika (stos) w prawym dolnym rogu kafelka
	local ile = icon:FindFirstChild("Ile") :: TextLabel?
	if d and d.ile then
		local l = napis(icon, "Ile", "x" .. tostring(d.ile), UDim2.fromScale(0.72, 0.36), UDim2.fromScale(0.26, 0.64), icon.ZIndex + 2)
		l.TextXAlignment = Enum.TextXAlignment.Right
		l.Visible = true
	elseif ile then
		ile.Visible = false
	end
end

-- odkłada przedmiot na stronę plecaka jego kategorii (preferowany numer slotu albo pierwszy wolny)
function Stan.doPlecaka(id: string, prefer: number?): number?
	local d = Stan.definicja(id)
	if not d then
		return nil
	end
	local page = Stan.bag[Stan.zakladka(d)]
	if prefer and page[prefer] == nil then
		page[prefer] = id
		return prefer
	end
	for i = 1, Stan.ROZMIAR_PLECAKA do
		if page[i] == nil then
			page[i] = id
			return i
		end
	end
	return nil
end

local function gdzieJest(id: string): (string?, string?, number?)
	for slot, v in pairs(Stan.equip) do
		if v == id then
			return "equip", slot, nil
		end
	end
	for kat, page in pairs(Stan.bag) do
		for i, v in pairs(page) do
			if v == id then
				return "bag", kat, i
			end
		end
	end
	return nil
end
Stan.gdzieJest = gdzieJest

local function wyjmij(id: string)
	local gdzie, a, b = gdzieJest(id)
	if gdzie == "equip" and a then
		Stan.equip[a] = nil
	elseif gdzie == "bag" and a and b then
		Stan.bag[a][b] = nil
	end
end
Stan.wyjmij = wyjmij

--[[
	Przedmioty kowala z oferty sklepu: wiersz { id, nazwa, slot, stopien, cena, stan, ulepszenie, … },
	stan = kup | za_drogie | za_niski_poziom | masz | zalozone. Posiadane (masz, zalozone) trafiają do ekwipunku:
	założone — do swojego slotu (to, co tam leżało, idzie do plecaka), posiadane — do plecaka swojej kategorii.
	Pomijamy broń z zestawu podstawowego (cena 0): w EQ jest już broń startowa klasy (Shared.Items, Paweł 18.11).
]]
-- statystyki przedmiotu kowala z oferty (słownik { pancerz = 1, Constitution = 2 }); nil = brak (dymek bierze katalog)
local function liczbyZOferty(t: any): { [string]: number }?
	if type(t) ~= "table" then
		return nil
	end
	local w: { [string]: number } = {}
	local jest = false
	for k, v in pairs(t) do
		if type(k) == "string" and type(v) == "number" then
			w[k] = v
			jest = true
		end
	end
	return if jest then w else nil
end

function Stan.zKowala(oferta: { any })
	-- znacznik dla synchronizacji EQ ↔ serwery (KuzniaSerwer): dopóki oferty nie ma, EQ nie zna przedmiotów kowala
	-- i nie wolno z niego zdejmować stroju
	Stan.ofertaWczytana = true
	local zmienione = false
	-- Paweł 30.11 (D-182: „usuń stare przedmioty z ekwipunku, bo tam się na razie pokazują”): gdy klasa gracza ma nowe
	-- zbroje (wpisy z ikoną 2D w Shared.Items), stare przedmioty katalogu na ciało ludzika nie trafiają do okien —
	-- ani do slotów, ani do plecaka; te, które już tam leżą, znikają. Serwer dalej je pamięta (to tylko widok).
	local tylkoNowe = false
	for _, w in ipairs(oferta) do
		if type(w) == "table" and type(w.id) == "string" and w.slot ~= "Weapon" and (Items :: any)[w.id] ~= nil then
			tylkoNowe = true
			break
		end
	end
	for _, w in ipairs(oferta) do
		if type(w) ~= "table" or type(w.id) ~= "string" or type(w.slot) ~= "string" then
			continue
		end
		if tylkoNowe and (Items :: any)[w.id] == nil then
			if gdzieJest(w.id) ~= nil then
				wyjmij(w.id)
				zmienione = true
			end
			zKowala[w.id] = nil
			continue
		end
		local posiada = w.stan == "masz" or w.stan == "zalozone"
		if posiada and w.slot == "Weapon" and (w.cena or 0) == 0 then
			-- broń startowa kowala: w EQ stoi zamiast niej broń startowa z Shared.Items (inne id) — zapamiętujemy
			-- powiązanie, żeby założenie / zdjęcie tej broni w EQ dało się przekazać przymierzalni (Paweł 2.12)
			Stan.bazowaBronKowala = w.id
		end
		if not posiada or (w.slot == "Weapon" and (w.cena or 0) == 0) then
			continue
		end
		local stary = zKowala[w.id]
		local def: Definicja = {
			name = tostring(w.nazwa or w.id),
			slot = w.slot,
			category = Stan.kategoriaSlotu(w.slot),
			icon = (Ikony :: any)[w.id] or "",
			stopien = w.stopien,
			kolor = KOLORY_STOPNI[w.stopien or ""] or KOLORY_STOPNI.start,
			poziom = tonumber(w.ulepszenie) or 0,
			kowal = true,
			rzadkosc = if type(w.rzadkosc) == "string" and w.rzadkosc ~= "" then w.rzadkosc else nil, -- kowal od 5.12
			-- Karol 16.12 (D-292): „nie pokazują się jego staty” i „nie mogę sprzedać” — przedmioty kowala spoza katalogu
			-- okna Index (np. Soup Pot Helmet z łupu walki) biorą statystyki i cenę sprzedaży z oferty kowala
			staty = liczbyZOferty(w.statyLiczby),
			cena = tonumber(w.cenaSprzedazy),
		}
		zKowala[w.id] = def
		if not stary or stary.poziom ~= def.poziom then
			zmienione = true
		end
		local gdzie, a = gdzieJest(w.id)
		local slotEq = "Slot_" .. w.slot
		-- playtest #38 (Paweł 15.12.2026: po ponownym wejściu „zdjęło założone przedmioty i założyło jakieś słabe”):
		-- egzemplarz kuźni albo biżuteria w slocie wygrywa z „zalozone” kowala. Strój przymierzalni (StrojProba_<klasa>)
		-- nie ma zapisu, więc po wejściu kowal zakłada w nim WSZYSTKIE posiadane przedmioty i oferta mówi „zalozone” także
		-- tam, gdzie leży założony egzemplarz kuźni; to samo po łupie kowala w slocie, który w stroju był pusty (zajmował
		-- go egzemplarz). Wypchnięty egzemplarz synchronizacja EQ zdejmowała potem na serwerze kuźni (zapis profilu).
		-- Teraz przedmiot kowala idzie do plecaka, a slot trafia do Stan.strojDoPoprawy — KuzniaSerwer wyśle wtedy
		-- przymierzalni jeszcze raz „zdejmij” dla tego slotu.
		local tam0 = Stan.equip[slotEq]
		if w.stan == "zalozone" and tam0 ~= nil and tam0 ~= w.id and (wykute[tam0] ~= nil or bizuteria[tam0] ~= nil) then
			Stan.strojDoPoprawy[w.slot] = true
			if gdzie == nil then
				Stan.doPlecaka(w.id)
			end
			zmienione = true
		elseif w.stan == "zalozone" then
			if not (gdzie == "equip" and a == slotEq) then
				wyjmij(w.id)
				local tam = Stan.equip[slotEq]
				Stan.equip[slotEq] = w.id
				if tam then
					Stan.doPlecaka(tam)
				end
				zmienione = true
			end
		elseif gdzie == nil then
			Stan.doPlecaka(w.id)
			zmienione = true
		end
	end
	if zmienione then
		Stan.zmieniono()
	end
end

--[[
	Paweł 5.12.2026: składniki do wykuwania, które wypadają z potworów, mają być widać w ekwipunku, w zakładce
	OTHERS. Lista z serwera kuźni (KuzniaSerwer.stan().skladniki: { id, nazwa, ikona, ile }) → jeden kafelek na
	rodzaj składnika z liczbą sztuk. Składnika nie da się założyć (slot „Skladnik” nie pasuje do żadnego slotu).
	Zwraca true, gdy coś się zmieniło (wołający robi wtedy Stan.zmieniono()).
]]
-- ranga składnika (dane kuźni) → rzadkość ramki w EQ; ta sama zamiana co RAMKA_RANGI w oknie kuźni (Paweł 15.12.2026:
-- „itemy z bossa do wykuwania mają common rarity” — składnik ze Strażnika ma ramkę i podpis Legendary, z elity Rare)
local RZADKOSC_RANGI: { [string]: string } = { zwykly = "common", rzadki = "rare", straznik = "legendary" }

-- Karol 16.12 (D-292): sprzedany przedmiot kowala znika z plecaka od razu (kowal sprzedaje go z zapasami)
function Stan.usunKowala(id: string): boolean
	if zKowala[id] == nil then
		return false
	end
	wyjmij(id)
	zKowala[id] = nil
	return true
end

-- Karol 16.12 (D-292): sprzedany stos składnika znika z plecaka od razu (serwer kuźni oddał „skladnik:<id>”)
function Stan.usunSkladnik(id: string): boolean
	if skladniki[id] == nil then
		return false
	end
	wyjmij(id)
	skladniki[id] = nil
	return true
end

function Stan.zeSkladnikow(lista: { any }): boolean
	local zmiana = false
	local sa: { [string]: boolean } = {}
	for _, s in ipairs(lista) do
		if type(s) == "table" and type(s.id) == "string" and type(s.ile) == "number" and s.ile > 0 then
			local id = "skladnik_" .. s.id
			sa[id] = true
			local d = skladniki[id]
			local rz = RZADKOSC_RANGI[tostring(s.ranga)] or "common"
			if not d then
				skladniki[id] = {
					name = tostring(s.nazwa or s.id),
					slot = "Skladnik",
					category = "Others",
					icon = if type(s.ikona) == "string" then s.ikona else "",
					kolor = Color3.fromRGB(120, 170, 110),
					ile = s.ile,
					skladnik = true,
					rzadkosc = rz,
					-- Karol 16.12 (D-292): cena sztuki od serwera kuźni (sprzedaż stosu w EQ), kraina i ranga do dymka
					cenaSztuki = tonumber(s.cena),
					skladnikId = s.id,
					kraina = if type(s.kraina) == "string" then s.kraina else nil,
					pozycja = tonumber(s.pozycja),
				}
				Stan.doPlecaka(id)
				zmiana = true
			else
				if d.ile ~= s.ile then
					d.ile = s.ile
					zmiana = true
				end
				d.cenaSztuki = tonumber(s.cena) or d.cenaSztuki
				if d.rzadkosc ~= rz then
					d.rzadkosc = rz
					zmiana = true
				end
			end
		end
	end
	for id in pairs(skladniki) do
		if not sa[id] then
			wyjmij(id)
			skladniki[id] = nil
			zmiana = true
		end
	end
	return zmiana
end

--[[
	Paweł 12.12.2026: biżuteria z sakiew maga „po zdobyciu ma trafiać do ekwipunku gracza w zakładkę z naszyjnikiem”,
	a jej statystyki mają wyglądać 1:1 jak w przedmiotach (plakietka oceny przed skrótem, ikonka po liczbie). Egzemplarz
	z serwera biżuterii (BizuteriaEkwipunek → RemoteFunction ReplicatedStorage.Bizuteria "stan"):
	{ uid, id, nazwa, typ = Amulet | Ring | Trinket, rzadkosc, kraina, plus, statystyki = { { s = "STR", wartosc, plus, ocena } } }.
	Skróty statystyk przechodzą na id podpowiedzi (Shared.IndeksPrzedmioty.statystyki). staty = wartość razem z premią
	z łączenia (tak liczy walka), plusy = sama premia — podpowiedź pisze ją w nawiasie „12 (+2)”, a kafelek ma „+N”
	(poziom łączenia) w prawym górnym rogu. Zwraca true, gdy definicja jest nowa albo się zmieniła.
]]
local STAT_BIZUTERII: { [string]: string } = {
	STR = "Strength", CON = "Constitution", INT = "Intelligence", DEX = "Dexterity", LUCK = "Luck",
	ARM = "pancerz", DMG = "bron",
}
local okIkBiz, IkonyBiz = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("IkonyBizuterii", 5))
end)

function Stan.zBizuterii(e: any): boolean
	if type(e) ~= "table" or type(e.uid) ~= "string" or type(e.id) ~= "string" then
		return false
	end
	local staty, plusy, oceny = {}, {}, {}
	local podpis = {}
	for _, s in ipairs(e.statystyki or {}) do
		local k = STAT_BIZUTERII[tostring(s.s)]
		if k and type(s.wartosc) == "number" then
			local p = if type(s.plus) == "number" then s.plus else 0
			staty[k] = (staty[k] or 0) + s.wartosc + p
			if p > 0 then
				plusy[k] = (plusy[k] or 0) + p
			end
			if type(s.ocena) == "string" then
				oceny[k] = s.ocena
			end
			table.insert(podpis, k .. "=" .. tostring(s.wartosc) .. "+" .. p .. tostring(s.ocena))
		end
	end
	local r = tostring(e.rzadkosc or "common")
	local rzadkosc = string.upper(string.sub(r, 1, 1)) .. string.lower(string.sub(r, 2))
	local ikona = if okIkBiz and type(IkonyBiz) == "table" and IkonyBiz.Przedmioty then IkonyBiz.Przedmioty[e.id] else nil
	table.sort(podpis)
	local slad = table.concat(podpis, ",") .. "|" .. tostring(e.plus) .. "|" .. rzadkosc .. "|" .. tostring(e.cena) .. "|" .. tostring(e.potwierdz)
	local stary = bizuteria[e.uid]
	bizuteria[e.uid] = {
		name = tostring(e.nazwa or e.id),
		slot = tostring(e.typ or "Amulet"),
		category = "Jewelry",
		icon = if type(ikona) == "string" then ikona else "",
		stopien = e.kraina,
		kolor = KOLORY_STOPNI[e.kraina or ""] or KOLORY_STOPNI.start,
		poziom = tonumber(e.plus) or 0,
		rzadkosc = rzadkosc,
		staty = staty,
		plusy = plusy,
		oceny = oceny,
		bazaId = e.id,
		bizuteria = true,
		cena = tonumber(e.cena), -- cena sprzedaży od serwera (D-277)
		potwierdz = if type(e.potwierdz) == "boolean" then e.potwierdz else nil,
	}
	;(bizuteria[e.uid] :: any).slad = slad
	return stary == nil or (stary :: any).slad ~= slad
end

-- egzemplarz, którego serwer już nie ma (zniknął przy łączeniu albo z zapisu): wypada ze slotu i plecaka
function Stan.usunBizuterie(uid: string): boolean
	if bizuteria[uid] then
		wyjmij(uid)
		bizuteria[uid] = nil
		return true
	end
	return false
end

-- Paweł 23.12.2026: zakładka JEWELRY zawsze ułożona rzadkością od Common do Unique (w rzadkości: naszyjniki, pierścienie,
-- błyskotki, potem nazwą), bez dziur. Zwraca true, gdy coś się przesunęło.
local KOLEJ_RZADKOSCI = { common = 1, rare = 2, epic = 3, legendary = 4, unique = 5 }
local KOLEJ_TYPU = { Amulet = 1, Ring = 2, Trinket = 3 }
function Stan.ulozBizuterie(): boolean
	local page = Stan.bag.Jewelry
	local lista: { any } = {}
	for _, id in pairs(page) do
		local d = Stan.definicja(id)
		table.insert(lista, {
			id = id,
			rz = KOLEJ_RZADKOSCI[string.lower(tostring(d and d.rzadkosc or ""))] or 0,
			typ = KOLEJ_TYPU[d and d.slot or ""] or 9,
			nazwa = d and d.name or "",
		})
	end
	table.sort(lista, function(a, b)
		if a.rz ~= b.rz then
			return a.rz < b.rz
		elseif a.typ ~= b.typ then
			return a.typ < b.typ
		elseif a.nazwa ~= b.nazwa then
			return a.nazwa < b.nazwa
		end
		return a.id < b.id
	end)
	local ruch = false
	for i, e in ipairs(lista) do
		if page[i] ~= e.id then
			ruch = true
		end
	end
	if ruch then
		table.clear(page)
		for i, e in ipairs(lista) do
			page[i] = e.id
		end
	end
	return ruch
end

function Stan.uidyBizuterii(): { string }
	local w = {}
	for uid in pairs(bizuteria) do
		table.insert(w, uid)
	end
	return w
end

return Stan
