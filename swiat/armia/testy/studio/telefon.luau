-- symulowany iPhone 16 poziomo (uruchomić w Edit: python studio.py luau telefon.luau); kliknięcia w kroki.py i bot.py wymagają wtedy PRZES=59
local d=game:GetService("StudioDeviceSimulatorService")
local ok,b=pcall(function() d:SetDeviceAsync("iphone_16"); task.wait(.4); d:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft); task.wait(.4) end)
return tostring(ok)..' '..tostring(b)..' '..tostring(workspace.CurrentCamera.ViewportSize)
