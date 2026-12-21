-- Jajko Gór (Peak Egg, szkic 1 z 21.12.2026, propozycja — pytanie 266) — model z GLB → gotowe jajko w grze (swiat/jajka_candy).
-- Paweł 21.12.2026: „jeśli jajo gór oraz pety są skończone, możesz je dodać do gry”. Wzór: ustaw_pustynia.luau.
-- Uruchamia swiat/jajka_candy/wdroz.py wstaw --biom gory (tryb Edit), po wstawieniu GLB jako Workspace/JajkaCandyPodglad/Import_gory.
-- Model staje w Workspace/JajkaBiomowPodglad (stąd serwer jajek bierze modele z atrybutem JajkoId) na stanowisku jajka szkicu Gór
-- (GoryPasSzkic/Punkty/StanowiskoJajka, 5492 / -721 — szkic stoi przesunięty o +600 w X, README swiat/gory_pas), przodem do punktu
-- przybycia, i dostaje „Punkt <nazwa>” 3 study nad jajem. Mapy (GoryPasSzkic) nie ruszam. Czapa śniegu to osobna siatka „Cap”:
-- WyklucieCandy wozi ją z jajem i wyrzuca w górę przy wybuchu.
-- Cofnięcie: usunąć model „Jajko Gór” i „Punkt Jajko Gór” z JajkaBiomowPodglad.
local CHS = game:GetService("ChangeHistoryService")
local BLASK = "__BLASK__"
local NAZWA = "Jajko Gór"
local hex = Color3.fromHex
local o = { zyly = "8FD8FF", blask = "F2F8FF", skorupa = "7468C8", odlamek = "CFEFFF" }
local STANOWISKO = Vector3.new(5492, 0, -721) -- stanowisko jajka na szkicu Gór (GoryPasSzkic/Punkty/StanowiskoJajka)
local PRZOD = Vector3.new(-18, 0, 21).Unit -- do punktu przybycia (Punkty/Przybycie 5474 / -700)
local imp = workspace.JajkaCandyPodglad:FindFirstChild("Import_gory")
local k = workspace:FindFirstChild("JajkaBiomowPodglad")
if not imp or not k then
	return "STOP: brak importu albo kontenera JajkaBiomowPodglad"
end
local egg = imp:FindFirstChild("Egg", true)
if not (egg and egg:IsA("MeshPart")) then
	return "STOP: import bez siatki Egg"
end
local function tekstura(c)
	local sa = c:FindFirstChildWhichIsA("SurfaceAppearance")
	return if c.TextureID ~= "" then c.TextureID elseif sa then sa.ColorMap else ""
end
local kolor = tekstura(egg)
if kolor == "" then
	return "STOP: Egg bez tekstury"
end
local rec = CHS:TryBeginRecording("Jajko Gór")
local m = Instance.new("Model")
m.Name = NAZWA
local dol, n = math.huge, 0
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") then
		d.Anchored, d.CanCollide, d.CanTouch, d.CanQuery = true, false, false, false
		d.CastShadow = d.Name == "Egg" or d.Name == "Nest" or d.Name == "Cap"
		d.DoubleSided = false -- obrysy to odwrócone powłoki
		d.Material = Enum.Material.SmoothPlastic
		d.Color = Color3.new(1, 1, 1)
		pcall(function()
			d.CollisionFidelity = Enum.CollisionFidelity.Box
		end)
		local tex = tekstura(d)
		for _, sa in d:GetChildren() do
			if sa:IsA("SurfaceAppearance") then
				sa:Destroy()
			end
		end
		if d.Name == "Egg" or string.sub(d.Name, 1, 5) == "Shell" then
			d.TextureID = ""
			local sa: any = Instance.new("SurfaceAppearance")
			sa.ColorMap = kolor
			sa.EmissiveMaskContent = Content.fromUri(BLASK)
			sa.EmissiveStrength = 0.55
			sa.EmissiveTint = hex(o.zyly)
			sa.Parent = d
			d.Transparency = if d.Name == "Egg" then 0 else 1
		else
			d.TextureID = tex
		end
		dol = math.min(dol, d.Position.Y - d.Size.Y / 2)
		n += 1
	end
end
local korzen = Instance.new("Part")
korzen.Name = "Korzen"
korzen.Size = Vector3.one * 0.4
korzen.Transparency = 1
korzen.Anchored, korzen.CanCollide, korzen.CanTouch, korzen.CanQuery = true, false, false, false
-- przód = +Z pliku (po imporcie GLB +Z świata, jak w jajkach biomów); kontrola niżej: ShellTopRight po stronie +X
local e = egg.Position
korzen.CFrame = CFrame.lookAt(Vector3.new(e.X, dol, e.Z), Vector3.new(e.X, dol, e.Z + 1))
korzen.Parent = m
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") then
		d.Parent = m
	end
end
m.PrimaryPart = korzen
m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
local strona = m.ShellTopRight.Position.X - m.ShellTopLeft.Position.X
m:SetAttribute("Wygenerowane", true)
m:SetAttribute("Candy", true)
m:SetAttribute("Zrodlo", "swiat/jajka_candy (Góry, szkic 1, 21.12.2026)")
m:SetAttribute("JajkoId", "jajko_gor")
m:SetAttribute("Biom", "gory")
m:SetAttribute("KolorZyl", hex(o.zyly))
m:SetAttribute("KolorBlasku", hex(o.blask))
m:SetAttribute("KolorSkorupy", hex(o.skorupa))
m:SetAttribute("KolorOdlamka", hex(o.odlamek))
m:SetAttribute("RdzenY", 1.59)
m:SetAttribute("Zajety", true)
m.Name = NAZWA
m.Parent = k
m:ScaleTo(1.5)
-- grunt pod stanowiskiem: pierwsza nieprzezroczysta część z kolizją (bez naszych kontenerów)
local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Exclude
local pomin = { k, imp }
local miejsce = STANOWISKO
local traf = nil
for _ = 1, 20 do
	rp.FilterDescendantsInstances = pomin
	traf = workspace:Raycast(STANOWISKO + Vector3.new(0, 150, 0), Vector3.new(0, -400, 0), rp)
	local c = traf and traf.Instance
	if c and c:IsA("BasePart") and (not c.CanCollide or c.Transparency > 0.5) then
		table.insert(pomin, c)
		traf = nil
	else
		break
	end
end
if traf then
	miejsce = Vector3.new(STANOWISKO.X, traf.Position.Y, STANOWISKO.Z)
end
m:PivotTo(CFrame.lookAt(miejsce, miejsce + PRZOD))
imp:Destroy()
local stary = k:FindFirstChild("Punkt " .. NAZWA)
if stary then
	stary:Destroy()
end
local p = Instance.new("Part")
p.Name = "Punkt " .. NAZWA
p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
p.Transparency = 1
p.Size = Vector3.new(1, 1, 1)
p.CFrame = CFrame.new(miejsce + Vector3.new(0, 3, 0))
p.Parent = k
if rec then
	CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
end
local _, r = m:GetBoundingBox()
return string.format("OK: %d siatek, %.1f × %.1f × %.1f st., grunt %s, miejsce %s, prawa połówka po +X: %s", n, r.X, r.Y, r.Z, traf and "z mapy" or "BRAK (stanowisko w powietrzu)", tostring(miejsce), tostring(strona > 0))
