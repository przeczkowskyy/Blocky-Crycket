-- SZKIC: zmierzch z arkusza Pawła. Scenerię buduje Sceneria.luau, tu tylko światło i podmiana poprzedniego tła.
return function(rodzic, Lighting)
	local stary = rodzic:FindFirstChild("TloSzkicu")
	if stary then stary:Destroy() end
	local f = require(script.Parent.Sceneria).nowa()
	f.Name = "TloSzkicu"
	Lighting.FogColor, Lighting.FogStart, Lighting.FogEnd = Color3.fromRGB(112, 102, 208), 55, 300
	Lighting.ClockTime, Lighting.GeographicLatitude, Lighting.Brightness = 14, 60, 1.0
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(116, 116, 178), Color3.fromRGB(116, 116, 178)
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = 0, 0.2
	Lighting.GlobalShadows = false
	f.Parent = rodzic
end
