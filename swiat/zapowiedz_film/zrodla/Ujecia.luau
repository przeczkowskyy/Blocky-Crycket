--!strict
-- Ujecia: 14 ujęć zapowiedzi „In this town” (scenariusz w sejfie: B&C/Marketing/Zapowiedź gry — In this town).
-- Każde ujęcie buduje swoich aktorów od zera na scenie klienta i zwraca tabelę dla Film.graj.
-- Czasy w ujęciu liczone od jego początku; w komentarzach czas w gotowym filmie (ścieżka dźwiękowa A).
-- Pozy w stopniach: {rx, ry, rz, dy}; nazwy stawów R15 (kot i NPC), pet: Tulow, Glowa, Ogon…
local RS = game:GetService("ReplicatedStorage")
local Lighting = game:GetService("Lighting")

local F = RS:WaitForChild("FilmZapowiedz")
local Film = require(F:WaitForChild("Film")) :: any
local A = require(F:WaitForChild("Aktorzy")) :: any
local Plany = require(F:WaitForChild("Plany")) :: any
local P = Plany.P

local U = {}
U.czasy = { 3.0, 0.67, 0.66, 0.67, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 2.5, 2.0, 3.5 }
-- klucz Lasu z gry (KluczeBram/klucz_las, 0,9 × 2,8 studa przy skali 1; trzon wzdłuż Y, pióro na dole)
U.skalaKlucza = 0.45
U.chwytKlucza1 = CFrame.new(0, -0.1, -0.45) * CFrame.Angles(math.rad(-90), 0, 0)
-- jajko leśne z gry: przy skali 1 ma ok. 5,2 × 4,5 studa razem z gniazdem
U.skalaJajka = 0.55
U.obrotJajka = 0
-- ujęcie 10: zgięcie dłoni z mieczem przy uniesieniu (stopnie; chwyt broni z gry)
U.reka10 = -180
U.reka10y = 0
U.ramie10 = { 170, -10 }
-- kamery {przesunięcie kamery, przesunięcie celu, fov}: ujęcie 9 względem blatu kowadła, 10 względem kota
U.kam9 = { Vector3.new(-2.8, 1.8, 3.0), Vector3.new(-0.5, 1.0, -0.8), 48 }
-- ujęcie 9: kot na skrzynce {x, z, wysokość skrzynki} względem kowadła; pozy prawej ręki {ramię X, ramię Z, łokieć, dłoń}
-- (dobrane przeszukaniem w Luau: przy ciosie kamień ląduje na ostrzu ok. (−1,4; blat+0,4; 0,2) względem kowadła)
U.kot9 = { 0.1, -1.55, 1.4 }
U.poza9 = { spocz = { 110, 0, 80, 75 }, zamach = { 180, 0, 10, -150 }, cios = { 110, 0, 80, 75 } }
U.kam10 = { Vector3.new(-4.0, 1.1, -3.1), Vector3.new(0, 3.8, 0), 52 }

local sin, cos, rad, abs, clamp = math.sin, math.cos, math.rad, math.abs, math.clamp
local V = Vector3.new
local CF = CFrame.new
local ANG = CFrame.Angles

local function plany(): Folder
	return workspace.FilmZapowiedz.Plany
end

local function g(u: number): number -- wygładzenie 0..1
	return Film.wygladz(u)
end

local function przedz(t: number, a: number, b: number): number
	return clamp((t - a) / (b - a), 0, 1)
end

-- ===== rekwizyty z klocków (scena klienta) =====
local function blok(rodzic: Instance, nazwa: string, rozmiar: Vector3, cf: CFrame, kolor: string, mat: Enum.Material?,
	ksztalt: Enum.PartType?): Part
	local p = Plany.blok(rodzic, nazwa, rozmiar, cf, kolor, mat, ksztalt)
	p.CanQuery = false
	return p
end

local function model(nazwa: string): Model
	local m = Instance.new("Model")
	m.Name = nazwa
	m.Parent = A.scena()
	return m
end

-- ===== przedmioty z gry (modele przeniesione z miejsca gry narzędziem tools/marketing/modele_z_gry.py) =====
local S = require(F:WaitForChild("StrojeKotaSiatki")) :: any
local Klipy = require(F:WaitForChild("Klipy")) :: any

-- chwyt broni w łapie kota jak w grze (swiat/test_walki2/zrodla/Aktorzy.luau, bronKowalaKota): zaczep łapy
-- KosturAttachment, poprawka pos/rot z danych przedmiotu (swiat/stroje_proba/zrodla/DaneStrojow.luau)
local CHWYTY = {
	kot_rycerz_kamien_na_kijku = { pos = { -0.08, 0.08, 0.03 }, rot = { -80, -90, 105 } },
	kot_rycerz_podworkowy_miecz = { pos = { -0.08, 0.08, 0.03 }, rot = { -41.641, -61.118, 62.764 } },
	las_legenda_straznik = { pos = { -0.08, 0.08, 0.03 }, rot = { -75, -90, 90 } },
}
local function bron(k: any, id: string): BasePart
	local wzor = RS.FilmRekwizyty:FindFirstChild(id) :: Instance
	local uchwyt = wzor:FindFirstChild("Handle") :: BasePart
	local zaczepBroni = uchwyt:FindFirstChild("RightGripAttachment") :: Attachment
	local cel = (k.model:FindFirstChild("KosturAttachment", true) or k.model:FindFirstChild("RightGripAttachment", true)) :: Attachment
	local ch = CHWYTY[id]
	local p, r = ch.pos, ch.rot
	local korekta = CF(-p[1], p[2], -p[3]) * CFrame.fromOrientation(rad(-r[1]), rad(r[2]), rad(-r[3]))
	local h = uchwyt:Clone()
	h.Name = id
	for _, x in h:GetChildren() do
		if x:IsA("JointInstance") or x:IsA("WeldConstraint") or x:IsA("LuaSourceContainer") then
			x:Destroy()
		end
	end
	for _, d in h:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch, d.Massless = false, false, false, false, true
		end
	end
	h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.Massless = false, false, false, false, true
	local kosc = cel.Parent :: BasePart
	local c0 = cel.CFrame * korekta * zaczepBroni.CFrame:Inverse()
	h.CFrame = kosc.CFrame * c0
	local w = Instance.new("Weld")
	w.Part0, w.Part1, w.C0 = kosc, h, c0
	w.Parent = h
	h.Parent = k.model
	return h
end

-- zestawy zbroi z gry: Backyard Knight (start) i Grove Guardian (Legendary, po ulepszeniu)
local ZESTAWY = {
	podworkowy = { "kot_rycerz_podworkowy_helm", "kot_rycerz_podworkowy_zbroja", "kot_rycerz_podworkowy_rekawice",
		"kot_rycerz_podworkowy_pas", "kot_rycerz_podworkowy_buty" },
	legenda = { "las_legenda_straznik_helm", "las_legenda_straznik_klata", "las_legenda_straznik_rekawice",
		"las_legenda_straznik_pas", "las_legenda_straznik_buty" },
}

-- iskry (ParticleEmitter w niewidocznym punkcie); zwraca emiter, który odpalamy przez :Emit(n)
local function iskry(poz: Vector3, kolor: Color3?, predkosc: number?): ParticleEmitter
	local p = blok(A.scena(), "Iskry", V(0.2, 0.2, 0.2), CF(poz), "FFFFFF")
	p.Transparency = 1
	local e = Instance.new("ParticleEmitter")
	e.Rate = 0
	e.Color = ColorSequence.new(kolor or Color3.fromRGB(255, 190, 80), Color3.fromRGB(255, 90, 20))
	e.LightEmission = 1
	e.Brightness = 3
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.22), NumberSequenceKeypoint.new(1, 0) })
	e.Lifetime = NumberRange.new(0.35, 0.8)
	e.Speed = NumberRange.new(predkosc or 14, (predkosc or 14) * 1.8)
	e.SpreadAngle = Vector2.new(70, 70)
	e.Acceleration = V(0, -30, 0)
	e.Drag = 1.5
	e.Squash = NumberSequence.new(-1.5)
	e.Parent = p
	return e
end

-- błysk trafienia: biała kula + światło, rośnie i gaśnie w `czas` (zegar filmu)
local function blysk(poz: Vector3, rozmiar: number, kolor: string?): (number) -> ()
	local b = blok(A.scena(), "Blysk", V(1, 1, 1), CF(poz), kolor or "FFFFFF", Enum.Material.Neon, Enum.PartType.Ball)
	b.Transparency = 1
	local l = Instance.new("PointLight")
	l.Range = rozmiar * 4
	l.Brightness = 0
	l.Color = Color3.fromHex(kolor or "FFF4D0")
	l.Parent = b
	return function(u: number) -- u = 0..1 przebieg błysku; poza zakresem niewidoczny
		if u <= 0 or u >= 1 then
			b.Transparency = 1
			l.Brightness = 0
			return
		end
		local s = rozmiar * (0.4 + 0.9 * Film.wygladzWyjscie(u))
		b.Size = V(s, s, s)
		b.Transparency = 0.15 + 0.85 * u
		l.Brightness = 2.2 * (1 - u)
	end
end

-- tabliczka nad głową: napis ekranowy (ScreenGui), co klatkę rzutowany z punktu nad częścią postaci i obrócony
-- o −90°, żeby po obróceniu nagrania do pionu stał prosto (SurfaceGui w tym trybie się nie rysuje).
-- `r` = szerokość napisu w studach (jak tabliczka w świecie), więc maleje z odległością.
local tabliczki: { { lab: GuiObject, czesc: BasePart, wys: number, off: Vector3?, r: number, aspekt: number?,
	obrysy: { UIStroke }? } } = {}
local function warstwaNapisow(): ScreenGui
	local gracz = game:GetService("Players").LocalPlayer
	local pg = gracz:WaitForChild("PlayerGui")
	local sg = pg:FindFirstChild("FilmNapisy") :: ScreenGui?
	if not sg then
		local n = Instance.new("ScreenGui")
		n.Name = "FilmNapisy"
		n.IgnoreGuiInset = true
		n.ResetOnSpawn = false
		n.DisplayOrder = 500
		n.Parent = pg
		sg = n
	end
	return sg :: ScreenGui
end

local function tabliczka(czesc: BasePart, tekst: string, kolor: Color3?, wys: number?, rozmiar: number?): TextLabel
	local t = Instance.new("TextLabel")
	t.Name = "Tabliczka"
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.BackgroundTransparency = 1
	t.Rotation = -90
	t.Text = tekst
	t.TextScaled = true
	t.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	t.TextColor3 = kolor or Color3.fromRGB(255, 255, 255)
	t.Visible = false
	local o = Instance.new("UIStroke")
	o.Thickness = 4
	o.Color = Color3.fromRGB(30, 20, 40)
	o.Parent = t
	t.Parent = warstwaNapisow()
	table.insert(tabliczki, { lab = t, czesc = czesc, wys = wys or 2.2, r = rozmiar or 3.2 })
	return t
end

-- Tabliczka potwora jak w grze (swiat/las_potwory/zrodla/KlientPotworow.client.luau, dodajTabliczkeCandy): pigułka
-- nazwy (zwykły niebieska, rzadki żółta, Strażnik fioletowa), pod nią [RARE | BOSS] i biała pigułka „LV N”
-- (czerwona z białym napisem, gdy poziom groźny). Czcionka gry LuckiestGuy, obrys tuszem. Pigułki z grafik gry
-- (CandyKit) tu odtworzone ramkami: kolor, zaokrąglenie, obrys i połysk.
local TUSZ, GRANAT = Color3.fromHex("17121F"), Color3.fromHex("1A2C58")
local KOLOR_PIGULKI = {
	zwykly = Color3.fromHex("3E9BF0"), rare = Color3.fromHex("FFC43A"), boss = Color3.fromHex("9E5CE2"),
	biala = Color3.fromHex("FFFFFF"), czerwona = Color3.fromHex("EE3B4A"),
}
local CZCIONKA = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local function obrysUI(o: GuiObject, baza: number, naTekscie: boolean?): UIStroke
	local s = Instance.new("UIStroke")
	s.Color = TUSZ
	s.Thickness = baza
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.ApplyStrokeMode = if naTekscie then Enum.ApplyStrokeMode.Contextual else Enum.ApplyStrokeMode.Border
	s:SetAttribute("Baza", baza)
	s.Parent = o
	return s
end
local function pigulka(rodzic: Instance, kolor: Color3, srodek: UDim2, rozmiar: UDim2, tekst: string, kolorTekstu: Color3,
	obrysTekstu: boolean): Frame
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position, f.Size = srodek, rozmiar
	f.BackgroundColor3 = kolor
	f.BorderSizePixel = 0
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0.5, 0)
	r.Parent = f
	local gr = Instance.new("UIGradient")
	gr.Rotation = 90
	gr.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, kolor:Lerp(Color3.new(1, 1, 1), 0.28)),
		ColorSequenceKeypoint.new(0.55, kolor), ColorSequenceKeypoint.new(1, kolor:Lerp(Color3.new(0, 0, 0), 0.12)) })
	gr.Parent = f
	obrysUI(f, 3)
	local t = Instance.new("TextLabel")
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position, t.Size = UDim2.fromScale(0.5, 0.53), UDim2.fromScale(0.84, 0.72)
	t.BackgroundTransparency = 1
	t.FontFace = CZCIONKA
	t.TextScaled = true
	t.Text = tekst
	t.TextColor3 = kolorTekstu
	if obrysTekstu then
		obrysUI(t, 2.4, true)
	end
	t.Parent = f
	f.Parent = rodzic
	return f
end
local function dopiszTabliczke(lab: GuiObject, czesc: BasePart, wys: number, r: number, aspekt: number)
	local obrysy = {}
	for _, d in lab:GetDescendants() do
		if d:IsA("UIStroke") then
			table.insert(obrysy, d)
		end
	end
	table.insert(tabliczki, { lab = lab, czesc = czesc, wys = wys, r = r, aspekt = aspekt, obrysy = obrysy })
end
-- zanikanie całej tabliczki (ramki obracane razem z zawartością; CanvasGroup w tym trybie się nie rysuje)
local function przezr(o: GuiObject, a: number)
	for _, d in o:GetDescendants() do
		if d:IsA("Frame") then
			d.BackgroundTransparency = a
		elseif d:IsA("TextLabel") then
			d.TextTransparency = a
		elseif d:IsA("UIStroke") then
			d.Transparency = a
		end
	end
end
-- ranga: nil (zwykły) | "rare" | "boss"; czerwona = poziom groźny (≥ poziom bohatera + 3)
local function plakietka(czesc: BasePart, nazwa: string, poziom: number, ranga: string?, wys: number, szer: number,
	czerwona: boolean?): Frame
	local cg = Instance.new("Frame")
	cg.Name = "Plakietka"
	cg.AnchorPoint = Vector2.new(0.5, 0.5)
	cg.BackgroundTransparency = 1
	cg.Rotation = -90
	cg.Visible = false
	local szerNazwy = clamp(0.2 + 0.058 * #nazwa, 0.45, 0.98)
	pigulka(cg, KOLOR_PIGULKI[ranga or "zwykly"], UDim2.fromScale(0.5, 0.29), UDim2.fromScale(szerNazwy, 0.5), nazwa,
		Color3.new(1, 1, 1), true)
	local lv = "LV " .. tostring(poziom)
	local kolLv = if czerwona then KOLOR_PIGULKI.czerwona else KOLOR_PIGULKI.biala
	local napisLv = if czerwona then Color3.new(1, 1, 1) else GRANAT
	if ranga then
		pigulka(cg, if ranga == "boss" then KOLOR_PIGULKI.boss else KOLOR_PIGULKI.rare, UDim2.fromScale(0.33, 0.79),
			UDim2.fromScale(0.3, 0.38), if ranga == "boss" then "BOSS" else "RARE", Color3.new(1, 1, 1), true)
		pigulka(cg, kolLv, UDim2.fromScale(0.66, 0.79), UDim2.fromScale(0.28, 0.38), lv, napisLv, czerwona == true)
	else
		pigulka(cg, kolLv, UDim2.fromScale(0.5, 0.79), UDim2.fromScale(0.3, 0.38), lv, napisLv, czerwona == true)
	end
	cg.Parent = warstwaNapisow()
	dopiszTabliczke(cg, czesc, wys, szer, 0.62)
	return cg
end
-- poziom bohatera nad kotem: sama biała pigułka „LV N”
local function lvKota(czesc: BasePart, poziom: number, wys: number?): Frame
	local cg = Instance.new("Frame")
	cg.Name = "PoziomKota"
	cg.AnchorPoint = Vector2.new(0.5, 0.5)
	cg.BackgroundTransparency = 1
	cg.Rotation = -90
	cg.Visible = false
	pigulka(cg, KOLOR_PIGULKI.biala, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.94, 0.86), "LV " .. tostring(poziom), GRANAT, false)
	cg.Parent = warstwaNapisow()
	dopiszTabliczke(cg, czesc, wys or 1.9, 1.25, 0.38)
	return cg
end
-- niewidoczna kotwica w świecie (miejsce trafienia) dla liczb obrażeń
local function punkt(poz: Vector3): BasePart
	local p = Instance.new("Part")
	p.Name = "Punkt"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(0.1, 0.1, 0.1)
	p.CFrame = CFrame.new(poz)
	p.Parent = A.scena()
	return p
end
-- liczba obrażeń jak w walce gry (InterfejsWalki2: zadane białe, krytyk żółty #FFE14A i większy); wylatuje w górę
-- i gaśnie; zwraca funkcję czasu ujęcia
local function liczba(czesc: BasePart, tekst: string, t0: number, krytyk: boolean?, wys: number?): (number) -> ()
	local t = Instance.new("TextLabel")
	t.Name = "Liczba"
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.BackgroundTransparency = 1
	t.Rotation = -90
	t.FontFace = CZCIONKA
	t.TextScaled = true
	t.Text = tekst
	t.TextColor3 = if krytyk then Color3.fromHex("FFE14A") else Color3.new(1, 1, 1)
	t.Visible = false
	local st = obrysUI(t, 3, true)
	t.Parent = warstwaNapisow()
	local w0 = wys or 1.5
	local r0 = if krytyk then 2.6 else 1.7
	dopiszTabliczke(t, czesc, w0, r0, 0.42)
	local tb = tabliczki[#tabliczki]
	t.TextTransparency = 1
	local zycie = if krytyk then 1.25 else 0.95
	return function(tt: number)
		local u = (tt - t0) / zycie
		if u < 0 or u > 1 then
			t.TextTransparency = 1
			st.Transparency = 1
			return
		end
		local wej = Film.wygladzWyjscie(clamp(u / 0.18, 0, 1))
		tb.wys = w0 + 1.1 * Film.wygladzWyjscie(u)
		tb.r = r0 * (0.5 + 0.7 * wej - 0.15 * clamp((u - 0.2) / 0.8, 0, 1))
		local zgas = clamp((u - 0.65) / 0.35, 0, 1)
		t.TextTransparency = zgas
		st.Transparency = zgas
	end
end

local function ustawTabliczki()
	local kam = workspace.CurrentCamera
	local vp = kam.ViewportSize
	local tg = math.tan(math.rad(kam.FieldOfView) / 2)
	for _, tb in tabliczki do
		local poz = tb.czesc.Position + V(0, tb.wys, 0) + (tb.off or Vector3.zero)
		local ekr, przed = kam:WorldToViewportPoint(poz)
		local glab = (poz - kam.CFrame.Position):Dot(kam.CFrame.LookVector)
		if not przed or glab < 0.3 then
			tb.lab.Visible = false
		else
			local px = tb.r * vp.Y / (2 * glab * tg)
			tb.lab.Visible = true
			tb.lab.Position = UDim2.fromOffset(ekr.X, ekr.Y)
			tb.lab.Size = UDim2.fromOffset(px, px * (tb.aspekt or 0.38))
			if tb.obrysy then
				for _, s in tb.obrysy do
					s.Thickness = math.max(1, (s:GetAttribute("Baza") :: number) * px / 150)
				end
			else
				local stroke = tb.lab:FindFirstChildOfClass("UIStroke")
				if stroke then
					stroke.Thickness = math.clamp(px / 40, 1.5, 6)
				end
			end
		end
	end
end

-- ===== kot =====
-- kot w zestawie zbroi z gry (moduł zakładania gry StrojeKotaSiatki); k.gora = szczyt głowy z hełmem nad środkiem głowy
local function kot(poz: Vector3, patrz: Vector3, zestaw: string?): any
	local k = A.nowy("Kot")
	k:ustaw(poz, patrz)
	local glowa = k:czesc("Head") :: BasePart
	k.gora = glowa.Size.Y / 2
	if zestaw ~= "brak" then
		for _, id in ZESTAWY[zestaw or "podworkowy"] do
			for _, p in S.zaloz(k.model, id, k.model:GetScale()) do
				p.CanQuery = false
				if string.find(id, "helm", 1, true) then
					k.gora = math.max(k.gora, p.Position.Y + p.Size.Y / 2 - glowa.Position.Y)
				end
			end
		end
	end
	return k
end

-- oddech i ogon (warstwa na wierzch każdej pozy kota)
local function zycieKota(t: number, ogon: number?): any
	local o = ogon or 1
	return {
		UpperTorso = { sin(t * 2.4) * 1.2, 0, 0 },
		Tail = { 0, sin(t * 2.6) * 22 * o, sin(t * 1.3) * 6 * o },
		TailTip = { 0, sin(t * 2.6 - 0.9) * 28 * o, 0 },
	}
end

-- cykl biegu kota; f = faza (cykle), sila 0..1
local function biegKota(f: number, sila: number?): any
	local s = sila or 1
	local w = f * math.pi * 2
	return {
		LowerTorso = { 0, sin(w) * 8 * s, 0, abs(sin(w)) * 0.28 * s },
		UpperTorso = { -14 * s, -sin(w) * 10 * s, 0 },
		Head = { 10 * s, sin(w) * 6 * s, 0 },
		LeftUpperLeg = { sin(w) * 50 * s, 0, 0 },
		RightUpperLeg = { -sin(w) * 50 * s, 0, 0 },
		LeftLowerLeg = { (-35 - 30 * sin(w + 1.2)) * s, 0, 0 },
		RightLowerLeg = { (-35 + 30 * sin(w + 1.2)) * s, 0, 0 },
		LeftUpperArm = { -sin(w) * 45 * s, 0, -8 * s },
		RightUpperArm = { sin(w) * 45 * s, 0, 8 * s },
		LeftLowerArm = { 40 * s, 0, 0 },
		RightLowerArm = { 40 * s, 0, 0 },
		Tail = { 25 * s, sin(w) * 15 * s, 0 },
	}
end

-- ===== NPC =====
-- śpiący: chowa oczy i blaski, w ich miejscu ciemna kreska (zamknięta powieka) przyspawana do głowy
local function zamknijOczy(a: any)
	local glowa = a:czesc("Head")
	for _, d in a.model:GetDescendants() do
		if d:IsA("BasePart") and (string.sub(d.Name, 1, 3) == "Oko" or string.sub(d.Name, 1, 5) == "Blysk"
			or string.sub(d.Name, 1, 7) == "Zrenica" or string.sub(d.Name, 1, 4) == "Teczowka") then
			d.Transparency = 1
			if d.Name == "Oko L" or d.Name == "Oko P" then
				local k = Instance.new("Part")
				k.Name = "Powieka"
				k.Anchored = false
				k.Massless = true
				k.CanCollide = false
				k.CanQuery = false
				k.CanTouch = false
				k.Color = Color3.fromHex("2B1B14")
				k.Material = Enum.Material.SmoothPlastic
				k.Size = V(d.Size.X * 1.15, math.min(d.Size.Y, 0.09), d.Size.Z + 0.02)
				k.CFrame = d.CFrame * CF(0, -d.Size.Y * 0.12, 0)
				local w = Instance.new("WeldConstraint")
				w.Part0 = glowa
				w.Part1 = k
				w.Parent = k
				k.Parent = a.model
			end
		end
	end
end

-- trzy litery „Z” unoszą się znad głowy po kolei; zwraca funkcję klatki (t)
local function zetki(glowa: BasePart, wys: number, bok: Vector3, rozmiar: number?)
	local r = rozmiar or 1.0
	local litery = {}
	for i = 1, 3 do
		local t = tabliczka(glowa, "Z", Color3.fromRGB(235, 240, 255), wys, r)
		t.TextTransparency = 1
		litery[i] = { t = t, tb = tabliczki[#tabliczki] }
	end
	return function(czas: number)
		for i, l in litery do
			local u = ((czas / 1.4) + (i - 1) / 3) % 1
			l.tb.wys = wys + u * 2.2 * r
			l.tb.off = bok * (0.3 + u * 1.2) * r + V(0, 0, 0)
			l.tb.r = r * (0.55 + 0.6 * u)
			l.t.TextTransparency = if u < 0.15 then 1 - u / 0.15 elseif u > 0.75 then (u - 0.75) / 0.25 else 0
		end
	end
end

-- wysokość stawu (staw = motor z Part1 `czesc`) nad ziemią, w pozie spoczynkowej, po ustawieniu aktora
local function stawY(a: any, czesc: string): number
	local s = a.stawy[czesc] :: Motor6D
	local cfStawu = s.Part0.CFrame * s.C0
	return cfStawu.Position.Y - (a.korzen.Position.Y - a.wys)
end

-- sadza NPC: biodra na wysokości kolan (stopy na ziemi), uda poziomo; `poz` = punkt pod biodrami
local function posadz(a: any, poz: Vector3, patrz: Vector3)
	a:ustaw(poz, patrz)
	local biodro = stawY(a, "LeftUpperLeg")
	local kolano = stawY(a, "LeftLowerLeg")
	a:ustaw(poz, patrz, kolano - biodro)
	return biodro - kolano -- długość uda
end

local SIAD = {
	LeftUpperLeg = { 90, 0, -4 },
	RightUpperLeg = { 90, 0, 4 },
	LeftLowerLeg = { -90, 0, 0 },
	RightLowerLeg = { -90, 0, 0 },
	LeftFoot = { 0, 0, 0 },
	RightFoot = { 0, 0, 0 },
}

-- przesuwa wszystkie spawy części o nazwie zaczynającej się od `prefiks` (korona na oczy, kapelusz z oddechem)
local function spawyCzesci(m: Model, prefiks: string): { { w: JointInstance, c0: CFrame } }
	local lista = {}
	for _, d in m:GetDescendants() do
		if d:IsA("JointInstance") and not d:IsA("Motor6D") and d.Part1 and string.sub(d.Part1.Name, 1, #prefiks) == prefiks then
			table.insert(lista, { w = d, c0 = d.C0 })
		elseif d:IsA("JointInstance") and not d:IsA("Motor6D") and d.Part0 and string.sub(d.Part0.Name, 1, #prefiks) == prefiks then
			table.insert(lista, { w = d, c0 = d.C0, odwr = true })
		end
	end
	return lista
end

local function przesunSpawy(lista: any, cf: CFrame)
	for _, s in lista do
		if s.odwr then
			s.w.C0 = s.c0 * cf:Inverse()
		else
			s.w.C0 = s.c0 * cf
		end
	end
end

local function chrapanie(t: number, okres: number): number -- 0..1, wdech powoli, wydech szybciej
	local u = (t / okres) % 1
	return if u < 0.65 then g(u / 0.65) else 1 - g((u - 0.65) / 0.35)
end

-- król śpi na tronie, korona na oczach
local function krolNaTronie(): (any, (number) -> ())
	local tron = plany().A.Tron
	local cfT = CFrame.lookAt(P.tron, P.tron + V(-1, 0, 0.55))
	local k = A.nowy("Krol")
	posadz(k, (cfT * CF(0, 0, 0.55)).Position, (cfT * CF(0, 0, -5)).Position)
	local korona = spawyCzesci(k.model, "Korona")
	przesunSpawy(korona, CF(0.05, -0.62, -0.32) * ANG(rad(-14), 0, rad(9)))
	zamknijOczy(k)
	local z = zetki(k:czesc("Head"), 0.4, (cfT * CF(-1, 0, 0)).Position - cfT.Position, 0.9)
	local _ = tron
	return k, function(t: number)
		z(t)
		local c = chrapanie(t, 1.6)
		k:poza(A.dodaj(SIAD, {
			UpperTorso = { -6 + c * 3, 0, 4 },
			Head = { -28 + c * 5, 6, 10 },
			LeftUpperArm = { 18, 0, -12 },
			RightUpperArm = { 18, 0, 12 },
			LeftLowerArm = { 38, 0, 0 },
			RightLowerArm = { 38, 0, 0 },
		}))
	end
end

-- stołek pod NPC (klocki na scenie)
local function stolek(poz: Vector3, wys: number)
	local m = model("Stolek")
	blok(m, "Siedzisko", V(1.8, 0.3, 1.8), CF(poz + V(0, wys - 0.15, 0)), "8A5A2B", Enum.Material.Wood)
	for _, d in { V(0.6, 0, 0.6), V(-0.6, 0, 0.6), V(0.6, 0, -0.6), V(-0.6, 0, -0.6) } do
		blok(m, "Noga", V(0.25, wys - 0.3, 0.25), CF(poz + d + V(0, (wys - 0.3) / 2, 0)), "6B4220", Enum.Material.Wood)
	end
end

-- kowal śpi z policzkiem na kowadle (siedzi na stołku po stronie −X świata kowadła)
local function kowalPrzyKowadle(): (any, (number, number?) -> ())
	local kp = P.kowadlo
	local k = A.nowy("Kowal")
	local poz = kp + V(2.95, 0, 0)
	posadz(k, poz, kp)
	stolek(poz, stawY(k, "LeftLowerLeg") - 0.28)
	zamknijOczy(k)
	local z = zetki(k:czesc("Head"), 1.0, V(0.3, 0, 1), 0.9)
	return k, function(t: number, podskok: number?)
		z(t + 0.5)
		local c = chrapanie(t, 1.25)
		k:poza(A.dodaj(SIAD, {
			UpperTorso = { -38 + c * 2.5, 0, 0 },
			Head = { 10, 25, 38, (podskok or 0) * 0.35 },
			LeftUpperArm = { 75, 0, 12 },
			RightUpperArm = { 75, 0, -12 },
			LeftLowerArm = { 60, 0, 0 },
			RightLowerArm = { 60, 0, 0 },
		}))
	end
end

-- mag śpi z twarzą w księdze na pulpicie, kapelusz unosi się z oddechem
local function magNadKsiega(): (any, (number) -> ())
	local pp = P.pulpit
	local kier = (CFrame.lookAt(pp, pp + V(1, 0, -0.35))).LookVector
	local m = A.nowy("Mag")
	local poz = pp + kier * 2.55
	posadz(m, poz, pp)
	stolek(poz, stawY(m, "LeftLowerLeg") - 0.28)
	local kapelusz = spawyCzesci(m.model, "Kapelusz")
	zamknijOczy(m)
	local z = zetki(m:czesc("Head"), 1.3, V(0.2, 0, -1), 1.0)
	return m, function(t: number)
		z(t + 0.9)
		local c = chrapanie(t, 1.5)
		przesunSpawy(kapelusz, CF(0, c * 0.32, 0) * ANG(rad(-c * 6), 0, 0))
		m:poza(A.dodaj(SIAD, {
			UpperTorso = { -50 + c * 3, 0, 0 },
			Head = { -12, 0, 0 },
			LeftUpperArm = { 62, 0, -14 },
			RightUpperArm = { 62, 0, 14 },
			LeftLowerArm = { 50, 0, 0 },
			RightLowerArm = { 50, 0, 0 },
		}))
	end
end

-- ===== brama A (plany): wrota, łańcuchy, kłódka =====
local function bramaA()
	return plany().A.Brama
end

local function zapamietaj(brama: Folder): any
	local s = {}
	for _, n in { "SkrzydloL", "SkrzydloP" } do
		local m = brama:FindFirstChild(n) :: Model
		if m then
			s[n] = m:GetPivot()
		end
	end
	for _, n in { "LancuchA", "LancuchB" } do
		local m = brama:FindFirstChild(n) :: Model
		if m then
			s[n] = m:GetPivot()
		end
	end
	local k = brama:FindFirstChild("Klodka") :: BasePart
	if k then
		s.Klodka = k.CFrame
	end
	return s
end

local stanBram: { [Instance]: any } = {}
local function stan(brama: Folder): any
	local s = stanBram[brama]
	if not s then
		s = zapamietaj(brama)
		stanBram[brama] = s
	end
	return s
end

local function przywroc(brama: Folder)
	local s = stan(brama)
	for n, cf in s do
		local x = brama:FindFirstChild(n)
		if x and x:IsA("Model") then
			x:PivotTo(cf)
			for _, d in x:GetDescendants() do
				if d:IsA("BasePart") and d.Name ~= "Zawias" then
					d.Transparency = 0
				end
			end
		elseif x and x:IsA("BasePart") then
			x.CFrame = cf
			x.Transparency = 0
		end
	end
	return s
end

-- otwarcie: u = 0..1 (skrzydła do środka bramy, ok. 100°)
local function otworz(brama: Folder, u: number)
	local s = stan(brama)
	local srodek = (s.SkrzydloL.Position + s.SkrzydloP.Position) / 2
	local glab = (s.Klodka.Position - srodek) -- wektor w stronę widza (kłódka wisi z przodu); wrota idą w tę stronę
	glab = V(glab.X, 0, glab.Z).Unit
	for _, n in { "SkrzydloL", "SkrzydloP" } do
		local m = brama[n] :: Model
		local zaw = s[n] :: CFrame
		local kat = rad(80) * g(u)
		-- znak obrotu tak, żeby wolny koniec szedł od widza
		local wrota = m:FindFirstChild("Wrota") :: BasePart
		local lok = zaw:ToObjectSpace(wrota.CFrame)
		local function test(k: number): number
			local cf = zaw * ANG(0, k, 0) * lok
			return (cf.Position - srodek):Dot(glab)
		end
		local znak = if test(0.5) > test(-0.5) then 1 else -1
		m:PivotTo(zaw * ANG(0, znak * kat, 0))
	end
end

-- łańcuchy i kłódka spadają (u = czas od zrzutu w s)
local function zrzucLancuchy(brama: Folder, dt: number)
	local s = stan(brama)
	for i, n in { "LancuchA", "LancuchB" } do
		local m = brama[n] :: Model
		local spad = 0.5 * 40 * dt * dt
		local cf = s[n] :: CFrame
		m:PivotTo(CF(0, -math.min(spad, 12), 0) * cf * ANG(0, 0, rad((i == 1 and 1 or -1) * dt * 40)))
		if spad > 11 then
			for _, d in m:GetDescendants() do
				if d:IsA("BasePart") then
					d.Transparency = 1
				end
			end
		end
	end
end

-- ===== potwory z gry (klockowe, D-296) grające klipami gry =====
-- Szablony: ReplicatedStorage.FilmAktorzy.<klucz> (Workspace/TestWalki2/Aktorzy z miejsca gry), klipy: moduły
-- FilmZapowiedz.DaneAktorow.<klucz> z swiat/test_walki2/zbuduj.py. Odtwarzacz gry Klipy w trybie ręcznym:
-- p.klipy:poza(klip, czas) ustawia pozę klipu na daną chwilę (zegar filmu, także w zwolnieniu).
local POTWORY = {
	lesny_slime = { nazwa = "Forest Slime" },
	muchomornik = { nazwa = "Shroomling" },
	cierniowy_wilk = { nazwa = "Thorn Wolf" },
	lesny_troll = { nazwa = "Forest Troll" },
	straznik_lasu = { nazwa = "Grove Guardian", ranga = "boss" },
}
local function potwor(klucz: string, poz: Vector3, patrz: Vector3): any
	local wzor = RS.FilmAktorzy:FindFirstChild(klucz) :: Model
	local hrpW = wzor:FindFirstChild("HumanoidRootPart") :: BasePart
	-- spód i czubek z widocznych brył szablonu (poza spoczynkowa) względem korzenia
	local dol, gora = math.huge, -math.huge
	for _, d in wzor:GetDescendants() do
		if d:IsA("BasePart") and d ~= hrpW and d.Transparency < 1 then
			local h = (math.abs(d.CFrame.UpVector.Y) * d.Size.Y + math.abs(d.CFrame.RightVector.Y) * d.Size.X
				+ math.abs(d.CFrame.LookVector.Y) * d.Size.Z) / 2
			dol = math.min(dol, d.Position.Y - h - hrpW.Position.Y)
			gora = math.max(gora, d.Position.Y + h - hrpW.Position.Y)
		end
	end
	local m = wzor:Clone()
	local hrp = m:FindFirstChild("HumanoidRootPart") :: BasePart
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = d == hrp
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
			if d ~= hrp then
				d.Massless = true
			end
		elseif d:IsA("LuaSourceContainer") or d:IsA("Humanoid") or d:IsA("AnimationController") then
			d:Destroy()
		end
	end
	local off = -dol
	local cf = CFrame.lookAt(poz + V(0, off, 0), V(patrz.X, poz.Y + off, patrz.Z))
	hrp.CFrame = cf
	m.Parent = A.scena()
	local kl = Klipy.nowy(m, require(F.DaneAktorow:FindFirstChild(klucz) :: ModuleScript), { reczny = true })
	kl:poza("idle", 0)
	return { model = m, hrp = hrp, klipy = kl, cf0 = cf, wys = gora - dol, nadKorzeniem = gora, klucz = klucz,
		dl = function(n: string): number
			return kl:dlugoscKlipu(n) or 1
		end }
end

-- tabliczka nad potworem (nazwa z gry, poziom, ranga); czerwona = poziom groźny dla bohatera
local function tabliczkaPotwora(p: any, poziom: number, czerwona: boolean?, szer: number?): Frame
	local d = POTWORY[p.klucz]
	return plakietka(p.hrp, d.nazwa, poziom, d.ranga, p.nadKorzeniem + 0.9, szer or 3.4, czerwona)
end

-- klip w pętli od chwili t
local function petla(p: any, klip: string, t: number, tempo: number?)
	local dl = p.dl(klip)
	p.klipy:poza(klip, (t * (tempo or 1)) % dl)
end

-- trafienie: klip „trafienie” gry (u = czas od ciosu w s) i odrzut korzenia wzdłuż kier; po upadek = klip „upadek”
local function trafiony(p: any, u: number, kier: Vector3, upadek: boolean?, sila: number?)
	if u <= 0 then
		p.hrp.CFrame = p.cf0
		petla(p, "idle", 0.5 + u)
		return
	end
	local s = sila or 1
	local o = Film.wygladzWyjscie(clamp(u / 0.35, 0, 1))
	local skok = sin(clamp(u / 0.35, 0, 1) * math.pi) * 0.6 * s
	p.hrp.CFrame = CF(kier * o * 2.2 * s + V(0, skok, 0)) * p.cf0
	if upadek then
		p.klipy:poza("upadek", math.min(u * 1.4, p.dl("upadek")))
	else
		p.klipy:poza("trafienie", math.min(u, p.dl("trafienie")))
	end
end

-- błysk trafienia w kolorach ciosu gry (Efekty3D: #FFE14A, #FF7A1F, iskry #FFD23F/#FF8A1F/#E8364F)
local KOLOR_CIOSU = { Color3.fromHex("FFD23F"), Color3.fromHex("FF8A1F"), Color3.fromHex("E8364F") }

-- ===== ujęcia =====
local zrob: { [number]: () -> any } = {}

-- 1 · 0,0–3,0 · plac o świcie, kot tyłem z kluczem przed zamkniętą bramą
zrob[1] = function()
	local brama = bramaA()
	przywroc(brama)
	local k = kot(P.kot1, P.kot1 + V(10, 0, 0))
	local klucz = A.rekwizyt("klucz_las", U.skalaKlucza)
	k:przypnij(klucz, "RightHand", U.chwytKlucza1)
	local glint = blysk(Vector3.zero, 0.9, "FFF2B0")
	local _, kow = kowalPrzyKowadle()
	local _, krol = krolNaTronie()
	local _, mag = magNadKsiega()
	local s = przywroc(brama)
	return {
		czas = 3.0,
		gladko = true,
		kamera = {
			{ t = 0, poz = V(48.6, 401.0, 4801.6), cel = V(64, 404.4, 4800), fov = 40 },
			{ t = 1.5, poz = V(50.8, 401.4, 4801.2), cel = V(64, 404.8, 4800), fov = 38 },
			{ t = 3.0, poz = V(52.8, 402.0, 4800.9), cel = V(64, 405.2, 4800), fov = 36 },
		},
		klatka = function(t: number)
			k:poza(A.dodaj(zycieKota(t), {
				RightUpperArm = { 38, 0, 24 },
				RightLowerArm = { 58, 0, 0 },
				RightHand = { 0, 0, 0 },
				LeftUpperArm = { 4, 0, -6 },
				Head = { 8 + sin(t * 1.1) * 2, -6, 0 },
			}))
			kow(t)
			krol(t)
			mag(t)
			-- łańcuch drga w 1,5 s
			local d = przedz(t, 1.5, 2.1)
			if d > 0 and d < 1 then
				local a = sin(d * 40) * (1 - d) * 0.6
				brama.LancuchA:PivotTo(s.LancuchA * ANG(0, 0, rad(a)))
				brama.LancuchB:PivotTo(s.LancuchB * ANG(0, 0, rad(-a)))
				brama.Klodka.CFrame = s.Klodka * ANG(0, 0, rad(a * 4))
			end
			-- błysk na kluczu w 2,3 s
			local kp = klucz:GetPivot().Position
			glint(przedz(t, 2.3, 2.75))
			local bl = A.scena():FindFirstChild("Blysk") :: BasePart?
			if bl then
				bl.CFrame = CF(kp + V(0, 0.7, 0))
			end
		end,
	}
end

-- 2 · 3,0–3,67 · król śpi na tronie
zrob[2] = function()
	local k, krol = krolNaTronie()
	local cfT = CFrame.lookAt(P.tron, P.tron + V(-1, 0, 0.55))
	local glowa = k:czesc("Head").Position
	local przod = (cfT * CF(0.6, 0, -6.2)).Position
	return {
		czas = 0.67,
		kamera = {
			{ t = 0, poz = V(przod.X, glowa.Y - 0.4, przod.Z), cel = glowa - V(0, 0.35, 0), fov = 38 },
			{ t = 0.67, poz = V(przod.X, glowa.Y - 0.3, przod.Z) + (glowa - przod).Unit * 0.5, cel = glowa - V(0, 0.3, 0), fov = 37 },
		},
		klatka = function(t: number)
			krol(t + 0.4)
		end,
	}
end

-- 3 · 3,67–4,33 · kowal chrapie z policzkiem na kowadle
zrob[3] = function()
	local k, kow = kowalPrzyKowadle()
	local glowa = k:czesc("Head").Position
	local kp = P.kowadlo
	return {
		czas = 0.66,
		kamera = {
			{ t = 0, poz = kp + V(-0.6, 3.5, 6.6), cel = kp + V(1.7, 2.6, 0), fov = 44 },
			{ t = 0.66, poz = kp + V(-0.45, 3.45, 6.1), cel = kp + V(1.7, 2.6, 0), fov = 43 },
		},
		klatka = function(t: number)
			kow(t + 0.2)
		end,
		_ = glowa,
	}
end

-- 4 · 4,33–5,0 · mag śpi z twarzą w księdze; ostatnie klatki szarpnięcie w bok
zrob[4] = function()
	local m, mag = magNadKsiega()
	local pp = P.pulpit
	local kier = (CFrame.lookAt(pp, pp + V(1, 0, -0.35))).LookVector
	local bok = kier:Cross(V(0, 1, 0))
	local cel = pp + V(0, 3.7, 0) + kier * 1.1
	local poz = cel + bok * 5.2 - kier * 1.8 + V(0, 0.9, 0)
	local _ = m
	return {
		czas = 0.67,
		kamera = {
			{ t = 0, poz = poz, cel = cel, fov = 38 },
			{ t = 0.53, poz = poz + bok * -0.3, cel = cel, fov = 37 },
			{ t = 0.67, poz = poz + bok * -0.6, cel = cel + bok * 7 + kier * 3, fov = 37 },
		},
		klatka = function(t: number)
			mag(t + 0.5)
		end,
	}
end

-- poza stawu jako obrót o `kat` stopni wokół osi `os` (układ stawu) → { rx, ry, rz } dla Aktor:poza
local function obrotDloni(os: Vector3, kat: number): { number }
	local rx, ry, rz = CFrame.fromAxisAngle(os.Unit, rad(kat)):ToEulerAnglesXYZ()
	return { math.deg(rx), math.deg(ry), math.deg(rz) }
end

-- 5 · 5,0–6,0 · łapa wkłada klucz w kłódkę, obrót, kłódka odskakuje (5,9)
zrob[5] = function()
	local brama = bramaA()
	local s = przywroc(brama)
	local kl = s.Klodka :: CFrame
	local dziurka = V(kl.Position.X - 0.55, kl.Position.Y - 0.45, kl.Position.Z)
	local k = kot(V(dziurka.X - 1.95, P.ziemiaMiasta, 4800 - 0.86), V(dziurka.X + 5, P.ziemiaMiasta, 4800 - 0.86))
	local klucz = A.rekwizyt("klucz_las", U.skalaKlucza)
	lvKota(k:czesc("Head"), 1, k.gora + 0.75)
	local osObrotu = V(0, 1, 0) -- oś obrotu klucza w układzie stawu nadgarstka (kalibracja niżej)
	local function poza(t: number)
		local w = g(przedz(t, 0.0, 0.35)) -- wsunięcie
		local obr = g(przedz(t, 0.45, 0.75)) -- obrót klucza
		local cof = g(przedz(t, 0.9, 1.0))
		k:poza(A.dodaj(zycieKota(t, 0.6), {
			RightUpperArm = { 70 + 20 * w - 15 * cof, 0, 4 },
			RightLowerArm = { 10 - 10 * w, 0, 0 },
			RightHand = obrotDloni(osObrotu, 90 * obr),
			UpperTorso = { -6 * w, -8, 0 },
			Head = { 12, -4, 0 },
		}))
	end
	-- chwyt liczony z pozy pełnego wsunięcia (0,4 s): trzon klucza poziomo wzdłuż +X, pióro (koniec −Y siatki)
	-- w dziurce kłódki, uchwyt w łapie — klucz z gry ma inne proporcje niż dawny zastępczy
	poza(0.4)
	task.wait()
	task.wait()
	do
		local reka = k:czesc("RightHand") :: BasePart
		local siatka = (klucz.PrimaryPart or klucz:FindFirstChildWhichIsA("BasePart", true)) :: BasePart
		local cel = CFrame.fromMatrix(dziurka - V(siatka.Size.Y / 2 - 0.05, 0, 0), V(0, 0, 1), V(-1, 0, 0))
		local off = klucz:GetPivot():ToObjectSpace(siatka.CFrame)
		k:przypnij(klucz, "RightHand", reka.CFrame:ToObjectSpace(cel * off:Inverse()))
		local staw = reka:FindFirstChildOfClass("Motor6D") :: Motor6D
		osObrotu = staw.C1:VectorToObjectSpace(reka.CFrame:VectorToObjectSpace(V(1, 0, 0)))
	end
	return {
		czas = 1.0,
		kamera = {
			{ t = 0, poz = dziurka + V(-1.9, 0.35, 3.6), cel = dziurka + V(-0.5, 0.1, 0), fov = 36 },
			{ t = 1.0, poz = dziurka + V(-1.6, 0.4, 3.1), cel = dziurka + V(-0.4, 0.2, 0), fov = 34 },
		},
		klatka = function(t: number)
			local obr = g(przedz(t, 0.45, 0.75))
			poza(t)
			-- kłódka: drgnięcie przy obrocie, odskok w 0,9 s
			local u = t - 0.9
			if u > 0 then
				local h = 2.2 * u - 0.5 * 30 * u * u
				brama.Klodka.CFrame = CF(V(-1.6 * u, h, 0.6 * u)) * kl * ANG(rad(-160 * u), 0, rad(90 * u))
			else
				local d = obr * (1 - obr) * 4
				brama.Klodka.CFrame = kl * ANG(0, 0, rad(sin(t * 60) * 3 * d))
			end
		end,
		wstrzasy = { { 0.9, 0.05, 0.15 } },
	}
end

-- 6 · 6,0–7,0 · łańcuchy spadają, brama się rozwiera, światło i Las; kot wbiega
zrob[6] = function()
	local brama = bramaA()
	przywroc(brama)
	brama.Klodka.Transparency = 1
	local start = V(60.2, P.ziemiaMiasta, 4800)
	local k = kot(start, start + V(10, 0, 0))
	local swiatlo = blok(A.scena(), "SwiatloZaBrama", V(1, 1, 1), CF(76, 406, 4800), "FFFFFF")
	swiatlo.Transparency = 1
	local l = Instance.new("PointLight")
	l.Color = Color3.fromRGB(255, 214, 150)
	l.Range = 45
	l.Brightness = 0
	l.Shadows = true
	l.Parent = swiatlo
	return {
		czas = 1.0,
		gladko = true,
		kamera = {
			-- kamera daleko za kotem (w zbroi zasłaniał kadr z bliska): kot nisko w kadrze, brama i światło nad nim
			{ t = 0, poz = V(52.0, 402.6, 4800.9), cel = V(68, 404.5, 4800), fov = 46 },
			{ t = 0.5, poz = V(53.2, 402.7, 4800.8), cel = V(70, 404.4, 4800), fov = 47 },
			{ t = 1.0, poz = V(55.6, 402.9, 4800.5), cel = V(74, 404.2, 4800), fov = 50 },
		},
		klatka = function(t: number)
			zrzucLancuchy(brama, math.max(0, t))
			otworz(brama, przedz(t, 0.05, 0.6))
			l.Brightness = 3.5 * g(przedz(t, 0.1, 0.6))
			local bieg = przedz(t, 0.3, 1.0)
			local x = start.X + 3.7 * (bieg ^ 1.3)
			k:ustaw(V(x, P.ziemiaMiasta, 4800), V(x + 10, P.ziemiaMiasta, 4800))
			if t < 0.3 then
				k:poza(A.dodaj(zycieKota(t), { Head = { 6, 0, 0 }, UpperTorso = { -4 * g(t / 0.3), 0, 0 } }))
			else
				k:poza(biegKota((t - 0.3) * 2.6, g(przedz(t, 0.3, 0.45))))
			end
		end,
		wstrzasy = { { 0.0, 0.08, 0.35 } },
	}
end

-- wspólne dla walk w lesie: kot z mieczem, cios w chwili `tc`
local function ciosKota(k: any, t: number, tc: number, kierunek: number?): ()
	local zam = g(przedz(t, tc - 0.32, tc - 0.06))
	local cios = g(przedz(t, tc - 0.06, tc + 0.04))
	local pow = g(przedz(t, tc + 0.15, tc + 0.6))
	local d = kierunek or 1
	k:poza(A.dodaj(zycieKota(t, 0.5), {
		RightUpperArm = { 20 + 140 * zam - 120 * cios - 0 * pow, 0, 20 + 15 * zam - 55 * cios + 20 * pow },
		RightLowerArm = { 30 + 10 * zam - 20 * cios, 0, 0 },
		RightHand = { -10 - 50 * cios + 40 * pow, 0, 0 },
		UpperTorso = { -6 + 8 * zam - 14 * cios + 8 * pow, (20 * zam - 45 * cios + 25 * pow) * d, 0 },
		LowerTorso = { 0, (10 * zam - 20 * cios + 10 * pow) * d, 0, -0.15 * cios },
		LeftUpperArm = { 10 - 20 * cios, 0, -20 - 25 * cios },
		LeftUpperLeg = { 25 * cios, 0, -6 },
		RightUpperLeg = { -20 * cios, 0, 6 },
		LeftLowerLeg = { -25 * cios, 0, 0 },
		Head = { 4, (-10 * zam + 15 * cios) * d, 0 },
	}))
end

-- 7 · 7,0–8,0 · polana: cięcie mieczem w leśnego potwora, błysk trafienia (7,8)
zrob[7] = function()
	local w = P.walka
	local k = kot(w + V(-2.6, 0, 0), w + V(5, 0, 2.2))
	bron(k, "kot_rycerz_podworkowy_miecz")
	lvKota(k:czesc("Head"), 2, k.gora + 0.75)
	local slime = potwor("lesny_slime", w + V(1.4, 0, 0), w + V(-5, 0, 4.0))
	tabliczkaPotwora(slime, 1)
	local dmg = liczba(punkt(w + V(0.2, 0, 1.0)), "12", 0.8, false, 2.2)
	local bl = blysk(w + V(0.2, 1.6, 0), 1.8, "FFF0A0")
	local isk = iskry(w + V(0.2, 1.6, 0), KOLOR_CIOSU[1], 18)
	return {
		czas = 1.0,
		kamera = {
			{ t = 0, poz = w + V(-0.7, 2.6, 10.2), cel = w + V(-0.6, 2.0, 0), fov = 46 },
			{ t = 0.8, poz = w + V(-0.6, 2.5, 9.2), cel = w + V(-0.5, 1.9, 0), fov = 45 },
			{ t = 1.0, poz = w + V(-0.55, 2.5, 9.0), cel = w + V(-0.45, 1.9, 0), fov = 45 },
		},
		klatka = function(t: number)
			ciosKota(k, t, 0.8)
			trafiony(slime, t - 0.8, V(1, 0, 0), false, 0.6)
			dmg(t)
			bl((t - 0.8) / 0.2)
		end,
		zdarzenia = { { t = 0.8, fn = function() isk:Emit(40) end } },
		wstrzasy = { { 0.8, 0.22, 0.25 } },
	}
end

-- 8 · 8,0–9,0 · jajko pęka (8,05–8,65), pet wyskakuje i ląduje kotu na głowie (8,7–8,95)
zrob[8] = function()
	local gz = P.gniazdo
	local k = kot(gz + V(0, 0, 3.1), gz)
	lvKota(k:czesc("Head"), 4, k.gora + 0.75)
	-- jajko leśne z gry (Workspace/JajkoKorowePodglad): gniazdo, liście, całe jajko „Egg” i skorupki do pęknięcia
	-- (ShellBottom, ShellTopLeft, ShellTopRight) — pękanie jak w scenie wyklucia gry (src/client/WyklucieCandy.luau)
	local jm = A.rekwizyt("jajko_las", U.skalaJajka)
	do
		local cfb, rb = jm:GetBoundingBox()
		local piv = jm:GetPivot()
		jm:PivotTo(CF(gz.X, gz.Y + (piv.Y - (cfb.Y - rb.Y / 2)), gz.Z) * piv.Rotation * ANG(0, rad(U.obrotJajka), 0))
	end
	local jajko = jm:FindFirstChild("Egg") :: BasePart
	local skorupy = {} :: { [string]: { c: BasePart, cf: CFrame } }
	for _, n in { "ShellBottom", "ShellTopLeft", "ShellTopRight" } do
		local c = jm:FindFirstChild(n) :: BasePart
		skorupy[n] = { c = c, cf = c.CFrame }
		c.Transparency = 1
	end
	local cfJaja = jajko.CFrame
	local dnoJaja = cfJaja.Position - V(0, jajko.Size.Y / 2, 0)
	local srodekJaja = cfJaja.Position
	local pet = A.nowy("Pet")
	pet.model:ScaleTo(0.55)
	pet.wys *= 0.55
	pet:ustaw(gz, gz + V(0, 0, 3))
	local bl = blysk(srodekJaja, 1.5, "BFFBF2")
	local isk = iskry(srodekJaja, Color3.fromHex("7FF5E6"), 10)
	local glowa = k:czesc("Head")
	return {
		czas = 1.0,
		kamera = {
			{ t = 0, poz = gz + V(0.4, 1.7, -6.0), cel = gz + V(0, 1.3, 0), fov = 40 },
			{ t = 0.6, poz = gz + V(0.3, 1.6, -4.6), cel = gz + V(0, 1.4, 0), fov = 38 },
			{ t = 0.75, poz = gz + V(0.3, 2.0, -5.6), cel = gz + V(0, 2.4, 1.4), fov = 44 },
			{ t = 1.0, poz = gz + V(0.4, 2.5, -6.8), cel = gz + V(0, 3.2, 2.2), fov = 46 },
		},
		klatka = function(t: number)
			-- kołysanie jajka 0,05–0,6, pęknięcie 0,62
			local kol = przedz(t, 0.05, 0.6)
			local amp = 4 + 14 * kol
			local pek = t >= 0.62
			-- kołysanie wokół dna jajka (jak w grze: przechył w dwóch osiach)
			local wl = if kol > 0 then 1 else 0
			local przechyl = CF(dnoJaja) * ANG(rad(sin(t * 38 + 1) * amp * 0.8 * wl), 0, rad(sin(t * 38) * amp * wl))
				* CF(-dnoJaja)
			if not pek then
				jajko.Transparency = 0
				jajko.CFrame = przechyl * cfJaja
			else
				-- pęknięcie: całe jajko znika, dół skorupy zostaje (odrzut), górne połówki odlatują na boki i spadają
				jajko.Transparency = 1
				local u = t - 0.62
				local sb = skorupy.ShellBottom
				sb.c.Transparency = 0
				sb.c.CFrame = sb.cf * CF(0, -0.12 * math.exp(-u * 9) * cos(u * 26), 0)
				for _, n in { "ShellTopLeft", "ShellTopRight" } do
					local s = skorupy[n]
					local st = if n == "ShellTopLeft" then -1 else 1
					local lot = cfJaja.RightVector * st * 4.2 * u + V(0, 5.5 * u - 0.5 * 26 * u * u, 0)
					s.c.Transparency = 0
					s.c.CFrame = CF(lot) * CF(s.cf.Position) * ANG(0, 0, -st * u * 7) * s.cf.Rotation
				end
			end
			bl((t - 0.62) / 0.25)
			-- pet: wyskok z jajka 0,64 → głowa kota (na hełmie) 0,92
			local ps = przedz(t, 0.64, 0.92)
			local cel = glowa.Position + V(0, k.gora + pet.wys - 0.12, 0)
			if t < 0.64 then
				pet.korzen.CFrame = CF(0, -500, 0)
			else
				local start = gz + V(0, pet.wys, 0)
				local p = start:Lerp(cel, ps) + V(0, sin(ps * math.pi) * 2.6, 0)
				local obrot = CFrame.lookAt(p, p + V(0, 0, -1))
				local sq = if ps >= 1 then 1 - 0.18 * math.max(0, 1 - (t - 0.92) / 0.08) else 1
				pet.korzen.CFrame = obrot * CF(0, pet.wys * (sq - 1), 0)
				pet:poza({
					UchoL = { 0, 0, 30 * sin(t * 30) },
					UchoP = { 0, 0, -30 * sin(t * 30) },
					LapaPrzodL = { -40 * (1 - ps), 0, 0 },
					LapaPrzodP = { -40 * (1 - ps), 0, 0 },
					Ogon = { 0, sin(t * 25) * 30, 0 },
				})
			end
			k:poza(A.dodaj(zycieKota(t), {
				Head = { -18 + 30 * ps, 0, 0 },
				LeftUpperArm = { 20 * przedz(t, 0.62, 0.75), 0, -30 * przedz(t, 0.62, 0.75) },
				RightUpperArm = { 20 * przedz(t, 0.62, 0.75), 0, 30 * przedz(t, 0.62, 0.75) },
				UpperTorso = { -8 + 10 * przedz(t, 0.62, 0.8), 0, 0 },
			}))
		end,
		zdarzenia = { { t = 0.62, fn = function() isk:Emit(30) end } },
		wstrzasy = { { 0.62, 0.06, 0.2 }, { 0.92, 0.04, 0.15 } },
	}
end

-- 9 · 9,0–10,0 · kot sam kuje rozżarzone ostrze; głowa kowala podskakuje przy każdym uderzeniu (9,25 i 9,75)
zrob[9] = function()
	local kp = P.kowadlo
	local blat = kp.Y + 2.53
	local kk, kow = kowalPrzyKowadle()
	local _ = kk
	-- kot jest niższy od kowadła: stoi na skrzynce, żeby kuć na wysokości piersi
	local kx, kz, skrz = U.kot9[1], U.kot9[2], U.kot9[3]
	do
		local s = Instance.new("Part")
		s.Name = "Skrzynka"
		s.Anchored, s.CanCollide, s.CanQuery = true, false, false
		s.Material = Enum.Material.WoodPlanks
		s.Color = Color3.fromRGB(176, 118, 66)
		s.Size = V(1.7, skrz, 1.5)
		s.CFrame = CF(kp + V(kx, skrz / 2, kz))
		s.Parent = A.scena()
		for _, o in { 1, -1 } do
			local l = s:Clone()
			l.Name = "Listwa"
			l.Material = Enum.Material.Wood
			l.Color = Color3.fromRGB(122, 76, 40)
			l.Size = V(1.74, 0.16, 1.54)
			l.CFrame = CF(kp + V(kx, skrz / 2 + o * (skrz / 2 - 0.1), kz))
			l.Parent = A.scena()
		end
	end
	local k = kot(kp + V(kx, skrz, kz), kp + V(kx, skrz, 1))
	lvKota(k:czesc("Head"), 6, k.gora + 0.75)
	-- kuje swoją pierwszą bronią z gry (Rock on a Stick, rodzaj „młot”) — na kowadle rozżarzone Heartwood Blade
	local kamien = bron(k, "kot_rycerz_kamien_na_kijku")
	U._k9, U._kamien9 = k, kamien
	local ostrze = Instance.new("Model")
	ostrze.Name = "Ostrze"
	do
		local h = ((RS.FilmRekwizyty:FindFirstChild("las_legenda_straznik") :: Instance):FindFirstChild("Handle") :: BasePart):Clone()
		for _, x in h:GetDescendants() do
			if x:IsA("JointInstance") or x:IsA("WeldConstraint") or x:IsA("Attachment") then
				x:Destroy()
			end
		end
		h.Parent = ostrze
		ostrze.PrimaryPart = h
		for _, d in ostrze:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored, d.CanCollide, d.CanQuery = true, false, false
			end
		end
		-- leży płasko na blacie, ostrzem w stronę rogu kowadła (−X)
		local _, r = ostrze:GetBoundingBox()
		ostrze:PivotTo(CFrame.fromMatrix(V(kp.X - 1.0, blat + 0.12, kp.Z - 0.05), V(0, 0, -1), V(-1, 0, 0), V(0, 1, 0)))
		local _ = r
		local zar = Instance.new("Highlight")
		zar.FillColor = Color3.fromRGB(255, 140, 40)
		zar.FillTransparency = 0.15
		zar.OutlineTransparency = 1
		zar.DepthMode = Enum.HighlightDepthMode.Occluded
		zar.Parent = ostrze
		ostrze.Parent = A.scena()
	end
	local l = Instance.new("PointLight")
	l.Color = Color3.fromRGB(255, 140, 50)
	l.Range = 10
	l.Brightness = 2.5
	l.Parent = ostrze.PrimaryPart
	-- miejsce uderzenia kamienia (zob. U.poza9)
	local isk = iskry(V(kp.X - 1.4, blat + 0.3, kp.Z + 0.15), nil, 16)
	local bl = blysk(V(kp.X - 1.4, blat + 0.3, kp.Z + 0.15), 0.7, "FFC070")
	local ciosy = { 0.25, 0.75 }
	-- kamera 3/4 z przodu: kot na skrzynce, kamień spada na rozżarzone ostrze
	local b0 = V(kp.X, blat, kp.Z)
	local kpoz, kcel, kfov = U.kam9[1], U.kam9[2], U.kam9[3]
	return {
		czas = 1.0,
		kamera = {
			{ t = 0, poz = b0 + kpoz, cel = b0 + kcel, fov = kfov },
			{ t = 1.0, poz = b0 + kcel + (kpoz - kcel) * 0.9, cel = b0 + kcel, fov = kfov - 1 },
		},
		klatka = function(t: number)
			local ostatni = 0
			for _, c in ciosy do
				if t >= c - 0.3 then
					ostatni = c
				end
			end
			local c = if ostatni == 0 then ciosy[1] else ostatni
			local zam = g(przedz(t, c - 0.3, c - 0.06))
			local uderz = g(przedz(t, c - 0.06, c))
			local odbicie = g(przedz(t, c, c + 0.12)) * (1 - g(przedz(t, c + 0.12, c + 0.3)))
			local S0, Z0, C0 = U.poza9.spocz, U.poza9.zamach, U.poza9.cios
			local function mx(i: number): number
				local a = S0[i] + (Z0[i] - S0[i]) * zam
				return a + (C0[i] - a) * uderz
			end
			k:poza(A.dodaj(zycieKota(t, 0.4), {
				RightUpperArm = { mx(1) + 15 * odbicie, 0, mx(2) },
				RightLowerArm = { mx(3), 0, 0 },
				RightHand = { mx(4), 0, 0 },
				UpperTorso = { -10 - 16 * uderz, -6, 0 },
				Head = { -14, 0, 0 },
				LeftUpperArm = { 30, 0, 10 },
				LeftLowerArm = { 50, 0, 0 },
			}))
			-- podskok głowy kowala po każdym uderzeniu
			local pod = 0
			for _, cc in ciosy do
				local u = (t - cc) / 0.22
				if u > 0 and u < 1 then
					pod = math.max(pod, sin(u * math.pi))
				end
			end
			kow(t + 0.3, pod)
			l.Brightness = 2.5 + 2.5 * odbicie
			local u1 = math.max((t - ciosy[1]) / 0.18, if t >= ciosy[2] then (t - ciosy[2]) / 0.18 else -1)
			bl(u1)
		end,
		zdarzenia = {
			{ t = 0.25, fn = function() isk:Emit(45) end },
			{ t = 0.75, fn = function() isk:Emit(55) end },
		},
		wstrzasy = { { 0.25, 0.06, 0.18 }, { 0.75, 0.07, 0.18 } },
	}
end

-- 10 · 10,0–11,0 · kot unosi nowy miecz, rozbłysk (10,3), nad nim „+1”
zrob[10] = function()
	local kp = P.kowadlo
	local poz = kp + V(-4.5, 0, -4.2)
	local k = kot(poz, poz + V(-6, 0, -1.5), "legenda")
	lvKota(k:czesc("Head"), 8, k.gora + 0.75)
	local m = bron(k, "las_legenda_straznik")
	local czubek = m
	local bl = blysk(Vector3.zero, 1.6, "FFD58A")
	local isk = iskry(poz + V(0, 7, 0), Color3.fromHex("FFD58A"), 9)
	local plus = tabliczka(k:czesc("Head"), "+1", Color3.fromRGB(120, 255, 140), 4.6, 2.6)
	plus.TextTransparency = 1
	local plusT = tabliczki[#tabliczki]
	local kpoz, kcel, kfov = U.kam10[1], U.kam10[2], U.kam10[3]
	return {
		czas = 1.0,
		kamera = {
			{ t = 0, poz = poz + kpoz, cel = poz + kcel + V(0, -0.6, 0), fov = kfov },
			{ t = 1.0, poz = poz + kpoz * 0.93 + V(0, -0.1, 0), cel = poz + kcel + V(0, 0.3, 0), fov = kfov + 2 },
		},
		klatka = function(t: number)
			local u = g(przedz(t, 0.0, 0.28))
			k:poza(A.dodaj(zycieKota(t, 0.6), {
				RightUpperArm = { 30 + (U.ramie10[1] - 30) * u, 0, 10 + (U.ramie10[2] - 10) * u },
				RightLowerArm = { 40 - 40 * u, 0, 0 },
				RightHand = { -10 + (U.reka10 + 10) * u, U.reka10y * u, 0 },
				Head = { 8 + 22 * u, 0, 0 },
				UpperTorso = { 4 * u, 0, 0 },
				LeftUpperArm = { 0, 0, -10 - 20 * u },
			}))
			if czubek then
				local bb = A.scena():FindFirstChild("Blysk") :: BasePart?
				if bb then
					bb.CFrame = czubek.CFrame * CF(0, czubek.Size.Y * 0.42, 0)
				end
			end
			bl((t - 0.3) / 0.3)
			local pu = przedz(t, 0.32, 0.5)
			plus.TextTransparency = 1 - pu
			plusT.wys = 4.2 + 0.8 * Film.wygladzWyjscie(przedz(t, 0.32, 1.0))
			plusT.r = 2.6 * (0.6 + 0.4 * Film.wygladzWyjscie(pu))
		end,
		zdarzenia = { { t = 0.3, fn = function() isk:Emit(40) end } },
		wstrzasy = { { 0.3, 0.05, 0.2 } },
	}
end

-- 11 · 11,0–12,0 · trzy ciosy po 0,33 s w trzy potwory, pet kibicuje; każde cięcie bliżej
zrob[11] = function()
	local w = P.walka
	local k = kot(w, w + V(5, 0, 0), "legenda")
	bron(k, "las_legenda_straznik")
	lvKota(k:czesc("Head"), 9, k.gora + 0.75)
	-- trzy potwory z gry (poziomy z DanePotworowPasa Lasu); obrażenia jak w grze na 9. poziomie z legendą:
	-- z poziomu 8 + 2 × 9 = 26 plus broń (Balans v5), krytyk żółty jak w walce gry — bez tysięcy, których gra nie da
	local cele = {
		{ "lesny_slime", V(3.0, 0, 0), 2, "46", false },
		{ "muchomornik", V(0, 0, -3.4), 4, "52", false },
		{ "cierniowy_wilk", V(-3.4, 0, 4.8), 6, "118", true },
	}
	local tc = { 0.2, 0.53, 0.86 }
	local potwory = {}
	for i, c in cele do
		local p = potwor(c[1], w + c[2], w)
		local pl = tabliczkaPotwora(p, c[3])
		local dmg = liczba(punkt(w + c[2].Unit * 1.7), c[4], tc[i], c[5], 2.3)
		potwory[i] = { p, dmg, c[2].Unit, pl }
	end
	local pet = A.nowy("Pet")
	pet.model:ScaleTo(0.55)
	pet.wys *= 0.55
	local petPoz = w + V(-3.4, 0, -1.6)
	pet:ustaw(petPoz, w)
	local isk = iskry(w + V(0, 1.8, 0), KOLOR_CIOSU[1], 16)
	local bl = blysk(w, 1.3, "FFF0A0")
	return {
		czas = 1.0,
		kamera = {
			{ t = 0, poz = w + V(-0.4, 2.1, 7.6), cel = w + V(1.9, 1.6, 0), fov = 48 },
			{ t = 0.33, poz = w + V(-0.2, 2.0, 7.0), cel = w + V(1.9, 1.6, 0), fov = 47 },
			{ t = 0.3301, poz = w + V(-8.6, 2.5, -2.4), cel = w + V(0, 1.7, -2.9), fov = 46 },
			{ t = 0.66, poz = w + V(-8.0, 2.4, -2.5), cel = w + V(0, 1.7, -2.9), fov = 45 },
			{ t = 0.6601, poz = w + V(4.6, 2.5, 8.4), cel = w + V(-1.5, 1.7, 2.2), fov = 46 },
			{ t = 1.0, poz = w + V(4.2, 2.4, 7.8), cel = w + V(-1.5, 1.7, 2.2), fov = 45 },
		},
		klatka = function(t: number)
			local i = if t < 0.33 then 1 elseif t < 0.66 then 2 else 3
			local kier = potwory[i][3]
			k:ustaw(w, w + kier * 5)
			ciosKota(k, t, tc[i])
			for j, p in potwory do
				trafiony(p[1], t - tc[j], p[3], true, 1.2)
				p[2](if j == i then t else -100)
				przezr(p[4], if j == i then 0 else 1)
			end
			local bu = -1
			for j = 1, 3 do
				local u = (t - tc[j]) / 0.16
				if u > 0 and u < 1 then
					bu = u
					local bb = A.scena():FindFirstChild("Blysk") :: BasePart?
					if bb then
						bb.CFrame = CF(w + potwory[j][3] * 1.6 + V(0, 1.6, 0))
					end
				end
			end
			bl(bu)
			-- pet kibicuje: podskoki (tylko w pierwszej części; w kolejnych kadrach stałby przed kamerą)
			local h = abs(sin(t * math.pi * 3.2)) * 0.9
			pet.korzen.CFrame = if i == 1 then pet.baza * CF(0, h, 0) else CF(0, -500, 0)
			pet:poza({
				LapaPrzodL = { 60 + 30 * sin(t * 20), 0, 0 },
				LapaPrzodP = { 60 - 30 * sin(t * 20), 0, 0 },
				UchoL = { 0, 0, 20 },
				UchoP = { 0, 0, -20 },
				Ogon = { 0, sin(t * 22) * 35, 0 },
			})
		end,
		zdarzenia = {
			{ t = 0.2, fn = function()
				isk.Parent.CFrame = CF(w + potwory[1][3] * 1.6 + V(0, 1.6, 0))
				isk:Emit(30)
			end },
			{ t = 0.53, fn = function()
				isk.Parent.CFrame = CF(w + potwory[2][3] * 1.6 + V(0, 1.6, 0))
				isk:Emit(30)
			end },
			{ t = 0.86, fn = function()
				isk.Parent.CFrame = CF(w + potwory[3][3] * 1.6 + V(0, 1.6, 0))
				isk:Emit(30)
			end },
		},
		wstrzasy = { { 0.2, 0.12, 0.15 }, { 0.53, 0.14, 0.15 }, { 0.86, 0.16, 0.15 } },
	}
end

-- Strażnik Gaju z gry (straznik_lasu, 14,5 studa) przed drugą bramą; głowa ok. 2,2 studa pod czubkiem
local function straznik(poz: Vector3, patrz: Vector3): any
	local p = potwor("straznik_lasu", poz, patrz)
	p.glowa = p.cf0.Position + V(0, p.nadKorzeniem - 2.2, 0)
	return p
end

-- 12 · 12,0–14,5 · poślizg, cień, Strażnik ląduje (12,25), ryczy, kamera wznosi się do jego twarzy
zrob[12] = function()
	local sp = P.straznik
	local stop = sp + V(-8.0, 0, 0)
	local k = kot(stop + V(-2.5, 0, 0), sp, "legenda")
	bron(k, "las_legenda_straznik")
	local tk = lvKota(k:czesc("Head"), 9, k.gora + 0.75)
	przezr(tk, 1)
	local stp = straznik(sp, stop)
	local cf0 = stp.cf0
	local ts = tabliczkaPotwora(stp, 10, false, 6.5)
	przezr(ts, 1)
	local glowaSt = stp.hrp
	local pet = A.nowy("Pet")
	pet.model:ScaleTo(0.55)
	pet.wys *= 0.55
	local glowaS = stp.glowa
	local _ = glowaSt
	local pyl = iskry(sp + V(0, 0.4, 0), Color3.fromRGB(230, 220, 200), 12)
	return {
		czas = 2.5,
		gladko = true,
		kamera = {
			{ t = 0, poz = stop + V(-3.4, 1.5, 6.2), cel = stop + V(3.5, 2.6, 0), fov = 50 },
			{ t = 0.6, poz = stop + V(-3.2, 1.6, 5.8), cel = stop + V(3.5, 3.0, 0), fov = 50 },
			{ t = 1.3, poz = stop + V(-3.6, 3.6, 1.8), cel = glowaS + V(0, -3.0, 0), fov = 46 },
			{ t = 2.1, poz = stop + V(-2.2, 5.0, 1.6), cel = glowaS, fov = 44 },
			{ t = 2.5, poz = stop + V(-2.0, 5.2, 1.5), cel = glowaS + V(0, 0.2, 0), fov = 43 },
		},
		klatka = function(t: number)
			-- poślizg 0–0,3 s
			local u = Film.wygladzWyjscie(przedz(t, 0, 0.32))
			local x = stop.X - 2.5 + 2.5 * u
			k:ustaw(V(x, 0, stop.Z), sp)
			local miecz = g(przedz(t, 0.05, 0.4))
			local strach = g(przedz(t, 0.3, 0.6))
			k:poza(A.dodaj(zycieKota(t, 0.5), {
				LowerTorso = { 0, 0, 0, -0.35 * (1 - strach * 0.6) },
				UpperTorso = { 16 * (1 - u) + 6 * strach, 0, 0 },
				LeftUpperLeg = { 45 * (1 - strach), 0, -8 },
				LeftLowerLeg = { -20, 0, 0 },
				RightUpperLeg = { -15, 0, 8 },
				RightLowerLeg = { -55 * (1 - strach * 0.5), 0, 0 },
				RightUpperArm = { 40 + 120 * miecz, 0, 20 },
				RightLowerArm = { 20, 0, 0 },
				RightHand = { -60 * miecz, 0, 0 },
				LeftUpperArm = { 20, 0, -35 },
				Head = { 10 + 25 * strach, 0, 0 },
			}))
			-- Strażnik spada z nieba i ląduje w 0,25 s
			local spad = clamp((0.25 - t) / 0.25, 0, 1)
			local przys = math.max(0, 1 - (t - 0.25) / 0.35)
			stp.hrp.CFrame = CF(0, 34 * spad * spad - (if t > 0.25 then 0.6 * przys else 0), 0) * cf0
			-- klipy gry: w locie i przy lądowaniu spoczynek, potem ryk (2 s)
			if t < 0.5 then
				petla(stp, "idle", t)
			else
				stp.klipy:poza("ryk", math.min(t - 0.5, stp.dl("ryk") - 0.01))
			end
			-- pet chowa się za kota
			local pc = g(przedz(t, 0.35, 0.9))
			local pp = (stop + V(-0.8, 0, 2.4)):Lerp(stop + V(-1.4, 0, 0.6), pc)
			pet:ustaw(pp, if pc < 0.5 then sp else stop + V(-6, 0, 0))
			pet:poza({ UchoL = { 0, 0, 45 * pc }, UchoP = { 0, 0, -45 * pc }, Ogon = { 30 * pc, 0, 0 } })
			-- LV kota znika, zanim kamera uniesie się ku Strażnikowi (inaczej wisi ucięta przy krawędzi kadru)
			przezr(tk, clamp(1 - przedz(t, 0.45, 0.6) + przedz(t, 0.95, 1.15), 0, 1))
			przezr(ts, 1 - przedz(t, 1.75, 1.95))
		end,
		zdarzenia = { { t = 0.25, fn = function() pyl:Emit(60) end } },
		wstrzasy = { { 0.25, 0.5, 0.6 } },
	}
end

-- 13 · 14,5–16,5 · pyszczek kota od góry: uszy opadają, mrugnięcie, ciche „mew” (15,88)
zrob[13] = function()
	local sp = P.straznik
	local stop = sp + V(-8.0, 0, 0)
	local k = kot(stop, sp, "legenda")
	bron(k, "las_legenda_straznik")
	local glowa = k:czesc("Head")
	local oczy = {}
	for _, d in k.model:GetDescendants() do
		if d:IsA("BasePart") and (string.find(string.lower(d.Name), "oko") or string.find(string.lower(d.Name), "blysk")) then
			table.insert(oczy, { d, d.Size })
		end
	end
	local st = straznik(sp, stop)
	local hp = glowa.Position
	return {
		czas = 2.0,
		kamera = {
			{ t = 0, poz = hp + V(4.6, 3.6, -0.3), cel = hp + V(0, 0.1, 0), fov = 34 },
			{ t = 2.0, poz = hp + V(3.5, 2.8, -0.2), cel = hp + V(0, 0.1, 0), fov = 32 },
		},
		klatka = function(t: number)
			local uszy = g(przedz(t, 0.35, 0.85))
			local mrug = przedz(t, 1.05, 1.25)
			local zamk = if mrug > 0 and mrug < 1 then sin(mrug * math.pi) else 0
			local mew = g(przedz(t, 1.38, 1.5)) * (1 - g(przedz(t, 1.6, 1.9)))
			k:poza(A.dodaj(zycieKota(t, 0.3), {
				Head = { 32 - 4 * uszy, 0, 6 * mew },
				LeftEar = { 10 * uszy, 0, 60 * uszy },
				RightEar = { 10 * uszy, 0, -60 * uszy },
				RightUpperArm = { 90, 0, 15 },
				RightLowerArm = { 20, 0, 0 },
				RightHand = { -70, 0, 0 },
				UpperTorso = { 6, 0, 0 },
				LeftUpperArm = { 15, 0, -20 },
				Tail = { -20 * uszy, 0, 0 },
			}))
			for _, o in oczy do
				local p, s = o[1], o[2]
				p.Size = V(s.X, s.Y * (1 - 0.85 * zamk), s.Z)
			end
			petla(st, "idle", t)
		end,
	}
end

-- 14 · 16,5–20,0 · szeroki plan placu: śpiący dalej, brama otwarta; logo nakłada montaż
zrob[14] = function()
	local brama = bramaA()
	przywroc(brama)
	otworz(brama, 1)
	zrzucLancuchy(brama, 2)
	brama.Klodka.Transparency = 1
	local _, kow = kowalPrzyKowadle()
	local _, krol = krolNaTronie()
	local _, mag = magNadKsiega()
	local swiatlo = blok(A.scena(), "SwiatloZaBrama", V(1, 1, 1), CF(76, 406, 4800), "FFFFFF")
	swiatlo.Transparency = 1
	local l = Instance.new("PointLight")
	l.Color = Color3.fromRGB(255, 214, 150)
	l.Range = 40
	l.Brightness = 1.6
	l.Parent = swiatlo
	return {
		czas = 3.5,
		kamera = {
			{ t = 0, poz = V(35.5, 404.0, 4799.2), cel = V(60, 403.6, 4799.2), fov = 62 },
			{ t = 3.5, poz = V(32.0, 404.6, 4799.2), cel = V(60, 403.8, 4799.2), fov = 62 },
		},
		klatka = function(t: number)
			kow(t)
			krol(t)
			mag(t)
		end,
	}
end

function U.zrob(n: number): any
	A.wyczysc()
	table.clear(tabliczki)
	warstwaNapisow():ClearAllChildren()
	local u = zrob[n]()
	u.numer = n
	local k = u.klatka
	u.klatka = function(t: number)
		if k then
			k(t)
		end
		ustawTabliczki()
	end
	return u
end

function U.graj(n: number, skala: number?, przed: number?)
	Film.stop()
	Film.przesuniecie = 0
	local u = U.zrob(n)
	Film.graj(u, skala, przed)
	return u.czas
end

-- Stopklatka do sprawdzenia kadru bez nagrania: ujęcie n w chwili t
function U.stopklatka(n: number, t: number)
	Film.stop()
	local u = U.zrob(n)
	Film.przesuniecie = t
	Film.graj(u, 1e-6, 0)
	return u
end

local _ = Lighting
return U
