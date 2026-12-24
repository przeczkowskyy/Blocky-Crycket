if not game:GetService("RunService"):IsStudio() then
	return {}
end
--[[
	KlientTestow — zakładki testowe panelu admina (ModuleScript Workspace/PanelAdmina/Moduly/KlientTestow; wczytuje go
	KlientPanelu tylko, gdy serwer odpowie testy = true, czyli w Studio; Paweł 24.12.2026):
	  Walka     — dowolny przeciwnik i poziom, mój bohater albo wzorcowy, wybrane umiejętności, ziarno; WALCZ gra walkę
	              odtwarzaczem gry na arenie krainy (bez łupu i XP), „Symuluj” liczy procent wygranych bez pokazu;
	  Animacje  — postać albo potwór przed graczem i wszystkie jego klipy: prędkość, pętla, pauza, klatka po klatce;
	  Sceny     — awans, wyklucie dowolnego peta, przelot krainy, dobicie Unique, teleport do krainy;
	  Okna      — każde okno gry jednym dotknięciem i lista wszystkich ekranów PlayerGui (włącz / wyłącz);
	  Dane      — poziom, XP, Rybki, Diamenty, klasa, rasa, Strażnicy, sprzęt krainy; wszystkie atrybuty gracza; „Cofnij”.
	Klient niczego nie zmienia w danych sam — prosi serwer (SerwerTestow). Sceny, które da się pokazać lokalnie, są lokalne.

	KlientTestow.podlacz(n) → { zakladki = { { nazwa, bok, pokaz, schowaj } }, steruj } — n = narzędzia okna z KlientPanelu.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local kontener = script.Parent.Parent
local T = require(script.Parent:WaitForChild("LogikaTestow"))
local gracz = Players.LocalPlayer

local ZIELONY = Color3.fromRGB(46, 120, 66)
local WYBRANY = Color3.fromRGB(150, 108, 28)
local KRAINY = { { "las", "Las" }, { "bagno", "Bagno" }, { "dzungla", "Dżungla" }, { "pustynia", "Pustynia" }, { "gory", "Góry" } }
local KLASY = { { "wojownik", "Wojownik" }, { "zwiadowca", "Zwiadowca" }, { "mag", "Mag" } }
local JAJKA = { { "jajko_lesne", "Las" }, { "jajko_bagienne", "Bagno" }, { "jajko_dzungli", "Dżungla" },
	{ "jajko_pustyni", "Pustynia" }, { "jajko_gor", "Góry" } }
-- okna gry: { napis, zdarzenie w ReplicatedStorage, wartość } — te same zdarzenia, które wysyła HUD i miejsca w mieście
local OKNA = {
	{ "Ekwipunek", "HUDButtonPressed", "Equipment" }, { "Drzewko", "HUDButtonPressed", "Skills" },
	{ "Drzewko: umiejętności", "HUDButtonPressed", "SkillsTab" }, { "Pety", "HUDButtonPressed", "Pets" },
	{ "Index: pety", "HUDButtonPressed", "Index" }, { "Index: przedmioty", "HUDButtonPressed", "IndexItems" },
	{ "Questy", "HUDButtonPressed", "Quests" }, { "Teleport", "HUDButtonPressed", "Teleport" },
	{ "Opcje", "HUDButtonPressed", "Options" }, { "Sklep Robux", "HUDButtonPressed", "Shop" },
	{ "Kuźnia", "OknoMiejsca", "kuznia" }, { "Kuźnia: szanse", "OknoMiejsca", "kuznia_szanse" },
	{ "Kuźnia: zbroje", "OknoMiejsca", "kuznia_armor" }, { "Kuźnia: ulepszanie", "OknoMiejsca", "ulepszanie_kuzni" },
	{ "Enchanter", "OknoMiejsca", "enchanter" }, { "Enchanter: szanse", "OknoMiejsca", "enchanter_odds" },
	{ "Enchanter: czary", "OknoMiejsca", "enchanter_spells" }, { "Biżuteria", "OknoMiejsca", "bizuteria" },
	{ "Biżuteria: ulepszanie", "OknoMiejsca", "ulepszanie_bizuterii" }, { "Tablica questów", "OknoMiejsca", "tablica" },
	{ "Tablica: cele", "OknoMiejsca", "tablica_cele" }, { "Mistrz Gier", "OknoMiejsca", "mistrz_gier" },
}
-- okna, które przycisk HUD przełącza (otwarte trzeba zamknąć ich własną nazwą); pozostałe zamyka dowolny inny przycisk
local PRZELACZANE = { EquipmentPanel = "Equipment", SkillTree = "Skills", OknoKuzni = "Forge", OknoEnchantera = "Enchanter" }
local ZAMYKANE = { "EquipmentPanel", "SkillTree", "OknoKuzni", "OknoEnchantera", "OknoPetow", "OknoIndeksu", "Opcje", "SklepRobux",
	"OknoQuestow" }

local POWODY = { zamknieta = "kraina zamknięta. W zakładce Dane zaznacz pokonanych Strażników wcześniejszych krain",
	zajete = "trwa inna scenka, spróbuj za chwilę" }

local M = {}

function M.podlacz(n: any): any
	local C = n.kolory
	local zakladki = {}

	---------------------------------------------------------------- klocki okna: przewijana strona z wierszami
	local function przewijana(strona: Frame, dol: number): ScrollingFrame
		local s = Instance.new("ScrollingFrame")
		s.Name = "Wiersze"
		s.Size = UDim2.new(1, 0, 1, -dol)
		s.BackgroundTransparency = 1
		s.BorderSizePixel = 0
		s.ScrollBarThickness = 8
		s.AutomaticCanvasSize = Enum.AutomaticSize.Y
		s.CanvasSize = UDim2.new()
		local u = Instance.new("UIListLayout")
		u.Padding = UDim.new(0, 6)
		u.SortOrder = Enum.SortOrder.LayoutOrder
		u.Parent = s
		local m = Instance.new("UIPadding")
		m.PaddingRight = UDim.new(0, 12)
		m.PaddingBottom = UDim.new(0, 8)
		m.Parent = s
		s.Parent = strona
		return s
	end

	local kolejny = 0
	local function wiersz(rodzic: Instance, wys: number): Frame
		kolejny += 1
		local f = Instance.new("Frame")
		f.BackgroundTransparency = 1
		f.LayoutOrder = kolejny
		f.Size = UDim2.new(1, 0, 0, wys)
		f.Parent = rodzic
		return f
	end

	local function naglowek(rodzic: Instance, tekst: string): TextLabel
		local t = n.napis(wiersz(rodzic, 18), tekst, UDim2.fromScale(1, 1), UDim2.new())
		t.TextColor3 = C.akcent
		t.Font = Enum.Font.GothamBold
		t.TextYAlignment = Enum.TextYAlignment.Center
		return t
	end

	-- siatka przycisków: wpisy { klucz, napis }; zwraca { ramka, przyciski, zaznacz(fn), ustaw(wpisy) }
	local function siatka(rodzic: Instance, wpisy: any, szer: number, naKlik: (string) -> ()): any
		local f = wiersz(rodzic, 0)
		f.AutomaticSize = Enum.AutomaticSize.Y
		local g = Instance.new("UIGridLayout")
		g.CellSize = UDim2.fromOffset(szer, 30)
		g.CellPadding = UDim2.fromOffset(4, 4)
		g.SortOrder = Enum.SortOrder.LayoutOrder
		g.Parent = f
		local w: any = { ramka = f, przyciski = {} }
		function w.ustaw(nowe: any)
			for _, b in w.przyciski do
				b:Destroy()
			end
			w.przyciski = {}
			for i, x in nowe do
				local b = n.przycisk(f, x[2], UDim2.new(), UDim2.new())
				b.Name = x[1]
				b.LayoutOrder = i
				b.TextSize = 12
				b.TextTruncate = Enum.TextTruncate.AtEnd
				b.Activated:Connect(function()
					naKlik(x[1])
				end)
				w.przyciski[x[1]] = b
			end
		end
		function w.zaznacz(wybrany: (string) -> boolean)
			for k, b in w.przyciski do
				b.BackgroundColor3 = if wybrany(k) then WYBRANY else C.tlo2
			end
		end
		w.ustaw(wpisy)
		return w
	end

	local function poleTekstu(rodzic: Instance, podpowiedz: string, rozmiar: UDim2, pozycja: UDim2): TextBox
		local p = Instance.new("TextBox")
		p.Size = rozmiar
		p.Position = pozycja
		p.BackgroundColor3 = C.tlo2
		p.TextColor3 = C.tekst
		p.PlaceholderText = podpowiedz
		p.Text = ""
		p.Font = Enum.Font.GothamBold
		p.TextSize = 13
		p.ClearTextOnFocus = false
		n.rog(p, 6)
		p.Parent = rodzic
		return p
	end

	-- wiersz z liczbą: etykieta, −10, −1, pole, +1, +10
	local function liczba(rodzic: Instance, etykieta: string, start: number, min: number, maks: number): any
		local f = wiersz(rodzic, 30)
		local e = n.napis(f, etykieta, UDim2.new(1, -236, 1, 0), UDim2.new())
		e.TextYAlignment = Enum.TextYAlignment.Center
		local pole = poleTekstu(f, "", UDim2.fromOffset(68, 30), UDim2.new(1, -152, 0, 0))
		local w: any = { wartosc = start, ramka = f }
		function w.ustaw(v: number?)
			w.wartosc = math.clamp(math.floor(v or w.wartosc), min, maks)
			pole.Text = tostring(w.wartosc)
		end
		local kroki: any = { { -10, "−10", -232 }, { -1, "−1", -192 }, { 1, "+1", -80 }, { 10, "+10", -40 } }
		for _, x in kroki do
			n.przycisk(f, x[2], UDim2.fromOffset(36, 30), UDim2.new(1, x[3], 0, 0)).Activated:Connect(function()
				w.ustaw(w.wartosc + x[1])
			end)
		end
		pole.FocusLost:Connect(function()
			w.ustaw(tonumber(pole.Text))
		end)
		w.ustaw(start)
		return w
	end

	---------------------------------------------------------------- pasek na ekranie: powrót do panelu i sterowanie walką
	-- ScreenGui w folderze: odtwarzacz walki i scenki chowają tylko ekrany leżące wprost w PlayerGui
	local folder = Instance.new("Folder")
	folder.Name = "PanelAdminaTesty"
	local pasekGui = Instance.new("ScreenGui")
	pasekGui.Name = "Pasek"
	pasekGui.ResetOnSpawn = false
	pasekGui.DisplayOrder = 300
	pasekGui.Enabled = false
	pasekGui.Parent = folder
	local pasek = Instance.new("Frame")
	pasek.AnchorPoint = Vector2.new(0, 1)
	pasek.Position = UDim2.new(0, 8, 1, -8)
	pasek.Size = UDim2.fromOffset(330, 32)
	pasek.BackgroundTransparency = 1
	pasek.Parent = pasekGui
	local wroc = n.przycisk(pasek, "◀ Panel", UDim2.fromOffset(80, 32), UDim2.new())
	n.obwodka(wroc, C.akcent, 1)
	local pauza = n.przycisk(pasek, "Pauza", UDim2.fromOffset(74, 32), UDim2.fromOffset(84, 0))
	local dalej = n.przycisk(pasek, "+3 s", UDim2.fromOffset(60, 32), UDim2.fromOffset(162, 0))
	local koniec = n.przycisk(pasek, "Zakończ", UDim2.fromOffset(80, 32), UDim2.fromOffset(226, 0))
	koniec.BackgroundColor3 = Color3.fromRGB(120, 40, 50)

	local function schowajPanel(walka: boolean)
		n.zamknijOkno()
		pauza.Visible, dalej.Visible, koniec.Visible = walka, walka, walka
		pauza.Text = "Pauza"
		pasekGui.Enabled = true
	end

	---------------------------------------------------------------- odtwarzacz walki gry (ten sam egzemplarz modułu)
	local odtwarzacz: any = nil
	local function dajOdtwarzacz(): any
		if odtwarzacz == nil then
			local t = workspace:FindFirstChild("TestWalki2")
			local m = t and t:FindFirstChild("Moduly")
			local o = m and m:FindFirstChild("OdtwarzaczWalki2")
			if o and o:IsA("ModuleScript") then
				odtwarzacz = require(o)
			end
		end
		return odtwarzacz
	end
	local wstrzymana = false
	pauza.Activated:Connect(function()
		local o = dajOdtwarzacz()
		if o then
			wstrzymana = not wstrzymana
			o.wstrzymaj(wstrzymana)
			pauza.Text = if wstrzymana then "Graj" else "Pauza"
		end
	end)
	dalej.Activated:Connect(function()
		local o = dajOdtwarzacz()
		if o then
			o.przewin(3)
		end
	end)
	koniec.Activated:Connect(function()
		local o = dajOdtwarzacz()
		if o then
			o.zamknij()
		end
	end)
	wroc.Activated:Connect(function()
		local o = dajOdtwarzacz()
		if o and o.czyTrwa() then
			o.zamknij()
		end
		n.otworzOkno()
	end)

	local dane: any = nil -- „test_dane” z serwera (raz)
	local function wczytajDane(): boolean
		if dane == nil then
			local w = n.pytaj("test_dane")
			if not w.ok then
				return false
			end
			dane = w
		end
		return true
	end

	local function klasaGracza(): string
		local c = gracz:GetAttribute("Class")
		for silnik, gry in T.KLASA_GRY do
			if gry == c then
				return silnik
			end
		end
		return ""
	end

	---------------------------------------------------------------- WALKA
	local W: any = { kraina = "las", przeciwnik = "", bohater = "moj", klasa = "wojownik", um = {}, mana = false }
	do
		local strona = n.strona("Walka")
		local s = przewijana(strona, 74)
		naglowek(s, "Przeciwnik")
		local krainy = siatka(s, KRAINY, 84, function(k)
			W.kraina = k
			W.rysuj()
		end)
		local wrogowie = siatka(s, {}, 132, function(id)
			W.przeciwnik = id
			W.rysuj()
		end)
		local poziomWroga = liczba(s, "Poziom przeciwnika", 1, 1, 999)
		naglowek(s, "Bohater")
		local kto = siatka(s, { { "moj", "Mój bohater" }, { "wojownik", "Wojownik" }, { "zwiadowca", "Zwiadowca" }, { "mag", "Mag" } },
			100, function(k)
				W.bohater = if k == "moj" then "moj" else "wzor"
				W.klasa = if k == "moj" then klasaGracza() else k
				W.um = {}
				W.rysuj()
			end)
		local poziomBohatera = liczba(s, "Poziom bohatera wzorcowego", 10, 1, 999)
		local tytulUm = naglowek(s, "")
		local umiejetnosci = siatka(s, {}, 132, function(id)
			local i = table.find(W.um, id)
			if i then
				table.remove(W.um, i)
			elseif #W.um < (if dane then dane.sloty else 3) then
				table.insert(W.um, id)
			end
			W.rysuj()
		end)
		local opcje = wiersz(s, 30)
		local mana = n.przycisk(opcje, "", UDim2.new(0.5, -4, 1, 0), UDim2.new())
		mana.Activated:Connect(function()
			W.mana = not W.mana
			W.rysuj()
		end)
		local ziarno = poleTekstu(opcje, "ziarno (puste = losowe)", UDim2.new(0.5, -4, 1, 0), UDim2.new(0.5, 4, 0, 0))

		local walcz = n.przycisk(strona, "WALCZ", UDim2.new(0.5, -4, 0, 32), UDim2.new(0, 0, 1, -32))
		walcz.BackgroundColor3 = ZIELONY
		local symuluj = n.przycisk(strona, "Symuluj 200 walk", UDim2.new(0.5, -4, 0, 32), UDim2.new(0.5, 4, 1, -32))
		local info = n.napis(strona, "", UDim2.new(1, 0, 0, 36), UDim2.new(0, 0, 1, -70))
		info.TextSize = 12
		info.TextColor3 = C.akcent
		info.TextYAlignment = Enum.TextYAlignment.Center

		local narysowane = { kraina = "", klasa = "" }
		function W.rysuj()
			if dane == nil then
				return
			end
			if narysowane.kraina ~= W.kraina then
				narysowane.kraina = W.kraina
				local lista = {}
				for _, p in dane.przeciwnicy do
					if p.kraina == W.kraina then
						table.insert(lista, { p.id, (if p.ranga ~= "zwykly" then "★ " else "") .. p.nazwa })
					end
				end
				wrogowie.ustaw(lista)
				W.przeciwnik = if lista[1] then lista[1][1] else ""
			end
			if narysowane.klasa ~= W.klasa then
				narysowane.klasa = W.klasa
				local lista = {}
				for _, u in dane.umiejetnosci[W.klasa] or {} do
					table.insert(lista, { u.id, (if u.rodzaj == "super" then "★ " elseif u.rodzaj == "pasywna" then "(p) " else "") .. u.nazwa })
				end
				umiejetnosci.ustaw(lista)
			end
			krainy.zaznacz(function(k)
				return k == W.kraina
			end)
			wrogowie.zaznacz(function(k)
				return k == W.przeciwnik
			end)
			kto.zaznacz(function(k)
				return k == (if W.bohater == "moj" then "moj" else W.klasa)
			end)
			umiejetnosci.zaznacz(function(k)
				return table.find(W.um, k) ~= nil
			end)
			poziomBohatera.ramka.Visible = W.bohater ~= "moj"
			tytulUm.Text = string.format("Umiejętności: %s   (★ super, (p) pasywna)",
				if #W.um == 0 then "bez zmian" else string.format("%d z %d", #W.um, dane.sloty))
			mana.Text = "Pełna mana na start: " .. (if W.mana then "tak" else "nie")
			mana.BackgroundColor3 = if W.mana then WYBRANY else C.tlo2
		end

		local POWODY = { inna_klasa = "najpierw wybierz klasę w grze albo weź bohatera wzorcowego", brak_silnika = "brak Workspace/TestWalki2",
			brak_bohatera = "bohater jeszcze się wczytuje", zla_klasa = "nie masz jeszcze klasy — weź bohatera wzorcowego" }
		local function wsad(): any
			return { bohater = W.bohater, klasa = W.klasa, poziom = poziomBohatera.wartosc, umiejetnosci = W.um, pelnaMana = W.mana,
				przeciwnik = W.przeciwnik, poziomPrzeciwnika = poziomWroga.wartosc, ziarno = math.floor(tonumber(ziarno.Text) or 0) }
		end
		local function blad(powod: any): string
			return "Nie udało się: " .. (POWODY[powod] or tostring(powod))
		end

		function W.start(): any
			local o = dajOdtwarzacz()
			if o == nil then
				info.Text = blad("brak_silnika")
				return { ok = false, powod = "brak_silnika" }
			end
			if o.czyTrwa() or o.wolnaZa() > 0 then
				info.Text = "Poprzednia walka jeszcze trwa. Poczekaj chwilę."
				return { ok = false, powod = "walka_trwa" }
			end
			local w = n.pytaj("test_walka", wsad())
			if not w.ok then
				info.Text = blad(w.powod)
				return w
			end
			local k = kontener:WaitForChild("Testy"):WaitForChild("TestWalki2")
			k:SetAttribute("BiomAreny", W.kraina)
			k:SetAttribute("OstatniaOdmowa", nil)
			wstrzymana = false
			schowajPanel(true)
			task.spawn(function()
				local ok = o.uruchom(k, { klasa = W.klasa, przeciwnik = W.przeciwnik, poziom = tostring(poziomWroga.wartosc) }, {})
				while o.czyTrwa() do
					task.wait(0.2)
				end
				pauza.Visible, dalej.Visible, koniec.Visible = false, false, false
				local odmowa = k:GetAttribute("OstatniaOdmowa")
				info.Text = if ok then "Ostatnie ziarno: " .. tostring(kontener:GetAttribute("TestOstatnieZiarno") or "?")
					else "Walka nie ruszyła" .. (if odmowa then " (" .. tostring(odmowa) .. ")" else " — zobacz Output")
				if not ok then
					n.otworzOkno()
				end
			end)
			return w
		end
		walcz.Activated:Connect(W.start)

		local function strona_(p: any): string
			return string.format("życie %d, cios %d–%d, kryt. %d%%, unik %d%%", p.zycie, p.cios_min, p.cios_max, p.krytyk, p.unik)
		end
		function W.symuluj(): any
			info.Text = "Liczę…"
			local w = n.pytaj("test_symuluj", wsad())
			info.Text = if w.ok then string.format("Wygrane %d%% z %d, średnio %.1f tury. Bohater: %s. Wróg: %s.",
				math.floor(w.wygrane / w.ile * 100 + 0.5), w.ile, w.tury, strona_(w.gracz), strona_(w.wrog)) else blad(w.powod)
			return w
		end
		symuluj.Activated:Connect(W.symuluj)

		table.insert(zakladki, { nazwa = "Walka", pokaz = function()
			if not wczytajDane() then
				info.Text = blad("brak_silnika")
				return
			end
			if W.bohater == "moj" and W.klasa ~= klasaGracza() then
				W.klasa = klasaGracza()
				W.um = {}
			end
			if not W.byl then
				W.byl = true
				local l = gracz:GetAttribute("Level")
				poziomWroga.ustaw(if type(l) == "number" then l else 1)
			end
			W.rysuj()
		end })
		W.info, W.poziomWroga, W.poziomBohatera, W.ziarno = info, poziomWroga, poziomBohatera, ziarno
	end

	---------------------------------------------------------------- ANIMACJE
	local A: any = { klucz = "", aktor = nil, klip = "", predkosc = 1, petla = true, pauza = false, tor = nil }
	do
		local strona = n.strona("Animacje")
		local s = przewijana(strona, 0)
		naglowek(s, "Postać (stanie przed tobą)")
		local lista = siatka(s, {}, 112, function(k)
			A.postaw(k)
		end)
		naglowek(s, "Odtwarzanie")
		local predkosci = siatka(s, { { "0.1", "×0,1" }, { "0.25", "×0,25" }, { "0.5", "×0,5" }, { "1", "×1" }, { "2", "×2" } }, 54, function(k)
			A.predkosc = tonumber(k) or 1
			A.graj(A.klip)
		end)
		local ster = siatka(s, { { "petla", "Pętla" }, { "pauza", "Pauza" }, { "wstecz", "◀ klatka" }, { "naprzod", "klatka ▶" },
			{ "schowaj", "Schowaj" } }, 72, function(k)
			A.steruj(k)
		end)
		local info = n.napis(wiersz(s, 32), "", UDim2.fromScale(1, 1), UDim2.new())
		info.TextSize = 12
		naglowek(s, "Klipy")
		local klipy = siatka(s, {}, 176, function(k)
			A.pauza = false
			A.graj(k)
		end)

		local Aktorzy: any = nil
		local scena: Folder? = nil

		function A.rysuj()
			lista.zaznacz(function(k)
				return k == A.klucz
			end)
			klipy.zaznacz(function(k)
				return k == A.klip
			end)
			predkosci.zaznacz(function(k)
				return tonumber(k) == A.predkosc
			end)
			ster.zaznacz(function(k)
				return (k == "petla" and A.petla) or (k == "pauza" and A.pauza)
			end)
			local d = if A.aktor and A.klip ~= "" then A.aktor.klipy:dlugoscKlipu(A.klip) else nil
			info.Text = if d then string.format("%s: %.2f s%s", A.klip, d, if A.pauza then string.format(", stoi na %.2f s", A.czas or 0) else "")
				else "Wybierz postać, potem klip. Efekty umiejętności zobaczysz w zakładce Walka."
		end

		function A.graj(nazwa: string)
			if A.aktor == nil or nazwa == "" then
				A.rysuj()
				return
			end
			A.klip = nazwa
			if A.pauza then
				A.aktor.klipy:poza(nazwa, A.czas or 0)
			else
				local po = if A.petla then nil else A.aktor:maKlip("spoczynek")
				A.tor = A.aktor.klipy:graj(nazwa, { petla = A.petla, predkosc = A.predkosc, potem = po })
			end
			A.rysuj()
		end

		function A.schowaj()
			if A.aktor then
				A.aktor:zniszcz()
				A.aktor, A.tor = nil, nil
			end
			A.klucz, A.klip, A.pauza = "", "", false
		end

		function A.steruj(k: string)
			if k == "petla" then
				A.petla = not A.petla
				A.graj(A.klip)
			elseif k == "schowaj" then
				A.schowaj()
				klipy.ustaw({})
				A.rysuj()
			elseif A.aktor and A.klip ~= "" then
				if k == "pauza" then
					A.pauza = not A.pauza
					A.czas = if A.tor then A.tor.czas else 0
				else
					if not A.pauza then
						A.pauza = true
						A.czas = if A.tor then A.tor.czas else 0
					end
					A.czas = math.clamp((A.czas or 0) + (if k == "wstecz" then -1 else 1) / 30, 0, A.aktor.klipy:dlugoscKlipu(A.klip) or 0)
				end
				A.graj(A.klip)
			end
		end

		-- miejsce na ziemi przed graczem, w stronę, w którą patrzy kamera; większy potwór stoi dalej
		local function miejsce(rozmiar: Vector3): CFrame?
			local postac = gracz.Character
			local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
			local kam = workspace.CurrentCamera
			if not (hrp and hrp:IsA("BasePart") and kam) then
				return nil
			end
			local v = kam.CFrame.LookVector * Vector3.new(1, 0, 1)
			local przod = if v.Magnitude > 0.05 then v.Unit else Vector3.zAxis
			local bok = przod:Cross(Vector3.yAxis)
			local p = hrp.Position + przod * (7 + rozmiar.Magnitude * 0.6) + bok * (1 + rozmiar.X * 0.3)
			local par = RaycastParams.new()
			par.FilterType = Enum.RaycastFilterType.Exclude
			local pomin: any = { postac, scena }
			par.FilterDescendantsInstances = pomin
			local r = workspace:Raycast(p + Vector3.new(0, 12, 0), Vector3.new(0, -60, 0), par)
			local ziemia = if r then r.Position else p - Vector3.new(0, 3, 0)
			return CFrame.lookAt(ziemia, ziemia - przod)
		end

		function A.postaw(klucz: string): any
			A.schowaj()
			if scena == nil then
				local f = Instance.new("Folder")
				f.Name = "PanelAdminaPokaz"
				f.Parent = workspace
				scena = f
			end
			local ok, w = pcall(function()
				local a = Aktorzy.nowy(klucz, CFrame.new(0, -500, 0), { rodzic = scena })
				local cf = miejsce(a.model:GetExtentsSize())
				if cf then
					a:ustaw(cf)
				end
				return a
			end)
			if not ok then
				A.rysuj()
				info.Text = "Tej postaci nie da się pokazać: " .. tostring(w)
				klipy.ustaw({})
				return { ok = false, powod = tostring(w) }
			end
			A.aktor, A.klucz = w, klucz
			local nazwy = {}
			for nazwa, k in w.klipy.klipy do
				table.insert(nazwy, { nazwa, string.format("%s  %.1f s", nazwa, k.dlugosc) })
			end
			table.sort(nazwy, function(a, b)
				return a[1] < b[1]
			end)
			klipy.ustaw(nazwy)
			A.graj(w:maKlip("spoczynek") or "")
			return { ok = true, klipow = #nazwy }
		end

		table.insert(zakladki, { nazwa = "Animacje", bok = true, pokaz = function()
			if Aktorzy == nil then
				local t = workspace:FindFirstChild("TestWalki2")
				local m = t and t:FindFirstChild("Moduly")
				local a = m and m:FindFirstChild("Aktorzy")
				if not (a and a:IsA("ModuleScript") and wczytajDane()) then
					info.Text = "Brak Workspace/TestWalki2 — nie ma czego pokazać."
					return
				end
				Aktorzy = require(a)
			end
			-- tabela aktorów + przeciwnicy krain, których aktorów dopisuje w grze ich własny pakiet (Pustynia, Góry)
			local wpisy, byli = {}, {}
			local function dodaj(id: string, nazwa: string)
				if not byli[id] and Aktorzy.wpis(id) then
					byli[id] = true
					table.insert(wpisy, { id, nazwa })
				end
			end
			for _, k in KLASY do
				dodaj(k[1], k[2])
			end
			for _, p in dane.przeciwnicy do
				dodaj(p.id, p.nazwa)
			end
			for _, k in Aktorzy.kolejnosc do
				dodaj(k, k)
			end
			lista.ustaw(wpisy)
			A.liczba = #wpisy
			A.rysuj()
		end })
	end

	---------------------------------------------------------------- SCENY
	local Sc: any = { jajko = "jajko_lesne", dodatek = 0 }
	do
		local strona = n.strona("Sceny")
		local s = przewijana(strona, 26)
		local info = n.napis(strona, "", UDim2.new(1, 0, 0, 24), UDim2.new(0, 0, 1, -24))
		info.TextSize = 12
		info.TextColor3 = C.akcent
		local function zSerwera(akcja: string, arg: string, co: string): any
			info.Text = co .. "…"
			local w = n.pytaj(akcja, arg)
			if w.ok then
				info.Text = ""
				schowajPanel(false)
			else
				info.Text = co .. " — nie udało się: " .. (POWODY[w.powod] or tostring(w.powod))
			end
			return w
		end

		function Sc.awans()
			-- poziom podnosimy tylko u tego klienta, na chwilę: scenkę odpala AwansClient, serwer o niczym nie wie
			local l = gracz:GetAttribute("Level")
			if type(l) ~= "number" then
				return
			end
			Sc.dodatek += 1
			schowajPanel(false)
			gracz:SetAttribute("Level", l + Sc.dodatek)
			task.delay(1, function()
				gracz:SetAttribute("Level", l)
			end)
		end
		function Sc.dobicie()
			local k = workspace:FindFirstChild("DobiciaUnique")
			local e = k and k:FindFirstChild("Pokaz")
			local postac = gracz.Character
			local kam = workspace.CurrentCamera
			if e and e:IsA("BindableEvent") and postac and kam then
				local v = kam.CFrame.LookVector * Vector3.new(1, 0, 1)
				schowajPanel(false)
				e:Fire("unique_smok", postac:GetPivot().Position - Vector3.new(0, 3, 0) + (if v.Magnitude > 0.05 then v.Unit else Vector3.zAxis) * 14)
			else
				info.Text = "Brak skryptu dobić Unique"
			end
		end
		naglowek(s, "Efekty")
		siatka(s, { { "awans", "Awans na poziom" }, { "dobicie", "Dobicie: Miecz Gromu" } }, 160, function(k)
			if k == "awans" then
				Sc.awans()
			else
				Sc.dobicie()
			end
		end)

		naglowek(s, "Wyklucie peta (bez zakupu; jajko musi być blisko, w razie czego najpierw teleport)")
		local jajka, pety
		function Sc.wybierzJajko(id: string): number
			Sc.jajko = id
			jajka.zaznacz(function(k)
				return k == id
			end)
			local f: any = RS:FindFirstChild("JajkoKorowe")
			local ok, w = pcall(function()
				return f:InvokeServer("info", id)
			end)
			local lista = {}
			if ok and type(w) == "table" and w.ok then
				for _, p in w.szanse do
					table.insert(lista, { p.pet, string.format("%s (%s)", tostring(p.nazwa), tostring(p.rzadkoscNazwa or p.rzadkosc)) })
				end
			end
			pety.ustaw(lista)
			info.Text = if #lista == 0 then "Serwer nie podał petów tego jajka" else ""
			return #lista
		end
		function Sc.wyklucie(pet: string)
			schowajPanel(false)
			workspace:SetAttribute("JajkoTestPokazu", "")
			workspace:SetAttribute("JajkoTestPokazu", Sc.jajko .. ":" .. pet)
		end
		jajka = siatka(s, JAJKA, 84, function(id)
			Sc.wybierzJajko(id)
		end)
		pety = siatka(s, {}, 176, function(pet)
			Sc.wyklucie(pet)
		end)

		naglowek(s, "Przelot krainy (scenka wejścia)")
		siatka(s, KRAINY, 84, function(k)
			zSerwera("test_przelot", k, "Przelot")
		end)
		naglowek(s, "Teleport")
		local cele = table.clone(KRAINY)
		table.insert(cele, 1, { "miasteczko", "Miasteczko" })
		siatka(s, cele, 84, function(k)
			zSerwera("test_teleport", k, "Teleport")
		end)
		table.insert(zakladki, { nazwa = "Sceny", pokaz = function()
			Sc.wybierzJajko(Sc.jajko)
		end })
	end

	---------------------------------------------------------------- OKNA
	local O: any = {}
	do
		local strona = n.strona("Okna")
		local s = przewijana(strona, 0)
		naglowek(s, "Okna gry (poprzednie zamyka się samo; od Mistrza Gier wyjdź guzikiem LEAVE)")
		local wpisy, po = {}, {}
		for _, o in OKNA do
			local klucz = o[2] .. "_" .. o[3]
			table.insert(wpisy, { klucz, o[1] })
			po[klucz] = o
		end
		-- zamyka otwarte okna drogami gry i czeka na koniec ich animacji, żeby kolejne nie leżało na poprzednim
		local function zamknijOkna()
			local pg = gracz:FindFirstChildOfClass("PlayerGui")
			local hud = RS:FindFirstChild("HUDButtonPressed")
			if not (pg and hud and hud:IsA("BindableEvent")) then
				return
			end
			local menu = pg:FindFirstChild("MenuKolowe")
			if menu then
				menu:ClearAllChildren()
			end
			for nazwa, przycisk in PRZELACZANE do
				local g = pg:FindFirstChild(nazwa)
				if g and g:IsA("ScreenGui") and g.Enabled then
					-- okienka nad oknem (szanse, księga czarów) nie znikają razem z nim
					for _, d in g:GetDescendants() do
						if d:IsA("TextButton") and d.ZIndex == 50 and d.Text == "" and d:GetAttribute("BezDzwieku") == true then
							d:Destroy()
						end
					end
					hud:Fire(przycisk)
				end
			end
			hud:Fire("ZamknijOkna")
			local tablica = pg:FindFirstChild("OknoQuestow")
			if tablica and tablica:IsA("ScreenGui") then
				tablica.Enabled = false
			end
			local t0 = os.clock()
			local otwarte = true
			while otwarte and os.clock() - t0 < 0.8 do
				otwarte = false
				for _, nazwa in ZAMYKANE do
					local g = pg:FindFirstChild(nazwa)
					if g and g:IsA("ScreenGui") and g.Enabled then
						otwarte = true
					end
				end
				if otwarte then
					task.wait()
				end
			end
		end
		function O.otworz(klucz: string): any
			local o = po[klucz]
			local e = o and RS:FindFirstChild(o[2])
			if not (e and e:IsA("BindableEvent")) then
				return { ok = false, powod = "brak_zdarzenia" }
			end
			schowajPanel(false)
			zamknijOkna()
			if o[3] == "Teleport" and gracz:GetAttribute("TeleportOdblokowany") ~= true then
				-- podgląd mapy bez zdobytego gemu: atrybut tylko u tego klienta, serwer nadal odmówi przeniesienia
				gracz:SetAttribute("TeleportOdblokowany", true)
			end
			e:Fire(o[3])
			return { ok = true }
		end
		siatka(s, wpisy, 142, function(k)
			O.otworz(k)
		end)
		naglowek(s, "Wszystkie ekrany (surowe włączanie, bez danych i logiki okna)")
		local ekrany: any = nil
		local function odswiez()
			local pg = gracz:FindFirstChildOfClass("PlayerGui")
			local lista = {}
			local dzieci = if pg then pg:GetChildren() else {}
			for _, g in dzieci do
				if g:IsA("ScreenGui") and g.Name ~= "PanelAdmina" then
					table.insert(lista, { g.Name, g.Name })
				end
			end
			table.sort(lista, function(a, b)
				return a[1] < b[1]
			end)
			ekrany.ustaw(lista)
			ekrany.zaznacz(function(k)
				local g = pg and pg:FindFirstChild(k)
				return g ~= nil and g:IsA("ScreenGui") and g.Enabled
			end)
		end
		ekrany = siatka(s, {}, 142, function(k)
			local pg = gracz:FindFirstChildOfClass("PlayerGui")
			local g = pg and pg:FindFirstChild(k)
			if g and g:IsA("ScreenGui") then
				g.Enabled = not g.Enabled
			end
			odswiez()
		end)
		table.insert(zakladki, { nazwa = "Okna", pokaz = odswiez })
	end

	---------------------------------------------------------------- DANE
	local D: any = { widoczne = false }
	do
		local strona = n.strona("Dane")
		local s = przewijana(strona, 26)
		local info = n.napis(strona, "", UDim2.new(1, 0, 0, 24), UDim2.new(0, 0, 1, -24))
		info.TextSize = 12
		info.TextColor3 = C.akcent
		function D.ustaw(pole: string, wartosc: any): any
			local w = n.pytaj("test_ustaw", { pole = pole, wartosc = wartosc })
			info.Text = if w.ok then "Zmienione: " .. tostring(w.atrybut) .. " = " .. tostring(w.wartosc) else "Nie udało się: " .. tostring(w.powod)
			D.rysuj()
			return w
		end
		naglowek(s, "Zmiana danych (zapis Studio, nie zapis z opublikowanej gry)")
		local etykiety = {}
		for _, x in { { "poziom", "Poziom", "Level" }, { "xp", "XP", "XP" }, { "rybki", "Rybki", "Gold" }, { "diamenty", "Diamenty", "Gems" } } do
			local f = wiersz(s, 30)
			local e = n.napis(f, "", UDim2.new(1, -200, 1, 0), UDim2.new())
			e.TextYAlignment = Enum.TextYAlignment.Center
			etykiety[x[3]] = { e, x[2] }
			local pole = poleTekstu(f, "nowa wartość", UDim2.fromOffset(118, 30), UDim2.new(1, -196, 0, 0))
			n.przycisk(f, "Ustaw", UDim2.fromOffset(74, 30), UDim2.new(1, -74, 0, 0)).Activated:Connect(function()
				local v = tonumber(pole.Text)
				if v then
					pole.Text = ""
					D.ustaw(x[1], math.floor(v))
				else
					info.Text = "Wpisz liczbę"
				end
			end)
		end
		naglowek(s, "Klasa")
		local klasy = siatka(s, KLASY, 100, function(k)
			D.ustaw("klasa", k)
		end)
		naglowek(s, "Rasa")
		local rasy = siatka(s, {}, 84, function(k)
			D.ustaw("rasa", k)
		end)
		naglowek(s, "Pokonani Strażnicy (otwierają następną krainę)")
		local straznicy = siatka(s, KRAINY, 84, function(k)
			D.ustaw("straznik_" .. k, gracz:GetAttribute(T.STRAZNICY[k]) ~= true)
		end)
		naglowek(s, "Załóż komplet sprzętu krainy (Epic, dla twojej klasy)")
		siatka(s, KRAINY, 84, function(k)
			local w = n.pytaj("test_sprzet", k)
			info.Text = if w.ok then string.format("Sprzęt dodany: %d szt.", w.ile or 0) else "Nie udało się: " .. tostring(w.powod)
		end)
		local cofnij = n.przycisk(wiersz(s, 32), "Cofnij zmiany danych z tej sesji", UDim2.fromScale(1, 1), UDim2.new())
		function D.cofnij(): any
			local w = n.pytaj("test_cofnij")
			info.Text = if w.ok then "Cofnięte. Dodany sprzęt zostaje." elseif w.powod == "nic_do_cofniecia" then "Nic nie było zmienione"
				else "Nie udało się: " .. tostring(w.powod)
			D.rysuj()
			return w
		end
		cofnij.Activated:Connect(D.cofnij)
		naglowek(s, "Wszystkie atrybuty gracza")
		local szukaj = poleTekstu(wiersz(s, 30), "szukaj…", UDim2.fromScale(1, 1), UDim2.new())
		local ramka = wiersz(s, 0)
		ramka.AutomaticSize = Enum.AutomaticSize.Y
		local atrybuty = n.napis(ramka, "", UDim2.fromScale(1, 0), UDim2.new())
		atrybuty.AutomaticSize = Enum.AutomaticSize.Y
		atrybuty.Font = Enum.Font.Code
		atrybuty.TextSize = 12

		local function skroc(v: any): string
			local t = tostring(v)
			return if #t > 90 then string.sub(t, 1, 90) .. "…" else t
		end
		function D.rysuj()
			for a, x in etykiety do
				x[1].Text = x[2] .. ": " .. tostring(gracz:GetAttribute(a))
			end
			klasy.zaznacz(function(k)
				return T.KLASA_GRY[k] == gracz:GetAttribute("Class")
			end)
			rasy.zaznacz(function(k)
				return k == gracz:GetAttribute("Race")
			end)
			straznicy.zaznacz(function(k)
				return gracz:GetAttribute(T.STRAZNICY[k]) == true
			end)
			local szukane = string.lower(szukaj.Text)
			local w = {}
			for a, v in gracz:GetAttributes() do
				if szukane == "" or string.find(string.lower(a), szukane, 1, true) then
					table.insert(w, a .. " = " .. skroc(v))
				end
			end
			table.sort(w)
			atrybuty.Text = table.concat(w, "\n")
		end
		szukaj:GetPropertyChangedSignal("Text"):Connect(D.rysuj)
		local czeka = false
		gracz.AttributeChanged:Connect(function()
			if D.widoczne and not czeka then
				czeka = true
				task.delay(0.3, function()
					czeka = false
					if D.widoczne then
						D.rysuj()
					end
				end)
			end
		end)
		table.insert(zakladki, { nazwa = "Dane", pokaz = function()
			D.widoczne = true
			if wczytajDane() and next(rasy.przyciski) == nil then
				local w = {}
				for _, r in dane.rasy do
					table.insert(w, { r, r })
				end
				rasy.ustaw(w)
			end
			D.rysuj()
		end, schowaj = function()
			D.widoczne = false
		end })
	end

	folder.Parent = gracz:WaitForChild("PlayerGui")

	-- wejście prób w Play (KlientPanelu, blok @proby): te same funkcje, które wołają przyciski
	local function steruj(co: string, a: any): any
		if co == "walka" then
			for k, v in a or {} do
				if k == "poziomPrzeciwnika" then
					W.poziomWroga.ustaw(v)
				elseif k == "poziom" then
					W.poziomBohatera.ustaw(v)
				elseif k == "ziarno" then
					W.ziarno.Text = tostring(v)
				elseif k ~= "przeciwnik" then
					W[k] = v
				end
			end
			W.rysuj()
			if a and a.przeciwnik then
				W.przeciwnik = a.przeciwnik
				W.rysuj()
			end
			return W.start()
		elseif co == "symuluj" then
			return W.symuluj()
		elseif co == "stan" then
			local o = dajOdtwarzacz()
			local st = if o then o.stan() else {}
			local k = kontener.Testy.TestWalki2
			return { trwa = o ~= nil and o.czyTrwa(), faza = st.faza, tau = st.tau, arena = k:GetAttribute("OstatniaArena"),
				pasek = pasekGui.Enabled, info = W.info.Text, postaci = A.liczba, klip = A.klip, klucz = A.klucz }
		elseif co == "przewin" then
			dajOdtwarzacz().przewin(a)
		elseif co == "zakoncz" then
			dajOdtwarzacz().zamknij()
		elseif co == "postac" then
			return A.postaw(a)
		elseif co == "klip" then
			A.pauza = false
			A.graj(a)
		elseif co == "klatka" then
			A.steruj("naprzod")
			return { czas = A.czas, pauza = A.pauza }
		elseif co == "okno" then
			return O.otworz(a)
		elseif co == "jajko" then
			return { pety = Sc.wybierzJajko(a) }
		elseif co == "wyklucie" then
			Sc.wyklucie(a)
		elseif co == "awans" then
			Sc.awans()
		elseif co == "dobicie" then
			Sc.dobicie()
		elseif co == "ustaw" then
			return D.ustaw(a[1], a[2])
		elseif co == "cofnij" then
			return D.cofnij()
		end
		return { ok = true }
	end

	return { zakladki = zakladki, steruj = steruj, naOtwarcie = function()
		pasekGui.Enabled = false
	end }
end

return M
