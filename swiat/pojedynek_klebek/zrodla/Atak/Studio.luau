-- SZKIC: nocny dach z arkusza pojedynku (to samo boisko co w „Nine Lives”). Buduje je Sceneria.luau, tu tylko światło i podmiana poprzedniego tła.
return function(rodzic, Lighting)
	local stary = rodzic:FindFirstChild("TloSzkicu")
	if stary then stary:Destroy() end
	local f = require(script.Parent.Sceneria).nowa()
	f.Name = "TloSzkicu"
	Lighting.FogStart, Lighting.FogEnd = 5000, 10000
	Lighting.ClockTime, Lighting.GeographicLatitude, Lighting.Brightness = 14, 60, 1.25
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(132, 112, 146), Color3.fromRGB(132, 112, 146)
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = 0, 0
	Lighting.GlobalShadows = false
	f.Parent = rodzic
end
