--[[
	SkillTreeClient — okno drzewka umiejętności w wersji heksagonalnej (D-204, Paweł 30.11.2026), od 9.12.2026 w stylu
	Candy Sky według makiet 05 i 06 (D-256: białe kafle, kolor gałęzi dopiero po zakupie — wersja 4 kolorów).
	Projekt: B&C/UI/Okno drzewka umiejętności.md; dane: ReplicatedStorage.Shared.SkillTreeData (heksy q, r).

	- Okno buduje ten skrypt (ScreenGui „SkillTree” z src/gui/SkillTree.model.json jest pustą powłoką) z części
	  Shared.CandyKit.Drzewko (tools/drzewko_candy_czesci.py): tło okna w czterech kaflach (rama, żółty baner, panel mapy
	  z siatką heksów), zakładki (żółta = wybrana), licznik Diamentów, X. Panel w pikselach ekranu projektu
	  1920 × 1080, do ekranu gracza skaluje go Shared.CandyOkno.
	- Otwieranie: przycisk „Skills” w HUD (ReplicatedStorage.HUDButtonPressed) i ikonka drzewa w oknie ekwipunku
	  (na niej wykrzyknik „Alert” = gracza stać na jakieś ulepszenie).
	- Karol 22.12.2026 (zadanie: ścieżki klas): zakładki <KLASA> | HERO | PETS i osobno SKILLS. Mapa nie jest już plastrem
	  stykających się heksów: strefy na tabliczkach, między heksami linie z grotami, przy rozwidleniu znak PICK A PATH
	  (moduł MapaDrzewka). Wszystkie heksy widać od razu razem z podpisem, co dają. Ścieżkę klasy (heks `fork`) otwiera
	  okienko „BECOME A …?”; obie można mieć, każdą za swoje Diamenty, a guzik USE THIS PATH na tabliczce przełącza,
	  której heksy stałe działają (zdarzenie SkillTreePath, atrybut SkillPath).
	- Mapa: przeciąganie myszką / palcem, kółko myszy albo szczypanie = zoom.
	  Stany heksa: dostępny (biały kafel z ceną), kupiony częściowo (biały kafel, od dołu ciecz w kolorze strefy),
	  kupiony w całości (kafel w kolorze strefy, MAX), węzeł startowy (złoty, OPEN), jeszcze zamknięty (blady, kłódka;
	  karta mówi, czego brakuje), heks stały ścieżki, która teraz czeka (PAUSED), „SOON” (blady, nie da się kupić).
	- Zamykanie: tylko X (albo ponowne „Skills” w HUD) — kliknięcie tła ani mapy okna nie zamyka.
	- Podpowiedź: karta Candy (ta sama rama co karta przedmiotu) przy heksie po najechaniu (na telefonie po dotknięciu).
	- Ulepszenie: PRZYTRZYMANIE heksa (D-256). Stała liczba Diamentów wylatuje z licznika w oknie i leci łukiem do heksa
	  (każdy pół sekundy); licznik spada po porcji przy każdym wylocie, cena na heksie odlicza w dół, ciecz rośnie
	  i chlapie; na końcu błysk, iskry i nowa cena. Puszczenie przed końcem cofa licznik i spuszcza ciecz.
	  Jedno przytrzymanie = jeden poziom. Zakup: RemoteEvent SkillTreeBuy (serwer sprawdza wszystko).
	- Odblokowana umiejętność albo slot: napis po zakupie kieruje do zakładki SKILLS, a jej pigułka podskakuje.
	- Zakładka SKILLS (D-279, Paweł 15.12.2026; makieta 46 z poprawkami): sloty walki, umiejętności klasy i karta —
	  buduje ją moduł ZakladkaUmiejetnosci (obok tego skryptu) na polu mapy, które wtedy się chowa. Skok „do drzewka”
	  z SKILLS (zamknięty slot, UPGRADE, UNLOCK) przełącza na PLAYER i pokazuje heks węzła (pokazWezel). Na pigułce
	  SKILLS „!”, gdy jest wolny otwarty slot i kupiona, niezałożona umiejętność.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")
local TextService = game:GetService("TextService")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")

local Shared = RS:WaitForChild("Shared")
local Data = require(Shared:WaitForChild("SkillTreeData"))
local Icons = require(Shared:WaitForChild("SkillTreeIcons"))
local buyEvent = RS:WaitForChild("SkillTreeBuy")

local player = Players.LocalPlayer
local pg = player:WaitForChild("PlayerGui")
local gui = pg:WaitForChild("SkillTree")

local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local Mapa = require(script.Parent:WaitForChild("MapaDrzewka")) :: any -- Karol 22.12 (zadanie: ścieżki klas): tabliczki, linie, okienko wyboru
-- zakładka SKILLS (D-279): gdy modułu brak albo się nie wczyta, okno działa dalej z PLAYER | PETS
local okZakladki, ZakladkaUmiejetnosci = pcall(function()
	return require(script.Parent:WaitForChild("ZakladkaUmiejetnosci", 10) :: any)
end)
-- liczby umiejętności i pasywek z danych walki na karcie heksa (D-320); bez modułu karta pokazuje sam opis z drzewka
local okSkille, SkilleDane = pcall(function()
	return require(Shared:WaitForChild("SkilleDane", 10)) :: any
end)
if not okSkille or type(SkilleDane) ~= "table" then
	SkilleDane = {}
end
local okPortrety, Portrety = pcall(function()
	return require(Shared:WaitForChild("RacePortraits", 10)) :: any
end)
local D = Kit.Drzewko
local HEKS = D.Heks
-- ikony węzłów spoza SkillTreeIcons (D-276 B: BIG CATCH = rybka Rybek z menu kołowego Candy, bez nowej grafiki)
local IKONY_KIT = { KitRybka = Kit.Menu and Kit.Menu.Rybka or nil }
local function ikonaWezla(nazwa: string): string
	return Icons[nazwa] or IKONY_KIT[nazwa] or ""
end

------------------------------------------------------------ stałe
local HW = 150 -- szerokość kafla (px projektu mapy)
local HH = HW * HEKS.Obraz[2] / HEKS.Obraz[1]
local R = 0.535 * HW -- promień siatki: środki sąsiadów co 1,5·R w poziomie i √3·R w pionie (makieta 05: wąskie szpary)
local FACE_TOP, FACE_BOT = HEKS.LicoGora, HEKS.LicoDol -- lico kafla (bez dolnej wargi) w ułamkach wysokości
local FACE_CY = (FACE_TOP + FACE_BOT) / 2
local FACE_H = (FACE_BOT - FACE_TOP) * HH
-- agent Pawła, 14.12 (playtest #7.2): ciecz ma sięgać dolnej krawędzi całego kafla, razem z dolną wargą (pod licem, 15,6% wysokości obrazu),
-- a nie tylko dołu lica; warga wchodzi płynnie przy pierwszych 4 px poziomu, żeby pusty heks nie miał koloru na dole
local WARGA = (1 - FACE_BOT) * HH
local function wysCieczy(wys: number): number
	return wys + WARGA * math.clamp(wys / 4, 0, 1)
end
local MAP_W = D.Mapa[3] - D.Mapa[1]
-- szerokość pola mapy w jednostkach projektu: przy zoomie 1,2 kafel ma na ekranie 146 px makiety (jak na makiecie 05)
local DESIGN_W = HW * MAP_W * 1.2 / 146
local COLS = 15 -- słupki cieczy przy napełnianiu (fala)
local COL_W = HW / COLS
-- D-256: stała liczba Diamentów przy każdym zakupie (parametr do zmiany: Paweł mówił „od 10 do 20”, agent 10–12),
-- lot każdego pół sekundy, wyloty co GEM_GAP — ostatni doleci po HOLD_TIME
local GEM_COUNT, GEM_FLIGHT, GEM_GAP = 11, 0.5, 0.05
local HOLD_TIME = (GEM_COUNT - 1) * GEM_GAP + GEM_FLIGHT
local ZOOM_MIN, ZOOM_MAX = 0.55, 1.9
-- Karol 17.12 (zadanie: napisy na telefonie, pytanie 246 a): na telefonie (CandyOkno.telefon()) mapa startuje bliżej
-- (nazwy heksów ok. 9 px zamiast 4,6 px na Galaxy A06), a szczypaniem da się ją powiększyć mocniej (do ok. 14 px)
-- Karol 22.12 (zadanie: przegląd gry na telefonie): start 2 zamiast 1,8 i większe napisy na heksach — nazwa, cena i
-- warunek mają na Galaxy A06 11–12 px (było 6–8 px), a wokół HERO dalej widać cały pierścień sąsiadów
local ZOOM_TEL, ZOOM_MAX_TEL = 1.85, 3 -- Karol 22.12 (ścieżki klas): heksy stoją dalej od siebie, więc start odrobinę dalej niż 2
local NAZWA_TEL, DOL_TEL = 24, 22 -- rozmiar nazwy i ceny oraz dolnego wiersza (OPEN, MAX, LV 20, SWAMP BOSS) na telefonie
local function nazwaTel(nazwa: string): string
	local function szer(t: string): number
		return TextService:GetTextSize(t, NAZWA_TEL, Enum.Font.LuckiestGuy, Vector2.new(1000, 1000)).X
	end
	if szer(nazwa) <= HW * 0.68 then
		return nazwa
	end
	local naj, wynik = math.huge, nazwa
	for i = 2, #nazwa - 1 do
		if string.sub(nazwa, i, i) == " " then
			local a, b = string.sub(nazwa, 1, i - 1), string.sub(nazwa, i + 1)
			local m = math.max(szer(a), szer(b))
			if m < naj then
				naj, wynik = m, a .. "\n" .. b
			end
		end
	end
	return wynik
end
local function zoomMax(): number
	return if CandyOkno.telefon() then ZOOM_MAX_TEL else ZOOM_MAX
end

local INK = Color3.fromRGB(20, 14, 18)
local GOLD = Color3.fromRGB(255, 210, 63)
local GEM_BLUE = Color3.fromRGB(150, 240, 255)
local NO_MONEY = Color3.fromRGB(255, 120, 110)
-- kafel po zakupie w kolorze strefy albo ścieżki (pole `tile` węzła w SkillTreeData); kolor nagłówka karty podpowiedzi
local GALAZ_KOLOR = { Czerwony = Color3.fromRGB(214, 70, 54), Niebieski = Color3.fromRGB(44, 132, 226), Zielony = Color3.fromRGB(58, 168, 72),
	Fioletowy = Color3.fromRGB(158, 92, 226), Zloty = Color3.fromRGB(232, 150, 22), Szary = Color3.fromRGB(128, 138, 152) }
local SOON_TINT = Color3.fromRGB(226, 232, 242)
local ZAMK_TINT = Color3.fromRGB(204, 217, 240) -- kafel jeszcze zamknięty (brakuje poprzedniego heksa albo Strażnika)
local PAUZA_TINT = Color3.fromRGB(176, 184, 200) -- kupiony heks stały ścieżki, która teraz nie jest używana
-- statystyki: te same ikony co w ekwipunku i na kartach przedmiotów (D-256, arkusz StatIkonyArkusz); Karol 16.12
-- (D-292): ostrzejsza kopia arkusza z komórkami 256 px (assets/processed/CandyDrzewko/ostre/StatIkonyArkusz256.png)
local STAT_ARKUSZ = "rbxassetid://116374507776319"
local STAT_KOM = 256
local STAT_KOMORKA = { HexStr = { 0, 0 }, HexCon = { 256, 0 }, HexInt = { 512, 0 }, HexDex = { 768, 0 }, HexLuck = { 0, 256 },
	HexArmor = { 256, 256 } }
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local FONT_MALY = Font.new("rbxasset://fonts/families/FredokaOne.json")
local GRANAT = Color3.fromRGB(38, 58, 100)
local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local POP = TweenInfo.new(0.36, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local SND = { tick = 106984966606682, charge = 94077390731779, boom = 94978851787238, shine = 130378474223829,
	fanfare = 9045751375 }

local currentTab = "Class"
local zoom = 1
local levels: { [string]: number } = {}
local shown: { [string]: boolean } = {}
local recs: { [string]: any } = {} -- id → { g, sc, glow, node, st, fill }
local hoverId: string? = nil

------------------------------------------------------------ pomocnicze
local function new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in pairs(props) do
		(o :: any)[k] = v
	end
	o.Parent = parent
	return o
end

local function label(parent: Instance, s: string, props: { [string]: any }, stroke: number?): TextLabel
	local t = new("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, Text = s, TextColor3 = Color3.new(1, 1, 1),
		TextXAlignment = Enum.TextXAlignment.Center, TextYAlignment = Enum.TextYAlignment.Center, Active = false }, nil)
	for k, v in pairs(props) do
		(t :: any)[k] = v
	end
	new("UIStroke", { Color = INK, Thickness = stroke or 2.5, LineJoinMode = Enum.LineJoinMode.Round }, t)
	t.Parent = parent
	return t
end

local function sound(name: string, volume: number, speed: number?): Sound
	local s = new("Sound", { SoundId = "rbxassetid://" .. SND[name], Volume = volume, PlaybackSpeed = speed or 1 }, SoundService)
	s:Play()
	Debris:AddItem(s, 6)
	return s
end

local function readLevels()
	local ok, t = pcall(HttpService.JSONDecode, HttpService, player:GetAttribute("SkillTree") or "{}")
	levels = (ok and type(t) == "table") and t or {}
end

local function gems(): number
	local g = player:GetAttribute("Gems")
	return typeof(g) == "number" and g or 0
end

local function lvl(id: string): number
	return levels[id] or 0
end

-- "own" kupiony · "open" dostępny · "soon" widoczny, niekupowalny · "lock" jeszcze zamknięty (karta mówi, czego brakuje) ·
-- nil niewidoczny. Karol 22.12: nic nie jest już zakryte „?”
local function stateOf(node): string?
	-- Paweł 5.12: gałąź umiejętności według klasy — węzły innej klasy niewidoczne; D-276 C: węzły schowane (hidden)
	if node.hidden or not Data.forClass(node, player:GetAttribute("Class")) then
		return nil
	end
	if lvl(node.id) >= 1 then
		return "own"
	end
	if Data.isAvailable(node, levels) then
		return node.soon and "soon" or "open"
	end
	return "lock"
end

local function canBuy(node): (boolean, number)
	local l = lvl(node.id)
	if node.soon or node.hidden or l >= node.max or not Data.isAvailable(node, levels)
		or not Data.forClass(node, player:GetAttribute("Class"))
		or not Data.reqMet(node, player) then -- D-287, agent Karola 16.12: dodatkowy warunek węzła
		return false, 0
	end
	local cost = Data.cost(node, l + 1)
	return gems() >= cost, cost
end

------------------------------------------------------------ okno
gui.Enabled = false
gui.IgnoreGuiInset = true
-- Karol 15.12, telefon: okno zostaje w obszarze bezpiecznym, a ściemnienie (Backdrop) wychodzi poza niego do krawędzi
pcall(function()
	(gui :: any).ClipToDeviceSafeArea = false
end)
for _, c in ipairs(gui:GetChildren()) do
	c:Destroy() -- stara zawartość — okno buduje się poniżej
end

local PX0, PY0 = D.Panel[1], D.Panel[2]
local PW, PH = D.Panel[3] - D.Panel[1], D.Panel[4] - D.Panel[2]
-- punkt ekranu makiety 1920 × 1080 -> przesunięcie w panelu
local function P(x: number, y: number): UDim2
	return UDim2.fromOffset(x - PX0, y - PY0)
end

local backdrop = new("TextButton", { Name = "Backdrop", Position = UDim2.fromOffset(-400, -400), Size = UDim2.new(1, 800, 1, 800),
	BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.45, Text = "", AutoButtonColor = false, BorderSizePixel = 0 }, gui)
backdrop:SetAttribute("BezDzwieku", true)
-- uchwyt animacji otwierania (własny UIScale), w nim panel w pikselach projektu z UIScale dopasowania do ekranu
local holder = new("Frame", { Name = "Holder", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, gui)
local animScale = new("UIScale", {}, holder)
local outer = new("Frame", { Name = "Panel", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromOffset(PW, PH), BackgroundTransparency = 1, Active = true }, holder)
new("UIScale", {}, outer)
CandyOkno.dopasuj(outer)
local art = {}
for i = 1, 4 do
	local cx, cy = (i - 1) % 2, (i - 1) // 2
	art[i] = new("ImageLabel", { Name = "Art" .. i, BackgroundTransparency = 1, Image = D.Okno[i], Position = UDim2.fromScale(cx * 0.5, cy * 0.5),
		Size = UDim2.new(0.5, 1, 0.5, 1), ZIndex = 1 }, outer)
end
-- mapa: przycięta do panelu z siatką heksów (CanvasGroup przycina też zaokrąglone rogi)
local content = new("CanvasGroup", { Name = "Content", Position = P(D.Mapa[1], D.Mapa[2]),
	Size = UDim2.fromOffset(D.Mapa[3] - D.Mapa[1], D.Mapa[4] - D.Mapa[2]), BackgroundTransparency = 1, ZIndex = 2 }, outer)
new("UICorner", { CornerRadius = UDim.new(0, 20) }, content)
local map = new("Frame", { Name = "Map", Size = UDim2.fromOffset(0, 0), BackgroundTransparency = 1, ZIndex = 2 }, content)
map:SetAttribute("BezDzwieku", true) -- heksy mają własne dźwięki (DzwiekiUIClient ich nie dubluje)
local mapScale = new("UIScale", {}, map)
local tloLayer = new("Frame", { Name = "Tlo", BackgroundTransparency = 1, Size = UDim2.fromOffset(0, 0), ZIndex = 0 }, map) -- tabliczki i linie (MapaDrzewka)
local nodesLayer = new("Frame", { Name = "Nodes", BackgroundTransparency = 1, Size = UDim2.fromOffset(0, 0), ZIndex = 1 }, map)
local fxLayer = new("Frame", { Name = "Fx", BackgroundTransparency = 1, Size = UDim2.fromOffset(0, 0), ZIndex = 2 }, map)
-- Diamenty lecące z licznika do heksa: warstwa nad całym panelem (lot zaczyna się poza mapą)
local flyLayer = new("Frame", { Name = "Fly", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 30 }, outer)

local hint = label(outer, UIS.TouchEnabled and not UIS.MouseEnabled and "DRAG TO MOVE  ·  PINCH TO ZOOM" or "DRAG TO MOVE  ·  SCROLL TO ZOOM",
	{ Name = "Hint", AnchorPoint = Vector2.new(1, 0.5), Position = P(D.Mapa[3] - 30, (D.Mapa[4] + D.Panel[4]) / 2 - 3), Size = UDim2.fromOffset(700, 26),
		TextSize = 24, TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = GRANAT, TextTransparency = 0.2, ZIndex = 5 }, 0)
hint:FindFirstChildOfClass("UIStroke"):Destroy()
-- Paweł 14.12: „napis, który informuje, żeby ulepszyć — przytrzymaj” — stała wskazówka na mapie (nie tylko w karcie heksa)
local hintHold = label(outer, "HOLD A HEX TO UPGRADE",
	{ Name = "HintHold", AnchorPoint = Vector2.new(0, 0.5), Position = P(D.Mapa[1] + 30, (D.Mapa[4] + D.Panel[4]) / 2 - 3), Size = UDim2.fromOffset(520, 30),
		TextSize = 28, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.new(1, 1, 1), ZIndex = 5 }, 2)
local holdStroke = hintHold:FindFirstChildOfClass("UIStroke")
if holdStroke then
	holdStroke.Color = GRANAT
end
-- Karol 17.12 (zadanie: napisy na telefonie, pytanie 246 a): na telefonie wskazówki ok. 12–14 px zamiast 7,5 i 8,8 px;
-- krótsza wskazówka po prawej, żeby obie zmieściły się w jednym wierszu pod mapą (ustawiane przy każdym otwarciu karty)
local hintTekst = hint.Text
local function ukladWskazowek()
	local tel = CandyOkno.telefon()
	hint.Text = if tel then "PINCH TO ZOOM" else hintTekst
	hint.TextSize = if tel then 40 else 24
	hint.Size = if tel then UDim2.fromOffset(560, 46) else UDim2.fromOffset(700, 26)
	hintHold.TextSize = if tel then 46 else 28
	hintHold.Size = if tel then UDim2.fromOffset(820, 52) else UDim2.fromOffset(520, 30)
end

-- tytuł na banerze
local bx, by = (D.Baner[1] + D.Baner[3]) / 2, (D.Baner[2] + D.Baner[4]) / 2
local tytul = label(outer, "SKILL TREE", { Name = "Title", AnchorPoint = Vector2.new(0.5, 0.5), Position = P(bx, by - 2),
	Size = UDim2.fromOffset((D.Baner[3] - D.Baner[1]) * 0.78, (D.Baner[4] - D.Baner[2]) * 0.62), TextScaled = true, ZIndex = 6 }, 4)
new("UITextSizeConstraint", { MaxTextSize = 66 }, tytul)

-- zakładki: pigułki, wybrana żółta (makieta 05). D-279: trzecia SKILLS (tylko w kliencie, nie w SkillTreeData),
-- dlatego trzy węższe pigułki (152 px, makieta 46) — w dawnej szerokości trzecia weszłaby pod baner (x = 623).
-- Pigułka z kawałków CandyMale (końce zostają okrągłe przy węższej pigułce), kolor zmienia Male.ustawCzesc.
local ZAK_ZOLTA = { D.ZakladkaZolta, 405, 120 }
local ZAK_NIEB = { D.ZakladkaNiebieska, 405, 120 }
local tabButtons: { [string]: any } = {}
local zakladki = table.clone(Data.Tabs)
if okZakladki and type(ZakladkaUmiejetnosci) == "table" then
	table.insert(zakladki, { id = "Skills", title = "SKILLS" })
end
-- Karol 22.12 (ścieżki klas): CLASS | HERO | PETS po lewej, SKILLS (co jest założone do walki) po prawej stronie banera
local TAB_W, TAB_H = 152, 54
local TAB_X = { Class = 210, Player = 372, Pets = 534, Skills = 1375 }
local TAB_SZER = { Skills = 138 }
local function tytulZakladki(tab: any): string
	local klasa = player:GetAttribute("Class")
	return if tab.id == "Class" and type(klasa) == "string" and klasa ~= "" then string.upper(klasa) else tab.title
end
-- przyciski zakładek: "TabClass", "TabPlayer", "TabPets", "TabSkills" — poradnik (krok drzewka) szuka "TabClass"
for i, tab in ipairs(zakladki) do
	local b = Male.pigulkaCzesc(outer, ZAK_NIEB, { Name = "Tab" .. tab.id, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = P(TAB_X[tab.id] or (210 + (i - 1) * (TAB_W + 10)), 141), Size = UDim2.fromOffset(TAB_SZER[tab.id] or TAB_W, TAB_H), ZIndex = 6 }, "ImageButton")
	local sc = new("UIScale", {}, b)
	local t = label(b, tytulZakladki(tab), { Name = "Label", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47),
		Size = UDim2.fromScale(0.8, 0.62), TextScaled = true, ZIndex = 7 }, 3)
	tabButtons[tab.id] = { b = b, t = t, sc = sc }
	b.MouseEnter:Connect(function()
		TS:Create(sc, QUICK, { Scale = 1.05 }):Play()
	end)
	b.MouseLeave:Connect(function()
		TS:Create(sc, QUICK, { Scale = 1 }):Play()
	end)
end

-- zakładka SKILLS (D-279): moduł ZakladkaUmiejetnosci na polu mapy; „!” na pigułce SKILLS
local pokazWezel: (string) -> ()
local skills: any = nil
local skillsAlert: Frame? = nil
local skillsAlertTween: Tween? = nil
if tabButtons.Skills then
	local okNowa, z = pcall(function()
		return ZakladkaUmiejetnosci.nowa({
			rodzic = outer,
			pozycja = P(D.Mapa[1], D.Mapa[2]),
			doDrzewa = function(id: string)
				pokazWezel(id)
			end,
			zmiana = function()
				-- uzupełnia ją niżej updateSkillsAlert (wywołanie przez pole, bo funkcja powstaje później)
				if skills and skills.poZmianie then
					skills.poZmianie()
				end
			end,
		})
	end)
	if okNowa and z then
		skills = z
		local a = new("Frame", { Name = "Alert", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, -12, 0, 6),
			Size = UDim2.fromOffset(30, 30), BackgroundColor3 = Color3.fromRGB(232, 64, 56), BorderSizePixel = 0, Visible = false,
			ZIndex = 9 }, tabButtons.Skills.b)
		new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, a)
		new("UIStroke", { Color = INK, Thickness = 2.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, a)
		label(a, "!", { Size = UDim2.fromScale(1, 1), Position = UDim2.fromOffset(0, 2), TextScaled = true, ZIndex = 10 }, 2)
		skillsAlert = a
	else
		warn("SkillTree: zakładka SKILLS się nie zbudowała:", z)
		tabButtons.Skills.b.Visible = false
	end
elseif not okZakladki then
	warn("SkillTree: brak modułu ZakladkaUmiejetnosci:", ZakladkaUmiejetnosci)
end

local function updateSkillsAlert()
	local a = skillsAlert
	if not a or not skills then
		return
	end
	local ok, on = pcall(skills.wykrzyknik)
	on = ok and on == true and currentTab ~= "Skills"
	if on and not a.Visible then
		a.Visible = true
		a.Rotation = -12
		skillsAlertTween = TS:Create(a, TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Rotation = 12 })
		skillsAlertTween:Play()
	elseif not on and a.Visible then
		a.Visible = false
		if skillsAlertTween then
			skillsAlertTween:Cancel()
			skillsAlertTween = nil
		end
	end
end
if skills then
	skills.poZmianie = updateSkillsAlert
end

-- pigułka SKILLS podskakuje po zakupie umiejętności albo slotu w zakładce PLAYER
local function podskokSkills()
	local tb = tabButtons.Skills
	if not tb or not skills then
		return
	end
	tb.sc.Scale = 1.3
	TS:Create(tb.sc, TweenInfo.new(0.5, Enum.EasingStyle.Elastic, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

-- licznik Diamentów: pigułka, diament na lewym końcu
local gemBox = new("ImageLabel", { Name = "Gems", BackgroundTransparency = 1, Image = D.Licznik, AnchorPoint = Vector2.new(0.5, 0.5),
	Position = P(1546, 143), Size = UDim2.fromOffset(178, 57), ScaleType = Enum.ScaleType.Fit, ZIndex = 6 }, outer)
local gemIcon = new("ImageLabel", { Name = "Gem", BackgroundTransparency = 1, Image = Icons.Gem, ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = Vector2.new(0.5, 0.5), Position = P(1474, 143), Size = UDim2.fromOffset(52, 52), ZIndex = 7 }, outer)
local gemText = label(gemBox, "0", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.56, 0.5), Size = UDim2.fromScale(0.66, 0.66),
	TextScaled = true, ZIndex = 7 }, 3)
local gemPop = new("UIScale", {}, gemBox)

local closeButton = new("ImageButton", { Name = "CloseButton", AnchorPoint = Vector2.new(0.5, 0.5), Position = P(1787, 113),
	Size = UDim2.fromOffset(96, 96), BackgroundTransparency = 1, Image = Kit.X or Icons.EqClose or "", ScaleType = Enum.ScaleType.Fit,
	AutoButtonColor = false, ZIndex = 8 }, outer)
local closeScale = new("UIScale", {}, closeButton)

-- napis po odblokowaniu umiejętności / slotu
local toast = label(outer, "", { Name = "Toast", AnchorPoint = Vector2.new(0.5, 0), Position = P(960, 204),
	Size = UDim2.fromOffset(1100, 44), TextScaled = true, TextColor3 = GOLD, TextTransparency = 1, ZIndex = 9 }, 3)
local toastStroke = toast:FindFirstChildOfClass("UIStroke") :: UIStroke
toastStroke.Transparency = 1
local toastId = 0
local function showToast(s: string)
	toastId += 1
	local my = toastId
	toast.Text = s
	toast.TextTransparency, toastStroke.Transparency = 0, 0
	local sc = toast:FindFirstChildOfClass("UIScale") or new("UIScale", {}, toast)
	sc.Scale = 0.6
	TS:Create(sc, POP, { Scale = 1 }):Play()
	task.delay(3.6, function()
		if my == toastId then
			TS:Create(toast, TweenInfo.new(0.5), { TextTransparency = 1 }):Play()
			TS:Create(toastStroke, TweenInfo.new(0.5), { Transparency = 1 }):Play()
		end
	end)
end

-- skala panelu na ekranie (dopasowanie do ekranu × animacja otwierania)
local function skalaPanelu(): number
	local s = outer.AbsoluteSize.X / PW
	return if s > 0 then s else 1
end
-- punkt ekranu -> przesunięcie w panelu
local function wPanelu(abs: Vector2): Vector2
	return (abs - outer.AbsolutePosition) / skalaPanelu()
end

------------------------------------------------------------ karta podpowiedzi (rama karty przedmiotu Candy)
local KK = Kit.Karta
local TIP_W = 330
local TF = TIP_W / KK.Obraz[1]
-- cieńsza rama jak na karcie przedmiotu (Paweł 10.12.2026): rama w skali TFR, nagłówek i treść w skali TF
local TFR = TF * 0.58
local TIP_NX, TIP_NY = KK.NaglowekRect[1] * TFR, KK.NaglowekRect[2] * TFR
local TIP_NDOL = TIP_NY + KK.NaglowekRect[4] * TF
local TIP_GORA = TIP_NDOL + (KK.SliceGora - KK.NaglowekRect[2] - KK.NaglowekRect[4]) * TF
local TIP_DOL = KK.DolWnetrza * TFR
local TIP_MIN = TIP_GORA + KK.SliceDol * TFR + 4
local tip = new("ImageLabel", { Name = "Tooltip", BackgroundTransparency = 1, Image = KK.Rama, ScaleType = Enum.ScaleType.Slice,
	SliceCenter = Rect.new(64, KK.SliceGora, KK.Obraz[1] - 64, KK.Obraz[2] - KK.SliceDol), SliceScale = TFR, Visible = false,
	Size = UDim2.fromOffset(TIP_W, 300), ZIndex = 20, Active = false }, outer)
local tipHead = new("ImageLabel", { Name = "Header", BackgroundTransparency = 1, Image = KK.Naglowek, ZIndex = 21,
	Position = UDim2.fromOffset(TIP_NX, TIP_NY), Size = UDim2.fromOffset(TIP_W - 2 * TIP_NX, KK.NaglowekRect[4] * TF),
	ScaleType = Enum.ScaleType.Slice, SliceCenter = Rect.new(28, 28, KK.NaglowekRect[3] - 28, KK.NaglowekRect[4] - 12),
	SliceScale = TFR }, tip)
new("Frame", { Name = "HeaderLine", BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(84, 136, 156), ZIndex = 20,
	Position = UDim2.fromOffset(TIP_NX + 3 * TFR, TIP_NDOL - 3 * TF),
	Size = UDim2.new(1, -2 * (TIP_NX + 3 * TFR), 0, math.max(2, 6 * TF)) }, tip)
local NY, NH = TIP_NY + (KK.Fiolet[1] - KK.NaglowekRect[2]) * TF, (KK.Fiolet[2] - KK.Fiolet[1]) * TF
local tipName = label(tip, "", { Position = UDim2.fromOffset(26, NY + NH * 0.08), Size = UDim2.fromOffset(TIP_W - 52, NH * 0.56),
	TextScaled = true, ZIndex = 22 }, 2.5)
new("UITextSizeConstraint", { MaxTextSize = 30, MinTextSize = 12 }, tipName)
local tipLevel = label(tip, "", { FontFace = FONT_MALY, Position = UDim2.fromOffset(26, NY + NH * 0.64), Size = UDim2.fromOffset(TIP_W - 52, NH * 0.28),
	TextScaled = true, ZIndex = 22 }, 0)
tipLevel:FindFirstChildOfClass("UIStroke"):Destroy()
new("UITextSizeConstraint", { MaxTextSize = 15, MinTextSize = 9 }, tipLevel)
local function tekstKarty(nazwa: string, rozmiar: number, kolor: Color3): TextLabel
	local t = label(tip, "", { Name = nazwa, FontFace = FONT_MALY, TextSize = rozmiar, TextColor3 = kolor, TextWrapped = true,
		TextXAlignment = Enum.TextXAlignment.Left, TextYAlignment = Enum.TextYAlignment.Top, ZIndex = 22 }, 0)
	t:FindFirstChildOfClass("UIStroke"):Destroy()
	return t
end
local tipDesc = tekstKarty("Desc", 17, GRANAT)
local tipNow = tekstKarty("Now", 16, Color3.fromRGB(44, 132, 226))
-- D-320 (Karol 22.12): „ile daje teraz i ile da po ulepszeniu” — NOW niebieskie, NEXT zielone (obok siebie albo pod spodem)
local tipNext = tekstKarty("Next", 16, Color3.fromRGB(38, 142, 62))
local tipLine = new("Frame", { Name = "Divider", BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(190, 218, 242), ZIndex = 22 }, tip)
local tipGem = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.Gem, ScaleType = Enum.ScaleType.Fit,
	Size = UDim2.fromOffset(26, 24), ZIndex = 22 }, tip)
local tipCost = label(tip, "", { Size = UDim2.fromOffset(100, 26), TextSize = 22, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 22 }, 2.5)
-- Karol 19.12 (zadanie: uwagi z gry na telefonie, „nie mogę podejrzeć, co dany skill daje — tekst za mały”): na
-- telefonie karta dostaje własną skalę, tak żeby treść miała na ekranie ok. 14 px (okno jest zmniejszone do ok. 0,32)
local tipSkala = new("UIScale", { Scale = 1 }, tip)
local tipHint = label(tip, "", { FontFace = FONT_MALY, Size = UDim2.fromOffset(TIP_W - 140, 22), TextSize = 15,
	TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 22 }, 0)
tipHint:FindFirstChildOfClass("UIStroke"):Destroy()
-- Karol 22.12: na telefonie karta zasłania heksy pod spodem — niewidoczny przycisk przyjmuje dotyk, żeby stuknięcie
-- w kartę nie zaznaczało (ani nie kupowało) heksa pod nią
local tipZaslona = new("TextButton", { Name = "Zaslona", Text = "", BackgroundTransparency = 1, AutoButtonColor = false,
	Size = UDim2.fromScale(1, 1), ZIndex = 23, Visible = false }, tip)
tipZaslona:SetAttribute("BezDzwieku", true)

local function wysTekstu(t: string, rozmiar: number, szer: number): number
	return TextService:GetTextSize(t, rozmiar, Enum.Font.FredokaOne, Vector2.new(szer, 1000)).Y
end

local dragMoved = false
local ustawKarteObok: (any) -> ()
local function kafelGalezi(node): string
	return if node.depth == 0 then "Zloty" else node.tile or "Niebieski"
end

-- heks stały ścieżki, której gracz teraz nie używa (Karol 22.12: ścieżki przełączane)
local function czeka(node): boolean
	return lvl(node.id) > 0 and Data.isIdle(node, Data.activePath(levels, player:GetAttribute("Class"), player:GetAttribute("SkillPath")))
end

local function placeTooltip()
	local rec = hoverId and recs[hoverId]
	if not rec or dragMoved or not gui.Enabled then
		tip.Visible = false
		return
	end
	local node = rec.node
	local l = lvl(node.id)
	local ok = canBuy(node)
	local cost = if l < node.max then Data.cost(node, l + 1) else 0
	tipName.Text = node.name
	tipHead.ImageColor3 = if rec.st == "soon" or czeka(node) then GALAZ_KOLOR.Szary else GALAZ_KOLOR[kafelGalezi(node)]
	tipLevel.Text = if l > 0 and czeka(node) then "PAUSED" elseif node.max > 1 then ("LEVEL " .. l .. "/" .. node.max) elseif l >= 1 then "UNLOCKED" else "LOCKED"
	local parts = string.split(Data.describe(node, l), "  ·  ")
	local szer = TIP_W - 64
	local y = TIP_GORA + 10
	-- umiejętność i pasywka: prawdziwe liczby z danych walki (Shared.SkilleDane) — D-320; SHIELD BLOCK i WAR CRY mają je
	-- już w opisie drzewka
	local dane = node.engine and not Data.NUMBERS_IN_TEXT[node.stat] and SkilleDane[node.stat] or nil
	local linie = { parts[1] or "" }
	if dane and type(dane.opis) == "table" then
		for i, linia in ipairs(dane.opis) do
			table.insert(linie, if dane.rodzaj ~= "PASSIVE" then i else #linie + 1, linia) -- aktywna: najpierw co robi, na końcu „per level”
		end
	end
	tipDesc.Text = table.concat(linie, "\n")
	local h1 = wysTekstu(tipDesc.Text, 17, szer)
	tipDesc.Position, tipDesc.Size = UDim2.fromOffset(32, y), UDim2.fromOffset(szer, h1 + 2)
	y += h1 + 6
	-- D-320: NOW +6%   NEXT +9% (poziom 0: samo NEXT, poziom maksymalny: samo NOW)
	local teraz, potem = Data.nowNext(node, l)
	if node.soon then
		potem = nil
	end
	tipNow.Text = if teraz then "NOW " .. string.upper(teraz) else ""
	tipNext.Text = if potem then "NEXT " .. string.upper(potem) else ""
	tipNow.Visible, tipNext.Visible = tipNow.Text ~= "", tipNext.Text ~= ""
	local szerNow = if tipNow.Visible then TextService:GetTextSize(tipNow.Text, 16, Enum.Font.FredokaOne, Vector2.new(1000, 100)).X + 24 else 0
	local szerNext = if tipNext.Visible then TextService:GetTextSize(tipNext.Text, 16, Enum.Font.FredokaOne, Vector2.new(1000, 100)).X else 0
	if tipNow.Visible and tipNext.Visible and szerNow + szerNext <= szer then
		tipNow.Position, tipNow.Size = UDim2.fromOffset(32, y), UDim2.fromOffset(szerNow, 20)
		tipNext.Position, tipNext.Size = UDim2.fromOffset(32 + szerNow, y), UDim2.fromOffset(szer - szerNow, 20)
		y += 24
	else
		for _, t in { tipNow, tipNext } do
			if t.Visible then
				local h2 = wysTekstu(t.Text, 16, szer)
				t.Position, t.Size = UDim2.fromOffset(32, y), UDim2.fromOffset(szer, h2 + 2)
				y += h2 + 6
			end
		end
	end
	y += 2
	tipLine.Position, tipLine.Size = UDim2.fromOffset(30, y), UDim2.fromOffset(TIP_W - 60, 2)
	y += 10
	local maxed = l >= node.max
	tipGem.Visible = not maxed and not node.soon
	tipGem.Position = UDim2.fromOffset(32, y + 1)
	tipCost.Text = (maxed or node.soon) and "" or Liczby.skrot(cost)
	tipCost.TextColor3 = ok and Color3.new(1, 1, 1) or NO_MONEY
	tipCost.Position = UDim2.fromOffset(62, y)
	tipHint.Position = UDim2.fromOffset(TIP_W - 32 - (TIP_W - 140), y + 2)
	tipHint.Size, tipHint.TextSize, tipHint.TextXAlignment = UDim2.fromOffset(TIP_W - 140, 22), 15, Enum.TextXAlignment.Right
	local brak = if l == 0 then Data.missing(node, levels, player:GetAttribute("Class")) else nil
	if node.soon then
		tipHint.Text, tipHint.TextColor3 = "COMING SOON", GALAZ_KOLOR.Fioletowy
	elseif brak then
		-- Karol 22.12 (ścieżki klas): zamiast „?” karta mówi, czego brakuje („FIRST UNLOCK …”, „MAX OUT …”)
		tipHint.Text, tipHint.TextColor3 = brak, Color3.fromRGB(214, 60, 50)
	elseif l >= node.max and czeka(node) then
		tipHint.Text, tipHint.TextColor3 = "TURN IT ON: 'USE THIS PATH'", GRANAT
	elseif maxed then
		tipHint.Text, tipHint.TextColor3 = node.depth == 0 and "UNLOCKED" or "MAX LEVEL", Color3.fromRGB(208, 140, 20)
	elseif not Data.reqMet(node, player) then -- D-287, agent Karola 16.12: np. AUTO FIGHT przed pierwszym Strażnikiem
		local req = Data.requirement(node)
		tipHint.Text, tipHint.TextColor3 = if req then req.hint else "LOCKED", Color3.fromRGB(214, 60, 50)
	elseif ok then
		tipHint.Text, tipHint.TextColor3 = if node.fork then "TAP TO UNLOCK" else "HOLD TO UPGRADE", GRANAT
	else
		tipHint.Text, tipHint.TextColor3 = "NOT ENOUGH GEMS", Color3.fromRGB(214, 60, 50)
	end
	-- długi warunek („MAX OUT 2 FIGHT HEXES (1/2)”): własny wiersz pod ceną, na całą szerokość karty
	local szerHint = TextService:GetTextSize(tipHint.Text, 15, Enum.Font.FredokaOne, Vector2.new(2000, 100)).X
	if szerHint > TIP_W - 140 then
		if tipGem.Visible then
			y += 28
		end
		tipHint.Position, tipHint.Size = UDim2.fromOffset(32, y + 2), UDim2.fromOffset(szer, 22)
		tipHint.TextXAlignment = Enum.TextXAlignment.Left
		if szerHint > szer then
			tipHint.TextSize = math.floor(15 * szer / szerHint)
		end
	end
	y += 30
	tip.Size = UDim2.fromOffset(TIP_W, math.max(TIP_MIN, y + 8 + TIP_DOL))
	tip.Visible = true
	ustawKarteObok(rec)
end

-- pozycja: obok heksa, w pikselach panelu (panel ma UIScale)
ustawKarteObok = function(rec)
	local s = skalaPanelu()
	local k = if CandyOkno.telefon() then math.clamp(14 / (17 * s), 1, 3) else 1 -- Karol 19.12: karta czytelna na telefonie
	tipSkala.Scale = k
	tipZaslona.Visible = k > 1
	local a = wPanelu(rec.g.AbsolutePosition)
	local gs = rec.g.AbsoluteSize / s
	local tw, th = TIP_W * k, tip.Size.Y.Offset * k
	local x = a.X + gs.X * 0.92
	if x + tw > PW - 30 then
		x = a.X + gs.X * 0.08 - tw -- brak miejsca po prawej: karta po lewej stronie heksa
	end
	-- telefon: karta może wyjść z lewej strony poza płytę okna (do krawędzi ekranu), żeby nie przykryć wybranego heksa
	local lewy = if k > 1 then math.min(20, (gui.AbsolutePosition.X - outer.AbsolutePosition.X) / s + 12) else 20
	x = math.clamp(x, lewy, math.max(lewy, PW - tw - 20))
	if k > 1 then
		-- telefon: z dwóch stron heksa ta, po której karta zasłania mniej innych heksów (przy remisie prawa)
		local function zaslania(kx: number): number
			local n = 0
			for id, r in pairs(recs) do
				local c = wPanelu(r.g.AbsolutePosition + r.g.AbsoluteSize / 2)
				if id ~= hoverId and c.X > kx and c.X < kx + tw and c.Y > a.Y + gs.Y * 0.5 - th * 0.6 and c.Y < a.Y + gs.Y * 0.5 + th * 0.6 then
					n += 1
				end
			end
			return n
		end
		local prawo = math.min(a.X + gs.X * 0.92, PW - tw - 20)
		local lewo = math.max(a.X + gs.X * 0.08 - tw, lewy)
		local prawoOk, lewoOk = prawo >= a.X + gs.X * 0.6, lewo + tw <= a.X + gs.X * 0.4
		if prawoOk and lewoOk then
			x = if zaslania(lewo) < zaslania(prawo) then lewo else prawo
		elseif prawoOk or lewoOk then
			x = if prawoOk then prawo else lewo
		end
	end
	local yk = math.clamp(a.Y + gs.Y * 0.5 - th * 0.45, 20, math.max(20, PH - th - 20))
	tip.Position = UDim2.fromOffset(x, yk)
end

------------------------------------------------------------ przeciąganie i zoom
local dragging, dragStart, mapStart = false, Vector2.zero, Vector2.zero
local lastDragEnd = 0
-- Karol 19.12 (zadanie: uwagi z gry na telefonie, „nie mogę dwoma palcami przybliżyć widoku — ekran miga”): przy dwóch
-- palcach przeciąganie reagowało na ruch obu (każdy liczony od punktu startu pierwszego), więc mapa skakała między nimi
-- co klatkę, a równolegle działało szczypanie. Teraz mapę ciągnie tylko palec, który zaczął, a drugi palec przełącza
-- na samo szczypanie aż do puszczenia wszystkich palców.
local dragInput: InputObject? = nil
local dotyki: { [InputObject]: boolean } = {}
local liczbaDotykow, szczypanie = 0, false
-- Karol 22.12 (zadanie: „na telefonie po kliknięciu nie widać, co daje ulepszenie”): przycisk heksa dostaje dotyk PRZED
-- UIS.InputBegan, więc dawny znacznik „trafiony heks” był zawsze kasowany i karta znikała po 0,08 s. Teraz o wyborze
-- decyduje miejsce dotyku (heks pod palcem), a przesunięcie palca o parę px (PROG_DOTYKU) nie jest jeszcze przeciąganiem.
local PROG_MYSZY, PROG_DOTYKU = 8, 16
local function naDotyku(): boolean
	local ok, pref = pcall(function()
		return (UIS :: any).PreferredInput
	end)
	if ok and pref ~= nil then
		return pref == (Enum :: any).PreferredInput.Touch
	end
	return UIS.TouchEnabled and not UIS.MouseEnabled
end
local function naTelefonie(): boolean
	return liczbaDotykow > 0 or naDotyku() or CandyOkno.telefon()
end
local bounds = { minX = 0, maxX = 0, minY = 0, maxY = 0 }
local cancelHold: (string?, boolean?) -> ()

-- mapa i jej przesunięcie są w jednostkach panelu (panel ma własny UIScale dopasowania do ekranu), więc wielkość
-- pola mapy bierzemy z Size, a przesunięcia myszy/palca dzielimy przez skalę panelu
local function widok(): Vector2
	return Vector2.new(content.Size.X.Offset, content.Size.Y.Offset)
end

local function scaleNow(): number
	return widok().X / DESIGN_W * zoom
end

-- Karol 22.12 (ścieżki klas): granice liczą się z tabliczkami; część, która mieści się w oknie, stoi na środku
local function clampMap()
	local sc = scaleNow()
	local view = widok()
	local m = 26
	local function wzdluz(p: number, od: number, do_: number, pole: number): number
		if (do_ - od) * sc + 2 * m <= pole then
			return pole / 2 - (od + do_) / 2 * sc
		end
		return math.clamp(p, pole - m - do_ * sc, m - od * sc)
	end
	local p = map.Position
	map.Position = UDim2.fromOffset(wzdluz(p.X.Offset, bounds.minX, bounds.maxX, view.X), wzdluz(p.Y.Offset, bounds.minY, bounds.maxY, view.Y))
end

local function centerMap()
	local view = widok()
	local sc = scaleNow()
	-- środek widocznej części plastra na środku okna (lekko nad środkiem)
	map.Position = UDim2.fromOffset(view.X / 2 - (bounds.minX + bounds.maxX) / 2 * sc, view.Y * 0.5 - (bounds.minY + bounds.maxY) / 2 * sc)
end

local function applyScale()
	mapScale.Scale = scaleNow()
end

local function setZoom(z: number, around: Vector2)
	local old = scaleNow()
	zoom = math.clamp(z, ZOOM_MIN, zoomMax()) -- Karol 17.12 (zadanie: napisy na telefonie, pytanie 246 a)
	local now = scaleNow()
	local c = (around - content.AbsolutePosition) / skalaPanelu()
	local p = Vector2.new(map.Position.X.Offset, map.Position.Y.Offset)
	local q = c + (p - c) * (now / old)
	map.Position = UDim2.fromOffset(q.X, q.Y)
	applyScale()
	clampMap()
	placeTooltip()
end

local function inside(obj: GuiObject, pos: Vector2): boolean
	local a, s = obj.AbsolutePosition, obj.AbsoluteSize
	return pos.X >= a.X and pos.X <= a.X + s.X and pos.Y >= a.Y and pos.Y <= a.Y + s.Y
end

local function screenPos(input: InputObject): Vector2
	return Vector2.new(input.Position.X, input.Position.Y)
end

-- heks pod palcem (to samo pole co przycisk Hit) albo nil
local function heksPod(p: Vector2): string?
	for id, rec in pairs(recs) do
		if rec.hit and rec.hit.Parent and inside(rec.hit, p) then
			return id
		end
	end
	return nil
end

UIS.InputBegan:Connect(function(input)
	if not gui.Enabled then
		return
	end
	local t = input.UserInputType
	local p = screenPos(input)
	if (t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch) and content.Visible and inside(content, p) then
		if t == Enum.UserInputType.Touch then
			if not dotyki[input] then
				dotyki[input] = true
				liczbaDotykow += 1
			end
			if liczbaDotykow >= 2 then
				-- drugi palec: koniec przeciągania, dalej tylko szczypanie (dragMoved chowa kartę i blokuje „stuknięcie”)
				dragging, dragInput, szczypanie, dragMoved = false, nil, true, true
				cancelHold(nil)
				placeTooltip()
				return
			end
			if tip.Visible and inside(tip, p) then
				hoverId = nil -- stuknięcie w kartę ją zamyka (heksy pod nią znów są widoczne), mapa się nie rusza
				placeTooltip()
				return
			end
			-- karta heksa pod palcem zostaje po puszczeniu; stuknięcie w puste miejsce mapy ją chowa
			hoverId = heksPod(p)
			dragMoved = false
			placeTooltip()
		end
		if szczypanie then
			return
		end
		dragging, dragMoved = true, false
		dragInput = input
		dragStart = p
		mapStart = Vector2.new(map.Position.X.Offset, map.Position.Y.Offset)
	end
end)

UIS.InputChanged:Connect(function(input)
	if not gui.Enabled then
		return
	end
	local t = input.UserInputType
	if dragging and (t == Enum.UserInputType.MouseMovement or (t == Enum.UserInputType.Touch and input == dragInput)) then
		local d = screenPos(input) - dragStart
		if not dragMoved and d.Magnitude > (if t == Enum.UserInputType.Touch then PROG_DOTYKU else PROG_MYSZY) then
			dragMoved = true
			if t == Enum.UserInputType.Touch then
				hoverId = nil -- przesuwanie mapy palcem zamyka kartę
			end
			cancelHold(nil)
			placeTooltip()
		end
		if dragMoved then
			d /= skalaPanelu()
			map.Position = UDim2.fromOffset(mapStart.X + d.X, mapStart.Y + d.Y)
			clampMap()
		end
	elseif t == Enum.UserInputType.MouseWheel and content.Visible and inside(content, screenPos(input)) then
		setZoom(zoom + (input.Position.Z > 0 and 0.12 or -0.12), screenPos(input))
	end
end)

UIS.InputEnded:Connect(function(input)
	local t = input.UserInputType
	if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
		if t == Enum.UserInputType.Touch and dotyki[input] then
			dotyki[input] = nil
			liczbaDotykow = math.max(0, liczbaDotykow - 1)
		end
		if szczypanie then
			-- koniec szczypania dopiero po puszczeniu wszystkich palców
			if liczbaDotykow == 0 then
				szczypanie, dragMoved = false, false
				lastDragEnd = os.clock()
				placeTooltip()
			end
			return
		end
		if t == Enum.UserInputType.Touch and input ~= dragInput then
			return
		end
		cancelHold(nil) -- puszczenie poza heksem też przerywa napełnianie
		if dragging then
			dragging, dragInput = false, nil
			if dragMoved then
				lastDragEnd = os.clock()
				dragMoved = false
				placeTooltip()
			end
		end
	end
end)

local pinchStart = 1
UIS.TouchPinch:Connect(function(positions, scale, _velocity, state)
	if not gui.Enabled or not content.Visible or #positions < 2 then
		return
	end
	if state == Enum.UserInputState.Begin then
		pinchStart = zoom
		cancelHold(nil)
	end
	setZoom(pinchStart * scale, (positions[1] + positions[2]) / 2)
end)

content:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
	applyScale()
	clampMap()
end)
-- próba w Studio (tools/studio/ui_okna_telefon.py): atrybut okna „ProbaPodglad” = id heksa pokazuje jego kartę
gui:GetAttributeChangedSignal("ProbaPodglad"):Connect(function()
	local v = gui:GetAttribute("ProbaPodglad")
	hoverId = if type(v) == "string" and v ~= "" then v else nil
	placeTooltip()
end)

------------------------------------------------------------ efekty (warstwa nad heksami, przeżywa przerysowanie)
local function fxImage(image: string, x: number, y: number, w: number, h: number, color: Color3?): ImageLabel
	return new("ImageLabel", { BackgroundTransparency = 1, Image = image, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), ImageColor3 = color or Color3.new(1, 1, 1), ZIndex = 3 }, fxLayer)
end

local function fade(o: GuiObject, time: number, goal: { [string]: any }, style: Enum.EasingStyle?)
	local tw = TS:Create(o, TweenInfo.new(time, style or Enum.EasingStyle.Quad, Enum.EasingDirection.Out), goal)
	tw.Completed:Connect(function()
		o:Destroy()
	end)
	tw:Play()
end

-- iskry i diamenty rozlatujące się z punktu (x, y) — z lekkim opadaniem
local SPARK_COLORS = { Color3.fromRGB(120, 225, 255), Color3.new(1, 1, 1), Color3.fromRGB(90, 170, 255), Color3.fromRGB(180, 140, 255) }
local function burst(x: number, y: number, count: number, reach: number)
	for i = 1, count do
		local a = (i / count) * math.pi * 2 + math.random() * 0.5
		local r = reach * (0.55 + math.random() * 0.6)
		local isGem = i % 3 == 0
		local size = isGem and math.random(16, 26) or math.random(14, 34)
		local o = fxImage(isGem and Icons.Gem or Icons.HexSpark, x, y, size, size * (isGem and 0.9 or 1),
			isGem and nil or SPARK_COLORS[math.random(1, #SPARK_COLORS)])
		o.Rotation = math.random(-40, 40)
		local time = 0.55 + math.random() * 0.35
		local mid = UDim2.fromOffset(x + math.cos(a) * r, y + math.sin(a) * r)
		local tw = TS:Create(o, TweenInfo.new(time * 0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = mid })
		tw.Completed:Connect(function()
			fade(o, time * 0.6, { Position = mid + UDim2.fromOffset(math.cos(a) * r * 0.15, 26 + math.random() * 30), ImageTransparency = 1,
				Size = UDim2.fromOffset(size * 0.4, size * 0.4), Rotation = o.Rotation + 120 }, Enum.EasingStyle.Quad)
		end)
		tw:Play()
	end
end

local function ring(x: number, y: number, color: Color3, grow: number, time: number)
	local o = fxImage(Icons.HexGlow, x, y + HH * (0.5 - FACE_CY), HW * 1.2, HH * 1.2, color)
	o.ImageTransparency = 0.1
	fade(o, time, { Size = UDim2.fromOffset(HW * grow, HH * grow), ImageTransparency = 1 })
end

local function flash(x: number, y: number)
	local o = fxImage(HEKS.Bialy, x, y + HH * (0.5 - FACE_CY), HW, HH)
	o.ImageTransparency = 0.05
	fade(o, 0.32, { Size = UDim2.fromOffset(HW * 1.22, HH * 1.22), ImageTransparency = 1 })
end

local function celebrate(node, maxed: boolean)
	local x, y = node.x * R, node.y * R
	flash(x, y)
	ring(x, y, Color3.fromRGB(150, 235, 255), 2.3, 0.5)
	burst(x, y, maxed and 22 or 12, maxed and 170 or 120)
	sound("shine", 0.5, maxed and 1 or 1.25)
	if maxed then
		-- pełny heks: fajerwerki — trzy kolejne wybuchy wokół heksa
		sound("boom", 0.35, 1.3)
		for i = 1, 3 do
			task.delay(0.16 * i, function()
				local a = math.random() * math.pi * 2
				local fx, fy = x + math.cos(a) * 110, y + math.sin(a) * 90 - 30
				ring(fx, fy, SPARK_COLORS[(i % #SPARK_COLORS) + 1], 1.5, 0.4)
				burst(fx, fy, 14, 95)
				sound("tick", 0.4, 0.7 + 0.15 * i)
			end)
		end
		task.delay(0.25, function()
			sound("fanfare", 0.3, 1.15)
		end)
	end
end

------------------------------------------------------------ ulepszenie przytrzymaniem
local pendingPulse: string? = nil
local holdDoneFor: string? = nil
local hold: any = nil

local function staticHeight(node): number
	local l = lvl(node.id)
	if node.depth == 0 or l >= node.max then
		return 0 -- pełny heks ma kolor kafla, bez cieczy
	end
	return l / node.max * FACE_H
end

local function shake(g: GuiObject)
	TS:Create(g, TweenInfo.new(0.05, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 3, true), { Rotation = 7 }):Play()
end

local function removeLiquid(h)
	h.conn:Disconnect()
	if h.charge then
		h.charge:Stop()
		h.charge:Destroy()
	end
end

-- licznik w oknie i cena na heksie w trakcie napełniania (D-256): licznik spada przy wylocie, cena przy dolocie
local function pokazLicznik(ile: number)
	gemText.Text = Liczby.skrot(math.max(0, ile))
end

local function zgasLot(h)
	for _, g in ipairs(h.lot) do
		if g.o.Parent then
			fade(g.o, 0.15, { ImageTransparency = 1 })
		end
	end
	h.lot = {}
end

cancelHold = function(id: string?, sila: boolean?)
	local h = hold
	if not h or h.done or (id and h.id ~= id) or (h.auto and not sila) then -- auto: wybór ścieżki po potwierdzeniu
		return
	end
	hold = nil
	removeLiquid(h)
	zgasLot(h)
	pokazLicznik(gems()) -- puszczenie przed końcem cofa licznik
	if h.rec.price then
		h.rec.price.Text = Liczby.skrot(h.cost)
	end
	TS:Create(h.rec.sc, QUICK, { Scale = 1 }):Play()
	if h.rec.glow then
		TS:Create(h.rec.glow, QUICK, { ImageTransparency = h.glow0 }):Play()
	end
	-- ciecz opada do poziomu sprzed przytrzymania
	local target = h.base
	local t0, from = os.clock(), h.level
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local u = math.clamp((os.clock() - t0) / 0.28, 0, 1)
		local lv = from + (target - from) * (1 - (1 - u) ^ 2)
		for i, col in ipairs(h.cols) do
			col.clip.Size = UDim2.fromOffset(COL_W + 1, wysCieczy(math.max(0, lv + math.sin(os.clock() * 14 + i) * 3 * (1 - u)))) -- agent Pawła, 14.12 (playtest #7.2)
		end
		if u >= 1 then
			conn:Disconnect()
			h.liquid:Destroy()
			if h.rec.fill then
				h.rec.fill.Visible = true
			end
		end
	end)
end

-- punkt powierzchni cieczy heksa na ekranie (cel lotu Diamentu)
local function celLotu(h, dx: number): Vector2
	local g = h.rec.g
	local sc = g.AbsoluteSize.X / HW
	return g.AbsolutePosition + Vector2.new((HW / 2 + dx) * sc, (FACE_BOT * HH - h.level) * sc)
end

-- Diament wylatuje z licznika w oknie (D-256)
local function wylotDiamentu(h)
	local start = wPanelu(gemIcon.AbsolutePosition + gemIcon.AbsoluteSize / 2)
	local size = math.random(30, 40)
	local o = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.Gem, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(start.X, start.Y), Size = UDim2.fromOffset(size, size * 0.9), Rotation = math.random(-30, 30),
		ZIndex = 31 }, flyLayer)
	table.insert(h.lot, { o = o, t0 = os.clock(), a = start, dx = math.random(-22, 22), size = size, luk = 120 + math.random() * 120 })
	h.wylot += 1
	pokazLicznik(h.gems0 - math.floor(h.cost * h.wylot / GEM_COUNT + 0.5))
	gemPop.Scale = 0.9
	TS:Create(gemPop, QUICK, { Scale = 1 }):Play()
end

-- Diament doleciał: chlapnięcie, kropelki, cena na heksie odlicza w dół
local function dolotDiamentu(h, dx: number)
	local node = h.rec.node
	local cx, cy = node.x * R, node.y * R
	local ty = cy + (FACE_BOT - FACE_CY) * HH - h.level
	h.splash = math.min(h.splash + 0.6, 2.2)
	h.hits += 1
	if h.rec.price then
		h.rec.price.Text = Liczby.skrot(math.max(0, h.cost - math.floor(h.cost * h.hits / GEM_COUNT + 0.5)))
	end
	sound("tick", 0.28, 0.9 + math.min(h.hits, 16) * 0.07)
	for _ = 1, 2 do -- kropelki wyskakujące z powierzchni
		local ddx = dx + math.random(-14, 14)
		local d = new("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(cx + ddx, ty), BorderSizePixel = 0,
			Size = UDim2.fromOffset(7, 7), BackgroundColor3 = h.kroplaKolor, ZIndex = 3 }, fxLayer)
		new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, d)
		fade(d, 0.38, { Position = UDim2.fromOffset(cx + ddx * 1.5, ty - 26 - math.random() * 22), BackgroundTransparency = 1,
			Size = UDim2.fromOffset(3, 3) })
	end
end

-- przesuwa lecące Diamenty po łuku (cel liczony co klatkę: heks rośnie, ciecz się podnosi)
local function prowadzLot(h, now: number)
	local zostaja = {}
	for _, g in ipairs(h.lot) do
		local u = math.clamp((now - g.t0) / GEM_FLIGHT, 0, 1)
		local b = wPanelu(celLotu(h, g.dx))
		local srodek = (g.a + b) / 2 - Vector2.new(0, g.luk)
		local e = u * u * (3 - 2 * u)
		local p = g.a:Lerp(srodek, e):Lerp(srodek:Lerp(b, e), e)
		g.o.Position = UDim2.fromOffset(p.X, p.Y)
		g.o.Rotation += 9
		local k = 1 - 0.45 * e
		g.o.Size = UDim2.fromOffset(g.size * k, g.size * 0.9 * k)
		if u >= 1 then
			g.o:Destroy()
			dolotDiamentu(h, g.dx)
		else
			table.insert(zostaja, g)
		end
	end
	h.lot = zostaja
end

local function completeHold()
	local h = hold
	if not h then
		return
	end
	h.done = true
	removeLiquid(h)
	zgasLot(h)
	holdDoneFor = h.id
	pendingPulse = h.id
	local node = h.rec.node
	celebrate(node, lvl(node.id) + 1 >= node.max)
	buyEvent:FireServer(h.id)
	-- serwer odpowiada zmianą atrybutu SkillTree (przerysowanie). Gdyby odmówił — wracamy do stanu sprzed zakupu.
	task.delay(1.2, function()
		if hold == h then
			hold = nil
			-- Paweł 23.12.2026: dawniej heks tylko się cofał, bez słowa
			local ok, Kom = pcall(function()
				return require(script.Parent:WaitForChild("CandyKomunikaty", 2)) :: any
			end)
			if ok and Kom then
				Kom.pokaz(if gems() < h.cost then "You need more Diamonds" else "This hex did not open. Try again.", { rodzaj = if gems() < h.cost then "diamenty" else "uwaga", klucz = "drzewko" })
			end
			h.liquid:Destroy()
			if h.rec.fill then
				h.rec.fill.Visible = true
			end
			pokazLicznik(gems())
			if h.rec.price then
				h.rec.price.Text = Liczby.skrot(h.cost)
			end
			TS:Create(h.rec.sc, QUICK, { Scale = 1 }):Play()
		end
	end)
end

-- ciecz z kafla w kolorze gałęzi, przycięta od dołu do wysokości `wys` (słupki: fala przy napełnianiu)
local function slupkiCieczy(g: Frame, obraz: string, wys: number, ile: number): ({ any }, Frame)
	local liquid = new("Frame", { Name = "Liquid", BackgroundTransparency = 1, Size = UDim2.fromOffset(HW, HH), ZIndex = 3 }, g)
	local cols = {}
	local w = HW / ile
	for i = 0, ile - 1 do
		local clip = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.fromOffset(i * w, HH), Size = UDim2.fromOffset(w + 1, wysCieczy(wys)), ZIndex = 3 }, liquid) -- agent Pawła, 14.12 (playtest #7.2): dół słupka na dolnej krawędzi kafla (było: dół lica)
		new("ImageLabel", { BackgroundTransparency = 1, Image = obraz, AnchorPoint = Vector2.new(0, 1),
			Position = UDim2.new(0, -i * w, 1, 0), Size = UDim2.fromOffset(HW, HH), ZIndex = 3 }, clip)
		-- jasna krawędź powierzchni: pasek białego kafla, 4 px od góry słupka
		local topClip = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, Size = UDim2.new(1, 0, 0, 4), ZIndex = 4 }, clip)
		local topImg = new("ImageLabel", { BackgroundTransparency = 1, Image = HEKS.Bialy, ImageColor3 = Color3.new(1, 1, 1),
			Position = UDim2.fromOffset(-i * w, -(FACE_BOT * HH - wys)), Size = UDim2.fromOffset(HW, HH), ZIndex = 4 }, topClip)
		cols[i + 1] = { clip = clip, topImg = topImg, x = -i * w }
	end
	return cols, liquid
end

local function startHold(id: string, auto: boolean?)
	cancelHold(nil)
	if hold then
		return -- poprzedni zakup jeszcze czeka na serwer
	end
	local rec = recs[id]
	local node = rec and rec.node
	if not rec or lvl(id) >= node.max or (node.fork and not auto) then
		return
	end
	local ok, cost = canBuy(node)
	if not ok then
		shake(rec.g)
		return
	end
	local base = staticHeight(node)
	local target = (lvl(id) + 1) / node.max * FACE_H
	if rec.fill then
		rec.fill.Visible = false
	end
	local kolor = kafelGalezi(node)
	local cols, liquid = slupkiCieczy(rec.g, HEKS[kolor], base, COLS)
	local h
	h = { id = id, auto = auto, rec = rec, cols = cols, liquid = liquid, base = base, level = base, splash = 0, hits = 0, t0 = os.clock(),
		wylot = 0, lot = {}, cost = cost, gems0 = gems(), kroplaKolor = GALAZ_KOLOR[kolor]:Lerp(Color3.new(1, 1, 1), 0.45),
		glow0 = rec.glow and rec.glow.ImageTransparency or 1, charge = sound("charge", 0.22, 1.1) }
	h.conn = RunService.RenderStepped:Connect(function(dt)
		local now = os.clock()
		local p = math.clamp((now - h.t0) / HOLD_TIME, 0, 1)
		local eased = p * p * (3 - 2 * p)
		h.level = base + (target - base) * eased
		h.splash = math.max(0, h.splash - dt * 3)
		local amp = 2.2 + 2.6 * p + 4 * h.splash
		for i, col in ipairs(cols) do
			local hgt = math.max(0, h.level + amp * math.sin(now * 9 + i * 0.85) + amp * 0.5 * math.sin(now * 15 - i * 1.6))
			col.clip.Size = UDim2.fromOffset(COL_W + 1, wysCieczy(hgt)) -- agent Pawła, 14.12 (playtest #7.2)
			col.topImg.Position = UDim2.fromOffset(col.x, -(FACE_BOT * HH - hgt))
		end
		rec.sc.Scale = 1.07 + 0.07 * p + math.sin(now * 46) * 0.012 * p
		if rec.glow then
			rec.glow.ImageTransparency = 0.45 - 0.4 * p + math.sin(now * 12) * 0.05
		end
		while h.wylot < GEM_COUNT and now - h.t0 >= h.wylot * GEM_GAP do
			wylotDiamentu(h)
		end
		prowadzLot(h, now)
		if p >= 1 and #h.lot == 0 then
			completeHold()
		end
	end)
	hold = h
end

------------------------------------------------------------ wybór ścieżki klasy (Karol 22.12.2026)
local zamknijWybor: (() -> ())? = nil
local function otworzWybor(id: string)
	local rec = recs[id]
	local node = rec and rec.node
	if not rec or not node.fork or rec.st ~= "open" or not Data.reqMet(node, player) then
		if rec then
			shake(rec.g)
		end
		return
	end
	local ok, cost = canBuy(node)
	local ta, druga
	for _, s in ipairs(Data.PATHS[node.klasa] or {}) do
		if s.id == node.path then
			ta = s
		else
			druga = s
		end
	end
	if not ta or not druga then
		return
	end
	local skille = {}
	for _, nid in ipairs(Data.Order[node.tab]) do
		local n = Data.Nodes[nid]
		if n.path == node.path and n.klasa == node.klasa and n.branch == "Skills" then
			table.insert(skille, if n.super then n.name .. "  (ULTIMATE)" else n.name)
		end
	end
	hoverId = nil
	placeTooltip()
	zamknijWybor = Mapa.wybor(outer, { sciezka = ta, druga = druga, drugaMoja = #Data.ownedPaths(levels, node.klasa) > 0, ikona = ikonaWezla(node.icon), skille = skille, cena = cost, stac = ok,
		tel = CandyOkno.telefon(), diament = Icons.Gem, tak = function()
			zamknijWybor = nil
			startHold(id, true)
		end })
end

------------------------------------------------------------ rysowanie mapy
-- animate: "all" = wszystkie heksy wyskakują od środka (otwarcie, zmiana zakładki),
--          "new" = tylko heksy, których wcześniej nie było (po zakupie); nil = bez animacji
local tloKlucz = ""
local function render(animate: string?, pulseId: string?)
	if not Data.Order[currentTab] then
		return -- zakładka SKILLS nie ma plastra heksów (rysuje ją moduł ZakladkaUmiejetnosci)
	end
	if hold then
		if hold.done then
			hold = nil -- zakup potwierdzony: ciecz znika razem ze starymi heksami
		else
			cancelHold(nil, true)
		end
	end
	nodesLayer:ClearAllChildren()
	recs = {}
	local order = Data.Order[currentTab]
	local states = {}
	local klasa = player:GetAttribute("Class")
	local tel = CandyOkno.telefon()
	-- spód mapy (tabliczki, linie, znak) rysuje się od nowa tylko, gdy coś się w nim zmienia: zakładka, klasa, poziomy,
	-- telefon albo to, na które heksy gracza stać (ruszają się ich groty)
	local stac = {}
	for _, id in ipairs(order) do
		states[id] = stateOf(Data.Nodes[id])
		if states[id] == "open" and canBuy(Data.Nodes[id]) then
			table.insert(stac, id)
		end
	end
	local aktywna = Data.activePath(levels, klasa, player:GetAttribute("SkillPath"))
	local ctx = { data = Data, kit = D, tab = currentTab, klasa = klasa, levels = levels, ikony = Icons, HW = HW, HH = HH, R = R, FACE_CY = FACE_CY, FACE_H = FACE_H,
		aktywna = aktywna, tel = tel, stac = function(node)
			return table.find(stac, node.id) ~= nil
		end, uzyj = function(sciezka)
			if not dragMoved and os.clock() - lastDragEnd > 0.15 and not szczypanie then
				local zd = RS:FindFirstChild("SkillTreePath")
				if zd then
					(zd :: RemoteEvent):FireServer(sciezka)
				end
			end
		end }
	local klucz = table.concat({ currentTab, tostring(klasa), tostring(player:GetAttribute("SkillTree")), tostring(aktywna), tostring(tel), table.concat(stac, ",") }, "|")
	if klucz ~= tloKlucz then
		tloKlucz = klucz
		tloLayer:ClearAllChildren()
		bounds = Mapa.tlo(tloLayer, ctx)
	end
	local nowShown = {}
	for _, id in ipairs(order) do
		-- Karol 20.12 (zadanie: drzewko per klasa), D-320: węzeł tak, jak widzi go klasa gracza — np. BIG PAWS Wojownika to
		-- u Maga SPELL POWER (nazwa, ikona, opis i liczby; id, heks i cena bez zmian)
		local node = Data.forPlayer(Data.Nodes[id], klasa)
		local st = states[id]
		if st then
			nowShown[id] = true
			local l = lvl(id)
			local isRoot = node.depth == 0
			local full = st == "own" and l >= node.max
			local g = new("Frame", { Name = id, AnchorPoint = Vector2.new(0.5, FACE_CY), Position = UDim2.fromOffset(node.x * R, node.y * R),
				Size = UDim2.fromOffset(HW, HH), BackgroundTransparency = 1, ZIndex = 2 }, nil)
			local sc = new("UIScale", {}, g)
			local ok = canBuy(node)
			local cost = if l < node.max then Data.cost(node, l + 1) else 0 -- cenę widać także na zamkniętych heksach
			local spelnia = Data.reqMet(node, player)
			local pauza = l > 0 and Data.isIdle(node, aktywna) -- premia czeka, aż gracz wróci na tę ścieżkę
			local blady = l == 0 and (st == "lock" or not spelnia) -- widać wszystko, ale jeszcze nie można kupić
			local glow: ImageLabel? = nil
			do
				glow = new("ImageLabel", { Name = "Glow", BackgroundTransparency = 1, Image = Icons.HexGlow, AnchorPoint = Vector2.new(0.5, 0.5),
					Position = UDim2.fromOffset(HW / 2, HH / 2), Size = UDim2.fromOffset(HW * 1.4, HH * 1.4),
					ImageColor3 = Color3.fromRGB(255, 208, 40), ImageTransparency = ok and 0.1 or 1, ZIndex = 1 }, g)
				if ok then -- dostępny i stać gracza: złota poświata oddycha
					TS:Create(glow, TweenInfo.new(0.9, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { ImageTransparency = 0.55 }):Play()
				end
			end
			-- wersja 4 kolorów (D-256): biały kafel, kolor gałęzi dopiero po zakupie (ciecz, potem cały kafel)
			local kolor = kafelGalezi(node)
			local obraz = if isRoot and st == "own" then HEKS.Zloty
				elseif full then HEKS[kolor] else HEKS.Bialy
			new("ImageLabel", { Name = "Tile", BackgroundTransparency = 1, Image = obraz, Size = UDim2.fromScale(1, 1),
				ImageColor3 = if st == "soon" then SOON_TINT elseif blady then ZAMK_TINT elseif pauza then PAUZA_TINT else Color3.new(1, 1, 1), ZIndex = 2 }, g)
			local fill: Frame? = nil
			local price: TextLabel? = nil
			local sh = st == "own" and staticHeight(node) or 0
			if sh > 0 then
				local _, ciecz = slupkiCieczy(g, HEKS[kolor], sh, 1)
				ciecz.Name = "Fill"
				fill = ciecz
			end
			do
				local ikona = new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = ikonaWezla(node.icon), ScaleType = Enum.ScaleType.Fit,
					AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(HW / 2, HH * FACE_CY - HW * 0.13),
					Size = UDim2.fromOffset(HW * 0.46, HW * 0.46), ImageTransparency = if st == "soon" then 0.45 elseif blady then 0.38 elseif pauza then 0.3 else 0, ZIndex = 5 }, g)
				local komorka = STAT_KOMORKA[node.icon]
				if komorka then -- statystyka: ikona ze wspólnego zestawu (D-256)
					ikona.Image = STAT_ARKUSZ
					ikona.ImageRectOffset = Vector2.new(komorka[1], komorka[2])
					ikona.ImageRectSize = Vector2.new(STAT_KOM, STAT_KOM)
					ikona.Size = UDim2.fromOffset(HW * 0.4, HW * 0.4)
				elseif node.icon == "HexHero" then -- HERO: głowa kota rasy gracza w medalionie (D-256)
					local glowy = if okPortrety and type(Portrety) == "table" then Portrety.Glowa else nil
					local rasa = player:GetAttribute("Race")
					local glowa = if type(glowy) == "table" then (glowy[rasa] or glowy.Human) else nil
					if glowa then
						ikona.Image = glowa
						ikona.ScaleType = Enum.ScaleType.Crop
						ikona.BackgroundTransparency = 0
						ikona.BackgroundColor3 = Color3.new(1, 1, 1)
						ikona.Size = UDim2.fromOffset(HW * 0.38, HW * 0.38)
						new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, ikona)
						new("UIStroke", { Color = INK, Thickness = 3 }, ikona)
					end
				end
				local nazwa = node.name
				-- Paweł 21.12 (przegląd okien: „BATTLE SPEED x2” miał 4 px na telefonie i 8 px na komputerze): stały rozmiar
				-- zamiast TextScaled, który pod UIScale okna zbija napis do minimum; długa nazwa mniejsza, w dwóch liniach
				-- Karol 22.12 (ścieżki klas): na komputerze jedna linia, dłuższa nazwa odrobinę mniejsza (HW × 0,76)
				local dluga = false
				local rozmiar = math.min(17, math.floor(17 * HW * 0.76 / math.max(1, TextService:GetTextSize(nazwa, 17, Enum.Font.LuckiestGuy, Vector2.new(2000, 200)).X)))
				if tel then
					-- Karol 22.12 (zadanie: przegląd gry na telefonie): jeden rozmiar nazwy (24); ikona wyżej, a przy nazwie
					-- w dwóch liniach mniejsza, żeby nazwa i cena zmieściły się w kaflu
					-- (podział na linie wpisany wprost: samo zawijanie przy UIScale zostawiało „I” z „SKILL SLOT I” w trzeciej linii)
					nazwa = nazwaTel(nazwa)
					dluga = string.find(nazwa, "\n", 1, true) ~= nil
					local bok = HW * (if dluga then 0.33 elseif komorka or node.icon == "HexHero" then 0.37 else 0.42)
					ikona.Size = UDim2.fromOffset(bok, bok)
					ikona.Position = UDim2.fromOffset(HW / 2, HH * FACE_CY - HW * (if dluga then 0.25 else 0.165))
				end
				label(g, nazwa, { Name = "NodeName", AnchorPoint = Vector2.new(0.5, 0.5),
					Position = UDim2.fromOffset(HW / 2, HH * FACE_CY + HW * (if tel then (if dluga then 0.065 else 0.14) elseif dluga then 0.17 else 0.155)),
					Size = UDim2.fromOffset(HW * (if tel then 0.84 else 0.8), HW * (if tel then (if dluga then 0.32 else 0.18) elseif dluga then 0.26 else 0.2)),
					TextSize = if tel then NAZWA_TEL else rozmiar, TextWrapped = false, LineHeight = if tel then 0.85 else 0.9,
					ZIndex = 6 }, 2.5)
				local y2 = HH * FACE_CY + HW * (if tel then (if dluga then 0.275 else 0.3) else 0.32)
				if st == "soon" then
					label(g, "SOON", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(HW / 2, y2), Size = UDim2.fromOffset(HW * 0.5, if tel then 24 else 16),
						TextSize = if tel then DOL_TEL else 15, TextColor3 = Color3.new(1, 1, 1), ZIndex = 6 })
				elseif full then
					label(g, if pauza then "PAUSED" elseif isRoot or node.max == 1 then "OPEN" else "MAX", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(HW / 2, y2),
						Size = UDim2.fromOffset(HW * 0.5, if tel then 24 else 16), TextSize = if tel then DOL_TEL else 15, TextColor3 = Color3.fromRGB(255, 226, 96), ZIndex = 6 }) -- Karol 17.12 (pytanie 246 a)
				elseif not spelnia then
					-- Karol 16.12 (D-292): węzeł na później — zamiast ceny warunek (Strażnik krainy albo poziom)
					local req = Data.requirement(node)
					local zamek = label(g, if req and req.short then req.short else "LOCKED", { Name = "Req", AnchorPoint = Vector2.new(0.5, 0.5),
						Position = UDim2.fromOffset(HW / 2, y2), Size = UDim2.fromOffset(HW * 0.72, 17),
						TextSize = if tel then DOL_TEL else 16, TextColor3 = Color3.fromRGB(255, 150, 140), ZIndex = 6 }) -- Paweł 21.12: stały rozmiar (opis przy nazwie); Karol 23.12: 13 → 16, na monitorze napis miał 10 px
					zamek.Size = UDim2.fromOffset(HW * 0.72, if tel then 24 else 17) -- Karol 17.12 (pytanie 246 a)
				else
					local row = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(HW / 2, y2),
						Size = UDim2.fromOffset(HW * 0.6, if tel then 24 else 17), ZIndex = 6 }, g)
					new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
						VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 4), SortOrder = Enum.SortOrder.LayoutOrder }, row)
					new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.Gem, ScaleType = Enum.ScaleType.Fit,
						Size = if tel then UDim2.fromOffset(25, 22) else UDim2.fromOffset(18, 16), LayoutOrder = 1, ImageTransparency = if blady then 0.3 else 0, ZIndex = 6 }, row)
					price = label(row, Liczby.skrot(cost), { Name = "Price", Size = UDim2.fromOffset(0, if tel then 24 else 17), AutomaticSize = Enum.AutomaticSize.X,
						TextSize = if tel then NAZWA_TEL else 16, TextColor3 = if ok or blady then Color3.new(1, 1, 1) else NO_MONEY, LayoutOrder = 2, ZIndex = 6 }) -- Karol 17.12 (pytanie 246 a)
				end
				-- Karol 22.12 (ścieżki klas): poziom w rogu, kłódka na zamkniętych i podpis „co daje” pod heksem
				if not isRoot and node.max > 1 then
					Mapa.plakietka(g, l, node.max, ctx)
				end
				if blady then
					Mapa.klodka(g, ctx)
				end
				if node.super then
					Mapa.korona(g, ctx)
				end
				Mapa.podpis(g, node, ctx)
			end
			-- pole kliknięcia mniejsze od kafla: prostokąty sąsiednich heksów nie nachodzą na siebie
			local hit = new("TextButton", { Name = "Hit", Text = "", BackgroundTransparency = 1, AutoButtonColor = false,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(HW / 2, HH * FACE_CY), Size = UDim2.fromOffset(HW * 0.72, HH * 0.78),
				ZIndex = 8 }, g)
			local rec = { g = g, sc = sc, glow = glow, node = node, st = st, fill = fill, price = price, hit = hit }
			recs[id] = rec
			hit.MouseEnter:Connect(function()
				if naTelefonie() then
					return -- dotyk: o karcie decyduje UIS.InputBegan (heks pod palcem), nie „najechanie” (Karol 22.12)
				end
				hoverId = id
				g.ZIndex = 3
				if not (hold and hold.id == id) then
					TS:Create(sc, QUICK, { Scale = 1.06 }):Play()
				end
				placeTooltip()
			end)
			hit.MouseLeave:Connect(function()
				-- na dotyku MouseLeave przychodzi po puszczeniu palca: karta zostaje do stuknięcia gdzie indziej (Karol 19.12)
				if hoverId == id and not naTelefonie() then
					hoverId = nil
				end
				g.ZIndex = 2
				cancelHold(id)
				if not (hold and hold.id == id) then
					TS:Create(sc, QUICK, { Scale = 1 }):Play()
				end
				placeTooltip()
			end)
			hit.MouseButton1Down:Connect(function()
				hoverId = id -- telefon: dotknięcie pokazuje dymek
				placeTooltip()
				if node.fork and st == "open" then
					return -- wybór ścieżki: okienko po stuknięciu (Activated), nie przytrzymanie
				end
				if st ~= "open" and st ~= "own" then
					shake(g)
					return
				end
				startHold(id)
			end)
			if node.fork and st == "open" then
				Mapa.stukniecie(hit, function()
					if not dragMoved and os.clock() - lastDragEnd > 0.15 and not szczypanie then
						otworzWybor(id)
					end
				end)
			end
			hit.MouseButton1Up:Connect(function()
				cancelHold(id)
			end)
			g.Parent = nodesLayer

			if pulseId == id then
				sc.Scale = 1.3
				TS:Create(sc, POP, { Scale = 1 }):Play()
			elseif animate == "all" or (animate == "new" and not shown[id]) then
				local target = 1
				sc.Scale = 0
				local delay = animate == "all" and node.depth * 0.07 or 0.12
				TS:Create(sc, TweenInfo.new(0.34, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, delay), { Scale = target }):Play()
			end
		end
	end
	shown = nowShown
	pokazLicznik(gems())
	clampMap()
	placeTooltip()
end

------------------------------------------------------------ wykrzyknik w ekwipunku
local alertIcon: ImageLabel? = nil
local alertTween: Tween? = nil
local function updateAlert()
	if not alertIcon then
		return
	end
	local any = false
	for _, node in pairs(Data.Nodes) do
		if not Data.HiddenTabs[node.tab] and canBuy(node) then
			any = true
			break
		end
	end
	if any and not alertIcon.Visible then
		alertIcon.Visible = true
		alertIcon.Rotation = -12
		alertTween = TS:Create(alertIcon, TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Rotation = 12 })
		alertTween:Play()
	elseif not any and alertIcon.Visible then
		alertIcon.Visible = false
		if alertTween then
			alertTween:Cancel()
			alertTween = nil
		end
	end
end

------------------------------------------------------------ zakładki, otwieranie, zamykanie
-- Karol 18.12 (zadanie: SKILLS na telefonie): na telefonie (CandyOkno.telefon(), okno ok. 0,32 ekranu) pigułki zakładek
-- 160 × 106 px projektu (ok. 50 × 33 px ekranu, napisy ok. 13 px), X 112 px, większe pole licznika Diamentów i „!”.
-- Na komputerze bez zmian (funkcja nic nie robi, dopóki okno nie było w układzie telefonu).
local oknoTel = false
local function ukladOknaTel()
	local tel = CandyOkno.telefon()
	if not tel and not oknoTel then
		return
	end
	oknoTel = tel
	local w, h = if tel then 200 else TAB_W, if tel then 106 else TAB_H
	-- Karol 22.12 (zadanie: ścieżki klas): na telefonie lewy górny róg okna leży pod przyciskami Robloxa (logo, menu, czat),
	-- więc palec nie trafiał w pierwszą zakładkę (z PETS nie dało się wrócić). Trzy zakładki map stoją tam w kolumnie
	-- przy lewym boku okna, pod paskiem Robloxa; gdy z boku brakuje miejsca, wsuwają się na ramę okna.
	local bok = 0
	if tel then
		local s = CandyOkno.skala()
		local lewo = gui.AbsoluteSize.X / 2 + outer.Position.X.Offset - PW * s / 2
		bok = math.max(PX0 + 18 - w / 2, PX0 + (4 - lewo) / s + w / 2)
	end
	-- Karol 2.01.2027 (zadanie: uwagi graczy): na telefonie SKILLS stykało się z banerem i z licznikiem Diamentów. Licznik
	-- przesuwa się o 80 px w stronę X, a pigułka SKILLS ma tam szerokość pozostałych zakładek
	local odsun = if tel then 80 else 0
	gemBox.Position, gemIcon.Position = P(1546 + odsun, 143), P(1474 + odsun, 143)
	for i, tab in ipairs(zakladki) do
		local tb = tabButtons[tab.id]
		if tb then
			tb.b.Size = UDim2.fromOffset(if tab.id == "Skills" and not tel then TAB_SZER.Skills else w, h)
			tb.b.Position = if tel then (if tab.id == "Skills" then P(1413, 141) else P(bok, 300 + (i - 1) * (h + 14)))
				else P(TAB_X[tab.id] or (200 + (i - 1) * (w + 10)), 141)
			tb.t.Size = if tel then UDim2.fromScale(0.9, 0.5) else UDim2.fromScale(0.8, 0.62)
		end
	end
	closeButton.Size = if tel then UDim2.fromOffset(112, 112) else UDim2.fromOffset(96, 96)
	gemText.Size = if tel then UDim2.fromScale(0.7, 0.86) else UDim2.fromScale(0.66, 0.66)
	if skillsAlert then
		skillsAlert.Size = if tel then UDim2.fromOffset(48, 48) else UDim2.fromOffset(30, 30)
	end
end

local function selectTab(tab: string)
	currentTab = tab
	hoverId = nil
	fxLayer:ClearAllChildren()
	for id, tb in pairs(tabButtons) do
		Male.ustawCzesc(tb.b, if id == tab then ZAK_ZOLTA else ZAK_NIEB)
	end
	-- SKILLS (D-279): pole mapy i jego podpowiedzi chowają się, w ich miejscu zakładka z modułu
	local naSkills = tab == "Skills"
	content.Visible = not naSkills
	hint.Visible = not naSkills
	hintHold.Visible = not naSkills
	ukladWskazowek() -- Karol 17.12 (zadanie: napisy na telefonie, pytanie 246 a)
	ukladOknaTel() -- Karol 18.12 (zadanie: SKILLS na telefonie)
	if naSkills then
		cancelHold(nil, true)
		dragging = false
		tip.Visible = false
	end
	if skills then
		skills.pokaz(naSkills)
	end
	updateSkillsAlert()
	if naSkills then
		return
	end
	shown = {}
	tloKlucz = ""
	render("all")
	-- na start całe widoczne drzewo mieści się w oknie (makieta 05); na dotyku nie mniej niż 1.0, żeby heks dało się trafić palcem
	local dotyk = UIS.TouchEnabled and not UIS.MouseEnabled
	local view = widok()
	local bw, bh = bounds.maxX - bounds.minX, bounds.maxY - bounds.minY -- razem z tabliczkami
	local pasuje = math.min((view.X - 24) / bw, (view.Y - 24) / bh) / (view.X / DESIGN_W)
	zoom = math.clamp(math.min(if dotyk then 1.5 else 1.2, if dotyk then math.max(pasuje, 1) else pasuje), ZOOM_MIN, ZOOM_MAX)
	-- Karol 17.12 (zadanie: napisy na telefonie, pytanie 246 a): na telefonie bliżej — nazwy heksów czytelne bez szczypania
	if CandyOkno.telefon() then
		zoom = math.clamp(math.max(pasuje, ZOOM_TEL), ZOOM_MIN, ZOOM_MAX_TEL)
	end
	applyScale()
	centerMap()
	if CandyOkno.telefon() then
		-- telefon: całość się nie mieści, więc na środku staje heks, na który gracza stać (potem dostępny, potem początek)
		local cel, waga = nil, 0
		for i, id in ipairs(Data.Order[tab]) do
			local rec = recs[id]
			local w = if not rec then 0 elseif rec.st == "open" and canBuy(rec.node) then 3 elseif rec.st == "open" then 2 elseif i == 1 then 1 else 0
			if w > waga then
				cel, waga = rec.node, w
			end
		end
		if cel then
			local cx, cy = cel.x * R, cel.y * R
			for _, rec in pairs(recs) do
				-- otwarty wybór ścieżki: na środku rozwidlenie, żeby było widać obie drogi naraz
				if rec.node.fork and rec.st == "open" and Data.reqMet(rec.node, player) then
					cx, cy = rec.node.x * R - HW * 0.9, 0
				end
			end
			local sc = scaleNow()
			map.Position = UDim2.fromOffset(view.X / 2 - cx * sc, view.Y / 2 - cy * sc)
		end
	end
	clampMap()
end

for id, tb in pairs(tabButtons) do
	tb.b.Activated:Connect(function()
		if currentTab ~= id then
			selectTab(id)
		end
	end)
end

-- skok z zakładki SKILLS do heksa węzła w PLAYER (zamknięty slot → SKILL SLOT, UPGRADE / UNLOCK → umiejętność):
-- mapa ustawia heks na środku, heks podskakuje ze złotym pierścieniem, a karta podpowiedzi mówi, ile kosztuje.
-- Węzeł jeszcze niewidoczny na mapie (np. SKILL SLOT III przed slotem II) → najbliższy widoczny przodek.
local skokId = 0
pokazWezel = function(id: string)
	local zakladka = if Data.Nodes[id] then Data.Nodes[id].tab else "Class" -- Karol 22.12: umiejętności leżą w zakładce klasy
	if currentTab ~= zakladka then
		selectTab(zakladka)
	end
	local cel: string? = id
	while cel and not recs[cel] do
		local n = Data.Nodes[cel]
		cel = n and n.parent or nil
	end
	if not cel then
		return
	end
	local node = Data.Nodes[cel]
	local view = widok()
	local sc = scaleNow()
	map.Position = UDim2.fromOffset(view.X / 2 - node.x * R * sc, view.Y / 2 - node.y * R * sc)
	clampMap()
	skokId += 1
	local moj = skokId
	task.delay(0.45, function() -- po animacji wyskakiwania heksów z selectTab
		local rec = recs[cel :: string]
		if moj ~= skokId or currentTab ~= zakladka or not rec or not gui.Enabled then
			return
		end
		rec.sc.Scale = 1.3
		TS:Create(rec.sc, POP, { Scale = 1 }):Play()
		ring(node.x * R, node.y * R, GOLD, 2.4, 0.7)
		hoverId = cel
		placeTooltip()
	end)
end

local closing = false
-- Karol 17.12 (zadanie: UI na telefonie — miganie przy otwieraniu okien): pomiar na telefonie w Studio — po każdym
-- otwarciu 16 kafli heksów doczytywało się na oczach gracza przez ok. 0,27 s. Teraz płyta okna (Holder) czeka ukryta,
-- aż widoczne obrazki będą gotowe (rozgrzewane 1 × 1 px jak w PreloadUI), najdłużej CZEKAJ_NA_GRAFIKI s; tło
-- ściemnia się od razu. Ten sam sposób co w CandyRama (sklep, Index, kuźnia). Atrybuty gui: CzekanieMs, BrakiGrafik.
local CZEKAJ_NA_GRAFIKI = 0.6
local nrOtwarcia, zleObrazki = 0, {} :: { [string]: boolean }
local function pokazGdyGotowe()
	nrOtwarcia += 1
	local nr = nrOtwarcia
	local ids, byl = {}, {}
	for _, d in ipairs(holder:GetDescendants()) do
		if (d:IsA("ImageLabel") or d:IsA("ImageButton")) and not (d :: any).IsLoaded and (d :: any).ImageTransparency < 0.95 then
			local id = (d :: any).Image
			local widoczny = true
			local p: Instance? = d
			while p and p ~= holder do
				if p:IsA("GuiObject") and not p.Visible then
					widoczny = false
					break
				end
				p = p.Parent
			end
			if widoczny and id ~= "" and not byl[id] and not zleObrazki[id] then
				byl[id] = true
				table.insert(ids, id)
			end
		end
	end
	gui:SetAttribute("BrakiGrafik", #ids)
	if #ids == 0 then
		gui:SetAttribute("CzekanieMs", 0)
		holder.Visible = true
		return
	end
	holder.Visible = false
	local etykiety = {}
	for _, id in ipairs(ids) do
		table.insert(etykiety, new("ImageLabel", { Name = "Podgrzewanie", BackgroundTransparency = 1, Size = UDim2.fromOffset(1, 1),
			ImageTransparency = 0.99, Image = id }, gui))
	end
	task.spawn(function()
		local t0 = os.clock()
		while os.clock() - t0 < CZEKAJ_NA_GRAFIKI do
			local gotowe = true
			for _, l in ipairs(etykiety) do
				if not l.IsLoaded then
					gotowe = false
					break
				end
			end
			if gotowe then
				break
			end
			task.wait()
		end
		for _, l in ipairs(etykiety) do
			if not l.IsLoaded then
				zleObrazki[l.Image] = true
			end
			l:Destroy()
		end
		gui:SetAttribute("CzekanieMs", math.floor((os.clock() - t0) * 1000))
		if nr == nrOtwarcia then
			holder.Visible = true
		end
	end)
end
-- Karol 17.12 (zadanie 74): open(tab) — "Skills" otwiera od razu zakładkę SKILLS (podgląd slotów w oknie ekwipunku);
-- bez argumentu (albo z argumentami Activated) jak dotąd PLAYER
local zwrotPokazany = false
local function open(tab: any?)
	local naStart = if tab == "Skills" and tabButtons["Skills"] then "Skills" elseif player:GetAttribute("Class") then "Class" else "Player"
	readLevels()
	closing = false
	gui.Enabled = true
	backdrop.BackgroundTransparency = 0.45
	animScale.Scale = 1
	holder.Visible = false -- do sprawdzenia grafik po zbudowaniu kafli (Karol 17.12, opis wyżej)
	task.defer(function()
		selectTab(naStart) -- Karol 17.12 (zadanie 74): było selectTab("Player")
		pokazGdyGotowe()
		-- Karol 22.12 (ścieżki klas): stare drzewko oddało Diamenty za heksy, których już nie ma (serwer, raz na zapis)
		local zwrot = player:GetAttribute("DrzewkoZwrot")
		if not zwrotPokazany and typeof(zwrot) == "number" and zwrot > 0 then
			zwrotPokazany = true
			task.wait(0.8)
			showToast("NEW SKILL TREE! YOU GOT " .. Liczby.skrot(zwrot) .. " DIAMONDS BACK")
		end
	end)
end

local function close()
	if closing or not gui.Enabled then
		return
	end
	closing = true
	dragging = false
	cancelHold(nil, true)
	if zamknijWybor then
		zamknijWybor()
		zamknijWybor = nil
	end
	tip.Visible = false
	TS:Create(backdrop, TweenInfo.new(0.15), { BackgroundTransparency = 1 }):Play()
	local t = TS:Create(animScale, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.85 })
	t.Completed:Connect(function()
		if closing then
			gui.Enabled = false
		end
	end)
	t:Play()
end

closeButton.MouseEnter:Connect(function()
	TS:Create(closeScale, QUICK, { Scale = 1.1 }):Play()
end)
closeButton.MouseLeave:Connect(function()
	TS:Create(closeScale, QUICK, { Scale = 1 }):Play()
end)
-- Paweł 30.11: okno zamyka TYLKO X (i ponowne SKILLS w HUD). Wcześniej zamykało je kliknięcie tła — a że mapa nie
-- zatrzymuje kliknięć, każde puszczenie myszy na plastrze trafiało w tło i okno znikało w trakcie przeciągania.
closeButton.Activated:Connect(close)

------------------------------------------------------------ zmiany stanu z serwera
local function refresh()
	local before = levels
	readLevels()
	updateAlert()
	-- odblokowana umiejętność albo slot: powiedz graczowi, gdzie ją założy (zakładka SKILLS, D-279) — pigułka podskakuje
	for id, l in pairs(levels) do
		local node = Data.Nodes[id]
		if node and node.both and l >= 1 and (before[id] or 0) == 0 and gui.Enabled then
			showToast("BOTH PATHS ARE ALWAYS ON NOW!") -- D-325
		elseif node and node.fork and l >= 1 and (before[id] or 0) == 0 and gui.Enabled then
			showToast(if #Data.ownedPaths(levels, node.klasa) > 1 then node.name .. " UNLOCKED! MIX SKILLS OR SWITCH PATHS"
				else "YOU ARE " .. (if string.find(node.name, "^[AEIOU]") then "AN " else "A ") .. node.name .. " NOW!")
		elseif node and node.branch == "Skills" and l >= 1 and (before[id] or 0) == 0 and gui.Enabled then
			local gdzie = if skills then " EQUIP IT IN THE SKILLS TAB" else ""
			showToast(node.stat == "SkillSlots" and ("SKILL SLOT UNLOCKED!" .. (if skills then " FILL IT IN THE SKILLS TAB" else ""))
				or ("NEW SKILL: " .. node.name .. "!" .. gdzie))
			podskokSkills()
		end
	end
	updateSkillsAlert()
	if gui.Enabled then
		render("new", pendingPulse)
		pendingPulse = nil
	end
	-- Karol 2.01.2027 (zadanie: poradnik v3, zdjęcia z telefonu): po odblokowaniu ostatniego poziomu karta „UNLOCKED” sama
	-- się zamyka — na telefonie zasłaniała sąsiedni heks, na który pokazuje strzałka poradnika
	local id = hoverId
	local node = id and Data.Nodes[id]
	if node and gui.Enabled and CandyOkno.telefon() and lvl(id) >= node.max and (before[id] or 0) < node.max then
		task.delay(0.9, function()
			if hoverId == id then
				hoverId = nil
				placeTooltip()
			end
		end)
	end
end
player:GetAttributeChangedSignal("SkillTree"):Connect(refresh)
player:GetAttributeChangedSignal("Class"):Connect(function() -- inna klasa = inne ścieżki i nazwa pierwszej zakładki
	if tabButtons.Class then
		tabButtons.Class.t.Text = tytulZakladki({ id = "Class", title = "CLASS" })
	end
	refresh()
end)
player:GetAttributeChangedSignal("SkillPath"):Connect(function() -- inna ścieżka: które heksy stałe działają (Karol 22.12)
	refresh()
	local id = player:GetAttribute("SkillPath")
	if gui.Enabled and #Data.ownedPaths(levels, player:GetAttribute("Class")) > 1 then
		for _, s in ipairs(Data.PATHS[player:GetAttribute("Class")] or {}) do
			if s.id == id then
				showToast(s.name .. " PATH IS ON!")
			end
		end
	end
end)
-- D-287, agent Karola 16.12: spełniony warunek węzła (np. pokonany Strażnik) odblokowuje zakup bez ponownego otwierania
do
	local atrybuty: { [string]: boolean } = {}
	for _, node in pairs(Data.Nodes) do
		local req = Data.requirement(node)
		if req and not atrybuty[req.attr] then
			atrybuty[req.attr] = true
			player:GetAttributeChangedSignal(req.attr):Connect(refresh)
		end
	end
end
player:GetAttributeChangedSignal("Gems"):Connect(function()
	updateAlert()
	if not hold then
		pokazLicznik(gems())
	end
	if gui.Enabled and not hold then
		render(nil) -- ceny zmieniają kolor (stać / nie stać)
	end
end)

------------------------------------------------------------ wejścia: HUD „Skills” i ikonka w ekwipunku
task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if e and e:IsA("BindableEvent") then
		e.Event:Connect(function(name)
			if name == "Skills" then
				if gui.Enabled and not closing then
					close()
				else
					open()
				end
			elseif name == "SkillsTab" then
				-- Karol 17.12 (zadanie 74): podgląd slotów umiejętności w oknie ekwipunku → drzewko na zakładce SKILLS
				if gui.Enabled and not closing then
					selectTab("Skills")
				else
					open("Skills")
				end
			end
		end)
	end
end)

task.spawn(function()
	local eq = pg:WaitForChild("EquipmentPanel")
	local btn = eq:WaitForChild("Panel"):WaitForChild("Character"):WaitForChild("SkillTreeButton", 30)
	if not btn then
		return
	end
	alertIcon = btn:WaitForChild("Alert")
	local sc = btn:FindFirstChildWhichIsA("UIScale")
	btn.MouseEnter:Connect(function()
		if sc then
			TS:Create(sc, QUICK, { Scale = 1.06 }):Play()
		end
	end)
	btn.MouseLeave:Connect(function()
		if sc then
			TS:Create(sc, QUICK, { Scale = 1 }):Play()
		end
	end)
	btn.Activated:Connect(open)
	readLevels()
	updateAlert()
end)

------------------------------------------------------------ wczytanie grafik z góry
task.spawn(function()
	local holder = new("Folder", { Name = "Preload" }, nil)
	local list = table.clone(art)
	for name, id in pairs(Icons) do
		if string.sub(name, 1, 3) == "Hex" or name == "Gem" then
			table.insert(list, new("ImageLabel", { Image = id }, holder))
		end
	end
	for _, id in pairs(HEKS) do
		if type(id) == "string" then
			table.insert(list, new("ImageLabel", { Image = id }, holder))
		end
	end
	for _, id in { D.Groty or "", Kit.Ikona.Klodka } do
		table.insert(list, new("ImageLabel", { Image = id }, holder))
	end
	for _, id in pairs(IKONY_KIT) do
		table.insert(list, new("ImageLabel", { Image = id }, holder))
	end
	holder.Parent = gui
	pcall(function()
		game:GetService("ContentProvider"):PreloadAsync(list)
	end)
	holder:Destroy()
end)

readLevels()
