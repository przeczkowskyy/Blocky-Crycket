-- Tyle Robloxa, ile potrzebują moduły gry, gdy działają w samym luau.exe. Dokleja je uruchom.py.
local Color3 = { fromRGB = function(r, g, b) return { r, g, b } end }
local MODULY, WCZYTANE = {}, {}
local function wezel(nazwa, rodzic)
	local w = { Name = nazwa, Parent = rodzic }
	w.WaitForChild = function(s, n) return assert(rawget(s, n), "nie ma " .. n) end
	w.FindFirstChild = function(s, n) return rawget(s, n) end
	return w
end
local RS = wezel("ReplicatedStorage")
RS.Crycket = wezel("Crycket", RS)
local SERWER = wezel("Serwer")
local game = { GetService = function(_, n) return assert(({ ReplicatedStorage = RS })[n], "brak usługi " .. n) end }
local warn = function(...) end
local task = { wait = function() end }
local function MODUL(drzewo, nazwa, f)
	local rodzic = if drzewo == "Crycket" then RS.Crycket else SERWER
	local w = wezel(nazwa, rodzic)
	rodzic[nazwa] = w
	MODULY[w] = f
end
local function require(w)
	if WCZYTANE[w] == nil then WCZYTANE[w] = MODULY[w](w) end
	return WCZYTANE[w]
end
local function losowe(ziarno) -- zamiast Random.new(ziarno); jedno naraz, bo ziarno jest wspólne
	math.randomseed(ziarno)
	return { NextNumber = function() return math.random() end }
end
local V3 = {}
V3.__eq = function(a, b) return a.X == b.X and a.Y == b.Y and a.Z == b.Z end
local Vector3 = { new = function(x, y, z)
	return setmetatable({ X = x, Y = y, Z = z, Magnitude = math.sqrt(x * x + y * y + z * z) }, V3)
end }
local function typeof(x) return if getmetatable(x) == V3 then "Vector3" else type(x) end
