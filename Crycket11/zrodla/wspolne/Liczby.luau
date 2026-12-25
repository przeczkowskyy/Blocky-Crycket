--!strict
-- Wspólny zapis dużych liczb w UI (D-252, Paweł 7.12.2026): każda duża liczba pokazywana graczowi dostaje skrót
-- z literą — K, M, B, T — zamiast długiego ciągu cyfr. Zostają najwyżej cztery cyfry (10.95K, próba z D-252).
-- Skrót ucina, nie zaokrągla w górę: gracz nigdy nie widzi więcej, niż ma (10 959 → 10.95K, nie 10.96K).
--
-- PRÓG (od jakiej wartości zaczyna się skrót) i wyjątek dla cen czekają na ludzi — pytanie 190 w sejfie
-- (B&C/Produkcja/Pytania otwarte.md). Do tego czasu: poniżej 10 000 pełna liczba, od 10 000 skrót.
--
-- Użycie: local Liczby = require(ReplicatedStorage.Shared.Liczby);  label.Text = Liczby.skrot(gracz:GetAttribute("Gold"))

local Liczby = {}

Liczby.PROG = 10_000
local LITERY = { "K", "M", "B", "T" }

-- Najwyżej cztery cyfry znaczące, bez zer na końcu części ułamkowej: 10.95, 109.5, 1.095, 12, 1.5
local function czteryCyfry(v: number): string
	local miejsca = if v >= 1000 then 0 elseif v >= 100 then 1 elseif v >= 10 then 2 else 3
	local mnoznik = 10 ^ miejsca
	-- 1e-9: liczby typu 10.95 bywają zapisane jako 10.949999… i bez zapasu ucięłyby się o jedną setną za nisko
	local uciete = math.floor(v * mnoznik + 1e-9) / mnoznik
	if miejsca > 0 then
		uciete = math.min(uciete, 10 ^ (4 - miejsca) - 1 / mnoznik) -- zapas nie może przepchnąć 999.99… do 1000
	end
	local s = string.format("%." .. miejsca .. "f", uciete)
	if miejsca > 0 then
		s = (s:gsub("0+$", "")):gsub("%.$", "")
	end
	return s
end

function Liczby.skrot(n: number?): string
	local v = n or 0
	if v ~= v then
		return "0"
	end
	local znak = if v < 0 then "-" else ""
	v = math.abs(v)
	if v < Liczby.PROG then
		return znak .. tostring(math.floor(v + 1e-9))
	end
	-- litera z porównań, nie z logarytmu: log10(999 999 999) zaokrągla się do 9 i dawał „0.999B”
	local rzad = 1
	while rzad < #LITERY and v >= 10 ^ ((rzad + 1) * 3) do
		rzad += 1
	end
	return znak .. czteryCyfry(v / 10 ^ (rzad * 3)) .. LITERY[rzad]
end

-- „340 / 500” z tym samym skrótem po obu stronach (pasek doświadczenia, postęp questa)
function Liczby.ulamek(a: number?, b: number?): string
	return Liczby.skrot(a) .. " / " .. Liczby.skrot(b)
end

return Liczby
