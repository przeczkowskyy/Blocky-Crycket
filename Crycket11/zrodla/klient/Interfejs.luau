-- Ekrany gry z grafik (Grafiki.luau). Mecz: tablica wyniku i pierścień mocy, pod którym kryją się trzy skille. Poczekalnia: PLAY i SKILLS.
-- Okno SKILLS: trzy gniazda i karty skilli. Te same akcje działają z klawiatury, pada i dotyku.
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")
local GuiService = game:GetService("GuiService")
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local OBR = require(Crycket:WaitForChild("Grafiki"))
local Skille = require(Crycket:WaitForChild("Skille"))
local RGB, U2, UO, US, V2 = Color3.fromRGB, UDim2.new, UDim2.fromOffset, UDim2.fromScale, Vector2.new
local sin, cos, rad, min, max, floor = math.sin, math.cos, math.rad, math.min, math.max, math.floor
local I = {}
local FONT, BIEL, ATRAMENT, SZARY = Enum.Font.FredokaOne, RGB(255, 250, 255), RGB(42, 20, 80), RGB(118, 108, 150)
local RZYMSKIE = { "1", "2", "3" }

local function nowy(klasa, wl, rodzic)
	local x = Instance.new(klasa)
	for k, v in wl do x[k] = v end
	x.Parent = rodzic
	return x
end
local function rogi(x, r) return nowy("UICorner", { CornerRadius = r }, x) end
local function napis(rodzic, wl)
	local n = nowy("TextLabel", { BackgroundTransparency = 1, Font = FONT, TextColor3 = BIEL, TextScaled = true, AnchorPoint = V2(0.5, 0.5) }, rodzic)
	local g = wl.Obrys or 2.5
	wl.Obrys = nil
	for k, v in wl do n[k] = v end
	if g > 0 then nowy("UIStroke", { Color = ATRAMENT, Thickness = g }, n) end
	return n
end
local function obraz(rodzic, nazwa, wl)
	local n = nowy("ImageLabel", { BackgroundTransparency = 1, Image = OBR[nazwa], AnchorPoint = V2(0.5, 0.5), ScaleType = Enum.ScaleType.Fit }, rodzic)
	for k, v in wl do n[k] = v end
	return n
end
-- przycisk z grafiki; lekko się wciska
local function guzik(rodzic, nazwa, wl)
	local n = nowy("ImageButton", { BackgroundTransparency = 1, Image = OBR[nazwa] or "", AnchorPoint = V2(0.5, 0.5), ScaleType = Enum.ScaleType.Fit, AutoButtonColor = false }, rodzic)
	for k, v in wl do n[k] = v end
	local sk = nowy("UIScale", {}, n)
	local function do_(x) TweenService:Create(sk, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = x }):Play() end
	n.MouseEnter:Connect(function() do_(1.06) end)
	n.MouseLeave:Connect(function() do_(1) end)
	n.InputBegan:Connect(function(w) if w.UserInputType == Enum.UserInputType.MouseButton1 or w.UserInputType == Enum.UserInputType.Touch then do_(0.92) end end)
	n.InputEnded:Connect(function() do_(1) end)
	n.SelectionGained:Connect(function() do_(1.08) end)
	n.SelectionLost:Connect(function() do_(1) end)
	return n
end
local function podskok(x, od)
	local sk = x:FindFirstChildOfClass("UIScale") or nowy("UIScale", {}, x)
	sk.Scale = od
	TweenService:Create(sk, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

local gui = nowy("ScreenGui", { Name = "Crycket11", ResetOnSpawn = false, ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets, DisplayOrder = 5 }, nil)
local swiat = nowy("ScreenGui", { Name = "CyfraMocy", ResetOnSpawn = false, ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets, DisplayOrder = 4 }, nil) -- ten sam układ co WorldToViewportPoint, także na telefonie z wcięciem
local przejscie = nowy("ScreenGui", { Name = "Przejscie", ResetOnSpawn = false, ScreenInsets = Enum.ScreenInsets.None, DisplayOrder = 50 }, Players.LocalPlayer:WaitForChild("PlayerGui")) -- od razu, bo zasłania też wczytywanie
local ekrany = {}
for _, n in { "mecz", "poczekalnia", "scena", "okno" } do ekrany[n] = nowy("Frame", { Name = n, BackgroundTransparency = 1, Size = US(1, 1), Visible = false }, gui) end

---------------------------------------------------------------- sterowanie
local function kontekst(nazwa, waga) return nowy("InputContext", { Name = nazwa, Priority = waga, Enabled = false }, nil) end
local kMecz, kPocz, kScena, kOkno = kontekst("Mecz", 2000), kontekst("Poczekalnia", 2000), kontekst("Scena", 2000), kontekst("Okno", 2100)
local function akcja(kon, nazwa, klawisze, przycisk)
	local a = nowy("InputAction", { Name = nazwa, Type = Enum.InputActionType.Bool }, kon)
	for _, k in klawisze do nowy("InputBinding", { KeyCode = k }, a) end
	if przycisk then nowy("InputBinding", { UIButton = przycisk }, a) end
	return a.Pressed
end
local K = Enum.KeyCode

---------------------------------------------------------------- mecz: wynik i dwa małe przyciski
local mecz = ekrany.mecz
local tablica = obraz(mecz, "Score", { Name = "Wynik", AnchorPoint = V2(0.5, 0), Position = U2(0.5, 0, 0, 2), Size = UO(238, 78) })
obraz(tablica, "IconBall", { Position = US(0.504, 0.49), Size = US(0.19, 0.58) })
local pola = {}
for i, w in { { 0.235, "GOALS" }, { 0.765, "SAVES" } } do
	napis(tablica, { Text = w[2], Position = US(w[1], 0.23), Size = US(0.26, 0.19), Obrys = 2 })
	pola[i] = napis(tablica, { Text = "0", Position = US(w[1], 0.58), Size = US(0.24, 0.52), Obrys = 3 })
end
function I.wynik(g, o)
	for i, w in { g, o } do
		if pola[i].Text ~= tostring(w) then
			pola[i].Text = tostring(w)
			podskok(pola[i], 1.9)
		end
	end
end
local dom = guzik(mecz, "BtnHome", { Name = "Dom", Position = UO(44, 48), Size = UO(64, 64) })
local ksiazka = guzik(mecz, "BtnSkills", { Name = "Ksiazka", Position = UO(118, 48), Size = UO(64, 64) })
I.dom = akcja(kMecz, "Dom", { K.H, K.ButtonSelect }, dom)
local otworzMecz = akcja(kMecz, "Okno", { K.Tab, K.ButtonY }, ksiazka)

---------------------------------------------------------------- pierścień mocy: ładuje się zgodnie z zegarem, trzy barwne odcinki to trzy poziomy
local ROZM, SLOT, PROMIEN = 156, 88, 138
local wezel = nowy("Frame", { Name = "Moc", AnchorPoint = V2(0.5, 0.5), Position = U2(1, -(ROZM / 2 + 28), 1, -(ROZM / 2 + 26)), Size = UO(ROZM, ROZM), BackgroundTransparency = 1 }, mecz)
local lunaP = obraz(wezel, "RingFull", { Name = "Luna", Position = US(0.5, 0.5), Size = US(1.1, 1.1), ImageTransparency = 1, ZIndex = 1 })
obraz(wezel, "RingEmpty", { Name = "Tor", Position = US(0.5, 0.5), Size = US(1, 1), ZIndex = 2 })
local pierscien = nowy("ImageButton", { Name = "Pierscien", BackgroundTransparency = 1, Image = "", AutoButtonColor = false, Size = US(1, 1), ZIndex = 8 }, wezel)
rogi(pierscien, UDim.new(0.5, 0))
local wezelSk = nowy("UIScale", {}, wezel)
local polowki = {}
for i = 1, 2 do
	local r = nowy("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, Position = US(if i == 1 then 0.5 else 0, 0), Size = US(0.5, 1), ZIndex = 3 }, wezel)
	local o = obraz(r, "RingFull", { AnchorPoint = V2(0, 0), Position = US(if i == 1 then -1 else 0, 0), Size = US(2, 1), ZIndex = 3 })
	polowki[i] = nowy("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.499, 0), NumberSequenceKeypoint.new(0.501, 1), NumberSequenceKeypoint.new(1, 1) }), Rotation = 0 }, o)
end
local procent = napis(wezel, { Name = "Procent", Position = US(0.5, 0.47), Size = US(0.52, 0.30), Text = "0", Obrys = 3.5, ZIndex = 5 })
local podpis = napis(wezel, { Name = "Podpis", Position = US(0.5, 0.67), Size = US(0.40, 0.12), Text = "POWER", Obrys = 2, ZIndex = 5, TextColor3 = RGB(206, 190, 255) })
local klaw = nowy("Frame", { Name = "Klawisz", AnchorPoint = V2(0.5, 0.5), Position = US(0.5, 1.0), Size = UO(34, 30), BackgroundColor3 = BIEL, ZIndex = 6 }, wezel)
rogi(klaw, UDim.new(0, 9))
nowy("UIStroke", { Color = ATRAMENT, Thickness = 3 }, klaw)
local klawT = napis(klaw, { Text = "E", Position = US(0.5, 0.5), Size = US(0.8, 0.8), Obrys = 0, TextColor3 = ATRAMENT, ZIndex = 7 })
local function luk(x) -- 0–1: ile pierścienia świeci
	local st = 360 * math.clamp(x, 0, 1)
	polowki[1].Rotation = min(180, st) -- prawa połowa: od góry w dół
	polowki[2].Rotation = max(180, st) -- lewa: od dołu w górę
end

-- wachlarz trzech skilli nad pierścieniem
local gniazda, otwarte, wach = {}, false, 0
local strzal -- funkcja z pętli gry
local function gniazdo(rodzic, i, d, jakGuzik) -- d: średnica obręczy; zwraca ramkę z obręczą, ikoną i kłódką
	local r = nowy(if jakGuzik then "ImageButton" else "Frame", { Name = "Gniazdo" .. i, AnchorPoint = V2(0.5, 0.5), Size = UO(d, d), BackgroundTransparency = 1 }, rodzic)
	if jakGuzik then r.AutoButtonColor, r.Image = false, "" end
	local sx, sy = if i == 3 then 210 / 168 else 1, 176 / 168
	local ob = obraz(r, "Slot" .. i, { Position = US(0.5, 0.52), Size = US(sx, sy), ScaleType = Enum.ScaleType.Stretch, ZIndex = 2 })
	local ik = obraz(r, "SkillSmok", { Position = US(0.5, 0.495), Size = US(0.72, 0.72), ZIndex = 3 })
	local kl = obraz(r, "IconLock", { Position = US(0.5, 0.48), Size = US(0.42, 0.42), ZIndex = 4, Visible = false })
	return { r = r, ob = ob, ik = ik, kl = kl, sk = nowy("UIScale", {}, r) }
end
for i = 1, 3 do
	local g = gniazdo(wezel, i, SLOT, true)
	g.r.Position, g.r.Visible, g.r.ZIndex = US(0.5, 0.5), false, 1
	g.nr = nowy("Frame", { AnchorPoint = V2(0.5, 0.5), Position = US(0.12, 0.12), Size = UO(28, 26), BackgroundColor3 = BIEL, ZIndex = 5 }, g.r)
	rogi(g.nr, UDim.new(0, 8))
	nowy("UIStroke", { Color = ATRAMENT, Thickness = 2.5 }, g.nr)
	napis(g.nr, { Text = tostring(i), Position = US(0.5, 0.5), Size = US(0.8, 0.86), Obrys = 0, TextColor3 = ATRAMENT, ZIndex = 6 })
	g.prog = napis(g.r, { Text = "", Position = US(0.5, 0.80), Size = US(0.7, 0.24), Obrys = 2.5, ZIndex = 5 })
	gniazda[i] = g
	akcja(kMecz, "Skill" .. i, ({ { K.One, K.DPadLeft }, { K.Two, K.DPadUp }, { K.Three, K.DPadRight } })[i], g.r):Connect(function() strzal(i) end)
end
function I.wachlarz(tak) otwarte = tak end
akcja(kMecz, "Wachlarz", { K.E, K.Space, K.ButtonX }, pierscien):Connect(function() otwarte = not otwarte end)

local rada = napis(mecz, { Name = "Rada", AnchorPoint = V2(0.5, 1), Position = U2(0.5, 0, 1, -20), Size = UO(400, 28), Text = "" })
local krzyk = napis(mecz, { Name = "Krzyk", Position = US(0.5, 0.30), Size = UO(520, 74), Text = "", Obrys = 5, Visible = false })
function I.krzycz(tekst, kolor) -- duży, krótki napis na środku
	krzyk.Text, krzyk.TextColor3, krzyk.Visible, krzyk.TextTransparency = tekst, kolor or BIEL, true, 0
	podskok(krzyk, 0.4)
	local ten = tekst
	task.delay(1.1, function() if krzyk.Text == ten then krzyk.Visible = false end end)
end

---------------------------------------------------------------- cyfra poziomu nad kotkiem (ScreenGui, pozycja ze świata co klatkę)
local cyfra = nowy("ImageLabel", { Name = "Cyfra", BackgroundTransparency = 1, AnchorPoint = V2(0.5, 1), ScaleType = Enum.ScaleType.Fit, Visible = false }, swiat)
local cyfraSk = nowy("UIScale", {}, cyfra)
local bylPoziom, cyfraOd = 0, 0
-- gdzie: punkt nad głową w świecie (nil chowa), poziom 1–3
function I.cyfra(t, gdzie, poziom)
	if poziom ~= bylPoziom then
		if poziom > bylPoziom then cyfraOd = t end
		bylPoziom = poziom
		if poziom > 0 then cyfra.Image = OBR["Digit" .. poziom] end
	end
	cyfra.Visible = gdzie ~= nil and poziom > 0
	if not cyfra.Visible then return end
	local kam = workspace.CurrentCamera
	local p, widac = kam:WorldToViewportPoint(gdzie)
	if not widac then
		cyfra.Visible = false
		return
	end
	local h = kam.ViewportSize.Y * 3.3 / max(6, p.Z) / (2 * math.tan(rad(kam.FieldOfView / 2))) * (0.86 + 0.14 * poziom) -- jak napis w świecie o wysokości ok. 3 studów
	cyfra.Size, cyfra.Position = UO(h, h), UO(p.X, p.Y + 0.02 * h * sin(t * 5))
	local e = t - cyfraOd
	cyfraSk.Scale = if e < 0.5 then 1 + 1.3 * math.exp(-7 * e) * cos(e * 16) else 1 + 0.035 * sin(t * 6)
	cyfra.Rotation = 5 * sin(t * 2.6) + (if e < 0.5 then 14 * math.exp(-6 * e) * sin(e * 30) else 0)
end

---------------------------------------------------------------- odświeżanie meczu
local dotyk, klawisze = false, true
local zal = {}
local bylaRada, bylProc = nil, nil
-- s: { t, dt, moc, poziom, pilka, gotowe = { bool }, czeka = numer skilla, który się jeszcze przygotowuje }
function I.odswiez(s)
	if not mecz.Visible then return end
	local t = s.t
	luk(s.moc)
	local pr = floor(s.moc * 100 + 0.001)
	if pr ~= bylProc then
		bylProc = pr
		procent.Text = pr .. "%"
	end
	local barwa = if s.poziom > 0 then Skille.BARWY[s.poziom] else BIEL
	procent.TextColor3 = barwa:Lerp(BIEL, 0.35)
	local bije = if s.poziom > 0 then 0.5 + 0.5 * sin(t * (4 + 1.5 * s.poziom)) else 0
	lunaP.ImageTransparency = 1 - 0.5 * bije * (s.poziom / 3)
	lunaP.Size = US(1.06 + 0.07 * bije, 1.06 + 0.07 * bije)
	wezelSk.Scale = 1 + 0.02 * bije * s.poziom
	podpis.Text = if s.poziom > 0 then "LEVEL " .. s.poziom else "POWER"
	-- wachlarz
	wach += ((if otwarte then 1 else 0) - wach) * (1 - math.exp(-14 * s.dt))
	if wach < 0.004 then wach = 0 end
	for i, g in gniazda do
		local kat = rad(188 - 50 * (i - 1))
		local r = PROMIEN * (wach + 0.10 * sin(math.pi * wach)) / ROZM
		g.r.Visible = wach > 0.03
		g.r.Position = US(0.5 + cos(kat) * r, 0.5 - sin(kat) * r)
		local wolno = s.poziom >= i
		g.sk.Scale = (0.3 + 0.7 * wach) * (if wolno and s.pilka then 1.03 + 0.04 * sin(t * 7 + i) else 0.92)
		g.ik.ImageColor3 = if wolno then BIEL else SZARY
		g.ob.ImageColor3 = if wolno then BIEL else RGB(170, 160, 196)
		g.kl.Visible = not wolno
		g.prog.Text = if not wolno then floor(Skille.PROGI[i] * 100 + 0.5) .. "%" elseif s.czeka == i then "..." else ""
		g.nr.Visible = klawisze and wach > 0.6
	end
	klaw.Visible = not dotyk
	local r = if s.czeka then "GET READY..."
		elseif not s.pilka then "WALK UP TO THE BALL"
		elseif s.poziom == 0 then "DRIBBLE TO CHARGE POWER"
		elseif otwarte then "PICK YOUR SHOT"
		elseif dotyk then "TAP THE RING TO SHOOT"
		else "PRESS " .. klawT.Text .. " TO SHOOT"
	if r ~= bylaRada then bylaRada, rada.Text = r, r end
end

---------------------------------------------------------------- poczekalnia
local pocz = ekrany.poczekalnia
local graj = guzik(pocz, "PillPink", { Name = "Graj", AnchorPoint = V2(1, 1), Position = U2(1, -26, 1, -20), Size = UO(270, 103) })
napis(graj, { Text = "PLAY", Position = US(0.5, 0.46), Size = US(0.7, 0.56), Obrys = 4 })
local skilleB = guzik(pocz, "PillViolet", { Name = "SkilleB", AnchorPoint = V2(1, 1), Position = U2(1, -36, 1, -134), Size = UO(214, 81) })
obraz(skilleB, "BtnSkills", { Position = US(0.08, 0.46), Size = US(0.40, 1.04) })
napis(skilleB, { Text = "SKILLS", Position = US(0.58, 0.45), Size = US(0.62, 0.50), Obrys = 3.5 })
I.graj = akcja(kPocz, "Graj", { K.Return, K.ButtonA }, graj)
local otworzPocz = akcja(kPocz, "Okno", { K.Tab, K.ButtonY }, skilleB)
local rzad = guzik(pocz, "", { Name = "Zalozone", AnchorPoint = V2(0, 1), Position = U2(0, 22, 1, -18), Size = UO(3 * 104, 104) })
local rzadG = {}
for i = 1, 3 do
	rzadG[i] = gniazdo(rzad, i, 90, false)
	rzadG[i].r.Position = UO(52 + 104 * (i - 1), 48)
end
local otworzRzad = akcja(kPocz, "OknoZRzedu", {}, rzad)

---------------------------------------------------------------- okno SKILLS
local okno = ekrany.okno
okno.AnchorPoint, okno.Position = V2(0.5, 0.5), US(0.5, 0.5)
local oknoSk = nowy("UIScale", {}, okno) -- na niskim ekranie telefonu całe okno maleje, żeby dół się nie uciął
local cien = nowy("TextButton", { Name = "Tlo", Text = "", AutoButtonColor = false, Selectable = false, AnchorPoint = V2(0.5, 0.5), Position = US(0.5, 0.5), Size = U2(2, 800, 2, 800), BackgroundColor3 = RGB(24, 10, 50), BackgroundTransparency = 0.45, BorderSizePixel = 0 }, okno)
local rama = obraz(okno, "Window", { Name = "Rama", Position = US(0.5, 0.51), Size = UO(860, 500), ZIndex = 2 })
napis(rama, { Text = "SKILLS", Position = US(0.5, 0.083), Size = US(0.28, 0.105), Obrys = 3.5, ZIndex = 4 })
local zamknij = guzik(rama, "BtnClose", { Name = "Zamknij", Position = US(0.965, 0.155), Size = UO(62, 62), ZIndex = 6 })
local wybrane, karty = 1, {}
local info = napis(rama, { Name = "Info", Position = US(0.5, 0.858), Size = US(0.8, 0.05), Text = "", Obrys = 2, ZIndex = 4 })
local okG = {}
local zmienZal -- z pętli gry
local function odswiezOkno()
	for i, g in okG do
		g.swiec.Visible = i == wybrane
	end
	for _, k in karty do
		local gdzie = table.find(zal, k.s)
		k.plak.Visible = gdzie ~= nil
		if gdzie then k.plakT.Text, k.plak.BackgroundColor3 = tostring(gdzie), Skille.BARWY[gdzie]:Lerp(BIEL, 0.15) end
		local wolno = k.s.poziom <= wybrane
		k.kl.Visible = not wolno
		k.ik.ImageColor3 = if wolno then BIEL else SZARY
	end
	info.Text = "SLOT " .. wybrane .. ": PICK A " .. (if wybrane == 1 then "1-STAR SKILL" elseif wybrane == 2 then "1 OR 2-STAR SKILL" else "SKILL OF ANY STRENGTH")
	info.TextColor3 = Skille.BARWY[wybrane]:Lerp(BIEL, 0.45)
end
for i = 1, 3 do
	local g = gniazdo(rama, i, 104, true)
	g.r.Position, g.r.ZIndex = US(0.5 + 0.25 * (i - 2), 0.305), 3
	g.swiec = nowy("Frame", { AnchorPoint = V2(0.5, 0.5), Position = US(0.5, 0.5), Size = US(1.16, 1.16), BackgroundTransparency = 1, Visible = false, ZIndex = 2 }, g.r)
	rogi(g.swiec, UDim.new(0.5, 0))
	nowy("UIStroke", { Color = Skille.BARWY[i], Thickness = 5 }, g.swiec)
	napis(g.r, { Text = floor(Skille.PROGI[i] * 100 + 0.5) .. "% POWER", Position = US(0.5, 1.15), Size = US(1.2, 0.18), Obrys = 2, ZIndex = 4, TextColor3 = Skille.BARWY[i]:Lerp(BIEL, 0.4) })
	g.r.Activated:Connect(function()
		wybrane = i
		podskok(g.r, 0.85)
		odswiezOkno()
	end)
	okG[i] = g
end
local function drgnij(x)
	local p = x.Position
	task.spawn(function()
		for q = 1, 10 do
			x.Position = p + UO(9 * sin(q * 1.9) * (1 - q / 10), 0)
			task.wait()
		end
		x.Position = p
	end)
end
local kartaBaza = {}
for q, s in Skille.ATAKI do
	local k = guzik(rama, "Card", { Name = s.id, Position = US(0.5 + 0.165 * (q - 3), 0.642), Size = UO(132, 181), ZIndex = 3 })
	kartaBaza[k] = k.Position
	local ik = obraz(k, s.ikona, { Position = US(0.5, 0.315), Size = US(0.74, 0.54), ZIndex = 4 })
	for j = 1, s.poziom do obraz(k, "Star", { Position = US(0.5 + 0.17 * (j - (s.poziom + 1) / 2), 0.685), Size = US(0.18, 0.13), ZIndex = 5 }) end
	local moc = napis(k, { Text = "", Position = US(0.5, 0.565), Size = US(0.7, 0.115), Obrys = 3, ZIndex = 6, TextColor3 = RGB(255, 226, 120) })
	napis(k, { Text = s.nazwa, Position = US(0.5, 0.855), Size = US(0.78, 0.165), Obrys = 2, ZIndex = 5, TextWrapped = true })
	local plak = nowy("Frame", { AnchorPoint = V2(0.5, 0.5), Position = US(0.88, 0.07), Size = UO(34, 34), BackgroundColor3 = BIEL, ZIndex = 6, Visible = false }, k)
	rogi(plak, UDim.new(0.5, 0))
	nowy("UIStroke", { Color = ATRAMENT, Thickness = 3 }, plak)
	local plakT = napis(plak, { Text = "1", Position = US(0.5, 0.5), Size = US(0.8, 0.8), Obrys = 2, ZIndex = 7 })
	local kl = obraz(k, "IconLock", { Position = US(0.5, 0.29), Size = US(0.34, 0.29), ZIndex = 5, Visible = false })
	karty[q] = { k = k, s = s, ik = ik, plak = plak, plakT = plakT, kl = kl, moc = moc }
	k.Activated:Connect(function()
		local stary = table.find(zal, s)
		local tam = zal[wybrane]
		if s.poziom > wybrane then
			drgnij(k)
			info.Text, info.TextColor3 = "TOO STRONG! " .. s.nazwa .. " NEEDS SLOT " .. s.poziom .. (if s.poziom == 2 then " OR 3" else ""), RGB(255, 130, 130)
			return
		elseif stary == wybrane then
			podskok(k, 0.9)
			return
		elseif stary and tam.poziom > stary then -- zamiana miejsc jest możliwa tylko, gdy drugi skill zmieści się w słabszym gnieździe
			drgnij(k)
			info.Text, info.TextColor3 = s.nazwa .. " IS ALREADY IN SLOT " .. stary, RGB(255, 130, 130)
			return
		end
		podskok(k, 0.85)
		zmienZal(wybrane, s)
		podskok(okG[wybrane].r, 0.6)
		odswiezOkno()
	end)
end
function I.zalozone(lista) -- { skill w gnieździe 1, 2, 3 }
	zal = lista
	for i, s in lista do
		for _, gr in { gniazda, rzadG, okG } do gr[i].ik.Image = OBR[s.ikona] end
	end
	odswiezOkno()
end
function I.moce(f) for _, k in karty do k.moc.Text = f(k.s.id) end end

---------------------------------------------------------------- przełączanie ekranów
local ekran, wOknie = "poczekalnia", false
local function ustawEkran()
	mecz.Visible = ekran == "mecz" and not wOknie
	pocz.Visible = ekran == "poczekalnia" and not wOknie
	ekrany.scena.Visible = ekran == "scena"
	okno.Visible = wOknie
	local galka = ekran ~= "scena" and not wOknie -- w skillu i w oknie gałka zasłaniałaby liczby
	if GuiService.TouchControlsEnabled ~= galka then GuiService.TouchControlsEnabled = galka end
	kMecz.Enabled, kPocz.Enabled, kScena.Enabled, kOkno.Enabled = mecz.Visible, pocz.Visible, ekran == "scena", wOknie
	if not mecz.Visible then otwarte, wach = false, 0 end
end
local zmianaOkna = 0
local function otworz(tak)
	if os.clock() - zmianaOkna < 0.2 then return end -- jedno naciśnięcie Tab nie może okna zamknąć i od razu otworzyć
	zmianaOkna = os.clock()
	wOknie = tak and (ekran == "mecz" or ekran == "poczekalnia")
	ustawEkran()
	if wOknie then
		odswiezOkno()
		podskok(rama, 0.8)
	end
	GuiService.SelectedObject = if wOknie and UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then okG[wybrane].r else nil
end
function I.ekran(n) -- "mecz" | "poczekalnia" | "scena" | "" (nic, gdy kotek wychodzi na boisko)
	ekran = n
	if n == "scena" or n == "" then wOknie = false end
	ustawEkran()
end
function I.wOknie() return wOknie end
otworzMecz:Connect(function() otworz(true) end)
otworzPocz:Connect(function() otworz(true) end)
otworzRzad:Connect(function() otworz(true) end)
akcja(kOkno, "Zamknij", { K.Tab, K.Q, K.ButtonB }, zamknij):Connect(function() otworz(false) end)

---------------------------------------------------------------- pomijanie skilla
local pomin = nowy("TextButton", { Name = "Pomin", AnchorPoint = V2(1, 0), Position = U2(1, -14, 0, 10), Size = UO(88, 38), Text = "", AutoButtonColor = false, BackgroundColor3 = RGB(40, 24, 70), BackgroundTransparency = 0.45 }, ekrany.scena)
rogi(pomin, UDim.new(0.5, 0))
nowy("UIStroke", { Color = BIEL, Thickness = 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, pomin)
napis(pomin, { Text = "SKIP", Position = US(0.5, 0.5), Size = US(0.8, 0.5), Obrys = 2 })
I.pomin = akcja(kScena, "Pomin", { K.Q, K.ButtonB }, pomin)

---------------------------------------------------------------- przejście: skośne pasy zakrywają ekran, a potem odjeżdżają
local pasy = {}
for i = 1, 4 do
	pasy[i] = nowy("Frame", { AnchorPoint = V2(0.5, 0.5), Size = US(0.62, 2.2), Rotation = 16, BorderSizePixel = 0, Visible = false }, przejscie)
	nowy("Frame", { AnchorPoint = V2(0.5, 0), Position = US(1, 0), Size = U2(0, 10, 1, 0), BorderSizePixel = 0, BackgroundColor3 = BIEL }, pasy[i])
end
local wczyt = napis(przejscie, { Text = "CRYCKET 11", Position = US(0.5, 0.5), Size = US(0.6, 0.16), Obrys = 5, ZIndex = 5 }) -- tylko przy pierwszym wczytywaniu
function I.pas(x, s) -- x: 0 pusto, 1 ekran zakryty, 2 pusto
	if x > 1 and wczyt then
		wczyt:Destroy()
		wczyt = nil
	end
	for i, p in pasy do
		p.Visible = x > 0 and x < 2
		p.BackgroundColor3 = ({ s.ciemny, s.b, s.a, s.ciemny })[i]
		local cel = (i - 0.5) / 4 * 1.5 - 0.25
		local o = 0.10 * i
		local w = math.clamp((x - 0.35 * (1 - i / 4)) / 0.65, 0, 1)
		local z = math.clamp((x - 1 - 0.35 * (1 - i / 4)) / 0.65, 0, 1)
		p.Position = US(if x <= 1 then cel - (1 - w) ^ 2 * (2.0 + o) else cel + z ^ 2 * (2.0 + o), 0.5)
	end
end

---------------------------------------------------------------- dopasowanie do ekranu i sterowania
local skala = nowy("UIScale", {}, nil)
local function dopasuj()
	local v = workspace.CurrentCamera.ViewportSize
	skala.Scale = math.clamp(min(v.Y / 580, v.X / 960), 0.62, 1.5)
	oknoSk.Scale = min(1, gui.AbsoluteSize.Y / skala.Scale / 524)
end
local function sterowanie()
	local p = UserInputService.PreferredInput
	dotyk, klawisze = p == Enum.PreferredInput.Touch, p == Enum.PreferredInput.KeyboardAndMouse
	klawT.Text = if p == Enum.PreferredInput.Gamepad then "X" else "E"
	tablica.AnchorPoint = V2(if dotyk then 0 else 0.5, 0) -- na niskim ekranie środek zasłaniałby bramkę
	tablica.Position = if dotyk then UO(152, 9) else U2(0.5, 0, 0, 2)
	rzad.AnchorPoint = V2(0, if dotyk then 0 else 1) -- na dotyku lewy dolny róg należy do gałki
	rzad.Position = if dotyk then UO(22, 8) else U2(0, 22, 1, -18)
end
function I.start(f) -- f: { strzel(i), zmien(gniazdo, skill) }
	strzal, zmienZal = f.strzel, f.zmien
	skala.Parent = gui
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(dopasuj)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(dopasuj)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(sterowanie)
	dopasuj()
	sterowanie()
	local pg = Players.LocalPlayer:WaitForChild("PlayerGui")
	for _, x in { kMecz, kPocz, kScena, kOkno, gui, swiat, przejscie } do x.Parent = pg end
	ustawEkran()
end
return I
