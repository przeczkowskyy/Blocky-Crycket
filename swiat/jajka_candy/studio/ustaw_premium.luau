-- STARCANDY EGG (jajko premium za Robuxy, D-332; zgoda Pawła na wgranie modelu 24.12.2026) — model z GLB → wzór w grze.
-- Uruchamia swiat/jajka_candy/wdroz.py wstaw --biom premium (tryb Edit), po wstawieniu GLB jako
-- Workspace/JajkaCandyPodglad/Import_premium. Wzór ustaw_gory.luau, ale to jajko NIE stoi na mapie i nie ma atrybutu
-- JajkoId: serwer jajek sprzedaje za Rybki każdy model z JajkoId, a to kupuje się wyłącznie w sklepie. Model leży w
-- ReplicatedStorage/JajkoPremiumWzor, a scenkę wyklucia stawia z niego src/client/WynikiJajkaPremiumClient.
-- Cofnięcie: usunąć ReplicatedStorage/JajkoPremiumWzor (sklep pokaże wtedy samą kartę znaleziska).
local CHS = game:GetService("ChangeHistoryService")
local RS = game:GetService("ReplicatedStorage")
local BLASK = "__BLASK__"
local NAZWA = "JajkoPremiumWzor"
local hex = Color3.fromHex
local o = { zyly = "FF8FD8", blask = "FFF3C4", skorupa = "5A2FC0", odlamek = "C9A2FF" }
local imp = workspace.JajkaCandyPodglad:FindFirstChild("Import_premium")
if not imp then
	return "STOP: brak importu"
end
local stary = RS:FindFirstChild(NAZWA)
if stary and stary:GetAttribute("Wygenerowane") ~= true then
	return "STOP: cudzy obiekt " .. NAZWA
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
local rec = CHS:TryBeginRecording("STARCANDY EGG")
local m = Instance.new("Model")
m.Name = NAZWA
local siatki = {}
local dol = math.huge
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") then
		d.Anchored, d.CanCollide, d.CanTouch, d.CanQuery = true, false, false, false
		d.CastShadow = d.Name == "Egg" or d.Name == "Cap"
		d.DoubleSided = false -- obrysy to odwrócone powłoki
		d.Material = Enum.Material.SmoothPlastic
		d.Color = Color3.new(1, 1, 1)
		pcall(function()
			d.CollisionFidelity = Enum.CollisionFidelity.Box
		end)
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
			d.TextureID = kolor
		end
		dol = math.min(dol, d.Position.Y - d.Size.Y / 2)
		table.insert(siatki, d)
	end
end
local korzen = Instance.new("Part")
korzen.Name = "Korzen"
korzen.Size = Vector3.one * 0.4
korzen.Transparency = 1
korzen.Anchored, korzen.CanCollide, korzen.CanTouch, korzen.CanQuery = true, false, false, false
-- przód = +Z pliku; importer mógł obrócić całość, więc prawą stronę (+X pliku) bierzemy z połówek czubka
local prawo = m and (imp:FindFirstChild("ShellTopRight", true).Position - imp:FindFirstChild("ShellTopLeft", true).Position) * Vector3.new(1, 0, 1)
local os = if math.abs(prawo.X) > math.abs(prawo.Z) then Vector3.new(math.sign(prawo.X), 0, 0) else Vector3.new(0, 0, math.sign(prawo.Z))
local przod = os:Cross(Vector3.yAxis) -- X × Y = Z
local spod = Vector3.new(egg.Position.X, dol, egg.Position.Z)
korzen.CFrame = CFrame.lookAt(spod, spod + przod)
korzen.Parent = m
for _, d in siatki do
	d.Parent = m
end
m.PrimaryPart = korzen
m:SetAttribute("Wygenerowane", true)
m:SetAttribute("Candy", true)
m:SetAttribute("Zrodlo", "swiat/jajka_candy/studio/ustaw_premium.luau (D-332, 24.12.2026)")
m:SetAttribute("Biom", "premium")
m:SetAttribute("KolorZyl", hex(o.zyly))
m:SetAttribute("KolorBlasku", hex(o.blask))
m:SetAttribute("KolorSkorupy", hex(o.skorupa))
m:SetAttribute("KolorOdlamka", hex(o.odlamek))
m:ScaleTo(1.5) -- jak jajka biomów
m:PivotTo(CFrame.new())
if stary then
	stary:Destroy()
end
m.Parent = RS
imp:Destroy()
if rec then
	CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
end
local _, r = m:GetBoundingBox()
return string.format("OK: %d siatek, %.2f × %.2f × %.2f st., przód importu %s, Egg %s", #siatki, r.X, r.Y, r.Z, tostring(przod), tostring(m.Egg.Size))
