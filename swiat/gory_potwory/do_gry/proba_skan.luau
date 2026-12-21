-- skan walki w czasie ręcznym: lista zdarzeń potwora z umiejętnością (Client, Play)
local ID, KLASA = "__ID__", "__KLASA__"
local k = workspace.GoryWalka
local baza = game:GetService("ReplicatedStorage").GoryPotwory
local P = k.Proba
local Od = { stan = function() return P:Invoke("stan") end, przewin = function(x) P:Invoke("przewin", x) end,
	czyTrwa = function() return P:Invoke("czyTrwa") end, zamknij = function() k.Zamknij:Fire() end }
if Od.czyTrwa() or Od.stan().faza ~= "brak" then
	Od.zamknij()
	task.wait(1.5)
end
k:SetAttribute("OstatnieEfektyGor", nil)
k.Zacznij:Fire(ID, KLASA, { reczny = true, bezPowtorki = true })
local t0 = os.clock()
repeat
	task.wait(0.2)
until Od.stan().faza == "odtwarzanie" or os.clock() - t0 > 15
local wynik, widziane = {}, {}
local s = Od.stan()
if s.faza ~= "odtwarzanie" then
	return "nie ruszyła: faza " .. tostring(s.faza)
end
local n = 0
while Od.stan().faza == "odtwarzanie" and n < 900 do
	n += 1
	Od.przewin(0.2)
	s = Od.stan()
	if s.biezace and not widziane[s.biezace] then
		widziane[s.biezace] = true
		if s.kto ~= nil and (s.umiejetnosc or s.typ == "atak" or s.typ == "unik") then
			local w = s.wyglad or {}
			table.insert(wynik, string.format("#%d τ=%.2f %s %s um=%s styl=%s traf=%s wyp=%s aura=%s [%s/%s/%s]", s.biezace, s.t or -1, tostring(s.kto), tostring(s.typ),
				tostring(s.umiejetnosc), tostring(s.styl), if s.trafienie then string.format("%.2f", s.trafienie) else "-",
				if s.wypuszczenie then string.format("%.2f", s.wypuszczenie) else "-", if s.aura then string.format("%.2f", s.aura) else "-",
				tostring(w.pocisk), tostring(w.wybuch), tostring(w.aura)))
		end
	end
	if n % 40 == 0 then
		task.wait()
	end
end
local kon = Od.stan()
local dz = k:GetAttribute("OstatnieEfektyGor")
Od.zamknij()
local wiersze = {}
for _, x in wynik do
	if string.find(x, "um=") and not string.find(x, "um=nil") then
		table.insert(wiersze, x)
	end
end
return string.format("koniec: faza %s τ=%.1f zwyciezca=%s kroków %d, zdarzeń %s\n%s\nefekty Gór: %s", tostring(kon.faza), kon.tau or -1, tostring(kon.zwyciezca), n,
	tostring(kon.zdarzen), table.concat(wiersze, "\n"), tostring(dz))
