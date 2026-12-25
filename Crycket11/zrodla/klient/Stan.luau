-- Stan gracza u klienta: scala kawałki z serwera, woła akcje, rozdaje zmiany. Niczego nie liczy sam.
local RS = game:GetService("ReplicatedStorage")
local Siec = RS:WaitForChild("Siec")
local Akcja, Kop, Zmiana, Publiczne, Poz = Siec:WaitForChild("Akcja"), Siec:WaitForChild("Kop"), Siec:WaitForChild("Stan"), Siec:WaitForChild("Publiczne"), Siec:WaitForChild("Poz")
local S = { teraz = nil, gracze = {}, poz = {} } -- gracze[userId] = wpis publiczny, poz[userId] = { Vector3, kąt, bieg, co }
local sluchacze, publiczni = {}, {}

local function scal(kawalek)
	if type(kawalek) ~= "table" then return end
	if S.teraz then
		for k, v in kawalek do S.teraz[k] = v end
	else
		if kawalek.monety == nil then return end -- jeszcze nie całość
		S.teraz = kawalek
	end
	for _, f in sluchacze do f(S.teraz, kawalek) end
end
Zmiana.OnClientEvent:Connect(scal)
Publiczne.OnClientEvent:Connect(function(zmiany)
	for id, w in zmiany do
		S.gracze[id] = w or nil
		if not w then S.poz[id] = nil end
		for _, f in publiczni do f(id, w or nil) end
	end
end)
Poz.OnClientEvent:Connect(function(w) for id, m in w do S.poz[id] = m end end)

function S.zmiana(f) table.insert(sluchacze, f) end
function S.publiczna(f)
	table.insert(publiczni, f)
	for id, w in S.gracze do f(id, w) end
end
function S.akcja(nazwa, ...) -- → ok, wynik | "powód po angielsku"
	local ok, a, b = pcall(Akcja.InvokeServer, Akcja, nazwa, ...)
	if not ok then
		warn("Akcja " .. nazwa .. ": " .. tostring(a))
		return false, "Connection problem"
	end
	return a, b
end
function S.kop() Kop:FireServer() end
function S.pozycja(p, kat, bieg, co) Poz:FireServer(p, kat, bieg, co) end
function S.czekaj() -- aż serwer przyśle cały stan; zdarzenie mogło przyjść, zanim klient słuchał
	local od = os.clock()
	while not S.teraz do
		task.wait(0.1)
		if not S.teraz and os.clock() - od > 1.5 then
			od = os.clock()
			local ok, w = S.akcja("stan")
			if ok then scal(w) end
		end
	end
	return S.teraz
end
return S
