local sv = game:GetService("ReplicatedStorage"):FindFirstChild("PomiarEq")
local t0 = os.clock()
while sv and sv.Value == "" and os.clock() - t0 < 15 do task.wait(0.2) end
return sv and sv.Value or "brak"
