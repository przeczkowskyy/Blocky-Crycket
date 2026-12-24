-- SZKIC: neutralna fioletowa pustka zamiast mapy (prośba Pawła: bez tła, liczy się efekt).
-- Jest o ton jaśniejsza niż w innych szkicach, bo czarny dym i macki muszą się od niej odcinać.
return function(rodzic, Lighting)
	local stary = rodzic:FindFirstChild("TloSzkicu")
	if stary then stary:Destroy() end
	local f = Instance.new("Folder")
	f.Name = "TloSzkicu"
	local mgla = Color3.fromRGB(43, 26, 74)
	local function p(rozm, cf, kolor, mat)
		local x = Instance.new("Part")
		x.Anchored, x.CanCollide, x.Size, x.CFrame, x.Color, x.Material, x.CastShadow = true, false, rozm, cf, kolor, mat, false
		x.Parent = f
	end
	p(Vector3.new(400, 1, 400), CFrame.new(0, -0.5, 0), Color3.fromRGB(56, 38, 88), Enum.Material.Plaster)
	p(Vector3.new(600, 300, 1), CFrame.new(0, 0, -95), mgla, Enum.Material.Neon)
	Lighting.FogColor, Lighting.FogStart, Lighting.FogEnd = mgla, 34, 100
	Lighting.ClockTime, Lighting.GeographicLatitude, Lighting.Brightness = 14, 60, 1.1
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(112, 92, 158), Color3.fromRGB(112, 92, 158)
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = 0, 0.15
	Lighting.GlobalShadows = false
	f.Parent = rodzic
end
