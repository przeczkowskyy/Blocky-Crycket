-- film efektów: walka w czasie ręcznym, okna odtwarzane w prawdziwym tempie
local ID, KLASA = "__ID__", "__KLASA__"
local OKNA = { __OKNA__ }
local RS = game:GetService("RunService")
local k = workspace.GoryWalka
local P = k.Proba
if P:Invoke("czyTrwa") or P:Invoke("stan").faza ~= "brak" then k.Zamknij:Fire() task.wait(1.5) end
k.Zacznij:Fire(ID, KLASA, { reczny = true, bezPowtorki = true })
local t0 = os.clock()
repeat task.wait(0.2) until P:Invoke("stan").faza == "odtwarzanie" or os.clock() - t0 > 15
if P:Invoke("stan").faza ~= "odtwarzanie" then return "nie ruszyła" end
-- scena pokazuje się dopiero kilka sekund po starcie walki (21.12: pierwsze okno nagrało samo niebo) — czekamy na stojącym czasie
do
	local h = os.clock()
	while os.clock() - h < 6 do RS.RenderStepped:Wait() P:Invoke("przewin", 0) end
end
local function ms() return DateTime.now().UnixTimestampMillis end
local out = {}
for _, o in OKNA do
	P:Invoke("przewinDo", o[1])
	local h = os.clock()
	while os.clock() - h < 1.2 do RS.RenderStepped:Wait() P:Invoke("przewin", 0) end
	local a = ms()
	local start = os.clock()
	while true do
		local dt = RS.RenderStepped:Wait()
		P:Invoke("przewin", math.min(dt, 0.05))
		local s = P:Invoke("stan")
		if s.faza ~= "odtwarzanie" or (s.tau or 0) >= o[2] or os.clock() - start > 14 then break end
	end
	local b = ms()
	table.insert(out, string.format("%d-%d", a, b))
	h = os.clock()
	while os.clock() - h < 0.4 do RS.RenderStepped:Wait() P:Invoke("przewin", 0) end
end
k.Zamknij:Fire()
return table.concat(out, ",")
