--!strict
--[[
	OknoQuestowClient — okno tablicy questów (Paweł 25.11: tablica w miasteczku zamiast rankingu). Serwer:
	src/server/Questy.server.luau (liczy postęp, pilnuje limitu śledzonych i wypłaca nagrody — klient tylko pokazuje
	i wysyła „sledz” / „odbierz”).

	Od 10.12.2026 wygląd Candy Sky według makiety 25 (Paweł: „musimy jeszcze zrobić tę kartę questów u karczmarza,
	bo dalej widzę starą”): rama okna z CandyRama (baner QUEST BOARD, X), lewa kolumna z kaflami DAILY / GOALS,
	TRACKED n/3 i czasem do nowych questów, wiersze questów z medalem, nazwą, opisem, paskiem postępu, nagrodą
	i przyciskiem TRACK / UNTRACK / CLAIM / DONE; nad wierszami CLAIM ALL, gdy czekają co najmniej dwie nagrody. Części: Shared.CandyKit.Questy (tools/questy_candy_czesci.py),
	podgląd złożenia tools/questy_candy_podglad.py (ten sam układ, ekran projektu 1920 × 1080). Okno buduje się
	tutaj — zawartość src/gui/OknoQuestow jest zastępowana przy starcie.

	Otwieranie: E przy karczmarzu (pakiet Karola woła ReplicatedStorage.OknoMiejsca:Fire("tablica"); atrybut
	tablica = true wyłącza jego dymek „ranking wkrótce”). Zamyka X, Esc, tło albo odejście.

	Ten skrypt karmi też szufladę (ReplicatedStorage.QuestyPanel "ustaw") — także gdy okno jest zamknięte:
	serwer po zmianie postępu wysyła nowy stan przez QuestyZdarzenia.

	Lico tablicy w świecie: u gracza (lokalnie, w czasie gry) ranking Karola na tablicy jest wyłączony i w jego miejscu
	wisi nasz napis „QUEST BOARD”, a podpowiedź E mówi „Quests”. Pliki i obiekty Karola w Studio bez zmian — docelowo
	powinien to przełączyć jego pakiet (pytanie w sejfie).

	15.12.2026 (D-280, Karol: więcej questów; zmiana w pliku Pawła w porozumieniu, D-275): wierszy jest tyle, ile questów
	(8 dziennych, 24 cele), w przewijanej liście „Lista” (ScrollingFrame w tym samym miejscu co dawne 6 wierszy) — przy
	więcej niż 6 wierszach lista się przewija (palcem na telefonie). Kolejność: najpierw do odebrania (CLAIM), potem
	w toku, na końcu odebrane (DONE).

	16.12.2026 (Karol, D-292, uwagi z gry): bez pigułki TRACKED n/3 i bez napisu „New quests in …” — kafle DAILY i GOALS
	wypełniają lewą kolumnę; zadania dzienne nie mają TRACK (zmieniają się co dobę — wystarczy wykonać i odebrać), tylko
	CLAIM / DONE; większy opis zadania (na komputerze do 32 px projektu zamiast 23, na telefonie do 18 pkt zamiast 15).
	Wykrzyknik: czerwone „!” na kaflu karty, w której coś czeka na odbiór, atrybut gracza Wykrzyknik_Questy (rysuje go
	src/client/Wykrzykniki.client.luau na zakładce szuflady questów) i „!” nad karczmarzem (punkt „E karczma”).
	Karol 20.12 (zadanie: kropki alertów / strzałki poradnika): ten sam „!” także wtedy, gdy szuflada jest pusta (nic nie
	jest śledzone), a na karcie GOALS jest cel do wzięcia — poza poradnikiem (doWziecia).
	Paweł 22.12 (uwaga Karola: „Gdy mogę zabrać questy – powinien być wykrzyknik”): znak także przy częściowo pełnej
	szufladzie — dopóki jest wolne miejsce (stan.maks) i cel do wzięcia. Znak nad karczmarzem rysuje się na wierzchu
	(AlwaysOnTop): od strony placu zasłaniała go wisząca lampa.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("OknoQuestow") :: ScreenGui
local F = RS:WaitForChild("Questy") :: RemoteFunction
local Z = RS:WaitForChild("QuestyZdarzenia") :: RemoteEvent

local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local Liczby = require(RS:WaitForChild("Shared"):WaitForChild("Liczby")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local C = require(script.Parent:WaitForChild("CandyMale")) :: any
local Q = Kit.Questy
local new = Rama.new

local WIERSZY = 5 -- tyle wierszy mieści się bez przewijania (Karol 16.12, D-292: 5 zamiast 6 — miejsce na większy opis)
local IKONY = { fish = "rbxassetid://140692028894580", gems = Kit.Okna.Sklep.Diament[1] }
local ZLOTY = Color3.fromRGB(255, 194, 61)
local SRODEK = Vector2.new(0.5, 0.5)
local PRZYCISK = {
	track = { Kit.Male.Pigulka.Zielona, "TRACK" },
	untrack = { Q.PigulkaNiebieska, "UNTRACK" },
	claim = { Kit.Male.Pigulka.Zolta, "CLAIM" },
	-- Karol 26.12.2026 (zadanie: uwagi z telefonu, „przycisk Done jest źle wycięty”): grafika Q.PigulkaSzara ma poszarpany
	-- obrys (dziury w wycięciu), więc DONE to czysta biała pigułka zabarwiona na szaro (SZARY)
	done = { Kit.Male.Pigulka.Biala, "DONE" },
}
local SZARY = Color3.fromRGB(196, 202, 214)

local stan: any = nil
local karta = "dzienne" -- "dzienne" | "osiagniecia"
local otwarte, czeka = false, false
local miejsceOtwarcia: Vector3? = nil

local function bindable(name: string): BindableEvent
	local e = RS:FindFirstChild(name)
	if not e then
		e = Instance.new("BindableEvent")
		e.Name = name
		e.Parent = RS
	end
	return e :: BindableEvent
end
local okna = bindable("OknoMiejsca")
okna:SetAttribute("tablica", true)

------------------------------------------------------------ okno (układ z makiety 25, piksele ekranu 1920 × 1080)
local r = Rama.zbuduj(gui, {
	tytul = "QUEST BOARD",
	licznikRybek = true, -- Rybki gracza przed X (Paweł 14.12.2026)
	przyZamknieciu = function()
		otwarte = false
	end,
})
local panel, P = r.panel, r.P

-- lewa kolumna: panel i dwa kafle DAILY / GOALS na całą wysokość (Karol 16.12, D-292: bez TRACKED i licznika doby)
Rama.plytka(panel, Q.Panel, { Name = "LewaKolumna", Position = P(205, 245), Size = UDim2.fromOffset(300, 680), ZIndex = 3 }, 40, 0.7)
local KAFEL_H = 310
local function kafel(nazwa: string, y: number, ikona: any, tekst: string): ImageButton
	local b = Rama.plytka(panel, Q.ZakladkaNiebieska, { Name = nazwa, Position = P(225, y), Size = UDim2.fromOffset(260, KAFEL_H), ZIndex = 4 },
		55, 0.6, "ImageButton")
	new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = ikona[1], ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = UDim2.fromOffset(130, 128), Size = UDim2.fromOffset(170, 170), ZIndex = 5 }, b)
	Rama.napis(b, tekst, { Name = "Label", AnchorPoint = SRODEK, Position = UDim2.fromOffset(130, 258), Size = UDim2.fromOffset(220, 52), ZIndex = 5 }, 48, 4)
	Rama.sprezyna(b)
	-- „!”: w tej karcie coś czeka na odbiór (D-292)
	local znak = new("Frame", { Name = "Wykrzyknik", AnchorPoint = SRODEK, Position = UDim2.fromOffset(232, 30), Size = UDim2.fromOffset(62, 62),
		BackgroundColor3 = Color3.fromRGB(232, 56, 64), ZIndex = 7, Visible = false }, b)
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, znak)
	new("UIStroke", { Color = Color3.new(1, 1, 1), Thickness = 3 }, znak)
	Rama.napis(znak, "!", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.8, 0.8), ZIndex = 8 }, 44, 2)
	return b
end
local tabDaily = kafel("TabDaily", 265, Q.Slonce, "DAILY")
local tabGoals = kafel("TabGoals", 265 + KAFEL_H + 20, Q.Puchar, "GOALS")
local msg = Rama.tresc(panel, "", { Name = "Message", AnchorPoint = SRODEK, Position = P(1122, 968), Size = UDim2.fromOffset(1100, 30), ZIndex = 4 }, 24)

-- wiersze questów (wysokość dopasowana do liczby questów do WIERSZY, dalej stała i lista się przewija)
type Wiersz = { ramka: Frame, medal: ImageLabel, nazwa: TextLabel, opis: TextLabel, tor: ImageLabel, wypelnienie: ImageLabel,
	liczba: TextLabel, nagroda: TextLabel, waluta: ImageLabel, przycisk: ImageButton, napisPrz: TextLabel, ptaszek: ImageLabel,
	skala: UIScale, minWyp: UISizeConstraint }
local WX, WY0, WW, WY_KONIEC = 530, 245, 1185, 933
local wiersze: { Wiersz } = {}
local TLO_WIERSZA, TLO_ODEBRANE = Color3.fromRGB(252, 253, 255), Color3.fromRGB(230, 236, 245)
-- D-280: przewijana lista wierszy (pasek przewijania po prawej, poza wierszami)
local listaQ = new("ScrollingFrame", { Name = "Lista", BackgroundTransparency = 1, BorderSizePixel = 0, Position = P(WX, WY0),
	Size = UDim2.fromOffset(WW + 18, WY_KONIEC - WY0), CanvasSize = UDim2.new(), ScrollingDirection = Enum.ScrollingDirection.Y,
	ScrollBarThickness = 8, ScrollBarImageColor3 = Rama.NIEB_TXT, ZIndex = 3 }, panel)
local function nowyWiersz(i: number)
	-- Karol 26.12.2026 (zadanie: uwagi z telefonu, „słońce wychodzi poza granice”): wiersz był grafiką z drugą, wewnętrzną
	-- ramką, która przy wysokich wierszach telefonu rozpadała się na kawałki i przecinała medal. Teraz to gładka płytka
	-- z jednym obrysem, ostra w każdym rozmiarze.
	local ramka = new("Frame", { Name = "Row" .. i, Position = UDim2.fromOffset(0, 0), Size = UDim2.fromOffset(WW, 100), ZIndex = 3,
		BackgroundColor3 = TLO_WIERSZA, BorderSizePixel = 0, Visible = false }, listaQ)
	new("UICorner", { CornerRadius = UDim.new(0, 22) }, ramka)
	local obrysW = new("UIStroke", { Name = "ObrysOkna", Color = Color3.fromHex("1C2D57"), Transparency = 0.08, Thickness = 2.5,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border, LineJoinMode = Enum.LineJoinMode.Round }, ramka)
	pcall(function() -- obrys do środka: lista przycina wszystko, co wystaje poza wiersz
		(obrysW :: any).BorderStrokePosition = (Enum :: any).BorderStrokePosition.Inner
	end)
	local w: any = { ramka = ramka }
	w.medal = new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = Q.Medal[1], ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		ZIndex = 4 }, ramka)
	w.nazwa = Rama.napis(ramka, "", { Name = "QuestName", AnchorPoint = Vector2.new(0, 0.5), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 }, 36, 3)
	w.opis = Rama.tresc(ramka, "", { Name = "Opis", AnchorPoint = Vector2.new(0, 0.5), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 }, 23)
	w.tor = C.pigulkaCzesc(ramka, Q.PasekTor, { Name = "Bar", ZIndex = 4 })
	w.wypelnienie = C.pigulkaCzesc(w.tor, Q.PasekZielony, { Name = "Fill", ZIndex = 5 })
	w.minWyp = new("UISizeConstraint", {}, w.wypelnienie) -- wypełnienie nie węższe niż jego wysokość (okrągłe końce)
	w.liczba = Rama.napis(ramka, "", { Name = "Progress", AnchorPoint = Vector2.new(0, 0.5), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 }, 26, 2)
	w.nagroda = Rama.napis(ramka, "", { Name = "Reward", AnchorPoint = Vector2.new(1, 0.5), TextXAlignment = Enum.TextXAlignment.Right,
		TextColor3 = ZLOTY, ZIndex = 4 }, 44, 4)
	w.waluta = new("ImageLabel", { Name = "RewardIcon", BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK, ZIndex = 4 }, ramka)
	w.przycisk = C.pigulkaCzesc(ramka, PRZYCISK.track[1], { Name = "Button", AnchorPoint = SRODEK, ZIndex = 4 }, "ImageButton")
	w.skala = new("UIScale", {}, w.przycisk)
	w.napisPrz = Rama.napis(w.przycisk, "", { Name = "Label", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.46),
		Size = UDim2.fromScale(0.74, 0.56), ZIndex = 5 }, 36, 3)
	w.ptaszek = new("ImageLabel", { Name = "Check", BackgroundTransparency = 1, Image = Kit.Ikona.Ptaszek, ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = SRODEK, Position = UDim2.fromScale(0.21, 0.46), Size = UDim2.fromScale(0.42, 0.42), SizeConstraint = Enum.SizeConstraint.RelativeYY,
		ZIndex = 5, Visible = false }, w.przycisk)
	wiersze[i] = w :: Wiersz
end
local klik: (number) -> ()
local function wierszNr(i: number): Wiersz
	if not wiersze[i] then
		nowyWiersz(i)
		wiersze[i].przycisk.Activated:Connect(function()
			klik(i)
		end)
	end
	return wiersze[i]
end
for i = 1, WIERSZY do
	wierszNr(i)
end

-- Karol 15.12, telefon: okno jest w pikselach projektu 1920 × 1080 i maleje z ekranem (UIScale panelu); na małym
-- telefonie (skala ok. 0,33) opis questu miał ok. 8 pkt, a przycisk ok. 24 pkt. Na ekranie, na którym okno jest mniejsze
-- niż SKALA_TELEFONU, wiersze są wyższe (TEL_WIERSZY na wysokość listy, reszta się przewija), opis może zająć dwa wiersze,
-- napisy są większe (cel ok. 14 pkt), a przycisk ma co najmniej 44 pkt wysokości.
local SKALA_TELEFONU = 0.5 -- telefony ok. 0,31–0,36; iPad 9 (0,56) i komputer — układ z makiety
local TEL_WIERSZY = 2.8 -- D-292: było 3,4 (większy opis)
local function skalaPanelu(): number
	local s = panel:FindFirstChildOfClass("UIScale")
	return if s then s.Scale else 1
end
local function naTelefonie(): boolean
	return skalaPanelu() < SKALA_TELEFONU
end
local function maksNapisu(t: TextLabel, px: number)
	local c = t:FindFirstChildOfClass("UITextSizeConstraint")
	if c then
		c.MaxTextSize = math.max(8, math.round(px))
	end
end

-- Karol 16.12, noc, telefon: napisy kafli DAILY / GOALS miały na telefonie 10–13 pkt. Kolumna ma tam tylko ok. 100 pkt
-- szerokości, więc napisy dostają wyższe pola (granice w punktach ekranu, jak w wierszach). iPad i komputer — makieta.
-- (16.12 wieczór, D-292: TRACKED n/3 i licznik doby usunięte.)
local function ulozKolumne()
	local tel = naTelefonie()
	local s = math.max(0.05, skalaPanelu())
	local function px(pkt: number): number
		return pkt / s
	end
	for _, b in { tabDaily, tabGoals } do
		local l = b:FindFirstChild("Label") :: TextLabel?
		if l then
			if tel then
				l.Position, l.Size = UDim2.fromOffset(130, 262), UDim2.fromOffset(250, math.min(px(21), 80))
				maksNapisu(l, 20)
			else
				l.Position, l.Size = UDim2.fromOffset(130, 258), UDim2.fromOffset(220, 52)
				maksNapisu(l, 48)
			end
		end
	end
end

-- Karol 2.01.2027 (zadanie: uwagi graczy): CLAIM ALL — pierwszy pas przewijanej listy, widoczny, gdy co najmniej dwa
-- questy (obie karty razem) czekają na odbiór; w poradniku ukryty (nagród nie da się wtedy odebrać). Nagrody wypłaca
-- serwer („odbierz_wszystko”), każdą tak jak pojedynczy CLAIM. Na telefonie co najmniej 46 pkt wysokości.
local wszystko = C.pigulkaCzesc(listaQ, PRZYCISK.claim[1], { Name = "ClaimAll", AnchorPoint = SRODEK, ZIndex = 4, Visible = false },
	"ImageButton")
Rama.sprezyna(wszystko, 0.03)
local wszystkoNapis = Rama.napis(wszystko, "CLAIM ALL", { Name = "Label", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.46),
	Size = UDim2.fromScale(0.84, 0.58), ZIndex = 5 }, 40, 3)
-- ustawia guzik i zwraca wysokość pasa, o którą schodzą wiersze (0 = guzika nie ma)
local function ulozWszystko(ile: number): number
	local widac = ile >= 2 and player:GetAttribute("PoradnikTrwa") ~= true
	wszystko.Visible = widac
	if not widac then
		return 0
	end
	local tel = naTelefonie()
	local h = if tel then math.max(72, 46 / math.max(0.05, skalaPanelu())) else 72
	wszystko.Position, wszystko.Size = UDim2.fromOffset(WW / 2, h / 2 + 4), UDim2.fromOffset(if tel then 680 else 440, h)
	wszystkoNapis.Text = string.format("CLAIM ALL (%d)", ile)
	maksNapisu(wszystkoNapis, if tel then 20 else 40)
	return h + 16
end

-- położenie elementów wiersza o wysokości h (gora = pas CLAIM ALL nad wierszami); litery siedzą nieco nad środkiem pola, więc nazwa stoi niżej (22.12: dotykała górnej krawędzi)
local function ulozWiersz(w: Wiersz, i: number, h: number, krok: number, gora: number)
	w.ramka.Position = UDim2.fromOffset(0, gora + (i - 1) * krok)
	w.ramka.Size = UDim2.fromOffset(WW, h)
	local cy = h / 2
	if naTelefonie() then -- Karol 15.12, telefon (opis wyżej)
		-- pola w pikselach projektu (okno ma UIScale s), granice napisów (UITextSizeConstraint) w punktach ekranu
		local s = math.max(0.05, skalaPanelu())
		local function px(pkt: number): number
			return pkt / s
		end
		w.medal.Position, w.medal.Size = UDim2.fromOffset(65, cy), UDim2.fromOffset(math.min(h * 0.62, 94), math.min(h * 0.62, 94)) -- Karol 26.12: 18 px od brzegu
		w.nazwa.Position, w.nazwa.Size = UDim2.fromOffset(124, h * 0.2), UDim2.fromOffset(560, math.min(h * 0.24, px(17)))
		maksNapisu(w.nazwa, 17)
		w.opis.TextWrapped = true
		w.opis.TextYAlignment = Enum.TextYAlignment.Center
		-- D-292: opis większy (do 18 pkt, było 15)
		w.opis.Position, w.opis.Size = UDim2.fromOffset(126, h * 0.53), UDim2.fromOffset(600, math.min(h * 0.44, px(40)))
		maksNapisu(w.opis, 18)
		local bh = math.max(14, h * 0.1)
		-- Karol 18.12 (zadanie: Tablica questów na telefonie): pasek krótszy (230 zamiast 300), a licznik szerszy (250 zamiast
		-- 170) — „5000 / 5000” zmniejszał się w wąskim polu do 8 px ekranu
		w.tor.Position, w.tor.Size = UDim2.fromOffset(124, h * 0.79), UDim2.fromOffset(230, bh)
		w.minWyp.MinSize = Vector2.new(bh, 0)
		w.liczba.Position, w.liczba.Size = UDim2.fromOffset(366, h * 0.79 + bh / 2), UDim2.fromOffset(250, math.min(h * 0.24, px(15)))
		maksNapisu(w.liczba, 14)
		w.nagroda.Position, w.nagroda.Size = UDim2.fromOffset(800, cy), UDim2.fromOffset(180, math.min(h * 0.4, px(24)))
		maksNapisu(w.nagroda, 22)
		w.waluta.Position, w.waluta.Size = UDim2.fromOffset(842, cy), UDim2.fromOffset(70, 70)
		local ph = math.min(h * 0.82, math.max(72, px(46))) -- cel dotyku 44 pkt
		w.przycisk.Position, w.przycisk.Size = UDim2.fromOffset(1031, cy), UDim2.fromOffset(262, ph)
		maksNapisu(w.napisPrz, 18)
		return
	end
	-- D-292 (Karol: „opisy dużo za małe”): TextWrapped = false przy TextScaled zbijał opis do MinTextSize (ok. 5 px na
	-- ekranie; pomiar w Studio 16.12: TextBounds 6 px bez zawijania, 28 px z zawijaniem) — zawijanie zostaje włączone
	w.opis.TextWrapped = true
	maksNapisu(w.nazwa, 36)
	maksNapisu(w.opis, 32) -- D-292: było 23
	maksNapisu(w.liczba, 26)
	maksNapisu(w.nagroda, 44)
	maksNapisu(w.napisPrz, 36)
	w.medal.Position, w.medal.Size = UDim2.fromOffset(64, cy), UDim2.fromOffset(h * 0.8, h * 0.8)
	w.nazwa.Position, w.nazwa.Size = UDim2.fromOffset(124, h * 0.25), UDim2.fromOffset(560, 40)
	w.opis.Position, w.opis.Size = UDim2.fromOffset(126, h * 0.51), UDim2.fromOffset(620, 36)
	local bh = math.max(14, h * 0.16)
	w.tor.Position, w.tor.Size = UDim2.fromOffset(124, h * 0.735), UDim2.fromOffset(330, bh)
	w.minWyp.MinSize = Vector2.new(bh, 0)
	w.liczba.Position, w.liczba.Size = UDim2.fromOffset(472, h * 0.735 + bh / 2), UDim2.fromOffset(150, 30)
	w.nagroda.Position, w.nagroda.Size = UDim2.fromOffset(800, cy), UDim2.fromOffset(180, 52)
	w.waluta.Position, w.waluta.Size = UDim2.fromOffset(842, cy), UDim2.fromOffset(60, 60)
	local ph = math.min(72, h * 0.6)
	w.przycisk.Position, w.przycisk.Size = UDim2.fromOffset(1031, cy), UDim2.fromOffset(262, ph)
end

------------------------------------------------------------ dane

-- szuflada po prawej: śledzone questy w kolejności wyboru
local function doSzuflady()
	if not stan then
		return
	end
	local wszystkie: { [string]: any } = {}
	for _, lista in ipairs({ stan.dzienne, stan.osiagniecia }) do
		for _, q in ipairs(lista) do
			wszystkie[q.id] = q
		end
	end
	local t = {}
	for _, id in ipairs(stan.sledzone) do
		local q = wszystkie[id]
		if q then
			table.insert(t, { nazwa = q.nazwa, opis = q.opis, postep = q.postep, cel = q.cel, nagroda = q.nagroda,
				waluta = q.waluta, gotowe = q.gotowe })
		end
	end
	task.spawn(function()
		local api = RS:WaitForChild("QuestyPanel", 30)
		if api and api:IsA("BindableFunction") then
			api:Invoke("ustaw", t)
		end
	end)
end

local function komunikat(t: string?)
	msg.Text = t or ""
end

-- D-280: kolejność w oknie — do odebrania, w toku (kolejność serwera), odebrane
local function widoczne(): { any }
	local lista = if karta == "dzienne" then stan.dzienne else stan.osiagniecia
	local t = {}
	for i, q in ipairs(lista) do
		table.insert(t, { q = q, i = i, grupa = if q.odebrane then 3 elseif q.gotowe then 1 else 2 })
	end
	table.sort(t, function(a, b)
		if a.grupa ~= b.grupa then
			return a.grupa < b.grupa
		end
		return a.i < b.i
	end)
	local w = {}
	for _, x in ipairs(t) do
		table.insert(w, x.q)
	end
	return w
end

-- D-292: ile zadań z listy jest wykonanych, a nieodebranych (liczba: CLAIM ALL, 2.01.2027)
local function ileCzeka(lista: { any }?): number
	local n = 0
	for _, q in ipairs(lista or {}) do
		if q.gotowe and not q.odebrane then
			n += 1
		end
	end
	return n
end
local function czekaNaOdbior(lista: { any }?): boolean
	return ileCzeka(lista) > 0
end

local function rysuj()
	ulozKolumne() -- Karol 16.12, noc, telefon
	-- wybrana karta żółta, druga niebieska (makieta 25)
	tabDaily.Image = (if karta == "dzienne" then Q.ZakladkaZolta else Q.ZakladkaNiebieska)[1]
	tabGoals.Image = (if karta == "osiagniecia" then Q.ZakladkaZolta else Q.ZakladkaNiebieska)[1]
	if not stan then
		for _, w in ipairs(wiersze) do
			w.ramka.Visible = false
		end
		wszystko.Visible = false
		return
	end
	local lista = widoczne()
	local krok = math.clamp((WY_KONIEC - WY0) / math.max(1, #lista), (WY_KONIEC - WY0) / WIERSZY, 140)
	if naTelefonie() then -- Karol 15.12, telefon: wyższe wiersze, lista się przewija
		krok = (WY_KONIEC - WY0) / TEL_WIERSZY
	end
	local h = krok - 9
	for i = 1, #lista do
		wierszNr(i)
	end
	local gora = ulozWszystko(ileCzeka(stan.dzienne) + ileCzeka(stan.osiagniecia))
	listaQ.CanvasSize = UDim2.fromOffset(0, gora + #lista * krok)
	for i, w in ipairs(wiersze) do
		local q = lista[i]
		w.ramka.Visible = q ~= nil
		if q then
			ulozWiersz(w, i, h, krok, gora)
			w.medal.Image = if karta == "dzienne" then Q.Medal[1] else Q.Puchar[1]
			w.medal.ImageColor3 = if q.odebrane then Color3.fromRGB(175, 180, 190) else Color3.new(1, 1, 1)
			w.ramka.BackgroundColor3 = if q.odebrane then TLO_ODEBRANE else TLO_WIERSZA
			w.nazwa.Text = string.upper(q.nazwa)
			w.opis.Text = q.opis
			local frac = if q.cel > 0 then math.clamp(q.postep / q.cel, 0, 1) else 0
			C.ustawCzesc(w.wypelnienie, if frac >= 1 then Q.PasekZolty else Q.PasekZielony)
			w.wypelnienie.Visible = frac > 0
			w.wypelnienie.Size = UDim2.new(frac, 0, 1, 0)
			w.liczba.Text = Liczby.ulamek(q.postep, q.cel)
			w.nagroda.Text = "+" .. Liczby.skrot(q.nagroda)
			w.waluta.Image = IKONY[q.waluta] or ""
			local st = if q.odebrane then "done" elseif q.gotowe then "claim" elseif q.sledzone then "untrack" else "track"
			C.ustawCzesc(w.przycisk, PRZYCISK[st][1])
			w.przycisk.ImageColor3 = if st == "done" then SZARY else Color3.new(1, 1, 1)
			w.napisPrz.Text = PRZYCISK[st][2]
			w.przycisk.Active = st ~= "done"
			-- D-292: zadania dzienne bez TRACK / UNTRACK — w toku bez przycisku, potem CLAIM i DONE
			w.przycisk.Visible = not (karta == "dzienne" and (st == "track" or st == "untrack"))
			w.ptaszek.Visible = st == "done"
			w.napisPrz.Position = if st == "done" then UDim2.fromScale(0.62, 0.46) else UDim2.fromScale(0.5, 0.46)
		end
	end
	-- D-292: „!” na kaflu karty, w której coś czeka na odbiór
	local znakD = tabDaily:FindFirstChild("Wykrzyknik") :: GuiObject
	local znakG = tabGoals:FindFirstChild("Wykrzyknik") :: GuiObject
	znakD.Visible = czekaNaOdbior(stan.dzienne)
	znakG.Visible = czekaNaOdbior(stan.osiagniecia)
end

-- Karol 15.12, telefon: zmiana skali okna (obrót, inne okno) — układ wierszy od nowa
do
	local s = panel:FindFirstChildOfClass("UIScale")
	if s then
		s:GetPropertyChangedSignal("Scale"):Connect(function()
			if otwarte then
				rysuj()
			end
		end)
	end
end

-- Karol 20.12 (zadanie: kropki alertów / strzałki poradnika) — testerzy: „kropka, gdy ma questy do zabrania i ma
-- puste”: szuflada pusta (żaden quest nie jest śledzony), a na karcie GOALS jest nieodebrany cel do wzięcia (TRACK).
-- Paweł 22.12 (uwaga Karola): nie tylko pusta szuflada — każde wolne miejsce w niej (stan.maks, dziś 3).
-- Zadania dzienne się nie liczą (bez TRACK, D-292). W trakcie poradnika bez tego powodu — krok „karczmarz” sam prowadzi
-- do tablicy (inaczej nad karczmarzem stałyby dwa znaki naraz).
local function doWziecia(): boolean
	if not stan or #(stan.sledzone or {}) >= (stan.maks or 3) or player:GetAttribute("PoradnikTrwa") == true then
		return false
	end
	for _, q in ipairs(stan.osiagniecia or {}) do
		if not q.odebrane and not q.sledzone then
			return true
		end
	end
	return false
end

-- D-292: „!” dla HUD (Wykrzykniki.client) i nad tablicą w karczmie — gdy jakieś zadanie czeka na odbiór
-- (Karol 20.12, zadanie: kropki alertów / strzałki poradnika: albo gdy w szufladzie jest wolne miejsce, a jest cel do wzięcia)
local function ustawWykrzyknik()
	local jest = stan ~= nil and (czekaNaOdbior(stan.dzienne) or czekaNaOdbior(stan.osiagniecia) or doWziecia())
	if player:GetAttribute("Wykrzyknik_Questy") ~= jest then
		player:SetAttribute("Wykrzyknik_Questy", jest)
	end
end
-- Karol 20.12 (zadanie: kropki alertów / strzałki poradnika): koniec poradnika — przelicz od razu
player:GetAttributeChangedSignal("PoradnikTrwa"):Connect(function()
	ustawWykrzyknik()
	if otwarte then
		rysuj() -- CLAIM ALL pojawia się dopiero po poradniku
	end
end)

local function przyjmij(w: any)
	if type(w) == "table" and w.ok then
		stan = w
		doSzuflady()
		ustawWykrzyknik()
		if otwarte then
			rysuj()
		end
	end
end

local function zapytaj(akcja: string, id: string?): any
	local ok, w = pcall(function()
		return F:InvokeServer(akcja, id)
	end)
	if not ok or type(w) ~= "table" then
		return nil
	end
	przyjmij(w)
	if w.tekst then
		komunikat(w.tekst)
	end
	return w
end

klik = function(i: number)
	if czeka or not stan then
		return
	end
	local lista = widoczne()
	local q = lista[i]
	if not q or q.odebrane then
		return
	end
	czeka = true
	komunikat("")
	local w = zapytaj(if q.gotowe then "odbierz" else "sledz", q.id)
	if w and w.ok and q.gotowe then
		local sc = wiersze[i].skala
		sc.Scale = 1.2
		TS:Create(sc, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
	czeka = false
end

-- Karol 2.01.2027 (zadanie: uwagi graczy): CLAIM ALL — jedno zapytanie, jeden komunikat z sumą nagród
wszystko.Activated:Connect(function()
	if czeka or not stan then
		return
	end
	czeka = true
	komunikat("")
	zapytaj("odbierz_wszystko")
	listaQ.CanvasPosition = Vector2.zero
	czeka = false
end)

-- Karol 18.12 (zadanie: Tablica questów na telefonie): rama okna na telefonie (wzór: kuźnia i okno maga) — X 112 px
-- projektu (ok. 37 px ekranu), większy licznik Rybek z „+” ok. 34 px, komunikat pod listą stałym rozmiarem ≥ 11 px
-- (był 24 px projektu, ok. 8 px ekranu). Wiersze questów i kafle DAILY / GOALS mają własny układ telefonu od 15–16.12
-- (ulozWiersz, ulozKolumne) — pomiar 18.12: napisy ≥ 11 px, przyciski ≥ 32 px. Układ wybiera się przy otwarciu okna;
-- na komputerze bez zmian (OknoTelefon przywraca pierwotne wartości).
local OknoTelefon = require(script.Parent:WaitForChild("OknoTelefon")) :: any
local TelRama = OknoTelefon.nowy()
local telUklad = false
local function ukladTelefonu()
	local tel = OknoTelefon.telefon()
	if tel == telUklad then
		return
	end
	telUklad = tel
	TelRama:przywroc()
	if tel then
		TelRama.aktywny = true
		TelRama:ustaw(r.zamknijPrzycisk, { Size = UDim2.fromOffset(112, 112) })
		local rybki = panel:FindFirstChild("Rybki")
		if rybki then
			TelRama:ustaw(rybki, { Position = P(1512, 133), Size = UDim2.fromOffset(330, 97) })
			TelRama:napis(rybki:FindFirstChild("Liczba"), 44, OknoTelefon.PX_MIN, { Size = UDim2.fromOffset(160, 62) })
			TelRama:ustaw(rybki:FindFirstChild("Plus"), { Size = UDim2.fromOffset(104, 110) })
		end
		TelRama:napis(msg, OknoTelefon.PX, OknoTelefon.PX_MIN, { Size = UDim2.fromOffset(1100, 46) })
	end
end

local function otworz()
	if otwarte and gui.Enabled then
		return
	end
	ukladTelefonu() -- Karol 18.12 (zadanie: Tablica questów na telefonie)
	otwarte = true
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
	miejsceOtwarcia = root and root.Position or nil
	komunikat("")
	rysuj()
	r.otworz()
	zapytaj("stan")
end

local function zamknij()
	if otwarte then
		r.zamknij()
	end
end

local function ustawKarte(nazwa: string)
	if karta ~= nazwa then
		karta = nazwa
		listaQ.CanvasPosition = Vector2.zero
		komunikat("")
		rysuj()
	end
end
tabDaily.Activated:Connect(function()
	ustawKarte("dzienne")
end)
tabGoals.Activated:Connect(function()
	ustawKarte("osiagniecia")
end)
-- inne okno może wyłączyć ScreenGui z zewnątrz — wtedy tablica jest zamknięta (inaczej E nie otwierało jej ponownie)
gui:GetPropertyChangedSignal("Enabled"):Connect(function()
	if not gui.Enabled then
		otwarte = false
	end
end)
okna.Event:Connect(function(id)
	if id == "tablica" then
		otworz()
	elseif id == "tablica_cele" then
		-- Karol 18.12 (zadanie: Tablica questów na telefonie): do prób — tablica od razu na karcie GOALS (narzędzie pomiaru
		-- okien na telefonie mierzy tak obie karty bez klikania)
		otworz()
		ustawKarte("osiagniecia")
	end
end)
Z.OnClientEvent:Connect(function(co: any, w: any)
	if co == "stan" then
		przyjmij(w)
	end
end)

-- pierwszy stan (szuflada po wejściu do gry) i odejście od tablicy
task.spawn(function()
	task.wait(2)
	zapytaj("stan")
	while true do
		task.wait(1)
		if otwarte then
			local char = player.Character
			local root = char and char:FindFirstChild("HumanoidRootPart") :: BasePart?
			if root and miejsceOtwarcia and (root.Position - miejsceOtwarcia).Magnitude > 16 then
				zamknij()
			end
		end
	end
end)

-- lico tablicy w świecie (lokalnie): nasz napis zamiast rankingu, „Quests” na podpowiedzi E
task.spawn(function()
	local gra = workspace:WaitForChild("MiasteczkoBazarGra", 120)
	if not gra then
		return
	end
	local tablica = gra:WaitForChild("Tablica", 30)
	local ekran = tablica and tablica:WaitForChild("Ekran", 30)
	while tablica and not ekran do -- część strumieniowana: dochodzi dopiero w miasteczku (Karol 26.12.2026)
		ekran = tablica:WaitForChild("Ekran", 30)
	end
	if ekran and ekran:IsA("BasePart") then
		local ranking = ekran:FindFirstChildWhichIsA("SurfaceGui")
		local sg = Instance.new("SurfaceGui")
		sg.Name = "QuestBoardFace"
		sg.Face = if ranking then ranking.Face else Enum.NormalId.Front
		sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		sg.PixelsPerStud = 40
		sg.LightInfluence = 0
		if ranking then
			ranking.Enabled = false
		end
		local function napis(tekst: string, y: number, h: number, kolor: Color3)
			local l = Instance.new("TextLabel")
			l.BackgroundTransparency = 1
			l.Position, l.Size = UDim2.fromScale(0.05, y), UDim2.fromScale(0.9, h)
			l.Text, l.TextColor3, l.TextScaled = tekst, kolor, true
			l.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
			local st = Instance.new("UIStroke")
			st.Thickness, st.Color = 3, Color3.fromRGB(26, 20, 16)
			st.Parent = l
			l.Parent = sg
		end
		napis("QUEST BOARD", 0.1, 0.34, Color3.fromRGB(255, 214, 90))
		napis("DAILY QUESTS & GOALS", 0.5, 0.16, Color3.new(1, 1, 1))
		-- podpis zależny od urządzenia (przegląd 30.11.2026: „PRESS E” na telefonie i padzie)
		local UIS = game:GetService("UserInputService")
		local podpis = if UIS.TouchEnabled and not UIS.KeyboardEnabled then "TAP TO OPEN"
			elseif UIS.GamepadEnabled and not UIS.KeyboardEnabled then "PRESS X" else "PRESS E"
		napis(podpis, 0.72, 0.16, Color3.fromRGB(252, 227, 176))
		sg.Parent = ekran
	end
	local punkty = gra:FindFirstChild("Punkty")
	local e = punkty and punkty:FindFirstChild("E tablica")
	local pp = e and e:FindFirstChildWhichIsA("ProximityPrompt", true)
	if pp then
		pp.ActionText = "Quests"
		pp.ObjectText = "Quest board"
	end
end)

-- D-292: czerwone „!” nad karczmarzem (okno questów otwiera E przy nim — MiasteczkoBazarGra/Punkty/„E karczma”), gdy
-- jakieś zadanie czeka na odbiór (atrybut Wykrzyknik_Questy). Tablica na placu to tylko ozdoba z rankingiem.
-- Karol 20.12 (zadanie: kropki alertów / strzałki poradnika): ten sam znak także przy pustej szufladzie i celu do wzięcia.
task.spawn(function()
	local gra = workspace:WaitForChild("MiasteczkoBazarGra", 120)
	local punkty = gra and gra:WaitForChild("Punkty", 30)
	if not punkty then
		return
	end
	-- Karol 26.12.2026 (zadanie: poprawki przed premierą): punkt E jest strumieniowany — na telefonie dochodzi dopiero blisko
	-- karczmy, a po dalekiej krainie znika i wraca jako nowa część (przypięcie niżej)
	local e = punkty:WaitForChild("E karczma", 30)
	while not e do
		e = punkty:WaitForChild("E karczma", 30)
	end
	local bb = Instance.new("BillboardGui")
	bb.Name = "WykrzyknikQuestow"
	bb.Size = UDim2.fromScale(2.4, 2.4)
	bb.LightInfluence = 0
	bb.MaxDistance = 160
	-- Karol 26.12.2026 (zadanie: uwagi z telefonu): z AlwaysOnTop znaku nie było widać w ogóle (próba w Play), a bez niego
	-- zasłaniała go lampa (Paweł 22.12) — dlatego stoi PRZOD studów bliżej ulicy, przed lampą
	bb.AlwaysOnTop = false
	local kolo = Instance.new("Frame")
	kolo.Size = UDim2.fromScale(1, 1)
	kolo.BackgroundColor3 = Color3.fromRGB(232, 56, 64)
	local rog = Instance.new("UICorner")
	rog.CornerRadius = UDim.new(0.5, 0)
	rog.Parent = kolo
	local obrys = Instance.new("UIStroke")
	obrys.Color, obrys.Thickness = Color3.new(1, 1, 1), 4
	obrys.Parent = kolo
	local znak = Instance.new("TextLabel")
	znak.BackgroundTransparency = 1
	znak.Size = UDim2.fromScale(1, 1)
	znak.Text, znak.TextScaled, znak.TextColor3 = "!", true, Color3.new(1, 1, 1)
	znak.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	znak.Parent = kolo
	kolo.Parent = bb
	bb.Adornee = e :: BasePart
	punkty.ChildAdded:Connect(function(c)
		if c.Name == "E karczma" and c:IsA("BasePart") then
			bb.Adornee = c
		end
	end)
	local GORA, PRZOD = 6.2, 5 -- studów nad punktem E (nad głową karczmarza) i przed nim, w stronę ulicy
	bb.StudsOffsetWorldSpace = Vector3.new(0, GORA, PRZOD)
	local function pokazZnak()
		bb.Enabled = player:GetAttribute("Wykrzyknik_Questy") == true
	end
	pokazZnak()
	player:GetAttributeChangedSignal("Wykrzyknik_Questy"):Connect(pokazZnak)
	bb.Parent = player:WaitForChild("PlayerGui")
	local t = 0
	while bb.Parent do -- lekkie podskakiwanie, tylko gdy widać
		t += task.wait(0.05)
		if bb.Enabled then
			bb.StudsOffsetWorldSpace = Vector3.new(0, GORA + math.abs(math.sin(t * 3)) * 0.5, PRZOD)
		end
	end
end)
