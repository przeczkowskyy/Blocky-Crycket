--[[
	KrolBramy — król przy Bramie Leśnej i scenka „król daje klucz” (ModuleScript; używa go tylko KlientBramy).
	Zastępuje poglądową scenkę Pawła z 29.11 (src/client/KluczOdStraznikaClient — przeniesiona do pakietu bramy za zgodą
	Pawła; lista uwag: B&C/Produkcja/Raport dla Karola 2026-11-29 — zmiany u Pawła.md, sekcja 2).

	Król to NPC z modułu swiat/postacie/npc_krol.py (Blender: plansze i film rzutu), złożony u klienta z klocków modułem
	RigNpc pakietu npc_gra (kopia w Moduly) z danych RigKrola (swiat/brama_klodka/dane_krola.py) — klipy spoczynek,
	powitanie i rzut (sięga za plecy, pokazuje klucz, zamach z przeniesieniem ciężaru i uniesioną nogą, krok i rzut nad
	głową). Klucz, kłódka i ogniwa to modele z Blendera (ScenkaBramy.klucz / zbudujZamek, swiat/postacie/klucze_bram.py).

	Przebieg (wszystko lokalnie u gracza, jedno ujęcie po drugim):
		1. gracz podchodzi do króla z wykrzyknikiem (D.krol.zasieg_startu) — sterowanie i kamera przechodzą na scenkę;
		1b. (14.12.2026, D-274) król z bliska mówi jedno zdanie o porwanej kotce — napis w dolnym pasie kinowym
		   (D.teksty.krol_kotka, D.krol.kotka_s; pusty tekst = bez tego ujęcia);
		2. król odwraca się do kota, sięga za plecy, pokazuje klucz (dymek TAKE THIS KEY!), bierze zamach i rzuca;
		3. klucz leci łukiem, kot łapie go obiema łapami (GOT IT!) — w tej chwili klient prosi serwer o klucz
		   („kluczOdKrola”: klucz przyznaje król, nie serwer po 5 s); kot unosi klucz i biegnie pod kłódkę;
		4. kot skacze, wbija klucz w kłódkę i wisi na nim — klient prosi o otwarcie („otworz”), a po odpowiedzi „scenka”
		   gra dalszy ciąg scenki bramy od przekręcenia (ScenkaBramy, D.scena.kontynuacja): klucz się przekręca, kot
		   przechyla się z nim, kłódka pęka, kot spada, łańcuchy opadają, wrota się otwierają;
		5. król żegna się (GOOD LUCK!), wiruje i znika w iskrach; kamera wraca za gracza, sterowanie wraca.
	Ruch łap kota: klipy jako KeyframeSequence na awatarze gracza (rejestrowane w KeyframeSequenceProvider — działa
	w Studio, jak klipy kotów ras); kot ras Pawła (KotRasySwiatClient) przepisuje pozę stawów awatara, gdy skrypt Animate
	postaci jest wyłączony (gałąź „skrypt przejął awatara”; dawniej też trening AFK, który wypadł z gry 30.11.2026).
	Bez kota widać zwykły awatar.
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Moduly = script.Parent
local RigNpc = require(Moduly:WaitForChild("RigNpc"))
local RIG = require(Moduly:WaitForChild("RigKrola"))
local S = require(Moduly:WaitForChild("ScenkaBramy"))
local Kot = require(Moduly:WaitForChild("KotScenki"))
local kotGracza = Kot.kotGracza

local K = {}
local gracz = Players.LocalPlayer
local UP = Vector3.yAxis
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local TUSZ = Color3.fromRGB(46, 32, 34)
local POMARANCZ, NIEBIESKI, ZIELONY = Color3.fromRGB(240, 138, 29), Color3.fromRGB(47, 155, 232), Color3.fromRGB(96, 196, 84)
local ISKRY = "rbxasset://textures/particles/sparkles_main.dds"
local DYM = "rbxasset://textures/particles/smoke_main.dds"
-- klucz w pięści: główka wzdłuż −Z dłoni (przy przedramieniu do przodu — w górę), lico wzdłuż −Y dłoni
local W_PIESCI = CFrame.new(0, -0.05, 0) * CFrame.Angles(-math.pi / 2, 0, 0)

------------------------------------------------------------------ pomocnicze
local function etap(kontener, nazwa)
	if kontener then
		kontener:SetAttribute("KrolScena", nazwa)
	end
end

-- 15.12.2026 (Karol, telefon): przycisk SKIP przy drugim i kolejnym oglądaniu scenki. Bieżąca scenka (biezaca) ma flagę
-- pomin; każde czekanie w scence ją sprawdza i przerywa scenkę błędem POMINIETA — graj() kończy wtedy skrótem: klucz
-- i otwarcie bramy przez serwer jak zawsze, kłódka znika, wrota otwarte, bez przelotu.
local POMINIETA = "BramaKrolPominieta"
local biezaca: { pomin: boolean, wolno: boolean, przycisk: GuiObject? }? = nil
local function sprawdzPomin()
	if biezaca and biezaca.pomin then
		error(POMINIETA, 0)
	end
end

local function czekaj(czas, krok)
	local t0 = os.clock()
	while true do
		sprawdzPomin()
		local u = math.min(1, (os.clock() - t0) / czas)
		if krok then
			krok(u, os.clock() - t0)
		end
		if u >= 1 then
			break
		end
		RunService.Heartbeat:Wait()
	end
end

local function pauza(s)
	local t0 = os.clock()
	repeat
		sprawdzPomin()
		RunService.Heartbeat:Wait()
	until os.clock() - t0 >= s
	sprawdzPomin()
end

-- pominięcie bieżącej scenki (przycisk SKIP, klawisz, haczyk próby); false = nie ma czego pominąć albo nie wolno
function K.pomin(): boolean
	local b = biezaca
	if not (b and b.wolno and not b.pomin) then
		return false
	end
	b.pomin = true
	if b.przycisk then
		b.przycisk.Visible = false
	end
	return true
end

local function grunt(p, wyklucz)
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	par.FilterDescendantsInstances = wyklucz
	par.RespectCanCollide = true
	local r = workspace:Raycast(p + UP * 25, -UP * 60, par)
	return if r then r.Position else p
end

local function poziomo(v)
	local w = Vector3.new(v.X, 0, v.Z)
	return if w.Magnitude > 1e-3 then w.Unit else Vector3.new(0, 0, -1)
end

------------------------------------------------------------------ rig króla: kość w świecie (łańcuch Motor6D od korzenia)
local function cfKosci(u, i)
	local k = u.dane.kosci[i]
	local rodzic = if k[2] == 0 then u.korzen.CFrame else cfKosci(u, k[2])
	local m = u.motory[i]
	return rodzic * m.C0 * m.Transform * m.C1:Inverse()
end

local function wzrok(krol, cel)
	-- obrót głowy i tułowia ku celowi (radiany, jak w KlientNpc): głowa do 60°, tułów do 20°
	if not cel then
		return 0, 0
	end
	local lp = krol.cf:PointToObjectSpace(cel)
	local kat = math.atan2(-lp.X, -lp.Z)
	kat = math.clamp(kat, -math.rad(80), math.rad(80))
	return math.clamp(kat * 0.3, -math.rad(20), math.rad(20)), math.clamp(kat * 0.7, -math.rad(60), math.rad(60))
end

------------------------------------------------------------------ król
function K.miejsce(D, b, wyklucz)
	local KR = D.krol
	local p = b.ramka * Vector3.new(KR.miejsce[1], KR.miejsce[2], KR.miejsce[3])
	local cel = b.ramka * Vector3.new(KR.patrz[1], KR.patrz[2], KR.patrz[3])
	local stopy = grunt(p, wyklucz or {})
	return CFrame.lookAt(stopy, Vector3.new(cel.X, stopy.Y, cel.Z))
end

local function tabliczka(D, krol)
	local glowa = krol.u.kosci[RIG.glowa]
	local s = D.krol.skala
	local bb = Instance.new("BillboardGui")
	bb.Name = "Wykrzyknik"
	bb.Size = UDim2.fromScale(2.4, 3.2)
	bb.StudsOffsetWorldSpace = Vector3.new(0, 3.6 * s, 0)
	bb.AlwaysOnTop, bb.LightInfluence, bb.MaxDistance = false, 0, D.krol.widac_z
	bb.Adornee = glowa
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency, l.Size, l.TextScaled = 1, UDim2.fromScale(1, 1), true
	l.FontFace, l.Text, l.TextColor3 = FONT, "!", Color3.fromRGB(255, 214, 60)
	local st = Instance.new("UIStroke")
	st.Thickness, st.Color = 4, TUSZ
	st.Parent = l
	local sk = Instance.new("UIScale")
	sk.Parent = l
	l.Parent = bb
	bb.Parent = krol.folder
	TweenService:Create(sk, TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.25 }):Play()
	krol.wykrzyknik = bb
	local nb = Instance.new("BillboardGui")
	nb.Name = "Imie"
	nb.Size = UDim2.fromScale(5.2, 0.8)
	nb.StudsOffsetWorldSpace = Vector3.new(0, 1.7 * s, 0)
	nb.LightInfluence, nb.MaxDistance = 0, 60
	nb.Adornee = glowa
	local n = Instance.new("TextLabel")
	n.BackgroundTransparency, n.Size, n.TextScaled = 1, UDim2.fromScale(1, 1), true
	n.FontFace, n.Text, n.TextColor3 = FONT, D.krol.imie .. " · " .. D.krol.rola, Color3.new(1, 1, 1)
	local ns = Instance.new("UIStroke")
	ns.Thickness, ns.Color = 2, TUSZ
	ns.Parent = n
	n.Parent = nb
	nb.Parent = krol.folder
	krol.imie = nb
end

function K.postaw(D, b)
	local folder = Instance.new("Folder")
	folder.Name = "BramaKrol"
	local model, u = RigNpc.zbuduj(RIG, D.krol.skala, "KrolBramy")
	model.Parent = folder
	local krol = { folder = folder, model = model, u = u, t = 0 }
	krol.cf = K.miejsce(D, b, { gracz.Character, folder })
	krol.spoczynek = krol.cf
	RigNpc.ustaw(u, krol.cf)
	RigNpc.graj(u, "spoczynek")
	RigNpc.krok(u, 0)
	tabliczka(D, krol)
	folder.Parent = workspace
	return krol
end

function K.usun(krol)
	if krol and krol.folder then
		krol.folder:Destroy()
		krol.folder = nil
	end
end

-- spoczynek (bez scenki): oddech i wzrok ku graczowi; daleko — bez ruchu
function K.krok(D, krol, dt)
	if not krol.folder or krol.scena then
		return
	end
	local hrp = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart")
	local d = if hrp then (hrp.Position - krol.cf.Position).Magnitude else math.huge
	if d > D.krol.rusza_z then
		return
	end
	local tulow, glowa = wzrok(krol, if d < 25 and hrp then hrp.Position else nil)
	krol.tulow = (krol.tulow or 0) + (tulow - (krol.tulow or 0)) * math.min(1, dt * 4)
	krol.glowa = (krol.glowa or 0) + (glowa - (krol.glowa or 0)) * math.min(1, dt * 4)
	RigNpc.krok(krol.u, dt, krol.tulow, krol.glowa)
end

function K.odleglosc(krol)
	local hrp = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart")
	if not (hrp and krol and krol.folder) then
		return math.huge
	end
	return (Vector3.new(hrp.Position.X, 0, hrp.Position.Z) - Vector3.new(krol.cf.Position.X, 0, krol.cf.Position.Z)).Magnitude
end

-- napis w dolnym pasie kinowym (14.12.2026, zdanie króla o porwanej kotce — D-274): litery wchodzą po kolei, po czasie
-- napis gaśnie; bez pasów (kino nil) — na dole ekranu w osobnym ScreenGui.
-- 15.12.2026 (telefon z wcięciem): napis w GUI obszaru bezpiecznego (kino.napisy, DeviceSafeInsets), nie w GUI pasów
-- (cały ekran) — dolny pas sięga dna ekranu, a napis stoi w jego części nad paskiem gestów; czcionka 14–40 px
local function podpis(kino, tekst, czas)
	local rodzic = kino and kino.napisy
	local wlasny = nil
	if not (rodzic and rodzic.Parent) then
		local pg = gracz:FindFirstChildOfClass("PlayerGui")
		if not pg then
			return
		end
		wlasny = Instance.new("ScreenGui")
		wlasny.Name = "BramaPodpis"
		wlasny.IgnoreGuiInset = true -- sam daje DeviceSafeInsets: napis nie wchodzi pod wcięcie
		wlasny.DisplayOrder = 46
		wlasny.ResetOnSpawn = false
		wlasny.Parent = pg
		rodzic = wlasny
	end
	local l = Instance.new("TextLabel")
	l.Name = "Podpis"
	l.BackgroundTransparency = 1
	l.AnchorPoint = Vector2.new(0.5, 0.5)
	l.Position = UDim2.fromScale(0.5, 1 - Kot.PASEK / 2)
	l.Size = UDim2.fromScale(0.86, Kot.PASEK * 0.62)
	l.TextScaled = true
	l.FontFace = FONT
	l.TextColor3 = Color3.fromRGB(255, 246, 224)
	l.Text = tekst
	l.MaxVisibleGraphemes = 0
	l.ZIndex = 5
	local o = Instance.new("UIStroke")
	o.Thickness, o.Color = 2, TUSZ
	o.Parent = l
	local granice = Instance.new("UITextSizeConstraint")
	granice.MinTextSize, granice.MaxTextSize = 14, 40
	granice.Parent = l
	l.Parent = rodzic
	local n = utf8.len(tekst) or #tekst
	TweenService:Create(l, TweenInfo.new(math.min(1.1, czas * 0.4), Enum.EasingStyle.Linear), { MaxVisibleGraphemes = n }):Play()
	task.delay(czas, function()
		local tw = TweenService:Create(l, TweenInfo.new(0.25), { TextTransparency = 1 })
		tw:Play()
		TweenService:Create(o, TweenInfo.new(0.25), { Transparency = 1 }):Play()
		tw.Completed:Wait()
		l:Destroy()
		if wlasny then
			wlasny:Destroy()
		end
	end)
end

------------------------------------------------------------------ efekty
local function iskry(rodzic, ile, kolor, rozmiar, predkosc)
	-- 16.12.2026 (telefon): na małym ekranie mniej i mniejsze iskry (Kot.skalaCzastek; komputer i tablet bez zmian)
	ile, rozmiar = Kot.ileCzastek(ile), rozmiar * Kot.rozmiarCzastek()
	local e = Instance.new("ParticleEmitter")
	e.Texture = ISKRY
	e.Rate = 0
	e.Lifetime = NumberRange.new(0.4, 0.9)
	e.Speed = NumberRange.new(predkosc * 0.5, predkosc)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, rozmiar), NumberSequenceKeypoint.new(1, 0) })
	e.Color = ColorSequence.new(kolor)
	e.LightEmission = 1
	e.Drag = 3
	e.Parent = rodzic
	e:Emit(ile)
	task.delay(1.2, function()
		e:Destroy()
	end)
end

local function kotwica(folder, cf)
	local p = Instance.new("Part")
	p.Name = "KrolKotwica"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(0.4, 0.4, 0.4)
	p.CFrame = cf
	p.Parent = folder
	return p
end

------------------------------------------------------------------ scenka
-- opcje: zamek, kontener, prosOKlucz() → bool, otworz() → bool (czeka na „scenka”), sterowanie(wlacz)
-- przycisk SKIP (15.12.2026, Karol, telefon): żółta pigułka Candy z zestawu Pawła (Shared.CandyKit, Male.Pigulka.Zolta;
-- bez zestawu — żółta zaokrąglona ramka), napis jak w reszcie gry po angielsku. Stoi w GUI napisów scenki (obszar
-- bezpieczny, nic pod wcięciem), w prawym dolnym rogu tuż nad dolnym pasem kinowym — zdanie króla w pasie zostaje
-- odkryte. Wysokość: D.krol.pomin_wys obszaru bezpiecznego, nie mniej niż 44 pkt (cel dotyku). Także spacja, Enter
-- i B na padzie. Zwraca przycisk i funkcję sprzątania (klawisze, połączenia).
local ContextActionService = game:GetService("ContextActionService")
local AKCJA_POMIN = "BramaKrolPomin"
local function pigulkaCandy(): { any }?
	local RS = game:GetService("ReplicatedStorage")
	local shared = RS:FindFirstChild("Shared")
	local m = shared and shared:FindFirstChild("CandyKit")
	if not (m and m:IsA("ModuleScript")) then
		return nil
	end
	local ok, kit = pcall(require, m)
	local cz = ok and type(kit) == "table" and type(kit.Male) == "table" and type(kit.Male.Pigulka) == "table"
		and kit.Male.Pigulka.Zolta
	return if type(cz) == "table" and type(cz[1]) == "string" then cz else nil
end

local function przyciskPomin(D, kino): (GuiObject?, () -> ())
	local rodzic = kino and kino.napisy
	if not (rodzic and rodzic.Parent) then
		return nil, function() end
	end
	local KR = D.krol
	local b = Instance.new("ImageButton")
	b.Name = "PominKrola"
	b.AnchorPoint = Vector2.new(1, 1)
	b.BackgroundTransparency = 1
	b.AutoButtonColor = false
	b.Visible = false
	b.ZIndex = 8
	local cz = pigulkaCandy()
	local konce = {}
	if cz then
		-- trzy kawałki obrazu (lewy koniec, środek, prawy koniec) — jak CandyWalki w walce: ScaleType.Slice ucinał
		-- niskiej pigułce górę (próba 15.12 na iPhonie 14)
		local W, H = cz[2], cz[3]
		local r = math.floor(H / 2) - 1
		for i, kaw in { { 0, r }, { r, W - 2 * r }, { W - r, r } } do
			local im = Instance.new("ImageLabel")
			im.Name = ({ "Lewy", "Srodek", "Prawy" })[i]
			im.BackgroundTransparency = 1
			im.Image = cz[1]
			im.ImageRectOffset = Vector2.new(kaw[1], 0)
			im.ImageRectSize = Vector2.new(kaw[2], H)
			im.ScaleType = Enum.ScaleType.Stretch
			im.ZIndex = 8
			im.Parent = b
			konce[i] = im
		end
		konce.proporcja = r / H
	else
		b.BackgroundTransparency = 0
		b.BackgroundColor3 = Color3.fromRGB(255, 212, 58)
		local rog = Instance.new("UICorner")
		rog.CornerRadius = UDim.new(0.5, 0)
		rog.Parent = b
		local obr = Instance.new("UIStroke")
		obr.Color, obr.Thickness, obr.ApplyStrokeMode = TUSZ, 3, Enum.ApplyStrokeMode.Border
		obr.Parent = b
	end
	local napis = Instance.new("TextLabel")
	napis.Name = "Napis"
	napis.BackgroundTransparency = 1
	napis.AnchorPoint = Vector2.new(0.5, 0.5)
	napis.Position = UDim2.fromScale(0.5, 0.47)
	napis.Size = UDim2.fromScale(0.62, 0.52)
	napis.TextScaled = true
	napis.FontFace = FONT
	napis.TextColor3 = Color3.new(1, 1, 1)
	napis.Text = D.teksty.pomin or "SKIP"
	napis.ZIndex = 9
	local obrys = Instance.new("UIStroke")
	obrys.Color, obrys.Thickness = TUSZ, 2
	obrys.Parent = napis
	napis.Parent = b
	local skala = Instance.new("UIScale")
	skala.Parent = b
	local polaczenia = {}
	local function uloz()
		local r = rodzic.AbsoluteSize
		if r.Y < 1 then
			return
		end
		local h = math.floor(math.clamp(r.Y * (KR.pomin_wys or 0.11), 44, KR.pomin_maks_pkt or 64) + 0.5)
		b.Size = UDim2.fromOffset(math.floor(h * 2.6 + 0.5), h)
		if cz then
			local kw = math.floor(h * konce.proporcja + 0.5)
			konce[1].Position, konce[1].Size = UDim2.fromOffset(0, 0), UDim2.new(0, kw, 1, 0)
			konce[2].Position, konce[2].Size = UDim2.fromOffset(kw, 0), UDim2.new(1, -2 * kw, 1, 0)
			konce[3].AnchorPoint = Vector2.new(1, 0)
			konce[3].Position, konce[3].Size = UDim2.fromScale(1, 0), UDim2.new(0, kw, 1, 0)
		end
		obrys.Thickness = math.max(1.5, h / 22)
		local m = math.max(8, math.floor(r.Y * 0.025))
		local pelny = if kino.gui and kino.gui.Parent then kino.gui.AbsoluteSize.Y else r.Y
		b.Position = UDim2.new(1, -m, 1, -math.ceil(pelny * Kot.PASEK) - m)
	end
	table.insert(polaczenia, rodzic:GetPropertyChangedSignal("AbsoluteSize"):Connect(uloz))
	table.insert(polaczenia, b.MouseButton1Down:Connect(function()
		skala.Scale = 0.92
	end))
	table.insert(polaczenia, b.MouseButton1Up:Connect(function()
		skala.Scale = 1
	end))
	table.insert(polaczenia, b.Activated:Connect(function()
		K.pomin()
	end))
	uloz()
	b.Parent = rodzic
	ContextActionService:BindActionAtPriority(AKCJA_POMIN, function(_, st)
		if st == Enum.UserInputState.Begin and b.Visible then
			K.pomin()
			return Enum.ContextActionResult.Sink
		end
		return Enum.ContextActionResult.Pass
	end, false, 3000, Enum.KeyCode.Space, Enum.KeyCode.Return, Enum.KeyCode.ButtonB)
	return b, function()
		ContextActionService:UnbindAction(AKCJA_POMIN)
		for _, c in polaczenia do
			c:Disconnect()
		end
		b.Visible = false
	end
end

function K.graj(D, b, krol, opcje)
	local KR = D.krol
	local kont = opcje.kontener
	local char = gracz.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (hrp and hum and krol and krol.folder) then
		return false
	end
	krol.scena = true
	krol.wykrzyknik.Enabled = false
	krol.imie.Enabled = false
	-- Karol 2.01.2027 (zadanie: poradnik v3): w poradniku scenka bez zdania o kotce, pożegnania i przelotu; król zostaje
	local krotka = opcje.krotka == true
	etap(kont, "start")
	local t0 = os.clock()
	local czasy = {}
	local function znacz(n)
		table.insert(czasy, string.format("%s %.2f", n, os.clock() - t0))
		if kont then
			kont:SetAttribute("KrolCzasy", table.concat(czasy, ", "))
		end
	end
	local schowaneGui = Kot.schowajGui()
	local kino = Kot.kino() -- czarne pasy na całą scenkę (Paweł 29.11: tryb kinowy jak przy jajku)
	znacz("gui")
	opcje.sterowanie(false)
	znacz("sterowanie")
	hum:MoveTo(hrp.Position)
	local kam = workspace.CurrentCamera
	local stareFov = kam.FieldOfView
	kam.CameraType = Enum.CameraType.Scriptable
	local u = krol.u
	local ruch = Kot.ruch(kont)
	znacz("ruch")
	local klucz = S.klucz(D, krol.folder)
	klucz.ustawPunkt(CFrame.new(0, -500, 0))
	znacz("klucz")
	local polaczenia = {}
	local function laczenie(c)
		table.insert(polaczenia, c)
		return c
	end
	-- jedna pętla klatek: rig króla i jego wzrok, kamera (ujęcia płynnie), klucz (w dłoni króla, w locie, w łapie)
	local stan = { kamCel = kam.CFrame, kamTempo = 4, fovCel = 55, kluczW = nil, glowaKat = 0, tulowKat = 0, patrz = nil,
		kamera = true }
	laczenie(RunService.Heartbeat:Connect(function(dt)
		if stan.krolRusza ~= false and krol.folder then
			local t, g = 0, 0
			if stan.patrz then
				t, g = wzrok(krol, stan.patrz)
			end
			stan.tulowKat += (t - stan.tulowKat) * math.min(1, dt * 6)
			stan.glowaKat += (g - stan.glowaKat) * math.min(1, dt * 6)
			RigNpc.krok(u, dt, stan.tulowKat, stan.glowaKat)
		end
		if stan.kluczW == "krol" then
			klucz.ustawPunkt(cfKosci(u, RIG.dlon) * W_PIESCI)
		elseif stan.kluczW == "kot" then
			local _, lapa = kotGracza()
			if lapa then
				klucz.ustawPunkt(lapa.CFrame * W_PIESCI)
			end
		end
		if stan.kamera then
			local a = math.min(1, dt * stan.kamTempo)
			kam.CFrame = kam.CFrame:Lerp(stan.kamCel, a)
			kam.FieldOfView += (Kot.katUjecia(stan.fovCel, kino) - kam.FieldOfView) * a -- węższy ekran: szerszy kąt
		end
	end))
	-- ujęcie: płynny dojazd (tempo) albo cięcie (ciecie = true): kamera staje od razu w kadrze, odrobinę dalej, i powoli
	-- dojeżdża — zamiast przelotu przez pół placu między dwoma odległymi ujęciami (Paweł 29.11: kamera „zbugowana…
	-- zwrócona nie na bramę”; kadry dalej, brama w kadrze)
	local function ujecie(cf, tempo, fov, ciecie)
		stan.kamCel = cf
		stan.kamTempo = tempo or 4
		stan.fovCel = fov or stan.fovCel
		if ciecie then
			kam.CFrame = cf * CFrame.new(0, 0, 1.1)
			kam.FieldOfView = Kot.katUjecia(stan.fovCel, kino)
			stan.kamTempo = tempo or 0.7
		end
	end
	local wynik = false
	-- SKIP (15.12.2026): gdy pozwala KlientBramy; od 30.12 także przy pierwszym oglądaniu (dane krol.pomin_zawsze)
	local wolnoPominac = opcje.pominiecie == true
	local biez = { pomin = false, wolno = wolnoPominac, przycisk = nil }
	biezaca = biez
	if kont then
		kont:SetAttribute("KrolPomijanie", wolnoPominac)
		kont:SetAttribute("KrolPominieta", nil)
	end
	local zwolnijPomin = nil
	if wolnoPominac then
		biez.przycisk, zwolnijPomin = przyciskPomin(D, kino)
		task.delay(KR.pomin_od_s or 0.6, function()
			if biezaca == biez and not biez.pomin and biez.przycisk and biez.przycisk.Parent then
				biez.przycisk.Visible = true
			end
		end)
	end
	local podBrama = b.ramka * Vector3.new(0, 0, 2.4) -- miejsce kota pod kłódką (też po pominięciu)
	local ok, blad = pcall(function()
		-- 1. kot patrzy na króla, król odwraca się do kota
		local P = hrp.Position
		local kierunek = poziomo(krol.cf.Position - P)
		local prawo = kierunek:Cross(UP)
		hrp.CFrame = CFrame.lookAt(P, P + kierunek)
		local glowaKrola = krol.cf.Position + UP * (5.6 * KR.skala)
		-- 1. zza ramienia kota na króla (brama za królem), dalej niż dotąd
		ujecie(CFrame.lookAt(P - kierunek * 6.0 + prawo * 3.2 + UP * 3.6, glowaKrola - UP * 1.6), 3.0, 50)
		stan.patrz = P + UP * 2
		local zwrot0 = krol.cf
		local zwrot1 = CFrame.lookAt(krol.cf.Position, Vector3.new(P.X, krol.cf.Position.Y, P.Z))
		czekaj(0.55, function(a)
			krol.cf = zwrot0:Lerp(zwrot1, S.wolno(a))
			RigNpc.ustaw(u, krol.cf)
		end)
		znacz("zwrot")
		-- 1b. (14.12.2026, D-274) jedno zdanie o porwanej kotce: król z bliska, napis w dolnym pasie kinowym
		local zdanie = D.teksty.krol_kotka
		if type(zdanie) == "string" and zdanie ~= "" and not krotka then
			etap(kont, "kotka")
			local lice0 = poziomo(P - krol.cf.Position)
			local bok0 = lice0:Cross(UP)
			ujecie(CFrame.lookAt(krol.cf.Position + lice0 * 8.2 - bok0 * 3.6 + UP * 4.4, glowaKrola - UP * 1.3), nil, 46, true)
			podpis(kino, zdanie, KR.kotka_s or 3)
			czekaj(KR.kotka_s or 3, nil)
			znacz("kotka")
		end
		-- 2. rzut: sięga za plecy, pokazuje klucz, zamach, krok i rzut
		etap(kont, "rzut")
		local Z = RIG.zdarzenia
		stan.patrz = nil -- głowę i tułów prowadzi klip rzutu
		RigNpc.graj(u, "rzut", 0.2)
		local t0 = os.clock()
		local function doChwili(t)
			while os.clock() - t0 < t do
				sprawdzPomin()
				RunService.Heartbeat:Wait()
			end
		end
		local lice = poziomo(P - krol.cf.Position)
		local bokKrola = lice:Cross(UP) -- (od strony gracza: bok króla przeciwny do bramy)
		-- 2. cięcie: król z bliska, kamera po stronie przeciwnej do bramy — filar bramy zostaje za plecami króla
		ujecie(CFrame.lookAt(krol.cf.Position + lice * 9.5 + bokKrola * 4.2 + UP * 5.0, glowaKrola - UP * 1.6), nil, 52, true)
		doChwili(Z.chwyt)
		stan.kluczW = "krol"
		S.dzwiek(D, "brzdek")
		doChwili(Z.pokaz)
		S.dymek(D, u.kosci[RIG.glowa], D.teksty.krol_klucz, POMARANCZ, 3.4 * KR.skala, 1.7, 5)
		local dlonKrola = cfKosci(u, RIG.dlon).Position
		iskry(kotwica(krol.folder, CFrame.new(dlonKrola)), 10, Color3.fromRGB(255, 226, 120), 0.7, 5)
		doChwili(Z.pokaz + 0.55)
		-- 3. cięcie: z góry zza kota na obu (kot bliżej, król dalej) — brama w głębi kadru, a nie za plecami kamery
		local srodek = (krol.cf.Position + P) / 2
		local dl = (krol.cf.Position - P).Magnitude
		ujecie(CFrame.lookAt(P + lice * (dl * 0.45 + 6) + bokKrola * (dl * 0.35 + 5) + UP * (dl * 0.3 + 5), srodek + UP * 2.2), nil, 56, true)
		doChwili(Z.puszczenie)
		-- 3. lot klucza łukiem do łap kota
		etap(kont, "lot")
		stan.kluczW = nil
		S.dzwiek(D, "rzut")
		task.delay(Z.koniec - Z.puszczenie + 0.05, function()
			if krol.folder and stan.krolRusza ~= false then
				RigNpc.graj(u, "spoczynek", 0.3)
			end
		end)
		local p0 = klucz.cf
		local lot = KR.lot_klucza_s
		task.delay(math.max(0, lot - 0.5), function() -- chwila złapania w klipie „lapie” (0,5 s) = przylot klucza
			ruch:graj("lapie", 0.1)
		end)
		local tl = os.clock()
		while true do
			local a = math.min(1, (os.clock() - tl) / lot)
			local _, lapa = kotGracza()
			local cel = if lapa then lapa.CFrame * W_PIESCI else CFrame.new(P + UP * 2)
			local poz = p0.Position:Lerp(cel.Position, a) + UP * (KR.wysokosc_lotu * math.sin(math.pi * a))
			local obrot = p0.Rotation:Lerp(cel.Rotation, a * a) * CFrame.Angles((1 - a) * math.pi * 5, 0, (1 - a) * 1.2)
			klucz.ustawPunkt(CFrame.new(poz) * obrot)
			if a >= 1 then
				break
			end
			sprawdzPomin()
			RunService.Heartbeat:Wait()
		end
		-- 4. złapany: dymek, iskry, prośba do serwera o klucz
		etap(kont, "zlapany")
		stan.kluczW = "kot"
		S.dzwiek(D, "zlapanie")
		S.dzwiek(D, "brzdek")
		local _, lapa, glowaKota = kotGracza()
		if lapa then
			iskry(lapa, 18, Color3.fromRGB(255, 230, 130), 0.9, 7)
		end
		if glowaKota then
			S.dymek(D, glowaKota, D.teksty.kot_klucz, NIEBIESKI, 2.0, 1.3, 2.6)
		end
		-- 4. cięcie: trzy czwarte zza prawego ramienia kota (dotąd kamera stała przed kotem, odwrócona od bramy)
		ujecie(CFrame.lookAt(P - kierunek * 3.8 + prawo * 7.0 + UP * 3.6, P + kierunek * 1.5 + UP * 1.7), nil, 52, true)
		stan.patrz = P + UP * 2
		stan.prosil = true
		task.spawn(opcje.prosOKlucz)
		pauza(0.8) -- Karol 30.12 (zadanie: krótszy start): dotąd 1,25
		-- 5. bieg pod kłódkę
		etap(kont, "marsz")
		ruch:oddaj()
		local zamek = opcje.zamek
		local pod = b.ramka * Vector3.new(0, 0, 2.4)
		local cel = Vector3.new(pod.X, hrp.Position.Y, pod.Z)
		local predkosc = hum.WalkSpeed
		hum.WalkSpeed = math.max(predkosc, 16)
		hum:MoveTo(cel)
		stan.predkosc = predkosc -- (pominięcie w biegu: prędkość i kolizje wracają po scence)
		local tm = os.clock()
		local zaKotem = poziomo(cel - hrp.Position)
		-- 14.12.2026 (playtest Pawła 13.12, uwaga 12: „postać blokuje się o ścianę”): kot, który utknął na przeszkodzie
		-- między sobą a kłódką (rekwizyt, róg muru, król), dawniej wpychał się w nią do końca limitu 3 s, a potem
		-- przeskakiwał pod bramę. Teraz po ok. 0,45 s bez ruchu daleko od celu części na linii biegu tracą kolizję —
		-- tylko u tego gracza (postać jest fizyką klienta) i tylko na czas biegu — i kot biegnie dalej.
		local zdjete = {}
		stan.zdjete = zdjete
		local probowano = false
		local function zdejmijPrzeszkody(h: Vector3)
			local params = RaycastParams.new()
			params.FilterType = Enum.RaycastFilterType.Exclude
			local pomin = { hrp.Parent }
			if zamek and zamek.dziurka then
				table.insert(pomin, zamek.dziurka)
			end
			params.FilterDescendantsInstances = pomin
			local kier = Vector3.new(cel.X - h.X, 0, cel.Z - h.Z)
			if kier.Magnitude < 0.1 then
				return
			end
			for _, dy in { -1.2, 0, 1.2 } do
				for _ = 1, 4 do
					local r = workspace:Raycast(h + UP * dy, kier, params)
					local c = r and r.Instance
					if not (c and c:IsA("BasePart")) then
						break
					end
					params:AddToFilter(c)
					if c.CanCollide and c.Size.Magnitude < 80 then
						table.insert(zdjete, { czesc = c, bylo = true })
						c.CanCollide = false
					end
				end
			end
		end
		while os.clock() - tm < 3.0 do
			local h = hrp.Position
			local reszta = (Vector3.new(h.X, 0, h.Z) - Vector3.new(cel.X, 0, cel.Z)).Magnitude
			if reszta > 2 then
				zaKotem = poziomo(cel - h) -- tuż przy celu kierunek by się kręcił — zostaje ostatni
			end
			-- 5. płynnie za kotem w biegu, kadr dalej i wyżej; cel ujęcia = kłódka przed kotem
			ujecie(CFrame.lookAt(h - zaKotem * 9.5 + zaKotem:Cross(UP) * 3.5 + UP * 5, h + zaKotem * 5 + UP * 2.6), 4, 55)
			local v = hrp.AssemblyLinearVelocity
			local wPoziomie = Vector3.new(v.X, 0, v.Z).Magnitude
			if not probowano and os.clock() - tm > 0.45 and wPoziomie < 2 and reszta > 3 then
				probowano = true
				zdejmijPrzeszkody(h)
				kont:SetAttribute("ScenkaPrzeszkody", #zdjete)
				hum:MoveTo(cel)
			end
			if reszta < 1.5 or (os.clock() - tm > 0.6 and wPoziomie < 1 and reszta < 4) then
				break
			end
			sprawdzPomin()
			RunService.Heartbeat:Wait()
		end
		for _, z in zdjete do
			if z.czesc.Parent then
				z.czesc.CanCollide = z.bylo
			end
		end
		stan.zdjete = nil
		hum.WalkSpeed = predkosc
		stan.predkosc = nil
		hum:MoveTo(hrp.Position)
		stan.patrz = zamek.dziurka.Position
		-- 6. skok, wbicie klucza w kłódkę, wiszenie
		etap(kont, "skok")
		local start = CFrame.lookAt(Vector3.new(cel.X, hrp.Position.Y, cel.Z), Vector3.new(cel.X, hrp.Position.Y, cel.Z) + b.las)
		hrp.CFrame = start
		-- 6. cięcie: z boku przedbramia na skok i kłódkę, dalej niż dotąd
		ujecie(CFrame.lookAt(b.ramka * Vector3.new(-3.4, 4.4, 13.8), b.ramka * Vector3.new(0.5, 5.4, 1.2)), nil, 55, true)
		ruch:graj("skok", 0.08)
		pauza(0.2)
		S.dzwiek(D, "skok")
		hrp.Anchored = true
		local poKluczu = S.pozaKlucza(b, zamek, -0.3, 0) * klucz.rel
		local chwyt = poKluczu * Vector3.new(0, 0.55 * (D.modele.skala_klucza or 1), 0) -- główka klucza
		local wiszenie = CFrame.lookAt(chwyt - UP * 1.9 + b.przod * 0.35, chwyt - UP * 1.9 + b.przod * 0.35 + b.las)
		local z0 = hrp.CFrame
		local kZ = klucz.cf
		czekaj(0.4, function(a)
			local e = S.wyjscie(a, 2)
			local poz = z0.Position:Lerp(wiszenie.Position, e) + UP * (1.2 * math.sin(math.pi * a))
			hrp.CFrame = CFrame.lookAt(poz, poz + b.las)
			if a > 0.55 then
				local w = (a - 0.55) / 0.45
				stan.kluczW = nil
				klucz.ustawPunkt(kZ:Lerp(poKluczu, S.wyjscie(w, 2)))
			else
				kZ = klucz.cf
			end
		end)
		klucz.ustawPunkt(poKluczu)
		S.dzwiek(D, "wbicie")
		iskry(kotwica(krol.folder, CFrame.new(zamek.dziurka.Position)), 14, Color3.fromRGB(255, 240, 170), 0.8, 6)
		ruch:graj("wisi", 0.15)
		etap(kont, "wisi")
		-- kot dociąga łapę do główki klucza (pozy awatara i kota różnią się długością rąk)
		local doLapy = Vector3.zero
		czekaj(0.3, function()
			local _, l = kotGracza()
			if l then
				local blad = chwyt - l.Position
				doLapy = doLapy + blad * 0.25
				local poz = wiszenie.Position + doLapy
				hrp.CFrame = CFrame.lookAt(poz, poz + b.las)
			end
		end)
		local wzgl = CFrame.new(chwyt):ToObjectSpace(hrp.CFrame)
		-- 7. otwarcie: serwer sprawdza klucz i odległość, potem dalszy ciąg scenki bramy od przekręcenia
		etap(kont, "otwarcie")
		stan.otwieral = true
		local zgoda = opcje.otworz()
		stan.otwarta = zgoda
		if not zgoda then
			error("serwer nie otworzył bramy")
		end
		stan.kamera = false -- kamerą rządzi teraz scenka bramy (król dalej oddycha w tej samej pętli)
		stan.patrz = chwyt
		etap(kont, "brama")
		local spadl = false
		S.odtworz(D, b, zamek, {
			kontener = kont, start = D.scena.kontynuacja.start, klucz = klucz, bezPowrotu = true,
			koniec = if krotka then D.scena.kontynuacja.koniec_krotka else nil,
			przerwij = function() -- SKIP w czasie otwierania wrót: scenka bramy kończy się od razu (wrota otwarte)
				return biezaca ~= nil and biezaca.pomin
			end,
			naObrot = function(a)
				if not spadl then
					hrp.CFrame = CFrame.new(chwyt) * CFrame.fromAxisAngle(b.przod, -a * math.rad(28)) * wzgl
				end
			end,
			naPekniecie = function()
				spadl = true
				ruch:oddaj()
				hrp.Anchored = false
				hrp.AssemblyLinearVelocity = b.przod * 9 + UP * 14
			end,
		})
		if not spadl then
			hrp.Anchored = false
			ruch:oddaj()
		end
		if krotka then
			-- kot już wylądował pod otwartą bramą, król patrzy na niego i zaraz poprowadzi dalej (swiat/poradnik)
			hrp.CFrame = CFrame.lookAt(hrp.Position, hrp.Position + b.las)
			stan.patrz = hrp.Position
			wynik = true
			return
		end
		-- 8. pożegnanie: kot odwraca się do króla, król macha (GOOD LUCK!), wiruje i znika w iskrach
		etap(kont, "pozegnanie")
		stan.kamCel, stan.kamTempo, stan.fovCel = kam.CFrame, 3, 50
		stan.kamera = true
		local tz = os.clock()
		while hum.FloorMaterial == Enum.Material.Air and os.clock() - tz < 1.5 do
			sprawdzPomin()
			RunService.Heartbeat:Wait()
		end
		sprawdzPomin()
		local Pk = hrp.Position
		local doKrola = poziomo(krol.cf.Position - Pk)
		hrp.CFrame = CFrame.lookAt(Pk, Pk + doKrola)
		stan.patrz = Pk + UP * 1.5
		local miedzy = (krol.cf.Position + Pk) / 2
		local doCelu = krol.cf.Position:Lerp(Pk, 0.35) + UP * 3.4
		-- 8. cięcie: od strony placu na króla, kota i otwartą bramę za nimi, dalej niż dotąd
		ujecie(CFrame.lookAt(Vector3.new(miedzy.X, krol.cf.Position.Y, miedzy.Z) + b.przod * 20 + UP * 6.5, doCelu), nil, 52, true)
		local z1 = krol.cf
		local z2 = CFrame.lookAt(krol.cf.Position, Vector3.new(Pk.X, krol.cf.Position.Y, Pk.Z))
		czekaj(0.35, function(a)
			krol.cf = z1:Lerp(z2, S.wolno(a))
			RigNpc.ustaw(u, krol.cf)
		end)
		RigNpc.graj(u, "powitanie", 0.2)
		ruch:graj("machanie", 0.15)
		S.dymek(D, u.kosci[RIG.glowa], D.teksty.krol_pa, ZIELONY, 3.4 * KR.skala, 1.4, 5)
		pauza(1) -- dotąd 1,45
		etap(kont, "znika")
		S.dzwiek(D, "znika")
		S.dzwiek(D, "blysk")
		stan.krolRusza = false
		local srodekKrola = krol.cf.Position + UP * 3 * KR.skala
		local kot = kotwica(krol.folder, CFrame.new(srodekKrola))
		iskry(kot, 40, Color3.fromRGB(255, 226, 110), 1.3, 12)
		local dym = Instance.new("ParticleEmitter")
		dym.Texture, dym.Rate, dym.Lifetime = DYM, 0, NumberRange.new(0.5, 0.9)
		dym.Speed, dym.SpreadAngle = NumberRange.new(3, 6), Vector2.new(180, 180)
		local rd = Kot.rozmiarCzastek() -- 16.12.2026 (telefon): mniejszy i rzadszy dym na małym ekranie
		dym.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 2 * rd), NumberSequenceKeypoint.new(1, 4 * rd) })
		dym.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })
		dym.Color = ColorSequence.new(Color3.fromRGB(255, 248, 230))
		dym.Parent = kot
		dym:Emit(Kot.ileCzastek(14))
		krol.model.WorldPivot = krol.cf
		local baza = krol.cf
		czekaj(0.5, function(a)
			local e = a * a
			pcall(function()
				krol.model:ScaleTo(math.max(0.05, KR.skala * (1 - e)))
			end)
			krol.model:PivotTo(baza * CFrame.Angles(0, e * math.pi * 4, 0) + UP * (e * 2))
		end)
		for _, d in krol.model:GetDescendants() do
			if d:IsA("BasePart") then
				d.Transparency = 1
			end
		end
		krol.wykrzyknik.Enabled = false
		krol.imie.Enabled = false
		ruch:oddaj()
		pauza(0.3) -- dotąd 0,55
		wynik = true
	end)
	local pominieta = biez.pomin
	biezaca = nil
	if zwolnijPomin then
		zwolnijPomin()
	end
	if not ok and not pominieta then
		warn("[BramaKlodka] scenka króla: " .. tostring(blad))
	end
	local function rozlacz()
		for _, c in polaczenia do
			c:Disconnect()
		end
		table.clear(polaczenia)
	end
	stan.kamera = false -- dalej kamerę prowadzi ten kod (albo przelot)
	stan.kluczW = nil
	if not krotka then
		rozlacz()
	end
	pcall(function()
		ruch:oddaj()
		hrp.Anchored = false
	end)
	if pominieta then
		-- skrót po SKIP: kolizje i prędkość z biegu wracają, kot staje pod kłódką, klucz i otwarcie przez serwer (te same
		-- prośby i sprawdzenia co w scence), kłódka znika, wrota otwarte; bez pożegnania i bez przelotu
		etap(kont, "pominieta")
		if kont then
			kont:SetAttribute("KrolPominieta", os.clock())
		end
		for _, z in stan.zdjete or {} do
			if z.czesc.Parent then
				z.czesc.CanCollide = z.bylo
			end
		end
		if stan.predkosc then
			hum.WalkSpeed = stan.predkosc
		end
		local okP, bladP = pcall(function()
			if not stan.otwarta then
				local miejsce = Vector3.new(podBrama.X, hrp.Position.Y, podBrama.Z)
				hrp.CFrame = CFrame.lookAt(miejsce, miejsce + b.las)
				hrp.AssemblyLinearVelocity = Vector3.zero
				hum:MoveTo(miejsce)
				if not stan.prosil then
					stan.prosil = true
					opcje.prosOKlucz()
				end
				stan.otwarta = opcje.otworz()
			end
			if stan.otwarta then
				klucz.usun()
				S.usunZamek(opcje.zamek)
				S.ustawOtwarta(b, true)
				wynik = true
			end
		end)
		if not okP then
			warn("[BramaKlodka] pominięcie scenki króla: " .. tostring(bladP))
		end
	end
	-- 9. przelot przez Las jako ciąg dalszy tej samej scenki (Karol, sesja 30.11.2026: „ruchy króla są ok”, a zaraz po
	-- otwarciu bramy przelot przez Las): kamera zostaje na ostatnim ujęciu, przelot gra pakiet cutscenki biomu i oddaje
	-- kamerę za gracza; bez przelotu (już obejrzany, brak pakietu) kamera wraca jak dotąd
	local poPrzelocie = false
	if wynik and opcje.przelot and not pominieta and not krotka then
		etap(kont, "przelot")
		poPrzelocie = Kot.przelot(opcje.przelot)
	end
	-- 10. kamera wraca za gracza, sterowanie wraca (także po błędzie)
	etap(kont, "powrot")
	Kot.kinoKoniec(kino) -- pasy znikają razem z powrotem kamery
	if hrp.Parent and not poPrzelocie then
		local h = hrp.CFrame
		local za = CFrame.lookAt(h.Position - h.LookVector * 11 + UP * 5, h.Position + UP * 1.5)
		local z0, f0 = kam.CFrame, kam.FieldOfView
		czekaj(0.7, function(a)
			local e = S.wolno(a)
			kam.CFrame = z0:Lerp(za, e)
			kam.FieldOfView = f0 + (stareFov - f0) * e
		end)
	end
	rozlacz() -- w krótkiej scence król oddycha i patrzy na kota do końca powrotu kamery
	kam.CameraType = Enum.CameraType.Custom
	kam.FieldOfView = stareFov
	Kot.pokazGui(schowaneGui)
	opcje.sterowanie(true)
	if not wynik and krol.folder then
		klucz.usun()
		krol.scena = false
		krol.imie.Enabled = true
		krol.cf = krol.spoczynek
		RigNpc.ustaw(u, krol.cf)
		RigNpc.graj(u, "spoczynek", 0.3)
	end
	etap(kont, if wynik then "koniec" else "przerwana")
	return wynik
end

return K
