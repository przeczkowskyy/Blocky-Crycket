--!nonstrict
--[[
	DobiciaUniqueClient — PILOT, PROPOZYCJA D-234 (Paweł 5.12.2026). Na razie jedna sztuka: Miecz Gromu (unique_smok).

	Wersja 3 — scenka PO pokonaniu (Paweł 5.12: „żeby to spadanie było jako animacja po pokonaniu go… spada do 0,
	slime dalej normalnie stoi, kamera wchodzi w taką kinową opcję, bardziej skupia się na tym slime i wtedy uderza
	w niego piorun… jak w kreskówkach, że pojawił się jego szkielet… prześwietla go… coś śmiesznego ma w środku”):
	  1. cios kończący trafia, życie wroga spada do zera — walka staje (wróg jeszcze stoi);
	  2. kino: czarne pasy u góry i dołu, kamera zjeżdża nisko i najeżdża na pokonanego;
	  3. nad nim wyskakuje chmura burzowa, scena ciemnieje;
	  4. z chmury SPADA gruby niebieski zygzak (granatowy kontur, kremowy rdzeń), gwiazda trafienia, „KA-BOOM!”;
	  5. prześwietlenie: dwa razy wróg robi się czarną sylwetką, a w środku świeci rybia ość (zjadł rybkę);
	  6. chmura znika, pasy się chowają, kamera wraca, walka rusza dalej — wróg pada zwykłą animacją odtwarzacza.
	Przy tempie ×2 / ×4 scenka jest odpowiednio krótsza (ok. 2,3 s / 1,5 s / 1 s).

	Jak to działa bez zmian w plikach Karola (swiat/test_walki2): pilot pyta haczyk Sygnaly/Sterowanie:Invoke("stan")
	o tau, tPokonany, zwyciezca, tempo; na czas scenki woła "wstrzymaj" (haczyk prób własnych efektów) i nadpisuje
	kamerę krokiem renderu tuż po kroku odtwarzacza, mieszając jego kadr ze swoim (płynne wejście i wyjście).
	Od 10.12.2026 pilot pyta stałe wejście odtwarzacza Sygnaly/Dobicie (tylko "stan" i "wstrzymaj"), które zostaje
	w wydaniu — haczyk prób Sterowanie (@proby, wycinany przez tools/publikacja_bc.py) jest już tylko zapasem w Studio.
	Wszystko lokalnie u gracza, bez sieci i bez wgranych zasobów. Aktorów walki nie zmienia: sylwetka to własna
	kopia modelu wroga pomalowana na czarno. Przyciemnienie to ColorCorrectionEffect pod kamerą gracza — Lighting
	zostaje nietknięty. Niska jakość grafiki (1–3): bez chmury, iskier i kresek.

	Podgląd bez walki (Studio): Workspace.DobiciaUnique.Pokaz:Fire("unique_smok", <Vector3 punktu na ziemi>) — sama
	chmura, piorun i prześwietlenie pudełka, bez kamery i pasów.
	Liczniki do prób (atrybuty Workspace.DobiciaUnique): Odegrane, OstatniaBron, OstatnieTau, SzczytBryl, Trwa.
]]

local CollectionService = game:GetService("CollectionService")
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local lp = Players.LocalPlayer
local los = Random.new()

local folder = Instance.new("Folder")
folder.Name = "DobiciaUnique"
folder:SetAttribute("Odegrane", 0)
folder:SetAttribute("SzczytBryl", 0)
folder:SetAttribute("Trwa", false)
folder.Parent = workspace
local pokaz = Instance.new("BindableEvent")
pokaz.Name = "Pokaz"
pokaz.Parent = folder

local BIALY = Color3.fromRGB(236, 248, 255)
local KREM = Color3.fromRGB(255, 252, 214)
local ZOLTY = Color3.fromRGB(255, 226, 60)
local GRANAT = Color3.fromRGB(18, 28, 74) -- kontur jak w grafikach gry
local CZARNY = Color3.fromRGB(6, 8, 20)
local CHMURA_C = Color3.fromRGB(46, 54, 88)
local CHMURA_J = Color3.fromRGB(84, 96, 138)
local T_CIOSU = 0.38 -- odtwarzacz: tPokonany = chwila trafienia + 0,38 s
local PO_CIOSIE = 0.04 -- tyle czasu sceny po trafieniu staje walka (życie już na zerze, upadek ledwie zaczęty)
local ANULOWANO = "dobicie-anulowano"
local KROK_KAMERY = "DobicieUniqueKamera"
local GORA = Vector3.yAxis
local WYS_CHMURY = 6.2 -- środek chmury nad czubkiem pokonanego

local function niskaJakosc(): boolean
	local ok, q = pcall(function()
		return UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
	end)
	return ok and q >= 1 and q <= 3
end

local function policz()
	local n = #folder:GetChildren() - 1
	if n > (folder:GetAttribute("SzczytBryl") or 0) then
		folder:SetAttribute("SzczytBryl", n)
	end
end

local function bryla(rozmiar: Vector3, cf: CFrame, kolor: Color3, przezr: number?, zycie: number, klasa: string?): any
	local p = Instance.new(klasa or "Part") :: any
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Neon
	p.Color = kolor
	p.Transparency = przezr or 0
	p.Size = rozmiar
	p.CFrame = cf
	p.Parent = folder
	Debris:AddItem(p, zycie)
	return p
end

local function zgas(p: Instance, czas: number, cel: { [string]: any })
	if p.Parent then
		TweenService:Create(p, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), cel):Play()
	end
end

-- układ „twarzą do widza”: n = poziomo od srodka ku punktowi `skad` (kamera), r = w prawo na ekranie
local function baza(srodek: Vector3, skad: Vector3?): (Vector3, Vector3)
	local cam = workspace.CurrentCamera
	local n = (skad or (cam and cam.CFrame.Position) or (srodek + Vector3.xAxis)) - srodek
	n = Vector3.new(n.X, 0, n.Z)
	n = if n.Magnitude > 0.05 then n.Unit else Vector3.xAxis
	return n, GORA:Cross(n).Unit
end

-- łamany tor z a do b (cienkie iskierki w chmurze)
local function tor(a: Vector3, b: Vector3, rozrzut: number): { Vector3 }
	local n = math.max(3, math.floor((b - a).Magnitude / 4.5))
	local punkty = { a }
	for i = 1, n - 1 do
		local t = i / n
		table.insert(punkty, a:Lerp(b, t) + Vector3.new(los:NextNumber(-1, 1), los:NextNumber(-0.3, 0.3),
			los:NextNumber(-1, 1)) * rozrzut * (1 - t * 0.65))
	end
	table.insert(punkty, b)
	return punkty
end

local function rura(punkty: { Vector3 }, grub: number, kolor: Color3, przezr: number, zycie: number)
	for i = 1, #punkty - 1 do
		local p0, p1 = punkty[i], punkty[i + 1]
		local d = (p1 - p0).Magnitude
		if d > 0.01 then
			local p = bryla(Vector3.new(grub, grub, d + grub * 0.5), CFrame.lookAt((p0 + p1) / 2, p1, Vector3.xAxis), kolor,
				przezr, zycie + 0.05)
			task.delay(zycie * 0.45, zgas, p, zycie * 0.55, { Transparency = 1 })
		end
	end
end

-- płaski pasek z p0 do p1 w płaszczyźnie rysunku; odsun < 0 = za rysunkiem (kontur), > 0 = przed nim (rdzeń)
local function pasek(p0: Vector3, p1: Vector3, szer: number, n: Vector3, odsun: number, kolor: Color3, neon: boolean, zycie: number)
	local d = p1 - p0
	if d.Magnitude < 0.01 or zycie <= 0 then
		return
	end
	local vY = d.Unit
	local p = bryla(Vector3.new(szer, d.Magnitude + szer * 0.42, 0.2),
		CFrame.fromMatrix((p0 + p1) / 2 + n * odsun, vY:Cross(n), vY, n), kolor, 0, zycie + 0.12)
	if not neon then
		p.Material = Enum.Material.SmoothPlastic
	end
	task.delay(zycie, zgas, p, 0.09, { Size = Vector3.new(0.05, p.Size.Y, 0.2) }) -- znika „zwężając się”, po kreskówkowemu
end

-- trójkątny kolec z dwóch klinów: podstawa w b0 (szerokość w), czubek w b0 + kier * L. skala(s) daje rozmiar i miejsce
-- klina dla kolca pomniejszonego s razy względem b0 (do wyskakiwania i chowania gwiazdy).
local function kolec(b0: Vector3, kier: Vector3, n: Vector3, L: number, w: number, odsun: number, kolor: Color3, neon: boolean,
	zycie: number, s0: number?): { { czesc: any, skala: (number) -> { [string]: any } } }
	local bok = kier:Cross(n)
	local wynik = {}
	for _, zn in { 1, -1 } do
		local sd = bok * zn
		local vZ = -sd
		local vX = kier:Cross(vZ)
		local function skala(s: number)
			return {
				Size = Vector3.new(0.2, L * s, w * 0.5 * s),
				CFrame = CFrame.fromMatrix(b0 + n * odsun + kier * (L * s / 2) + sd * (w * s / 4), vX, kier, vZ),
			}
		end
		local start = skala(s0 or 1)
		local p = bryla(start.Size, start.CFrame, kolor, 0, zycie, "WedgePart")
		if not neon then
			p.Material = Enum.Material.SmoothPlastic
		end
		table.insert(wynik, { czesc = p, skala = skala })
	end
	return wynik
end

-- kreskówkowy piorun: długie skosy i krótkie cofnięcia, gruby u góry, ze szpicem; {ułamek drogi, wychylenie w bok}.
-- spadek = w ile sekund piorun „dorasta” od góry do celu (nil = od razu cały); zycie liczone od wywołania.
local WZOR = { { 0, 0 }, { 0.3, -1 }, { 0.37, 0.42 }, { 0.66, -0.7 }, { 0.73, 0.3 }, { 0.88, -0.1 } }
local function zygzak(gora: Vector3, dol: Vector3, n: Vector3, r: Vector3, ampl: number, szer: number, strona: number,
	kolor: Color3, zycie: number, pelny: boolean, spadek: number?)
	local pts = {}
	for i, w in ipairs(WZOR) do
		pts[i] = gora:Lerp(dol, w[1]) + r * (w[2] * ampl * strona)
	end
	local ile = #pts
	local obw = szer * 0.42
	local function po(i: number): number
		return if spadek then spadek * (i - 1) / ile else 0
	end
	local function zaChwile(op: number, f: () -> ())
		if op > 0 then
			task.delay(op, f)
		else
			f()
		end
	end
	for i = 1, ile - 1 do
		local s = szer * (1 - 0.45 * (i - 1) / (ile - 1))
		local p0, p1, op = pts[i], pts[i + 1], po(i)
		zaChwile(op, function()
			pasek(p0, p1, s + obw, n, -0.14, GRANAT, false, zycie - op)
			pasek(p0, p1, s, n, 0, kolor, true, zycie - op)
			if pelny then
				pasek(p0, p1, s * 0.38, n, 0.14, KREM, true, zycie - op)
			end
		end)
	end
	local ost = pts[ile]
	local kier = dol - ost
	local L = kier.Magnitude
	if L < 0.05 then
		return
	end
	kier = kier.Unit
	local s = szer * 0.55
	local op = po(ile)
	zaChwile(op, function()
		local szpic = {}
		for _, k in kolec(ost - kier * (s * 0.6), kier, n, L + s * 1.1, s + obw, -0.14, GRANAT, false, zycie - op + 0.12) do
			table.insert(szpic, k)
		end
		for _, k in kolec(ost - kier * (s * 0.3), kier, n, L + s * 0.3, s, 0, kolor, true, zycie - op + 0.12) do
			table.insert(szpic, k)
		end
		for _, k in szpic do
			task.delay(zycie - op, zgas, k.czesc, 0.09, k.skala(0.05))
		end
	end)
end

-- komiksowa gwiazda trafienia: kolce na przemian długie i krótkie; wyskakuje, chwilę stoi, chowa się do środka
local function gwiazda(c: Vector3, n: Vector3, r: Vector3, promien: number, ile: number, zycie: number, pelna: boolean)
	local obrot = los:NextNumber(0, math.pi)
	local function warstwa(R: number, w: number, odsun: number, kolor: Color3, neon: boolean)
		for i = 0, ile - 1 do
			local kat = obrot + i / ile * 2 * math.pi
			local kier = r * math.cos(kat) + GORA * math.sin(kat)
			for _, k in kolec(c, kier, n, R * (if i % 2 == 0 then 1 else 0.6), w, odsun, kolor, neon, zycie + 0.1, 0.3) do
				TweenService:Create(k.czesc, TweenInfo.new(0.12, Enum.EasingStyle.Back, Enum.EasingDirection.Out), k.skala(1)):Play()
				task.delay(zycie - 0.14, function()
					if k.czesc.Parent then
						TweenService:Create(k.czesc, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
							k.skala(0.04)):Play()
					end
				end)
			end
		end
	end
	if pelna then
		warstwa(promien + 0.7, promien * 0.62 + 0.6, -0.16, GRANAT, false)
	end
	warstwa(promien, promien * 0.62, 0, ZOLTY, true)
	if pelna then
		warstwa(promien * 0.55, promien * 0.4, 0.16, KREM, true)
	end
end

-- „coś śmiesznego w środku”: rybia ość (kręgosłup, ości w jodełkę, trójkątny ogon, łebek z okiem), w płaszczyźnie rysunku
local function osc(c: Vector3, n: Vector3, r: Vector3, w: number, h: number, zycie: number)
	local przechyl = los:NextNumber(-0.2, 0.2)
	local rr = r * math.cos(przechyl) + GORA * math.sin(przechyl) -- oś ryby: od ogona do łebka
	local uu = n:Cross(rr) -- „w górę” ryby
	local g = math.max(0.18, h * 0.075)
	local ogon = c - rr * (w * 0.34)
	local glowa = c + rr * (w * 0.26)
	pasek(ogon, glowa, g, n, 0, KREM, true, zycie)
	for i = 0, 3 do
		local p = ogon:Lerp(glowa, 0.2 + i * 0.21)
		local d = h * (0.17 + i * 0.065)
		local skos = rr * (d * 0.45)
		pasek(p - uu * d - skos, p, g * 0.8, n, 0, KREM, true, zycie)
		pasek(p + uu * d - skos, p, g * 0.8, n, 0, KREM, true, zycie)
	end
	kolec(ogon - rr * (w * 0.15), rr, n, w * 0.17, h * 0.42, 0, KREM, true, zycie + 0.06)
	local sr = h * 0.36
	local leb = bryla(Vector3.new(0.2, sr, sr), CFrame.fromMatrix(glowa + rr * (sr * 0.3), n, uu), KREM, 0, zycie + 0.06)
	leb.Shape = Enum.PartType.Cylinder
	local oko = bryla(Vector3.new(0.2, sr * 0.28, sr * 0.28), CFrame.fromMatrix(glowa + rr * (sr * 0.38) + uu * (sr * 0.12) + n * 0.1, n, uu),
		GRANAT, 0, zycie + 0.06)
	oko.Shape = Enum.PartType.Cylinder
	oko.Material = Enum.Material.SmoothPlastic
end
local WNETRZA: { [string]: (Vector3, Vector3, Vector3, number, number, number) -> () } = { domyslne = osc }

-- czarna sylwetka wroga do prześwietlenia: własna kopia jego modelu (aktora walki nie zmieniamy), trochę większa,
-- żeby go zakryć. Bez tagów, atrybutów, skryptów, złączy i efektów — same bryły.
local function sylwetka(wrog: Model): Model?
	local ok, klon = pcall(function()
		return wrog:Clone()
	end)
	if not ok or not klon then
		return nil
	end
	local zbedne = {}
	for _, d in klon:GetDescendants() do
		for _, t in CollectionService:GetTags(d) do
			CollectionService:RemoveTag(d, t)
		end
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch, d.CastShadow = true, false, false, false, false
			d.Material = Enum.Material.Neon
			d.Color = CZARNY
			if d.Transparency < 0.95 then
				d.Transparency = 0
			end
			if d:IsA("MeshPart") then
				d.TextureID = ""
			elseif d:IsA("UnionOperation") then
				d.UsePartColor = true
			end
		elseif d:IsA("SpecialMesh") then
			d.TextureId = ""
			d.VertexColor = Vector3.zero
		elseif not (d:IsA("Model") or d:IsA("Folder")) then
			table.insert(zbedne, d)
		end
	end
	for _, d in zbedne do
		d:Destroy()
	end
	for _, t in CollectionService:GetTags(klon) do
		CollectionService:RemoveTag(klon, t)
	end
	for nazwa in klon:GetAttributes() do
		klon:SetAttribute(nazwa, nil)
	end
	klon.Name = "Sylwetka"
	pcall(function()
		klon:ScaleTo(klon:GetScale() * 1.04)
	end)
	return klon
end

-- kłęby chmury burzowej: { w bok, w górę, ku kamerze, średnica }
local CHMURA = { { 0, 0, 0, 5.4 }, { -3.3, -0.4, 0.3, 4.3 }, { 3.4, -0.3, -0.2, 4.5 }, { -1.5, 1.4, -0.4, 4.1 },
	{ 1.7, 1.5, 0.3, 3.9 }, { 0.2, -1, 0.7, 3.7 } }

type Scena = {
	punkt: Vector3, -- miejsce na ziemi pod pokonanym
	srodek: Vector3, -- środek jego bryły
	rozmiar: Vector3,
	kolor: Color3,
	wrog: Model?, -- nil w podglądzie
	gatunek: string?,
	n: Vector3, -- ku widzowi
	r: Vector3, -- w prawo na ekranie
	czekaj: (number) -> (), -- czeka t sekund (skalowane tempem), przerywa scenkę przy anulowaniu
}

-- Miecz Gromu: chmura → spadający piorun → trafienie → prześwietlenie. Wraca, gdy scenka się skończyła.
local function grom(o: Scena)
	local niska = niskaJakosc()
	local punkt, srodek, rozmiar, kolor, n, r = o.punkt, o.srodek, o.rozmiar, o.kolor, o.n, o.r
	local promien = math.clamp(math.max(rozmiar.X, rozmiar.Z) * 0.5, 1.5, 6)
	local czubek = srodek + GORA * (rozmiar.Y * 0.5 - 0.3)
	local chmuraSr = czubek + GORA * WYS_CHMURY
	local zwykle = { Brightness = 0, Contrast = 0, Saturation = 0, TintColor = Color3.new(1, 1, 1) }
	local mrok = { Brightness = -0.16, Contrast = 0.14, Saturation = -0.15, TintColor = Color3.fromRGB(176, 196, 255) }
	local rentgen = { Brightness = -0.3, Contrast = 0.32, Saturation = -0.7, TintColor = Color3.fromRGB(130, 168, 255) }

	-- 1. chmura wyskakuje, scena ciemnieje
	local cc: ColorCorrectionEffect? = nil
	local cam = workspace.CurrentCamera
	if cam then
		local e = Instance.new("ColorCorrectionEffect")
		e.Name = "DobicieBurza"
		e.Parent = cam
		Debris:AddItem(e, 6)
		zgas(e, 0.25, mrok)
		cc = e
	end
	local function barwy(t: { [string]: any })
		if cc and cc.Parent then
			TweenService:Create(cc, TweenInfo.new(0.03), t):Play() -- krótki tween zamiast przypisania: gasi poprzedni
		end
	end
	local kleby = {}
	if not niska then
		for i, k in ipairs(CHMURA) do
			local p = bryla(Vector3.one * 0.4, CFrame.new(chmuraSr + r * k[1] + GORA * k[2] + n * k[3]),
				if k[2] > 0.5 then CHMURA_J else CHMURA_C, 0, 5)
			p.Shape = Enum.PartType.Ball
			p.Material = Enum.Material.SmoothPlastic
			TweenService:Create(p, TweenInfo.new(0.22 + i * 0.02, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
				{ Size = Vector3.one * k[4] }):Play()
			kleby[i] = p
		end
		task.spawn(function() -- iskierki w chmurze, zanim uderzy
			task.wait(0.2)
			for _ = 1, 4 do
				local a = chmuraSr + r * los:NextNumber(-3, 3) + GORA * los:NextNumber(-1.8, -0.6) + n * 1.4
				rura(tor(a, a + r * los:NextNumber(-2, 2) - GORA * los:NextNumber(1, 2.2), 0.4), 0.16, KREM, 0, 0.08)
				task.wait(0.08)
			end
		end)
	end
	policz()
	o.czekaj(0.55)

	-- 2. piorun spada z chmury na czubek pokonanego
	local start = chmuraSr - GORA * 1.2
	local SPADEK = 0.09
	local T1, PRZERWA, T2 = 0.2, 0.1, 0.24 -- dwa prześwietlenia (mało błysków: nie więcej niż dwa w pół sekundy)
	zygzak(start, czubek, n, r, 2, 1.8, 1, kolor, SPADEK + T1, true, SPADEK)
	o.czekaj(SPADEK)

	-- 3. trafienie
	for _, p in kleby do
		local zwykly = p.Color
		p.Color = Color3.fromRGB(196, 212, 248)
		task.delay(0.1, function()
			p.Color = zwykly
		end)
	end
	gwiazda(czubek + n * (promien + 0.4), n, r, promien * 0.6 + 2.2, 8, 0.4, not niska)
	local plasko = CFrame.new(punkt + GORA * 0.12) * CFrame.Angles(0, 0, math.rad(90))
	local brzeg = bryla(Vector3.new(0.14, 2.8, 2.8), plasko - GORA * 0.03, GRANAT, 0.2, 0.6)
	brzeg.Shape = Enum.PartType.Cylinder
	brzeg.Material = Enum.Material.SmoothPlastic
	zgas(brzeg, 0.5, { Size = Vector3.new(0.14, promien * 7 + 1.6, promien * 7 + 1.6), Transparency = 1 })
	local fala = bryla(Vector3.new(0.18, 2, 2), plasko, kolor, 0.15, 0.6)
	fala.Shape = Enum.PartType.Cylinder
	zgas(fala, 0.5, { Size = Vector3.new(0.18, promien * 7, promien * 7), Transparency = 1 })
	local slad = bryla(Vector3.new(0.1, promien * 2.4, promien * 2.4), plasko - GORA * 0.05, Color3.fromRGB(22, 26, 34), 0.3, 1.8)
	slad.Shape = Enum.PartType.Cylinder
	slad.Material = Enum.Material.SmoothPlastic
	task.delay(1, zgas, slad, 0.75, { Transparency = 1 })
	-- napis komiksowy nad chmurą trafienia
	local nosnik = bryla(Vector3.one * 0.2, CFrame.new(czubek + GORA * 3.2 + r * (promien + 2.4) + n * (promien + 0.8)), BIALY, 1, 1.3)
	local tablica = Instance.new("BillboardGui")
	tablica.Size = UDim2.new(9, 0, 2.8, 0)
	tablica.AlwaysOnTop = true
	tablica.LightInfluence = 0
	tablica.Parent = nosnik
	local napis = Instance.new("TextLabel")
	napis.BackgroundTransparency = 1
	napis.Size = UDim2.fromScale(1, 1)
	napis.Text = "KA-BOOM!"
	napis.Font = Enum.Font.LuckiestGuy
	napis.TextScaled = true
	napis.TextColor3 = ZOLTY
	napis.Rotation = -7
	napis.Parent = tablica
	local obwodka = Instance.new("UIStroke")
	obwodka.Color = GRANAT
	obwodka.Thickness = 4
	obwodka.Parent = napis
	local skalaNapisu = Instance.new("UIScale")
	skalaNapisu.Scale = 0.3
	skalaNapisu.Parent = napis
	TweenService:Create(skalaNapisu, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	task.delay(0.75, zgas, napis, 0.3, { TextTransparency = 1 })
	task.delay(0.75, zgas, obwodka, 0.3, { Transparency = 1 })
	if not niska then
		local swiatlo = Instance.new("PointLight")
		swiatlo.Color, swiatlo.Range, swiatlo.Brightness, swiatlo.Shadows = kolor, 30, 8, false
		swiatlo.Parent = nosnik
		zgas(swiatlo, 0.6, { Brightness = 0 })
		-- kreski pędu po ziemi
		for i = 1, 12 do
			local kat = (i + los:NextNumber(-0.3, 0.3)) / 12 * 2 * math.pi
			local kier = Vector3.new(math.cos(kat), 0, math.sin(kat))
			local a = punkt + GORA * 0.2 + kier * (promien * 0.9)
			local p = bryla(Vector3.new(0.5, 0.14, 2.4), CFrame.lookAt(a, a + kier), if i % 2 == 0 then KREM else kolor, 0, 0.45)
			local b = punkt + GORA * 0.2 + kier * (promien * 3 + 2.5)
			zgas(p, 0.36, { CFrame = CFrame.lookAt(b, b + kier), Size = Vector3.new(0.12, 0.14, 0.5) })
		end
		-- romby iskier: lecą na boki i w górę, kurczą się do zera
		local c = czubek + n * (promien + 0.7)
		local vX, vY = (r + GORA).Unit, (GORA - r).Unit
		for i = 1, 10 do
			local kat = los:NextNumber(-0.2, math.pi + 0.2)
			local cel = c + (r * math.cos(kat) + GORA * math.sin(kat)) * los:NextNumber(3.5, 7) + n * los:NextNumber(0, 1.5)
			local bok = los:NextNumber(0.6, 1)
			local p = bryla(Vector3.new(bok, bok, 0.2), CFrame.fromMatrix(c, vX, vY, n), if i % 3 == 0 then KREM else ZOLTY, 0, 0.6)
			zgas(p, 0.5, { CFrame = CFrame.fromMatrix(cel, vX, vY, n), Size = Vector3.new(0.08, 0.08, 0.2) })
		end
	end
	policz()

	-- 4. prześwietlenie: czarna sylwetka i świecące wnętrze, dwa razy
	local syl: Instance? = nil
	if o.wrog then
		syl = sylwetka(o.wrog)
	end
	if not syl then -- podgląd bez walki albo model nie dał się skopiować: ciemne pudełko w miejscu wroga
		local pudlo = bryla(rozmiar * 1.03, CFrame.new(srodek), CZARNY, 0, 3)
		pudlo.Parent = nil
		syl = pudlo
	end
	local cien = syl :: Instance
	Debris:AddItem(cien, 4)
	local wnetrze = WNETRZA[o.gatunek or ""] or WNETRZA.domyslne
	local glebia = math.max(rozmiar.X, rozmiar.Z) * 0.52 + 0.3
	local szerOsci = math.max(rozmiar.X, rozmiar.Z) * 0.86
	local function przeswietl(czas: number, strona: number, zPiorunem: boolean)
		cien.Parent = folder
		barwy(rentgen)
		wnetrze(srodek + n * glebia, n, r, szerOsci, rozmiar.Y * 0.84, czas)
		if zPiorunem then
			zygzak(start, czubek, n, r, 2, 1.8, strona, kolor, czas, true, nil)
		end
		policz()
		o.czekaj(czas)
		cien.Parent = nil
	end
	przeswietl(T1, 1, false) -- piorun, który spadł, jeszcze stoi
	barwy({ Brightness = 0.12, Contrast = 0, Saturation = 0, TintColor = Color3.new(1, 1, 1) })
	o.czekaj(PRZERWA)
	przeswietl(T2, -1, true)

	-- 5. koniec: dymek z usmażonego, chmura się kurczy, barwy wracają
	if cc then
		zgas(cc, 0.4, zwykle)
		Debris:AddItem(cc, 0.6)
	end
	for _, p in kleby do
		zgas(p, 0.25, { Size = Vector3.one * 0.3, Transparency = 1 })
		Debris:AddItem(p, 0.3)
	end
	if not niska then
		for i = 1, 4 do
			local a = czubek + r * los:NextNumber(-promien * 0.5, promien * 0.5) + n * los:NextNumber(-0.5, 0.5)
			local p = bryla(Vector3.one * los:NextNumber(0.7, 1.1), CFrame.new(a), Color3.fromRGB(70, 74, 86), 0.25, 1)
			p.Shape = Enum.PartType.Ball
			p.Material = Enum.Material.SmoothPlastic
			zgas(p, 0.85 + i * 0.03, { CFrame = CFrame.new(a + GORA * los:NextNumber(2.5, 4) + r * los:NextNumber(-0.8, 0.8)),
				Size = Vector3.one * 1.8, Transparency = 1 })
		end
	end
	policz()
end

local DOBICIA: { [string]: (Scena) -> () } = {
	unique_smok = grom,
}
local KOLORY = { unique_smok = Color3.fromRGB(79, 195, 255) }

-- sprzątanie po przerwanej scence (gracz pominął walkę w trakcie)
local function posprzataj()
	for _, d in folder:GetChildren() do
		if d ~= pokaz then
			d:Destroy()
		end
	end
	local cam = workspace.CurrentCamera
	if cam then
		for _, d in cam:GetChildren() do
			if d.Name == "DobicieBurza" then
				d:Destroy()
			end
		end
	end
end

local function zaznacz(id: string, tau: number?)
	folder:SetAttribute("Odegrane", (folder:GetAttribute("Odegrane") or 0) + 1)
	folder:SetAttribute("OstatniaBron", id)
	folder:SetAttribute("OstatnieTau", tau)
end

-- podgląd bez walki: sama scenka efektu, bez kamery i pasów
pokaz.Event:Connect(function(id: any, punkt: any)
	if type(id) == "string" and typeof(punkt) == "Vector3" and DOBICIA[id] then
		zaznacz(id, nil)
		local srodek = punkt + Vector3.new(0, 2, 0)
		local n, r = baza(srodek)
		DOBICIA[id]({ punkt = punkt, srodek = srodek, rozmiar = Vector3.new(4, 4, 4), kolor = KOLORY[id] or BIALY, n = n, r = r,
			czekaj = task.wait })
	end
end)

-- ── kino: czarne pasy i własny kadr na pokonanego, mieszany z kadrem odtwarzacza ────────────────────────────────────
-- Dwa ujęcia: bliskie (sam pokonany, nisko, lekko od dołu) i szerokie (pokonany + chmura nad nim, do `szczyt`).
-- Pasy to dwie czarne płyty tuż przed kamerą: odtwarzacz na czas walki wyłącza obce warstwy interfejsu (ScreenGui),
-- a jego napisy i paski życia zostają na wierzchu.
-- Zwraca: funkcję końca (pasy się chowają, kamera płynnie wraca do kadru odtwarzacza), funkcję przejścia do ujęcia
-- szerokiego oraz układ „ku widzowi”.
local PAS = 0.11 -- wysokość jednego pasa jako ułamek ekranu
local function kino(srodek: Vector3, rozmiar: Vector3, szczyt: number): (() -> (), () -> (), Vector3, Vector3)
	local cam = workspace.CurrentCamera
	local n0, r0 = baza(srodek)
	local kat = 0.16
	local kier = n0 * math.cos(kat) + r0 * math.sin(kat) -- skąd patrzy kamera (poziomo), lekko z boku kadru odtwarzacza
	local tg = math.tan(math.rad(cam.FieldOfView / 2))
	local widac = 1 - 2 * PAS -- część wysokości ekranu między pasami
	local dol = srodek.Y - rozmiar.Y / 2
	local odlB = math.max(8, rozmiar.Y * 0.5 * 2 / widac / tg)
	local celB = srodek + GORA * (rozmiar.Y * 0.1)
	local odlS = math.max(odlB, (szczyt - dol) * 0.5 * 1.1 / widac / tg)
	local celS = Vector3.new(srodek.X, (szczyt + dol) / 2, srodek.Z)
	local szer, celSzer = 0, 0
	local function kadr(): CFrame
		local q = szer * szer * (3 - 2 * szer)
		local odl = odlB + (odlS - odlB) * q
		local poz = Vector3.new(srodek.X, dol + 1.2, srodek.Z) + kier * odl
		return CFrame.lookAt(poz, celB:Lerp(celS, q))
	end
	local n, r = baza(srodek, srodek + kier)

	local pasy = {}
	for i = 1, 2 do
		local p = bryla(Vector3.new(1, 0.01, 0.05), cam.CFrame, Color3.new(0, 0, 0), 0, 30)
		pasy[i] = p
	end
	local waga, celWagi = 0, 1
	local jego, moj = cam.CFrame, nil :: CFrame?
	local function zwin()
		pcall(function()
			RunService:UnbindFromRenderStep(KROK_KAMERY)
		end)
		for _, p in pasy do
			p:Destroy()
		end
	end
	pcall(function()
		RunService:UnbindFromRenderStep(KROK_KAMERY)
	end)
	RunService:BindToRenderStep(KROK_KAMERY, Enum.RenderPriority.Camera.Value + 2, function(dt)
		local c = workspace.CurrentCamera
		if not c or not pasy[1].Parent then -- pasy sprzątnięte (przerwana scenka): oddaj kamerę
			zwin()
			return
		end
		if not moj or c.CFrame ~= moj then
			jego = c.CFrame -- odtwarzacz ustawił w tej klatce swój kadr
		end
		waga = math.clamp(waga + math.clamp(celWagi - waga, -dt / 0.3, dt / 0.42), 0, 1)
		szer = math.clamp(szer + math.clamp(celSzer - szer, -dt / 0.5, dt / 0.5), 0, 1)
		if celWagi == 0 and waga <= 0 then
			zwin()
			return
		end
		local w = waga * waga * (3 - 2 * waga)
		local nowy = jego:Lerp(kadr(), w)
		c.CFrame = nowy
		moj = nowy
		-- pasy: 2 studia przed kamerą, wysuwają się razem z wagą kadru
		local d = 2
		local pol = d * math.tan(math.rad(c.FieldOfView / 2))
		local wys = math.max(0.002, 2 * pol * PAS * w)
		local szerokosc = 2 * pol * (c.ViewportSize.X / math.max(1, c.ViewportSize.Y)) * 1.3
		for i, p in pasy do
			p.Size = Vector3.new(szerokosc, wys, 0.05)
			p.CFrame = nowy * CFrame.new(0, (if i == 1 then 1 else -1) * (pol - wys / 2), -d)
		end
	end)

	local skonczone = false
	return function()
		if not skonczone then
			skonczone = true
			celWagi = 0
		end
	end, function()
		celSzer = 1
	end, n, r
end

-- ── walka: czekamy, aż cios kończący gracza bronią Unique sprowadzi życie wroga do zera ──────────────────────────────
local kontener = workspace:WaitForChild("TestWalki2", 120)
local sygnaly = kontener and kontener:WaitForChild("Sygnaly", 30)
-- 10.12.2026 (agent Karola, pytanie 173): stałe wejście odtwarzacza Sygnaly/Dobicie ("stan", "wstrzymaj") zostaje
-- w wydaniu; Sterowanie (haczyk prób) tylko jako zapas dla starszego kontenera w Studio
local sterowanie = sygnaly and (sygnaly:WaitForChild("Dobicie", 30) or sygnaly:FindFirstChild("Sterowanie"))
if not (sterowanie and sterowanie:IsA("BindableFunction")) then
	return
end

-- aktor gracza (WlascicielId) i jego przeciwnik w scenie walki. Scena nie leży w kontenerze TestWalki2, a przeszukanie
-- całego świata byłoby drogie, więc idziemy od uchwytu broni: każda broń Unique ma tag klienta efektów broni.
local function aktorzy(): (Model?, Model?)
	local moj: Model? = nil
	for _, uchwyt in CollectionService:GetTagged("EfektyBroni") do
		local m = uchwyt:FindFirstAncestorWhichIsA("Model")
		while m and not m:GetAttribute("Lokalny") do
			m = m:FindFirstAncestorWhichIsA("Model")
		end
		if m and m:GetAttribute("WlascicielId") == lp.UserId and m:IsDescendantOf(workspace) then
			moj = m
			break
		end
	end
	if not (moj and moj.Parent) then
		return nil, nil
	end
	for _, d in moj.Parent:GetChildren() do
		if d ~= moj and d:IsA("Model") and d:GetAttribute("Lokalny") then
			return moj, d
		end
	end
	return moj, nil
end

local trwa = false
local anuluj = false

local function wstrzymaj(tak: boolean)
	pcall(function()
		sterowanie:Invoke("wstrzymaj", tak)
	end)
end

local function scenka(id: string, wrog: Model, tempo: number)
	trwa, anuluj = true, false
	folder:SetAttribute("Trwa", true)
	local k = if tempo >= 4 then 0.45 elseif tempo >= 2 then 0.65 else 1
	local function czekaj(t: number)
		local t0 = os.clock()
		repeat
			if anuluj then
				error(ANULOWANO, 0)
			end
			task.wait()
		until os.clock() - t0 >= t * k
	end
	wstrzymaj(true)
	local koniecKina: (() -> ())? = nil
	local ok, blad = pcall(function()
		local cf, rozmiar = wrog:GetBoundingBox()
		local punkt = Vector3.new(cf.Position.X, cf.Position.Y - rozmiar.Y / 2, cf.Position.Z)
		czekaj(0.2) -- życie na zerze, wróg jeszcze stoi
		local szeroko, n, r
		koniecKina, szeroko, n, r = kino(cf.Position, rozmiar, cf.Position.Y + rozmiar.Y / 2 + WYS_CHMURY + 0.4)
		czekaj(0.6) -- zbliżenie na pokonanego
		szeroko() -- odjazd: w kadr wchodzi chmura
		DOBICIA[id]({ punkt = punkt, srodek = cf.Position, rozmiar = rozmiar, kolor = KOLORY[id] or BIALY, wrog = wrog,
			gatunek = wrog:GetAttribute("Aktor"), n = n, r = r, czekaj = czekaj })
	end)
	if koniecKina then
		koniecKina()
	end
	if not ok then
		posprzataj()
		if blad ~= ANULOWANO then
			warn("[DobiciaUnique] scenka przerwana: " .. tostring(blad))
		end
	end
	wstrzymaj(false) -- walka rusza dalej: wróg pada zwykłą animacją odtwarzacza
	trwa = false
	folder:SetAttribute("Trwa", false)
end

local odegrane = false
local odliczanie = 0
RunService.Heartbeat:Connect(function(dt)
	odliczanie -= dt
	if odliczanie > 0 then
		return
	end
	local ok, st = pcall(function()
		return sterowanie:Invoke("stan")
	end)
	if not ok or type(st) ~= "table" or st.faza ~= "odtwarzanie" or type(st.tau) ~= "number" then
		if trwa then
			anuluj = true -- gracz pominął walkę albo walka się urwała: scenka się zwija
		end
		odegrane = false
		odliczanie = 0.25 -- bez walki pytamy rzadko
		return
	end
	local tHit = type(st.tPokonany) == "number" and st.tPokonany - T_CIOSU or nil
	if trwa or not tHit or st.zwyciezca ~= "gracz" then
		odliczanie = 0.05
		return
	end
	odliczanie = if st.tau > tHit - 1 then 0 else 0.05 -- tuż przed ciosem pytamy co klatkę, żeby stanąć w dobrej chwili
	if st.tau < tHit - 0.5 then
		odegrane = false -- nowa walka albo przewinięcie wstecz
	elseif not odegrane and st.tau >= tHit + PO_CIOSIE and st.tau < tHit + 0.34 then
		odegrane = true -- także gdy broń nie jest Unique: jedna próba na walkę
		local moj, wrog = aktorzy()
		local id = moj and moj:GetAttribute("BronKowala")
		if wrog and type(id) == "string" and DOBICIA[id] then
			zaznacz(id, st.tau)
			task.spawn(scenka, id, wrog, tonumber(st.tempo) or 1)
		end
	end
end)
