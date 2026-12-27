-- koniec symulacji telefonu; zrobić przed zapisaniem miejsca
local d=game:GetService("StudioDeviceSimulatorService")
pcall(function() d:SetSimulatorControlAsync("Performance","graphics-play-quality","Automatic") end)
local ok,b=pcall(function() d:StopSimulationAsync() end)
task.wait(1)
return tostring(ok).." "..tostring(b).." "..tostring(workspace.CurrentCamera.ViewportSize).." stan="..tostring(workspace:GetAttribute("ProbaStan"))
