-- Nasłuch po stronie klienta przez CZAS s: czasy klatek, kliknięcia, zmiany postaci, atrybutów gracza, napisów okna EQ.
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local RS = game:GetService("ReplicatedStorage")
local HS = game:GetService("HttpService")
local p = game:GetService("Players").LocalPlayer
local pg = p.PlayerGui
local CZAS = __CZAS__
local sv = RS:FindFirstChild("PomiarEq") or Instance.new("StringValue")
sv.Name = "PomiarEq" sv.Value = "" sv.Parent = RS
task.spawn(function()
	local t0 = os.clock()
	local w = { klatki = {}, zdarzenia = {} }
	local pol = {}
	local function z(nazwa, opis)
		if #w.zdarzenia < 400 then table.insert(w.zdarzenia, { math.floor((os.clock() - t0) * 1000), nazwa, opis }) end
	end
	local ost = os.clock()
	table.insert(pol, RunService.RenderStepped:Connect(function()
		local t = os.clock()
		table.insert(w.klatki, { math.floor((t - t0) * 1000), math.floor((t - ost) * 1000) })
		ost = t
	end))
	table.insert(pol, UIS.InputEnded:Connect(function(i)
		if i.UserInputType == Enum.UserInputType.MouseButton1 then z("klik", "") end
	end))
	local ch = p.Character
	if ch then
		table.insert(pol, ch.DescendantAdded:Connect(function(o) z("postac+", o.ClassName .. " " .. o.Name) end))
		table.insert(pol, ch.DescendantRemoving:Connect(function(o) z("postac-", o.ClassName .. " " .. o.Name) end))
	end
	table.insert(pol, p.AttributeChanged:Connect(function(a) z("atrybut", a) end))
	table.insert(pol, pg.ChildAdded:Connect(function(o) z("gui+", o.Name) end))
	local g = pg:FindFirstChild("EquipmentPanel")
	if g then
		for _, o in g:GetDescendants() do
			if o:IsA("TextLabel") then
				table.insert(pol, o:GetPropertyChangedSignal("Text"):Connect(function() z("tekst", o.Name .. "=" .. string.sub(o.Text, 1, 24)) end))
			end
		end
		local dod, us = 0, 0
		table.insert(pol, g.DescendantAdded:Connect(function() dod += 1 end))
		table.insert(pol, g.DescendantRemoving:Connect(function() us += 1 end))
		task.delay(CZAS - 0.05, function() w.okno_dodane = dod w.okno_usuniete = us end)
	end
	task.wait(CZAS)
	for _, c in pol do c:Disconnect() end
	sv.Value = HS:JSONEncode(w)
end)
return "start"
