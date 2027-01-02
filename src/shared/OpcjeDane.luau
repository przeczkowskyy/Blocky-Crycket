--!strict
--[[
	OpcjeDane — wspólne dane okna opcji (D-312, Paweł 20.12.2026; opis: B&C/UI/Okno opcji, changelog i kody (propozycja).md).
	Czyta je klient (src/client/OknoOpcjiClient, AutoSprzedaz, SklepRobuxClient) i serwer (src/server/Opcje).

	Ikony: jeden arkusz wycięty z przyjętej makiety 47 (tools/opcje_candy_czesci.py, assets/processed/CandyOkna/OpcjeIkony.png,
	manifest „OpcjeIkony”) — część = { x, y, szer, wys } w pikselach arkusza (ImageRectOffset / ImageRectSize).
]]
local D = {}

D.Arkusz = "rbxassetid://139160402415470"
D.Ikony = {
	Zebatka = { 8, 8, 236, 240 },
	Nuta = { 260, 8, 167, 176 },
	Glosnik = { 443, 8, 176, 153 },
	Bilet = { 635, 8, 176, 151 },
	Pole = { 827, 8, 176, 173 },
	Miecz = { 8, 264, 169, 176 },
	Pierscien = { 193, 264, 139, 176 },
	Galka = { 348, 264, 176, 176 },
}

-- kolejność rzadkości przedmiotów kuźni (rosnąco); „unique” nigdy nie idzie na auto-sprzedaż
D.Rzadkosci = { "common", "uncommon", "rare", "epic", "legendary", "unique" }
D.Ranga = {} :: { [string]: number }
for i, id in ipairs(D.Rzadkosci) do
	D.Ranga[id] = i
end

-- progi auto-sprzedaży: „sprzedaj wszystko PONIŻEJ” (kolor = barwa pigułki, zgodna z Kit.Kolor rzadkości)
D.Progi = {
	{ id = "uncommon", nazwa = "UNCOMMON", kolor = "3AA848" },
	{ id = "rare", nazwa = "RARE", kolor = "2C84E2" },
	{ id = "epic", nazwa = "EPIC", kolor = "9E5CE2" },
	{ id = "legendary", nazwa = "LEGENDARY", kolor = "E89616" },
}
D.CzyProg = {} :: { [string]: boolean }
for _, p in ipairs(D.Progi) do
	D.CzyProg[p.id] = true
end

-- oceny statystyk, których auto-sprzedaż nie rusza (to samo, przy czym serwer kuźni żąda potwierdzenia sprzedaży)
D.OcenyChronione = { S = true, SS = true, SSS = true }

-- wartości nowego gracza: głośność bez zmian względem gry sprzed okna opcji, auto-sprzedaż wyłączona
D.Domyslne = { muzyka = 100, dzwieki = 100, auto = false, prog = "rare", widziany = "" }

D.Pakiet = "opcje" -- StanGracza/Sygnaly/DanePakietu
D.KodMaks = 24 -- najdłuższy kod (znaki)
D.OdstepKodu = 2 -- s między próbami kodu jednego gracza
D.Teksty = {
	kod_ok = "Code redeemed!",
	kod_zly = "Invalid code",
	kod_uzyty = "Already used",
	kod_wygasl = "Code expired",
	kod_szybko = "Wait a moment...",
	kod_blad = "Try again later",
	-- Karol 2.01.2027 (zadanie: kody z filmów): kod wpisany w poradniku czeka na jego koniec (src/server/Opcje)
	kod_czeka = "Saved! Your reward comes after the tutorial.",
	kod_wdrodze = "Your reward is on its way!",
	kod_poradnik = "Finish the tutorial first!",
}

return D
