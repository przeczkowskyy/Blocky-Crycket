if not game:GetService("RunService"):IsStudio() then
	return
end
--[[
	KlientPanelu — okno panelu admina (Script, RunContext = Client, Workspace/PanelAdmina; pakiet swiat/panel_admina,
	Karol 5.12.2026). Klient niczego nie decyduje: pyta serwer o „stan” i tylko u admina (odpowiedź ok) rysuje mały
	przycisk „ADM” w prawym górnym rogu. Jedno okno, bez animacji, działa na telefonie. W Studio przed nimi stoją zakładki
	testowe (Walka, Animacje, Sceny, Okna, Dane — Moduly/KlientTestow, Paweł 24.12.2026); zawsze są dwie:
	  Przymierzalnia — wszystkie bronie, tarcze i części zbroi z ikonami (filtry: klasa, kraina, slot, rzadkość);
	                   dotknięcie = przedmiot na kocie (jeden na slot, drugie dotknięcie zdejmuje), „Zdejmij wszystko”,
	                   „Wróć do ekwipunku”. Tylko wygląd — zapis i ekwipunek bez zmian.
	  Zapis          — stan zapisu i kopie; „Nowa gra” po wpisaniu TAK (serwer najpierw robi kopię), „Przywróć poprzedni
	                   zapis” (dwa dotknięcia). Po jednym i drugim gracz wchodzi do gry na nowo.
]]

local Players = game:GetService("Players")
local gracz = Players.LocalPlayer
local kontener = script.Parent
local L = require(kontener:WaitForChild("Moduly"):WaitForChild("LogikaPanelu"))
local zdalne: RemoteFunction = kontener:WaitForChild("Zdalne"):WaitForChild("PanelAdmina")

local ostatnie = 0
local function pytaj(akcja: string, arg: any): any
	-- serwer odrzuca zapytania gęstsze niż LimitZapytanS — czekamy sami
	local czekaj = (kontener:GetAttribute("LimitZapytanS") or 0.15) + 0.05 - (os.clock() - ostatnie)
	if czekaj > 0 then
		task.wait(czekaj)
	end
	ostatnie = os.clock()
	local ok, w = pcall(function()
		return zdalne:InvokeServer(akcja, arg)
	end)
	if ok and type(w) == "table" then
		return w
	end
	return { ok = false, powod = "brak_odpowiedzi" }
end

local start = pytaj("stan")
if not start.ok then
	return -- nie admin (albo serwer panelu nie działa): nic nie rysujemy
end
local SLOWO = start.slowo or "TAK"
local TESTY = start.testy == true -- narzędzia testowe: serwer mówi „tak” tylko w Studio

------------------------------------------------------------------ wygląd
local TLO = Color3.fromRGB(27, 24, 36)
local TLO2 = Color3.fromRGB(40, 36, 54)
local AKCENT = Color3.fromRGB(255, 196, 64)
local TEKST = Color3.fromRGB(240, 236, 248)
local KOLOR_RZADKOSCI = { zwykly = Color3.fromRGB(150, 150, 160), rzadki = Color3.fromRGB(80, 150, 255),
	epicki = Color3.fromRGB(176, 96, 240), legendarny = Color3.fromRGB(255, 160, 40), unique = Color3.fromRGB(255, 84, 170) }
local NAZWY = {
	klasa = { [""] = "wszystkie", wojownik = "Wojownik", zwiadowca = "Zwiadowca", mag = "Mag" },
	kraina = { [""] = "wszystkie", start = "start", las = "Las", bagno = "Bagno", dzungla = "Dżungla", inne = "inne" },
	slot = { [""] = "wszystkie", Weapon = "broń", OffHand = "tarcza", Helmet = "hełm", Chest = "zbroja", Legs = "spodnie",
		Gloves = "rękawice", Belt = "pas", Boots = "buty", Amulet = "amulet", Ring = "pierścień", Trinket = "talizman" },
	rzadkosc = { [""] = "wszystkie", zwykly = "zwykły", rzadki = "rzadki", epicki = "epicki", legendarny = "legendarny",
		unique = "Unique" },
}
local CYKLE = {
	klasa = { "", "wojownik", "zwiadowca", "mag" },
	kraina = { "", "start", "las", "bagno", "dzungla", "inne" },
	slot = { "", "Weapon", "OffHand", "Helmet", "Chest", "Gloves", "Belt", "Boots" },
	rzadkosc = { "", "zwykly", "epicki", "legendarny", "unique" },
}
local ETYKIETY = { klasa = "Klasa", kraina = "Kraina", slot = "Slot", rzadkosc = "Rzadkość" }

local function rog(o: Instance, r: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, r)
	c.Parent = o
end

local function obwodka(o: Instance, kolor: Color3, grubosc: number): UIStroke
	local s = Instance.new("UIStroke")
	s.Color = kolor
	s.Thickness = grubosc
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = o
	return s
end

local function przycisk(rodzic: Instance, tekst: string, rozmiar: UDim2, pozycja: UDim2): TextButton
	local b = Instance.new("TextButton")
	b.Size = rozmiar
	b.Position = pozycja
	b.BackgroundColor3 = TLO2
	b.TextColor3 = TEKST
	b.Font = Enum.Font.GothamBold
	b.TextSize = 13
	b.TextWrapped = true
	b.AutoButtonColor = true
	b.Text = tekst
	rog(b, 6)
	b.Parent = rodzic
	return b
end

local function napis(rodzic: Instance, tekst: string, rozmiar: UDim2, pozycja: UDim2): TextLabel
	local t = Instance.new("TextLabel")
	t.Size = rozmiar
	t.Position = pozycja
	t.BackgroundTransparency = 1
	t.TextColor3 = TEKST
	t.Font = Enum.Font.Gotham
	t.TextSize = 13
	t.TextWrapped = true
	t.TextXAlignment = Enum.TextXAlignment.Left
	t.TextYAlignment = Enum.TextYAlignment.Top
	t.Text = tekst
	t.Parent = rodzic
	return t
end

local gui = Instance.new("ScreenGui")
gui.Name = "PanelAdmina"
gui.ResetOnSpawn = false
-- Karol 22.12 (zadanie: przegląd gry na telefonie): znaczek ADM pod oknami gry (okna mają 20 i więcej, HUD 10) — zasłaniał prawą
-- krawędź każdego okna; sam panel po otwarciu wraca na wierzch (60)
local POD_OKNAMI, NA_WIERZCHU = 12, 60
gui.DisplayOrder = POD_OKNAMI
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

local otworz = przycisk(gui, "ADM", UDim2.fromOffset(44, 28), UDim2.new(1, -6, 0, 6))
otworz.Name = "Otworz"
otworz.AnchorPoint = Vector2.new(1, 0)
otworz.BackgroundTransparency = 0.25
otworz.TextSize = 12
obwodka(otworz, AKCENT, 1)

local okno = Instance.new("Frame")
okno.Name = "Okno"
okno.AnchorPoint = Vector2.new(0.5, 0.5)
okno.Position = UDim2.fromScale(0.5, 0.5)
okno.Size = UDim2.fromScale(0.94, 0.86)
okno.BackgroundColor3 = TLO
okno.Visible = false
okno:GetPropertyChangedSignal("Visible"):Connect(function()
	gui.DisplayOrder = if okno.Visible then NA_WIERZCHU else POD_OKNAMI
end)
rog(okno, 10)
obwodka(okno, AKCENT, 1.5)
local ogr = Instance.new("UISizeConstraint")
ogr.MaxSize = Vector2.new(640, if TESTY then 560 else 460)
ogr.Parent = okno
okno.Parent = gui

-- pasek zakładek: jeden wiersz, z testami dwa
local GORA = if TESTY then 74 else 40
local pasekZakladek = Instance.new("Frame")
pasekZakladek.Name = "Zakladki"
pasekZakladek.BackgroundTransparency = 1
pasekZakladek.Position = UDim2.fromOffset(8, 6)
pasekZakladek.Size = UDim2.new(1, -54, 0, GORA - 12)
local ukladZakladek = Instance.new("UIGridLayout")
ukladZakladek.CellSize = UDim2.new(0.25, -4, 0, 28)
ukladZakladek.CellPadding = UDim2.fromOffset(4, 6)
ukladZakladek.SortOrder = Enum.SortOrder.LayoutOrder
ukladZakladek.Parent = pasekZakladek
pasekZakladek.Parent = okno
local zamknij = przycisk(okno, "X", UDim2.fromOffset(30, 28), UDim2.new(1, -38, 0, 6))
zamknij.BackgroundColor3 = Color3.fromRGB(120, 40, 50)

local strona = {}
local function nowaStrona(n: string): Frame
	local f = Instance.new("Frame")
	f.Name = n
	f.BackgroundTransparency = 1
	f.Position = UDim2.fromOffset(8, GORA)
	f.Size = UDim2.new(1, -16, 1, -GORA - 8)
	f.Visible = false
	f.Parent = okno
	strona[n] = f
	return f
end
nowaStrona("Przymierzalnia")
nowaStrona("Zapis")

------------------------------------------------------------------ przymierzalnia
local P = strona.Przymierzalnia
local filtr = { klasa = "", kraina = "", slot = "", rzadkosc = "" }
local katalog = nil
local naKocie: { [string]: boolean } = {}
local kafelki: { [string]: any } = {}
local zajety = false
local przyciskiFiltra = {}
for i, k in { "klasa", "kraina", "slot", "rzadkosc" } do
	przyciskiFiltra[k] = przycisk(P, "", UDim2.new(0.25, -4, 0, 28), UDim2.new(0.25 * (i - 1), 0, 0, 0))
end
local zdejmij = przycisk(P, "Zdejmij wszystko", UDim2.new(0.3, -4, 0, 28), UDim2.fromOffset(0, 32))
local wroc = przycisk(P, "Wróć do ekwipunku", UDim2.new(0.3, -4, 0, 28), UDim2.new(0.3, 0, 0, 32))
local info = napis(P, "", UDim2.new(0.4, 0, 0, 28), UDim2.new(0.6, 0, 0, 32))
info.TextYAlignment = Enum.TextYAlignment.Center
info.TextSize = 12

local lista = Instance.new("ScrollingFrame")
lista.Name = "Lista"
lista.Position = UDim2.fromOffset(0, 66)
lista.Size = UDim2.new(1, 0, 1, -66)
lista.BackgroundColor3 = TLO2
lista.BackgroundTransparency = 0.5
lista.BorderSizePixel = 0
lista.ScrollBarThickness = 8
lista.AutomaticCanvasSize = Enum.AutomaticSize.Y
lista.CanvasSize = UDim2.new()
lista.Parent = P
local siatka = Instance.new("UIGridLayout")
siatka.CellSize = UDim2.fromOffset(76, 92)
siatka.CellPadding = UDim2.fromOffset(6, 6)
siatka.SortOrder = Enum.SortOrder.LayoutOrder
siatka.Parent = lista
local margines = Instance.new("UIPadding")
margines.PaddingTop, margines.PaddingLeft = UDim.new(0, 6), UDim.new(0, 6)
margines.Parent = lista

local function opisFiltra(k: string): string
	return ETYKIETY[k] .. ": " .. (NAZWY[k][filtr[k]] or filtr[k])
end

local function rysujZaznaczenie()
	local n = 0
	for id, k in kafelki do
		local na = naKocie[id] == true
		k.obwodka.Thickness = if na then 3 else 1.5
		k.obwodka.Color = if na then AKCENT else k.kolor
		k.tlo.BackgroundColor3 = if na then Color3.fromRGB(78, 66, 40) else TLO
	end
	for _ in naKocie do
		n += 1
	end
	return n
end

local widoczne = 0
local function opisInfo()
	local n = 0
	for _ in naKocie do
		n += 1
	end
	info.Text = string.format("%d przedm. · na kocie: %d", widoczne, n)
end

local function ustawNaKocie(ids)
	naKocie = {}
	for _, id in ids or {} do
		naKocie[id] = true
	end
	rysujZaznaczenie()
	opisInfo()
end

local function przymierz(id: string)
	if zajety then
		return
	end
	zajety = true
	local w = pytaj("przymierz", id)
	zajety = false
	if w.ok then
		ustawNaKocie(w.przymiarka)
	else
		info.Text = "Nie udało się (" .. tostring(w.powod) .. ")"
	end
end

local function rysujListe()
	for _, k in kafelki do
		k.tlo:Destroy()
	end
	kafelki = {}
	if not katalog then
		return
	end
	local wybrane = L.filtruj(katalog, filtr)
	widoczne = #wybrane
	for i, p in wybrane do
		local b = Instance.new("TextButton")
		b.Name = p.id
		b.LayoutOrder = i
		b.Text = ""
		b.AutoButtonColor = true
		b.BackgroundColor3 = TLO
		rog(b, 6)
		local kolor = KOLOR_RZADKOSCI[p.rzadkosc] or KOLOR_RZADKOSCI.zwykly
		local s = obwodka(b, kolor, 1.5)
		local ik = Instance.new("ImageLabel")
		ik.BackgroundTransparency = 1
		ik.Size = UDim2.fromOffset(56, 56)
		ik.Position = UDim2.fromOffset(10, 3)
		ik.Image = p.ikona or ""
		ik.ScaleType = Enum.ScaleType.Fit
		ik.Parent = b
		local t = napis(b, p.nazwa, UDim2.new(1, -4, 0, 30), UDim2.fromOffset(2, 60))
		t.TextSize = 10
		t.TextXAlignment = Enum.TextXAlignment.Center
		t.TextTruncate = Enum.TextTruncate.AtEnd
		b.Activated:Connect(function()
			przymierz(p.id)
		end)
		b.Parent = lista
		kafelki[p.id] = { tlo = b, obwodka = s, kolor = kolor }
	end
	lista.CanvasPosition = Vector2.zero
	rysujZaznaczenie()
	opisInfo()
end

for k, b in przyciskiFiltra do
	b.Text = opisFiltra(k)
	b.Activated:Connect(function()
		local c = CYKLE[k]
		local i = table.find(c, filtr[k]) or 1
		filtr[k] = c[i % #c + 1]
		b.Text = opisFiltra(k)
		rysujListe()
	end)
end

zdejmij.Activated:Connect(function()
	local w = pytaj("zdejmij")
	if w.ok then
		ustawNaKocie({})
	end
end)
wroc.Activated:Connect(function()
	local w = pytaj("wroc")
	if w.ok then
		ustawNaKocie({})
		info.Text = "Wygląd z ekwipunku"
	end
end)

local function otworzPrzymierzalnie()
	if katalog == nil then
		info.Text = "Wczytuję…"
		local w = pytaj("katalog")
		if not w.ok then
			info.Text = "Brak katalogu (" .. tostring(w.powod) .. ")"
			return
		end
		katalog = w.przedmioty or {}
		rysujListe()
	end
	local s = pytaj("stan")
	if s.ok then
		ustawNaKocie(s.przymiarka)
	end
end

------------------------------------------------------------------ zapis
local Z = strona.Zapis
local stanZapisu = napis(Z, "", UDim2.new(1, -110, 0, 120), UDim2.fromOffset(0, 0))
local odswiez = przycisk(Z, "Odśwież", UDim2.fromOffset(100, 28), UDim2.new(1, -100, 0, 0))
local nowaRamka = Instance.new("Frame")
nowaRamka.BackgroundColor3 = TLO2
nowaRamka.Position = UDim2.fromOffset(0, 128)
nowaRamka.Size = UDim2.new(1, 0, 0, 96)
rog(nowaRamka, 8)
nowaRamka.Parent = Z
napis(nowaRamka, "Nowa gra od zera (pierwsze przejście). Serwer najpierw odkłada obecny zapis do kopii. Wpisz "
	.. SLOWO .. " i naciśnij przycisk.", UDim2.new(1, -16, 0, 40), UDim2.fromOffset(8, 6)).TextSize = 12
local pole = Instance.new("TextBox")
pole.Size = UDim2.new(0.4, -8, 0, 32)
pole.Position = UDim2.fromOffset(8, 54)
pole.BackgroundColor3 = TLO
pole.TextColor3 = TEKST
pole.PlaceholderText = "wpisz " .. SLOWO
pole.Text = ""
pole.Font = Enum.Font.GothamBold
pole.TextSize = 14
pole.ClearTextOnFocus = false
rog(pole, 6)
pole.Parent = nowaRamka
local nowaGra = przycisk(nowaRamka, "Nowa gra", UDim2.new(0.6, -16, 0, 32), UDim2.new(0.4, 8, 0, 54))
nowaGra.BackgroundColor3 = Color3.fromRGB(130, 44, 44)
local przywroc = przycisk(Z, "Przywróć poprzedni zapis", UDim2.new(1, 0, 0, 32), UDim2.fromOffset(0, 232))
local tester = przycisk(Z, "Skrót testera: Góry (poziom 65)", UDim2.new(1, 0, 0, 32), UDim2.fromOffset(0, 270))
local komunikat = napis(Z, "", UDim2.new(1, 0, 0, 60), UDim2.fromOffset(0, 308))
komunikat.TextColor3 = AKCENT

local KLASY = { Warrior = "Wojownik", Scout = "Zwiadowca", Mage = "Mag" }
local STANY = { aktywny = "zapisuje się", po_resecie = "zmieniony — wejdź do gry jeszcze raz",
	bez_zapisu = "NIE zapisuje się (bez zapisu)", wczytywanie = "wczytuje się" }

local function data(t: number): string
	return os.date("%d.%m %H:%M", t)
end

local function odswiezZapis()
	local w = pytaj("zapis")
	if not w.ok then
		local s = if w.stan then " (" .. tostring(STANY[w.stan] or w.stan) .. ")" else ""
		stanZapisu.Text = "Zapis niedostępny: " .. tostring(w.powod) .. s
		return
	end
	local wiersze = { "Zapis tej sesji: " .. tostring(STANY[w.stan] or w.stan) }
	if #w.kopie == 0 then
		table.insert(wiersze, "Kopii zapasowych: brak")
	else
		table.insert(wiersze, "Kopie zapasowe (najnowsza wraca przy „Przywróć”):")
		for i, k in w.kopie do
			table.insert(wiersze, string.format("%d. %s — poziom %s, %s, %s Rybek", i, data(k.czas), tostring(k.poziom),
				KLASY[k.klasa] or (if k.klasa == "" then "bez klasy" else tostring(k.klasa)), tostring(k.zloto)))
		end
	end
	stanZapisu.Text = table.concat(wiersze, "\n")
end
odswiez.Activated:Connect(odswiezZapis)

local function poZmianie(w, co: string)
	if w.ok then
		komunikat.Text = co .. " gotowe. "
			.. (if w.przeniesienie == "teleport" then "Za chwilę wejdziesz do gry na nowo."
				elseif w.przeniesienie == "wyjscie" then "Za chwilę gra się zamknie — zatrzymaj (Stop) i włącz Play."
				else "Wejdź do gry jeszcze raz, żeby zacząć.")
	else
		komunikat.Text = co .. " — nie udało się: " .. tostring(w.powod)
	end
	odswiezZapis()
end

nowaGra.Activated:Connect(function()
	if string.upper(pole.Text) ~= SLOWO then
		komunikat.Text = "Najpierw wpisz " .. SLOWO .. " w pole obok."
		return
	end
	komunikat.Text = "Robię kopię i czyszczę zapis…"
	pole.Text = ""
	poZmianie(pytaj("nowa_gra", SLOWO), "Nowa gra")
end)

local potwierdzPrzywrocenie = 0
przywroc.Activated:Connect(function()
	if os.clock() - potwierdzPrzywrocenie > 5 then
		potwierdzPrzywrocenie = os.clock()
		komunikat.Text = "Na pewno? Dotknij „Przywróć” jeszcze raz w ciągu 5 s (obecny zapis pójdzie do kopii)."
		return
	end
	potwierdzPrzywrocenie = 0
	komunikat.Text = "Przywracam…"
	poZmianie(pytaj("przywroc"), "Przywrócenie")
end)

-- 23.12.2026: skrót dla testerów — postać gotowa na Góry; drugie dotknięcie potwierdza
local potwierdzTestera = 0
tester.Activated:Connect(function()
	if os.clock() - potwierdzTestera > 5 then
		potwierdzTestera = os.clock()
		komunikat.Text = "Na pewno? Dotknij jeszcze raz w ciągu 5 s. Obecny zapis pójdzie do kopii i wróci przez „Przywróć”."
		return
	end
	potwierdzTestera = 0
	komunikat.Text = "Robię kopię i przygotowuję postać…"
	local w = pytaj("tester_gor")
	if w.ok then
		odswiezZapis()
		komunikat.Text = "Gotowe. Otwórz teleport i wybierz PEAKS."
			.. (if w.powodSprzetu then " Sprzętu nie dodano (" .. tostring(w.powodSprzetu) .. ") — wykuj go w kuźni." else "")
	else
		komunikat.Text = "Skrót testera — nie udało się: " .. tostring(w.powod)
	end
end)

------------------------------------------------------------------ okno
local zakladki: { any } = {}
local aktywna = "Przymierzalnia"
local otwarta: any = nil -- zakładka, która właśnie stoi na ekranie

local function schowajOtwarta()
	if otwarta and otwarta.schowaj then
		otwarta.schowaj()
	end
	otwarta = nil
end

local function pokaz(nazwa: string)
	schowajOtwarta()
	for _, z in zakladki do
		local ta = z.nazwa == nazwa
		strona[z.nazwa].Visible = ta
		z.przycisk.BackgroundColor3 = if ta then Color3.fromRGB(92, 74, 30) else TLO2
		if ta then
			otwarta = z
		end
	end
	-- zakładka „z boku” (Animacje) zostawia środek i prawą stronę ekranu na postać
	local bok = otwarta ~= nil and otwarta.bok == true
	okno.AnchorPoint = Vector2.new(if bok then 0 else 0.5, 0.5)
	okno.Position = if bok then UDim2.new(0, 8, 0.5, 0) else UDim2.fromScale(0.5, 0.5)
	okno.Size = UDim2.fromScale(if bok then 0.42 else 0.94, 0.86)
	if otwarta then
		otwarta.pokaz()
	end
end

local testy: any = nil
if TESTY then
	local ok, w = pcall(function()
		local modul: any = require(kontener.Moduly:WaitForChild("KlientTestow", 10))
		return modul.podlacz({
			pytaj = pytaj, przycisk = przycisk, napis = napis, rog = rog, obwodka = obwodka, strona = nowaStrona,
			kolory = { tlo = TLO, tlo2 = TLO2, akcent = AKCENT, tekst = TEKST },
			zamknijOkno = function()
				okno.Visible = false
				schowajOtwarta()
			end,
			otworzOkno = function()
				okno.Visible = true
				testy.naOtwarcie()
				pokaz(aktywna)
			end,
		})
	end)
	if ok then
		testy = w
		zakladki = w.zakladki
		aktywna = zakladki[1].nazwa
	else
		warn("[PanelAdmina] zakładki testowe: " .. tostring(w))
	end
end
table.insert(zakladki, { nazwa = "Przymierzalnia", pokaz = otworzPrzymierzalnie })
table.insert(zakladki, { nazwa = "Zapis", pokaz = odswiezZapis })
for i, z in zakladki do
	z.przycisk = przycisk(pasekZakladek, z.nazwa, UDim2.new(), UDim2.new())
	z.przycisk.LayoutOrder = i
	z.przycisk.Activated:Connect(function()
		aktywna = z.nazwa
		pokaz(aktywna)
	end)
end

otworz.Activated:Connect(function()
	okno.Visible = not okno.Visible
	if okno.Visible then
		if testy then
			testy.naOtwarcie()
		end
		pokaz(aktywna)
	else
		schowajOtwarta()
	end
end)
zamknij.Activated:Connect(function()
	okno.Visible = false
	schowajOtwarta()
end)

gui.Parent = gracz:WaitForChild("PlayerGui")
kontener:SetAttribute("KlientPaneluGotowy", true)

-- @proby
-- haczyk testowy klienta (próba w Play: testy/proba_play.py) — w wydaniu wycięty
local sterowanie = kontener:FindFirstChild("Sygnaly") and kontener.Sygnaly:FindFirstChild("SterowanieKlienta")
if sterowanie and sterowanie:IsA("BindableFunction") then
	sterowanie.OnInvoke = function(polecenie: string, a: any)
		if polecenie == "otworz" then
			okno.Visible = true
			aktywna = a or "Przymierzalnia"
			pokaz(aktywna)
			return { ok = true, widoczne = widoczne }
		elseif polecenie == "zamknij" then
			okno.Visible = false
			return { ok = true }
		elseif polecenie == "filtr" then
			for k, v in a or {} do
				filtr[k] = v
				if przyciskiFiltra[k] then
					przyciskiFiltra[k].Text = opisFiltra(k)
				end
			end
			rysujListe()
			return { ok = true, widoczne = widoczne }
		elseif polecenie == "kliknij" then
			przymierz(a)
			local ids = {}
			for id in naKocie do
				table.insert(ids, id)
			end
			return { ok = true, naKocie = ids }
		elseif polecenie == "test" then
			return if testy then testy.steruj(a.co, a.arg) else { ok = false, powod = "brak_testow" }
		elseif polecenie == "stan" then
			return { ok = true, przycisk = otworz.Parent ~= nil, okno = okno.Visible, widoczne = widoczne,
				katalog = if katalog then #katalog else 0, info = info.Text, zapis = stanZapisu.Text,
				komunikat = komunikat.Text }
		end
		return { ok = false }
	end
end
-- @/proby
