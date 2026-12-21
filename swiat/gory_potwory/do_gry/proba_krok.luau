-- walka w czasie ręcznym: przewiń do chwili T (w razie potrzeby zacznij od nowa) i podaj kamerę sceny
local ID, KLASA, T = "__ID__", "__KLASA__", __T__
local k = workspace.GoryWalka
local P = k.Proba
local s = P:Invoke("stan")
if s.faza ~= "odtwarzanie" or (s.tau or 0) > T or k:GetAttribute("ProbaKto") ~= ID .. KLASA then
	if s.faza ~= "brak" then
		k.Zamknij:Fire()
		task.wait(1.5)
	end
	k:SetAttribute("OstatnieEfektyGor", nil)
	k:SetAttribute("ProbaKto", ID .. KLASA)
	k.Zacznij:Fire(ID, KLASA, { reczny = true, bezPowtorki = true })
	local t0 = os.clock()
	repeat
		task.wait(0.2)
	until P:Invoke("stan").faza == "odtwarzanie" or os.clock() - t0 > 15
end
P:Invoke("przewinDo", T)
s = P:Invoke("stan")
return string.format("faza %s τ=%.2f ujęcie %s · kamera [%.2f, %.2f, %.2f] patrzy [%.2f, %.2f, %.2f] fov %.0f · efekty: %s", tostring(s.faza), s.tau or -1,
	tostring(s.ujecie), s.kamera[1], s.kamera[2], s.kamera[3], s.patrz[1], s.patrz[2], s.patrz[3], s.fov, tostring(k:GetAttribute("OstatnieEfektyGor")))
