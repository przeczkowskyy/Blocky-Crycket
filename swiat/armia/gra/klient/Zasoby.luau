--!nonstrict
-- Numery obrazów i dźwięków. Tabelę „nr” wpisuje narzedzia/wdroz.py po wgraniu plików.
local nr = {}
local Z = { cz = {}, ikony = {}, nr = nr }
for _, n in { "blask", "krag", "gwiazda", "iskra", "dym", "banka", "promienie", "bum", "smuga", "serce", "lapa", "pazur", "promienie_tlo" } do Z.cz[n] = if nr["cz_" .. n] then "rbxassetid://" .. nr["cz_" .. n] else "" end
for i = 1, 5 do Z.ikony[i] = if nr["ikony" .. i] then "rbxassetid://" .. nr["ikony" .. i] else "" end
Z.czcionka = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
Z.pismo = Font.new("rbxasset://fonts/families/FredokaOne.json")
return Z
