--[[
	SerwerBramKrain — serwerowa połowa pakietu „Bramy krain” (Script, RunContext = Server). Serwer niczego tu nie
	rozstrzyga: bramy krain otwiera jak dotąd serwer pasa krainy (atrybut gracza Pokonal…), a scenki gra klient.
	Poza Studio (opublikowane miejsce bez --publikacja) usuwa cały kontener, jak pozostałe prototypy.
]]
if not game:GetService("RunService"):IsStudio() then
	script.Parent:Destroy()
	return
end

script.Parent:SetAttribute("SerwerBramKrainGotowy", true)
