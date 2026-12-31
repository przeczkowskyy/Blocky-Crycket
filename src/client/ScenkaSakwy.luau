--!strict
--[[
	ScenkaSakwy — sakwa biżuterii 3D na ladzie maga (D-271; Paweł 11.12.2026: „ulepszyłbym jeszcze lekko animacje
	wypadania przedmiotu oraz dodając jakieś specjalne efekty gdy legendarny unique i lekki efekt dla epika żeby się
	różniły od innych dropow / Dodaj też jakieś dźwięki do tej animacji sakwy”).

	Woła ją KinoLosowania przy rodzaju "bizuteria" (start / krok co klatkę / sprzataj), tak jak ScenkaMaga.
	Model: ReplicatedStorage/SakwyBizuterii/<kraina> (swiat/bizuteria_scenka/sakwa_roblox.py), ruch: SakwaRuch
	(klatki z Blendera). Ciało gra jako bryła (CFrame + Size) — kości importu w Roblox nie wyginają siatki.

	Przebieg: sakwa spada i się zgniata → węzeł puszcza (korek) → sakwa drży, poświata przechodzi przez barwy
	rzadkości aż do wylosowanej → wybuch miękkiego światła → przedmiot powoli wysuwa się z torby, leci ku kamerze i zawisa → karta.

	Napięcie (Paweł 11.12 wieczorem: „bardziej dopaminująca, budująca napięcie, z napisami legendary unique epic”):
	  • gracz stuka w sakwę (TAP!) 3 razy, legendy i unique 4 razy; kto nie stuka, sakwa stuka sama co ok. 0,8 s;
	  • część stuknięć podnosi rzadkość o jeden stopień (wzór Starr Drop z Brawl Stars): napis nad sakwą przeskakuje
	    COMMON → RARE → EPIC → LEGENDARY, poświata, błysk ekranu i ton dźwięku rosną; napis nigdy nie pokazuje więcej,
	    niż naprawdę wypadło (unique pokazuje się dopiero przy wybuchu jako niespodzianka);
	  • ekran ciemnieje na brzegach, kamera przy każdym stuknięciu podjeżdża bliżej, szum napięcia rośnie;
	  • wybuch: stop-klatka, wielki napis rzadkości na środku, błysk ekranu, gwiazdki z sakwy, konfetti od legendy.
	  • common / rare: zwykły błysk i iskry;
	  • epic (lekki efekt): fioletowy słup światła, iskierki, dzwoneczki;
	  • legendary: dłuższe napięcie, złoty słup, fala uderzeniowa, deszcz złotych iskier, mocny wstrząs, fanfara;
	  • unique: tęcza na wszystkim, podwójna fala, tęczowy żar, chwila zwolnienia, chór i fanfara.
	Dane (z StronaBizuterii): { kraina, stopien (1–5), kolor, kolory (barwy rzadkości 1..stopien), ikona, promienie,
	naWybuch(), gotowe() }. Ustawia dane.dziala = true, gdy scenka ruszyła (inaczej okno gra wersję 2D).
]]
local RS = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TS = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local UIS = game:GetService("UserInputService")

local okRuch, Ruch = pcall(function()
	return require(script.Parent:WaitForChild("SakwaRuch", 5)) :: any
end)
local okIkon, Icons = pcall(function()
	return require(RS:WaitForChild("Shared"):WaitForChild("SkillTreeIcons"))
end)
local function grafika(n: string): string?
	local v = okIkon and type(Icons) == "table" and (Icons :: any)[n] or nil
	return if type(v) == "string" and v ~= "" then v else nil
end

local S = {}
local SKALA = 1.75 -- sakwa z Blendera ma ok. 1,4 studa; na ladzie maga ma być wyraźna z kamery kinowej
local FPS = 30

-- dźwięki (sprawdzone w Studio 11.12: wszystkie się ładują)
local SND = {
	upadek = 9113246413, plecak = 9113242193, szelest = 9113837941, korek = 134633278315554,
	napiecie = 9116420641, wybuch = 9125647212, boom = 94978851787238, opad = 9116418035,
	dzwonki = 9113422418, chor = 108348404006308, fanfara = 9045751375, whoosh = 9120718279,
	swish = 9126283592, tick = 106984966606682, shine = 130378474223829, charge = 94077390731779,
	hit = 9113959343,
}
local NAZWY = { "COMMON", "RARE", "EPIC", "LEGENDARY", "UNIQUE" }
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local INK = Color3.fromRGB(20, 14, 18)
local POP = TweenInfo.new(0.36, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local AUTO_PIERWSZE, AUTO = 1.1, 0.8 -- po tylu sekundach bez stuknięcia sakwa stuka sama
-- miękka kula światła i miękki pierścień fali — tekstury wbudowane w Roblox (bez gwiazdek; Paweł 12.12: „zrezygnujmy
-- z tego rozbłysku śmiesznego gwiazdki, źle to wygląda”)
local MIEKKI = "rbxasset://textures/particles/explosion01_implosion_main.dds"
local PIERSCIEN = "rbxasset://textures/particles/explosion01_shockwave_main.dds"
local function dzwiek(n: string, glosnosc: number, tempo: number?): Sound
	local s = Instance.new("Sound")
	s.SoundId = "rbxassetid://" .. SND[n]
	s.Volume = glosnosc
	s.PlaybackSpeed = tempo or 1
	s.Parent = SoundService
	s:Play()
	Debris:AddItem(s, 8)
	return s
end

------------------------------------------------------------ ruch z klatek
local function cfKlatki(k: any): (CFrame, Vector3)
	local p, q, sk = k[1], k[2], k[3]
	return CFrame.new(p[1], p[2], p[3], q[2], q[3], q[4], q[1]), Vector3.new(sk[1], sk[2], sk[3])
end

-- położenie części w klatce (ułamkowej): CFrame w osiach sakwy (początek = dno) i rozmiar
local function pozaCzesci(c: any, f: number): (CFrame, Vector3)
	local sc = Ruch.sciezki[c.sciezka]
	local n = #sc
	local i = math.clamp(math.floor(f), 1, n)
	local j = math.min(i + 1, n)
	local a = math.clamp(f - i, 0, 1)
	local m1, s1 = cfKlatki(sc[i])
	local m2, s2 = cfKlatki(sc[j])
	local m = m1:Lerp(m2, a)
	local sk = s1:Lerp(s2, a)
	local poz = m * (c.lokPoz * sk)
	return CFrame.new(poz * SKALA) * m.Rotation * c.lokObr, c.rozmiar * (sk / c.skalaSpocz) * SKALA
end

------------------------------------------------------------ efekty
local function emiter(rodzic: Instance, tekstura: string?, kolor: ColorSequence, rozmiar: NumberSequence, predkosc: NumberRange,
	zycie: NumberRange, przysp: Vector3): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	if tekstura then
		e.Texture = tekstura
	end
	e.Color = kolor
	e.Size = rozmiar
	e.Speed = predkosc
	e.Lifetime = zycie
	e.Acceleration = przysp
	e.Rate = 0
	e.LightEmission = 0.7
	e.LightInfluence = 0
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-180, 180)
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.7, 0.2), NumberSequenceKeypoint.new(1, 1) })
	e.Parent = rodzic
	return e
end

local function teczaSekwencja(): ColorSequence
	local k = {}
	for i = 0, 6 do
		table.insert(k, ColorSequenceKeypoint.new(i / 6, Color3.fromHSV(i / 6, 0.65, 1)))
	end
	return ColorSequence.new(k)
end

local function punkt(folder: Instance, cf: CFrame): Part
	local p = Instance.new("Part")
	p.Name = "Punkt"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.CFrame = cf
	p.Parent = folder
	return p
end

-- płaski krąg neonu (fala uderzeniowa) albo słup światła
local function neon(folder: Instance, kolor: Color3, cf: CFrame, rozmiar: Vector3, przezr: number): Part
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Cylinder
	p.Material = Enum.Material.Neon
	p.Color = kolor
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = przezr
	p.Size = rozmiar
	p.CFrame = cf * CFrame.Angles(0, 0, math.rad(90)) -- oś walca (X) w pionie
	p.Parent = folder
	return p
end

local function billboard(rodzic: Instance, nazwa: string, rozmiar: number, naWierzchu: boolean): BillboardGui
	local b = Instance.new("BillboardGui")
	b.Name = nazwa
	b.Size = UDim2.new(rozmiar, 0, rozmiar, 0)
	b.LightInfluence = 0
	b.AlwaysOnTop = naWierzchu
	b.MaxDistance = 200
	b.Adornee = rodzic :: any
	b.Parent = rodzic
	return b
end

local function obraz(rodzic: Instance, img: string, kolor: Color3, z: number): ImageLabel
	local il = Instance.new("ImageLabel")
	il.BackgroundTransparency = 1
	il.Image = img
	il.ImageColor3 = kolor
	il.ScaleType = Enum.ScaleType.Fit
	il.AnchorPoint = Vector2.new(0.5, 0.5)
	il.Position = UDim2.fromScale(0.5, 0.5)
	il.Size = UDim2.fromScale(0, 0)
	il.ZIndex = z
	il.Parent = rodzic
	return il
end

------------------------------------------------------------ warstwa ekranu (winieta, napisy, TAP!, błyski, konfetti)
local function nowy(klasa: string, wl: { [string]: any }, rodzic: Instance?): any
	local o = Instance.new(klasa)
	for k, v in wl do
		(o :: any)[k] = v
	end
	o.Parent = rodzic
	return o
end

local function napis(rodzic: Instance, tekst: string, wl: { [string]: any }, obrys: number): TextLabel
	local t = nowy("TextLabel", { BackgroundTransparency = 1, FontFace = FONT, Text = tekst, TextScaled = true,
		TextColor3 = Color3.new(1, 1, 1), AnchorPoint = Vector2.new(0.5, 0.5) }, nil)
	for k, v in wl do
		(t :: any)[k] = v
	end
	nowy("UIStroke", { Color = INK, Thickness = obrys, LineJoinMode = Enum.LineJoinMode.Round }, t)
	t.Parent = rodzic
	return t
end

local function ekran(): any
	local pg = Players.LocalPlayer and Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	if not pg then
		return nil
	end
	local g = nowy("ScreenGui", { Name = "SakwaEkran", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = 4,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, pg)
	-- Karol 15.12, telefon: winieta i błysk na cały ekran (ScreenInsets None, także pod wcięciem) w osobnym GUI tuż pod
	-- SakwaEkran; napisy i przycisk zostają w obszarze bezpiecznym. Tło znika razem z SakwaEkran.
	local tlo = nowy("ScreenGui", { Name = "SakwaTlo", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = 3,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, nil)
	pcall(function()
		tlo.ScreenInsets = Enum.ScreenInsets.None
	end)
	tlo.Parent = pg
	g.Destroying:Connect(function()
		tlo:Destroy()
	end)
	-- winieta: cztery ciemne brzegi z gradientem (całość ściemnia GroupTransparency)
	local win = nowy("CanvasGroup", { Name = "Winieta", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, GroupTransparency = 1,
		ZIndex = 1 }, tlo)
	for _, b in { { 0, 0, 1, 0.42, 90 }, { 0, 0.58, 1, 0.42, -90 }, { 0, 0, 0.36, 1, 0 }, { 0.64, 0, 0.36, 1, 180 } } do
		local f = nowy("Frame", { Position = UDim2.fromScale(b[1], b[2]), Size = UDim2.fromScale(b[3], b[4]), BackgroundColor3 = Color3.new(0, 0, 0),
			BorderSizePixel = 0 }, win)
		nowy("UIGradient", { Rotation = b[5], Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.05),
			NumberSequenceKeypoint.new(1, 1) }) }, f)
	end
	local blysk = nowy("Frame", { Name = "Blysk", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 2 }, tlo)
	-- napis rzadkości nad sakwą (etapy) i wielki napis przy wybuchu
	local baner = napis(g, "", { Name = "Baner", Position = UDim2.fromScale(0.5, 0.2), Size = UDim2.fromScale(0.62, 0.12), ZIndex = 6,
		TextTransparency = 1 }, 5)
	local banerSk = nowy("UIScale", { Scale = 1 }, baner)
	local banerGrad = nowy("UIGradient", { Enabled = false }, baner)
	-- podpowiedź TAP! pod sakwą i przycisk na cały ekran (stuknięcie gdziekolwiek)
	local tap = napis(g, "TAP!", { Name = "Tap", Size = UDim2.fromScale(0.16, 0.075), AnchorPoint = Vector2.new(0.5, 0), ZIndex = 7,
		TextTransparency = 1, TextColor3 = Color3.fromRGB(255, 236, 120) }, 4)
	local tapSk = nowy("UIScale", { Scale = 1 }, tap)
	local guzik = nowy("TextButton", { Name = "Stuk", Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 8,
		AutoButtonColor = false, Selectable = false }, g)
	guzik:SetAttribute("BezDzwieku", true)
	return { gui = g, winieta = win, blysk = blysk, baner = baner, banerSk = banerSk, banerGrad = banerGrad, tap = tap, tapSk = tapSk,
		guzik = guzik }
end

local function blyskEkranu(e: any, kolor: Color3, od: number, czas: number)
	if not e then
		return
	end
	e.blysk.BackgroundColor3 = kolor
	e.blysk.BackgroundTransparency = od
	TS:Create(e.blysk, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 }):Play()
end

-- napis rzadkości: podskok skali (mocny przy awansie i wybuchu), kolor; unique — tęcza w gradiencie
local function ustawBaner(e: any, tekst: string, kolor: Color3, skok: number, tecza: boolean)
	if not e then
		return
	end
	local b = e.baner :: TextLabel
	b.Text = tekst
	b.TextColor3 = if tecza then Color3.new(1, 1, 1) else Color3.new(1, 1, 1):Lerp(kolor, 0.85)
	b.TextTransparency = 0
	local st = b:FindFirstChildOfClass("UIStroke")
	if st then
		st.Transparency = 0
	end
	e.banerGrad.Enabled = tecza
	if tecza then
		e.banerGrad.Color = (function()
			local k = {}
			for i = 0, 6 do
				table.insert(k, ColorSequenceKeypoint.new(i / 6, Color3.fromHSV(i / 6, 0.7, 1)))
			end
			return ColorSequence.new(k)
		end)()
	end
	e.banerSk.Scale = skok
	TS:Create(e.banerSk, POP, { Scale = 1 }):Play()
end

-- gwiazdki rozlatujące się po ekranie z punktu (ułamki ekranu)
local function gwiazdkiEkranu(e: any, sx: number, sy: number, kolor: Color3, tecza: boolean, ile: number, zasieg: number)
	local tekstura = MIEKKI
	if not (e and tekstura) then
		return
	end
	for i = 1, ile do
		local a = (i / ile) * math.pi * 2 + math.random() * 0.5
		local r = zasieg * (0.55 + math.random() * 0.6)
		local w = 0.018 + math.random() * 0.03
		local kol = if tecza then Color3.fromHSV(math.random(), 0.6, 1) elseif i % 3 == 0 then Color3.new(1, 1, 1) else kolor
		local o = nowy("ImageLabel", { BackgroundTransparency = 1, Image = tekstura, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(sx, sy), Size = UDim2.fromScale(w, w), SizeConstraint = Enum.SizeConstraint.RelativeXX,
			ImageColor3 = kol, Rotation = math.random(0, 90), ZIndex = 5 }, e.gui)
		TS:Create(o, TweenInfo.new(0.6 + math.random() * 0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Position = UDim2.fromScale(sx + math.cos(a) * r, sy + math.sin(a) * r * 1.6), ImageTransparency = 1, Rotation = o.Rotation + 200 }):Play()
		Debris:AddItem(o, 1.2)
	end
end

-- konfetti z fizyką: armatki z dolnych rogów ekranu i deszcz z góry. Kawałek leci, zwalnia w powietrzu, kołysze się
-- i obraca w locie (szerokość |cos| — widać to jedną, to drugą stronę, jak prawdziwa folia). Liczy je S.krok.
local function paletaKonfetti(kolor: Color3, tecza: boolean): () -> Color3
	local zloto = Color3.fromRGB(255, 214, 90)
	local lista = { kolor, zloto, Color3.new(1, 1, 1), kolor:Lerp(Color3.new(1, 1, 1), 0.45), Color3.fromRGB(255, 140, 200) }
	return function()
		return if tecza then Color3.fromHSV(math.random(), 0.65, 1) else lista[math.random(1, #lista)]
	end
end

local function kawalek(k: any, e: any, kol: Color3, x: number, y: number, vx: number, vy: number)
	local w = 0.007 + math.random() * 0.007
	local dlugi = math.random() < 0.25 -- część to wstążki
	local o = nowy("Frame", { BackgroundColor3 = kol, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(x, y), Size = UDim2.fromScale(w, w * (if dlugi then 3.2 else 1.7)),
		SizeConstraint = Enum.SizeConstraint.RelativeXX, Rotation = math.random(0, 360), ZIndex = 4 }, e.gui)
	if math.random() < 0.3 then -- folia: błysk w gradiencie
		nowy("UIGradient", { Rotation = math.random(0, 180), Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, kol),
			ColorSequenceKeypoint.new(0.5, Color3.new(1, 1, 1)), ColorSequenceKeypoint.new(1, kol) }) }, o)
	end
	table.insert(k.konfetti, { o = o, x = x, y = y, vx = vx, vy = vy, w = w, faza = math.random() * 6.28,
		wf = 6 + math.random() * 8, rs = (math.random() - 0.5) * 600, zycie = 0 })
end

local function armatka(k: any, e: any, lewa: boolean, ile: number, kolor: Color3, tecza: boolean)
	if not e then
		return
	end
	local losuj = paletaKonfetti(kolor, tecza)
	local x0 = if lewa then 0.02 else 0.98
	for _ = 1, ile do
		local kat = math.rad(55 + math.random() * 25) -- od poziomu, w stronę środka
		local v = 1.0 + math.random() * 0.75
		kawalek(k, e, losuj(), x0, 1.02, (if lewa then 1 else -1) * math.cos(kat) * v * 0.62, -math.sin(kat) * v)
	end
end

local function deszczKonfetti(k: any, e: any, ile: number, kolor: Color3, tecza: boolean)
	if not e then
		return
	end
	local losuj = paletaKonfetti(kolor, tecza)
	for _ = 1, ile do
		kawalek(k, e, losuj(), math.random(), -0.05 - math.random() * 0.35, (math.random() - 0.5) * 0.1, 0.1 + math.random() * 0.2)
	end
end

local function krokKonfetti(k: any, dt: number)
	local lista = k.konfetti
	for i = #lista, 1, -1 do
		local c = lista[i]
		c.zycie += dt
		c.vy = math.min(c.vy + 1.5 * dt, 0.32) -- grawitacja, potem opór powietrza (folia opada wolno)
		c.vx *= math.max(0, 1 - 1.6 * dt)
		c.faza += c.wf * dt
		c.x += (c.vx + math.sin(c.faza * 0.5) * 0.05) * dt
		c.y += c.vy * dt
		local o = c.o
		o.Position = UDim2.fromScale(c.x, c.y)
		o.Rotation += c.rs * dt
		local sz = o.Size
		o.Size = UDim2.fromScale(c.w * (0.15 + 0.85 * math.abs(math.cos(c.faza))), sz.Y.Scale)
		if c.y > 1.1 or c.zycie > 5 then
			o:Destroy()
			table.remove(lista, i)
		end
	end
end

-- flara przy wybuchu (jak w kinie): pozioma smuga z miękkiej poświaty w barwie rzadkości i jasnego rdzenia, od Epic
-- także pionowa i krzyżyk-gwiazda w punkcie wybuchu; rozciąga się w 0,2 s i gaśnie, zwężając się
local function flara(e: any, sx: number, sy: number, kolor: Color3, st: number)
	local tex = MIEKKI
	if not (e and tex) then
		return
	end
	local dl = ({ 0.8, 1.0, 1.3, 1.7, 1.9 })[st]
	local function smuga(pion: boolean, kol: Color3, grub: number, przezr: number, dlug: number)
		local il = nowy("ImageLabel", { BackgroundTransparency = 1, Image = tex, ImageColor3 = kol, ImageTransparency = przezr,
			ScaleType = Enum.ScaleType.Stretch, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(sx, sy),
			Size = if pion then UDim2.fromScale(grub * 0.56, 0) else UDim2.fromScale(0, grub), ZIndex = 3 }, e.gui)
		TS:Create(il, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ Size = if pion then UDim2.fromScale(grub * 0.56, dlug * 0.75) else UDim2.fromScale(dlug, grub) }):Play()
		task.delay(0.22, function()
			TS:Create(il, TweenInfo.new(0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { ImageTransparency = 1,
				Size = if pion then UDim2.fromScale(grub * 0.15, dlug * 0.9) else UDim2.fromScale(dlug * 1.15, grub * 0.25) }):Play()
		end)
		Debris:AddItem(il, 0.85)
	end
	local jasny = Color3.new(1, 1, 1):Lerp(kolor, 0.2)
	smuga(false, kolor, 0.12, 0.25, dl)
	smuga(false, jasny, 0.03, 0, dl * 0.9)
	if st >= 3 then
		smuga(true, kolor, 0.09, 0.35, dl * 0.7)
		smuga(true, jasny, 0.022, 0.05, dl * 0.6)
	end
end

-- fala na ekranie: rozchodzący się pierścień w barwie rzadkości
local function falaEkranu(e: any, sx: number, sy: number, kolor: Color3, opozn: number, rozmiar: number)
	if not e then
		return
	end
	task.delay(opozn, function()
		if not e.gui.Parent then
			return
		end
		local r = nowy("ImageLabel", { BackgroundTransparency = 1, Image = PIERSCIEN, ImageColor3 = Color3.new(1, 1, 1):Lerp(kolor, 0.5),
			ImageTransparency = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(sx, sy), Size = UDim2.fromScale(0.05, 0.05),
			SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = 3 }, e.gui)
		TS:Create(r, TweenInfo.new(0.65, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ Size = UDim2.fromScale(rozmiar * 1.3, rozmiar * 1.3), ImageTransparency = 1 }):Play()
		Debris:AddItem(r, 0.7)
	end)
end

-- punkt świata → ułamki ekranu
local function naEkran(p: Vector3): (number, number)
	local kam = workspace.CurrentCamera
	local v = kam:WorldToViewportPoint(p)
	local r = kam.ViewportSize
	return v.X / math.max(r.X, 1), v.Y / math.max(r.Y, 1)
end

-- miękka, okrągła poświata: koncentryczne półprzezroczyste koła (im bliżej środka, tym jaśniej); rozmiar ustawia się
-- na zwróconej ramce
local function poswiataKolo(rodzic: Instance, kolor: Color3, mocna: number, z: number): ImageLabel
	return nowy("ImageLabel", { BackgroundTransparency = 1, Image = MIEKKI, ImageColor3 = kolor, ImageTransparency = 1 - 0.95 * mocna,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0, 0), ZIndex = z }, rodzic)
end

local function kolorPoswiaty(f: ImageLabel, kolor: Color3)
	f.ImageColor3 = kolor
end

local stuk: (s: any, auto: boolean) -> ()

------------------------------------------------------------ START
-- przycisk SKIP: żółta pigułka w prawym dolnym rogu, nad pasem kina (0,085 ekranu) i warstwą stuknięć (najmniej 44 pkt wysokości — cel dotyku)
local function guzikSkip(rodzic: Instance): TextButton
	local b = nowy("TextButton", { Name = "Skip", Text = "", AutoButtonColor = true, AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.fromScale(0.975, 0.89), Size = UDim2.fromScale(0.11, 0.11), BackgroundColor3 = Color3.fromRGB(255, 212, 58),
		ZIndex = 9 }, rodzic)
	nowy("UISizeConstraint", { MinSize = Vector2.new(104, 44), MaxSize = Vector2.new(170, 64) }, b)
	nowy("UICorner", { CornerRadius = UDim.new(0.5, 0) }, b)
	nowy("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(255, 190, 120)) }, b)
	nowy("UIStroke", { Color = INK, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, b)
	napis(b, "SKIP", { Name = "Napis", Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.7, 0.56), ZIndex = 10 }, 2)
	return b
end

-- Karol 30.12 (zadanie: skracanie animacji): sakwa od razu wybucha, a przedmiot leci szybciej; w locie skraca tylko lot
function S.pomin(s: any)
	local k = s.sak
	if not k or k.skrot or k.gotowe then
		return
	end
	k.skrot = true
	if k.guzikSkip then
		k.guzikSkip.Visible = false
	end
	if k.lot then
		return
	end
	k.tapniete = k.tapy
	k.etap = math.min(#k.kolory, 4)
	k.napieciePoszlo = true
	for _, n in { "upadek", "plecak", "korek", "szelest", "lina" } do
		k.bylo[n] = true -- dźwięki pominiętych klatek nie grają naraz
	end
	k.zegar = math.max(k.zegar, (Ruch.wybuch - 4) / FPS)
	local e = k.ekran
	if e then
		e.tap.TextTransparency = 1
		local st = e.tap:FindFirstChildOfClass("UIStroke")
		if st then
			st.Transparency = 1
		end
	end
end

function S.start(s: any, d: any): boolean
	if not okRuch or type(Ruch) ~= "table" then
		return false
	end
	local kont = RS:FindFirstChild("SakwyBizuterii")
	local wzor = kont and kont:FindFirstChild(tostring(d.kraina or "las"))
	if not (wzor and wzor:IsA("Model")) then
		return false
	end
	local m = wzor:Clone()
	-- przód sakwy (+Z) do kamery, dno na blacie lady
	local doKam = (s.poz - s.cel) * Vector3.new(1, 0, 1)
	doKam = if doKam.Magnitude > 0.1 then doKam.Unit else Vector3.new(0, 0, 1)
	local podstawa = s.cel - Vector3.new(0, 0.3, 0)
	local kotw = CFrame.lookAt(podstawa, podstawa - doKam)
	local czesci = {}
	for _, c in m:GetChildren() do
		if c:IsA("BasePart") and c.Name ~= "Korzen" then
			local sciezka = if c.Name == "SakwaCialo" then "Sakwa" else c.Name
			local sp = Ruch.spoczynek[sciezka]
			local spCf = c:GetAttribute("Spoczynek")
			local spRoz = c:GetAttribute("RozmiarSpoczynku")
			if sp and Ruch.sciezki[sciezka] and typeof(spCf) == "CFrame" and typeof(spRoz) == "Vector3" then
				local mSp, sSp = cfKlatki(sp)
				local lok = mSp:Inverse() * spCf
				table.insert(czesci, { czesc = c, sciezka = sciezka, lokPoz = lok.Position / sSp, lokObr = lok.Rotation,
					rozmiar = spRoz, skalaSpocz = sSp })
			end
		end
	end
	if #czesci == 0 then
		m:Destroy()
		return false
	end
	local korzen = m:FindFirstChild("Korzen") :: BasePart?
	local cialo = m:FindFirstChild("SakwaCialo") :: BasePart?
	local ruchKorzenia = nil
	if korzen and cialo then
		-- kości zostają w tym samym położeniu względem ciała
		ruchKorzenia = (cialo:GetAttribute("Spoczynek") :: CFrame):Inverse() * (korzen:GetAttribute("Spoczynek") :: CFrame)
	end
	m.Parent = s.folder

	local stopien = math.clamp(tonumber(d.stopien) or 1, 1, 5)
	local kolor: Color3 = if typeof(d.kolor) == "Color3" then d.kolor else Color3.new(1, 1, 1)
	local kolory = if type(d.kolory) == "table" and #d.kolory > 0 then d.kolory else { kolor }

	-- poświata konturu (rośnie przy drżeniu), światło i iskierki z otworu
	local h = Instance.new("Highlight")
	h.FillTransparency = 1
	h.OutlineTransparency = 1
	h.OutlineColor = kolory[1]
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Adornee = m
	h.Parent = m
	local otwor = punkt(s.folder, kotw * CFrame.new(0, 1.05 * SKALA, 0))
	local swiatlo = Instance.new("PointLight")
	swiatlo.Range = 0
	swiatlo.Brightness = 1.1
	swiatlo.Color = kolory[1]
	swiatlo.Shadows = false
	swiatlo.Parent = otwor
	local iskierki = emiter(otwor, MIEKKI, ColorSequence.new(kolory[1]),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.22), NumberSequenceKeypoint.new(1, 0) }),
		NumberRange.new(1.5, 3.5), NumberRange.new(0.5, 0.9), Vector3.new(0, 2, 0))
	iskierki.SpreadAngle = Vector2.new(35, 35)
	iskierki.EmissionDirection = Enum.NormalId.Top
	local podloga = punkt(s.folder, kotw * CFrame.new(0, 0.15, 0))
	local kurz = emiter(podloga, grafika("KuzniaDym"), ColorSequence.new(Color3.fromRGB(240, 236, 228)),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1.1) }),
		NumberRange.new(1.5, 2.6), NumberRange.new(0.45, 0.8), Vector3.new(0, 0.6, 0))
	kurz.SpreadAngle = Vector2.new(10, 180)
	kurz.EmissionDirection = Enum.NormalId.Front
	kurz.LightEmission = 0
	kurz.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1) })

	-- stuknięcia: 3 (legenda i unique 4); awanse rzadkości na losowych stuknięciach, napis przed wybuchem najwyżej
	-- LEGENDARY (unique zostaje niespodzianką na wybuch)
	local tapy = if stopien >= 4 then 4 else 3
	local awanse = math.min(stopien, 4) - 1
	local wolne = {}
	for i = 1, tapy do
		wolne[i] = i
	end
	local plan = {}
	for _ = 1, awanse do
		local j = math.random(1, #wolne)
		plan[wolne[j]] = true
		table.remove(wolne, j)
	end
	local e = ekran()
	s.sak = {
		model = m, czesci = czesci, korzen = korzen, cialo = cialo, ruchKorzenia = ruchKorzenia, kotw = kotw,
		stopien = stopien, kolor = kolor, kolory = kolory, dane = d, h = h, otwor = otwor, swiatlo = swiatlo,
		iskierki = iskierki, kurz = kurz, podloga = podloga, zegar = 0, klatka = 1,
		bylo = {}, tecza = stopien >= 5, ekran = e, tapy = tapy, tapniete = 0, plan = plan, etap = 1, puls = 0,
		ostTap = 0, najazdNap = 0, zatrzymaj = 0, polaczenia = {}, konfetti = {},
	}
	local k = s.sak
	if e then
		table.insert(k.polaczenia, e.guzik.MouseButton1Down:Connect(function()
			stuk(s, false)
		end))
		table.insert(k.polaczenia, UIS.InputBegan:Connect(function(io)
			if io.KeyCode == Enum.KeyCode.Space or io.KeyCode == Enum.KeyCode.ButtonA or io.KeyCode == Enum.KeyCode.Return then
				stuk(s, false)
			end
		end))
	end
	if e and d.skip == true then -- Karol 30.12 (zadanie: skracanie animacji): SKIP od drugiej sakwy (OknaLosowania.wolnoSkrocic)
		k.guzikSkip = guzikSkip(e.gui)
		table.insert(k.polaczenia, k.guzikSkip.Activated:Connect(function()
			S.pomin(s)
		end))
	end
	s.fokus = s.cel + Vector3.new(0, 0.3, 0)
	S.ustaw(s, 1)
	d.dziala = true
	return true
end

function S.ustaw(s: any, f: number)
	local k = s.sak
	-- podskok przy stuknięciu: sakwa wyskakuje i rozciąga się w górę, potem siada (puls 1 → 0)
	local u = math.sin(math.pi * (1 - math.clamp(k.puls or 0, 0, 1)))
	if (k.puls or 0) <= 0 then
		u = 0
	end
	local sy, sxz, skok = 1 + 0.16 * u, 1 - 0.06 * u, 0.32 * u
	for _, c in k.czesci do
		local cf, roz = pozaCzesci(c, f)
		if u > 0 then
			local p = cf.Position
			cf = CFrame.new(p.X * sxz, p.Y * sy + skok, p.Z * sxz) * cf.Rotation
			roz = if c.sciezka == "Sakwa" then roz * Vector3.new(sxz, sy, sxz) else roz * ((sy + sxz) / 2)
		end
		c.czesc.Size = roz
		c.czesc.CFrame = k.kotw * cf
		if c.sciezka == "Sakwa" and k.korzen and k.ruchKorzenia then
			k.korzen.CFrame = c.czesc.CFrame * k.ruchKorzenia
		end
	end
end

-- szczyt ciała (otwór) w świecie
local function gora(k: any): Vector3
	local c = k.cialo :: BasePart?
	if c then
		return (c.CFrame * CFrame.new(0, c.Size.Y * 0.36, 0)).Position
	end
	return k.otwor.Position
end

------------------------------------------------------------ stuknięcie (gracz albo samo)
stuk = function(s: any, auto: boolean)
	local k = s.sak
	if not k or k.lot or not k.napieciePoszlo or k.tapniete >= k.tapy then
		return
	end
	if not auto and k.czas - k.ostTap < 0.16 then
		return
	end
	k.tapniete += 1
	k.ostTap = k.czas
	local i = k.tapniete
	local awans = k.plan[i] == true
	if awans then
		k.etap = math.min(k.etap + 1, #k.kolory, 4)
	end
	local kol = k.kolory[k.etap] or k.kolor
	k.puls = 1
	s.wstrzas = math.max(s.wstrzas or 0, if awans then 0.13 + 0.02 * k.etap else 0.06 + 0.015 * i)
	k.najazdNap = math.min(0.42, k.najazdNap + 0.1)
	-- dźwięk: stuk coraz wyżej; awans — błysk dźwięku i dzwoneczki od epika
	dzwiek("hit", 0.35, 0.85 + 0.1 * i)
	dzwiek("tick", 0.3, 0.9 + 0.14 * i)
	if awans then
		dzwiek("shine", 0.5, 0.8 + 0.15 * k.etap)
		if k.etap >= 3 then
			dzwiek("dzwonki", 0.3 + 0.08 * k.etap, 0.9 + 0.08 * k.etap)
		end
	end
	if k.napiecie then
		TS:Create(k.napiecie, TweenInfo.new(0.3), { Volume = 0.25 + 0.07 * i, PlaybackSpeed = 1 + 0.06 * i }):Play()
	end
	-- iskry z otworu w barwie etapu, błysk ekranu, napis
	k.iskierki.Color = ColorSequence.new(kol)
	k.iskierki:Emit(if awans then 22 else 8)
	local e = k.ekran
	if e then
		blyskEkranu(e, kol, if awans then 0.6 else 0.88, if awans then 0.45 else 0.2)
		ustawBaner(e, NAZWY[k.etap] .. (if awans then "!" else ""), kol, if awans then 1.6 else 1.15, false)
		if awans then
			local sx, sy = naEkran(gora(k))
			gwiazdkiEkranu(e, sx, sy, kol, false, 10 + 3 * k.etap, 0.12)
		end
		e.tapSk.Scale = 0.8
		TS:Create(e.tapSk, POP, { Scale = 1 }):Play()
		if k.tapniete >= k.tapy then
			TS:Create(e.tap, TweenInfo.new(0.2), { TextTransparency = 1 }):Play()
			local st = e.tap:FindFirstChildOfClass("UIStroke")
			if st then
				TS:Create(st, TweenInfo.new(0.2), { Transparency = 1 }):Play()
			end
		end
	end
	if k.tapniete >= k.tapy then
		dzwiek("charge", 0.45, 1 + 0.05 * k.stopien) -- ostatnie stuknięcie: ładowanie przed wybuchem
	end
end

-- napisy i winieta gasną (przed kartą wyniku)
local function zgasEkran(k: any)
	local e = k.ekran
	if not e then
		return
	end
	local ti = TweenInfo.new(0.35)
	TS:Create(e.winieta, ti, { GroupTransparency = 1 }):Play()
	TS:Create(e.baner, ti, { TextTransparency = 1 }):Play()
	TS:Create(e.tap, ti, { TextTransparency = 1 }):Play()
	for _, o in { e.baner, e.tap } do
		local st = o:FindFirstChildOfClass("UIStroke")
		if st then
			TS:Create(st, ti, { Transparency = 1 }):Play()
		end
	end
	e.guzik.Visible = false
	if k.guzikSkip then
		k.guzikSkip.Visible = false
	end
end

------------------------------------------------------------ wybuch i wylot przedmiotu
local function wybuch(s: any)
	local k = s.sak
	local d = k.dane
	local st = k.stopien
	local kol = k.kolor
	local srodek = gora(k)
	local f = s.folder
	dzwiek("wybuch", 0.55, 1)
	dzwiek("boom", if st >= 4 then 0.6 else 0.4, if st >= 4 then 0.9 else 1.05)
	if k.napiecie then
		TS:Create(k.napiecie, TweenInfo.new(0.25), { Volume = 0 }):Play()
	end
	s.wstrzas = ({ 0.1, 0.12, 0.16, 0.3, 0.36 })[st]
	if type(d.naWybuch) == "function" then
		task.spawn(d.naWybuch)
	end
	-- stop-klatka (epic i wyżej), potem unique zwalnia
	k.wybuchReal = os.clock()
	k.zatrzymaj = os.clock() + ({ 0, 0, 0.07, 0.11, 0.14 })[st]
	k.najazdBaza = s.najazd or 0
	-- ekran: wielki napis rzadkości, błysk, gwiazdki z sakwy, konfetti od legendy; winieta zostaje jako reflektor
	local e = k.ekran
	if e then
		ustawBaner(e, NAZWY[st] .. "!", kol, ({ 1.7, 1.9, 2.3, 2.8, 3.2 })[st], k.tecza)
		e.baner.Size = UDim2.fromScale(({ 0.5, 0.55, 0.64, 0.74, 0.8 })[st], ({ 0.1, 0.11, 0.13, 0.15, 0.16 })[st])
		if st >= 4 then
			TS:Create(e.baner, TweenInfo.new(0.1, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 5, true), { Rotation = 4 }):Play()
		end
		blyskEkranu(e, Color3.new(1, 1, 1):Lerp(kol, if st >= 3 then 0.5 else 0.25), ({ 0.75, 0.65, 0.4, 0.25, 0.3 })[st],
			if st >= 4 then 0.9 else 0.5)
		local sx, sy = naEkran(srodek)
		gwiazdkiEkranu(e, sx, sy, kol, k.tecza, ({ 10, 14, 22, 32, 44 })[st], ({ 0.14, 0.17, 0.22, 0.3, 0.34 })[st])
		flara(e, sx, sy, kol, st)
		for i = 1, ({ 1, 1, 2, 2, 3 })[st] do
			falaEkranu(e, sx, sy, if k.tecza then Color3.fromHSV((i * 0.33) % 1, 0.6, 1) else kol, (i - 1) * 0.14, ({ 0.5, 0.6, 0.8, 1.1, 1.25 })[st])
		end
		-- konfetti: epic — lekkie armatki, legenda — armatki i deszcz, unique — dwie salwy w tęczy i gęsty deszcz
		if st >= 3 then
			local ile = ({ 0, 0, 16, 34, 44 })[st]
			armatka(k, e, true, ile, kol, k.tecza)
			armatka(k, e, false, ile, kol, k.tecza)
			if st >= 4 then
				deszczKonfetti(k, e, if k.tecza then 60 else 40, kol, k.tecza)
			end
			if st >= 5 then
				task.delay(0.45, function()
					if k.ekran and k.ekran.gui.Parent then
						armatka(k, e, true, 30, kol, true)
						armatka(k, e, false, 30, kol, true)
					end
				end)
			end
		end
		TS:Create(e.winieta, TweenInfo.new(0.6), { GroupTransparency = if st >= 3 then 0.35 else 0.7 }):Play()
		e.guzik.Visible = false
	end

	-- rozbłysk światła z otworu: duża miękka kula w barwie rzadkości i krótki biały rdzeń
	local p = punkt(f, CFrame.new(srodek))
	local b = billboard(p, "Blysk", ({ 6, 7, 9, 12, 13 })[st], false)
	local fl = obraz(b, MIEKKI, Color3.new(1, 1, 1):Lerp(kol, 0.6), 1)
	local rdz = obraz(b, MIEKKI, Color3.new(1, 1, 1), 2)
	TS:Create(fl, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1) }):Play()
	TS:Create(rdz, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(0.45, 0.45) }):Play()
	task.delay(0.12, function()
		TS:Create(rdz, TweenInfo.new(0.35), { ImageTransparency = 1, Size = UDim2.fromScale(0.25, 0.25) }):Play()
	end)
	task.delay(0.3, function()
		TS:Create(fl, TweenInfo.new(0.6), { ImageTransparency = 1, Size = UDim2.fromScale(0.7, 0.7) }):Play()
	end)
	-- miękka fala światła w świecie (pierścień rośnie z otworu)
	local b2 = billboard(p, "Fala", ({ 5, 6, 8, 11, 12 })[st], false)
	local pf = obraz(b2, PIERSCIEN, Color3.new(1, 1, 1):Lerp(kol, 0.4), 1)
	TS:Create(pf, TweenInfo.new(0.55, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 1), ImageTransparency = 1 }):Play()

	-- iskry wybuchu jak żar: miękkie świecące kropki rozlatują się i gasną (unique: w tęczy)
	local iskry = emiter(p, MIEKKI, if k.tecza then teczaSekwencja() else ColorSequence.new(Color3.new(1, 1, 1):Lerp(kol, 0.7)),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, if st >= 4 then 0.32 else 0.24), NumberSequenceKeypoint.new(1, 0) }),
		NumberRange.new(if st >= 4 then 7 else 5, if st >= 4 then 13 else 9), NumberRange.new(0.5, 1.1), Vector3.new(0, -6, 0))
	iskry.Drag = 2.5
	iskry.LightEmission = 1
	iskry:Emit(({ 24, 30, 40, 56, 70 })[st])
	-- dym z otworu
	local dym = emiter(p, grafika("KuzniaDym"), ColorSequence.new(Color3.fromRGB(245, 240, 255)),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 1.8) }),
		NumberRange.new(1.2, 2.4), NumberRange.new(0.6, 1), Vector3.new(0, 1.2, 0))
	dym.LightEmission = 0
	dym.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25), NumberSequenceKeypoint.new(1, 1) })
	dym:Emit(10)

	-- słup światła z otworu (od Rare): miękki snop z dwóch Beamów zwróconych do kamery — szeroka poświata w barwie
	-- rzadkości i jasny rdzeń; tekstura rozbłysku rozciągnięta wzdłuż słupa daje miękkie brzegi i zanik u góry.
	-- Rośnie w 0,25 s, oddycha, potem zwęża się i gaśnie (S.krok → krokSlupa). W środku lecą w górę iskry.
	if st >= 2 then
		local wys = ({ 0, 6, 10, 15, 17 })[st]
		local szer = ({ 0, 1.1, 1.9, 2.7, 3.1 })[st]
		local dol = punkt(f, CFrame.new(srodek + Vector3.new(0, -0.2, 0)))
		local a0 = Instance.new("Attachment")
		a0.Parent = dol
		local a1 = Instance.new("Attachment")
		a1.Position = Vector3.new(0, wys, 0)
		a1.Parent = dol
		local tex = MIEKKI or ""
		local function snop(kolDol: Color3, kolGora: Color3, przezr: number): Beam
			local bm = Instance.new("Beam")
			bm.Attachment0, bm.Attachment1 = a0, a1
			bm.FaceCamera = true
			bm.Texture = tex
			bm.TextureMode = Enum.TextureMode.Stretch
			bm.TextureLength = 1
			bm.LightEmission = 1
			bm.LightInfluence = 0
			bm.Segments = 12
			bm.Color = ColorSequence.new(kolDol, kolGora)
			bm.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, przezr), NumberSequenceKeypoint.new(0.6, przezr + 0.1),
				NumberSequenceKeypoint.new(1, 1) })
			bm.Width0, bm.Width1 = 0, 0
			bm.Parent = dol
			return bm
		end
		local jasny = Color3.new(1, 1, 1):Lerp(kol, 0.25)
		local poswiata = snop(kol, kol:Lerp(Color3.new(1, 1, 1), 0.3), 0.05)
		local rdzen = snop(Color3.new(1, 1, 1), jasny, 0.05)
		-- iskry w słupie
		local wzlot = emiter(dol, MIEKKI, if k.tecza then teczaSekwencja() else ColorSequence.new(jasny),
			NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.22), NumberSequenceKeypoint.new(1, 0) }),
			NumberRange.new(wys * 0.9, wys * 1.4), NumberRange.new(0.5, 0.9), Vector3.new(0, 0, 0))
		wzlot.SpreadAngle = Vector2.new(5, 5)
		wzlot.EmissionDirection = Enum.NormalId.Top
		wzlot:Emit(({ 0, 10, 22, 34, 44 })[st])
		wzlot.Rate = ({ 0, 6, 14, 22, 28 })[st]
		k.slup = { poswiata = poswiata, rdzen = rdzen, wzlot = wzlot, t0 = os.clock(), szer = szer,
			zycie = ({ 0, 0.8, 1.2, 1.8, 2.1 })[st] }
	end
	-- legendary i unique: fala uderzeniowa po ladzie (unique podwójna), deszcz złotych iskier
	if st >= 4 then
		local podst = k.podloga.Position
		for i = 1, if st >= 5 then 2 else 1 do
			task.delay((i - 1) * 0.22, function()
				if not f.Parent then
					return
				end
				local fala = neon(f, if k.tecza then Color3.fromHSV((i * 0.37) % 1, 0.6, 1) else kol, CFrame.new(podst),
					Vector3.new(0.06, 1, 1), 0.25)
				TS:Create(fala, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
					{ Size = Vector3.new(0.06, 12, 12), Transparency = 1 }):Play()
				Debris:AddItem(fala, 0.8)
			end)
		end
		local deszcz = emiter(p, MIEKKI, if k.tecza then teczaSekwencja() else ColorSequence.new(Color3.fromRGB(255, 214, 90)),
			NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.28), NumberSequenceKeypoint.new(1, 0.1) }),
			NumberRange.new(7, 12), NumberRange.new(1.2, 1.8), Vector3.new(0, -9, 0))
		deszcz.SpreadAngle = Vector2.new(30, 30)
		deszcz.EmissionDirection = Enum.NormalId.Top
		deszcz:Emit(if st >= 5 then 40 else 30)
	end

	-- poświata konturu gaśnie, w otworze zostaje światełko
	TS:Create(k.h, TweenInfo.new(0.8), { OutlineTransparency = if st >= 3 then 0.5 else 1 }):Play()
	k.iskierki.Rate = if st >= 3 then 6 else 0
	k.swiatlo.Range = if st >= 3 then 4 else 3

	-- przedmiot wylatuje z otworu
	k.lot = { t0 = k.zegar, start = srodek - Vector3.new(0, 0.55, 0), usta = srodek }
	local nosnik = punkt(f, CFrame.new(srodek))
	k.nosnik = nosnik
	local bb = billboard(nosnik, "Przedmiot", 5, false)
	bb.ClipsDescendants = false
	k.bb = bb
	-- aureola (miękka okrągła poświata) za przedmiotem
	k.aureola = poswiataKolo(bb, kol, ({ 0.5, 0.65, 0.85, 1, 1 })[st], 0)
	-- tło przedmiotu: miękkie promienie światła (god rays) — długie, cienkie smugi z rozbłysku rozchodzące się od środka,
	-- każda innej długości i grubości, migoczą i powoli obracają się; osobny, większy billboard tuż za przedmiotem
	local doKamT = (s.poz - srodek) * Vector3.new(1, 0, 1)
	doKamT = if doKamT.Magnitude > 0.1 then doKamT.Unit else Vector3.new(0, 0, 1)
	local tlo = billboard(nosnik, "Tlo", 11, false)
	tlo.ClipsDescendants = false
	tlo.StudsOffsetWorldSpace = -doKamT * 0.4
	k.tlo = tlo
	local texR = MIEKKI
	if texR then
		local kont = nowy("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(1, 1) }, tlo)
		k.snopyKont = kont
		k.snopy = {}
		local n = ({ 4, 6, 10, 14, 16 })[st]
		local baza = ({ 0.55, 0.45, 0.3, 0.2, 0.2 })[st]
		for i = 1, n do
			local il = nowy("ImageLabel", { BackgroundTransparency = 1, Image = texR, ScaleType = Enum.ScaleType.Stretch,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0, 0),
				Rotation = (i / n) * 180 + math.random() * 8,
				ImageColor3 = if i % 2 == 0 then Color3.new(1, 1, 1):Lerp(kol, 0.35) else kol, ImageTransparency = baza }, kont)
			table.insert(k.snopy, { il = il, dl = (0.55 + math.random() * 0.45) * ({ 0.6, 0.7, 0.85, 1, 1 })[st],
				gr = 0.016 + math.random() * 0.028, faza = math.random() * 6.28, baza = baza })
		end
		-- duża miękka poświata pod promieniami
		k.blask = poswiataKolo(tlo, kol, ({ 0.3, 0.4, 0.5, 0.6, 0.6 })[st], 0)
	end
	k.ikona = obraz(bb, if type(d.ikona) == "string" then d.ikona else "", Color3.new(1, 1, 1), 2)
	k.blyski = {}
	-- światło przedmiotu: mocny błysk na pokój, potem spokojna poświata w barwie rzadkości
	local sw = Instance.new("PointLight")
	sw.Color = kol
	sw.Shadows = false
	sw.Brightness = ({ 1.2, 1.5, 2, 2.6, 2.8 })[st]
	sw.Range = ({ 7, 8, 9, 11, 12 })[st]
	sw.Parent = nosnik
	k.swiatloPrz = sw
	TS:Create(sw, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Brightness = ({ 0.4, 0.5, 0.65, 0.75, 0.8 })[st], Range = ({ 4, 4.5, 5, 6, 6 })[st] }):Play()
	-- echo: gwiazdki unoszące się wokół przedmiotu w czasie zawisu (crescendo → pauza → echo)
	local echo = emiter(nosnik, MIEKKI, if k.tecza then teczaSekwencja() else ColorSequence.new(Color3.new(1, 1, 1):Lerp(kol, 0.6)),
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.25, 0.2), NumberSequenceKeypoint.new(0.5, 0.08),
			NumberSequenceKeypoint.new(0.75, 0.18), NumberSequenceKeypoint.new(1, 0) }),
		NumberRange.new(1, 2.2), NumberRange.new(1, 1.6), Vector3.new(0, 0.7, 0))
	echo.Rate = ({ 3, 5, 9, 14, 20 })[st]
	echo.Shape = Enum.ParticleEmitterShape.Sphere
	echo.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	echo.Drag = 2.2
	k.echo = echo
end

-- tor przedmiotu: z otworu w górę i ku kamerze, obroty, zawis z oddechem
local function lotPrzedmiotu(s: any, t: number)
	local k = s.sak
	local l = k.lot
	local st = k.stopien
	local doKam = (s.poz - l.usta) * Vector3.new(1, 0, 1)
	doKam = if doKam.Magnitude > 0.1 then doKam.Unit else Vector3.new(0, 0, 1)
	local szczyt = l.usta + Vector3.new(0, 1.7, 0) + doKam * 1.6
	local NAD = l.usta + Vector3.new(0, 1.15, 0) -- punkt prosto nad otworem: przedmiot najpierw wychodzi pionowo
	local PAUZA, WZNOS = 0.2, 1.3 -- chwila samego światła z otworu, potem powolne wysuwanie
	local CZAS = PAUZA + WZNOS
	local x = math.clamp((t - PAUZA) / WZNOS, 0, 1)
	local e = if x < 0.45 then 0.3 * (x / 0.45) ^ 1.3 else 0.3 + 0.7 * (1 - (1 - (x - 0.45) / 0.55) ^ 2.2) -- najpierw powoli z otworu, potem łuk
	local poz = (1 - e) ^ 2 * l.start + 2 * (1 - e) * e * NAD + e ^ 2 * szczyt
	if x >= 1 then
		poz = szczyt + Vector3.new(0, math.sin((t - CZAS) * 2.4) * 0.08, 0)
	end
	k.nosnik.CFrame = CFrame.new(poz)
	-- w worku pełny rozmiar (torba zasłania dół), lekkie kołysanie przy wysuwaniu, po dojściu „pop”
	local sk = if t < PAUZA then 0 else 0.82 + 0.18 * e
	if x >= 1 then
		local po = t - CZAS
		sk = 1 + math.max(0, 0.14 * (1 - po / 0.28)) * math.sin(math.min(po / 0.28, 1) * math.pi)
	end
	k.ikona.Size = UDim2.fromScale(sk * 0.5, sk * 0.5) -- billboard 5 studów, przedmiot ok. 2,5
	k.ikona.Rotation = math.sin(x * math.pi * 3) * 9 * (1 - x)
	if t >= PAUZA and not k.wysuwa then
		k.wysuwa = true
		dzwiek("whoosh", 0.35, 0.9 + 0.05 * st)
		k.iskierki.Rate = 30
	end
	if x >= 1 and k.wysuwa == true then
		k.wysuwa = 1
		k.iskierki.Rate = if st >= 3 then 6 else 0
	end
	local pr = math.clamp((t - (PAUZA + WZNOS * 0.5)) / 0.5, 0, 1)
	pr = 1 - (1 - pr) ^ 3
	local oddech = 1 + 0.05 * math.sin(t * 3)
	if k.snopy then
		k.snopyKont.Rotation = t * 10
		for i, sn in k.snopy do
			local dl = sn.dl * (0.65 + 0.35 * pr) * (0.82 + 0.18 * math.sin(t * 2.6 + sn.faza))
			sn.il.Size = UDim2.fromScale(dl, sn.gr)
			local migot = sn.baza + 0.3 * (0.5 + 0.5 * math.sin(t * 3.3 + sn.faza * 2))
			sn.il.ImageTransparency = 1 - (1 - migot) * pr
			if k.tecza then
				sn.il.ImageColor3 = Color3.fromHSV((t * 0.3 + i / #k.snopy) % 1, 0.5, 1)
			end
		end
		if k.blask then
			local r = (0.5 + 0.04 * math.sin(t * 4)) * pr
			k.blask.Size = UDim2.fromScale(r, r)
			if k.tecza then
				kolorPoswiaty(k.blask, Color3.fromHSV((t * 0.3 + 0.5) % 1, 0.5, 1))
			end
		end
	end
	if k.promienie then
		local r = ({ 0.8, 0.9, 1.05, 1.15, 1.2 })[st] * pr * oddech
		k.promienie.Size = UDim2.fromScale(r, r)
		k.promienie.Rotation = t * 35
		if k.tecza then
			k.promienie.ImageColor3 = Color3.fromHSV((t * 0.5) % 1, 0.55, 1)
		end
	end
	if k.promienie2 then
		local r = 0.9 * pr * (2 - oddech)
		k.promienie2.Size = UDim2.fromScale(r, r)
		k.promienie2.Rotation = -t * 22 + 15
		if k.tecza then
			k.promienie2.ImageColor3 = Color3.fromHSV((t * 0.5 + 0.5) % 1, 0.45, 1)
		end
	end
	if k.aureola then
		local r = (0.72 + 0.06 * math.sin(t * 4.5)) * math.clamp(t / 0.3, 0, 1)
		k.aureola.Size = UDim2.fromScale(r, r)
		if k.tecza then
			kolorPoswiaty(k.aureola, Color3.fromHSV((t * 0.4) % 1, 0.5, 1))
		end
	end
	if k.tecza and k.swiatloPrz then
		k.swiatloPrz.Color = Color3.fromHSV((t * 0.5) % 1, 0.6, 1)
	end
	-- kręgi światła rozchodzą się zza przedmiotu (od Rare; im rzadsze, tym częściej i mocniej)
	if st >= 2 and x >= 0.6 and t - (k.ostKrag or -9) >= ({ 9, 0.9, 0.7, 0.5, 0.42 })[st] then
		k.ostKrag = t
		local kr = nowy("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(0.25, 0.25), ZIndex = 0 }, k.bb)
		nowy("UICorner", { CornerRadius = UDim.new(0.5, 0) }, kr)
		local kk = if k.tecza then Color3.fromHSV((t * 0.6) % 1, 0.55, 1) else Color3.new(1, 1, 1):Lerp(k.kolor, 0.55)
		local obw = nowy("UIStroke", { Color = kk, Thickness = ({ 0, 3, 4, 6, 7 })[st], Transparency = 0.15 }, kr)
		local ti = TweenInfo.new(1.0, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		TS:Create(kr, ti, { Size = UDim2.fromScale(1.05, 1.05) }):Play()
		TS:Create(obw, ti, { Transparency = 1, Thickness = 1 }):Play()
		Debris:AddItem(kr, 1.05)
	end
	-- kulki światła krążą wokół przedmiotu po pochylonej elipsie (od Epic); z tyłu za przedmiotem, z przodu przed nim
	if st >= 3 then
		if not k.orbita then
			k.orbita = {}
			local iskra0 = MIEKKI
			for i = 1, ({ 0, 0, 5, 7, 9 })[st] do
				local g = obraz(k.bb, iskra0 or "", if k.tecza then Color3.fromHSV(i / 9, 0.5, 1) else Color3.new(1, 1, 1):Lerp(k.kolor, 0.35), 1)
				table.insert(k.orbita, g)
			end
		end
		local n = #k.orbita
		local pojaw = math.clamp((t - CZAS * 0.5) / 0.4, 0, 1)
		for i, g in k.orbita do
			local kat = t * 1.6 + (i / n) * math.pi * 2
			local sn = math.sin(kat)
			local rx, ry = 0.36 * pojaw, 0.13 * pojaw
			g.Position = UDim2.fromScale(0.5 + math.cos(kat) * rx, 0.55 + sn * ry - math.cos(kat) * 0.06)
			g.ZIndex = if sn > 0 then 3 else 0
			local w = (0.1 + 0.04 * sn) * pojaw * (1 + 0.25 * math.sin(t * 7 + i))
			g.Size = UDim2.fromScale(w, w)
			g.Rotation = t * 120 + i * 40
		end
	end
	-- dojście na szczyt: dźwięk rzadkości i gotowe → karta wyniku
	if x >= 1 and not k.naSzczycie then
		k.naSzczycie = true
		if st >= 5 then
			dzwiek("chor", 0.55, 1)
			dzwiek("fanfara", 0.4, 1)
		elseif st >= 4 then
			dzwiek("fanfara", 0.5, 1)
			dzwiek("opad", 0.4, 1)
		elseif st >= 3 then
			dzwiek("dzwonki", 0.5, 1)
		else
			dzwiek("shine", 0.35, 1.1)
		end
	end
	local zawis = if k.skrot then (if st >= 4 then 1.4 else 0.7) else ({ 0.7, 0.8, 1.1, 1.5, 1.9 })[st]
	if x >= 1 and not k.gotowe and t - CZAS >= zawis then
		k.gotowe = true
		zgasEkran(k)
		local d = k.dane
		if type(d.gotowe) == "function" then
			task.spawn(d.gotowe)
		end
	end
end

-- słup światła: wzrost, oddech i gaśnięcie (szerokość Beamów)
local function krokSlupa(k: any)
	local sl = k.slup
	if not sl or not sl.poswiata.Parent then
		return
	end
	local t = os.clock() - sl.t0
	local wzrost = 1 - (1 - math.clamp(t / 0.25, 0, 1)) ^ 3
	local gasnie = 1 - math.clamp((t - sl.zycie) / 0.55, 0, 1)
	local oddech = 1 + 0.08 * math.sin(t * 9)
	local w = sl.szer * wzrost * gasnie * oddech
	-- na starcie błysk szerszy (uderzenie światła), potem węższy snop rozszerzający się ku górze
	local uderzenie = 1 + 0.8 * math.max(0, 1 - t / 0.3)
	sl.poswiata.Width0, sl.poswiata.Width1 = w * 1.1 * uderzenie, w * 1.9 * uderzenie
	sl.rdzen.Width0, sl.rdzen.Width1 = w * 0.32, w * 0.5
	if t > sl.zycie then
		sl.wzlot.Rate = 0
	end
end

------------------------------------------------------------ KROK (co klatkę)
local function zaszlo(k: any, nazwa: string, f: number, prog: number): boolean
	if f >= prog and not k.bylo[nazwa] then
		k.bylo[nazwa] = true
		return true
	end
	return false
end

function S.krok(s: any, _t: number, dt: number)
	local k = s.sak
	if not k then
		return
	end
	-- stop-klatka przy wybuchu, unique potem chwilę zwalnia
	local tempo = 1
	local teraz = os.clock()
	if teraz < k.zatrzymaj then
		tempo = 0
	elseif k.skrot and k.lot then
		tempo = 2.2 -- po SKIP lot przedmiotu szybciej
	elseif k.tecza and k.wybuchReal and teraz - k.wybuchReal < 0.6 then
		tempo = 0.35
	end
	k.zegar += dt * tempo
	k.czas = (k.czas or 0) + dt * tempo -- nie cofa się w pętli drżenia (do stuknięć)
	k.puls = math.max(0, (k.puls or 0) - dt * 4.5)
	krokKonfetti(k, dt)
	krokSlupa(k)
	local WYB = Ruch.wybuch :: number
	-- klatka z zegara; drżenie 66→74 powtarza się, dopóki są stuknięcia do zrobienia
	local f = 1 + k.zegar * FPS
	if k.tapniete < k.tapy and f >= 74 then
		k.zegar -= 8 / FPS
		f -= 8
	end
	f = math.min(f, #Ruch.sciezki.Sakwa)
	S.ustaw(s, f)

	-- napięcie: od klatki 53 napis rzadkości, TAP!, ciemne brzegi; stuknięcie samo po chwili bez reakcji
	if f >= 53 and not k.napieciePoszlo then
		k.napieciePoszlo = true
		k.ostTap = k.czas
		local e = k.ekran
		if e then
			ustawBaner(e, NAZWY[1], k.kolory[1], 1.3, false)
			e.tap.TextTransparency = 0
			TS:Create(e.winieta, TweenInfo.new(0.8), { GroupTransparency = 0.25 }):Play()
		end
	end
	if k.napieciePoszlo and not k.lot and k.tapniete < k.tapy then
		if k.czas - k.ostTap >= (if k.tapniete == 0 then AUTO_PIERWSZE else AUTO) then
			stuk(s, true)
		end
		local e = k.ekran
		if e then
			-- TAP! pod sakwą, pulsuje
			local sx, sy = naEkran(k.kotw.Position - Vector3.new(0, 0.25, 0))
			e.tap.Position = UDim2.fromScale(sx, math.min(sy + 0.03, 0.86))
			e.tap.Rotation = math.sin(k.czas * 9) * 6
		end
	end
	if not k.lot then
		s.najazd = (s.najazd or 0) + (k.najazdNap - (s.najazd or 0)) * math.min(1, dt * 6)
	end

	-- zdarzenia z klatek
	if zaszlo(k, "upadek", f, 9) then
		dzwiek("upadek", 0.55, 1.05)
		k.kurz:Emit(12)
		s.wstrzas = 0.07
	end
	if zaszlo(k, "plecak", f, 10.5) then
		dzwiek("plecak", 0.3, 1.15)
	end
	if zaszlo(k, "korek", f, Ruch.rozwiazanie) then
		dzwiek("korek", 0.5, 1)
	end
	if zaszlo(k, "szelest", f, 52) then
		dzwiek("szelest", 0.3, 1.2)
		k.napiecie = dzwiek("napiecie", 0.2, 1 + 0.05 * k.stopien)
		k.napiecie.Looped = true -- gra, dopóki gracz stuka (wybuch ją wycisza)
	end
	if zaszlo(k, "lina", f, 64) then
		dzwiek("tick", 0.18, 0.7)
	end

	-- drżenie: poświata w barwie obecnego etapu rzadkości, rośnie ze stuknięciami (unique: tęcza dopiero po wybuchu)
	if f >= 53 and not k.lot then
		local p = math.clamp((k.tapniete + (if k.tapniete >= k.tapy then 1 else 0.3 * k.puls)) / (k.tapy + 1), 0, 1)
		local kol = k.kolory[k.etap] or k.kolor
		k.h.OutlineColor = kol
		k.h.OutlineTransparency = 0.7 - 0.6 * p
		k.swiatlo.Color = kol
		k.swiatlo.Range = 2 + 4 * p -- mocniej barwi cały pokój maga
		k.iskierki.Color = ColorSequence.new(kol)
		k.iskierki.Rate = 4 + 26 * p
		k.otwor.CFrame = CFrame.new(gora(k))
		s.wstrzas = math.max(s.wstrzas or 0, 0.008 + 0.025 * p)
	end

	if zaszlo(k, "wybuch", f, WYB) then
		wybuch(s)
	end
	if k.lot then
		local t = k.zegar - k.lot.t0
		lotPrzedmiotu(s, t)
		-- kamera najeżdża na wylatujący przedmiot
		-- kamera najpierw patrzy na otwór (widać wysuwanie), potem płynnie przechodzi na przedmiot
		local ku = math.clamp((t - 0.5) / 1.0, 0, 1)
		s.fokus = k.lot.usta:Lerp(k.nosnik.Position, ku * ku * (3 - 2 * ku)) - Vector3.new(0, 1.5, 0)
		local baza = k.najazdBaza or 0
		s.najazd = baza + (0.9 - baza) * (1 - (1 - math.clamp((t - 0.4) / 1.3, 0, 1)) ^ 2)
		if k.tecza then
			k.h.OutlineColor = Color3.fromHSV((k.zegar * 0.8) % 1, 0.6, 1)
			k.swiatlo.Color = k.h.OutlineColor
			if k.slup and k.slup.poswiata.Parent then
				local h = (k.zegar * 0.8 + 0.5) % 1
				k.slup.poswiata.Color = ColorSequence.new(Color3.fromHSV(h, 0.6, 1), Color3.fromHSV((h + 0.25) % 1, 0.5, 1))
			end
		end
	end
end

function S.sprzataj(s: any)
	local k = s.sak
	if k then
		if k.napiecie then
			k.napiecie:Stop()
		end
		for _, c in k.polaczenia or {} do
			c:Disconnect()
		end
		if k.ekran then
			k.ekran.gui:Destroy()
		end
	end
	s.sak = nil
end

return S
