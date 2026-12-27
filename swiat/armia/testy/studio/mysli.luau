-- gracz, który myśli: wysyła kartę z „x2” (pasuje do słabości), inaczej tę, której ma na torze najwięcej; do prób w Play (klient)
local pg = game.Players.LocalPlayer.PlayerGui
local A = game.ReplicatedStorage.ArmiaSiec.Akcja
_G.walT = (_G.walT or 0) + 1
local moj = _G.walT
local function wid(x) while x and not x:IsA("LayerCollector") do if x:IsA("GuiObject") and not x.Visible then return false end x = x.Parent end return x ~= nil and x.Enabled end
task.spawn(function()
	while _G.walT == moj do
		local naj, oc = math.random(5), 0
		for i = 1, 5 do
			local k = pg:FindFirstChild("karta" .. i, true)
			if k and wid(k) then
				local o = math.random()
				for _, t in k:GetDescendants() do
					if t.Name == "x2" and t.Visible then o += 3 end
					if t.Name == "ciemno" and t.Visible then o -= 9 end
				end
				if o > oc then naj, oc = i, o end
			end
		end
		if oc > 0 then A:FireServer("wyslij", naj) end
		A:FireServer("szal")
		task.wait(0.45)
	end
end)
return 1
