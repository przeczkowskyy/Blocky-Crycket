local HS = game:GetService("HttpService") local Players = game:GetService("Players")
local t0 = os.clock()
while os.clock() - t0 < 60 do
	local g = Players:GetPlayers()[1]
	local SG = workspace:FindFirstChild("StanGracza")
	if g and g.Character and g.Character:FindFirstChild("HumanoidRootPart") and SG and SG:GetAttribute("SerwerStanuGotowy") == true then
		return HS:JSONEncode({ ok = true, klasa = g:GetAttribute("Class") or false, rasa = g:GetAttribute("Race") or false,
			poziom = g:GetAttribute("Level"), zapis = SG:GetAttribute("ZapisStan"), t = math.floor((os.clock() - t0) * 10) / 10 })
	end
	task.wait(0.5)
end
return HS:JSONEncode({ ok = false })
