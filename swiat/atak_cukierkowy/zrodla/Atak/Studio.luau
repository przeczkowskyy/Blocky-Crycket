-- SZKIC: neutralne ciemne tło zamiast mapy (podłoga łapie światło efektu).
return function(rodzic, Lighting)
	local stary = rodzic:FindFirstChild("TloSzkicu")
	if stary then stary:Destroy() end
	local f = Instance.new("Folder")
	f.Name = "TloSzkicu"
	local mgla = Color3.fromRGB(24, 18, 62)
	local function p(rozm, cf, kolor, mat)
		local x = Instance.new("Part")
		x.Anchored, x.CanCollide, x.Size, x.CFrame, x.Color, x.Material, x.CastShadow = true, false, rozm, cf, kolor, mat, false
		x.Parent = f
	end
	p(Vector3.new(400, 1, 400), CFrame.new(0, -0.5, 0), Color3.fromRGB(26, 14, 84), Enum.Material.Plaster)
	p(Vector3.new(600, 300, 1), CFrame.new(0, 0, -95), mgla, Enum.Material.Neon)
	Lighting.FogColor, Lighting.FogStart, Lighting.FogEnd = mgla, 30, 110
	Lighting.ClockTime, Lighting.GeographicLatitude, Lighting.Brightness = 14, 60, 1.1
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(112, 88, 176), Color3.fromRGB(112, 88, 176)
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = 0, 0.15
	Lighting.GlobalShadows = false -- cień słońca przełączał się w trakcie i podłoga migała
	f.Parent = rodzic
end
