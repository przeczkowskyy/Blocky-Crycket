--[[
	Rig_gummy_cub — TYMCZASOWO rig peta „pandka” (D-332: model 3D peta premium jeszcze nie jest w grze). WYGENEROWANY przez
	swiat/pety_proba/dane_petow.py; gdy pojawi się swiat/postacie/gummy_cub.py, generator zapisze tu własny rig.
	NIE EDYTUJ RĘCZNIE.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

return require(script.Parent:WaitForChild("Rig_pandka"))
