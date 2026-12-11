local HS = game:GetService("HttpService")
local p = game:GetService("Players").LocalPlayer
local pg = p:FindFirstChild("PlayerGui")
local lista = {}
if pg then
	for _, g in pg:GetChildren() do
		if g:IsA("ScreenGui") and g.Enabled then table.insert(lista, g.Name) end
	end
end
table.sort(lista)
local cs = pg and pg:FindFirstChild("ClassSelect")
return HS:JSONEncode({ wybor = cs ~= nil and cs.Enabled, kamera = workspace.CurrentCamera.CameraType.Name,
	klasa = p:GetAttribute("Class") or false, rasa = p:GetAttribute("Race") or false, gui = lista,
	podgrzewanie = pg and pg:FindFirstChild("PodgrzewanieGrafik") ~= nil })
