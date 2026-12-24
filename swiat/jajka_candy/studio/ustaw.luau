-- Jajko Candy Sky (swiat/jajka_candy, 15.12.2026): model z GLB → gotowe jajko w grze. Uruchamia swiat/jajka_candy/wdroz.py
-- (tryb Edit). Nowe jajko staje dokładnie tam, gdzie obecne, i przejmuje jego nazwę oraz atrybuty; stare trafia
-- nieruszone do ServerStorage/JajkaPrzedCandy — cofnięcie: przenieść je z powrotem na miejsce nowego.
local CHS = game:GetService("ChangeHistoryService")
local SS = game:GetService("ServerStorage")
local BIOM, BLASK = "__BIOM__", "__BLASK__"
local hex = Color3.fromHex
local OPIS = {
	las = { kontener = "JajkoKorowePodglad", nazwa = "Jajko korowe", zyly = "46F0E2", blask = "E6FFFB", skorupa = "2F7A52", odlamek = "6FF2E6" },
	bagno = { kontener = "JajkaBiomowPodglad", id = "jajko_bagienne", zyly = "9BFF2E", blask = "F4FFD8", skorupa = "4C4A92", odlamek = "A6FF5A" },
	dzungla = { kontener = "JajkaBiomowPodglad", id = "jajko_dzungli", zyly = "FF6FBE", blask = "FFE6F3", skorupa = "58B43A", odlamek = "FF9A3C" },
}
local o = OPIS[BIOM]
local imp = workspace.JajkaCandyPodglad:FindFirstChild("Import_" .. BIOM)
local k = workspace:FindFirstChild(o.kontener)
if not imp or not k then
	return "STOP: brak importu albo kontenera " .. o.kontener
end
local stare
for _, m in k:GetChildren() do
	if m:IsA("Model") and (if o.id then m:GetAttribute("JajkoId") == o.id else m.Name == o.nazwa) then
		stare = m
	end
end
if not stare or not stare.PrimaryPart then
	return "STOP: nie widzę obecnego jajka " .. BIOM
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
local rec = CHS:TryBeginRecording("Jajko Candy: " .. BIOM)
local m = Instance.new("Model")
m.Name = stare.Name
local dol, n = math.huge, 0
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") then
		d.Anchored, d.CanCollide, d.CanTouch, d.CanQuery = true, false, false, false
		d.CastShadow = d.Name == "Egg" or d.Name == "Nest"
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
			-- 24.12.2026 (lista Pawła, pkt 4): wąskie wcięcia liści monstery — wbudowany czarny obrys przebijał przez liść
			-- i mrugał przy ruchu kamery; bez tekstury powłoka obrysu ma kolor liścia (barwy z palety dzungla_paleta.png)
			local lisc = BIOM == "dzungla" and ({ Leaves1 = "35A85A", Leaves2 = "1E8A4E", Leaves3 = "1E8A4E", Leaves4 = "35A85A" })[d.Name]
			if lisc then
				d.TextureID = ""
				d.Color = hex(lisc)
			end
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
for a, v in stare:GetAttributes() do
	m:SetAttribute(a, v)
end
m:SetAttribute("Candy", true)
m:SetAttribute("Zrodlo", "swiat/jajka_candy (Paweł 15.12.2026)")
m:SetAttribute("KolorZyl", hex(o.zyly))
m:SetAttribute("KolorBlasku", hex(o.blask))
m:SetAttribute("KolorSkorupy", hex(o.skorupa))
m:SetAttribute("KolorOdlamka", hex(o.odlamek))
m:SetAttribute("Wyklucie", nil)
m.Parent = k
m:ScaleTo(1.5)
local szafa = SS:FindFirstChild("JajkaPrzedCandy")
local wzor = (szafa and szafa:FindFirstChild(stare.Name) or stare):GetPivot()
-- mapa ma w tym miejscu drewnianą skrzynię („Gniazdo dno” + 6 × „Korzeń gniazda”): gniazdo Candy staje na jej
-- krawędzi jak na postumencie (inaczej skrzynia zasłania gniazdo, a pet ląduje w środku); mapy nie zmieniamy
local dno, gora = nil, nil
for _, c in workspace:GetPartBoundsInRadius(wzor.Position, 5) do
	if c.Name == "Gniazdo dno" then
		dno = c.Position
	elseif c.Name == "Korzeń gniazda" then
		gora = math.max(gora or -math.huge, c.Position.Y + c.Size.Y / 2)
	end
end
if dno and gora then
	wzor = CFrame.new(dno.X, gora - 0.04, dno.Z) * wzor.Rotation
end
m:PivotTo(wzor)
imp:Destroy()
if not szafa then
	szafa = Instance.new("Folder")
	szafa.Name = "JajkaPrzedCandy"
	szafa.Parent = SS
end
if stare:GetAttribute("Candy") then
	stare:Destroy() -- poprzednia wersja jajka Candy (ponowne uruchomienie); oryginał już jest w szafie
else
	stare.Parent = szafa
end
if rec then
	CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
end
local _, r = m:GetBoundingBox()
return string.format("OK: %d siatek, %.1f × %.1f × %.1f st., prawa połówka po +X: %s, tekstura %s", n, r.X, r.Y, r.Z, tostring(strona > 0), kolor)
