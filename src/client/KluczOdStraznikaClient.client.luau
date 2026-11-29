--!nocheck
-- Scenka „król daje klucz do Bramy Leśnej” — wersja poglądowa (Paweł 29.11).
-- Pierwsze polecenie: „przed bramą będzie stał NPC z wykrzyknikiem… kamera kinowa… wyciągnie klucz, rzuci go do gracza,
-- postać go złapie, podejdzie, wsadzi do kłódki, przekręci i brama się otworzy”.
-- Poprawka po próbie: nie kopia maga ze sklepu (po sklonowaniu jego figury znikał budynek sklepu), tylko własny król
-- z koroną w stylu naszych NPC z klocków; król stoi przy bramie CAŁY czas, przodem do nadchodzącego gracza; wszystko
-- dzieje się w jednej scence — gracz niczego nie przytrzymuje: wystarczy podejść do króla.
-- Kolejna poprawka (29.11): po scence król znika; scenka gra przy każdym uruchomieniu gry (na razie) — bramę zamyka
-- i klucz daje na starcie src/server/KluczOdStraznika.server.luau haczykami testowymi pakietu bramy.
--
-- Jak się łączy z bramą Karola (pakiet swiat/brama_klodka, jego pliki BEZ zmian):
--   • klucz przyznaje serwer bramy (atrybut gracza BramaKlucz); scenka pokazuje, skąd gracz go ma;
--   • podpowiedź „Unlock” przy kłódce i wyskok „You found a key!” są u gracza schowane (lokalnie, na czas gry);
--   • gdy postać włoży klucz do kłódki, otwarcie startuje haczykiem „wcisnij” klienta bramy
--     (Workspace/BramaKlodka/Sygnaly/SterowanieKlienta) i dalej gra scenka Karola: OPEN!, łańcuchy, wrota.
-- Wszystko jest lokalne u gracza; nic nie jest zapisywane. Wyłączenie: atrybut gracza KluczOdStraznika = false.
-- Znane uproszczenia: kot nie ma osobnego klipu „łapię” i „wkładam klucz” (klucz sam trafia do łapy i do kłódki);
-- w scence Karola klucz wlatuje w kłódkę drugi raz — do scalenia po jego stronie.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TS = game:GetService("TweenService")

local gracz = Players.LocalPlayer
local brama = workspace:WaitForChild("BramaKlodka", 30)
local sygnaly = brama and brama:WaitForChild("Sygnaly", 10)
local sterowanie = sygnaly and sygnaly:WaitForChild("SterowanieKlienta", 10)
if not sterowanie then
	return -- brak pakietu bramy (np. poza Studio): scenka nie ma do czego się podpiąć
end

local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local TUSZ = Color3.fromRGB(46, 32, 34)
local DYMEK = "rbxassetid://105383434661458" -- DymekKomiks (grafika Pawła)
local UP = Vector3.yAxis
local MIEJSCE = Vector3.new(1050, 0, -707) -- tuż przy lewym filarze Bramy Leśnej (brama: 1059; −700), od strony placu
local PATRZY_NA = Vector3.new(1036, 0, -700) -- skąd nadchodzi gracz
local ZASIEG = 11 -- podejście na tyle studów zaczyna scenkę

local stan = { krol = nil, trwa = false, gotowe = false, zniknal = false }

local function wlaczone(): boolean
	return gracz:GetAttribute("KluczOdStraznika") ~= false
end
local function grunt(p: Vector3): Vector3
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	par.FilterDescendantsInstances = { gracz.Character, stan.krol and stan.krol.model }
	local r = workspace:Raycast(p + UP * 30, -UP * 100, par)
	return if r then r.Position else Vector3.new(p.X, 0.6, p.Z)
end
local function C(r, g, b)
	return Color3.fromRGB(r, g, b)
end

------------------------------------------------------------------ król (figura z klocków, przód = −Z)
local function zbudujKrola()
	local m = Instance.new("Model")
	m.Name = "KrolBramy"
	local czesci = {} -- { p, rel, staw } — staw = "reka" dla części prawej ręki (obrót w barku)
	local BARK = CFrame.new(1.75, 4.6, 0) -- bark prawej ręki króla (przód figury = −Z, więc prawa strona = +X)
	local function cz(nazwa, sx, sy, sz, x, y, z, kol, staw, kula, mat)
		local p = Instance.new("Part")
		p.Name, p.Size, p.Color = nazwa, Vector3.new(sx, sy, sz), kol
		p.Material, p.Anchored, p.CanCollide = mat or Enum.Material.SmoothPlastic, true, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		if kula then
			local sm = Instance.new("SpecialMesh")
			sm.MeshType = Enum.MeshType.Sphere
			sm.Parent = p
		end
		p.Parent = m
		local rel = CFrame.new(x, y, z)
		table.insert(czesci, { p = p, rel = if staw then BARK:ToObjectSpace(rel) else rel, staw = staw })
		return p
	end
	local SZATA, SZATA_C, ZLOTO, SKORA, FUTRO, BIEL = C(196, 52, 60), C(140, 34, 48), C(255, 204, 64), C(250, 214, 170), C(250, 246, 236), C(244, 244, 248)
	-- nogi i buty
	for _, s in ipairs({ -1, 1 }) do
		cz("Noga", 1, 1.8, 1.1, s * 0.65, 0.9 + 0.5, 0, C(70, 50, 90))
		cz("But", 1.15, 0.6, 1.5, s * 0.65, 0.3, -0.15, C(96, 62, 44))
	end
	-- szata z pasem i gronostajem
	cz("Szata", 2.8, 2.8, 1.7, 0, 3.6, 0, SZATA)
	cz("Szata dół", 3.1, 1.2, 1.9, 0, 2.3, 0, SZATA_C)
	cz("Gronostaj dół", 3.25, 0.4, 2.05, 0, 1.75, 0, FUTRO)
	cz("Pas", 2.9, 0.45, 1.8, 0, 3.0, 0, ZLOTO)
	cz("Klamra", 0.7, 0.7, 0.2, 0, 3.0, -0.95, C(255, 236, 150))
	cz("Kołnierz", 3.3, 0.7, 2.2, 0, 4.95, 0, FUTRO)
	for i = -1, 1 do
		cz("Plamka gronostaja", 0.22, 0.3, 0.1, i * 0.9, 4.95, -1.12, TUSZ)
	end
	-- peleryna z tyłu
	cz("Peleryna", 3, 3.6, 0.35, 0, 3.2, 1.05, C(120, 60, 170))
	cz("Peleryna brzeg", 3.2, 0.45, 0.45, 0, 1.45, 1.05, FUTRO)
	-- lewa ręka (spokojna, z berłem)
	cz("Rękaw L", 0.9, 2.2, 1, -1.85, 3.7, 0, SZATA)
	cz("Dłoń L", 0.8, 0.6, 0.8, -1.85, 2.45, 0, SKORA)
	cz("Berło", 0.3, 4.6, 0.3, -1.85, 3.3, -0.55, ZLOTO)
	cz("Berło gałka", 0.9, 0.9, 0.9, -1.85, 5.8, -0.55, C(110, 220, 255), nil, true, Enum.Material.Neon)
	-- prawa ręka (rzuca kluczem): części w układzie barku
	cz("Rękaw P", 0.9, 2.2, 1, 1.85, 3.7, 0, SZATA, "reka")
	cz("Mankiet P", 1, 0.35, 1.1, 1.85, 2.75, 0, FUTRO, "reka")
	cz("Dłoń P", 0.8, 0.6, 0.8, 1.85, 2.45, 0, SKORA, "reka")
	-- głowa, broda, twarz
	cz("Głowa", 2.3, 2.1, 2.1, 0, 6.2, 0, SKORA)
	cz("Broda", 2.1, 1.3, 0.6, 0, 5.45, -0.95, BIEL)
	cz("Wąs", 1.5, 0.35, 0.3, 0, 5.95, -1.12, BIEL)
	cz("Nos", 0.4, 0.45, 0.4, 0, 6.25, -1.15, C(240, 190, 150))
	for _, s in ipairs({ -1, 1 }) do
		cz("Oko", 0.36, 0.5, 0.15, s * 0.52, 6.55, -1.07, TUSZ)
		cz("Brew", 0.7, 0.2, 0.2, s * 0.55, 6.95, -1.08, BIEL)
		cz("Włosy bok", 0.35, 1.3, 1.8, s * 1.22, 6.0, 0.15, BIEL)
	end
	-- korona
	cz("Korona", 2.5, 0.6, 2.3, 0, 7.5, 0, ZLOTO)
	for i = -2, 2 do
		cz("Ząb korony", 0.4, 0.75, 0.4, i * 0.52, 8.1 + (if i % 2 == 0 then 0.15 else 0), -0.95, ZLOTO)
		cz("Ząb korony tył", 0.4, 0.6, 0.4, i * 0.52, 8.05, 0.95, ZLOTO)
	end
	cz("Rubin", 0.42, 0.42, 0.2, 0, 7.5, -1.2, C(230, 50, 70), nil, false, Enum.Material.Neon)
	cz("Szafir", 0.3, 0.3, 0.2, -0.8, 7.5, -1.2, C(80, 160, 255), nil, false, Enum.Material.Neon)
	cz("Szafir", 0.3, 0.3, 0.2, 0.8, 7.5, -1.2, C(80, 160, 255), nil, false, Enum.Material.Neon)
	local h = Instance.new("Highlight")
	h.Name = "KonturGracza" -- nazwa spoza listy konturów makiet
	h.FillTransparency, h.OutlineTransparency, h.OutlineColor = 1, 0.2, TUSZ
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Parent = m

	local kotwica = Instance.new("Part")
	kotwica.Name, kotwica.Size, kotwica.Transparency = "Kotwica", Vector3.new(0.5, 0.5, 0.5), 1
	kotwica.Anchored, kotwica.CanCollide, kotwica.CanQuery = true, false, false
	kotwica.Parent = m

	local krol = { model = m, czesci = czesci, bark = BARK, kotwica = kotwica, korzen = CFrame.new(), reka = 0, pochyl = 0 }
	-- ustawia całą figurę: korzeń (stopy, przód −Z), kąt prawej ręki w barku (rad; + = do przodu i w górę), pochylenie
	function krol.ustaw(korzen: CFrame?, reka: number?, pochyl: number?)
		krol.korzen = korzen or krol.korzen
		krol.reka = reka or krol.reka
		krol.pochyl = pochyl or krol.pochyl
		local baza = krol.korzen * CFrame.Angles(krol.pochyl, 0, 0)
		local bark = baza * BARK * CFrame.Angles(krol.reka, 0, 0)
		for _, c in ipairs(czesci) do
			c.p.CFrame = (if c.staw then bark else baza) * c.rel
		end
		kotwica.CFrame = krol.korzen * CFrame.new(0, 5.4, 0)
	end
	function krol.dlon(): Vector3
		return (krol.korzen * CFrame.Angles(krol.pochyl, 0, 0) * BARK * CFrame.Angles(krol.reka, 0, 0) * BARK:ToObjectSpace(CFrame.new(1.85, 2.2, -0.2))).Position
	end
	return krol
end

local function postawKrola()
	if stan.krol and stan.krol.model.Parent then
		return
	end
	local krol = zbudujKrola()
	stan.krol = krol
	local stopy = grunt(MIEJSCE)
	krol.spoczynek = CFrame.lookAt(stopy, Vector3.new(PATRZY_NA.X, stopy.Y, PATRZY_NA.Z))
	krol.ustaw(krol.spoczynek, 0, 0)
	krol.model.Parent = workspace
	-- wykrzyknik widoczny z daleka: prowadzi gracza do króla
	local bb = Instance.new("BillboardGui")
	bb.Name = "Wykrzyknik"
	bb.Size, bb.StudsOffsetWorldSpace = UDim2.fromScale(2.6, 3.4), Vector3.new(0, 5.6, 0)
	bb.AlwaysOnTop, bb.LightInfluence, bb.MaxDistance = true, 0, 260
	bb.Adornee, bb.Enabled = krol.kotwica, false
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency, l.Size, l.TextScaled = 1, UDim2.fromScale(1, 1), true
	l.FontFace, l.Text, l.TextColor3 = FONT, "!", C(255, 214, 60)
	local s = Instance.new("UIStroke")
	s.Thickness, s.Color = 4, TUSZ
	s.Parent = l
	local sk = Instance.new("UIScale")
	sk.Parent = l
	l.Parent = bb
	bb.Parent = krol.model
	krol.wykrzyknik = bb
	TS:Create(sk, TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.25 }):Play()
	-- imię nad głową (jak u innych NPC: sam napis z obrysem)
	local nb = Instance.new("BillboardGui")
	nb.Name = "Imie"
	nb.Size, nb.StudsOffsetWorldSpace, nb.LightInfluence, nb.MaxDistance = UDim2.fromScale(7, 1.3), Vector3.new(0, 3.6, 0), 0, 60
	nb.Adornee = krol.kotwica
	local n = Instance.new("TextLabel")
	n.BackgroundTransparency, n.Size, n.TextScaled = 1, UDim2.fromScale(1, 1), true
	n.FontFace, n.Text, n.TextColor3 = FONT, "King · Forest Gate", Color3.new(1, 1, 1)
	local ns = Instance.new("UIStroke")
	ns.Thickness, ns.Color = 2, TUSZ
	ns.Parent = n
	n.Parent = nb
	nb.Parent = krol.model
end

------------------------------------------------------------------ rekwizyty scenki
local function zrobKlucz(): Model
	local m = Instance.new("Model")
	m.Name = "KluczLesny"
	local function cz(n, s, cf, kol, walec)
		local p = Instance.new("Part")
		p.Name, p.Size, p.CFrame, p.Color = n, s, cf, kol
		p.Material, p.Anchored, p.CanCollide, p.CastShadow = Enum.Material.SmoothPlastic, true, false, false
		if walec then
			p.Shape = Enum.PartType.Cylinder
		end
		p.Parent = m
		return p
	end
	local zloto, drewno = C(255, 204, 64), C(150, 98, 60)
	local ucho = cz("Ucho", Vector3.new(0.4, 1.7, 1.7), CFrame.new(0, 0, 0), zloto, true)
	cz("Oczko", Vector3.new(0.45, 0.8, 0.8), CFrame.new(0, 0, 0), TUSZ, true)
	cz("Trzon", Vector3.new(0.4, 0.4, 2.6), CFrame.new(0, 0, -2.1), drewno)
	cz("Ząb", Vector3.new(0.4, 0.9, 0.45), CFrame.new(0, -0.6, -3.1), zloto)
	cz("Ząb", Vector3.new(0.4, 0.6, 0.4), CFrame.new(0, -0.45, -2.45), zloto)
	cz("Listek", Vector3.new(0.3, 0.5, 0.9), CFrame.new(0, 1.05, 0.2) * CFrame.Angles(math.rad(30), 0, 0), C(110, 190, 90))
	local h = Instance.new("Highlight")
	h.Name = "KonturGracza"
	h.FillTransparency, h.OutlineTransparency, h.OutlineColor = 1, 0, TUSZ
	h.Parent = m
	local sw = Instance.new("PointLight")
	sw.Color, sw.Range, sw.Brightness = C(255, 220, 120), 9, 1.5
	sw.Parent = ucho
	m.PrimaryPart = ucho
	m.Parent = workspace
	return m
end

local function dymek(adornee: BasePart, tekst: string, kolor: Color3, wysokosc: number, czas: number)
	local bb = Instance.new("BillboardGui")
	bb.Size, bb.StudsOffsetWorldSpace = UDim2.fromScale(7.5, 5.6), Vector3.new(0, wysokosc, 0)
	bb.AlwaysOnTop, bb.LightInfluence, bb.Adornee = true, 0, adornee
	local i = Instance.new("ImageLabel")
	i.BackgroundTransparency, i.Size, i.Image = 1, UDim2.fromScale(1, 1), DYMEK
	i.Parent = bb
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency, l.TextScaled = 1, true
	l.AnchorPoint, l.Position, l.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.46), UDim2.fromScale(0.6, 0.34)
	l.FontFace, l.Text, l.TextColor3, l.Rotation = FONT, tekst, kolor, -6
	local s = Instance.new("UIStroke")
	s.Thickness, s.Color = 3, TUSZ
	s.Parent = l
	l.Parent = i
	local sk = Instance.new("UIScale")
	sk.Scale = 0.3
	sk.Parent = i
	bb.Parent = gracz.PlayerGui
	TS:Create(sk, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	task.delay(czas, function()
		bb:Destroy()
	end)
end

local function czekaj(czas: number, krok: (number) -> ())
	local t0 = os.clock()
	while true do
		local u = math.min(1, (os.clock() - t0) / czas)
		krok(u)
		if u >= 1 then
			break
		end
		RunService.RenderStepped:Wait()
	end
end

------------------------------------------------------------------ scenka (jedna, bez przytrzymywania klawisza)
local function graj()
	if stan.trwa or stan.gotowe then
		return
	end
	local char = gracz.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local krol = stan.krol
	if not hrp or not hum or not krol then
		return
	end
	stan.trwa = true
	krol.wykrzyknik.Enabled = false
	local sterowanieGracza
	pcall(function()
		sterowanieGracza = require(gracz.PlayerScripts:WaitForChild("PlayerModule", 3)):GetControls()
		sterowanieGracza:Disable()
	end)
	hum:MoveTo(hrp.Position) -- zatrzymanie
	local kam = workspace.CurrentCamera
	local typ, fov = kam.CameraType, kam.FieldOfView
	kam.CameraType = Enum.CameraType.Scriptable
	local function ujecie(cf: CFrame, czas: number)
		TS:Create(kam, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CFrame = cf, FieldOfView = 55 }):Play()
	end

	local P = hrp.Position
	local stopyK = krol.spoczynek.Position
	local N = stopyK + UP * 4.6
	local kier = Vector3.new(N.X - P.X, 0, N.Z - P.Z)
	kier = if kier.Magnitude > 0.5 then kier.Unit else Vector3.new(1, 0, 0)
	local prawo = kier:Cross(UP)
	hrp.CFrame = CFrame.lookAt(P, P + kier) -- gracz patrzy na króla
	local doGracza = CFrame.lookAt(stopyK, Vector3.new(P.X, stopyK.Y, P.Z)) -- król obraca się przodem do gracza
	local srodek = (P + N) / 2

	-- 1. zza ramienia gracza na króla; król odwraca się do gracza
	ujecie(CFrame.lookAt(P - kier * 7 + prawo * 4 + UP * 4.5, N + UP * 0.5), 0.8)
	local start = krol.korzen
	czekaj(0.6, function(u)
		krol.ustaw(start:Lerp(doGracza, u), 0, 0)
	end)
	-- 2. król sięga za siebie po klucz
	dymek(krol.kotwica, "TAKE THIS KEY!", C(240, 138, 29), 6.4, 2.2)
	czekaj(0.55, function(u)
		krol.ustaw(nil, math.rad(-70) * u, math.rad(-6) * u) -- ręka w tył, lekki odchył
	end)
	local klucz = zrobKlucz()
	local function kluczWDloni()
		local d = krol.dlon()
		klucz:PivotTo(CFrame.lookAt(d, d + UP))
	end
	kluczWDloni()
	task.wait(0.25)
	-- 3. zamach i rzut: ujęcie z boku, ręka idzie łukiem do przodu, klucz wylatuje w górnym punkcie
	local dl = (N - P).Magnitude
	ujecie(CFrame.lookAt(srodek + prawo * (dl * 0.7 + 7) + UP * 3.5, srodek + UP * 2.5), 0.4)
	czekaj(0.35, function(u)
		local e = u * u
		krol.ustaw(nil, math.rad(-70 + 190 * e), math.rad(-6 + 16 * e))
		kluczWDloni()
	end)
	local wyrzut = krol.dlon()
	local lapa = P + prawo * 0.9 + UP * 1.7 + kier * 0.8
	czekaj(0.85, function(u)
		krol.ustaw(nil, math.rad(120 - 120 * math.min(1, u * 1.6)), math.rad(10 * (1 - math.min(1, u * 1.6))))
		local poz = wyrzut:Lerp(lapa, u) + UP * (3.6 * math.sin(math.pi * u))
		klucz:PivotTo(CFrame.new(poz) * CFrame.Angles(u * 14, u * 5, 0))
	end)
	krol.ustaw(nil, 0, 0)
	-- 4. złapany
	dymek(hrp, "GOT IT!", C(47, 155, 232), 4.6, 1.2)
	ujecie(CFrame.lookAt(P - kier * 1 + prawo * 6 + UP * 3, P + UP * 1.6), 0.35)
	czekaj(0.55, function(u)
		local poz = lapa + UP * (0.8 * math.sin(math.pi * u))
		klucz:PivotTo(CFrame.lookAt(poz, poz + UP) * CFrame.Angles(0, 0, u * math.pi * 2))
	end)
	-- 5. postać niesie klucz do kłódki (kamera za plecami)
	local okPP, ppBramy = pcall(function()
		return sterowanie:Invoke("prompt")
	end)
	local kotwicaKlodki = okPP and ppBramy and ppBramy.Parent
	local klodka = if kotwicaKlodki and kotwicaKlodki:IsA("BasePart") then kotwicaKlodki.Position else Vector3.new(1056.5, P.Y + 3, -700)
	local cel = klodka - Vector3.new(4.2, 0, 0)
	local niesie = RunService.RenderStepped:Connect(function()
		local h = hrp.CFrame
		local poz = h.Position + h.RightVector * 0.9 + UP * 1.5 + h.LookVector * 0.9
		klucz:PivotTo(CFrame.lookAt(poz, poz + h.LookVector))
		kam.CFrame = kam.CFrame:Lerp(CFrame.lookAt(h.Position - h.LookVector * 8 + h.RightVector * 3.5 + UP * 5, klodka), 0.1)
	end)
	local predkosc = hum.WalkSpeed
	hum.WalkSpeed = math.max(predkosc, 20)
	hum:MoveTo(Vector3.new(cel.X, hrp.Position.Y, cel.Z))
	local doszedl = false
	local pol = hum.MoveToFinished:Connect(function()
		doszedl = true
	end)
	local t0 = os.clock()
	while not doszedl and os.clock() - t0 < 5 do
		task.wait(0.05)
	end
	pol:Disconnect()
	niesie:Disconnect()
	hum.WalkSpeed = predkosc
	hrp.CFrame = CFrame.lookAt(hrp.Position, Vector3.new(klodka.X, hrp.Position.Y, klodka.Z))
	-- 6. klucz do kłódki i przekręcenie; w tym samym czasie idzie prośba o otwarcie (haczyk bramy trwa ok. 1,6 s)
	task.spawn(function()
		pcall(function()
			sterowanie:Invoke("wcisnij")
		end)
	end)
	local zLapy = klucz:GetPivot().Position
	ujecie(CFrame.lookAt(klodka + Vector3.new(-7.5, 1.5, 4.5), klodka), 0.5)
	czekaj(0.7, function(u)
		local e = 1 - (1 - u) ^ 2
		local poz = zLapy:Lerp(klodka + Vector3.new(-1.2, 0, 0), e)
		klucz:PivotTo(CFrame.lookAt(poz, poz + Vector3.new(1, 0, 0)))
	end)
	czekaj(0.7, function(u) -- przekręcenie
		local poz = klodka + Vector3.new(-1.2 + 0.5 * math.min(1, u * 2), 0, 0)
		klucz:PivotTo(CFrame.lookAt(poz, poz + Vector3.new(1, 0, 0)) * CFrame.Angles(0, 0, math.rad(90) * u))
	end)
	-- 7. oddanie sterów scence Karola: gdy jego scenka ruszy (albo po 2 s), nasz klucz znika, kamera i ruch wracają
	local t1 = os.clock()
	while os.clock() - t1 < 2 do
		local ok, st = pcall(function()
			return sterowanie:Invoke("stan")
		end)
		if ok and type(st) == "table" and st.scena then
			break
		end
		task.wait(0.05)
	end
	klucz:Destroy()
	local ok2, st2 = pcall(function()
		return sterowanie:Invoke("stan")
	end)
	if not (ok2 and type(st2) == "table" and st2.scena) then
		kam.CameraType, kam.FieldOfView = typ, fov -- scenka bramy nie ruszyła: kamera wraca do gracza
	end
	if sterowanieGracza then
		sterowanieGracza:Enable()
	end
	stan.gotowe = true
	-- Paweł 29.11: po animacji król znika. Czekamy do końca scenki otwarcia bramy (Karola), potem król żegna się
	-- dymkiem, kręci się, maleje i znika w iskrach.
	local t2 = os.clock()
	while os.clock() - t2 < 16 do
		local ok3, st3 = pcall(function()
			return sterowanie:Invoke("stan")
		end)
		if not (ok3 and type(st3) == "table" and st3.scena) and os.clock() - t2 > 1 then
			break
		end
		task.wait(0.2)
	end
	-- scenka bramy oddaje kamerę w trybie, w jakim ją zastała (skryptowym, bo startuje w trakcie naszej scenki) —
	-- próba 29.11: kamera zostawała zamrożona. Po jej końcu wracamy do kamery gracza.
	if kam.CameraType == Enum.CameraType.Scriptable then
		kam.CameraType, kam.FieldOfView = Enum.CameraType.Custom, fov
	end
	dymek(krol.kotwica, "GOOD LUCK!", C(96, 196, 84), 6.4, 1.3)
	czekaj(0.5, function(u)
		krol.ustaw(nil, math.rad(150) * math.sin(math.pi * u), 0) -- pożegnalne machnięcie
	end)
	task.wait(0.6)
	local iskry = Instance.new("ParticleEmitter")
	iskry.Rate, iskry.Lifetime, iskry.Speed = 0, NumberRange.new(0.5, 1), NumberRange.new(6, 12)
	iskry.SpreadAngle = Vector2.new(180, 180)
	iskry.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(1, 0) })
	iskry.Color, iskry.LightEmission = ColorSequence.new(C(255, 220, 110)), 1
	iskry.Parent = krol.kotwica
	krol.model.WorldPivot = krol.korzen
	local baza = krol.korzen
	czekaj(0.55, function(u)
		local e = u * u
		krol.model:ScaleTo(math.max(0.04, 1 - e))
		krol.model:PivotTo(baza * CFrame.Angles(0, e * math.pi * 4, 0) + UP * (e * 1.5))
	end)
	iskry:Emit(30)
	for _, d in ipairs(krol.model:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Transparency = 1
		elseif d:IsA("BillboardGui") or d:IsA("Highlight") then
			d.Enabled = false
		end
	end
	task.wait(1.1)
	krol.model:Destroy()
	stan.krol = nil
	stan.zniknal = true
	stan.trwa = false
end

------------------------------------------------------------------ pilnowanie stanu
gracz.PlayerGui.ChildAdded:Connect(function(g)
	-- wyskok „You found a key!” Karola chowamy: klucz daje król
	if g.Name == "BramaKluczWyskok" and wlaczone() and not stan.gotowe then
		task.defer(function()
			if g:IsA("ScreenGui") then
				g.Enabled = false
			end
		end)
	end
end)

task.spawn(function()
	while true do
		if wlaczone() then
			local maKlucz = gracz:GetAttribute("BramaKlucz") == true
			local otwarta = gracz:GetAttribute("BramaOtwarta") == true
			if otwarta then
				stan.gotowe = true
			elseif gracz:GetAttribute("BramaGotowa") == true and not stan.trwa then
				stan.gotowe = false -- brama zamknięta (także po „reset”): scenka znów czeka
				stan.zniknal = false
			end
			-- król stoi przy bramie cały czas, dopóki brama jest zamknięta; po scence znika
			if not otwarta and not stan.zniknal and gracz:GetAttribute("BramaGotowa") == true then
				postawKrola()
			elseif otwarta and stan.krol and not stan.trwa then
				stan.krol.model:Destroy()
				stan.krol = nil
			end
			local krol = stan.krol
			local czeka = maKlucz and not otwarta and not stan.gotowe
			if krol and not stan.trwa then
				krol.wykrzyknik.Enabled = czeka
			end
			if czeka and not stan.trwa then
				-- kłódki nie otwiera się osobno: podpowiedź „Unlock” jest u gracza schowana
				local ok, pp = pcall(function()
					return sterowanie:Invoke("prompt")
				end)
				if ok and pp and pp.Enabled then
					pp.Enabled = false
				end
				local hrp = gracz.Character and gracz.Character:FindFirstChild("HumanoidRootPart")
				if hrp and krol and (hrp.Position - krol.spoczynek.Position).Magnitude < ZASIEG then
					task.spawn(graj)
				end
			end
		elseif stan.krol and not stan.trwa then
			stan.krol.model:Destroy()
			stan.krol = nil
		end
		task.wait(0.4)
	end
end)
