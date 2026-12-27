--!nonstrict
-- Numery obrazów i dźwięków. Tabelę „nr” wpisuje narzedzia/wdroz.py po wgraniu plików.
local nr = {}
local Z = { cz = {}, ikony = {}, nr = nr }
for _, n in { "blask", "krag", "gwiazda", "iskra", "dym", "banka", "promienie", "bum", "smuga", "serce", "lapa", "pazur", "promienie_tlo" } do Z.cz[n] = if nr["cz_" .. n] then "rbxassetid://" .. nr["cz_" .. n] else "" end
for _, n in { "ui_okno", "ui_guziki", "ui_karty" } do (Z :: any)[n] = if nr[n] then "rbxassetid://" .. nr[n] else "" end
for i = 1, 12 do Z.ikony[i] = if nr["ikony" .. i] then "rbxassetid://" .. nr["ikony" .. i] else "" end
Z.czcionka = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
Z.pismo = Font.new("rbxasset://fonts/families/FredokaOne.json")
return Z
