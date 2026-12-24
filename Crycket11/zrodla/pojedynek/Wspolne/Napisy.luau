-- Napisy planszy w jednej tabeli: A… od strzału, B… od obrony, reszta wspólna (ATTACK, DEFENSE, GOAL!, SAVED!, cyfry).
local N = table.clone(require(script.Parent.NapisyWspolne))
local STRONY = { A = require(script.Parent.NapisyAtaku), B = require(script.Parent.NapisyObrony) }
for l, tab in STRONY do
	for i = 1, 4 do N[l .. i] = tab["Z" .. i] end
	N[l .. "KANA"], N[l .. "_N1"], N[l .. "_N2"] = tab.KANA, tab.N1, tab.N2
end
return N
