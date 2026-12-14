--!strict
-- Sowa na próbę (Paweł 14.12: „spróbuj na próbę zrobić nowy model peta sowy w naszym stylu, bez referencji”).
-- Nowa bryła od zera, bez obrazka wzorcowego — według zasad „chunky toy” z tools/studio/pet_acorny_v2.luau:
--   1. głowa ok. połowy wysokości, krępy tułów, krótkie nogi; 2. żadnych „igieł” (MIN_GRUBOSC); 3. jeden akcent
--   (złoty półksiężyc na piersi); 4. jedna paleta i jeden materiał (SmoothPlastic), bez Neonu i świateł;
--   5. grupy pod kości sowy z gry (swiat/postacie/swietlikowka.py: Glowa, Tulow, SkrzydloL/P, PiorkoL/P), żeby
--      przeniesienie do pipeline'u petów nie zmieniało kości ani klipów.
-- Stoi w osobnym kontenerze Workspace/PetSowaProbaPodglad (atrybut Wygenerowane); sowa z gry i jej podgląd w
-- Workspace/PetLasuPodglad zostają nietknięte. Przód modelu = +Z.
--   Uruchomienie: python tools/studio_mcp.py luau tools/studio/pet_sowa_proba.luau   (ponowne = odbudowa)
local CHS = game:GetService("ChangeHistoryService")

local NAZWA = "PetSowaProbaPodglad"
local MIEJSCE = Vector3.new(1052, 0, -438) -- obok Acorny v2 (1040; −438)
local WYSOKOSC = 7.0 -- skala poglądowa; pet w grze ma ok. 3,3 studa
local MIN_GRUBOSC = 0.45

local function hex(h: string): Color3
	return Color3.fromHex(h)
end
local PALETA = {
	pioro = hex("5A4BB0"), pioro_ciemne = hex("3E3285"), pioro_jasne = hex("9C8BE6"),
	twarz = hex("FBF0D6"), brzuch = hex("F4E3BE"), brzuch_cien = hex("E3CC9C"),
	oko = hex("FFFFFF"), teczowka = hex("F6B93B"), teczowka_ciemna = hex("D98A1E"), zrenica = hex("2A2140"),
	dziob = hex("F28C28"), dziob_ciemny = hex("C96A14"), rumieniec = hex("FF9A8E"),
	zloto = hex("F2C230"), zloto_ciemne = hex("C9951A"), tusz = hex("2A2140"), postument = hex("AAB0BE"),
}

local bp = workspace:FindFirstChild("Baseplate")
local Y0 = if bp and bp:IsA("BasePart") then bp.Position.Y + bp.Size.Y / 2 else 0
local stary = workspace:FindFirstChild(NAZWA)
if stary and not stary:GetAttribute("Wygenerowane") then
	return "W Workspace jest kontener " .. NAZWA .. " bez atrybutu Wygenerowane — nie ruszam"
end
local okRec, rec = pcall(function()
	return CHS:TryBeginRecording("Sowa na próbę")
end)
if stary then
	stary:Destroy()
end
local kont = Instance.new("Folder")
kont.Name = NAZWA
kont:SetAttribute("Wygenerowane", true)
kont:SetAttribute("Autor", "Paweł (Claude Code), 2026-12-14")
kont:SetAttribute("Opis", "Sowa na próbę w stylu chunky toy, bez referencji; sowa z gry zostaje")
kont.Parent = workspace

local STOPY = CFrame.new(MIEJSCE.X, Y0 + 1.08, MIEJSCE.Z)
do
	local function dysk(nazwa: string, srednica: number, wys: number, y: number, kolor: Color3): Part
		local p = Instance.new("Part")
		p.Name, p.Shape, p.Anchored = nazwa, Enum.PartType.Cylinder, true
		p.Size = Vector3.new(wys, srednica, srednica)
		p.CFrame = CFrame.new(MIEJSCE.X, Y0 + y, MIEJSCE.Z) * CFrame.Angles(0, 0, math.pi / 2)
		p.Color, p.Material = kolor, Enum.Material.SmoothPlastic
		p.Parent = kont
		return p
	end
	dysk("Postument", 7.4, 0.9, 0.45, PALETA.postument)
	local blat = dysk("Blat", 6.6, 0.25, 0.95, PALETA.postument:Lerp(Color3.new(1, 1, 1), 0.45))
	local bb = Instance.new("BillboardGui")
	bb.Size, bb.StudsOffsetWorldSpace, bb.LightInfluence, bb.Adornee = UDim2.fromScale(10, 2.4), Vector3.new(0, -2, 4.6), 0, blat
	for i, t in ipairs({ "Moon Owl — trial", "NEW MODEL · NO REFERENCE" }) do
		local l = Instance.new("TextLabel")
		l.BackgroundTransparency, l.TextScaled = 1, true
		l.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
		l.Size, l.Position = UDim2.fromScale(1, if i == 1 then 0.58 else 0.4), UDim2.fromScale(0, if i == 1 then 0 else 0.6)
		l.Text, l.TextColor3 = t, if i == 1 then Color3.new(1, 1, 1) else PALETA.postument
		local s = Instance.new("UIStroke")
		s.Thickness, s.Color = 2.5, Color3.fromRGB(46, 32, 34)
		s.Parent = l
		l.Parent = bb
	end
	bb.Parent = blat
end

------------------------------------------------------------ model
local pet = Instance.new("Model")
pet.Name = "Moon Owl"
local korzen = Instance.new("Part")
korzen.Name = "HumanoidRootPart"
korzen.Size, korzen.Transparency = Vector3.new(1, 1, 1), 1
korzen.Anchored, korzen.CanCollide, korzen.CanQuery = true, false, false
korzen.CFrame = STOPY * CFrame.new(0, 2.1, 0)
korzen.Parent = pet
pet.PrimaryPart = korzen

local function grupa(nazwa: string, kosc: string): Model
	local g = Instance.new("Model")
	g.Name = nazwa
	g:SetAttribute("Kosc", kosc)
	g.Parent = pet
	return g
end
local G = {
	Head = grupa("Head", "Glowa"), Body = grupa("Body", "Tulow"),
	LeftWing = grupa("LeftWing", "SkrzydloL"), RightWing = grupa("RightWing", "SkrzydloP"),
	LeftTuft = grupa("LeftTuft", "PiorkoL"), RightTuft = grupa("RightTuft", "PiorkoP"),
	Accessories = grupa("Accessories", "Tulow"),
}

type Ksztalt = "kula" | "walec" | "blok"
local function czesc(g: Model, nazwa: string, ksztalt: Ksztalt, rozmiar: Vector3, cf: CFrame, kolor: Color3, plaska: boolean?): Part
	local p = Instance.new("Part")
	p.Name = nazwa
	local r = rozmiar
	if not plaska then -- detale twarzy mogą być cieńsze, bo leżą na bryle
		r = Vector3.new(math.max(r.X, MIN_GRUBOSC), math.max(r.Y, MIN_GRUBOSC), math.max(r.Z, MIN_GRUBOSC))
	end
	p.Color, p.Material = kolor, Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Anchored, p.CanCollide, p.Massless = false, false, true
	if ksztalt == "kula" then
		local sm = Instance.new("SpecialMesh")
		sm.MeshType = Enum.MeshType.Sphere
		sm.Parent = p
		p.Size, p.CFrame = r, STOPY * cf
	elseif ksztalt == "walec" then -- oś walca = lokalne Y podanej ramki
		p.Shape = Enum.PartType.Cylinder
		p.Size, p.CFrame = Vector3.new(r.Y, r.X, r.Z), STOPY * cf * CFrame.Angles(0, 0, math.pi / 2)
	else
		p.Size, p.CFrame = r, STOPY * cf
	end
	local spaw = Instance.new("WeldConstraint")
	spaw.Part0, spaw.Part1 = korzen, p
	spaw.Parent = p
	p.Parent = g
	return p
end
local function V(x: number, y: number, z: number): Vector3
	return Vector3.new(x, y, z)
end
local function P(x: number, y: number, z: number, rx: number?, ry: number?, rz: number?): CFrame
	return CFrame.new(x, y, z) * CFrame.Angles(math.rad(rx or 0), math.rad(ry or 0), math.rad(rz or 0))
end

-- TUŁÓW: jajo, szersze u dołu; kremowy brzuch z trzema rzędami „łusek” z piór
czesc(G.Body, "Tułów", "kula", V(4.5, 3.7, 3.9), P(0, 2.05, 0), PALETA.pioro)
czesc(G.Body, "Brzuch", "kula", V(3.3, 3.0, 1.4), P(0, 1.9, 1.38), PALETA.brzuch)
for rzad, y in ipairs({ 2.55, 1.95, 1.35 }) do
	local ile = if rzad == 2 then 2 else 3
	for i = 1, ile do
		local x = (i - (ile + 1) / 2) * 0.82
		czesc(G.Body, "Piórko brzucha", "kula", V(0.62, 0.36, 0.2), P(x, y, 2.04 - math.abs(x) * 0.12), PALETA.brzuch_cien, true)
	end
end
czesc(G.Body, "Ogon", "kula", V(1.9, 0.9, 1.7), P(0, 0.95, -1.75, 24), PALETA.pioro_ciemne)
czesc(G.Body, "Ogon koniec", "kula", V(1.2, 0.6, 0.9), P(0, 0.72, -2.4, 24), PALETA.pioro_jasne)
-- łapki: grube, z trzema palcami
for _, zn in ipairs({ -1, 1 }) do
	czesc(G.Body, "Łapka", "kula", V(1.15, 0.6, 1.3), P(zn * 0.95, 0.3, 0.75), PALETA.dziob)
	for i = -1, 1 do
		czesc(G.Body, "Palec", "kula", V(0.48, 0.48, 0.7), P(zn * 0.95 + i * 0.36, 0.26, 1.4), PALETA.dziob_ciemny)
	end
end

-- GŁOWA: duża kula, kremowa „maska” w kształcie serca z dwóch dysków, wielkie złote oczy
czesc(G.Head, "Głowa", "kula", V(5.4, 4.4, 4.5), P(0, 4.75, 0.1), PALETA.pioro)
czesc(G.Head, "Czoło", "kula", V(3.2, 1.5, 1.2), P(0, 5.95, 1.55, -28), PALETA.pioro_ciemne)
for _, zn in ipairs({ -1, 1 }) do
	czesc(G.Head, "Maska", "kula", V(2.6, 2.75, 1.0), P(zn * 1.08, 4.7, 1.82, 0, zn * 12), PALETA.twarz)
	czesc(G.Head, "Białko", "kula", V(1.85, 1.95, 0.6), P(zn * 1.08, 4.82, 2.12, 0, zn * 12), PALETA.oko, true)
	czesc(G.Head, "Tęczówka obwódka", "kula", V(1.5, 1.58, 0.5), P(zn * 1.04, 4.82, 2.3, 0, zn * 12), PALETA.teczowka_ciemna, true)
	czesc(G.Head, "Tęczówka", "kula", V(1.28, 1.34, 0.5), P(zn * 1.03, 4.82, 2.38, 0, zn * 12), PALETA.teczowka, true)
	czesc(G.Head, "Źrenica", "kula", V(0.78, 0.84, 0.45), P(zn * 0.98, 4.82, 2.5, 0, zn * 12), PALETA.zrenica, true)
	czesc(G.Head, "Błysk", "kula", V(0.34, 0.34, 0.3), P(zn * 0.98 - 0.22, 5.1, 2.66), PALETA.oko, true)
	czesc(G.Head, "Błysk mały", "kula", V(0.18, 0.18, 0.2), P(zn * 0.98 + 0.2, 4.6, 2.68), PALETA.oko, true)
	czesc(G.Head, "Brew", "kula", V(2.1, 0.5, 0.6), P(zn * 1.12, 5.92, 1.9, -10, zn * 12, zn * -10), PALETA.pioro_ciemne)
	czesc(G.Head, "Rumieniec", "kula", V(0.66, 0.38, 0.2), P(zn * 1.92, 4.05, 1.92, 0, zn * 30), PALETA.rumieniec, true)
end
czesc(G.Head, "Maska dół", "kula", V(1.7, 1.2, 0.9), P(0, 3.95, 1.98), PALETA.twarz)
czesc(G.Head, "Dziób", "blok", V(0.62, 0.62, 0.62), P(0, 4.22, 2.42, 0, 0, 45), PALETA.dziob)
czesc(G.Head, "Dziób cień", "blok", V(0.42, 0.42, 0.5), P(0, 4.02, 2.44, 0, 0, 45), PALETA.dziob_ciemny)

-- PIÓRKA USZNE: dwa grube pędzelki z jasnym końcem (osobne kości — w grze drgają)
for _, para in ipairs({ { G.RightTuft, -1 }, { G.LeftTuft, 1 } }) do
	local g, zn = (para[1] :: any) :: Model, (para[2] :: any) :: number
	czesc(g, "Piórko", "kula", V(1.35, 2.0, 1.05), P(zn * 1.85, 6.55, 0.15, 0, 0, zn * -30), PALETA.pioro_ciemne)
	czesc(g, "Piórko koniec", "kula", V(0.75, 0.95, 0.7), P(zn * 2.28, 7.2, 0.15, 0, 0, zn * -30), PALETA.pioro_jasne)
end

-- SKRZYDŁA: krótkie, przylegające, z dwoma jaśniejszymi lotkami na końcu
for _, para in ipairs({ { G.RightWing, -1 }, { G.LeftWing, 1 } }) do
	local g, zn = (para[1] :: any) :: Model, (para[2] :: any) :: number
	czesc(g, "Skrzydło", "kula", V(1.25, 2.7, 2.3), P(zn * 2.28, 2.3, -0.1, 0, 0, zn * 14), PALETA.pioro_ciemne)
	czesc(g, "Lotka", "kula", V(0.9, 1.1, 1.5), P(zn * 2.55, 1.25, 0.25, 0, 0, zn * 14), PALETA.pioro_jasne)
	czesc(g, "Lotka tylna", "kula", V(0.8, 0.95, 1.2), P(zn * 2.5, 1.2, -0.75, 0, 0, zn * 14), PALETA.pioro_jasne)
end

-- AKCENT: złoty półksiężyc na obroży (kula z „wygryzieniem” w kolorze brzucha)
czesc(G.Accessories, "Obroża", "walec", V(3.5, 0.34, 3.2), P(0, 3.18, 0.25, 8), PALETA.zloto_ciemne)
czesc(G.Accessories, "Księżyc", "kula", V(1.1, 1.1, 0.45), P(0, 2.72, 2.12), PALETA.zloto)
czesc(G.Accessories, "Księżyc wycięcie", "kula", V(0.85, 0.85, 0.5), P(0.3, 2.86, 2.2), PALETA.brzuch, true)

local kontur = Instance.new("Highlight")
kontur.Name = "Kontur"
kontur.FillTransparency, kontur.OutlineTransparency, kontur.OutlineColor = 1, 0.25, PALETA.tusz
kontur.DepthMode = Enum.HighlightDepthMode.Occluded
kontur.Parent = pet
pet.Parent = kont

if okRec and rec then
	CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
end
local czesci = 0
for _, d in ipairs(pet:GetDescendants()) do
	if d:IsA("BasePart") and d ~= korzen then
		czesci += 1
	end
end
local _, rozmiar = pet:GetBoundingBox()
return string.format("%s: %d części, 7 grup, wysokość %.1f, szerokość %.1f; stoi w (%d, %d)", NAZWA, czesci, rozmiar.Y, rozmiar.X, MIEJSCE.X, MIEJSCE.Z)
