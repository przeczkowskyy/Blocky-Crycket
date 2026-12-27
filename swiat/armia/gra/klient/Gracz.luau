--!nonstrict
-- Kocia armia: stan gracza po stronie klienta i rozmowa z serwerem.
local RS = game:GetService("ReplicatedStorage")
local siec = RS:WaitForChild("ArmiaSiec")
local G = { p = nil :: any, sluchacze = {}, zakupy = {}, tor = 4, x0 = -32, losowaniaOk = true, sekT = os.clock() }
G.Stan, G.Zdarzenia, G.Ogloszenie, G.Akcja, G.Migawka, G.Prosba = siec:WaitForChild("Stan"), siec:WaitForChild("Zdarzenia"), siec:WaitForChild("Ogloszenie"), siec:WaitForChild("Akcja"), siec:WaitForChild("Migawka"), siec:WaitForChild("Prosba")
function G.prosba(co: string, a: any?, b: any?)
	local ok, w = pcall(function() return G.Prosba:InvokeServer(co, a, b) end)
	if ok then return w end
	warn("[prosba]", co, w)
	return nil
end
function G.akcja(co: string, a: any?) G.Akcja:FireServer(co, a) end
function G.naZmiane(fn) table.insert(G.sluchacze, fn) end
function G.naZakup(fn) table.insert(G.zakupy, fn) end
function G.zglos(pelna)
	for _, f in G.sluchacze do task.spawn(f, G.p, pelna) end
end
G.Stan.OnClientEvent:Connect(function(s)
	if s.zakup then for _, f in G.zakupy do task.spawn(f, s.zakup, s.zakupId) end; return end
	if s.etap then
		G.p, G.sekT = s, os.clock()
		G.zglos(true)
	elseif G.p then
		G.p.rybki = s.rybki
		G.zglos(false)
	end
end)
-- sekundy gry dzisiaj (serwer liczy tak samo)
function G.sekDnia(): number return if G.p then G.p.sekDnia + (os.clock() - G.sekT) else 0 end
return G
