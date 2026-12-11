local HS = game:GetService("HttpService")
local p = game:GetService("Players").LocalPlayer
local s = p:FindFirstChild("PlayerScripts") and p.PlayerScripts:FindFirstChild("PreloadUI", true)
if not s then return "brak skryptu PreloadUI" end
return HS:JSONEncode(s:GetAttributes())
