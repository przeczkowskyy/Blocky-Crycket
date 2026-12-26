--!strict
--[[
	QuestyClient — wysuwana szuflada questów po prawej stronie ekranu (Paweł 25.11). GUI: HUD/QuestDrawer
	(src/gui/HUD.model.json, tools/hud_pety_build_gui.py). Zakładka ze strzałką wysuwa panel zza krawędzi ekranu
	i chowa go z powrotem; zastępuje dawny przycisk „Quests” w HUD.

	Treść: questy wybrane przez gracza na tablicy questów (do 3) — podaje je src/client/OknoQuestowClient.client.luau
	z serwera src/server/Questy.server.luau. Bez wybranych questów szuflada mówi, gdzie je wziąć.

	Dla innych skryptów: ReplicatedStorage.QuestyPanel (BindableFunction, tylko klient)
	  :Invoke("ustaw", { { nazwa, opis, postep, cel, nagroda, waluta = "fish" | "gems", gotowe } … })  — do 3 wierszy
	  :Invoke("otworz") / :Invoke("zamknij")
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")

local player = Players.LocalPlayer
local hud = player:WaitForChild("PlayerGui"):WaitForChild("HUD") :: ScreenGui
local drawer = hud:WaitForChild("QuestDrawer") :: Frame
local tab = drawer:WaitForChild("Tab") :: ImageButton
local TAB_X = tab.Position.X.Scale -- Karol 19.12: zakładka przesuwana przy zamkniętej szufladzie (opis przy ustaw)
local WYSUN = tab.Image
local SCHOWAJ = (drawer:WaitForChild("TabOpenArt") :: ImageLabel).Image
local IKONY = { fish = "rbxassetid://140692028894580", gems = "rbxassetid://130974323293639" }
local RUCH = TweenInfo.new(0.28, Enum.EasingStyle.Quart, Enum.EasingDirection.Out)

type Quest = { nazwa: string, opis: string, postep: number, cel: number, nagroda: number, waluta: string, gotowe: boolean? }
local questy: { Quest } = {}

-- Candy Sky (D-249, makieta 38, tools/hud_candy_build_gui.py): wiersz z paskiem postępu, plakietka READY, czerwona
-- kropka na zakładce, panel tak wysoki, ile jest questów. Rozpoznawany po plakietce Ready; bez niej dawna szuflada.
local candy = drawer:FindFirstChild("Ready") ~= nil
local Liczby = if candy then require(RS:WaitForChild("Shared"):WaitForChild("Liczby")) else nil
local SZUFLADA_W, SZUFLADA_H = 512, 542 -- wymiary z buildera (px na ekranie 1080)
local gotowych = 0
local otwarta = false
-- środek zakładki w pionie (ułamek wysokości szuflady); gdzie naprawdę stoi, liczy zakladkaY (niżej)
local tabSrodek = tab.Position.Y.Scale
local zakladkaY: () -> (number, number) = function()
	return tabSrodek, 0
end

local function kropka()
	if not candy then
		return
	end
	local dot = tab:FindFirstChild("Dot") :: Frame?
	if dot then
		-- Karol 16.12 (D-292): gdy coś czeka na odbiór przy tablicy, zakładka ma czerwone „!” (Wykrzykniki.client) — bez kropki
		dot.Visible = gotowych > 0 and not otwarta and player:GetAttribute("Wykrzyknik_Questy") ~= true
		local licznik = dot:FindFirstChild("Count") :: TextLabel?
		if licznik then
			licznik.Text = tostring(gotowych)
		end
	end
end

player:GetAttributeChangedSignal("Wykrzyknik_Questy"):Connect(kropka)

local function rysujCandy()
	local n = math.min(#questy, 3)
	gotowych = 0
	for i = 1, 3 do
		local w = drawer:WaitForChild("Quest" .. i) :: Frame
		local q = questy[i]
		w.Visible = q ~= nil
		if q then
			local gotowe = q.gotowe or q.postep >= q.cel
			if gotowe then
				gotowych += 1
			end
			local pasek = w:WaitForChild("Bar") :: Frame
			local wyp = pasek:WaitForChild("Fill") :: Frame
			local u = math.clamp(q.postep / math.max(q.cel, 1), 0, 1);
			(w:WaitForChild("Name") :: TextLabel).Text = q.nazwa;
			(w:WaitForChild("Desc") :: TextLabel).Text = q.opis;
			(pasek:WaitForChild("Text") :: TextLabel).Text = (Liczby :: any).ulamek(math.min(q.postep, q.cel), q.cel)
			wyp.Visible = u > 0
			wyp.Size = UDim2.fromScale(u, 1)
			wyp.BackgroundColor3 = if gotowe then Color3.fromRGB(255, 200, 46) else Color3.fromRGB(98, 208, 86);
			(w:WaitForChild("Reward") :: TextLabel).Text = "+" .. (Liczby :: any).skrot(q.nagroda);
			(w:WaitForChild("RewardIcon") :: ImageLabel).Image = IKONY[q.waluta] or "";
			(w:WaitForChild("Check") :: Frame).Visible = gotowe
			w.BackgroundColor3 = if gotowe then Color3.fromRGB(236, 252, 226) else Color3.fromRGB(250, 253, 255)
			local obrys = w:FindFirstChildOfClass("UIStroke")
			if obrys then
				obrys.Color = if gotowe then Color3.fromRGB(120, 200, 96) else Color3.fromRGB(132, 178, 214)
			end
		end
	end
	(drawer:WaitForChild("Empty") :: Frame).Visible = n == 0
	local ready = drawer:WaitForChild("Ready") :: Frame
	ready.Visible = gotowych > 0;
	(ready:WaitForChild("Text") :: TextLabel).Text = gotowych .. " READY"
	-- panel kończy się pod ostatnim wierszem; zakładka trzyma się środka widocznej części
	local wys = if n == 0 then 96 + 150 + 14 else 96 + n * 144 + 14
	local panel = drawer:WaitForChild("Panel") :: Frame
	panel.Size = UDim2.new(1, panel.Size.X.Offset, wys / SZUFLADA_H, 0) -- Karol 19.12: X offset = tło do krawędzi ekranu
	tabSrodek = wys / SZUFLADA_H / 2
	tab.Position = UDim2.new(tab.Position.X.Scale, tab.Position.X.Offset, zakladkaY())
	local rog = panel:FindFirstChildOfClass("UICorner")
	if rog then
		rog.CornerRadius = UDim.new(36 / math.min(SZUFLADA_W, wys), 0)
	end
	kropka()
end

local function rysuj()
	if candy then
		rysujCandy()
		return
	end
	for i = 1, 3 do
		local w = drawer:WaitForChild("Quest" .. i) :: Frame
		local q = questy[i]
		w.Visible = q ~= nil or i == 1
		if not q and i == 1 then
			-- pusta szuflada: podpowiedź, skąd wziąć questy
			(w:WaitForChild("Name") :: TextLabel).Text = "NO QUESTS YET";
			(w:WaitForChild("Progress") :: TextLabel).Text = "Pick up to 3 at the quest board";
			(w:WaitForChild("Check") :: TextLabel).Text = "";
			(w:WaitForChild("Reward") :: TextLabel).Text = "";
			(w:WaitForChild("RewardIcon") :: ImageLabel).Image = ""
		elseif q then
			local gotowe = q.gotowe or q.postep >= q.cel;
			(w:WaitForChild("Name") :: TextLabel).Text = q.nazwa;
			(w:WaitForChild("Progress") :: TextLabel).Text = string.format("%s  %d/%d", q.opis, math.min(q.postep, q.cel), q.cel);
			(w:WaitForChild("Check") :: TextLabel).Text = if gotowe then "✓" else "";
			(w:WaitForChild("Reward") :: TextLabel).Text = tostring(q.nagroda);
			(w:WaitForChild("RewardIcon") :: ImageLabel).Image = IKONY[q.waluta] or ""
		end
	end
end

-- Karol 19.12 (zadanie: uwagi z gry na telefonie, „pole questów po prawej powinno być przyklejone do boku ekranu”):
-- HUD leży w bezpiecznym obszarze (ScreenInsets = CoreUISafeInsets), więc na telefonach z wycięciem szuflada wisiała
-- ok. 47–59 px od prawej krawędzi. Teraz otwarta szuflada stoi przy krawędzi bezpiecznego obszaru (treść nie wchodzi
-- pod wycięcie), a jej tło sięga samej krawędzi ekranu (HUD bez przycinania do bezpiecznego obszaru). Zamknięta
-- szuflada chowa się cała za ekran, a zakładka zostaje przy krawędzi bezpiecznego obszaru: w poziomie wycięcie
-- telefonu (kropla, wyspa) wypada na środku boku ekranu — dokładnie na wysokości zakładki.
local CandyOknoMod = require(RS:WaitForChild("Shared"):WaitForChild("CandyOkno"))
local function prawyMargines(): number
	-- prawa krawędź HUD (bezpiecznego obszaru) z położenia samej szuflady: kotwica X = 1 + przesunięcie
	local prawaHud = drawer.AbsolutePosition.X + drawer.AbsoluteSize.X - drawer.Position.X.Offset
	local prawaEkranu = CandyOknoMod.prawaKrawedz()
	if not prawaEkranu or drawer.AbsoluteSize.X < 2 then
		return 0
	end
	return math.max(0, math.floor(prawaEkranu - prawaHud + 0.5))
end

-- Karol 26.12.2026 (zadanie: uwagi z telefonu, „strzałka do rozsuwania questów musi być na krańcu ekranu”): zakładka stoi
-- przy samej krawędzi ekranu, a nie obszaru bezpiecznego. Gdy telefon jest obrócony wycięciem w prawo (LandscapeLeft =
-- dół telefonu po lewej), aparat zasłoniłby strzałkę, więc zamknięta zakładka stoi wtedy wyżej, nad wycięciem.
-- Roblox zmienia CurrentScreenOrientation przy obrocie telefonu, więc zakładka przestawia się sama.
local ekranGracza = player:WaitForChild("PlayerGui") :: PlayerGui
local function wyciecieZPrawej(): boolean
	return ekranGracza.CurrentScreenOrientation == Enum.ScreenOrientation.LandscapeLeft
end
-- wycięcie (iPhone: do 162 pkt z 390 wysokości, na środku boku) zaczyna się najwyżej na 29% wysokości ekranu
local NAD_WYCIECIEM = 0.28
zakladkaY = function(): (number, number)
	local kam = workspace.CurrentCamera
	if otwarta or not kam or not wyciecieZPrawej() or prawyMargines() <= 0 then
		return tabSrodek, 0
	end
	local goraEkranu = -game:GetService("GuiService"):GetGuiInset().Y -- AbsolutePosition liczy się od dołu paska Robloxa
	local srodek = goraEkranu + kam.ViewportSize.Y * NAD_WYCIECIEM - tab.AbsoluteSize.Y / 2
	return 0, math.floor(srodek - drawer.AbsolutePosition.Y)
end

local function ustaw(animuj: boolean)
	kropka()
	local y = drawer.Position.Y
	local w = drawer.AbsoluteSize.X
	local m = prawyMargines()
	local tlo = drawer:FindFirstChild("Panel") :: Frame?
	if tlo then
		-- tło dalej w prawo o margines i o zapas na zaokrąglone rogi (te wypadają za ekran)
		tlo.Size = UDim2.new(1, m + math.floor(w * 0.1), tlo.Size.Y.Scale, tlo.Size.Y.Offset)
	end
	if m > 0 then
		pcall(function()
			hud.ClipToDeviceSafeArea = false
		end)
	end
	local cel, celZakladki
	local tys, tyo = zakladkaY()
	if otwarta then
		cel = UDim2.new(1, 0, y.Scale, y.Offset)
		celZakladki = UDim2.new(TAB_X, 0, tys, tyo)
	elseif m > 0 then
		-- szuflada cała za ekranem (z tłem), zakładka przy krawędzi ekranu (prawy obrys zakładki tuż za nią)
		cel = UDim2.new(1, w + m + 2, y.Scale, y.Offset)
		celZakladki = UDim2.new(0, 1, tys, tyo)
	else
		cel = UDim2.new(1, math.floor(w * 0.98), y.Scale, y.Offset)
		celZakladki = UDim2.new(TAB_X, 0, tys, tyo)
	end
	tab.Image = if otwarta then SCHOWAJ else WYSUN
	drawer:SetAttribute("Otwarta", otwarta) -- Karol 22.12: przycisk AUTO na telefonie odsuwa się od otwartej szuflady
	if animuj then
		TS:Create(drawer, RUCH, { Position = cel }):Play()
		TS:Create(tab, RUCH, { Position = celZakladki }):Play()
	else
		drawer.Position = cel
		tab.Position = celZakladki
	end
end

local skala = tab:FindFirstChildWhichIsA("UIScale")
tab.Activated:Connect(function()
	otwarta = not otwarta
	ustaw(true)
	if skala then
		skala.Scale = 0.88
		TS:Create(skala, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
end)
drawer:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
	ustaw(false)
end)
hud:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
	ustaw(false)
end)
ekranGracza:GetPropertyChangedSignal("CurrentScreenOrientation"):Connect(function() -- Karol 26.12: obrót telefonu
	ustaw(false)
end)

-- Paweł 23.12.2026: ukończony quest od razu mówi o sobie (dawniej tylko „!” na zakładce szuflady). Tylko quest, który
-- gracz widział wcześniej jako nieukończony — gotowy od wczoraj nie wyskakuje przy wejściu do gry ani po przypięciu.
local wToku: { [string]: boolean } = {}
local function glosGotowe()
	for _, q in ipairs(questy) do
		local k = tostring(q.nazwa) .. "|" .. tostring(q.cel)
		if not (q.gotowe or q.postep >= q.cel) then
			wToku[k] = true
		elseif wToku[k] then
			wToku[k] = nil
			local Kom = require(script.Parent:WaitForChild("CandyKomunikaty")) :: any
			Kom.pokaz("QUEST DONE! " .. tostring(q.nazwa), { rodzaj = "nagroda", czas = 4.5, klucz = "quest" .. k })
		end
	end
end

local api = Instance.new("BindableFunction")
api.Name = "QuestyPanel"
api.OnInvoke = function(polecenie: any, a: any)
	if polecenie == "ustaw" and type(a) == "table" then
		questy = a
		rysuj()
		glosGotowe()
	elseif polecenie == "otworz" or polecenie == "zamknij" then
		otwarta = polecenie == "otworz"
		ustaw(true)
	end
	return true
end
api.Parent = RS

-- bazar Karola (tablica w karczmie) woła dawny przycisk „Quests” — otwieramy wtedy szufladę
task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if e and e:IsA("BindableEvent") then
		e.Event:Connect(function(nazwa)
			if nazwa == "Quests" and not otwarta then
				otwarta = true
				ustaw(true)
			end
		end)
	end
end)

rysuj()
ustaw(false)
