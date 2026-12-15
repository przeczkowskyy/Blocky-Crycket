--[[
	DaneSekretu — WYGENEROWANE przez swiat/sekret_lasu/dane.py (mapa swiat/las_pas/krotki/czesci.json,
	swiat/bizuteria/ustawienia.json). NIE EDYTUJ RĘCZNIE: zmień dane.py i uruchom python -B swiat/sekret_lasu/dane.py.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

return {
	wersja = 1,
	skrot = "a4876569b35c",
	kontener = "SekretLasu",
	prefiks = "[SekretLasu] ",
	flaga = "SekretSkrzyniaLasu",
	atrybutWczytania = "StanGraczaWczytany",
	atrybutBlokady = "BlokadaWalki",
	odstepS = 1,
	przedmiot = { id = "BizT06", nazwa = "Forest Spirit Totem", rzadkosc = "rare", typ = "Trinket", kraina = "las" },
	dar = { kontener = "Bizuteria", sygnal = "Dar", polecenie = "sztuka", zrodlo = "sekret_lasu" },
	kamyk = {
		punkt = { 1107.15, 1.9, -728.99 },
		zasieg = 7,
		tolerancja = 4,
		trzymaj = 1.5,
		tekst = "???",
		obiekt = "",
		podpowiedz = "PodpowiedzKamyka",
	},
	skrzynia = {
		punkt = { 1180, 402.2, -349.2 },
		zasieg = 8,
		tolerancja = 4,
		trzymaj = 1,
		tekst = "Open",
		obiekt = "Secret Chest",
		podpowiedz = "PodpowiedzSkrzyni",
		wieko = "Wieko",
	},
	kamienPolanki = {
		punkt = { 1190, 403.4, -331 },
		zasieg = 8,
		tolerancja = 4,
		trzymaj = 0.5,
		tekst = "Back to the forest",
		obiekt = "Return Stone",
		podpowiedz = "PodpowiedzPowrotu",
	},
	cel = { punkt = { 1180, 403.2, -325 }, patrz = { 1180, 403.2, -351 } },
	powrot = { punkt = { 1111.55, 3.2, -726.06 }, patrz = { 1118.15, 3.2, -707.86 } },
	polanka = { srodek = { 1180, 400, -340 }, promien = 21, margines = 40, ponizej = 30, co = 0.5 },
	teksty = {
		przybycie = "A secret place! Something is waiting here...",
		przybycie_puste = "The secret glade. You already opened its chest.",
		powrot = "Back in the forest.",
		juz = "You already opened this chest.",
		wczytywanie = "Your save is still loading. Try again in a moment.",
		blokada = "Not now!",
		zamknieta = "The chest is stuck. Try again later.",
		pelny = "Your jewelry box is full. Sell something and come back.",
		nagroda_tytul = "SECRET FOUND!",
		nagroda_podpis = "Equip it in your Jewelry (EQ)",
	},
}
