-- SZKIC: zupełnie puste tło (prośba Pawła: tylko zawodnik, piłka, bramka i efekt). Bez podłogi, mgły i cieni.
-- Kolor tablicy można zmienić atrybutem `TloKolor` w Workspace; korzysta z tego nagranie z przezroczystością.
return function(rodzic, Lighting)
	local stary = rodzic:FindFirstChild("TloSzkicu")
	if stary then stary:Destroy() end
	local f = Instance.new("Folder")
	f.Name = "TloSzkicu"
	local x = Instance.new("Part")
	x.Name, x.Anchored, x.CanCollide, x.CastShadow, x.Material = "Tablica", true, false, false, Enum.Material.Neon
	x.Size, x.CFrame, x.Parent = Vector3.new(900, 600, 1), CFrame.new(0, 0, -120), f
	local function kolor() x.Color = workspace:GetAttribute("TloKolor") or Color3.fromRGB(16, 22, 52) end
	kolor()
	local pol = workspace:GetAttributeChangedSignal("TloKolor"):Connect(kolor)
	f.Destroying:Connect(function() pol:Disconnect() end)
	Lighting.FogStart, Lighting.FogEnd = 5000, 10000
	Lighting.ClockTime, Lighting.GeographicLatitude, Lighting.Brightness = 14, 60, 1.6
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(132, 138, 176), Color3.fromRGB(132, 138, 176)
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = 0, 0
	Lighting.GlobalShadows = false
	f.Parent = rodzic
end
