-- SZKIC: światło pod Zero Hour (zachód słońca na tarasie). Sceneria jest częścią efektu, bo zmienia barwy razem z nim.
return function(rodzic, Lighting)
	local stary = rodzic:FindFirstChild("TloSzkicu")
	if stary then stary:Destroy() end
	local f = Instance.new("Folder")
	f.Name = "TloSzkicu"
	Lighting.FogStart, Lighting.FogEnd = 5000, 10000
	Lighting.ClockTime, Lighting.GeographicLatitude, Lighting.Brightness = 14, 60, 1.25
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(150, 134, 142), Color3.fromRGB(150, 134, 142)
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = 0, 0
	Lighting.GlobalShadows = false
	f.Parent = rodzic
end
