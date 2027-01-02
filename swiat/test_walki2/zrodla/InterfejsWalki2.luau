--[[
	InterfejsWalki2 — interfejs walki v2, tworzony w czasie działania w PlayerGui (nic w StarterGui). Wzór: v1
	(swiat/test_walki_roblox/zrodla/InterfejsWalki.luau) — ten sam komiksowy styl, kadr 16:9 z czarnymi pasami,
	paski życia z „duchem”, komiksowe napisy nad postaciami, baner, „POMIŃ”, panel wyniku z odliczaniem.

	Nowe w v2:
		• tabliczki z nazwą, poziomem i rangą przeciwnika, portret z pikseli dla każdego aktora;
		• (27.11.2026) potwory: portret z renderu z Blendera (moduł IkonyPotworow), piksele jako zapas;
		• pod paskiem ikony aktywnych efektów z licznikiem tur (i zapasem tarczy);
		• licznik tury pod „VS”, wstęga z nazwą użytej umiejętności;
		• przyciski tempa ×1 / ×2 / ×4 (wybór gracza, D-068) obok „POMIŃ” — duże, czytelne na telefonie;
		• panel wyniku z łupem z dziennika: Rybki (atrybut Gold, D-146), doświadczenie, tokeny krainy, Gem, Shard Ewolucji.

	10.12.2026 (Karol: „komponenty w tym stylu co Paweł zrobił do ekranu walk”) — skórka Candy Sky według makiet Pawła
	assets/makiety/candy-sky/36_walka.jpg i 37_walka_komponenty.jpg: karty walczących na płycie Okienko, portret w
	ramce, pigułki poziomu i rangi, tor paska życia z zestawu, kafelki efektów z ikonami zaklęć, pigułka TURN, wstęgi
	(FIGHT!, VICTORY!, DEFEAT, umiejętność) z pigułek zestawu, dymki-wybuchy z natywnych ramek, guziki-pigułki, karta
	wyniku z promieniami i kafelkami nagród. Części: moduł CandyWalki obok (CandyKit Pawła; bez niego wygląd zapasowy).
	Zachowanie, napisy, kolejność, nazwy elementów i haczyki prób bez zmian.

	Użycie: local ui = InterfejsWalki2.nowy(playerGui, Ustawienia) … ui:zniszcz()
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local TweenService = game:GetService("TweenService")
local GuiService = game:GetService("GuiService")
local ContextActionService = game:GetService("ContextActionService")
local ContentProvider = game:GetService("ContentProvider")
local TextService = game:GetService("TextService")

local Interfejs = {}
-- spacja (albo B na padzie) zamyka kartę wyniku; priorytet nad „POMIŃ” odtwarzacza (10001), który w tej fazie nic nie robi
local AKCJA_ZAMKNIJ_WYNIK = "TestWalki2ZamknijWynik"
local ZAMKNIJ_WYNIK_PO = 0.6 -- s od pokazania karty: podwójna spacja po POMIŃ nie zamknie jej, zanim gracz zobaczy łup
Interfejs.__index = Interfejs

local PROPORCJE = 16 / 9
local WYS_ODNIESIENIA = 720
local ZAPAS_TLA = 400 -- px: o tyle pasy, zasłona i przyciemnienie wychodzą poza obszar bezpieczny (do krawędzi ekranu)
local MIN_DOTYK = 44 -- pkt: najmniejszy cel dotyku (przyciski rzędu, NEXT / CLOSE)
local WYS_PRZYCISKOW = 0.115 -- wysokość rzędu przycisków w prawym dolnym rogu (ułamek kadru; opis przy _zbudujRzadPrzyciskow)
--[[ Karol 2.01.2027 (uwaga z gry 1.01: „Mniejsze UI podczas walki”): karty walczących, VS, licznik tury, przyciski, wstęga
	umiejętności, zapowiedzi pasywek i baner FIGHT! są mniejsze o współczynnik self.k. Na komputerze 0,7 dawnego rozmiaru,
	na telefonie 0,88 (mniej się nie da, bo liczba życia zeszłaby poniżej 12 punktów), pomiędzy — płynnie. Wszystkie
	wymiary i odstępy niżej są zapisane dla k = 1 i mnożone w _przelicz, _ulozStaty i _zakazane. ]]
local WYS_TABLICZKI = 0.2 -- wysokość karty walczącego (ułamek kadru, dla k = 1)
local MNIEJ_TELEFON, MNIEJ_KOMPUTER = 0.88, 0.7
local WYS_TELEFON, WYS_KOMPUTER = 430, 900 -- wysokość kadru w punktach: do tylu telefon, od tylu komputer
-- okno wyniku (15.12.2026, telefon): najmniejsza wysokość podpisu nagrody (pkt) i jego udział w wysokości okna — podpis
-- 0,24 kafla, kafel 0,215–0,25 karty, karta 0,86 okna (z przedmiotem za pierwszą wygraną rząd jest niższy: 0,044)
local MIN_NAPIS_WYNIKU = 14.5
local PODPIS_WYNIKU = 0.24 * 0.235 * 0.86
local kontener = script.Parent.Parent -- Workspace/TestWalki2

--[[ Emulacja ekranu telefonu (tylko testy): atrybut kontenera EmulacjaEkranu = Vector2 (rozmiar ekranu w punktach,
	np. 844 × 390 — telefon w poziomie). Interfejs układa się wtedy w prostokącie o tych proporcjach na środku okna
	(pomniejszonym, gdy okno Studio jest mniejsze), a kamera kadruje tak, jak na tym ekranie. Zrzut tego prostokąta
	pokazuje układ jak na telefonie; wielkość napisów w punktach = piksele ÷ skalaEmulacji. ]]
function Interfejs.ekran(): (number, number, number, number, number)
	local okno = workspace.CurrentCamera.ViewportSize
	local em = kontener:GetAttribute("EmulacjaEkranu")
	if typeof(em) == "Vector2" and em.X > 0 and em.Y > 0 then
		local f = math.min(1, okno.X / em.X, okno.Y / em.Y)
		local sz, wys = em.X * f, em.Y * f
		return (okno.X - sz) / 2, (okno.Y - wys) / 2, sz, wys, f
	end
	return 0, 0, okno.X, okno.Y, 1
end
local NAGLOWKI = Enum.Font.LuckiestGuy
local KOMIKS = Enum.Font.Bangers -- zostaje tylko w drugiej linii karteczki pasywki (dłuższy tekst)
local NAPISY = Enum.Font.LuckiestGuy -- liczby i napisy nad postaciami (28.11: jak reszta UI)

------------------------------------------------------------------ ikony z pikseli (8 × 8)
local IKONY = {
	wojownik = {
		paleta = { S = "#C9D2DE", s = "#8E99AB", R = "#E0413A", D = "#20242B", B = "#2F6FE0", O = "#8FF6FF" },
		mapa = { "..RRR...", ".SSSSSR.", "SSSSSSSR", "SDODDODS", "SSSsSSSS", "sSSsSSSs", ".sSSSSs.", "..BBBB.." },
	},
	zwiadowca = {
		paleta = { G = "#1F5A36", g = "#2A7A48", D = "#17121F", W = "#FFFFFF", C = "#F2C9A0" },
		mapa = { "...Gg...", "..GGGg..", ".GGGGGG.", "GGDDDDGG", "GDWDDWDG", "GGCCCCGG", ".GCCCCG.", "..gggg.." },
	},
	mag = {
		paleta = { P = "#7B4DFF", Y = "#FFD23F", O = "#FF9A2E", K = "#17121F", W = "#FFFFFF" },
		mapa = { "...PP...", "..PYPP..", ".PPPPPP.", "PPPPPPPP", ".OOOOOO.", ".OKOOKO.", ".OOWWOO.", "..OOOO.." },
	},
	-- Leśny Slime: kostka galarety z kiełkiem, duże oczy z błyskiem, rumieńce (swiat/postacie/lesny_slime.py)
	lesny_slime = {
		paleta = { G = "#7EDB57", g = "#5CB842", K = "#17121F", W = "#FAFFF0", R = "#FF8DA1", L = "#A6E34F" },
		mapa = { "...LL...", "GGGGGGGG", "GGGGGGGG", "GKWGGKWG", "GKKGGKKG", "RGGGGGGR", "GGGKKGGG", "gggggggg" },
	},
	cierniowy_wilk = {
		paleta = { D = "#4A4252", A = "#FFB52E", B = "#17121F", W = "#FFFFFF", G = "#4CB443" },
		mapa = { "D......D", "DD.GG.DD", "DDDDDDDD", "DADDDDAD", "DDDDDDDD", ".DDBBDD.", "..DWWD..", "...DD..." },
	},
	muchomornik = {
		paleta = { R = "#E5482F", W = "#FFFFFF", C = "#F2EBDC", K = "#17121F", G = "#4E9E3C" },
		mapa = { "..RRRR..", ".RWRRWR.", "RRRRRRRR", "RWRRRWRR", "..CCCC..", "..KCCK..", "..CGGC..", "...GG..." },
	},
	lesny_troll = {
		paleta = { g = "#4E9E3C", B = "#86704F", Y = "#FFE14A", K = "#17121F", T = "#FFFFFF" },
		mapa = { "..gggg..", ".BBBBBB.", "BBBBBBBB", "BBYBBYBB", "BBBBBBBB", "BTBBBBTB", "BBKKKKBB", ".BBBBBB." },
	},
	-- Strażnik Gaju: kamienna głowa, korona z gałęzi, zielone oczy, broda z korzonków (swiat/postacie/straznik_gaju.py)
	straznik_lasu = {
		paleta = { M = "#7DAE3C", B = "#8E5B32", S = "#858074", s = "#57524C", G = "#36EE4E", K = "#2B2428" },
		mapa = { "M.B..B.M", ".BMBBMB.", "SSSSSSSS", "SsGSSGsS", "SSSSSSSS", "SSsKKsSS", "SBSBBSBS", ".B.BB.B." },
	},
	-- przeciwnicy Bagna (17.11.2026, swiat/bagno_pas_gra; modele swiat/postacie/<klucz>.py)
	-- Rechotek: oliwkowa ropucha, pomarańczowe oczy na czubku, czarna linia ust, żółty brzuch
	rechotek = {
		paleta = { G = "#7E8C3E", g = "#4F5E2A", O = "#F2932E", K = "#17121F", Y = "#E8D27A" },
		mapa = { ".OO..OO.", "OKOGGOKO", "GGGGGGGG", "GgGGGGgG", "KKKKKKKK", "GYYYYYYG", "GYYYYYYG", ".gggggg." },
	},
	-- Bulgotnik: zielona bańka-głowa z oczami, błotny kopczyk, ognik na kiju
	bulgotnik = {
		paleta = { B = "#9FD89A", b = "#6FB86A", K = "#17121F", M = "#5B4A34", m = "#3E3122", Y = "#C8E05A" },
		mapa = { "..bbbb.Y", ".bBBBBbY", ".bKBBKbM", ".bBBBBbM", "..bbbb.M", ".MMMMMMM", "MMmMMmMM", ".mm..mm." },
	},
	-- Kłodokłap: kłoda z mchem, bursztynowe oczy, paszcza z kołkami-zębami, korzenie
	klodoklap = {
		paleta = { L = "#6B4F33", l = "#4A3624", A = "#A9B48E", W = "#F2E6C8", K = "#17121F", Y = "#FFB52E" },
		mapa = { "AAAAAAAA", "LLYLLYLL", "LLLLLLLL", "LWLWWLWL", "KKKKKKKK", "LWLWWLWL", "lLLLLLLl", "l.l..l.l" },
	},
	-- Ropucha z Chatką: chatka z kominem i świecącym okienkiem na grzbiecie ropuchy
	ropucha_z_chatka = {
		paleta = { D = "#9C7A4A", R = "#5E7A3A", S = "#8D949C", W = "#E6E6E6", Y = "#FFD27A", G = "#5E6B2E",
			O = "#F2932E", K = "#17121F" },
		mapa = { ".....SW.", "..RRRS..", ".RRRRRR.", "..DYDD..", "GGDDDDGG", "GOGGGGOG", "GKKKKKKG", ".GG..GG." },
	},
	-- Strażnik Topieli: przewrócona łódka jak kapelusz, zielone oczy, latarnia w piersi, broda z mchu
	straznik_topieli = {
		paleta = { T = "#2EB8A6", B = "#7A5A36", M = "#5B4A34", G = "#C8E05A", E = "#36EE4E", A = "#A9B48E" },
		mapa = { ".BBBBBB.", "BTTTTTTB", ".MMMMMM.", "MEMMMMEM", "MMMMMMMM", "MAAGGAAM", "MAAGGAAM", ".A.AA.A." },
	},
	-- przeciwnicy Dżungli (17.11.2026, propozycja; modele swiat/postacie/<klucz>.py, aktorzy_dzungli.py)
	-- Zwijogon: czerwony hełm kameleona, oczy na wieżyczkach z turkusowym pierścieniem, linia pyska
	zwijogon = {
		paleta = { G = "#2FA34A", g = "#1F7A36", L = "#6CCB4A", R = "#E5392B", Y = "#F2B030", K = "#17121F",
			T = "#2EC4B6" },
		mapa = { "...RR...", "..RGGR..", ".GGGGGG.", "TYKGGKYT", ".GGGGGG.", ".KKKKKK.", ".LLLLLL.", "..g..g.." },
	},
	-- Gębokwiat: czerwone płatki wokół żółtej tarczy, oczy, paszcza z kremowymi zębami, zielona łodyga
	gebokwiat = {
		paleta = { R = "#E5392B", r = "#B32424", Y = "#F2B030", K = "#17121F", Z = "#F4EEDC", G = "#2FA34A" },
		mapa = { ".R.RR.R.", "RRYYYYRR", "RYKYYKYR", "RYYYYYYR", "RKZKZKZR", "RYYYYYYR", ".rRGGRr.", "...GG..." },
	},
	-- Kokosowy Siłacz: brązowa małpa, opaska z liści i czerwony kwiat, jasna twarz, kokosy w pięściach
	kokosowy_silacz = {
		paleta = { B = "#5C3A22", b = "#432817", T = "#D9A066", G = "#2FA34A", R = "#E5392B", K = "#17121F",
			C = "#A06A36" },
		mapa = { "..bBBb..", ".GGGGGR.", "BbbbbbbB", "BTKTTKTB", "BTTTTTTB", "CBTKKTBC", "CCBTTBCC", "CC.BB.CC" },
	},
	-- Pancernik Ruin: kamienny pancerz z mchem, hełm ze świecącym turkusowym znakiem, ryj
	pancernik_ruin = {
		paleta = { S = "#8E8A7E", s = "#6A665C", L = "#A8A496", T = "#2EC4B6", M = "#6CCB4A", B = "#B07A44",
			K = "#17121F", P = "#5C3A22" },
		mapa = { "..MMSS..", ".SLSSLS.", "SSSSSSSS", "sSLTTLSs", "sKBBBBKs", ".sBBBBs.", "..BKKB..", ".P.BB.P." },
	},
	-- Wąż Stu Lian: wachlarz czerwono-żółtych płatków za zielonym łbem, żółte oczy, kły, zwój
	waz_stu_lian = {
		paleta = { R = "#E5392B", r = "#B32424", Y = "#F2B030", G = "#2FA34A", g = "#1F7A36", K = "#17121F",
			W = "#F4EEDC" },
		mapa = { "R.RRRR.R", "RRYYYYRR", "RYGGGGYR", "rYKGGKYr", ".GGGGGG.", ".GWGGWG.", "..gGGg..", ".gGggGg." },
	},
	-- efekty
	trucizna = {
		paleta = { G = "#8BEA4E", g = "#3E8C2A", L = "#E8FFD0" },
		mapa = { "...GG...", "..GGGG..", ".GGLGGG.", ".GLGGGG.", "GGGGGGGG", "GGGGGGgG", ".GGGGgG.", "..gggg.." },
	},
	ogien = {
		paleta = { R = "#E8364F", O = "#FF8A1F", Y = "#FFD23F", W = "#FFF3B0" },
		mapa = { "...R....", "..RR..R.", "..ROR.RR", ".RROORRR", "RROYYORR", "ROYYYYOR", "ROYWWYOR", ".RRRRRR." },
	},
	kropla = {
		paleta = { R = "#FF2E45", r = "#9E1020", L = "#FFC0C8" },
		mapa = { "...RR...", "..RRRR..", ".RRLRRR.", ".RLRRRR.", "RRRRRRRR", "RRRRRRrR", ".RRRRrR.", "..rrrr.." },
	},
	gwiazdki = {
		paleta = { Y = "#FFE14A", B = "#7FD8FF", W = "#FFFFFF" },
		mapa = { "...Y....", "..YYY...", "YYYYYYY.", ".YYWYY..", ".YY.YY..", "Y.....B.", "....BBB.", ".....B.." },
	},
	-- v3: spowolnienie (płatek śniegu — inne niż gwiazdki ogłuszenia), wskrzeszenie (złote pióro), mana (kryształ)
	sniezynka = {
		paleta = { B = "#7FD8FF", W = "#FFFFFF", b = "#2E9BD6" },
		mapa = { "...W....", ".B.W.B..", "..BWB...", "WWWBWWW.", "..BWB...", ".B.W.B..", "...W....", "..b.b..." },
	},
	feniks = {
		paleta = { Y = "#FFD23F", O = "#FF8A1F", W = "#FFF3B0", R = "#E8364F" },
		mapa = { ".....WY.", "....WYY.", "...WYYO.", "..WYYO..", ".WYYOR..", ".YYOR...", "YOR.....", "R......." },
	},
	mana = {
		paleta = { B = "#4FA8FF", b = "#1F5FD0", W = "#E6F4FF", D = "#14306E" },
		mapa = { "...DD...", "..DWBD..", ".DWBBbD.", "DWBBBBbD", "DBBBBBbD", ".DBBBbD.", "..DBbD..", "...DD..." },
	},
	-- zapowiedź pasywki broni (v3)
	bron = {
		paleta = { S = "#DDE3EA", s = "#8E99AB", B = "#8A5A0A", Y = "#FFD23F" },
		mapa = { ".......S", "......Ss", ".....Ss.", "....Ss..", "Y..Ss...", ".YBs....", "..BY....", ".B..Y..." },
	},
	pancerz = {
		paleta = { S = "#B9BEC4", s = "#8D949C", K = "#17121F", O = "#D9A066" },
		mapa = { "SSSSSSSS", "SSSKSSSs", "SSSSKSSs", "SSSKSSSs", ".SSSKSs.", ".SSKSSs.", "..SSSs..", "...OO..." },
	},
	kamien = {
		paleta = { S = "#A9AFB6", s = "#646B73", W = "#E3E7EC" },
		mapa = { "SSSSSSSS", "SWWSSSSs", "SWSSSSSs", "SSSSSSSs", ".SSSSSs.", ".SSSSss.", "..SSss..", "...ss..." },
	},
	banka = {
		paleta = { B = "#6FE3FF", b = "#27B6F2", W = "#FFFFFF" },
		mapa = { "..bbbb..", ".bBBBBb.", "bBWWBBBb", "bBWBBBBb", "bBBBBBBb", "bBBBBBBb", ".bBBBBb.", "..bbbb.." },
	},
	oko = {
		paleta = { Y = "#FFD23F", y = "#E79A12", K = "#17121F", W = "#FFFFFF" },
		mapa = { "........", "..YYYY..", ".YWWWWY.", "YWWKKWWY", "YWKKKKWY", ".YWWWWY.", "..YYYY..", "........" },
	},
	-- przycisk dźwięku: głośnik i głośnik z czerwonym krzyżykiem (wyciszone)
	glosnik = {
		paleta = { W = "#FFFFFF", Y = "#FFD23F" },
		mapa = { "....W...", "...WW.Y.", "WWWWW..Y", "WWWWW..Y", "WWWWW..Y", "WWWWW..Y", "...WW.Y.", "....W..." },
	},
	cisza = {
		paleta = { W = "#C9CED6", R = "#E8364F" },
		mapa = { "....W...", "...WW...", "WWWWWR.R", "WWWWW.R.", "WWWWWR.R", "WWWWW...", "...WW...", "....W..." },
	},
	-- łup
	-- Rybki (D-146): waluta z atrybutu Gold; złota rybka jak ikona GoldFish w HUD i sklepie
	rybka = {
		paleta = { G = "#F7A823", L = "#FFD45E", O = "#D9730D", K = "#2B1A0A", W = "#FFFFFF" },
		mapa = { "...OO...", ".GGGGG.O", "GWKGGGOO", "GGGGGOO.", "GLLLGOO.", "GLLLLGOO", ".GLLLG.O", "...OO..." },
	},
	gwiazda = {
		paleta = { P = "#7B4DFF", p = "#B79BFF", D = "#2B1A66" },
		mapa = { "...DD...", "..DpPD..", "DDDpPDDD", "DpppPPPD", ".DpPPPD.", ".DpPPPD.", "DpPDDPPD", "DDD..DDD" },
	},
	zeton = {
		paleta = { G = "#52D273", D = "#1F5A36", L = "#A8F07A" },
		mapa = { "..DDDD..", ".DGGGGD.", "DGGLLGGD", "DGLLLLGD", "DGGLLGGD", "DGGGLGGD", ".DGGGGD.", "..DDDD.." },
	},
	gem = {
		paleta = { P = "#C04DFF", p = "#F0C8FF", D = "#5A1A8A" },
		mapa = { "........", ".DDDDDD.", "DppPPPPD", "DpPPPPPD", ".DPPPPD.", "..DPPD..", "...DD...", "........" },
	},
	shard = {
		paleta = { C = "#49D6F2", c = "#E8FBFF", D = "#1A5A7A" },
		mapa = { "...DD...", "..DcCD..", "..DcCD..", ".DcCCCD.", ".DcCCCD.", ".DCCCCD.", "..DCCD..", "...DD..." },
	},
}
Interfejs.IKONY = IKONY

-- 27.11.2026: portrety potworów z Blendera (moduł IkonyPotworow obok, wygenerowany przez ikony_potworow.py z
-- ikony_potworow.json): klucz aktora → "rbxassetid://…". Obraz leży nad portretem z pikseli; piksele znikają
-- dopiero, gdy obraz się wczyta (ImageLabel.IsLoaded) — brak modułu, brak klucza albo niewczytany obraz = piksele.
-- 28.11.2026 (Karol: „wygenerowane avatary dla każdego potwora”): najpierw awatary z Higgsfield (moduł
-- PortretyPotworow, tools/wgraj_obrazy.py z assets/processed/PortretyPotworow/obrazy.json), brakujące klucze z renderów
-- z Blendera (IkonyPotworow).
local OBRAZY_PORTRETOW: { [string]: string } = {}
do
	for _, nazwa in ipairs({ "IkonyPotworow", "PortretyPotworow" }) do
		local modul = script.Parent:FindFirstChild(nazwa)
		if modul and modul:IsA("ModuleScript") then
			local ok, tabela = pcall(require, modul)
			if ok and type(tabela) == "table" then
				for k, v in pairs(tabela) do
					OBRAZY_PORTRETOW[k] = v
				end
			end
		end
	end
end
Interfejs.OBRAZY_PORTRETOW = OBRAZY_PORTRETOW

--[[ 28.11.2026 (D-169, lista Pawła pkt 6): ekran walki i zwycięstwa w naszej kresce według makiety Pawła
	(tools/walka_ui_makieta.py). Grafiki: dziesięć pustych elementów WalkaUI (assets/processed/WalkaUI/, numery w
	assets/manifest.json), ramka z portretem rasy jak w HUD (ReplicatedStorage.Shared.RacePortraits, D-079), rybka i
	diament jak w oknach Pawła, dymek komiksowy z wyklucia jajka (DymekKomiks). Napisy i liczby natywne, Luckiest Guy,
	po angielsku (pytanie 120, D-045). rect = prostokąt treści w pliku (px; reszta pliku jest przezroczysta). ]]
local GRAFIKI = {
	BtnZolty = { id = "rbxassetid://138588202546806", rect = { 6, 6, 303, 302 } },
	BtnSzary = { id = "rbxassetid://122376393361970", rect = { 6, 7, 302, 301 } },
	BtnDzwiek = { id = "rbxassetid://89470242269013", rect = { 7, 7, 301, 301 } },
	BtnSzerokiZolty = { id = "rbxassetid://138254989975157", rect = { 10, 162, 492, 187 } },
	BtnSzerokiCzerwony = { id = "rbxassetid://107777680309465", rect = { 10, 162, 492, 187 } },
	Vs = { id = "rbxassetid://130933483925090", rect = { 12, 8, 417, 424 } },
	Baner = { id = "rbxassetid://82868169639755", rect = { 10, 191, 492, 130 } },
	Kafel = { id = "rbxassetid://80627175107799", rect = { 9, 9, 387, 389 } },
	KafelSzary = { id = "rbxassetid://71973708550534", rect = { 9, 9, 387, 389 } },
	-- okno 492 × 104 px rozciągane w 9 częściach (narożniki ze złotymi nitami zostają ostre)
	Okno = { id = "rbxassetid://136347037249225", rect = { 10, 204, 492, 104 }, srodek = { 26, 24, 466, 80 } },
	-- agent Pawła, 14.12 (playtest #5a): rybka z HUD (CandyMenuRybka) zamiast starej GoldFish 76704302626777
	Rybka = { id = "rbxassetid://140692028894580" }, -- Rybki = atrybut Gold, D-146
	Diament = { id = "rbxassetid://130974323293639" }, -- Gem
	-- ikony nagród z sesji głównej 28.11 (assets/processed/WalkaUI/ikony_nagrod.json; wgrane za zgodą Karola)
	IkonaXP = { id = "rbxassetid://138150693141293" }, -- Karol 28.11: gwiazda z napisem EXP (WalkaIkonaEXP)
	IkonaZeton = { id = "rbxassetid://113900691366231" }, -- WalkaIkonaZeton: żeton krainy (moneta z choinką)
	IkonaOdlamek = { id = "rbxassetid://77378536347364" }, -- WalkaIkonaOdlamek: odłamek ewolucji (kryształ)
	Dymek = { id = "rbxassetid://105383434661458", rozmiar = { 855, 650 } }, -- DymekKomiks (wyklucie jajka), ogonek w lewym dolnym rogu
	PustaRamka = { id = "rbxassetid://128244393062229", proporcje = 416 / 476 }, -- PlayerFrame z HUD (bez rasy)
}
Interfejs.GRAFIKI = GRAFIKI

-- części Candy Sky (10.12.2026): pigułki, płyty, ikony — moduł pakietu obok (sam ma zapas bez CandyKit Pawła)
local C = require(script.Parent:WaitForChild("CandyWalki"))
Interfejs.Candy = C

-- ramka z portretem rasy gracza (RaceFrame<Id>_v2, ta sama co w HUD): moduł Pawła z ReplicatedStorage.Shared
local RAMKI_RAS: any = nil
do
	local shared = game:GetService("ReplicatedStorage"):FindFirstChild("Shared")
	local modul = shared and shared:FindFirstChild("RacePortraits")
	if modul and modul:IsA("ModuleScript") then
		local ok, tabela = pcall(require, modul)
		if ok and type(tabela) == "table" then
			RAMKI_RAS = tabela
		end
	end
end

--[[ Karol 5.12.2026 (pierwszy przejazd): „Tokeny lasu i inne tokeny już po Victory nie powinny się pokazywać — teraz
	mamy elementy z moba. Pokazujmy, ile elementów dostaliśmy po wygranej walce” (D-235). Składnik wypada w serwerze
	kuźni Pawła (swiat/kuznia, SerwerKuzni.lupZWalki): po wygranej podbija atrybut LicznikSkladnikow kontenera
	Workspace/Kuznia i zapisuje OstatniLup = "<gracz>:<gatunek>:<id składnika>+<sztuk>" (ten sam napis czyta okno
	ekwipunku Pawła, KuzniaSerwer). Tu tylko zapamiętujemy ostatni łup tego gracza; karta wyniku zabiera go raz.
	Nazwa i ikona składnika: Shared.KuzniaDane.Skladniki (ikona = nazwa grafiki w Shared.SkillTreeIcons). ]]
local LUP_SKLADNIKA_WAZNY_S = 240 -- łup starszy niż to (np. z walki bez karty wyniku) nie trafia na kartę
local ostatniSkladnik: { id: string, ile: number, gatunek: string, czas: number, pelny: boolean? }? = nil
-- D-291 (Karol 16.12.2026, limit 99 sztuk): serwer kuźni ustawia atrybut gracza PlecakPelny = "<id>#<n>", gdy łup
-- składnika nie zmieścił się (część albo całość przepadła) — PRZED OstatniLup; karta wyniku pisze wtedy BAG FULL
local PELNY_WAZNY_S = 5
local pelnySkladnik: { id: string, czas: number }? = nil
local sluchamSkladnikow = false
local function modulShared(nazwa: string): any
	local shared = game:GetService("ReplicatedStorage"):FindFirstChild("Shared")
	local m = shared and shared:FindFirstChild(nazwa)
	if m and m:IsA("ModuleScript") then
		local ok, t = pcall(require, m)
		if ok and type(t) == "table" then
			return t
		end
	end
	return nil
end
local function sluchajLupuSkladnikow()
	if sluchamSkladnikow then
		return
	end
	sluchamSkladnikow = true
	task.spawn(function()
		local gracz = game:GetService("Players").LocalPlayer
		local kuznia = workspace:WaitForChild("Kuznia", 120)
		if not (gracz and kuznia) then
			return
		end
		local function czytaj()
			local v = kuznia:GetAttribute("OstatniLup")
			if type(v) ~= "string" then
				return
			end
			local kto, gatunek, id, n = string.match(v, "^([^:]+):([^:]*):(.-)%+(%d+)$")
			if kto == gracz.Name and id and id ~= "" then
				local pelny = pelnySkladnik ~= nil and pelnySkladnik.id == id and os.clock() - pelnySkladnik.czas < PELNY_WAZNY_S
				ostatniSkladnik = { id = id, ile = tonumber(n) or 0, gatunek = gatunek, czas = os.clock(), pelny = pelny }
			end
		end
		-- D-291: pełny plecak — całość przepadła (licznik i OstatniLup mogą się nie zmienić), więc łup „0, pełny” od razu
		gracz:GetAttributeChangedSignal("PlecakPelny"):Connect(function()
			local v = gracz:GetAttribute("PlecakPelny")
			local id = if type(v) == "string" then string.match(v, "^(.-)#%d+$") else nil
			if id and id ~= "" then
				pelnySkladnik = { id = id, czas = os.clock() }
				ostatniSkladnik = { id = id, ile = 0, gatunek = "", czas = os.clock(), pelny = true }
			end
		end)
		-- licznik rośnie przy każdym łupie (napis bywa taki sam dwa razy z rzędu); OstatniLup dochodzi tuż po nim
		kuznia:GetAttributeChangedSignal("LicznikSkladnikow"):Connect(function()
			task.wait(0.1)
			czytaj()
		end)
		kuznia:GetAttributeChangedSignal("OstatniLup"):Connect(czytaj)
	end)
end
-- { ile, obraz, nazwa, pelny } składnika z ostatniej wygranej albo nil; zabiera łup (pokazuje się raz).
-- pelny (D-291): plecak tego składnika pełny (99) — ile = tyle, ile się zmieściło (także 0)
local function zabierzSkladnik(): { ile: number, obraz: string, nazwa: string, pelny: boolean }?
	local l = ostatniSkladnik
	ostatniSkladnik = nil
	if not l or (l.ile <= 0 and not l.pelny) or os.clock() - l.czas > LUP_SKLADNIKA_WAZNY_S then
		return nil
	end
	local obraz, nazwa = "", l.id
	local dane = modulShared("KuzniaDane")
	for _, sk in (dane and dane.Skladniki) or {} do
		if type(sk) == "table" and sk.id == l.id then
			nazwa = tostring(sk.nazwa or l.id)
			local i = sk.ikona
			if type(i) == "string" and string.find(i, "://", 1, true) then
				obraz = i
			elseif type(i) == "string" then
				local ikony = modulShared("SkillTreeIcons")
				local g = ikony and ikony[i]
				obraz = if type(g) == "string" then g else ""
			end
			break
		end
	end
	return { ile = l.ile, obraz = obraz, nazwa = nazwa, pelny = l.pelny == true }
end
-- słuchamy od wczytania modułu: łup wypada, zanim powstanie interfejs walki (serwer przyznaje go przy przyjęciu walki)
if game:GetService("RunService"):IsClient() then
	sluchajLupuSkladnikow()
end

--[[ D-292 (Karol 16.12.2026: „czasem wypada item z potworów — nie widać go w UI po wygranej walce”): przedmiot z łupu
	kowala (D-235) na karcie wyniku. Serwer kowala losuje go, gdy stan gracza pokaże łup walki (zmiana XP) albo przy końcu
	pokazu — zwykle tuż przed kartą wyniku albo zaraz po niej. Klient dostaje zdarzenie ZdarzeniaKowala „lup” (nazwa,
	nowy, założony), a id (do ikony) z atrybutu kontenera OstatniLup („kto:ranga:id:nowy|zapas”), który serwer ustawia
	tuż przed zdarzeniem. Gdy przedmiot przyjdzie przy otwartej karcie wyniku — kafel dochodzi na żywo. ]]
local ZDOBYCZ_WAZNA_S = 12
local ostatniaZdobycz: { id: string, nazwa: string, nowy: boolean, czas: number }? = nil
local sluchaczeZdobyczy: { [any]: (any) -> () } = {}
local function sluchajZdobyczy()
	task.spawn(function()
		local gracz = game:GetService("Players").LocalPlayer
		local kowal = workspace:WaitForChild("KowalProba", 120)
		local zdalne = kowal and kowal:WaitForChild("Zdalne", 60)
		local ev = zdalne and zdalne:WaitForChild("ZdarzeniaKowala", 60)
		if not (gracz and kowal and ev and ev:IsA("RemoteEvent")) then
			return
		end
		ev.OnClientEvent:Connect(function(polecenie, nazwa, nowy)
			if polecenie ~= "lup" or type(nazwa) ~= "string" or nazwa == "" then
				return
			end
			local id = ""
			local v = kowal:GetAttribute("OstatniLup")
			if type(v) == "string" then
				local kto, _, i = string.match(v, "^([^:]+):([^:]*):([^:]+):")
				if kto == gracz.Name and i then
					id = i
				end
			end
			local z = { id = id, nazwa = nazwa, nowy = nowy == true, czas = os.clock() }
			ostatniaZdobycz = z
			for _, f in sluchaczeZdobyczy do
				task.spawn(f, z)
			end
		end)
	end)
end
local function zabierzZdobycz(): { id: string, nazwa: string, nowy: boolean, czas: number }?
	local z = ostatniaZdobycz
	ostatniaZdobycz = nil
	if not z or os.clock() - z.czas > ZDOBYCZ_WAZNA_S then
		return nil
	end
	return z
end
local function obrazZdobyczy(id: string): string?
	for _, nazwa in { "IkonyPrzedmiotow", "IkonyBizuterii" } do
		local ikony = modulShared(nazwa)
		local o = ikony and ikony[id]
		if type(o) == "string" and string.find(o, "^rbxassetid://%d+$") then
			return o
		end
	end
	local items = modulShared("Items")
	local it = items and items[id]
	if type(it) == "table" and type(it.icon) == "string" and it.icon ~= "" then
		return it.icon
	end
	return nil
end
if game:GetService("RunService"):IsClient() then
	sluchajZdobyczy()
end

-- napisy po angielsku (pytanie 120): klucz aktora → nazwa na tabliczce (potwory jak w Bonk, DaneBonk.luau)
local NAZWY_AKTOROW = {
	mag = "MAGE", wojownik = "WARRIOR", zwiadowca = "SCOUT",
	lesny_slime = "FOREST SLIME", cierniowy_wilk = "THORN WOLF", muchomornik = "SHROOMLING", lesny_troll = "FOREST TROLL",
	straznik_lasu = "GROVE GUARDIAN", rechotek = "CROAKER", bulgotnik = "BUBBLER", klodoklap = "LOG SNAPPER",
	ropucha_z_chatka = "HUT TOAD", straznik_topieli = "MIRE GUARDIAN", zwijogon = "CURLTAIL", gebokwiat = "CHOMP FLOWER",
	kokosowy_silacz = "COCONUT BRUTE", pancernik_ruin = "RUIN ARMADILLO", waz_stu_lian = "VINE SERPENT",
}
Interfejs.NAZWY_AKTOROW = NAZWY_AKTOROW
-- 16.12.2026 (D-287): rudy kot (id rasy Human) podpisany GINGER, nie HUMAN
local RASY = { Human = "GINGER", Demon = "DEMON", DarkElf = "DARK ELF", Elf = "ELF", Orc = "ORC", Goblin = "GOBLIN", Demigod = "DEMIGOD" }
-- nazwy z danych silnika (umiejętności, pasywki, bronie, efekty, klasy) → angielski; brak w tabeli = polska nazwa
local PO_ANGIELSKU = {
	["Mag"] = "Mage", ["Wojownik"] = "Warrior", ["Zwiadowca"] = "Scout", ["Strażnik biomu"] = "Biome Guardian",
	["Bariera"] = "Barrier", ["Kamienna skóra"] = "Stone Skin", ["Krwawienie"] = "Bleed", ["Ogłuszenie"] = "Stun",
	["Podpalenie"] = "Burn", ["Skupienie"] = "Focus", ["Spowolnienie"] = "Slow", ["Trucizna"] = "Poison",
	["Zdarty pancerz"] = "Armor Break",
	["Ciężka różdżka"] = "Heavy Wand", ["Jadowity kostur"] = "Venom Staff", ["Kostur many"] = "Mana Staff",
	["Łuk myśliwego"] = "Hunter's Bow", ["Łuk runiczny"] = "Rune Bow", ["Łuk wiatru"] = "Wind Bow",
	["Miecz runiczny"] = "Rune Sword", ["Ognista różdżka"] = "Fire Wand", ["Topór rzeźnika"] = "Butcher's Axe",
	["Bitewny rytm"] = "Battle Rhythm", ["Furia"] = "Fury", ["Kolos"] = "Colossus", ["Kumulowanie trucizny"] = "Toxic Buildup",
	["Magiczny pocisk"] = "Magic Missile", ["Mur tarczy"] = "Shield Wall", ["Oko łowcy"] = "Hunter's Eye",
	["Przepływ many"] = "Mana Flow", ["Przypływ adrenaliny"] = "Adrenaline Rush", ["Rozdzieracz"] = "Ripper",
	["Seria"] = "Flurry", ["Skupiona magia"] = "Focused Magic", ["Wskrzeszenie"] = "Revive", ["Zwinność"] = "Agility",
	["Chmura zarodników"] = "Spore Cloud", ["Potężne cięcie"] = "Mighty Slash", ["Kula ognia"] = "Fireball",
	["Kwaśny plusk"] = "Acid Splash", ["Lodowy pocisk"] = "Ice Bolt", ["Miażdżący cios"] = "Crushing Blow",
	["Ogłuszające uderzenie"] = "Stunning Strike", ["Rozszarpanie"] = "Maul", ["Uderzenie z góry"] = "Overhead Smash",
	["Uścisk korzeni"] = "Root Grip", ["Zatruta strzała"] = "Poison Arrow", ["Zaklęcie ognia"] = "Fire Spell",
	["Zaklęcie trucizny"] = "Poison Spell",
	["Kamuflaż"] = "Camouflage", ["Usypiający pyłek"] = "Sleep Dust", ["Kokosy z góry"] = "Coconut Drop",
	-- Karol 22.12 (zadanie: 13 nowych heksów, D-325)
	["Dzikie pazury"] = "Wild Claws", ["Cios tarczą"] = "Shield Bash", ["Krok cienia"] = "Shadow Step", ["Sidła"] = "Snare Trap",
	["Klątwa"] = "Dark Curse", ["Łańcuch błyskawic"] = "Chain Lightning", ["Ostrze niebios"] = "Sky Blade", ["Młot światła"] = "Sun Hammer",
	["Taniec cieni"] = "Shadow Dance", ["Ulewa strzał"] = "Arrow Storm", ["Czarna dziura"] = "Black Hole", ["Spadająca gwiazda"] = "Falling Star",
	["Plunięcie jadem"] = "Venom Spit", ["Ukąszenie"] = "Bite",
	-- 22.12.2026 (Paweł: każdy przeciwnik ma własne umiejętności do swojej budowy)
	["Cierniowe szarpanie"] = "Thorn Maul", ["Cios pniem"] = "Trunk Slam", ["Plask brzuchem"] = "Belly Flop",
	["Wielka bańka"] = "Bubble Shield", ["Błędne ogniki"] = "Will-o'-Wisps", ["Kłap kłodą"] = "Log Chomp",
	["Dym z komina"] = "Chimney Smoke", ["Skok z chatką"] = "House Drop", ["Fala błota"] = "Mud Wave",
	["Smagnięcie językiem"] = "Tongue Lash", ["Pradawna skorupa"] = "Ancient Shell",
}
function Interfejs.poAngielsku(tekst: string): string
	return PO_ANGIELSKU[tekst] or tekst
end
-- napisy efektów z Choreografie („TRUCIZNA!”, „KAMIENNA SKÓRA −42%”, „TRUCIZNA ×3”) — początek napisu po angielsku;
-- Choreografie zostaje z nazwą z danych silnika (test_odtwarzacza: napis = nazwa efektu z dziennika)
local NAPISY_EFEKTOW = {
	{ "ZDARTY PANCERZ", "ARMOR BREAK" }, { "KAMIENNA SKÓRA", "STONE SKIN" }, { "TRUCIZNA", "POISON" },
	{ "PODPALENIE", "BURN" }, { "KRWAWIENIE", "BLEED" }, { "SPOWOLNIENIE", "SLOW" }, { "OGŁUSZENIE", "STUN" },
	{ "BARIERA", "BARRIER" }, { "SKUPIENIE", "FOCUS" }, { "EFEKT", "EFFECT" },
}
local function napisPoAngielsku(tekst: string): string
	for _, para in NAPISY_EFEKTOW do
		if string.sub(tekst, 1, #para[1]) == para[1] then
			return para[2] .. string.sub(tekst, #para[1] + 1)
		end
	end
	return tekst
end

------------------------------------------------------------------ pomocnicze
-- wielkie litery z polskimi znakami: string.upper zmienia tylko ASCII („Strażnik Gaju” → „STRAżNIK GAJU”,
-- zauważone w Studio 17.11.2026); nazwy z Dane są w UTF-8
local POLSKIE_WIELKIE = { { "ą", "Ą" }, { "ć", "Ć" }, { "ę", "Ę" }, { "ł", "Ł" }, { "ń", "Ń" }, { "ó", "Ó" },
	{ "ś", "Ś" }, { "ź", "Ź" }, { "ż", "Ż" } }
local function wielkie(tekst: string): string
	local t = string.upper(tekst)
	for _, para in POLSKIE_WIELKIE do
		t = string.gsub(t, para[1], para[2])
	end
	return t
end
Interfejs.wielkie = wielkie

local function gladko(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

function Interfejs:_nowy(klasa: string, wlasciwosci: { [string]: any }, rodzic: Instance?): any
	local o = Instance.new(klasa)
	for k, v in wlasciwosci do
		o[k] = v
	end
	o.Parent = rodzic
	self.utworzono += 1
	return o
end

function Interfejs:_obrys(obiekt: GuiObject, px: number, kolor: Color3?): UIStroke
	local jestTekstem = obiekt:IsA("TextLabel") or obiekt:IsA("TextButton")
	local s = self:_nowy("UIStroke", {
		Color = kolor or self.K.tusz,
		Thickness = px,
		LineJoinMode = Enum.LineJoinMode.Round,
		ApplyStrokeMode = if jestTekstem then Enum.ApplyStrokeMode.Contextual else Enum.ApplyStrokeMode.Border,
	}, obiekt)
	self.obrysy[s] = px
	s.Thickness = math.max(1, px * self.skalaObrysu)
	return s
end

function Interfejs:_rog(obiekt: GuiObject, ulamek: number)
	return self:_nowy("UICorner", { CornerRadius = UDim.new(ulamek, 0) }, obiekt)
end

function Interfejs:_ikona(rodzic: GuiObject, nazwa: string, margines: number?)
	local def = IKONY[nazwa] or IKONY.oko
	local m = margines or 0.12
	local pole = self:_nowy("Frame", {
		Name = "Ikona", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1 - 2 * m, 1 - 2 * m), ZIndex = rodzic.ZIndex + 1,
	}, rodzic)
	self:_nowy("UIAspectRatioConstraint", { AspectRatio = 1 }, pole)
	for y, wiersz in def.mapa do
		local x = 1
		while x <= 8 do
			local znak = string.sub(wiersz, x, x)
			local koniec = x
			while koniec < 8 and string.sub(wiersz, koniec + 1, koniec + 1) == znak do
				koniec += 1
			end
			if znak ~= "." then
				self:_nowy("Frame", {
					BackgroundColor3 = Color3.fromHex(def.paleta[znak] or "#FF00FF"), BorderSizePixel = 0,
					Position = UDim2.fromScale((x - 1) / 8, (y - 1) / 8), Size = UDim2.fromScale((koniec - x + 1) / 8 + 0.004, 1 / 8 + 0.004),
					ZIndex = pole.ZIndex,
				}, pole)
			end
			x = koniec + 1
		end
	end
	return pole
end

-- portret na tabliczce: piksele zawsze (zapas), nad nimi obraz z IkonyPotworow, gdy jest dla tego klucza; piksele
-- chowają się, gdy obraz się wczyta. Atrybut portretu "Portret" = "piksele" | "laduje" | "obraz" (do prób).
function Interfejs:_portret(portret: GuiObject, klucz: string, obrazGracza: string?)
	for _, nazwa in { "Ikona", "Obraz" } do
		local stara = portret:FindFirstChild(nazwa)
		if stara then
			stara:Destroy() -- połączenie IsLoaded znika razem z obrazem
		end
	end
	local piksele = self:_ikona(portret, klucz, 0.13)
	-- 10.12: gracz — głowa rasy z HUD Candy (RacePortraits.Glowa), gdy jest
	local obraz = obrazGracza or OBRAZY_PORTRETOW[klucz]
	if type(obraz) ~= "string" or obraz == "" then
		portret:SetAttribute("Portret", "piksele")
		return
	end
	portret:SetAttribute("Portret", "laduje")
	local img = self:_nowy("ImageLabel", {
		Name = "Obraz", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1), Image = obraz, ScaleType = Enum.ScaleType.Crop, ZIndex = portret.ZIndex + 1,
	}, portret)
	self:_rog(img, 0.16) -- obraz w zaokrąglonym oknie ramki (Candy)
	local function wczytany(): boolean
		if not img.Parent or not piksele.Parent then
			return true -- portret już podmieniony (następna walka) — koniec czekania
		end
		if img.IsLoaded then
			piksele.Visible = false
			portret:SetAttribute("Portret", "obraz")
			return true
		end
		return false
	end
	-- IsLoaded nie zgłasza zmiany sygnałem (próba w Play 27.11: wczytany, a piksele dalej widać) — krótkie czekanie
	-- po wczytaniu zasobu (ContentProvider), potem co 0,25 s najwyżej przez 6 s; nie co klatkę
	task.spawn(function()
		pcall(ContentProvider.PreloadAsync, ContentProvider, { obraz })
		for _ = 1, 24 do
			if wczytany() then
				return
			end
			task.wait(0.25)
		end
	end)
end

function Interfejs:_ramka(rodzic: Instance, wlasciwosci: { [string]: any }, obrysPx: number, rog: number, cien: boolean?)
	local c: Frame? = nil
	if cien then
		c = self:_nowy("Frame", {
			Name = (wlasciwosci.Name or "Ramka") .. "Cien", BackgroundColor3 = self.K.tusz, BackgroundTransparency = 0.25,
			BorderSizePixel = 0, AnchorPoint = wlasciwosci.AnchorPoint or Vector2.zero,
			Position = (wlasciwosci.Position or UDim2.new()) + UDim2.fromScale(0.006, 0.014), Size = wlasciwosci.Size,
			Rotation = wlasciwosci.Rotation or 0, ZIndex = (wlasciwosci.ZIndex or 1) - 1,
		}, rodzic)
		self:_rog(c, rog)
	end
	local f = self:_nowy("Frame", wlasciwosci, rodzic)
	f.BorderSizePixel = 0
	self:_rog(f, rog)
	self:_obrys(f, obrysPx)
	-- cień jest rodzeństwem ramki, więc sam nie znika z nią: ukryta karteczka pasywki zostawiała ciemny pas na
	-- ekranie walki (Studio 17.11.2026, zrzuty v3_*) — cień idzie za Visible ramki
	local cienRamki = c
	if cienRamki then
		cienRamki.Visible = f.Visible
		f:GetPropertyChangedSignal("Visible"):Connect(function()
			cienRamki.Visible = f.Visible
		end)
	end
	return f
end

function Interfejs:_tekst(rodzic: Instance, wlasciwosci: { [string]: any }, obrysPx: number?)
	local t = self:_nowy("TextLabel", wlasciwosci, rodzic)
	t.BackgroundTransparency = 1
	t.TextScaled = true
	if obrysPx and obrysPx > 0 then
		self:_obrys(t, obrysPx)
	end
	return t
end

-- obraz z GRAFIKI (WalkaUI i inne): wycięty prostokąt treści pliku; okno rozciągane w 9 częściach (SliceCenter
-- liczony od początku wyciętego prostokąta; grubość brzegu skaluje się z kadrem w _przelicz)
function Interfejs:_obraz(rodzic: Instance, klucz: string, wlasciwosci: { [string]: any }, przycisk: boolean?): any
	local g = GRAFIKI[klucz]
	local o = self:_nowy(if przycisk then "ImageButton" else "ImageLabel", wlasciwosci, rodzic)
	o.BackgroundTransparency = 1
	o.BorderSizePixel = 0
	o.Image = g.id
	if przycisk then
		o.AutoButtonColor = false
	end
	if g.rect then
		o.ImageRectOffset = Vector2.new(g.rect[1], g.rect[2])
		o.ImageRectSize = Vector2.new(g.rect[3], g.rect[4])
	end
	if g.srodek then
		o.ScaleType = Enum.ScaleType.Slice
		o.SliceCenter = Rect.new(g.srodek[1], g.srodek[2], g.srodek[3], g.srodek[4])
		self.plastry[o] = true
	elseif wlasciwosci.ScaleType == nil then
		o.ScaleType = Enum.ScaleType.Stretch
	end
	return o
end

-- płyta Candy (Okienko, Karta, Kafel) z rogiem w skali kadru: rogPx = ile pikseli ekranu ma róg przy kadrze 1080 px
function Interfejs:_plyta(rodzic: Instance, nazwa: string, wlasciwosci: { [string]: any }, rogPx: number, klasa: string?, barwa: Color3?): any
	local cz = { Okienko = 64, Karta = 46, Kafel = 36 }
	local rogObrazu = cz[nazwa] or 40
	local o = C.plyta(nil, nazwa, wlasciwosci, klasa, function()
		local wys = if self.kadrPx then self.kadrPx.wys else 720
		return rogPx / rogObrazu * wys / 1080
	end, barwa)
	o.Parent = rodzic
	self.utworzono += 1
	return o
end

-- pigułka Candy (C.pigulka) liczona do instancji interfejsu
function Interfejs:_pigulka(rodzic: Instance, kolor: string, wlasciwosci: { [string]: any }, klasa: string?): any
	local o = C.pigulka(rodzic, kolor, wlasciwosci, klasa)
	self.utworzono += 1
	return o
end

-- wstęga Candy: pigułka z dwoma ciemniejszymi końcami za nią (jak wstęgi z makiety 37; wcięcia końców natywnie
-- się nie da — końce są prostokątne). rodzic = ramka wstęgi; ciało pigułki „Wstega” na całą ramkę.
function Interfejs:_wstega(rodzic: Instance, kolor: string, zindex: number, nazwa: string?): any
	local konce = {}
	for i, s in { -1, 1 } do
		-- koniec w jednostkach wysokości wstęgi (RelativeYY): wystaje ok. 0,9 wysokości poza zaokrąglony brzeg ciała
		local k = self:_nowy("Frame", {
			Name = "Koniec" .. i, AnchorPoint = Vector2.new(if s < 0 then 0.72 else 0.28, 0.5),
			Position = UDim2.fromScale(if s < 0 then 0 else 1, 0.6), Size = UDim2.fromScale(1.25, 0.74),
			SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0,
			ZIndex = zindex - 1,
		}, rodzic)
		self:_rog(k, 0.22)
		self:_obrys(k, 3)
		table.insert(konce, k)
	end
	local cialo = self:_pigulka(rodzic, kolor, {
		Name = nazwa or "Wstega", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
		ZIndex = zindex,
	})
	cialo:SetAttribute("Konce", true)
	self:_barwaWstegi(cialo, konce, kolor)
	return cialo, konce
end

-- barwa wstęgi: ciało = pigułka koloru, końce ciemniejsze (jak na makiecie)
local BARWY_KONCOW = {
	Zolta = Color3.fromRGB(200, 132, 24), Pomaranczowa = Color3.fromRGB(196, 92, 20), Fioletowa = Color3.fromRGB(92, 52, 168),
	Czerwona = Color3.fromRGB(160, 30, 44), Lupkowa = Color3.fromRGB(52, 66, 112), Niebieska = Color3.fromRGB(32, 92, 176),
	Zielona = Color3.fromRGB(40, 120, 52),
}
function Interfejs:_barwaWstegi(cialo: GuiObject, konce: { Frame }, kolor: string)
	C.ustawKolor(cialo, kolor)
	for _, k in konce do
		k.BackgroundColor3 = BARWY_KONCOW[kolor] or Color3.fromRGB(60, 60, 80)
	end
end

------------------------------------------------------------------ budowa
function Interfejs.nowy(playerGui: Instance, Ustawienia: any)
	local self = setmetatable({}, Interfejs)
	self.U = Ustawienia
	self.K = Ustawienia.KOLORY
	self.utworzono = 0
	self.obrysy = {} :: { [UIStroke]: number }
	self.skalaObrysu = 1
	self.napisy = {}
	self.kolejkaNapisow = {}
	self.pulaNapisow = {} -- dymki i liczby po zgaśnięciu (do ponownego użycia)
	self.ostatnieWejscie = {}
	self.trybNapisow = {}
	self.skalaStosu = {}
	self.dojazdy = {} -- klucz → przesunięcie stosu w drodze na nowe miejsce
	self.kotwice = {}
	self.zegarNapisow = 0
	self.skalaZycia = 1
	self.statNapisow = { maksNaraz = 0, nakladania = 0, naCelu = 0, naInnym = 0, naGlowie = 0, pokazane = 0 }
	self.polaczenia = {} :: { RBXScriptConnection }
	self.paski = {}
	self.wspolczynnikPasa = 1
	self.zniszczony = false
	self.plastry = {} :: { [ImageLabel]: boolean }

	local gui = self:_nowy("ScreenGui", {
		Name = "TestWalki2Cutscenka", IgnoreGuiInset = true, ResetOnSpawn = false, DisplayOrder = 101, -- nad ekranem ładowania gry (100), który zostaje włączony i łapie kliknięcia
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	}, nil)
	self.gui = gui
	-- 15.12.2026 (telefon z wcięciem, zrzut Karola): GUI ma IgnoreGuiInset, czyli DeviceSafeInsets — układ (kadr, karty,
	-- przyciski) liczy się w obszarze bezpiecznym, jak Camera.ViewportSize. Pasy kadru, zasłona i przyciemnienie wyniku
	-- mają jednak sięgać krawędzi ekranu (pod wcięcie i pasek gestów), więc GUI nie przycina do obszaru bezpiecznego,
	-- a te trzy tła wychodzą poza niego o ZAPAS_TLA (_przelicz). Bez tego z boku i u dołu prześwitywała gra.
	pcall(function()
		gui.ClipToDeviceSafeArea = false
	end)
	self.pasGorny = self:_nowy("Frame", { Name = "PasGorny", BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0, ZIndex = 1 }, gui)
	self.pasDolny = self:_nowy("Frame", { Name = "PasDolny", BackgroundColor3 = Color3.new(0, 0, 0), BorderSizePixel = 0, ZIndex = 1 }, gui)
	self.warstwaNapisow = self:_nowy("Frame", { Name = "Napisy", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 5 }, gui)
	self.kadr = self:_nowy("Frame", { Name = "Kadr", BackgroundTransparency = 1, ZIndex = 10 }, gui)
	self.zaslona = self:_nowy("Frame", {
		Name = "Zaslona", BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 1, BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1), ZIndex = 100, Active = false,
	}, gui)

	self:_zbudujTabliczke("gracz")
	self:_zbudujTabliczke("wrog")
	self:_zbudujVS()
	self:_zbudujBaner()
	self:_zbudujUmiejetnosc()
	self:_zbudujRzadPrzyciskow()
	self:_zbudujPomin()
	self:_zbudujTempo()
	self:_zbudujWynik()
	self:_zbudujPasywki()
	self:_zbudujStaty() -- D-287: statystyki pod kartą życia
	sluchaczeZdobyczy[self] = function(z)
		self:_pokazZdobycz(z)
	end

	self.zegar = self:_tekst(self.kadr, {
		Name = "Zegar", Visible = false, AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0.02, 0.83),
		Size = UDim2.fromScale(0.5, 0.04), Font = Enum.Font.Code, TextColor3 = Color3.new(1, 1, 1),
		TextXAlignment = Enum.TextXAlignment.Left, Text = "", ZIndex = 50,
	}, 2)

	local kamera = workspace.CurrentCamera
	table.insert(self.polaczenia, kamera:GetPropertyChangedSignal("ViewportSize"):Connect(function()
		self:_przelicz()
	end))
	table.insert(self.polaczenia, kontener:GetAttributeChangedSignal("EmulacjaEkranu"):Connect(function()
		self:_przelicz()
	end))
	self:_przelicz()
	gui.Parent = playerGui
	return self
end

function Interfejs:_przelicz()
	local oknoWys = workspace.CurrentCamera.ViewportSize.Y
	local ox, oy, sz, wys, f = Interfejs.ekran()
	if sz <= 0 or wys <= 0 then
		return
	end
	self.skalaEmulacji = f
	local kadrWys = wys
	if sz / wys < PROPORCJE then
		kadrWys = sz / PROPORCJE
	end
	local duzy = math.clamp((kadrWys / f - WYS_TELEFON) / (WYS_KOMPUTER - WYS_TELEFON), 0, 1)
	local k = MNIEJ_TELEFON + (MNIEJ_KOMPUTER - MNIEJ_TELEFON) * duzy
	self.k = k
	self.mniejStany = 1 - 0.22 * duzy -- tabliczka nałożonego stanu („POISON! 5”): na komputerze też mniejsza; liczby i dymki ciosów bez zmian
	local pas = (wys - kadrWys) / 2
	-- pionowy kąt kamery dotyczy całego okna: kadr (na środku okna) ma mieć kąt ujęcia
	self.wspolczynnikPasa = kadrWys / oknoWys
	self.kadrPx = { x = ox, y = oy + pas, sz = sz, wys = kadrWys }
	self.kadr.Position = UDim2.fromOffset(ox, oy + pas)
	self.kadr.Size = UDim2.fromOffset(sz, kadrWys)
	-- tła poza obszar bezpieczny (wcięcie, pasek gestów); w emulacji ekranu (prostokąt na środku okna) bez zapasu
	local zapas = if f < 1 or ox > 0 or oy > 0 then 0 else ZAPAS_TLA
	self.zapasTla = zapas
	self.pasGorny.Position = UDim2.fromOffset(ox - zapas, oy - zapas)
	self.pasGorny.Size = UDim2.fromOffset(sz + 2 * zapas, math.ceil(pas) + zapas)
	self.pasDolny.Position = UDim2.fromOffset(ox - zapas, oy + math.floor(pas + kadrWys))
	self.pasDolny.Size = UDim2.fromOffset(sz + 2 * zapas, math.ceil(pas) + 1 + zapas)
	self.zaslona.Position = UDim2.fromOffset(-zapas, -zapas)
	self.zaslona.Size = UDim2.new(1, 2 * zapas, 1, 2 * zapas)
	-- rząd przycisków (×1 ×2 ×4, dźwięk, SKIP): 0,115 kadru, ale nie niżej niż cel dotyku 44 pkt (mały telefon)
	if self.rzad then
		self.rzad.Size = UDim2.new(0.8, 0, 0, math.floor(math.max(WYS_PRZYCISKOW * k * kadrWys, MIN_DOTYK * f) + 0.5))
	end
	for _, m in self.minDotyku or {} do
		m.ograniczenie.MinSize = Vector2.new(math.ceil(MIN_DOTYK * m.proporcje * f), math.ceil(MIN_DOTYK * f))
	end
	self.pasGorny.Visible = pas > 0.5
	self.pasDolny.Visible = pas > 0.5
	local zajete = 0
	if pas < 1 then
		local ok, wstawka = pcall(function()
			return GuiService.TopbarInset
		end)
		if ok and wstawka then
			zajete = wstawka.Height * f
		end
	end
	-- 10.12: pigułki LV / rangi stoją na górnej krawędzi karty (wystają nad nią) — pod paskiem Roblox karty schodzą
	-- o tyle niżej, żeby zakładki nie wchodziły na pasek (14.12, #22: 0,041 = 44 z 216 jednostek karty × 0,2)
	self.gornyMargines = math.max(0.004 + 0.041 * k, (zajete + 4) / kadrWys + (if zajete > 0 then 0.041 * k else 0))
	for strona, p in self.paski do
		p.tabliczka.Position = UDim2.fromScale(if strona == "gracz" then 0.025 else 0.975, self.gornyMargines)
		p.tabliczka.Size = UDim2.fromScale(0.5, WYS_TABLICZKI * k)
		-- liczba życia: 0,68 toru (60 z 216 jednostek karty), a na małym telefonie więcej, żeby miała co najmniej 12,5 punktu;
		-- najwyżej 0,8, czyli tyle, ile ma kolorowa część paska (Paweł 23.12.2026: liczba nie wystaje poza kolor)
		p.liczba.Size = UDim2.fromScale(0.8, math.clamp(12.5 * f / (WYS_TABLICZKI * k * kadrWys * 60 / 216), 0.68, 0.8))
	end
	-- zapowiedzi pasywek: pod ikonami efektów (tabliczka 0,2 kadru + kafelki efektów z licznikami do ok. 1,52 tabliczki)
	for strona, z in self.pasywki or {} do
		z.ramka.Position = UDim2.fromScale(if strona == "gracz" then 0.025 else 0.975, self.gornyMargines + 0.31 * k)
		-- druga linia zapowiedzi ma na telefonie tylko ok. 11 punktów, więc tam zostaje dawny rozmiar
		z.ramka.Size = UDim2.fromScale(0.44 + 0.44 * (MNIEJ_KOMPUTER - 1) * duzy, 0.088 + 0.088 * (MNIEJ_KOMPUTER - 1) * duzy)
	end
	-- D-292 (Karol 16.12.2026): „TURN X” na samej górze ekranu, nad VS. Gdy pasek Roblox zachodzi na kadr (telefon) —
	-- pigułka w pasku, na środku (przyciski Roblox stoją po bokach), VS jak dotąd między kartami; inaczej pigułka tuż
	-- pod górną krawędzią kadru, a romb VS schodzi pod nią (na wysokość środka kart walczących)
	if self.vs then
		local turaGora
		if zajete > 0 then
			turaGora = math.max(0.004, (zajete / 2) / kadrWys - 0.03 * k)
			self.vs.Position = UDim2.fromScale(0.5, self.gornyMargines + 0.07 * k)
		else
			turaGora = 0.012
			self.vs.Position = UDim2.fromScale(0.5, math.max(self.gornyMargines + 0.07 * k, turaGora + (0.06 + 0.075) * k + 0.006))
		end
		-- pod paskiem Roblox (telefon) romb wisi na wysokości głów postaci, więc jest tam jeszcze mniejszy
		local bokVs = if zajete > 0 then 0.11 * k else 0.15 * k
		self.vs.Size = UDim2.fromScale(bokVs, bokVs)
		self.turaTlo.Position = UDim2.fromScale(0.5, turaGora)
		self.turaTlo.Size = UDim2.fromScale(0.13 * k, 0.06 * k)
		self.tura.Position = UDim2.fromScale(0.5, turaGora + 0.03 * k)
		self.tura.Size = UDim2.fromScale(0.115 * k, 0.045 * k)
	end
	-- wstęga z nazwą umiejętności: pod licznikiem tury; gdy pasek Roblox u góry (telefon, okno bez pasów) spycha
	-- tabliczki w dół, wstęga idzie na dół ekranu między przyciski tempa a POMIŃ — inaczej zasłaniała paski życia
	if self.umiejetnosc then
		-- v3: tabliczki są wyższe (pasek many) — wstęga niżej (0,30), żeby nie wchodziła na rangę i ikony efektów
		-- (28.11) przyciski są teraz w prawym dolnym rogu — wstęga na dole idzie w lewy dolny róg
		self.wstegaNaDole = self.gornyMargines > 0.08
		-- 10.12: końce wstęgi Candy wystają ok. 0,9 jej wysokości — na dole wstęga węższa, żeby nie sięgała przycisków
		self:_ustawWstege(self.wstegaNaDole)
	end
	if self.baner then
		self.baner.Size = UDim2.fromScale(0.62 * k, 0.2 * k)
	end
	-- 14.12.2026 (Paweł, playtest #22: „napis DEFEAT zakrywa paski życia i znak VS”): okno wyniku zaczyna się pod
	-- kartami walczących i pigułką TURN (dół kart = górny margines + 0,2 kadru; zmierzone w Play: karty do 168 px, TURN do
	-- 170 px, wstęga od 179 px przy kadrze 682 px); wstęga tytułu ma górę na 0,04 wysokości okna, dół okna najwyżej
	-- 0,975 kadru. Gdy miejsca brak (pasek Roblox u góry), okno maleje (z 0,76 kadru).
	if self.wynik and self.wynik.uchwyt then
		local gora = self.gornyMargines + 0.215 * k
		local wys = math.min(0.76, (0.975 - gora) / 0.96)
		-- 15.12.2026 (Karol, telefon: „karta wyniku na małym telefonie”): pod kartami walczących okno na Galaxy A06 miało
		-- ok. 205 pkt wysokości, a podpisy nagród 9–11 pkt. Gdy tak niskie okno dałoby podpisom mniej niż MIN_NAPIS_WYNIKU,
		-- okno rośnie do potrzebnej wysokości i w razie potrzeby wchodzi wyżej — na przyciemnione karty walczących (zostają
		-- pod nim, widać ich portrety po bokach), najwyżej do dołu paska Roblox. Na komputerze i tablecie bez zmian.
		local potrzeba = MIN_NAPIS_WYNIKU * f / (PODPIS_WYNIKU * kadrWys)
		self.wynikNaTelefon = wys < potrzeba
		if self.wynikNaTelefon then
			local najwyzej = if zajete > 0 then (zajete + 6) / kadrWys else 0.03
			local wysMaks = math.min(0.9, (0.975 - najwyzej) / 0.96)
			wys = math.min(potrzeba, wysMaks)
			gora = math.max(najwyzej, math.min(gora, 0.975 - 0.96 * wys))
		end
		self.wynik.uchwyt.Size = UDim2.fromScale(0.9, wys)
		self.wynik.uchwyt.Position = UDim2.fromScale(0.5, gora + 0.46 * wys)
		self.wynik.uchwyt:SetAttribute("NaTelefon", self.wynikNaTelefon)
	end
	-- napisy nad postaciami nie wchodzą na tabliczki ani na wstęgę
	self.gornaGranicaNapisow = self.gornyMargines + 0.31 * k
	self.skalaObrysu = kadrWys / WYS_ODNIESIENIA
	-- nazwa i pigułki w karcie walczącego zależą od szerokości tekstu przy danej wysokości kadru
	for strona in self.paski do
		self:_ulozNaglowek(strona)
	end
	-- okno wyniku w 9 częściach: grubość brzegu rośnie z kadrem; przyciemnienie na cały ekran (także pasy kadru)
	for o in self.plastry do
		if o.Parent then
			o.SliceScale = math.max(0.35, 1.15 * self.skalaObrysu)
		else
			self.plastry[o] = nil
		end
	end
	if self.rzadUklad then
		self.rzadUklad.Padding = UDim.new(0, math.max(4, math.floor(10 * self.skalaObrysu + 0.5)))
	end
	if self.wynik and self.wynik.tlo then
		local okno = workspace.CurrentCamera.ViewportSize
		self.wynik.tlo.Position = UDim2.fromOffset(-(ox + zapas), -(oy + pas + zapas))
		self.wynik.tlo.Size = UDim2.fromOffset(math.max(okno.X, sz) + 2 * zapas, math.max(okno.Y, wys) + 2 * zapas)
	end
	for obrys, px in self.obrysy do
		if obrys.Parent then
			obrys.Thickness = math.max(1, px * self.skalaObrysu)
		else
			self.obrysy[obrys] = nil
		end
	end
	self:_ulozStaty()
end

-- wstęga z nazwą umiejętności: pod rombem VS albo (pasek Roblox u góry, rozwinięte statystyki) na dole po lewej
function Interfejs:_ustawWstege(naDole: boolean)
	local k = self.k or 1
	self.umiejetnosc.Position = if naDole then UDim2.fromScale(0.055 + 0.18 * k, 0.945 - 0.04 * k) else UDim2.fromScale(0.5, 0.3 * k + 0.006)
	self.umiejetnosc.Size = if naDole then UDim2.fromScale(0.36 * k, 0.08 * k) else UDim2.fromScale(0.4 * k, 0.07 * k)
end

-- ranga przeciwnika (RARE / BOSS / DUEL, po angielsku jak tabliczki potworów w lesie): od 10.12 napis w pigułce rangi
local RANGI = {
	zwykly = { "", "#FFFFFF" },
	rzadki = { "RARE", "#96D6FF" },
	straznik = { "BOSS", "#FF8A8A" },
	gracz = { "", "#FFFFFF" },
	pojedynek = { "DUEL", "#8BF0A2" },
}
-- 10.12.2026 (Candy Sky, makieta 36): ranga ma własną pigułkę obok pigułki poziomu
local KOLOR_RANGI = { rzadki = "Niebieska", straznik = "Fioletowa", pojedynek = "Zielona" }
--[[ Karta walczącego w pikselach projektu (kadr 1080 px wysokości): jak dotąd 0,2 kadru wysokości i proporcje 3,6
	(ten sam prostokąt, te same wielkości napisów co przed 10.12), w środku układ z makiety 36: portret w ramce przy
	zewnętrznej krawędzi, płyta karty, w górnym rzędzie nazwa + pigułka LV (+ pigułka rangi u przeciwnika), pod nią
	tor paska życia z liczbą; pasek many na dole ramki portretu; pod kartą kafelki efektów. Przeciwnik — odbicie. ]]
local TAB_W, TAB_H = 778, 216
local PROPORCJE_TABLICZKI = TAB_W / TAB_H
-- 14.12.2026 (Paweł, playtest #22: „plakietki LV / BOSS zasłaniają litery GOBLIN WARRIOR, GROVE GUARDIAN”): nazwa
-- zeszła niżej (y 24 → 32, wysokość 64 → 58, dół 90 — tor paska od 100), pigułki wyżej (yPig −34 → −44, dół 22), między
-- nimi 10 jednostek odstępu; pigułki wystają teraz 44 z 216 jednostek nad tabliczkę (0,041 kadru)
-- Paweł 23.12.2026: nazwa mniejsza (58 → 52), razem z mniejszą liczbą życia
local NAGLOWEK = { x = 222, xMaks = 764, y = 36, h = 52, yPig = -44, pigH = 66, odstep = 10, szerLv = 150, szerRangi = 150 }

-- prostokąt w pikselach karty (od zewnętrznej krawędzi) → Position, Size w ułamkach tabliczki
local function prostokat(lewa: boolean, x: number, y: number, w: number, h: number): (UDim2, UDim2)
	local px = if lewa then x else TAB_W - x - w
	return UDim2.fromScale(px / TAB_W, y / TAB_H), UDim2.fromScale(w / TAB_W, h / TAB_H)
end

-- szerokość ÷ wysokość napisu w czcionce nagłówków (TextScaled wypełnia pudełko o tych proporcjach)
local TextServiceN = game:GetService("TextService")
local proporcjeNapisow: { [string]: number } = {}
local function proporcjeNapisu(tekst: string): number
	local r = proporcjeNapisow[tekst]
	if r then
		return r
	end
	local ok, v = pcall(function()
		return TextServiceN:GetTextSize(tekst, 100, NAGLOWKI, Vector2.new(100000, 100000))
	end)
	r = if ok and v and v.Y > 0 then v.X / v.Y else 0.62 * (utf8.len(tekst) or #tekst)
	proporcjeNapisow[tekst] = r
	return r
end

--[[ Tabliczka strony (makieta 36): Karta (płyta Okienko), Ramka (płyta z portretem), Nazwa, pigułki PoziomTlo
	(napis Poziom) i Ranga (napis Napis), tor Pasek (Wnetrze: Duch, Wypelnienie, BlaskZycia; Liczba), Mana na dole
	ramki, Efekty pod kartą, Legenda w rogu ramki. Nazwy elementów jak dotąd — próby w Play ich szukają. ]]
function Interfejs:_zbudujTabliczke(strona: string)
	local K = self.K
	local lewa = strona == "gracz"
	local ax = if lewa then 0 else 1
	local function R(x: number, y: number, w: number, h: number): (UDim2, UDim2)
		return prostokat(lewa, x, y, w, h)
	end
	local t = self:_nowy("Frame", {
		Name = if lewa then "TabliczkaGracza" else "TabliczkaWroga", BackgroundTransparency = 1,
		AnchorPoint = Vector2.new(ax, 0), Position = UDim2.fromScale(if lewa then 0.025 else 0.975, 0.045),
		Size = UDim2.fromScale(0.5, WYS_TABLICZKI), ZIndex = 10,
	}, self.kadr)
	self:_nowy("UIAspectRatioConstraint", { AspectRatio = PROPORCJE_TABLICZKI }, t)

	-- płyta karty (pod portretem zaczyna się za jego środkiem)
	local pk, rk = R(96, 16, 682, 168)
	self:_plyta(t, "Okienko", { Name = "Karta", Position = pk, Size = rk, ZIndex = 10 }, 24)
	-- ramka portretu: kafel z obrysem tuszu; portret (piksele / obraz) w jej środku
	local pr, rr = R(0, 0, 200, 200)
	local ramka = self:_plyta(t, "Okienko", { Name = "Ramka", Position = pr, Size = rr, ZIndex = 13 }, 26)
	local pp, rp = R(22, 20, 156, 156)
	local portret = self:_nowy("Frame", {
		Name = "Portret", BackgroundTransparency = 1, Position = pp, Size = rp, ZIndex = 14,
	}, t)
	-- nazwa (szerokość z tekstu — _ulozNaglowek), pigułka poziomu i rangi
	local nazwa = self:_tekst(t, {
		Name = "Nazwa", Size = UDim2.fromScale(0.4, NAGLOWEK.h / TAB_H), Font = NAGLOWKI, TextColor3 = K.bialy,
		TextXAlignment = if lewa then Enum.TextXAlignment.Left else Enum.TextXAlignment.Right, Text = "", ZIndex = 13,
	}, 3.5)
	local poziomTlo = self:_pigulka(t, "Zolta", { Name = "PoziomTlo", Size = UDim2.fromScale(NAGLOWEK.szerLv / TAB_W, NAGLOWEK.pigH / TAB_H),
		ZIndex = 13 })
	local poziom = self:_tekst(poziomTlo, {
		Name = "Poziom", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.74, 0.7),
		Font = NAGLOWKI, TextColor3 = K.bialy, Text = "", ZIndex = 15,
	}, 2.5)
	local ranga = self:_pigulka(t, "Niebieska", { Name = "Ranga", Size = UDim2.fromScale(NAGLOWEK.szerRangi / TAB_W, NAGLOWEK.pigH / TAB_H),
		ZIndex = 13, Visible = false })
	local rangaNapis = self:_tekst(ranga, {
		Name = "Napis", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.74, 0.66),
		Font = NAGLOWKI, TextColor3 = K.bialy, Text = "", ZIndex = 15,
	}, 2.5)
	-- tor paska życia z zestawu (granatowa pigułka z obrysem); wypełnienie natywne: duch (jasnożółty, gaśnie z
	-- opóźnieniem), wypełnienie z gradientem, połysk; liczba „781 / 781” na środku
	-- Paweł 23.12.2026: „zwęź paski w walkach, żeby mniej czarnego było, więcej koloru” i „mniejsza czcionka, lekko
	-- wychodzi” — tor 72 → 60 jednostek, kolor 62% → 80% jego wysokości (sam kolor o 3 jednostki wyższy niż dotąd),
	-- wąskie końce, a liczba mieści się w kolorze (dawniej wystawała nad niego)
	local ppas, rpas = R(222, 104, 542, 60)
	local pasek = C.plyta(t, "Tor", { Name = "Pasek", Position = ppas, Size = rpas, ZIndex = 11 })
	self.utworzono += 1
	local wnetrze = self:_nowy("Frame", {
		Name = "Wnetrze", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47),
		Size = UDim2.new(1 - 0.2 * 60 / 542, 0, 0.8, 0), ZIndex = 12,
	}, pasek)
	-- Paweł 23.12.2026: utracone życie w przygaszonym kolorze paska zamiast prawie czarnego toru
	local puste = self:_nowy("Frame", {
		Name = "Puste", BackgroundColor3 = Color3.fromHex(if lewa then "#3B7A4C" else "#8A3A52"), BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1), ZIndex = 12,
	}, wnetrze)
	self:_rog(puste, 0.5)
	local duch = self:_nowy("Frame", {
		Name = "Duch", BackgroundColor3 = Color3.fromHex("#FFE9A6"), BorderSizePixel = 0, AnchorPoint = Vector2.new(ax, 0),
		Position = UDim2.fromScale(ax, 0), Size = UDim2.fromScale(1, 1), ZIndex = 12,
	}, wnetrze)
	self:_rog(duch, 0.5)
	local wypelnienie = self:_nowy("Frame", {
		Name = "Wypelnienie", BackgroundColor3 = K.bialy, BorderSizePixel = 0, AnchorPoint = Vector2.new(ax, 0),
		Position = UDim2.fromScale(ax, 0), Size = UDim2.fromScale(1, 1), ZIndex = 13,
	}, wnetrze)
	self:_rog(wypelnienie, 0.5)
	self:_nowy("UIGradient", {
		Rotation = 90,
		Color = if lewa then ColorSequence.new(Color3.fromHex("#9AF07C"), Color3.fromHex("#3FAE4F"))
			else ColorSequence.new(Color3.fromHex("#FF8E8E"), Color3.fromHex("#D9354A")),
	}, wypelnienie)
	local polysk = self:_nowy("Frame", {
		Name = "Polysk", BackgroundColor3 = K.bialy, BackgroundTransparency = 0.55, BorderSizePixel = 0,
		Position = UDim2.fromScale(0.03, 0.12), Size = UDim2.fromScale(0.94, 0.22), ZIndex = 13,
	}, wypelnienie)
	self:_rog(polysk, 0.5)
	-- blask paska życia przy wskrzeszeniu (v3): złota nakładka, gaśnie sama
	local blaskZycia = self:_nowy("Frame", {
		Name = "BlaskZycia", BackgroundColor3 = Color3.fromHex("#FFE58A"), BackgroundTransparency = 1, BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1), ZIndex = 14,
	}, wnetrze)
	self:_rog(blaskZycia, 0.5)
	local liczba = self:_tekst(pasek, {
		Name = "Liczba", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.8, 0.68),
		Font = NAGLOWKI, TextColor3 = K.bialy, Text = "", ZIndex = 16,
	}, 2.5)
	--[[ Pasek many (v3, D-089): wartości WYŁĄCZNIE z dziennika (mana_gracz / mana_wrog po zdarzeniu). Kreska progu =
		koszt następnej umiejętności tej strony z dziennika (gdy mniejszy niż pełny pasek). Gotowa (mana ≥ próg): pasek
		świeci i pulsuje kryształ na jego końcu; przy użyciu umiejętności błysk i spadek o koszt. Bez napisu. Miejsce
		(10.12): dolny brzeg ramki portretu u obu stron. ]]
	local pm, rm = R(22, 184, 156, 24)
	local mana = self:_nowy("Frame", {
		Name = "Mana", Position = pm, Size = rm, BackgroundColor3 = C.NAVY, BorderSizePixel = 0, ZIndex = 15,
	}, t)
	self:_rog(mana, 0.5)
	local obrysMany = self:_obrys(mana, 2)
	local manaWnetrze = self:_nowy("Frame", {
		Name = "Wnetrze", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(1, -4, 0.66, 0), ZIndex = 15,
	}, mana)
	local manaWyp = self:_nowy("Frame", {
		Name = "Wypelnienie", BackgroundColor3 = K.bialy, BorderSizePixel = 0, AnchorPoint = Vector2.new(ax, 0),
		Position = UDim2.fromScale(ax, 0), Size = UDim2.fromScale(0, 1), ZIndex = 16, Visible = false,
	}, manaWnetrze)
	self:_rog(manaWyp, 0.5)
	local manaGradient = self:_nowy("UIGradient", {
		Rotation = 90, Color = ColorSequence.new(Color3.fromHex("#8FD0FF"), Color3.fromHex("#2F6FE0")),
	}, manaWyp)
	local manaBlysk = self:_nowy("Frame", {
		Name = "Blysk", BackgroundColor3 = K.bialy, BackgroundTransparency = 1, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1), ZIndex = 17,
	}, manaWnetrze)
	self:_rog(manaBlysk, 0.5)
	local manaProg = self:_nowy("Frame", {
		Name = "Prog", BackgroundColor3 = K.zolty, BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(1, 0.5), Size = UDim2.new(0, 3, 1.5, 0), ZIndex = 18, Visible = false,
	}, manaWnetrze)
	local manaKrysztal = self:_nowy("Frame", {
		Name = "Krysztal", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(if lewa then 1.04 else -0.04, 0.5), Size = UDim2.fromScale(2.2, 2.2),
		SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = 19, Visible = false,
	}, mana)
	if not C.ikona(manaKrysztal, "mana", { Size = UDim2.fromScale(1, 1), ZIndex = 19 }) then
		self:_ikona(manaKrysztal, "mana", 0)
	end
	local krysztalSkala = self:_nowy("UIScale", { Scale = 1 }, manaKrysztal)
	-- rząd kafelków efektów pod kartą (od kolumny nazwy)
	local pe, re = R(222, 232, 556, 84)
	local efekty = self:_nowy("Frame", {
		Name = "Efekty", BackgroundTransparency = 1, Position = pe, Size = re, ZIndex = 12,
	}, t)
	self:_nowy("UIListLayout", {
		FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = if lewa then Enum.HorizontalAlignment.Left else Enum.HorizontalAlignment.Right,
		Padding = UDim.new(0.045, 0), SortOrder = Enum.SortOrder.LayoutOrder,
	}, efekty)

	-- legenda gotowa (wskrzeszenie w slocie): złota ikona w rogu ramki; po wskrzeszeniu szara
	local legenda = self:_nowy("Frame", {
		Name = "Legenda", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(if lewa then 0.9 else 0.1, 0.1), Size = UDim2.fromScale(0.38, 0.38), ZIndex = 20, Visible = false,
	}, ramka)
	if not C.ikona(legenda, "swiatlo", { Size = UDim2.fromScale(1, 1), ZIndex = 20 }) then
		self:_ikona(legenda, "feniks", 0)
	end

	self.paski[strona] = {
		tabliczka = t, nazwa = nazwa, poziom = poziom, poziomTlo = poziomTlo, wypelnienie = wypelnienie, duch = duch, liczba = liczba,
		portret = portret, ramka = ramka, obrysMany = obrysMany,
		ranga = ranga, rangaNapis = rangaNapis, efekty = efekty, podpisEfektow = "", blaskZycia = blaskZycia,
		maks = 1, cel = 1, pokazane = 1, duchPokazany = 1, duchCzeka = 0, wstrzas = 0, obrotBazowy = t.Rotation,
		blaskZyciaCzas = 0, legenda = legenda,
		mana = {
			ramka = mana, wyp = manaWyp, gradient = manaGradient, blysk = manaBlysk, prog = manaProg, krysztal = manaKrysztal,
			krysztalSkala = krysztalSkala, maks = 100, wartosc = 0, pokazane = 0, cel = 0, progWartosc = 100, gotowa = false,
			blyskCzas = 0, wiek = 0, spowolniona = false,
		},
	}
	self:_ulozNaglowek(strona)
end

-- górny rząd karty: nazwa na całą szerokość kolumny (jak przed 10.12 — napis nie maleje), pigułki LV i (u
-- przeciwnika) rangi jako „zakładki” na górnej krawędzi karty przy jej wewnętrznym końcu (przy VS). Szerokość pigułki
-- z tekstu, napis 0,72 jej wysokości (ok. 0,04 kadru — tyle co dawny wiersz „LV n”).
function Interfejs:_ulozNaglowek(strona: string)
	local p = self.paski[strona]
	if not p then
		return
	end
	local lewa = strona == "gracz"
	local N = NAGLOWEK
	local pos, roz = prostokat(lewa, N.x, N.y, N.xMaks - N.x, N.h)
	p.nazwa.Position, p.nazwa.Size = pos, roz
	local pigulki = { { o = p.poziomTlo, napis = p.poziom } }
	if p.ranga.Visible then
		table.insert(pigulki, { o = p.ranga, napis = p.rangaNapis })
	end
	local wysNapisu = 0.72 * N.pigH
	local margines = 0.36 * N.pigH -- od brzegu pigułki do napisu (zaokrąglony koniec)
	local razem = 0
	for _, g in pigulki do
		local tekst = if g.napis.Text ~= "" then g.napis.Text else "LV 0"
		g.w = math.max(1.7 * N.pigH, proporcjeNapisu(tekst) * wysNapisu * 1.06 + 2 * margines)
		razem += g.w
	end
	razem += N.odstep * (#pigulki - 1)
	local x = N.xMaks - razem
	for _, g in pigulki do
		local pg, rg = prostokat(lewa, x, N.yPig, g.w, N.pigH)
		g.o.Position, g.o.Size = pg, rg
		g.napis.Size = UDim2.fromScale((g.w - 2 * margines) / g.w, 0.72)
		x += g.w + N.odstep
	end
end

--[[ Portret strony w ramce (10.12): gracz — głowa rasy bez ramki z HUD Candy (RacePortraits.Glowa[Race], D-079), bez
	rasy piksele klasy; przeciwnik — awatar z PortretyPotworow / render z IkonyPotworow (piksele jako zapas). Pasek
	many stoi na dole ramki u obu stron (ustawiony w _zbudujTabliczke). ]]
function Interfejs:_ulozPortret(strona: string, rasa: string?)
	local p = self.paski[strona]
	if not p then
		return
	end
	p.rasa = nil
	p.obrazGracza = nil
	if rasa and RAMKI_RAS and type(RAMKI_RAS.Glowa) == "table" then
		local g = RAMKI_RAS.Glowa[rasa]
		if typeof(g) == "string" and g ~= "" and g ~= "rbxassetid://0" then
			p.rasa = rasa
			p.obrazGracza = g
		end
	end
	p.portret.Visible = true
end

-- plakietka VS (WalkaVs) z natywnym napisem i licznik tury pod nią („TURN 3”)
function Interfejs:_zbudujVS()
	local K = self.K
	-- romb VS (WalkaVs — już pomarańczowy romb z obrysem, jak na makiecie 36) z natywnym napisem
	local vs = self:_obraz(self.kadr, "Vs", {
		Name = "VS", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.11),
		Size = UDim2.fromScale(0.15, 0.15), SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = 15,
	})
	self:_tekst(vs, {
		Name = "Napis", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.62, 0.4),
		Font = NAGLOWKI, Text = "VS", TextColor3 = K.bialy, ZIndex = 16,
	}, 3)
	self.vs = vs
	-- licznik tury w granatowej pigułce pod rombem („TURN 3”); napis Kadr.Tura jak dotąd (czytają go próby), pigułka
	-- „TuraTlo” to osobne dziecko kadru pod nim (pozycje obu w _przelicz)
	local tlo = self:_pigulka(self.kadr, "Granatowa", {
		Name = "TuraTlo", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.188), Size = UDim2.fromScale(0.13, 0.06),
		ZIndex = 15, Visible = false,
	})
	self.turaTlo = tlo
	self.tura = self:_tekst(self.kadr, {
		Name = "Tura", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.218), Size = UDim2.fromScale(0.115, 0.045),
		Font = NAGLOWKI, Text = "", TextColor3 = K.bialy, ZIndex = 17,
	}, 2.5)
end

-- baner na środku (FIGHT! / VICTORY! / DEFEAT!): wstęga Candy (pigułka z końcami) z promieniami za nią
function Interfejs:_zbudujBaner()
	local K = self.K
	local baner = self:_nowy("Frame", {
		Name = "Baner", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.31),
		Size = UDim2.fromScale(0.62, 0.2), Visible = false, ZIndex = 30,
	}, self.kadr)
	self.banerSkala = self:_nowy("UIScale", { Scale = 1 }, baner)
	-- promienie (CandyKit.Kuznia.Promienie) za wstęgą FIGHT! i VICTORY!, obracają się powoli (aktualizuj)
	self.banerPromienie = C.ikona(baner, "promienie", {
		Name = "Promienie", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(2.6, 2.6),
		SizeConstraint = Enum.SizeConstraint.RelativeYY, ImageTransparency = 0.15, ZIndex = 29,
	})
	-- ramka ciała wstęgi (0,15 kadru wysokości — napis tej samej wielkości co na dawnej desce)
	local cialo = self:_nowy("Frame", {
		Name = "Cialo", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(0.72, 0.76), ZIndex = 30,
	}, baner)
	local wstega, konce = self:_wstega(cialo, "Pomaranczowa", 31)
	self.banerWstega = wstega
	self.banerKonce = konce
	self.banerCien = self:_tekst(baner, {
		Name = "Cien", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.504, 0.54), Size = UDim2.fromScale(0.62, 0.6),
		Font = NAGLOWKI, Text = "", TextColor3 = K.tusz, ZIndex = 33,
	}, 5)
	self.banerNapis = self:_tekst(baner, {
		Name = "Napis", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.62, 0.6),
		Font = NAGLOWKI, Text = "", TextColor3 = K.bialy, ZIndex = 34,
	}, 5)
	self.banerGradient = self:_nowy("UIGradient", {
		Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromHex("#FFC93C")), Enabled = false,
	}, self.banerNapis)
	self.baner = baner
end
-- wstęga z nazwą użytej umiejętności (pod licznikiem tury): pigułka z końcami, ikona w kafelku z lewej, napis
function Interfejs:_zbudujUmiejetnosc()
	local K = self.K
	local u = self:_nowy("Frame", {
		Name = "Umiejetnosc", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.272),
		Size = UDim2.fromScale(0.44, 0.07), Rotation = -2, Visible = false, ZIndex = 28,
	}, self.kadr)
	self.umSkala = self:_nowy("UIScale", { Scale = 1 }, u)
	local wstega, konce = self:_wstega(u, "Fioletowa", 28)
	self.umWstega = wstega
	self.umKonce = konce
	-- kafelek ikony na lewym końcu ciała (wystaje nad i pod wstęgę, jak na makiecie)
	local kafel = self:_nowy("Frame", {
		Name = "IkonaTlo", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0.012, 0.5), Size = UDim2.fromScale(1.18, 1.18),
		SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundColor3 = Color3.fromRGB(70, 36, 120), BorderSizePixel = 0, ZIndex = 30,
	}, u)
	self:_rog(kafel, 0.24)
	self:_obrys(kafel, 3)
	self.umKafel = kafel
	self.umNapis = self:_tekst(u, {
		Name = "Napis", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.57, 0.52), Size = UDim2.fromScale(0.8, 0.78),
		Font = NAGLOWKI, Text = "", TextColor3 = K.bialy, ZIndex = 32,
	}, 4)
	self.umiejetnosc = u
end

-- przycisk z grafiki WalkaUI: uchwyt (Frame „nazwa”) → ImageButton „Przycisk” → napis „Napis” (natywny); nazwy jak
-- dotąd (próby klikają „…JeszczeRaz.Przycisk”); powiększenie pod myszą i wciśnięcie
function Interfejs:_przycisk(rodzic: Instance, nazwa: string, tekst: string, grafika: string, wlasciwosci: { [string]: any })
	local K = self.K
	local uchwyt = self:_nowy("Frame", {
		Name = nazwa, BackgroundTransparency = 1, AnchorPoint = wlasciwosci.AnchorPoint or Vector2.zero,
		Position = wlasciwosci.Position or UDim2.new(), Size = wlasciwosci.Size,
		SizeConstraint = wlasciwosci.SizeConstraint or Enum.SizeConstraint.RelativeXY, LayoutOrder = wlasciwosci.LayoutOrder or 0,
		ZIndex = wlasciwosci.ZIndex,
	}, rodzic)
	-- agent Pawła, 10.12 (Paweł: „przyciski skipowania się glitchują”): UIScale siedział na uchwycie, który jest dzieckiem
	-- UIListLayout rzędu — powiększenie pod myszą przesuwało sąsiadów (×1 ×2 ×4, dźwięk), kursor zjeżdżał z przycisku
	-- i całość skakała w pętli. Skala siedzi teraz na samym przycisku (wyśrodkowanym w uchwycie): układ widzi stały
	-- rozmiar uchwytu, a hierarchia „…<nazwa>.Przycisk” (próby w Play) zostaje bez zmian.
	local srodek = { Name = "Przycisk", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(1, 1), ZIndex = wlasciwosci.ZIndex + 1 }
	-- grafika "@Kolor" = pigułka Candy (10.12.2026), inaczej obraz z GRAFIKI
	local p
	if string.sub(grafika, 1, 1) == "@" then
		p = self:_pigulka(uchwyt, string.sub(grafika, 2), srodek, "ImageButton")
	else
		p = self:_obraz(uchwyt, grafika, srodek, true)
	end
	local skala = self:_nowy("UIScale", { Scale = 1 }, p)
	self:_tekst(p, {
		Name = "Napis", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47),
		Size = wlasciwosci.RozmiarNapisu or UDim2.fromScale(0.74, 0.5), Font = NAGLOWKI, Text = tekst, TextColor3 = K.bialy,
		ZIndex = wlasciwosci.ZIndex + 3,
	}, 3)
	local szybko = TweenInfo.new(0.1, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local nad = false
	local function do_(v: number)
		TweenService:Create(skala, szybko, { Scale = v }):Play()
	end
	table.insert(self.polaczenia, p.MouseEnter:Connect(function()
		nad = true
		do_(1.07)
	end))
	table.insert(self.polaczenia, p.MouseLeave:Connect(function()
		nad = false
		do_(1)
	end))
	table.insert(self.polaczenia, p.MouseButton1Down:Connect(function()
		do_(0.92)
	end))
	table.insert(self.polaczenia, p.MouseButton1Up:Connect(function()
		do_(if nad then 1.07 else 1)
	end))
	return uchwyt, p
end

--[[ Dolny prawy róg (makieta Pawła): ×1 ×2 ×4, SKIP w jednym rzędzie (UIListLayout od prawej). Każdy element
	jest osobnym dzieckiem rzędu, więc ukryty (np. SKIP przy pierwszej walce z gatunkiem, D-078) nie zostawia dziury.
	Wysokość 0,115 kadru (telefon 390 pkt: ok. 45 pkt — wygodnie pod kciuk). ]]
function Interfejs:_zbudujRzadPrzyciskow()
	local rzad = self:_nowy("Frame", {
		Name = "Przyciski", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(0.975, 0.955),
		Size = UDim2.fromScale(0.8, WYS_PRZYCISKOW), ZIndex = 40,
	}, self.kadr)
	self.rzadUklad = self:_nowy("UIListLayout", {
		FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Right,
		VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder,
	}, rzad)
	self.rzad = rzad
end

function Interfejs:_zbudujPomin()
	-- 10.12: żółta pigułka Candy (dawniej BtnSzerokiZolty); rozmiar i napis jak dotąd
	local uchwyt, p = self:_przycisk(self.rzad, "Pomin", "SKIP", "@Zolta", {
		Size = UDim2.fromScale(492 / 187, 1), SizeConstraint = Enum.SizeConstraint.RelativeYY, LayoutOrder = 3, ZIndex = 40,
		RozmiarNapisu = UDim2.fromScale(0.6, 0.5),
	})
	uchwyt.Visible = false
	self.pomin = uchwyt
	self.pominPrzycisk = p
	-- informacja w miejscu przycisku, gdy pomijać nie wolno (D-078) — nie przycisk, dwa wiersze
	local info = self:_tekst(self.rzad, {
		Name = "PominInfo", Size = UDim2.fromScale(3.2, 1), SizeConstraint = Enum.SizeConstraint.RelativeYY, LayoutOrder = 4,
		Font = NAGLOWKI, Text = "", TextColor3 = self.K.zolty, TextWrapped = true, TextXAlignment = Enum.TextXAlignment.Right,
		ZIndex = 40, Visible = false,
	}, 2.5)
	self.pominInfo = info
	self.pominInfoCzas = 0
end

-- przyciski tempa: ×1 / ×2 / ×3 / ×4 — pigułki Candy (aktywna żółta, reszta niebieskie), każda 1,1 wysokości rzędu.
-- D-291 (Karol 16.12.2026): gracz widzi tylko tempa odblokowane w drzewku (węzły SPEED ×2 → ×3 → ×4); pokazTempo
-- dostaje najszybsze dozwolone i układa tyle pigułek, ile trzeba (samo ×1 = bez paska)
local TEMPA = { 1, 2, 3, 4 }
local SZER_TEMPA, ODSTEP_TEMPA = 1.1, 0.08
local function szerPasaTempa(n: number): number
	return n * SZER_TEMPA + (n - 1) * ODSTEP_TEMPA
end
function Interfejs:_zbudujTempo()
	local szerPasa = szerPasaTempa(#TEMPA)
	local pas = self:_nowy("Frame", {
		Name = "Tempo", BackgroundTransparency = 1, Size = UDim2.fromScale(szerPasa, 1), SizeConstraint = Enum.SizeConstraint.RelativeYY,
		LayoutOrder = 1, Visible = false, ZIndex = 40,
	}, self.rzad)
	self.tempoPrzyciski = {}
	for i, t in TEMPA do
		local uchwyt, p = self:_przycisk(pas, "Tempo" .. t, "×" .. t, "@Niebieska", {
			Position = UDim2.fromScale((i - 1) * (SZER_TEMPA + ODSTEP_TEMPA) / szerPasa, 0), Size = UDim2.fromScale(SZER_TEMPA / szerPasa, 1),
			ZIndex = 40, RozmiarNapisu = UDim2.fromScale(0.64, 0.5),
		})
		self.tempoPrzyciski[t] = { uchwyt = uchwyt, przycisk = p }
	end
	self.tempoPas = pas
end

-- D-291: pas tempa tylko z pigułkami 1…maks (rozmiar pasa i pozycje liczone na nowo)
function Interfejs:_ulozTempo(maks: number)
	local n = 0
	for _, t in TEMPA do
		if t <= maks then
			n += 1
		end
	end
	local szerPasa = szerPasaTempa(math.max(1, n))
	self.tempoPas.Size = UDim2.fromScale(szerPasa, 1)
	local i = 0
	for _, t in TEMPA do
		local pr = self.tempoPrzyciski[t]
		pr.uchwyt.Visible = t <= maks
		if t <= maks then
			pr.uchwyt.Position = UDim2.fromScale(i * (SZER_TEMPA + ODSTEP_TEMPA) / szerPasa, 0)
			pr.uchwyt.Size = UDim2.fromScale(SZER_TEMPA / szerPasa, 1)
			i += 1
		end
	end
	self.tempoMaks = maks
end

-- Karol 2.01.2027 (zadanie: uwagi graczy): przycisku dźwięku w walce nie ma — głośność jest w opcjach (suwaki)

--[[ Zapowiedzi pasywek (v3): krótka karteczka pod tabliczką strony na starcie walki — „PASYWKA: KOLOS” i premie
	z danych silnika („+4% życia · +2% obrażeń”), po kolei, każda ok. 1,2 s. Pasywki działają w liczbach (bez
	zdarzeń w dzienniku), więc to jedyny ślad, skąd premia. Na telefonie: tytuł ok. 15 pkt, premie ok. 13 pkt. ]]
local ZRODLA_PASYWEK = {
	-- { tytuł, ikona pikselowa (zapas), kolor kółka, ikona Candy (CandyWalki.OBRAZY) }
	slot = { "PASSIVE", "gwiazda", "#8E5CF0", "gwiazda" },
	bron = { "WEAPON", "bron", "#F2902E", "miecz" },
	legenda = { "LEGEND", "feniks", "#FFB82E", "swiatlo" },
}
function Interfejs:_zbudujPasywki()
	local K = self.K
	self.pasywki = {}
	for _, strona in { "gracz", "wrog" } do
		local lewa = strona == "gracz"
		local ax = if lewa then 0 else 1
		-- 10.12: karteczka = płyta Okienko Candy, kolorowe kółko z ikoną, biały tytuł z obrysem, linia granatowa
		local ramka = self:_plyta(self.kadr, "Okienko", {
			Name = if lewa then "PasywkaGracza" else "PasywkaWroga", AnchorPoint = Vector2.new(ax, 0),
			Position = UDim2.fromScale(if lewa then 0.025 else 0.975, 0.315), Size = UDim2.fromScale(0.44, 0.088),
			Rotation = if lewa then -1 else 1, ZIndex = 26, Visible = false,
		}, 22)
		local skala = self:_nowy("UIScale", { Scale = 1 }, ramka)
		local poleIkony = self:_nowy("Frame", {
			Name = "PoleIkony", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0.02, 0.5),
			Size = UDim2.fromScale(0.74, 0.74), SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundColor3 = K.fiolet,
			BorderSizePixel = 0, ZIndex = 27,
		}, ramka)
		self:_rog(poleIkony, 0.5)
		self:_obrys(poleIkony, 2.5)
		self:_nowy("UIGradient", {
			Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(200, 200, 210)),
		}, poleIkony)
		local tytul = self:_tekst(ramka, {
			Name = "Tytul", Position = UDim2.fromScale(0.15, 0.08), Size = UDim2.fromScale(0.82, 0.46), Font = NAGLOWKI,
			Text = "", TextColor3 = K.bialy, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 27,
		}, 2.5)
		local linia = self:_tekst(ramka, {
			Name = "Linia", Position = UDim2.fromScale(0.15, 0.54), Size = UDim2.fromScale(0.82, 0.38), Font = C.FREDOKA,
			Text = "", TextColor3 = C.GRANAT, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 27,
		}, 0)
		self.pasywki[strona] = { ramka = ramka, skala = skala, poleIkony = poleIkony, tytul = tytul, linia = linia,
			kolejka = {}, czas = 0, pokazane = {} }
	end
end

-- opisy: { { nazwa, linia, zrodlo = "slot" | "bron", legendarna } } (PlanWalki.opisPasywki); czas = s na jedną
function Interfejs:zapowiedzPasywki(strona: string, opisy, czas: number?)
	local z = self.pasywki and self.pasywki[strona]
	if not z then
		return
	end
	z.kolejka = table.clone(opisy or {})
	z.czasNaJedna = czas or 1.25
	z.czas = 0
	z.pokazane = {}
	z.ramka.Visible = false
end

function Interfejs:ukryjPasywki()
	for _, z in self.pasywki or {} do
		table.clear(z.kolejka)
		z.ramka.Visible = false
		z.czas = 0
	end
end

function Interfejs:_pokazPasywke(z, opis)
	local zr = ZRODLA_PASYWEK[if opis.legendarna then "legenda" else opis.zrodlo] or ZRODLA_PASYWEK.slot
	for _, nazwa in { "Ikona", "Obraz" } do
		local stara = z.poleIkony:FindFirstChild(nazwa)
		if stara then
			stara:Destroy()
		end
	end
	z.poleIkony.BackgroundColor3 = Color3.fromHex(zr[3])
	local obraz = C.ikona(z.poleIkony, zr[4], {
		Name = "Obraz", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.74, 0.74),
		ZIndex = 28,
	})
	if not obraz then
		self:_ikona(z.poleIkony, zr[2], 0.14)
	end
	z.tytul.Text = zr[1] .. ": " .. wielkie(Interfejs.poAngielsku(opis.nazwa))
	z.linia.Text = opis.linia
	z.ramka.Visible = true
	z.ramka:SetAttribute("Pasywka", opis.nazwa)
	z.skala.Scale = 0.5
	TweenService:Create(z.skala, TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	table.insert(z.pokazane, opis.nazwa)
end

function Interfejs:_aktualizujPasywki(dt: number)
	for _, z in self.pasywki or {} do
		if z.ramka.Visible or #z.kolejka > 0 then
			z.czas -= dt
			if z.czas <= 0 then
				if #z.kolejka > 0 then
					self:_pokazPasywke(z, table.remove(z.kolejka, 1))
					z.czas = z.czasNaJedna or 1.25
				else
					z.ramka.Visible = false
				end
			end
		end
	end
end

-- D-078: przy pierwszej walce z gatunkiem nie ma przycisku POMIŃ — w jego miejscu krótka informacja (start walki
-- i próba pominięcia spacją); czas w sekundach rzeczywistych
function Interfejs:pokazInfoPominiecia(tekst: string, czas: number)
	self.pominInfo.Text = tekst
	self.pominInfo.Visible = true
	self.pominInfoCzas = czas
end

function Interfejs:ukryjInfoPominiecia()
	self.pominInfo.Visible = false
	self.pominInfoCzas = 0
end

--[[ Ekran wyniku (10.12: skórka Candy Sky, makieta 36): przyciemnione tło, karta = płyta Okienko Candy, wstęga
	tytułu (pigułka z końcami: VICTORY! żółta z obracanymi promieniami za nią, DEFEAT łupkowa), podtytuł granatowy,
	„REWARDS”, kafle nagród (płyta Kafel Candy; pusty — szary, ikona przygaszona, „—”) z podpisami pod spodem,
	pigułki NEXT (żółta, = dawne JESZCZE RAZ: ta sama walka, nowe ziarno) i CLOSE (czerwona, = ZAMKNIJ). W walkach
	w lesie odtwarzacz chowa NEXT (bezPowtorki) — CLOSE staje wtedy na środku. Kafle: Rybki (GoldFish), diamenty (Gem)
	i XP zawsze, składnik z potwora (D-235, od 5.12 zamiast żetonu krainy — żeton dalej wpada do stanu gracza dla
	kuźni, ale karta go nie pokazuje) i odłamek ewolucji tylko, gdy walka je daje.
	Hierarchia Kadr.Wynik.Karta.JeszczeRaz.Przycisk jak dotąd (próby w Play). ]]
-- Playtest #25 (Paweł 14.12.2026): kafel „przedmiot” = przedmiot za pierwszą wygraną ze Strażnikiem (walka.przedmiotPierwszy
-- z serwera potworów, las: Forest Gem) — pierwszy w rzędzie, widoczny tylko wtedy; ikona z danych (obraz), a do czasu
-- wgrania zapasowa ikona kryształu (IkonaOdlamek); pod rzędem jedna linia opisu („Forest Gem: Activates the teleport gate.”)
local KAFLE_WYNIKU = {
	{ id = "przedmiot", obraz = "IkonaOdlamek", przedmiot = true, podpis = "ITEM" },
	{ id = "zdobycz", obraz = "IkonaOdlamek", zdobycz = true, podpis = "NEW ITEM" }, -- D-292: przedmiot z potwora (kowal)
	{ id = "rybki", obraz = "Rybka", stale = true, pole = "zloto", podpis = "FISH" },
	{ id = "gemy", obraz = "Diament", stale = true, pole = "gemy", podpis = "DIAMONDS" },
	{ id = "xp", obraz = "IkonaXP", stale = true, pole = "doswiadczenie", podpis = "EXP" },
	{ id = "skladnik", obraz = "IkonaZeton", skladnik = true, podpis = "LOOT" }, -- ikona składnika podmieniana przy pokazie
	{ id = "shard", obraz = "IkonaOdlamek", pole = "shard_ewolucji", podpis = "SHARD" },
}
local SZARY_KAFEL = Color3.fromRGB(196, 202, 214)
function Interfejs:_zbudujWynik()
	local K = self.K
	-- przyciemnienie całego ekranu (także pasów kadru) — rozmiar i położenie w _przelicz
	local tlo = self:_nowy("Frame", {
		Name = "Przyciemnienie", BackgroundColor3 = Color3.fromHex("#140E1E"), BackgroundTransparency = 0.42, BorderSizePixel = 0,
		Visible = false, Active = true, ZIndex = 58,
	}, self.kadr)
	local uchwyt = self:_nowy("Frame", {
		Name = "Wynik", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.53),
		Size = UDim2.fromScale(0.9, 0.76), Visible = false, ZIndex = 60,
	}, self.kadr)
	self:_nowy("UIAspectRatioConstraint", { AspectRatio = 1.62 }, uchwyt)
	self.wynikSkala = self:_nowy("UIScale", { Scale = 1 }, uchwyt)
	-- promienie za wstęgą (tylko wygrana; obracane w aktualizuj) — pod kartą, więc widać je nad jej górną krawędzią
	local promienie = C.ikona(uchwyt, "promienie", {
		Name = "Promienie", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.15), Size = UDim2.fromScale(0.78, 0.78),
		SizeConstraint = Enum.SizeConstraint.RelativeYY, ImageTransparency = 0.15, ZIndex = 60, Visible = false,
	})
	local karta = self:_plyta(uchwyt, "Okienko", {
		Name = "Karta", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromScale(0.94, 0.86),
		ZIndex = 61,
	}, 44)
	-- wstęga tytułu: ramka „Wstega” (końce + ciało pigułki), napis z cieniem
	local wstega = self:_nowy("Frame", {
		Name = "Wstega", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.15),
		Size = UDim2.fromScale(0.62, 0.22), ZIndex = 63,
	}, uchwyt)
	local cialo, konce = self:_wstega(wstega, "Zolta", 64, "Cialo")
	local tytulCien = self:_tekst(wstega, {
		Name = "TytulCien", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.505, 0.53), Size = UDim2.fromScale(0.82, 0.8),
		Font = NAGLOWKI, Text = "", TextColor3 = K.tusz, ZIndex = 65,
	}, 6)
	local tytul = self:_tekst(wstega, {
		Name = "Tytul", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.82, 0.8),
		Font = NAGLOWKI, Text = "", TextColor3 = K.bialy, ZIndex = 66,
	}, 5)
	-- napisy na karcie: ułamki karty (karta = 0,86 wysokości uchwytu, wstęga zachodzi na jej górę)
	local podtytul = self:_tekst(karta, {
		Name = "Podtytul", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.2), Size = UDim2.fromScale(0.84, 0.075),
		Font = C.FREDOKA, Text = "", TextColor3 = C.GRANAT, ZIndex = 62,
	}, 0)
	self:_tekst(karta, {
		Name = "Nagrody", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.3), Size = UDim2.fromScale(0.5, 0.085),
		Font = NAGLOWKI, Text = "REWARDS", TextColor3 = Color3.fromRGB(255, 214, 80), ZIndex = 62,
	}, 3)
	local rzadKafli = self:_nowy("Frame", {
		Name = "Kafle", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.405),
		Size = UDim2.fromScale(0.92, 0.25), ZIndex = 62,
	}, karta)
	self:_nowy("UIListLayout", {
		FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Top, Padding = UDim.new(0.025, 0), SortOrder = Enum.SortOrder.LayoutOrder,
	}, rzadKafli)
	local kafle = {}
	for i, opis in KAFLE_WYNIKU do
		local kafel = self:_plyta(rzadKafli, "Kafel", {
			Name = "Kafel_" .. opis.id, Size = UDim2.fromScale(1, 1), SizeConstraint = Enum.SizeConstraint.RelativeYY, LayoutOrder = i,
			ZIndex = 62,
		}, 22)
		local skala = self:_nowy("UIScale", { Scale = 1 }, kafel)
		-- agent Pawła, 14.12 (playtest #5b: ikona EXP i łupu krzywo, nachodziła na liczbę): ikona w górnej części kafla
		-- (0,12–0,6), liczba w dolnej (0,67–0,93) — odstęp między nimi, każda ikona na tej samej osi
		local ikona = self:_obraz(kafel, opis.obraz, {
			Name = "Ikona", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.36), Size = UDim2.fromScale(0.56, 0.48),
			ScaleType = Enum.ScaleType.Fit, ZIndex = 63,
		})
		local wartosc = self:_tekst(kafel, {
			Name = "Wartosc", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.8), Size = UDim2.fromScale(0.84, 0.26),
			Font = NAGLOWKI, Text = "", TextColor3 = K.bialy, ZIndex = 64,
		}, 3)
		-- podpis pod kaflem (makieta 36): nazwa nagrody, Fredoka niebieska
		local podpis = self:_tekst(kafel, {
			Name = "Podpis", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 1.04), Size = UDim2.fromScale(1.4, 0.24),
			Font = C.FREDOKA, Text = opis.podpis, TextColor3 = C.NIEB_TXT, ZIndex = 63,
		}, 0)
		kafle[opis.id] = { ramka = kafel, skala = skala, wartosc = wartosc, ikona = ikona, opis = opis, podpis = podpis }
	end
	-- opis przedmiotu za pierwszą wygraną (#25): linia pod rzędem kafli, widoczna tylko z kaflem „przedmiot”
	-- (wtedy rząd jest odrobinę niższy i wyżej — RZAD_Z_OPISEM — żeby linia nie wchodziła na NEXT / CLOSE)
	local opisPrzedmiotu = self:_tekst(karta, {
		Name = "OpisPrzedmiotu", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.672), Size = UDim2.fromScale(0.84, 0.055),
		Font = C.FREDOKA, Text = "", TextColor3 = C.GRANAT, ZIndex = 63, Visible = false,
	}, 0)
	-- 15.12.2026 (telefon): NEXT i CLOSE nie mniejsze niż cel dotyku 44 pkt (na telefonie karta wyniku jest niska, bo
	-- zaczyna się pod kartami walczących — 0,17 karty dawało ok. 33 pkt); środek przycisku stoi tam, gdzie dotąd, więc
	-- powiększony rośnie po równo w górę i w dół (dół karty ma zapas 0,08)
	local wl = { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromScale(0.17 * 492 / 187, 0.17), SizeConstraint = Enum.SizeConstraint.RelativeYY,
		ZIndex = 66, RozmiarNapisu = UDim2.fromScale(0.6, 0.48) }
	wl.Position = UDim2.fromScale(0.33, 0.92 - 0.17 / 2)
	local jeszczeUchwyt, jeszczePrzycisk = self:_przycisk(karta, "JeszczeRaz", "NEXT", "@Zolta", wl)
	wl.Position = UDim2.fromScale(0.67, 0.92 - 0.17 / 2)
	local zamknijUchwyt, zamknijPrzycisk = self:_przycisk(karta, "Zamknij", "CLOSE", "@Czerwona", wl)
	self.minDotyku = self.minDotyku or {}
	for _, u in { jeszczeUchwyt, zamknijUchwyt } do
		table.insert(self.minDotyku, { ograniczenie = self:_nowy("UISizeConstraint", {}, u), proporcje = 492 / 187 })
	end
	local stopka = self:_tekst(uchwyt, {
		Name = "Stopka", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 1.015), Size = UDim2.fromScale(0.98, 0.04),
		Font = Enum.Font.GothamBold, Text = "", TextColor3 = K.bialy, ZIndex = 62, Visible = false,
	}, 2)
	self.wynik = {
		uchwyt = uchwyt, tlo = tlo, wstega = wstega, cialo = cialo, konce = konce, promienie = promienie, tytul = tytul,
		tytulCien = tytulCien, podtytul = podtytul, kafle = kafle, jeszcze = jeszczePrzycisk, zamknij = zamknijPrzycisk,
		jeszczeUchwyt = jeszczeUchwyt, zamknijUchwyt = zamknijUchwyt, stopka = stopka, liczniki = {},
		rzadKafli = rzadKafli, opisPrzedmiotu = opisPrzedmiotu,
	}
end

------------------------------------------------------------------ sterowanie z odtwarzacza
-- strony: walka.strony; aktorzy: { gracz = klucz aktora, wrog = klucz aktora }
function Interfejs:ustawStrony(strony, aktorzy)
	for strona, dane in strony do
		local p = self.paski[strona]
		if p then
			-- po angielsku (pytanie 120): gracz „GOBLIN MAGE” (rasa z atrybutu Race + klasa), potwór z tabeli nazw
			local klucz = aktorzy[strona] or ""
			local nazwa = NAZWY_AKTOROW[klucz] or wielkie(Interfejs.poAngielsku(tostring(dane.nazwa or "")))
			local rasa = nil
			if strona == "gracz" then
				local lp = game:GetService("Players").LocalPlayer
				local r = lp and lp:GetAttribute("Race")
				rasa = if typeof(r) == "string" and RASY[r] then r else nil
				if rasa then
					nazwa = RASY[rasa] .. " " .. nazwa
				end
			elseif type(dane.nazwaGracza) == "string" and dane.nazwaGracza ~= "" then
				-- Paweł 1.01.2027: pojedynek — na karcie przeciwnika nick gracza i głowa jego rasy
				nazwa = dane.nazwaGracza
				rasa = if type(dane.rasa) == "string" and RASY[dane.rasa] then dane.rasa else nil
			end
			p.nazwa.Text = nazwa
			p.maks = math.max(1, dane.zycie)
			p.hp = dane.zycie
			p.cel, p.pokazane, p.duchPokazany, p.duchCzeka, p.wstrzas = 1, 1, 1, 0, 0
			p.liczba.Text = C.ulamek(dane.zycie, dane.zycie)
			p.wypelnienie.Size = UDim2.fromScale(1, 1)
			p.wypelnienie.Visible = true
			p.duch.Size = UDim2.fromScale(1, 1)
			p.tabliczka.Rotation = p.obrotBazowy
			p.blaskZycia.BackgroundTransparency = 1
			p.blaskZyciaCzas = 0
			p.legenda.Visible = false
			local m = p.mana
			m.maks = math.max(1, tonumber(dane.mana_maks) or 100)
			m.blyskCzas, m.wiek, m.spowolniona, m.gotowa = 0, 0, false, false
			self:ustawMane(strona, tonumber(dane.mana) or 0, { natychmiast = true })
			self:_ulozPortret(strona, rasa)
			self:_portret(p.portret, aktorzy[strona] or "oko", p.obrazGracza)
			-- przeciwnik-postać (pojedynek z lustrem, v3) ma w dzienniku rangę „gracz” — na tabliczce „DUEL”
			local kluczRangi = if strona == "wrog" and dane.rodzaj == "postac" then "pojedynek"
				elseif RANGI[dane.ranga] then dane.ranga else "zwykly"
			local r = RANGI[kluczRangi]
			-- 10.12: ranga w osobnej pigułce za pigułką LV (makieta 36), nie w napisie poziomu
			p.poziom.Text = "LV " .. tostring(dane.poziom)
			p.rangaNapis.Text = r[1]
			p.ranga.Visible = strona == "wrog" and r[1] ~= ""
			C.ustawKolor(p.ranga, KOLOR_RANGI[kluczRangi] or "Niebieska")
			self:_ulozNaglowek(strona)
			self:ustawEfekty(strona, {})
		end
	end
	self:ustawTure(0)
	self:_ustawStaty(strony)
end

--[[ Statystyki w walce (D-287, Karol 16.12.2026, pytanie 214 b; makieta assets/makiety/candy-sky/42_walka_statystyki.jpg)
	• Zawsze widoczny (gdy widać karty walczących) rząd gracza: granatowa pigułka „DMG a-b  CRIT x%  DODGE y%” w lewym
	  dolnym rogu, na wysokości przycisków. DMG = widełki zwykłego ciosu bez obrony celu (silnik: opisStrony).
	• Dotknięcie pigułki albo karty życia (dowolnej strony) rozwija statystyki, następne zwija. Domyślnie zwinięte — na
	  telefonie nic nie zasłania animacji, dopóki gracz sam nie rozwinie; stan pamiętany do wyjścia z gry.
	• Szeroki ekran (komputer, tablet): jak makieta — karta „YOUR STATS” wokół pigułki (lewy dół) i karta „<WRÓG> STATS”
	  nad przyciskami (prawy dół), kafle 2 × 3 z ikonami z arkusza statystyk (StatIkonyArkusz, D-256).
	• Telefon (karta wroga nie mieści się między ikonami efektów a przyciskami): jedna karta porównania nad pigułką —
	  wiersz ikon, wiersz YOU, wiersz wroga i jego DMG / CRIT / DODGE. Przełożenie zamiast pomniejszania: napisy ≥ 14 pkt.
	• Liczba wroga czerwona, gdy wyższa niż gracza, zielona, gdy niższa (makieta); kostka przy nazwie wroga, gdy jego
	  statystyki wylosował serwer (±10 % wokół wartości poziomu). Liczby przez Liczby.skrot (C.skrot, D-252).
	Atrybuty GUI dla prób: StatyWidoczne, StatyRozwiniete, StatyUklad („szeroki” / „telefon”). ]]
local STATY = {
	{ klucz = "sila", skrot = "STR", kom = Vector2.new(0, 0) },
	{ klucz = "kondycja", skrot = "CON", kom = Vector2.new(128, 0) },
	{ klucz = "inteligencja", skrot = "INT", kom = Vector2.new(256, 0) },
	{ klucz = "zrecznosc", skrot = "DEX", kom = Vector2.new(384, 0) },
	{ klucz = "szczescie", skrot = "LUCK", kom = Vector2.new(0, 128) },
	{ klucz = "pancerz", skrot = "ARM", kom = Vector2.new(128, 128) },
}
local ARKUSZ_STATYSTYK = "rbxassetid://129908412953196" -- StatIkonyArkusz 512 × 256, komórki 128 px
-- wymiary w punktach kadru 720 px (makieta 1920 × 1080 ÷ 1,5); jednostka nie mniejsza niż 0,85 pkt (telefon: ≥ 14 pkt)
local ST = {
	kafelW = 132, kafelH = 32, odstepX = 10, odstepY = 6, tytulH = 26, pigH = 30, marg = 12, odstep = 7, pad = 12,
	kolNazwy = 84, kolW = 46, ikonyH = 30, wierszH = 28, stopkaH = 30,
}
local MIN_NAPIS_STATOW = 14 -- pkt
local KOLOR_WYZSZEJ = Color3.fromHex("FF5B4F")
local KOLOR_NIZSZEJ = Color3.fromHex("7BE25A")
local pamiecStatow = { rozwiniete = false } -- do wyjścia z gry (moduł żyje w kliencie przez całą sesję)

local function szerokoscNapisu(tekst: string, wys: number): number
	local ok, v = pcall(function()
		return TextService:GetTextSize(tekst, math.max(1, math.floor(wys + 0.5)), NAGLOWKI, Vector2.new(10000, 1000))
	end)
	return if ok and v then v.X else #tekst * wys * 0.66
end

-- kostka (statystyki wylosowane): biały kafelek z pięcioma czerwonymi oczkami, z natywnych ramek
function Interfejs:_kostka(rodzic: Instance, zi: number): Frame
	local k = self:_nowy("Frame", {
		Name = "Kostka", BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, AnchorPoint = Vector2.new(0, 0.5),
		Visible = false, ZIndex = zi,
	}, rodzic)
	self:_rog(k, 0.22)
	self:_obrys(k, 2)
	for _, o in { { 0.27, 0.27 }, { 0.73, 0.27 }, { 0.5, 0.5 }, { 0.27, 0.73 }, { 0.73, 0.73 } } do
		local oczko = self:_nowy("Frame", {
			Name = "Oczko", BackgroundColor3 = Color3.fromHex("E8452C"), BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(o[1], o[2]), Size = UDim2.fromScale(0.2, 0.2), ZIndex = zi + 1,
		}, k)
		self:_rog(oczko, 0.5)
	end
	return k
end

-- granatowa pigułka z napisem DMG / CRIT / DODGE (tor paska z zestawu)
function Interfejs:_statStopka(rodzic: Instance, nazwa: string, zi: number)
	local stopka = C.plyta(rodzic, "Tor", { Name = nazwa, ZIndex = zi })
	self.utworzono += 1
	local napis = self:_tekst(stopka, {
		Name = "Napis", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.58),
		Font = NAGLOWKI, Text = "", TextColor3 = self.K.bialy, ZIndex = zi + 2,
	}, 2)
	return stopka, napis
end

-- kafel statystyki (makieta): biała pigułka, ikona wystająca z lewej, skrót granatem, liczba z obrysem po prawej
function Interfejs:_statKafel(rodzic: Instance, s, zi: number)
	local kafel = self:_pigulka(rodzic, "Biala", { Name = "Kafel" .. s.skrot, ZIndex = zi })
	self:_nowy("ImageLabel", {
		Name = "Ikona", BackgroundTransparency = 1, Image = ARKUSZ_STATYSTYK, ImageRectOffset = s.kom,
		ImageRectSize = Vector2.new(128, 128), ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.12, 0.5), Size = UDim2.fromScale(1.3, 1.3), SizeConstraint = Enum.SizeConstraint.RelativeYY,
		ZIndex = zi + 2,
	}, kafel)
	self:_tekst(kafel, {
		Name = "Nazwa", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0.29, 0.5), Size = UDim2.fromScale(0.32, 0.52),
		Font = NAGLOWKI, Text = s.skrot, TextColor3 = C.NAVY, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = zi + 2,
	})
	local wartosc = self:_tekst(kafel, {
		Name = "Wartosc", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromScale(0.93, 0.5), Size = UDim2.fromScale(0.34, 0.66),
		Font = NAGLOWKI, Text = "", TextColor3 = self.K.bialy, TextXAlignment = Enum.TextXAlignment.Right, ZIndex = zi + 2,
	}, 2.5)
	return kafel, wartosc
end

-- karta jednej strony (szeroki ekran): tytuł (+ kostka), kafle 2 × 3; u wroga także stopka DMG / CRIT / DODGE
function Interfejs:_statKarta(strona: string)
	local lewa = strona == "gracz"
	local zi = 20
	local karta = self:_plyta(self.kadr, "Okienko", {
		Name = if lewa then "StatyGracza" else "StatyWroga", AnchorPoint = Vector2.new(if lewa then 0 else 1, 1),
		Visible = false, ZIndex = zi,
	}, 40)
	local tytul = self:_tekst(karta, {
		Name = "Tytul", Font = NAGLOWKI, Text = "", TextColor3 = self.K.bialy, ZIndex = zi + 2,
	}, 2.5)
	local c = { karta = karta, tytul = tytul, kostka = self:_kostka(karta, zi + 2), kafle = {} }
	for _, s in STATY do
		local kafel, wartosc = self:_statKafel(karta, s, zi + 1)
		c.kafle[s.klucz] = { kafel = kafel, wartosc = wartosc }
	end
	-- D-292 (Karol 16.12): stopka DMG / CRIT / DODGE na obu kartach (dawna pigułka gracza zniknęła z rogu ekranu)
	c.stopka, c.stopkaNapis = self:_statStopka(karta, "Stopka", zi + 1)
	return c
end

-- karta porównania (telefon): ikony w nagłówku, wiersze YOU i wroga, stopka DMG / CRIT / DODGE wroga
function Interfejs:_statPorownanie()
	local zi = 20
	local K = self.K
	local karta = self:_plyta(self.kadr, "Okienko", {
		Name = "StatyPorownanie", AnchorPoint = Vector2.new(0, 1), Visible = false, ZIndex = zi,
	}, 40)
	local p = { karta = karta, ikony = {}, gracz = {}, wrog = {} }
	for i, s in STATY do
		p.ikony[i] = self:_nowy("ImageLabel", {
			Name = "Ikona" .. s.skrot, BackgroundTransparency = 1, Image = ARKUSZ_STATYSTYK, ImageRectOffset = s.kom,
			ImageRectSize = Vector2.new(128, 128), ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = zi + 2,
		}, karta)
		for _, strona in { "gracz", "wrog" } do
			p[strona][s.klucz] = self:_tekst(karta, {
				Name = (if strona == "gracz" then "Gracz" else "Wrog") .. s.skrot, AnchorPoint = Vector2.new(0.5, 0.5), Font = NAGLOWKI,
				Text = "", TextColor3 = K.bialy, ZIndex = zi + 2,
			}, 2.5)
		end
	end
	p.nazwaG = self:_tekst(karta, {
		Name = "NazwaGracza", AnchorPoint = Vector2.new(0, 0.5), Font = NAGLOWKI, Text = "YOU", TextColor3 = K.zolty,
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = zi + 2,
	}, 2.5)
	p.nazwaW = self:_tekst(karta, {
		Name = "NazwaWroga", AnchorPoint = Vector2.new(0, 0.5), Font = NAGLOWKI, Text = "", TextColor3 = Color3.fromHex("FFC2BC"),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = zi + 2,
	}, 2.5)
	p.kostka = self:_kostka(karta, zi + 2)
	-- D-292: dwie stopki — gracza („YOU DMG …”, dawna pigułka) i wroga
	p.stopkaG, p.stopkaGNapis = self:_statStopka(karta, "StopkaGracza", zi + 1)
	p.stopka, p.stopkaNapis = self:_statStopka(karta, "Stopka", zi + 1)
	return p
end

--[[ D-292 (Karol 16.12.2026, po własnym przejściu gry): „statystyki potwora i gracza rozsuwane pod oknem życia gracza —
	po prostu jako strzałka przy UI profilu gracza; tak samo przycisk AUTO walki”. Zamiast pigułki DMG / CRIT / DODGE
	w lewym dolnym rogu: mała granatowa zakładka ze strzałką pod portretem każdej strony (StrzalkaGracza, StrzalkaWroga);
	dotknięcie strzałki (albo karty życia) rozwija statystyki pod kartami walczących, następne zwija. Pod strzałką gracza
	stoi miejsce na przycisk AUTO (MiejsceAuto, Frame w kadrze) — src/client/AutoWalkaClient wkłada tam swój przycisk na
	czas walki w krainie. Ikony efektów i zapowiedzi pasywek schodzą pod rozwinięte karty (żeby ich nie zasłaniały). ]]
function Interfejs:_zbudujStaty()
	local st = { karty = { gracz = self:_statKarta("gracz"), wrog = self:_statKarta("wrog") }, porownanie = self:_statPorownanie(),
		strzalki = {} }
	local function przelacz()
		self:przelaczStaty()
	end
	local kit = C.Kit
	local obrazStrzalki = kit and kit.Male and kit.Male.StrzalkaDol
	for _, strona in { "gracz", "wrog" } do
		local ramka = self:_pigulka(self.kadr, "Granatowa", {
			Name = if strona == "gracz" then "StrzalkaGracza" else "StrzalkaWroga", AnchorPoint = Vector2.new(0.5, 0),
			Visible = false, ZIndex = 24,
		})
		local obraz
		if type(obrazStrzalki) == "table" and type(obrazStrzalki[1]) == "string" then
			obraz = self:_nowy("ImageLabel", {
				Name = "Strzalka", BackgroundTransparency = 1, Image = obrazStrzalki[1], ScaleType = Enum.ScaleType.Fit,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.62, 0.62),
				ZIndex = 26,
			}, ramka)
		else
			obraz = self:_tekst(ramka, {
				Name = "Strzalka", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.6, 0.8),
				Font = NAGLOWKI, Text = "V", TextColor3 = self.K.zolty, ZIndex = 26,
			}, 2)
		end
		-- cel dotyku: co najmniej MIN_DOTYK pkt wysokości (zakładka na telefonie ma ok. 20 pkt)
		local dotyk = self:_nowy("TextButton", {
			Name = "Dotyk", BackgroundTransparency = 1, Text = "", AutoButtonColor = false, Selectable = false,
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), ZIndex = 27,
		}, ramka)
		table.insert(self.polaczenia, dotyk.Activated:Connect(przelacz))
		st.strzalki[strona] = { ramka = ramka, obraz = obraz, dotyk = dotyk }
	end
	st.miejsceAuto = self:_nowy("Frame", {
		Name = "MiejsceAuto", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Visible = false, ZIndex = 24,
	}, self.kadr)
	-- przycisk AUTO w miejscu (albo jego zniknięcie) zmienia miejsce zapowiedzi pasywek
	table.insert(self.polaczenia, st.miejsceAuto.ChildAdded:Connect(function()
		task.defer(function()
			if not self.zniszczony then
				self:_ulozStaty()
			end
		end)
	end))
	table.insert(self.polaczenia, st.miejsceAuto.ChildRemoved:Connect(function()
		task.defer(function()
			if not self.zniszczony then
				self:_ulozStaty()
			end
		end)
	end))
	for _, p in self.paski do
		local b = self:_nowy("TextButton", {
			Name = "DotykStatow", BackgroundTransparency = 1, Text = "", AutoButtonColor = false, Selectable = false,
			Size = UDim2.fromScale(1, 1), ZIndex = 30,
		}, p.tabliczka)
		table.insert(self.polaczenia, b.Activated:Connect(przelacz))
	end
	self.staty = st
	self.statyPokazane = false
end

function Interfejs:przelaczStaty(rozwin: boolean?)
	if rozwin == nil then
		rozwin = not pamiecStatow.rozwiniete
	end
	pamiecStatow.rozwiniete = rozwin == true
	self:_ulozStaty()
end

-- dane z dziennika (strony z silnika: statystyki, cios_min / cios_max, krytyk, unik w %, losowane); bez nich nic nie widać
function Interfejs:_ustawStaty(strony)
	local st = self.staty
	if not st then
		return
	end
	local g = if type(strony) == "table" then strony.gracz else nil
	local w = if type(strony) == "table" then strony.wrog else nil
	if type(g) ~= "table" or type(w) ~= "table" or type(g.statystyki) ~= "table" or type(w.statystyki) ~= "table" then
		self.statyDane = nil
		self:_ulozStaty()
		return
	end
	local function liczba(v: any): string
		return C.skrot(tonumber(v) or 0)
	end
	local function procent(v: any): string
		return tostring(math.floor((tonumber(v) or 0) + 0.5)) .. "%"
	end
	local function rzad(o): string
		return "DMG " .. liczba(o.cios_min) .. "-" .. liczba(o.cios_max) .. "  CRIT " .. procent(o.krytyk) .. "  DODGE " .. procent(o.unik)
	end
	local pw = self.paski.wrog
	local krotka = string.match(if pw then pw.nazwa.Text else "", "(%S+)%s*$") or "ENEMY"
	local losowane = w.losowane == true
	local kg, kw, p = st.karty.gracz, st.karty.wrog, st.porownanie
	kg.tytul.Text = "YOUR STATS"
	kg.stopkaNapis.Text = rzad(g)
	kw.tytul.Text = krotka .. " STATS"
	kw.kostka.Visible = losowane
	kw.stopkaNapis.Text = rzad(w)
	p.nazwaW.Text = krotka
	p.kostka.Visible = losowane
	p.stopkaGNapis.Text = "YOU  " .. rzad(g)
	p.stopkaNapis.Text = krotka .. "  " .. rzad(w)
	for _, s in STATY do
		local vg = tonumber(g.statystyki[s.klucz]) or 0
		local vw = tonumber(w.statystyki[s.klucz]) or 0
		local kolor = if vw > vg then KOLOR_WYZSZEJ elseif vw < vg then KOLOR_NIZSZEJ else self.K.bialy
		kg.kafle[s.klucz].wartosc.Text = liczba(vg)
		kw.kafle[s.klucz].wartosc.Text = liczba(vw)
		kw.kafle[s.klucz].wartosc.TextColor3 = kolor
		p.gracz[s.klucz].Text = liczba(vg)
		p.wrog[s.klucz].Text = liczba(vw)
		p.wrog[s.klucz].TextColor3 = kolor
	end
	self.statyDane = { gracz = g, wrog = w }
	self:_ulozStaty()
end

-- karta jednej strony w szerokim układzie (piksele kadru)
function Interfejs:_ulozStatKarte(c, x: number, dolKarty: number, wnetrze: number, h: number, u: number, napisH: number, pigH: number)
	local function px(v: number): number
		return math.floor(v * u + 0.5)
	end
	local m, odst = px(ST.marg), px(ST.odstep)
	local kH, oX, oY, tH = px(ST.kafelH), px(ST.odstepX), px(ST.odstepY), px(ST.tytulH)
	local kW = math.floor((wnetrze - oX) / 2)
	c.karta.Position = UDim2.fromOffset(x, dolKarty)
	c.karta.Size = UDim2.fromOffset(wnetrze + 2 * m, h)
	-- tytuł na środku, kostka tuż za napisem
	local tytulH = math.max(0.72 * tH, MIN_NAPIS_STATOW * (self.skalaEmulacji or 1))
	local kost = if c.kostka.Visible then math.floor(tH * 0.86) else 0
	local przerwa = if c.kostka.Visible then px(6) else 0
	local tw = math.min(szerokoscNapisu(c.tytul.Text, tytulH) * 1.06, wnetrze - kost - przerwa)
	local start = m + (wnetrze - tw - kost - przerwa) / 2
	c.tytul.Position = UDim2.fromOffset(start, m + (tH - tytulH) / 2)
	c.tytul.Size = UDim2.fromOffset(tw, tytulH)
	c.kostka.Size = UDim2.fromOffset(kost, kost)
	c.kostka.Position = UDim2.fromOffset(start + tw + przerwa, m + tH / 2)
	for i, s in STATY do
		local kol, wiersz = (i - 1) % 2, (i - 1) // 2
		local k = c.kafle[s.klucz].kafel
		k.Position = UDim2.fromOffset(m + kol * (kW + oX), m + tH + odst + wiersz * (kH + oY))
		k.Size = UDim2.fromOffset(kW, kH)
	end
	if c.stopka then
		c.stopka.Position = UDim2.fromOffset(m, h - m - pigH)
		c.stopka.Size = UDim2.fromOffset(wnetrze, pigH)
		c.stopkaNapis.Size = UDim2.new(1, -2 * px(ST.pad), 0, napisH)
	end
end

function Interfejs:_ulozStaty()
	local st = self.staty
	local kp = self.kadrPx
	if not st or not kp or kp.wys <= 0 then
		return
	end
	local S, H = kp.sz, kp.wys
	local f = self.skalaEmulacji or 1
	local u = math.max(H / WYS_ODNIESIENIA, 0.85 * f)
	local function px(v: number): number
		return math.floor(v * u + 0.5)
	end
	local karty = self.statyPokazane == true -- karty walczących na ekranie (walka; karta wyniku je chowa)
	local widac = self.statyDane ~= nil and karty
	local rozw = widac and pamiecStatow.rozwiniete
	self.gui:SetAttribute("StatyWidoczne", widac)
	self.gui:SetAttribute("StatyRozwiniete", rozw)
	-- geometria kart walczących w pikselach kadru (jak UIAspectRatioConstraint tabliczki: najwyżej 0,5 szerokości)
	local k = self.k or 1
	local tabW = math.min(0.5 * S, WYS_TABLICZKI * k * H * PROPORCJE_TABLICZKI)
	local tabH = tabW / PROPORCJE_TABLICZKI
	local gora = (self.gornyMargines or 0.045) * H
	local x0 = math.floor(0.025 * S + 0.5)
	local prawa = math.floor(0.975 * S + 0.5)
	local portretW = 200 / TAB_W * tabW
	local kolumna = 222 / TAB_W * tabW -- od zewnętrznej krawędzi karty do kolumny nazwy (i ikon efektów)
	local dolKarty = gora + tabH
	-- zakładki ze strzałką pod portretami (ramka portretu kończy się na 200 z 216 jednostek tabliczki). Karol 17.12.2026:
	-- „Strzałeczki rozwinięcia statów powinny być dużo mniejsze i lepiej dopasowane” — mała zakładka przy dolnej
	-- krawędzi portretu (ok. 15% wysokości karty, 40% szerokości portretu; było 25% i 66%); cel dotyku nadal co
	-- najmniej MIN_DOTYK pkt (niewidoczny przycisk Dotyk)
	local strH = math.max(math.floor(0.15 * tabH + 0.5), math.ceil(13 * f))
	local strW = math.max(math.floor(portretW * 0.4 + 0.5), math.ceil(strH * 1.9))
	local strGora = math.floor(gora + tabH * (200 / TAB_H) + px(1) + 0.5)
	for strona, s in st.strzalki do
		local cx = if strona == "gracz" then x0 + portretW / 2 else prawa - portretW / 2
		s.ramka.Position = UDim2.fromOffset(math.floor(cx + 0.5), strGora)
		s.ramka.Size = UDim2.fromOffset(strW, strH)
		s.ramka.Visible = widac
		s.obraz.Rotation = if rozw then 180 else 0
		-- cel dotyku rośnie w górę, na portret (tam i tak przełącza karta życia), nie w dół na przycisk AUTO
		s.dotyk.AnchorPoint = Vector2.new(0.5, 1)
		s.dotyk.Position = UDim2.new(0.5, 0, 1, px(2))
		s.dotyk.Size = UDim2.fromOffset(math.max(strW + px(16), math.ceil(MIN_DOTYK * f)), math.max(strH, math.ceil(MIN_DOTYK * f)))
	end
	-- miejsce na przycisk AUTO: pod zakładką gracza, kwadrat (przycisk ma pod sobą pigułkę z napisem do 1,18 boku)
	local autoBok = math.clamp(math.floor(0.72 * tabH + 0.5), math.ceil(MIN_DOTYK * f), math.ceil(112 * f))
	local autoGora = strGora + strH + px(8)
	st.miejsceAuto.Position = UDim2.fromOffset(math.floor(x0 + portretW / 2 + 0.5), autoGora)
	st.miejsceAuto.Size = UDim2.fromOffset(autoBok, autoBok)
	st.miejsceAuto.Visible = karty
	local autoJest = false
	for _, c in st.miejsceAuto:GetChildren() do
		if c:IsA("GuiObject") and c.Visible then
			autoJest = true
		end
	end
	self.gui:SetAttribute("AutoWMiejscu", autoJest)
	local dolAuto = if autoJest then autoGora + math.ceil(autoBok * 1.2) else 0

	local m, odst, pad = px(ST.marg), px(ST.odstep), px(ST.pad)
	local hR = math.max(WYS_PRZYCISKOW * k * H, MIN_DOTYK * f)
	local dol = 0.955 * H
	local goraRzedu = dol - hR
	local pigH = px(ST.pigH)
	local napisH = math.max(0.58 * pigH, MIN_NAPIS_STATOW * f)
	local gornaKart = dolKarty + px(6)
	-- szeroki układ (makieta 42): karta gracza pod jego kartą życia (od kolumny nazwy), karta wroga pod kartą wroga;
	-- obie po swojej stronie środka ekranu, nad rzędem przycisków i nad wstęgą umiejętności (na dole po lewej)
	local kafleW = 2 * px(ST.kafelW) + px(ST.odstepX)
	local wysKafli = 3 * px(ST.kafelH) + 2 * px(ST.odstepY)
	local h = m + px(ST.tytulH) + odst + wysKafli + odst + pigH + m
	local stopkaGW = math.ceil(szerokoscNapisu(st.karty.gracz.stopkaNapis.Text, napisH) * 1.06) + 2 * pad
	local stopkaWW = math.ceil(szerokoscNapisu(st.karty.wrog.stopkaNapis.Text, napisH) * 1.06) + 2 * pad
	local wnG = math.max(kafleW, stopkaGW)
	local wnW = math.max(kafleW, stopkaWW)
	local xG = x0 + kolumna
	local xW = prawa - kolumna -- prawa krawędź karty wroga
	local srodek = S / 2
	local szeroki = xG + wnG + 2 * m <= srodek - px(6) and xW - wnW - 2 * m >= srodek + px(6)
		and gornaKart + h <= goraRzedu - px(6) and gornaKart + h <= 0.86 * H
		and H / f > WYS_TELEFON -- 2.01.2027: przy mniejszych kartach życia dwie karty mieszczą się też na telefonie, ale zasłaniają obie postacie
	self.gui:SetAttribute("StatyUklad", if szeroki then "szeroki" else "telefon")
	local dolG, dolW = 0, 0 -- dół rozwiniętych kart po stronie gracza i wroga (piksele kadru; 0 = nic)
	if rozw and szeroki then
		-- karty mają kotwicę (0 / 1, 1) — pozycja to dolny róg
		self:_ulozStatKarte(st.karty.gracz, xG, gornaKart + h, wnG, h, u, napisH, pigH)
		self:_ulozStatKarte(st.karty.wrog, xW, gornaKart + h, wnW, h, u, napisH, pigH)
		dolG, dolW = gornaKart + h, gornaKart + h
	elseif rozw then
		-- telefon: jedna karta porównania pod kartą życia gracza — ikony, YOU, wróg, stopki gracza i wroga
		local p = st.porownanie
		local kolN, ikH, wH = px(ST.kolNazwy), px(ST.ikonyH), px(ST.wierszH)
		local napisW = math.max(0.62 * wH, MIN_NAPIS_STATOW * f)
		local sH = math.max(px(ST.stopkaH), math.ceil(MIN_NAPIS_STATOW * f / 0.58))
		local sNapis = math.max(0.58 * sH, MIN_NAPIS_STATOW * f)
		local sW = math.max(math.ceil(szerokoscNapisu(p.stopkaNapis.Text, sNapis) * 1.06),
			math.ceil(szerokoscNapisu(p.stopkaGNapis.Text, sNapis) * 1.06)) + 2 * pad
		local wn = math.max(kolN + 6 * px(ST.kolW), sW)
		local kolW = (wn - kolN) / 6
		local przerwa = px(4)
		local hP = m + ikH + przerwa + wH + przerwa + wH + odst + sH + przerwa + sH + m
		-- mały telefon (667 × 375): karta nie może schodzić na rząd przycisków (×1 ×2, SKIP) — najpierw mniejsze ikony
		-- w nagłówku, potem węższe marginesy (napisy zostają ≥ 14 pkt)
		local wolne = goraRzedu - px(4) - gornaKart
		if hP > wolne then
			local nowaIk = math.max(math.ceil(18 * f), ikH - math.ceil(hP - wolne))
			hP -= ikH - nowaIk
			ikH = nowaIk
		end
		if hP > wolne then
			local nowyM = math.max(px(5), m - math.ceil((hP - wolne) / 2))
			hP -= 2 * (m - nowyM)
			m = nowyM
		end
		local x = xG
		if x + wn + 2 * m > 0.62 * S then
			-- w lewo najwyżej do kolumny portretu (pod portretem stoją strzałka i AUTO)
			x = math.max(math.ceil(x0 + portretW + px(6)), math.floor(0.62 * S - wn - 2 * m))
		end
		p.karta.Position = UDim2.fromOffset(x, gornaKart + hP)
		p.karta.Size = UDim2.fromOffset(wn + 2 * m, hP)
		local y1 = m + ikH / 2
		local y2 = m + ikH + przerwa + wH / 2
		local y3 = y2 + wH + przerwa
		for i, s in STATY do
			local cx = m + kolN + (i - 0.5) * kolW
			p.ikony[i].Position = UDim2.fromOffset(cx, y1)
			p.ikony[i].Size = UDim2.fromOffset(ikH, ikH)
			p.gracz[s.klucz].Position = UDim2.fromOffset(cx, y2)
			p.gracz[s.klucz].Size = UDim2.fromOffset(kolW - przerwa, napisW)
			p.wrog[s.klucz].Position = UDim2.fromOffset(cx, y3)
			p.wrog[s.klucz].Size = UDim2.fromOffset(kolW - przerwa, napisW)
		end
		local kost = if p.kostka.Visible then math.floor(wH * 0.8) else 0
		p.nazwaG.Position = UDim2.fromOffset(m, y2)
		p.nazwaG.Size = UDim2.fromOffset(kolN - przerwa, napisW)
		local nazwaWW = math.min(szerokoscNapisu(p.nazwaW.Text, napisW) * 1.06, kolN - przerwa - kost - (if kost > 0 then przerwa else 0))
		p.nazwaW.Position = UDim2.fromOffset(m, y3)
		p.nazwaW.Size = UDim2.fromOffset(nazwaWW, napisW)
		p.kostka.Size = UDim2.fromOffset(kost, kost)
		p.kostka.Position = UDim2.fromOffset(m + nazwaWW + przerwa, y3)
		p.stopkaG.Position = UDim2.fromOffset(m, hP - m - 2 * sH - przerwa)
		p.stopkaG.Size = UDim2.fromOffset(wn, sH)
		p.stopkaGNapis.Size = UDim2.new(1, -2 * pad, 0, sNapis)
		p.stopka.Position = UDim2.fromOffset(m, hP - m - sH)
		p.stopka.Size = UDim2.fromOffset(wn, sH)
		p.stopkaNapis.Size = UDim2.new(1, -2 * pad, 0, sNapis)
		dolG = gornaKart + hP
		if x + wn + 2 * m > xW - tabW + kolumna then
			dolW = dolG -- karta sięga pod kartę wroga (mały telefon)
		end
	end
	st.karty.gracz.karta.Visible = rozw and szeroki
	st.karty.wrog.karta.Visible = rozw and szeroki
	st.porownanie.karta.Visible = rozw and not szeroki
	-- ikony efektów pod kartami: pod rozwiniętymi statystykami (zwinięte — na swoim miejscu, 232 z 216 jednostek)
	for strona, pk in self.paski do
		local d = if strona == "gracz" then dolG else dolW
		local y = 232 / TAB_H
		if d > 0 and tabH > 0 then
			y = math.max(y, (d + px(6) - gora) / tabH)
		end
		pk.efekty.Position = UDim2.fromScale(pk.efekty.Position.X.Scale, y)
	end
	-- zapowiedzi pasywek: pod ikonami efektów, a gdy pod portretem stoi AUTO albo statystyki są rozwinięte — niżej
	for strona, z in self.pasywki or {} do
		local yPx = ((self.gornyMargines or 0.045) + 0.31 * k) * H
		if strona == "gracz" then
			yPx = math.max(yPx, dolAuto + px(4), if dolG > 0 then dolG + tabH * 0.42 else 0)
		elseif dolW > 0 then
			yPx = math.max(yPx, dolW + tabH * 0.42)
		end
		z.ramka.Position = UDim2.fromScale(if strona == "gracz" then 0.025 else 0.975, yPx / H)
	end
	-- wstęga umiejętności: przy rozwiniętych statystykach na dole po lewej (jak na telefonie), żeby nie zasłaniała kart
	if self.umiejetnosc then
		local naDole = self.wstegaNaDole or rozw
		self:_ustawWstege(naDole)
		if naDole then
			self.wstegaX, self.wstegaY = self.umiejetnosc.Position.X.Scale, self.umiejetnosc.Position.Y.Scale
		else
			self.wstegaX, self.wstegaY = nil, nil
		end
		self.wstegaDolnaTeraz = naDole
	end
end

function Interfejs:ustawZycie(strona: string, hp: number, natychmiast: boolean?)
	local p = self.paski[strona]
	if not p then
		return
	end
	if p.hp == hp and not natychmiast then
		return
	end
	p.hp = hp
	p.cel = math.clamp(hp / p.maks, 0, 1)
	p.liczba.Text = C.ulamek(hp, p.maks)
	if natychmiast then
		p.pokazane, p.duchPokazany, p.duchCzeka, p.wstrzas = p.cel, p.cel, 0, 0
		p.wypelnienie.Size = UDim2.fromScale(math.max(p.cel, 0.001), 1)
		p.wypelnienie.Visible = p.cel > 0.004
	else
		p.duchCzeka = 0.28
		p.wstrzas = 1
	end
end

-- złoty blask paska życia (wskrzeszenie): pasek rośnie z 0 do życia po powrocie i świeci ok. 1 s
function Interfejs:blaskZycia(strona: string)
	local p = self.paski[strona]
	if p then
		p.blaskZyciaCzas = 1
		p.wstrzas = 0.6
	end
end

-- legenda (wskrzeszenie w slocie): widoczna = jest; zuzyta = szara (już użyta w tej walce)
function Interfejs:ustawLegende(strona: string, widoczna: boolean, zuzyta: boolean?)
	local p = self.paski[strona]
	if not p then
		return
	end
	p.legenda.Visible = widoczna
	for _, d in p.legenda:GetDescendants() do
		if d:IsA("ImageLabel") then
			d.ImageColor3 = if zuzyta then Color3.fromRGB(110, 110, 122) else Color3.new(1, 1, 1)
			d.ImageTransparency = if zuzyta then 0.3 else 0
		elseif d:IsA("Frame") and d.Name ~= "Ikona" then
			d.BackgroundTransparency = if zuzyta then 0.7 else 0
		end
	end
	p.legenda:SetAttribute("Zuzyta", zuzyta == true)
end

--[[ Pasek many: wartosc z dziennika; opcje = { gotowa, prog, uzycie, natychmiast, spowolniona }.
	gotowa → świeci i pulsuje kryształ; uzycie → biały błysk (pasek „dobija” i zapala się) i spadek o koszt;
	prog < maks → żółta kreska w miejscu kosztu następnej umiejętności; spowolniona → lodowy, szarawy kolor
	(spowolnienie obcina zysk many — widać to w liczbach z dziennika). Wartość do testów: Interfejs:mana(strona). ]]
local KOLOR_MANY = ColorSequence.new(Color3.fromHex("#8FD0FF"), Color3.fromHex("#2F6FE0"))
local KOLOR_MANY_GOTOWEJ = ColorSequence.new(Color3.fromHex("#E6F4FF"), Color3.fromHex("#4FA8FF"))
local KOLOR_MANY_SPOWOLNIONEJ = ColorSequence.new(Color3.fromHex("#D3E6EE"), Color3.fromHex("#7C9AAE"))
function Interfejs:ustawMane(strona: string, wartosc: number, opcje: any?)
	local p = self.paski[strona]
	if not p then
		return
	end
	local o = opcje or {}
	local m = p.mana
	m.wartosc = math.max(0, wartosc)
	m.cel = math.clamp(m.wartosc / m.maks, 0, 1)
	if o.prog ~= nil then
		m.progWartosc = o.prog
	end
	if o.gotowa ~= nil then
		m.gotowa = o.gotowa == true
	end
	if o.spowolniona ~= nil then
		m.spowolniona = o.spowolniona == true
	end
	if o.uzycie then
		m.blyskCzas = 0.45
	end
	if o.natychmiast then
		m.pokazane = m.cel
	end
	local progUlamek = math.clamp((m.progWartosc or m.maks) / m.maks, 0, 1)
	m.prog.Visible = progUlamek < 0.995
	m.prog.Position = UDim2.fromScale(if strona == "gracz" then progUlamek else 1 - progUlamek, 0.5)
	m.gradient.Color = if m.spowolniona then KOLOR_MANY_SPOWOLNIONEJ elseif m.gotowa then KOLOR_MANY_GOTOWEJ else KOLOR_MANY
	m.krysztal.Visible = m.gotowa
	m.ramka:SetAttribute("Wartosc", m.wartosc)
	m.ramka:SetAttribute("Gotowa", m.gotowa)
	self:_rysujMane(m)
end

function Interfejs:_rysujMane(m)
	m.wyp.Size = UDim2.fromScale(math.max(m.pokazane, 0.001), 1)
	m.wyp.Visible = m.pokazane > 0.004
end

function Interfejs:mana(strona: string): number?
	local p = self.paski[strona]
	return p and p.mana.wartosc
end

-- lista: { { id, ikona, kolor, tury, znaczek? } } — znaczek = tekst nad kafelkiem („×3”, „−42%”); przebudowa tylko
-- przy zmianie. 10.12 (makieta 37): kolorowy zaokrąglony kafelek z obrysem tuszu i połyskiem, ikona zaklęcia Candy,
-- licznik tur w granatowym kółku w prawym dolnym rogu, znaczek w białej pigułce nad kafelkiem
local KOLOR_ZNACZKA = Color3.fromRGB(30, 44, 90)
function Interfejs:ustawEfekty(strona: string, lista)
	local p = self.paski[strona]
	if not p then
		return
	end
	local podpis = {}
	for _, e in lista do
		table.insert(podpis, e.id .. ":" .. tostring(e.tury) .. ":" .. tostring(e.znaczek or ""))
	end
	local s = table.concat(podpis, ",")
	if s == p.podpisEfektow then
		return
	end
	p.podpisEfektow = s
	-- 24.12.2026: kafelki zostają, zmienia się tylko licznik i znaczek (dawniej każda zmiana tury budowała cały rząd od nowa);
	-- nowy stan wyskakuje na pasku, więc widać, który doszedł
	local kafelki = p.kafelkiEfektow or {}
	p.kafelkiEfektow = kafelki
	local sa = {}
	for _, e in lista do
		sa[e.id] = true
	end
	for id, k in kafelki do
		if not sa[id] then
			self:_usunRamke(k.ramka)
			kafelki[id] = nil
		end
	end
	for i, e in lista do
		local stary = kafelki[e.id]
		if stary and stary.zeZnaczkiem == (e.znaczek ~= nil and e.znaczek ~= "") then
			stary.ramka.LayoutOrder = i
			stary.tury.Text = tostring(e.tury)
			if stary.znaczek then
				stary.znaczek.Text = e.znaczek
			end
			stary.ramka:SetAttribute("Tury", e.tury)
			stary.ramka:SetAttribute("Znaczek", e.znaczek or "")
			continue
		end
		if stary then
			self:_usunRamke(stary.ramka)
		end
		local kafelek = { zeZnaczkiem = e.znaczek ~= nil and e.znaczek ~= "" }
		kafelki[e.id] = kafelek
		local barwa = C.BARWY_EFEKTOW[e.id] or Color3.fromHex(e.kolor)
		local f = self:_nowy("Frame", {
			Name = "Efekt_" .. e.id, Size = UDim2.fromScale(1, 1), SizeConstraint = Enum.SizeConstraint.RelativeYY,
			BackgroundColor3 = barwa, BorderSizePixel = 0, LayoutOrder = i, ZIndex = 12,
		}, p.efekty)
		self:_rog(f, 0.28)
		self:_obrys(f, 3)
		kafelek.ramka = f
		if not stary then
			local wyskok = self:_nowy("UIScale", { Scale = 0.3 }, f)
			TweenService:Create(wyskok, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		end
		self:_nowy("UIGradient", {
			Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(190, 190, 202)),
		}, f)
		local polysk = self:_nowy("Frame", {
			Name = "Polysk", BackgroundColor3 = self.K.bialy, BackgroundTransparency = 0.62, BorderSizePixel = 0,
			Position = UDim2.fromScale(0.14, 0.07), Size = UDim2.fromScale(0.72, 0.18), ZIndex = 13,
		}, f)
		self:_rog(polysk, 0.5)
		local kluczObrazu = C.IKONY_EFEKTOW[e.ikona]
		local obraz = kluczObrazu and C.ikona(f, kluczObrazu, {
			Name = "Obraz", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.76, 0.76),
			ZIndex = 14,
		})
		if not obraz then
			self:_ikona(f, e.ikona, 0.14)
		end
		local licznik = self:_nowy("Frame", {
			-- licznik tur: na telefonie (390 punktów wysokości) cyfra ma ok. 14 punktów (testy/telefon.py)
			Name = "Licznik", AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1.16, 1.16), Size = UDim2.fromScale(0.62, 0.62),
			BackgroundColor3 = C.NAVY, BorderSizePixel = 0, ZIndex = 15,
		}, f)
		self:_rog(licznik, 0.5)
		self:_obrys(licznik, 2)
		kafelek.tury = self:_tekst(licznik, {
			Name = "Tury", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.88, 0.88),
			Font = NAGLOWKI, Text = tostring(e.tury), TextColor3 = self.K.bialy, ZIndex = 16,
		}, 0)
		f:SetAttribute("Tury", e.tury)
		f:SetAttribute("Znaczek", e.znaczek or "")
		if e.znaczek and e.znaczek ~= "" then
			-- stosy trucizny („×3”) albo procent tarczy („−42%”): biała pigułka nad kafelkiem (ok. 14 pkt na telefonie)
			local z = self:_pigulka(f, "Biala", {
				Name = "Znaczek", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.3), Size = UDim2.fromScale(1.3, 0.52),
				ZIndex = 15,
			})
			kafelek.znaczek = self:_tekst(z, {
				Name = "Tekst", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.9, 0.86),
				Font = NAGLOWKI, Text = e.znaczek, TextColor3 = KOLOR_ZNACZKA, ZIndex = 16,
			}, 0)
		end
	end
end

function Interfejs:ustawTure(n: number)
	self.tura.Text = if n > 0 then ("TURN " .. tostring(n)) else ""
	self.turaTlo.Visible = n > 0 and self.tura.Visible
end

-- wstęga umiejętności: gracz fioletowa, przeciwnik czerwona; w kafelku ikona umiejętności (C.IKONY_UMIEJETNOSCI)
function Interfejs:pokazUmiejetnosc(tekst: string, strona: string)
	local gracz = strona == "gracz"
	self.umNapis.Text = wielkie(Interfejs.poAngielsku(tekst))
	self:_barwaWstegi(self.umWstega, self.umKonce, if gracz then "Fioletowa" else "Czerwona")
	self.umKafel.BackgroundColor3 = if gracz then Color3.fromRGB(70, 36, 120) else Color3.fromRGB(110, 22, 34)
	for _, nazwa in { "Ikona", "Obraz" } do
		local stara = self.umKafel:FindFirstChild(nazwa)
		if stara then
			stara:Destroy()
		end
	end
	if not C.ikona(self.umKafel, C.IKONY_UMIEJETNOSCI[tekst] or "miecz", {
		Name = "Obraz", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.84, 0.84),
		ZIndex = self.umKafel.ZIndex + 1,
	}) then
		self:_ikona(self.umKafel, "bron", 0.14)
	end
	self.umiejetnosc.Rotation = if gracz then -2 else 2
	self.umiejetnosc.Visible = true
	self.umSkala.Scale = 0.4
	TweenService:Create(self.umSkala, TweenInfo.new(0.2, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

function Interfejs:ukryjUmiejetnosc()
	self.umiejetnosc.Visible = false
end

--[[ Komiksowe napisy przy postaciach (styl: zadane, otrzymane, magiczne, leczenie, tyk, pow, blok, unik, krytyk, wskrzeszenie,
	efekt — kolor z argumentu).

	Kolejka i stos (poprawka D3 z 15.11, po przeglądzie przebudowane): przy jednej postaci (klucz = strona) widać
	NAJWYŻEJ 3 napisy naraz; kolejne czekają w kolejce i wchodzą co najmniej co ODSTEP_NAPISOW sekund (liczby obrażeń
	mają pierwszeństwo — gdy czekają dłużej niż 0,3 s, najstarszy inny napis gaśnie wcześniej). Napisy jednej postaci
	stoją w stosie w kolejności wejścia (nowy na końcu, nikt się nie przesuwa); miejsce w stosie liczy się z
	NARYSOWANEGO rozmiaru (obrót, obrys, powiększenie przy wejściu) i zwalnia się
	dopiero, gdy napis całkiem zgaśnie — wtedy dalsze napisy dojeżdżają płynnie, ale nigdy nie wchodzą na poprzedni.
	Miejsce całego stosu wybiera ocena kandydatów (`_miejsceStosu`): nad postacią, obok niej, pod nią, a przy dużym
	celu także na sylwetce przy zewnętrznym brzegu — nigdy na własnej małej postaci, na głowie dużej, na tabliczkach,
	przyciskach i wstędze; drugi stos omija pierwszy. Wiek napisu liczy się w czasie podanym przez odtwarzacz (w testach
	poklatkowych — w czasie sceny przeliczonym na ×1, więc arkusze i filmy pokazują to samo co gra). ]]
local MAKS_NAPISOW = 3
local ODSTEP_NAPISOW = 0.12
local NADMIAR_WEJSCIA = 1.08 -- największe powiększenie napisu w animacji wejścia (miejsce w stosie liczone z nim)
local LICZBY = { zadane = true, otrzymane = true, magiczne = true, leczenie = true, tyk = true, krytyk = true }
--[[ Jeden wygląd komunikatów (24.12.2026, polecenie Pawła: „powiadomienia o obrażeniach, nakładanych efektach, dymkach np. POW,
	CRITICAL”). Rodzaj poznaje się po kształcie i barwie, jeszcze przed przeczytaniem:
	  • obłok (dymek = true)  zdarzenie: słowo broni (BONK!, SLASH!), CRITICAL! razem z liczbą, MISS!/DODGE!, BLOCK!, REVIVE!
	  • sama liczba           biała = zadane, różowa = otrzymane, fioletowa = magiczne, zielona z plusem = leczenie, barwa stanu = tyknięcie;
	                          im mocniejszy cios, tym większa (moc: mnożnik przy najsłabszym i najmocniejszym)
	  • tabliczka             nałożony stan: ikona, nazwa i liczba tur w granatowym kółku; potem ta sama ikona jest na pasku
	rozmiar = wysokość (ułamek kadru). Najmniejszy: litery mają ≥ 14 punktów na Galaxy A06 (kadr 338 punktów) także wtedy, gdy stos
	maleje do 0,7 (testy/podglad_ciosow.py --cala). Dymek i liczba wyskakują od dołu, wiszą i opadają, malejąc — zawsze w swoim
	miejscu stosu, więc nie wchodzą na sąsiada. ]]
local PROPORCJE_DYMKA = 1.42
local STYLE = {
	zadane = { kolor = "#FFFFFF", rozmiar = 0.112, zycie = 0.95, moc = { 0.85, 1.45 } },
	otrzymane = { kolor = "#FF7F92", rozmiar = 0.108, zycie = 0.95, moc = { 0.85, 1.4 } },
	magiczne = { kolor = "#CF9BFF", rozmiar = 0.112, zycie = 0.95, moc = { 0.85, 1.45 } },
	leczenie = { kolor = "#6BEE7F", rozmiar = 0.112, zycie = 1.1, moc = { 0.9, 1.3 } },
	pow = { kolor = "#E8452C", rozmiar = 0.165, zycie = 0.8, dymek = true, moc = { 0.95, 1.15 } },
	blok = { kolor = "#7486AD", rozmiar = 0.175, zycie = 0.95, dymek = true },
	unik = { kolor = "#2F9BE8", rozmiar = 0.175, zycie = 0.95, dymek = true },
	krytyk = { kolor = "#F0801D", rozmiar = 0.29, zycie = 1.35, dymek = true, proporcje = 1.5 },
	wskrzeszenie = { kolor = "#3FAE4F", rozmiar = 0.2, zycie = 1.5, dymek = true }, -- v3: „REVIVE!”
	efekt = { kolor = "#FFFFFF", rozmiar = 0.09, zycie = 1.0 },
	tyk = { kolor = "#FFFFFF", rozmiar = 0.092, zycie = 0.8 },
}
local TABLICZKA = { rozmiar = 0.108, zycie = 1.25, ikona = 1.02, tury = 0.76 } -- ikona i kółko w wysokościach tabliczki
local GASNIE = { dymek = 0.15, liczba = 0.24 } -- s: jak długo napis znika
Interfejs.LICZBY = LICZBY

-- rozmiar napisu w stosie (ułamki wysokości kadru): prostokąt po obrocie, obrys, cień i powiększenie w animacji wejścia
local function rozmiarNapisu(szer: number, wys: number, obrot: number): (number, number)
	local a = math.rad(math.abs(obrot))
	local w = szer * math.cos(a) + wys * math.sin(a)
	local h = szer * math.sin(a) + wys * math.cos(a)
	return (w + 0.014) * NADMIAR_WEJSCIA, (h + 0.014) * NADMIAR_WEJSCIA
end

-- szerokość tekstu w czcionce napisów jako ułamek jego wysokości (z pamięcią: te same napisy wracają co walkę)
local TextService = game:GetService("TextService")
local szerokosci = {}
local function szerokoscTekstu(tekst: string): number
	local w = szerokosci[tekst]
	if w then
		return w
	end
	local ok, v = pcall(function()
		return TextService:GetTextSize(tekst, 100, NAPISY, Vector2.new(10000, 10000))
	end)
	w = if ok and v then v.X / 100 else 0.6 * (utf8.len(tekst) or #tekst)
	szerokosci[tekst] = w
	return w
end

-- szerokość tabliczki stanów w jej wysokościach: jeden stan = ikona, nazwa, tury; kilka (tempo ×2 i więcej) = same ikony z turami
local function szerokoscTabliczki(stany): number
	if #stany == 1 then
		return 0.08 + TABLICZKA.ikona + 0.1 + szerokoscTekstu(stany[1].nazwa) * 0.62 + (if stany[1].tury then 0.18 + TABLICZKA.tury else 0.2) + 0.12
	end
	return 0.2 + #stany * (TABLICZKA.ikona + 0.5)
end

--[[ Napis do kolejki; klucz = postać, przy której stoi ("gracz" / "wrog"); przesuniecie zostaje dla zgodności (stos układa się sam).
	dane (24.12.2026, nieobowiązkowe): moc = 0…1 siła ciosu (wielkość liczby); liczba, kolorLiczby = druga linia w dymku krytyka;
	efekt, ikona, tury = tabliczka nałożonego stanu zamiast samego tekstu. ]]
function Interfejs:napis(punkt: Vector3, tekst: string, styl: string, _przesuniecie: Vector2?, obrot: number?, kolor: Color3?, klucz: string?, dane: any?)
	local def = STYLE[styl] or STYLE.zadane
	local d = dane or {}
	-- Luckiest Guy nie ma znaku minusa U+2212 — zwykły łącznik (jak w makiecie „-18”)
	tekst = napisPoAngielsku((string.gsub(tekst, "−", "-")))
	local wys = def.rozmiar * (if def.moc then def.moc[1] + (def.moc[2] - def.moc[1]) * math.clamp(d.moc or 0.4, 0, 1) else 1)
	local szer, o, stany
	local zycie = def.zycie
	if d.efekt then
		local stan = { efekt = d.efekt, ikona = d.ikona, tury = d.tury, nazwa = tekst, kolor = kolor }
		if self:_dolaczStan(klucz or "?", stan) then
			return
		end
		stany = { stan }
		wys, o, zycie = TABLICZKA.rozmiar * (self.mniejStany or 1), 0, TABLICZKA.zycie
		szer = wys * szerokoscTabliczki(stany)
	elseif def.dymek then
		szer = wys * (def.proporcje or PROPORCJE_DYMKA)
		o = math.clamp(obrot or 0, -8, 8)
	else
		-- szerokość z prawdziwej szerokości tekstu w tej czcionce (wcześniej 0,6 na znak — stos rezerwował za
		-- szerokie miejsce i długie napisy efektów nie mieściły się obok celu)
		szer = wys * math.max(1.2, szerokoscTekstu(tekst) * 1.12)
		-- długi napis obraca się mniej: obrócony prostokąt „ARMOR BREAK!” byłby wysoki jak dwa napisy
		local maksObrot = math.min(8, math.deg(math.asin(math.clamp(0.3 * wys / szer, 0, 1))))
		o = math.clamp(obrot or 0, -maksObrot, maksObrot)
	end
	self.licznikNapisow = (self.licznikNapisow or 0) + 1
	local lw, lh = rozmiarNapisu(szer, wys, o)
	local z = zycie * (self.skalaZycia or 1)
	table.insert(self.kolejkaNapisow, {
		punkt = punkt, tekst = tekst, styl = styl, def = def, obrot = o, kolor = kolor, klucz = klucz or "?", dane = d, stany = stany,
		prio = if LICZBY[styl] then 3 elseif def.dymek then 2 else 1,
		nr = self.licznikNapisow, czeka = 0, zycie = z, gasnie = z - (if def.dymek or stany then GASNIE.dymek else GASNIE.liczba) * (self.skalaZycia or 1),
		wys = wys, szer = szer, lw = lw, lh = lh,
	})
	self:_wpuscNapisy()
end

-- tempo ×2 i więcej: stan nałożony, gdy przy tej postaci czeka jeszcze inna tabliczka, dołącza do niej (jedna tabliczka z kilkoma
-- ikonami zamiast kolejki, która goni walkę)
function Interfejs:_dolaczStan(klucz: string, stan): boolean
	if (self.skalaZycia or 1) >= 1 then
		return false
	end
	for _, q in self.kolejkaNapisow do
		if q.klucz == klucz and q.stany and #q.stany < 3 then
			for _, s in q.stany do
				if s.efekt == stan.efekt then
					s.tury, s.nazwa = stan.tury, stan.nazwa
					return true
				end
			end
			table.insert(q.stany, stan)
			q.tekst = q.tekst .. " " .. stan.nazwa
			q.szer = q.wys * szerokoscTabliczki(q.stany)
			q.lw, q.lh = rozmiarNapisu(q.szer, q.wys, 0)
			return true
		end
	end
	return false
end

-- z kolejki na ekran: najwyżej MAKS_NAPISOW przy postaci, kolejne co ODSTEP_NAPISOW; liczby najpierw
function Interfejs:_wpuscNapisy()
	local kolejka = self.kolejkaNapisow
	if #kolejka == 0 then
		return
	end
	local ile = {}
	for _, n in self.napisy do
		ile[n.klucz] = (ile[n.klucz] or 0) + 1
	end
	local i = 1
	while i <= #kolejka do
		local n = kolejka[i]
		local k = n.klucz
		local ostatnio = self.ostatnieWejscie[k]
		local wolno = (ile[k] or 0) < MAKS_NAPISOW and (ostatnio == nil or self.zegarNapisow - ostatnio >= ODSTEP_NAPISOW - 1e-6)
		if wolno then
			-- najważniejszy czekający przy tej postaci (liczba przed resztą, potem kolejność)
			local najlepszy = i
			for j = i + 1, #kolejka do
				local m = kolejka[j]
				if m.klucz == k and m.prio > kolejka[najlepszy].prio then
					najlepszy = j
				end
			end
			local wybrany = table.remove(kolejka, najlepszy)
			self:_pokazNapis(wybrany)
			ile[k] = (ile[k] or 0) + 1
			self.ostatnieWejscie[k] = self.zegarNapisow
		else
			i += 1
		end
	end
end

--[[ Obłok komiksowy (24.12.2026, zamiast dawnej gwiazdy z kwadratów — Paweł: „bez kolczastych rozbłysków”): kule z zaokrąglonych
	ramek, pod spodem te same większe w barwie tuszu (obrys), u góry połysk, na dole ogonek do postaci. Obłoki i liczby wracają do
	puli, więc długa walka nie tworzy nowych ramek przy każdym ciosie. ]]
local KULE_OBLOKU = { { 0.2, 0.52, 0.55 }, { 0.8, 0.5, 0.57 }, { 0.36, 0.31, 0.5 }, { 0.6, 0.3, 0.52 }, { 0.34, 0.69, 0.5 }, { 0.54, 0.71, 0.5 }, { 0.71, 0.67, 0.5 } }
function Interfejs:_oblok(o)
	local dymek = self:_nowy("Frame", { Name = "Dymek", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 20 }, o.pole)
	o.barwne, o.ogonki = {}, {}
	local function ksztalt(nazwa: string, poz: UDim2, roz: UDim2, kula: boolean, kolor: Color3, rog: number, obrot: number?): Frame
		local f = self:_nowy("Frame", {
			Name = nazwa, AnchorPoint = Vector2.new(0.5, 0.5), Position = poz, Size = roz, Rotation = obrot or 0,
			SizeConstraint = if kula then Enum.SizeConstraint.RelativeYY else Enum.SizeConstraint.RelativeXY,
			BackgroundColor3 = kolor, BorderSizePixel = 0, ZIndex = 20,
		}, dymek)
		self:_rog(f, rog)
		return f
	end
	local OGON = UDim2.fromScale(0.26, 0.86)
	for _, tusz in { true, false } do
		local dod = if tusz then 0.08 else 0
		local nazwa = if tusz then "Tusz" else "Barwa"
		local kolor = if tusz then self.K.tusz else self.K.bialy
		local czesci = { ksztalt("Ogonek" .. nazwa, OGON, UDim2.fromScale(0.16 + dod, 0.16 + dod), true, kolor, 0.2, 45) }
		table.insert(o.ogonki, czesci[1])
		table.insert(czesci, ksztalt(nazwa, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.76 + dod * 0.7, 0.6 + dod), false, kolor, 0.5))
		for _, k in KULE_OBLOKU do
			table.insert(czesci, ksztalt(nazwa, UDim2.fromScale(k[1], k[2]), UDim2.fromScale(k[3] + dod, k[3] + dod), true, kolor, 0.5))
		end
		if not tusz then
			o.barwne = czesci
		end
	end
	local polysk = ksztalt("Polysk", UDim2.fromScale(0.42, 0.15), UDim2.fromScale(0.3, 0.07), false, self.K.bialy, 0.5)
	polysk.BackgroundTransparency = 0.45
	return dymek
end

function Interfejs:_wezNapis(rodzaj: string)
	local pula = self.pulaNapisow[rodzaj]
	if not pula then
		pula = {}
		self.pulaNapisow[rodzaj] = pula
	end
	local o = table.remove(pula)
	if o then
		return o
	end
	local K = self.K
	o = { rodzaj = rodzaj }
	o.pole = self:_nowy("Frame", {
		Name = "Napis", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(100, 100), ZIndex = 20, Visible = false,
	}, self.warstwaNapisow)
	o.skala = self:_nowy("UIScale", { Scale = 0.2 }, o.pole)
	if rodzaj == "tabliczka" then
		return o -- wnętrze składa _tabliczkaStanow (inne przy każdym stanie)
	end
	if rodzaj == "dymek" then
		o.dymek = self:_oblok(o)
	else
		o.cien = self:_tekst(o.pole, {
			Name = "Cien", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 3, 0.5, 4), Size = UDim2.fromScale(1, 1),
			Font = NAPISY, Text = "", TextColor3 = K.tusz, ZIndex = 21,
		})
		o.obrysCienia = self:_obrys(o.cien, 5)
	end
	o.napis = self:_tekst(o.pole, {
		Name = "Tekst", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1),
		Font = NAPISY, Text = "", TextColor3 = K.bialy, ZIndex = 22,
	})
	o.obrysNapisu = self:_obrys(o.napis, if rodzaj == "dymek" then 4 else 4.5)
	if rodzaj == "dymek" then
		o.liczba = self:_tekst(o.pole, {
			Name = "Liczba", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.65), Size = UDim2.fromScale(0.8, 0.42),
			Font = NAPISY, Text = "", TextColor3 = K.zolty, ZIndex = 22, Visible = false,
		}, 4.5)
	end
	return o
end

-- obiekt z ekranu: dymek i liczba do puli, tabliczka stanu do kosza; obrysy usuniętych ramek znikają też ze spisu
function Interfejs:_usunRamke(ramka: Instance)
	for _, d in ramka:GetDescendants() do
		if d:IsA("UIStroke") then
			self.obrysy[d] = nil
		end
	end
	ramka:Destroy()
end
function Interfejs:_oddajNapis(n)
	n.o.pole.Visible = false
	if n.o.rodzaj == "tabliczka" then
		self:_usunRamke(n.o.pole)
	else
		table.insert(self.pulaNapisow[n.o.rodzaj], n.o)
	end
end

-- tabliczka nałożonego stanu: kolorowa pigułka z ikoną, nazwą i liczbą tur (barwa i ikona jak kafelek na pasku)
function Interfejs:_tabliczkaStanow(o, stany, wysNaSzer: number)
	local K = self.K
	local tlo = self:_nowy("Frame", {
		Name = "Tabliczka", BackgroundColor3 = C.BARWY_EFEKTOW[stany[1].efekt] or stany[1].kolor or K.niebieski, BorderSizePixel = 0,
		Size = UDim2.fromScale(1, 1), ZIndex = 20,
	}, o.pole)
	self:_rog(tlo, 0.5)
	self:_obrys(tlo, 3.5)
	self:_nowy("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(196, 196, 208)) }, tlo)
	local function ikona(stan, x: number)
		local klucz = C.IKONY_EFEKTOW[stan.ikona]
		local w = { Name = "Obraz", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x * wysNaSzer, 0.5),
			Size = UDim2.fromScale(TABLICZKA.ikona, TABLICZKA.ikona), SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = 22 }
		if not (klucz and C.ikona(o.pole, klucz, w)) then
			w.Name, w.BackgroundTransparency = "Ikona", 1
			self:_ikona(self:_nowy("Frame", w, o.pole), stan.ikona, 0.14)
		end
	end
	local function kolko(tury: number, x: number, y: number, bok: number)
		local k = self:_nowy("Frame", {
			Name = "Licznik", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x * wysNaSzer, y), Size = UDim2.fromScale(bok, bok),
			SizeConstraint = Enum.SizeConstraint.RelativeYY, BackgroundColor3 = C.NAVY, BorderSizePixel = 0, ZIndex = 23,
		}, o.pole)
		self:_rog(k, 0.5)
		self:_tekst(k, {
			Name = "Tury", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.96, 0.84),
			Font = NAPISY, Text = tostring(tury), TextColor3 = K.bialy, ZIndex = 24,
		}, 0)
	end
	local polIkony = TABLICZKA.ikona / 2
	if #stany == 1 then
		local s = stany[1]
		local szerTekstu = szerokoscTekstu(s.nazwa) * 0.62
		ikona(s, 0.08 + polIkony)
		o.napis = self:_tekst(o.pole, {
			Name = "Tekst", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale((0.18 + TABLICZKA.ikona) * wysNaSzer, 0.52),
			Size = UDim2.fromScale(szerTekstu * 1.02 * wysNaSzer, 0.62), Font = NAPISY, Text = s.nazwa, TextColor3 = K.bialy, ZIndex = 22,
		}, 3.5)
		if s.tury then
			kolko(s.tury, 0.36 + TABLICZKA.ikona + szerTekstu + TABLICZKA.tury / 2, 0.5, TABLICZKA.tury)
		end
		return
	end
	for i, s in stany do
		local x = 0.14 + (i - 1) * (TABLICZKA.ikona + 0.5)
		ikona(s, x + polIkony)
		if s.tury then
			kolko(s.tury, x + TABLICZKA.ikona + 0.14, 0.58, 0.72)
		end
	end
end

function Interfejs:_pokazNapis(n)
	local def, K, d = n.def, self.K, n.dane
	local o = self:_wezNapis(if n.stany then "tabliczka" elseif def.dymek then "dymek" else "liczba")
	o.pole.Name = "Napis_" .. n.styl
	o.pole.Rotation = n.obrot
	o.skala.Scale = 0.2
	if n.stany then
		self:_tabliczkaStanow(o, n.stany, n.wys / n.szer)
	elseif o.dymek then
		local barwa = n.kolor or Color3.fromHex(def.kolor)
		for _, f in o.barwne do
			f.BackgroundColor3 = barwa
		end
		local dwie = d.liczba ~= nil
		o.napis.Position = UDim2.fromScale(0.5, if dwie then 0.32 else 0.51)
		o.napis.Size = UDim2.fromScale(if dwie then 0.84 else 0.82, if dwie then 0.32 else 0.54)
		o.napis.Text = n.tekst
		o.liczba.Visible = dwie
		if dwie then
			o.liczba.Text = (string.gsub(d.liczba, "−", "-"))
			o.liczba.TextColor3 = d.kolorLiczby or K.zolty
		end
	else
		o.cien.Text, o.napis.Text = n.tekst, n.tekst
		o.napis.TextColor3 = n.kolor or Color3.fromHex(def.kolor)
	end
	n.o, n.pole, n.skala, n.napis, n.dymek, n.wiek = o, o.pole, o.skala, o.napis or o.pole:FindFirstChild("Tury", true), o.dymek, 0
	self:_przezroczystosc(n, 0)
	self.licznikWejsc = (self.licznikWejsc or 0) + 1
	n.wejscie = self.licznikWejsc
	table.insert(self.napisy, n)
	self.statNapisow.pokazane += 1
end

-- przezroczystość samej liczby (tekst, cień i ich obrysy); dymek i tabliczka znikają, malejąc
function Interfejs:_przezroczystosc(n, p: number)
	if n.o.rodzaj ~= "liczba" or n.przezr == p then
		return
	end
	n.przezr = p
	local o = n.o
	o.napis.TextTransparency, o.cien.TextTransparency = p, p
	o.obrysNapisu.Transparency, o.obrysCienia.Transparency = p, p
end

--[[ Ruch napisu w wieku n.wiek: (skala, przesunięcie, zanik). Przesunięcie jest w połowach wolnego miejsca (0 = środek, 1 = dolna
	krawędź miejsca w stosie): liczba wyskakuje od dołu, wisi i opada, malejąc, i nigdy nie wychodzi ze swojego miejsca. ]]
local function ruchNapisu(n): (number, number, number)
	local w = n.wiek
	local sk
	if w < 0.08 then
		sk = 0.25 + (NADMIAR_WEJSCIA - 0.25) * (1 - (1 - w / 0.08) ^ 2)
	elseif w < 0.18 then
		sk = NADMIAR_WEJSCIA - (NADMIAR_WEJSCIA - 1) * gladko((w - 0.08) / 0.1)
	else
		sk = 1
	end
	local u = math.clamp((w - n.gasnie) / math.max(n.zycie - n.gasnie, 0.01), 0, 1)
	if n.o.rodzaj == "liczba" then
		sk *= 1 - 0.4 * u * u
		return sk, 1, u ^ 1.6
	end
	-- dymek i tabliczka: mrugnięcie na większe i szybkie zwinięcie
	sk *= math.max(1 - u * u, 0.02)
	return sk, 0, if u > 0.85 then 1 else 0
end

--[[ Miejsce stosu napisów jednej postaci (przegląd 15.11: stos nad postacią albo obok niej i wyjątek „duży cel”
	przykrywały głowę Strażnika, małego wilka i siebie nawzajem). Kandydaci: nad postacią, obok (dalej / bliżej
	przeciwnika), pod nią, a przy dużym celu także na jego sylwetce przy zewnętrznym brzegu — każdy w kilku miejscach.
	Ocena kandydata (mniej = lepiej):
	  • twarde (bardzo drogie): poza kadrem, na tabliczkach, przyciskach i wstędze, na drugim stosie, na własnej
	    postaci, gdy jest mała (< 40% wysokości kadru), na głowie postaci (prostokąt górnej części), na małym przeciwniku;
	  • miękkie: odległość od postaci, nachodzenie na dużego przeciwnika i na własną sylwetkę dużego celu, zmiana
	    miejsca względem poprzedniej klatki (stos nie skacze), „pod” i „na” trochę gorsze od „nad” i „obok”.
	Wynik: prostokąt stosu, kierunek wzrostu (−1 w górę od postaci, +1 w dół) i klucz miejsca. ]]
local function pole2(a, b): number
	local w = math.min(a.x1, b.x1) - math.max(a.x0, b.x0)
	local h = math.min(a.y1, b.y1) - math.max(a.y0, b.y0)
	if w <= 0 or h <= 0 then
		return 0
	end
	return w * h
end
Interfejs.wspolnePole = pole2

function Interfejs:_zakazane()
	local kadr = self.kadrPx
	local wynik = {}
	local function dodaj(x0, y0, x1, y1)
		table.insert(wynik, { x0 = kadr.x + kadr.sz * x0, y0 = kadr.y + kadr.wys * y0, x1 = kadr.x + kadr.sz * x1, y1 = kadr.y + kadr.wys * y1 })
	end
	local g, k = self.gornyMargines or 0.045, self.k or 1
	if self.paski.gracz and self.paski.gracz.tabliczka.Visible then
		-- v3: tabliczka 0,15 z paskiem many, ikony efektów do ok. 0,30 kadru
		-- 28.11: tabliczka 0,2 kadru (szerokość 3,6 × wysokość) + rząd ikon efektów do 1,44 jej wysokości
		local szerT = 0.025 + WYS_TABLICZKI * k * PROPORCJE_TABLICZKI * kadr.wys / kadr.sz
		-- 10.12: karta Candy, kafelki efektów z licznikami do ok. 1,52 wysokości tabliczki; pigułka TURN szersza
		dodaj(0, 0, szerT + 0.01, g + 0.305 * k) -- tabliczka gracza z maną i ikonami efektów
		dodaj(1 - szerT - 0.01, 0, 1, g + 0.305 * k) -- tabliczka przeciwnika
		-- D-292: licznik tury na samej górze, romb VS pod nim (dół rombu = jego środek + pół boku 0,15 kadru)
		dodaj(0.5 - 0.07 * k, 0, 0.5 + 0.07 * k, (if self.vs then self.vs.Position.Y.Scale else g + 0.025) + 0.075 * k + 0.01)
	end
	if self.umiejetnosc and self.umiejetnosc.Visible then
		if self.wstegaDolnaTeraz then
			local x, y = self.wstegaX or 0.25, self.wstegaY or 0.905 -- D-287: miejsce zależy od statystyk
			dodaj(x - 0.22 * k, y - 0.055 * k, x + 0.22 * k, y + 0.095)
		else
			local y = self.umiejetnosc.Position.Y.Scale
			dodaj(0.5 - 0.24 * k, y - 0.045 * k, 0.5 + 0.24 * k, y + 0.045 * k) -- z końcami wstęgi Candy
		end
	end
	for strona, z in self.pasywki or {} do
		if z.ramka.Visible then
			-- D-292: miejsce zapowiedzi zależy od AUTO i rozwiniętych statystyk (_ulozStaty)
			local y, r = z.ramka.Position.Y.Scale, z.ramka.Size
			if strona == "gracz" then
				dodaj(0, y - 0.01, r.X.Scale + 0.04, y + r.Y.Scale + 0.017)
			else
				dodaj(0.96 - r.X.Scale, y - 0.01, 1, y + r.Y.Scale + 0.017)
			end
		end
	end
	if self.baner and self.baner.Visible then
		local y = self.baner.Position.Y.Scale
		dodaj(0.5 - 0.42 * k, y - 0.12 * k, 0.5 + 0.42 * k, y + 0.12 * k)
	end
	dodaj(0, if self.rzad then 0.95 - self.rzad.Size.Y.Offset / kadr.wys else 0.835, 1, 1) -- przyciski tempa i POMIŃ
	-- statystyki (D-287): pigułka gracza i rozwinięte karty (piksele GUI, jak kadr)
	if self.staty then
		local st = self.staty
		for _, o in { st.strzalki.gracz.ramka, st.strzalki.wrog.ramka, st.miejsceAuto, st.karty.gracz.karta, st.karty.wrog.karta,
			st.porownanie.karta } do
			if o.Visible then
				local a, r = o.AbsolutePosition, o.AbsoluteSize
				table.insert(wynik, { x0 = a.X, y0 = a.Y, x1 = a.X + r.X, y1 = a.Y + r.Y })
			end
		end
	end
	return wynik
end

function Interfejs:_miejsceStosu(klucz: string, W: number, Hs: number, R, O, przeszkody, poprzedni: string?, trzyma: boolean?)
	local kadr = self.kadrPx
	local kw = kadr.wys
	local odstep = math.max(4, kw * 0.014)
	local L, P = kadr.x + 4, kadr.x + kadr.sz - 4
	local T, B = kadr.y + kw * 0.04, kadr.y + kw * 0.83 -- niżej jest zawsze rząd przycisków (_zakazane)
	local Rh = R.y1 - R.y0
	local duzy = Rh >= kw * 0.4
	local cx, cy = (R.x0 + R.x1) / 2, (R.y0 + R.y1) / 2
	local dalej = "lewo"
	if O and (O.x0 + O.x1) / 2 < cx then
		dalej = "prawo"
	end
	local G = R.glowa
	local OG = O and O.glowa
	local oMaly = O and (O.y1 - O.y0) < kw * 0.4
	local najlepszy, najKoszt, najKlucz, najKier = nil, math.huge, nil, -1
	local poprzKoszt, poprzProst, poprzKier = nil, nil, nil
	local function ocen(nazwa: string, x: number, y: number, kier: number, kara: number)
		x = math.clamp(x, L, math.max(L, P - W))
		y = math.clamp(y, T, math.max(T, B - Hs))
		local p = { x0 = x, y0 = y, x1 = x + W, y1 = y + Hs }
		local pp = W * Hs
		local twarde = 0
		for _, z in przeszkody do
			twarde += pole2(p, z) / pp * (z.waga or 1000)
		end
		if not duzy then
			twarde += pole2(p, R) / pp * 100
		elseif G then
			twarde += pole2(p, G) / math.max(1, (G.x1 - G.x0) * (G.y1 - G.y0)) * 100
		end
		local miekkie = 0
		if O then
			if oMaly then
				twarde += pole2(p, O) / pp * 30
			else
				miekkie += pole2(p, O) / pp * 2
				if OG then
					twarde += pole2(p, OG) / math.max(1, (OG.x1 - OG.x0) * (OG.y1 - OG.y0)) * 30
				end
			end
		end
		if duzy then
			miekkie += pole2(p, R) / pp * 1.2
		end
		-- odległość stosu od postaci (0 = przylega)
		local dx = math.max(R.x0 - p.x1, 0, p.x0 - R.x1)
		local dy = math.max(R.y0 - p.y1, 0, p.y0 - R.y1)
		miekkie += math.sqrt(dx * dx + dy * dy) / kw * 2.5
		miekkie += kara
		if trzyma and poprzedni and string.sub(nazwa, 1, 3) ~= string.sub(poprzedni, 1, 3) then
			miekkie += 0.6 -- stojący stos zostaje po swojej stronie postaci (24.12.2026)
		end
		local koszt = twarde + miekkie
		if nazwa == poprzedni then
			poprzKoszt, poprzProst, poprzKier = koszt, p, kier
		end
		if koszt < najKoszt then
			najlepszy, najKoszt, najKlucz, najKier = p, koszt, nazwa, kier
		end
	end
	local xs = { cx - W / 2, R.x0, R.x1 - W, cx - W, cx }
	for i, x in xs do
		ocen("nad" .. i, x, R.y0 - odstep - Hs, -1, 0)
		ocen("pod" .. i, x, R.y1 + odstep, 1, 0.12)
	end
	-- ostatni: tuż pod tabliczką z życiem i ikonami stanów (24.12.2026: wyższy stos zawsze o nią zahaczał i stawał na postaci)
	local ys = { R.y0 + Rh * 0.08, cy - Hs / 2, R.y1 - Hs, R.y0 - Hs * 0.5, kadr.y + kw * ((self.gornyMargines or 0.045) + 0.31 * (self.k or 1)) + 2 }
	for i, y in ys do
		ocen("prawo" .. i, R.x1 + odstep, y, 1, if dalej == "prawo" then 0 else 0.06)
		ocen("lewo" .. i, R.x0 - odstep - W, y, 1, if dalej == "lewo" then 0 else 0.06)
	end
	if duzy then
		local yG = if G then G.y1 + odstep else R.y0 + Rh * 0.3
		for i, y in { yG, cy - Hs / 2, R.y1 - Hs - Rh * 0.08 } do
			local x = if dalej == "prawo" then R.x1 - W - Rh * 0.02 else R.x0 + Rh * 0.02
			ocen("na" .. i, x, y, 1, 0.3)
		end
	end
	-- stabilność: zostań na poprzednim miejscu, gdy jest prawie tak dobre (bez twardych kar)
	if poprzKoszt and poprzKoszt < 1 and poprzKoszt <= najKoszt + (if trzyma then 0.6 else 0.25) then
		return poprzProst, poprzKier, poprzedni, poprzKoszt
	end
	return najlepszy, najKier, najKlucz, najKoszt
end

-- kotwice napisów: prostokąty postaci na ekranie (piksele) — ustawia odtwarzacz co klatkę
function Interfejs:ustawKotwice(kotwice)
	self.kotwice = kotwice
end
-- żaden napis nie stoi i żaden nie czeka: kotwice są zbędne
function Interfejs:bezNapisow(): boolean
	return #self.napisy == 0 and #self.kolejkaNapisow == 0
end

function Interfejs:pokazBaner(tekst: string, kolorNapisu: Color3, kolorWstegi: Color3, wysokosc: number?)
	-- Karol 2.01.2027 (uwaga z gry 1.01: „napis fight UI”): FIGHT! na początku walki to samo słowo z promieniami, bez
	-- pomarańczowej wstęgi przez pół ekranu, i zawsze pod kartami walczących (na telefonie wstęga przykrywała paski życia).
	-- VICTORY! i DEFEAT! (podana wysokość, dół ekranu) zostają na wstędze
	local start = wysokosc == nil
	self.baner.Position = UDim2.fromScale(0.5, wysokosc or math.max(0.31, (self.gornyMargines or 0.045) + 0.31 * (self.k or 1)))
	self.banerWstega.Visible = not start
	for _, kon in self.banerKonce do
		kon.Visible = not start
	end
	for _, n in { self.banerNapis, self.banerCien } do
		n.Size = if start then UDim2.fromScale(1, 0.86) else UDim2.fromScale(0.62, 0.6)
		n.Rotation = if start then -4 else 0
	end
	self.banerGradient.Enabled = start
	self.banerNapis.Text = tekst
	self.banerCien.Text = tekst
	self.banerNapis.TextColor3 = if kolorNapisu == self.K.zolty then self.K.bialy else kolorNapisu
	-- 10.12 (makieta 37): wstęga Candy — FIGHT! pomarańczowa, VICTORY! żółta (obie z promieniami), porażka (fiolet)
	-- łupkowa bez promieni
	local porazka = kolorWstegi == self.K.fiolet
	local kolor = if porazka then "Lupkowa" elseif kolorNapisu == self.K.zolty then "Zolta" else "Pomaranczowa"
	self:_barwaWstegi(self.banerWstega, self.banerKonce, kolor)
	if self.banerPromienie then
		self.banerPromienie.Visible = not porazka
	end
	self.baner.Visible = true
	self.banerSkala.Scale = 0.3
	TweenService:Create(self.banerSkala, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

function Interfejs:ukryjBaner(natychmiast: boolean?)
	if not self.baner.Visible then
		return
	end
	if natychmiast then
		self.baner.Visible = false
		return
	end
	local tw = TweenService:Create(self.banerSkala, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.01 })
	tw.Completed:Once(function()
		if not self.zniszczony and self.banerSkala.Scale < 0.05 then
			self.baner.Visible = false
		end
	end)
	tw:Play()
end

function Interfejs:pokazPomin(funkcja: () -> ())
	self.pomin.Visible = true
	if self.polaczeniePomin then
		self.polaczeniePomin:Disconnect()
	end
	self.polaczeniePomin = self.pominPrzycisk.Activated:Connect(funkcja)
end

function Interfejs:ukryjPomin()
	self.pomin.Visible = false
end

-- przyciski tempa: aktywne = 1 … maks; naZmiane(t); maks = najszybsze odblokowane tempo (D-291; brak = 4)
function Interfejs:pokazTempo(aktywne: number, naZmiane: (number) -> (), maks: number?)
	local m = math.clamp(math.floor(tonumber(maks) or 4), 1, 4)
	self:_ulozTempo(m)
	self.tempoPas.Visible = m > 1
	self.polaczeniaTempa = self.polaczeniaTempa or {}
	for _, c in self.polaczeniaTempa do
		c:Disconnect()
	end
	table.clear(self.polaczeniaTempa)
	for t, pr in self.tempoPrzyciski do
		table.insert(self.polaczeniaTempa, pr.przycisk.Activated:Connect(function()
			naZmiane(t)
		end))
	end
	self:ustawTempo(aktywne)
end

function Interfejs:ustawTempo(aktywne: number)
	for t, pr in self.tempoPrzyciski do
		local wl = t == aktywne
		C.ustawKolor(pr.przycisk, if wl then "Zolta" else "Niebieska")
		pr.przycisk:SetAttribute("Aktywny", wl)
	end
end

function Interfejs:ukryjTempo()
	self.tempoPas.Visible = false
end

-- odmiana liczebnika: 1 tura, 2–4 tury (ale 12–14 tur), 5+ tur; 22 tury, 25 tur
function Interfejs.liczebnik(n: number, jeden: string, kilka: string, wiele: string): string
	local forma
	if n == 1 then
		forma = jeden
	elseif n % 10 >= 2 and n % 10 <= 4 and (n % 100 < 12 or n % 100 > 14) then
		forma = kilka
	else
		forma = wiele
	end
	return tostring(n) .. " " .. forma
end

-- „in 1 turn”, „in 3 turns” (po angielsku, pytanie 120)
function Interfejs.wTurach(n: number): string
	return if n == 1 then "in 1 turn" else ("in " .. tostring(n) .. " turns")
end
local function tury(n: number): string
	return if n == 1 then "1 turn" else (tostring(n) .. " turns")
end

function Interfejs:pokazWynik(walka, naJeszczeRaz: () -> (), naZamknij: () -> ())
	local K = self.K
	self.statyPokazane = false -- D-287: statystyki nie wchodzą na kartę wyniku
	self:_ulozStaty()
	local w = self.wynik
	local wygrana = walka.wynik == "wygrana"
	local tytul = if wygrana then "VICTORY!" else "DEFEAT"
	w.tytul.Text = tytul
	w.tytulCien.Text = tytul
	w.tytul.TextColor3 = K.bialy
	self:_barwaWstegi(w.cialo, w.konce, if wygrana then "Zolta" else "Lupkowa")
	if w.promienie then
		w.promienie.Visible = wygrana
	end
	local wrog = walka.strony.wrog
	local nazwaWroga = self.paski.wrog and self.paski.wrog.nazwa.Text or wielkie(tostring(wrog.nazwa))
	w.podtytul.Text = if wygrana
		then string.format("%s (LV %d) defeated %s", nazwaWroga, wrog.poziom, Interfejs.wTurach(walka.tury))
		else string.format("%s (LV %d) was stronger — %s", nazwaWroga, wrog.poziom, tury(walka.tury))
	local lup = walka.lup or {}
	-- Paweł 1.01.2027: pojedynek — punkty rankingu w podtytule, na kaflach tylko Rybki
	local pj = if type(walka.pojedynek) == "table" then walka.pojedynek else nil
	if pj and type(pj.opis) == "string" then
		w.podtytul.Text = pj.opis
	end
	-- składnik z potwora (D-235): tylko po wygranej; zabieramy zawsze, żeby stary łup nie wypłynął przy następnej karcie
	local skladnik = zabierzSkladnik()
	if not wygrana then
		skladnik = nil
	end
	-- przedmiot za pierwszą wygraną ze Strażnikiem (#25): rozstrzyga serwer potworów (flaga gracza przed sygnałem wyniku)
	local pp = walka.przedmiotPierwszy
	local przedmiot = if wygrana and type(pp) == "table" and type(pp.nazwa) == "string" and pp.nazwa ~= "" then pp else nil
	w.rzadKafli.Position = UDim2.fromScale(0.5, if przedmiot then 0.39 else 0.405)
	w.rzadKafli.Size = UDim2.fromScale(0.92, if przedmiot then 0.215 else 0.25)
	w.opisPrzedmiotu.Visible = przedmiot ~= nil
	w.opisPrzedmiotu.Text = if przedmiot then (przedmiot.nazwa .. ": " .. tostring(przedmiot.opis or "")) else ""
	w.liczniki = {}
	-- D-292: przedmiot z łupu kowala (gdy przyszedł przed kartą; później dochodzi na żywo — _pokazZdobycz)
	local zdobycz = zabierzZdobycz()
	if not wygrana then
		zdobycz = nil
	end
	w.wygrana = wygrana
	w.zdobyczPokazana = zdobycz ~= nil
	if zdobycz then
		local kz = w.kafle.zdobycz
		kz.ikona.Image = obrazZdobyczy(zdobycz.id) or GRAFIKI[kz.opis.obraz].id
		kz.podpis.Text = if zdobycz.nowy then "NEW ITEM" else "ITEM" -- nazwa jest w dymku kowala; na telefonie długa nazwa byłaby nieczytelna
		kz.ramka:SetAttribute("Zdobycz", zdobycz.nazwa)
	end
	local nr = 0
	for _, opis in KAFLE_WYNIKU do
		local kafel = w.kafle[opis.id]
		local v = if opis.skladnik then (if skladnik then skladnik.ile else 0)
			elseif opis.przedmiot then (if przedmiot then 1 else 0)
			elseif opis.zdobycz then (if zdobycz then 1 else 0)
			else (tonumber(lup[opis.pole]) or 0)
		local jest = v > 0
		-- D-291: pełny plecak składnika (limit 99) — kafel zostaje z podpisem BAG FULL (także gdy nic się nie zmieściło)
		local pelny = opis.skladnik == true and skladnik ~= nil and skladnik.pelny
		if opis.skladnik then
			kafel.podpis.Text = if pelny then "BAG FULL" else opis.podpis
			kafel.podpis.TextColor3 = if pelny then Color3.fromHex("#E8452C") else C.NIEB_TXT
			kafel.ramka:SetAttribute("PlecakPelny", pelny)
		end
		if opis.skladnik and skladnik then
			kafel.ikona.Image = if skladnik.obraz ~= "" then skladnik.obraz else GRAFIKI.IkonaZeton.id
			kafel.ramka:SetAttribute("Skladnik", skladnik.nazwa)
		end
		if opis.przedmiot and przedmiot then
			local obraz = przedmiot.obraz
			kafel.ikona.Image = if type(obraz) == "string" and string.find(obraz, "^rbxassetid://%d+$") then obraz
				else GRAFIKI[opis.obraz].id
			kafel.podpis.Text = wielkie(przedmiot.nazwa)
			kafel.ramka:SetAttribute("Przedmiot", przedmiot.id)
		end
		-- składnik i odłamek tylko, gdy walka je daje; Rybki, diamenty i XP zawsze (zero = szary kafel)
		local widoczny = jest or (opis.stale == true and (pj == nil or opis.id == "rybki")) or pelny
		kafel.ramka.Visible = widoczny
		kafel.ramka:SetAttribute("Wartosc", v)
		if widoczny then
			nr += 1
			-- pusty kafel: płyta Kafel przyciemniona na szaro, ikona przygaszona
			C.ustawBarwe(kafel.ramka, if jest then nil else SZARY_KAFEL)
			kafel.ikona.ImageTransparency = if jest then 0 else 0.55
			kafel.wartosc.Text = if jest then "+0" elseif pelny then "MAX" else "—"
			kafel.wartosc.TextColor3 = if jest then K.bialy else Color3.fromHex("#E4E2EA")
			if jest then
				table.insert(w.liczniki, { etykieta = kafel.wartosc, cel = v, start = 0.25 + (nr - 1) * 0.14, trwa = if v > 5 then 0.45 else 0.2 })
			end
			kafel.skala.Scale = 0.01
			task.delay(0.12 + (nr - 1) * 0.08, function()
				if not self.zniszczony then
					TweenService:Create(kafel.skala, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
				end
			end)
		end
	end
	w.czasPokazania = 0
	w.blokadaPokazana = nil
	-- NEXT widoczne na starcie; odtwarzacz chowa je zaraz potem w walkach w lesie (opcja bezPowtorki) — wtedy CLOSE
	-- staje na środku (aktualizuj). Stopka (ziarno, liczba zdarzeń) to napis dla twórców: tylko w trybie próby z NEXT.
	w.jeszczeUchwyt.Visible = true
	w.stopka.Visible = false
	w.pokazanoO = os.clock()
	w.naZamknij = naZamknij
	ContextActionService:BindActionAtPriority(AKCJA_ZAMKNIJ_WYNIK, function(_, stanWejscia)
		if stanWejscia == Enum.UserInputState.Begin and w.uchwyt.Visible and w.naZamknij
			and os.clock() - (w.pokazanoO or 0) >= ZAMKNIJ_WYNIK_PO then
			local f = w.naZamknij
			w.naZamknij = nil
			f()
		end
		return Enum.ContextActionResult.Sink
	end, false, 10002, Enum.KeyCode.Space, Enum.KeyCode.ButtonB)
	w.stopka.Text = string.format("battle log computed by server  •  seed %s  •  %s  •  %d events  •  %.1f s",
		tostring(walka.ziarno), tury(walka.tury), #walka.dziennik, walka.czas)
	if w.polJeszcze then
		w.polJeszcze:Disconnect()
	end
	if w.polZamknij then
		w.polZamknij:Disconnect()
	end
	w.polJeszcze = w.jeszcze.Activated:Connect(naJeszczeRaz)
	w.polZamknij = w.zamknij.Activated:Connect(naZamknij)
	w.tlo.Visible = true
	w.uchwyt.Visible = true
	self.wynikSkala.Scale = 0.55
	TweenService:Create(self.wynikSkala, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

-- NEXT zablokowany (odpoczynek po walce): przygaszony, napis „WAIT 3”
function Interfejs:ustawBlokadeJeszczeRaz(zostalo: number)
	local w = self.wynik
	local sekundy = if zostalo > 0 then math.ceil(zostalo) else 0
	if w.blokadaPokazana == sekundy then
		return
	end
	w.blokadaPokazana = sekundy
	local napis = w.jeszcze:FindFirstChild("Napis")
	C.ustawKolor(w.jeszcze, if sekundy > 0 then "Szara" else "Zolta")
	if napis then
		napis.Text = if sekundy > 0 then string.format("WAIT %d", sekundy) else "NEXT"
	end
	w.jeszcze:SetAttribute("Zablokowany", sekundy > 0)
end

-- D-292: przedmiot z potwora, który przyszedł, gdy karta wyniku już jest na ekranie — kafel dochodzi z „pyknięciem”
function Interfejs:_pokazZdobycz(z)
	local w = self.wynik
	if self.zniszczony or not w or not w.uchwyt.Visible or not w.wygrana or w.zdobyczPokazana then
		return
	end
	if ostatniaZdobycz == z then
		ostatniaZdobycz = nil
	end
	w.zdobyczPokazana = true
	local kafel = w.kafle.zdobycz
	kafel.ikona.Image = obrazZdobyczy(z.id) or GRAFIKI[kafel.opis.obraz].id
	kafel.ikona.ImageTransparency = 0
	kafel.podpis.Text = if z.nowy then "NEW ITEM" else "ITEM"
	kafel.ramka:SetAttribute("Zdobycz", z.nazwa)
	kafel.ramka:SetAttribute("Wartosc", 1)
	C.ustawBarwe(kafel.ramka, nil)
	kafel.wartosc.Text = "+1"
	kafel.wartosc.TextColor3 = self.K.bialy
	kafel.skala.Scale = 0.01
	kafel.ramka.Visible = true
	TweenService:Create(kafel.skala, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

function Interfejs:ukryjWynik()
	self.wynik.wygrana = false
	self.wynik.uchwyt.Visible = false
	self.wynik.tlo.Visible = false
	self.wynik.liczniki = {}
	self.wynik.naZamknij = nil
	ContextActionService:UnbindAction(AKCJA_ZAMKNIJ_WYNIK)
end

function Interfejs:ustawZaslone(krycie: number)
	self.zaslona.BackgroundTransparency = 1 - math.clamp(krycie, 0, 1)
end

function Interfejs:ustawZegar(tekst: string?)
	self.zegar.Visible = tekst ~= nil
	if tekst then
		self.zegar.Text = tekst
	end
end

function Interfejs:pokazPaski(widoczne: boolean)
	for _, p in self.paski do
		p.tabliczka.Visible = widoczne
	end
	self.statyPokazane = widoczne
	self:_ulozStaty()
	self.vs.Visible = widoczne
	self.tura.Visible = widoczne
	self.turaTlo.Visible = widoczne and self.tura.Text ~= ""
end

function Interfejs:usunNapisy()
	for _, n in self.napisy do
		self:_oddajNapis(n)
	end
	table.clear(self.napisy)
	table.clear(self.kolejkaNapisow)
	table.clear(self.ostatnieWejscie)
	table.clear(self.trybNapisow)
	table.clear(self.skalaStosu)
	table.clear(self.dojazdy)
end

-- statystyki napisów do testów (zerowane na początku walki)
function Interfejs:zerujStatystykiNapisow()
	self.statNapisow = { maksNaraz = 0, nakladania = 0, naCelu = 0, naInnym = 0, naGlowie = 0, pokazane = 0 }
end

-- napisy: kolejka, wiek, stos przy kotwicy, zanik; dtNapisow = czas napisów (domyślnie dt)
function Interfejs:_aktualizujNapisy(dtNapisow: number, kamera: Camera)
	self.zegarNapisow += dtNapisow
	-- liczby czekające w kolejce dłużej niż 0,3 s: najstarszy inny napis przy tej postaci gaśnie wcześniej
	for _, q in self.kolejkaNapisow do
		q.czeka += dtNapisow
		if q.czeka > 0.3 then
			local ofiara = nil
			for _, n in self.napisy do
				if n.klucz == q.klucz and n.wiek < n.gasnie and (n.prio < q.prio or q.czeka > 0.6)
					and (ofiara == nil or n.nr < ofiara.nr) then
					ofiara = n
				end
			end
			if ofiara then
				ofiara.wiek = ofiara.gasnie
			end
		end
	end
	-- wiek i koniec życia (miejsce w stosie zwalnia się dopiero, gdy napis całkiem zgaśnie)
	for i = #self.napisy, 1, -1 do
		local n = self.napisy[i]
		n.wiek += dtNapisow
		if n.wiek >= n.zycie then
			self:_oddajNapis(n)
			table.remove(self.napisy, i)
		end
	end
	self:_wpuscNapisy()
	if #self.napisy == 0 then
		self.prostokatyNapisow = {}
		return
	end
	local kadr = self.kadrPx
	local kw = kadr.wys
	local odstep = math.max(4, kw * 0.014)
	-- grupy przy postaciach, w kolejności wejścia (nowy napis idzie na koniec stosu — nikt się nie przesuwa)
	local grupy = {}
	for _, n in self.napisy do
		grupy[n.klucz] = grupy[n.klucz] or {}
		table.insert(grupy[n.klucz], n)
	end
	local kolejnosc = {}
	for klucz, lista in grupy do
		table.sort(lista, function(a, b)
			return a.wejscie < b.wejscie
		end)
		local prio = 0
		for _, n in lista do
			prio = math.max(prio, n.prio)
		end
		table.insert(kolejnosc, { klucz = klucz, lista = lista, prio = prio })
		self.statNapisow.maksNaraz = math.max(self.statNapisow.maksNaraz, #lista)
	end
	-- najpierw stos z liczbą obrażeń (cel), drugi omija pierwszy
	table.sort(kolejnosc, function(a, b)
		if a.prio ~= b.prio then
			return a.prio > b.prio
		end
		return a.klucz < b.klucz
	end)
	local przeszkody = self:_zakazane()
	local stosy = {}
	for _, g in kolejnosc do
		local klucz, lista = g.klucz, g.lista
		local R = self.kotwice[klucz]
		if not R then
			-- bez kotwicy (np. stary klucz): mały prostokąt w punkcie napisu
			local e = kamera:WorldToViewportPoint(lista[1].punkt)
			R = { x0 = e.X - 10, y0 = e.Y - 10, x1 = e.X + 10, y1 = e.Y + 10, widac = e.Z > 0 }
		end
		local O = nil
		for k2, r2 in self.kotwice do
			if k2 ~= klucz then
				O = r2
			end
		end
		-- przesunięcia napisów wzdłuż stosu (od strony postaci): po zgaśnięciu napisu dalsze dojeżdżają płynnie, ale
		-- nigdy nie wchodzą na poprzedni (pchnięcie w pętli); stos zajmuje tyle, ile sięga ostatni (także w dojeździe)
		local wygladz = 1 - math.exp(-dtNapisow * 14)
		local skala = 1
		local function przesuniecia(odNowa: boolean): (number, number)
			local W, zajete = 0, 0
			for _, n in lista do
				local h = n.lh * kw * skala
				W = math.max(W, n.lw * kw * skala)
				if n.przes == nil or odNowa then
					n.przes = zajete
				else
					n.przes += (zajete - n.przes) * wygladz
					n.przes = math.max(n.przes, zajete) -- nie bliżej postaci, niż pozwala poprzedni napis
				end
				zajete = n.przes + h + odstep
			end
			-- 24.12.2026: miejsce także dla czekających (liczba, a 0,12 s po niej słowo) — stos nie przestawia się, gdy wejdą
			local ile = #lista
			for _, q in self.kolejkaNapisow do
				if q.klucz == klucz and ile < MAKS_NAPISOW then
					ile += 1
					W = math.max(W, q.lw * kw * skala)
					zajete += q.lh * kw * skala + odstep
				end
			end
			return W, zajete - odstep
		end
		local stare = {}
		local stoi, nowy = false, false
		for i, n in lista do
			stare[i] = n.przes
			stoi, nowy = stoi or n.przes ~= nil, nowy or n.przes == nil
		end
		--[[ Gdy stos nigdzie się nie mieści bez twardej kary (mały cel w rogu kadru, obok tabliczki i przyciski —
			przegląd 15.11: „KRYTYK!” lądował na małym slimie przy ×4), napisy tej postaci maleją: 0,85, potem 0,7
			(na telefonie 844 × 390 najmniejszy napis efektu to wtedy ok. 22 punkty). ]]
		local W, Hs, prost, kier, miejsce
		local function sprobuj(sk: number): number
			skala = sk
			for i, n in lista do
				n.przes = stare[i]
			end
			W, Hs = przesuniecia(false)
			local koszt
			prost, kier, miejsce, koszt = self:_miejsceStosu(klucz, W, Hs, R, O, przeszkody, self.trybNapisow[klucz], stoi)
			return koszt
		end
		-- 24.12.2026: stos, który już stoi, woli zmaleć w swoim miejscu, niż przeskoczyć na drugą stronę postaci, i nie rośnie
		-- z powrotem, póki nie wejdzie nowy napis
		local najwieksza = nil
		local maks = if stoi and not nowy then (self.skalaStosu[klucz] or 1) else 1
		for _, sk in { 1, 0.85, 0.7 } do
			if sk <= maks and sprobuj(sk) < 1 then
				najwieksza = najwieksza or sk
				if not stoi or miejsce == self.trybNapisow[klucz] then
					najwieksza = nil
					break
				end
			end
		end
		if najwieksza and najwieksza ~= skala then
			sprobuj(najwieksza) -- nigdzie na dawnym miejscu: największy, jaki się mieści
		end
		local innaSkala = skala ~= (self.skalaStosu[klucz] or 1)
		self.skalaStosu[klucz] = skala
		if miejsce ~= self.trybNapisow[klucz] or innaSkala then
			-- nowe miejsce stosu: napisy od razu na swoich miejscach (bez przejazdu przez postać)
			for i, n in lista do
				n.przes = stare[i]
			end
			W, Hs = przesuniecia(true)
			prost = { x0 = prost.x0, y0 = if kier < 0 then prost.y1 - Hs else prost.y0, x1 = prost.x1,
				y1 = if kier < 0 then prost.y1 else prost.y0 + Hs }
		end
		-- 24.12.2026: zmiana miejsca po tej samej stronie postaci to krótki dojazd, nie skok (po cięciu kamery od razu na miejscu)
		local srX, dojazd, dawny = (R.x0 + R.x1) / 2, nil, self.dojazdy[klucz]
		local px, py = (prost.x0 + prost.x1) / 2, if kier < 0 then prost.y1 else prost.y0
		if stoi and dawny and math.abs(srX - dawny.srX) < kw * 0.06 then
			dojazd = dawny
			dojazd.dx, dojazd.dy = dojazd.dx * (1 - wygladz), dojazd.dy * (1 - wygladz)
			local stare1 = self.trybNapisow[klucz]
			if miejsce ~= stare1 and stare1 and string.sub(miejsce, 1, 3) == string.sub(stare1, 1, 3) then
				dojazd.dx, dojazd.dy = dawny.x - px, dawny.y - py
			end
			dojazd.srX, dojazd.x, dojazd.y = srX, px + dojazd.dx, py + dojazd.dy
		else
			dojazd = { srX = srX, dx = 0, dy = 0, x = px, y = py }
			self.dojazdy[klucz] = dojazd
		end
		self.trybNapisow[klucz] = miejsce
		table.insert(przeszkody, { x0 = prost.x0 - 3, y0 = prost.y0 - 3, x1 = prost.x1 + 3, y1 = prost.y1 + 3, waga = 500 })
		stosy[klucz] = { lista = lista, prost = prost, kier = kier, R = R, skala = skala, dojazd = dojazd }
	end
	-- pozycje, skala i zanik; prostokąty NARYSOWANE (z animacją wejścia i obrotem) do pomiaru
	local prostokaty = {}
	for _, s in stosy do
		local p = s.prost
		for _, n in s.lista do
			local h = n.lh * kw * s.skala
			local sk, opada, zanik = ruchNapisu(n)
			local cx = (p.x0 + p.x1) / 2
			local cy = if s.kier < 0 then p.y1 - n.przes - h / 2 else p.y0 + n.przes + h / 2
			cx, cy = cx + s.dojazd.dx, cy + s.dojazd.dy + opada * math.max(1 - sk, 0) * h / 2
			n.x, n.y = cx, cy
			local wysPx = n.wys * kw * s.skala
			local szerPx = n.szer * kw * s.skala
			n.pole.Visible = s.R.widac ~= false
			n.pole.Position = UDim2.fromOffset(cx, cy)
			n.pole.Size = UDim2.fromOffset(szerPx, wysPx)
			n.skala.Scale = sk
			self:_przezroczystosc(n, zanik)
			local obrot = n.obrot
			if n.styl == "krytyk" then
				obrot += 3 * math.sin(n.wiek * 28) * math.exp(n.wiek * -7) -- krótkie drżenie dużego dymka
				n.pole.Rotation = obrot
			end
			-- dymek po lewej stronie postaci: ogonek na prawym dole, zawsze w stronę postaci
			if n.dymek then
				local odbij = cx < (s.R.x0 + s.R.x1) / 2 - 2
				if n.o.odbity ~= odbij then
					n.o.odbity = odbij
					for _, d in n.o.ogonki do
						d.Position = UDim2.fromScale(if odbij then 0.74 else 0.26, 0.86)
					end
				end
			end
			-- prostokąt narysowany: napis po obrocie (+ obrys i cień) w bieżącej skali
			local a = math.rad(math.abs(obrot))
			local w = szerPx * math.cos(a) + wysPx * math.sin(a)
			local hh = szerPx * math.sin(a) + wysPx * math.cos(a)
			local m = 0.007 * kw
			w, hh = (w + 2 * m) * sk, (hh + 2 * m) * sk
			table.insert(prostokaty, { n = n, x0 = cx - w / 2, y0 = cy - hh / 2, x1 = cx + w / 2, y1 = cy + hh / 2, R = s.R,
				widoczny = (s.R.widac ~= false) and zanik < 0.9 })
		end
	end
	-- pomiar (D3): nakładanie się narysowanych napisów (także w wejściu i wygaszaniu), napis na małym celu (każdy,
	-- nie tylko liczba), ułamek głowy dużego celu przykryty napisami
	local zle = false
	for i = 1, #prostokaty do
		local a = prostokaty[i]
		if a.widoczny then
			for j = i + 1, #prostokaty do
				local b = prostokaty[j]
				if b.widoczny and pole2(a, { x0 = b.x0 + 2, y0 = b.y0 + 2, x1 = b.x1 - 2, y1 = b.y1 - 2 }) > 0 then
					zle = true
				end
			end
		end
	end
	if zle then
		self.statNapisow.nakladania += 1
	end
	local naCelu, naInnym = false, false
	local glowy = {}
	for _, p in prostokaty do
		if p.widoczny then
			for k, R in self.kotwice do
				local maly = R.y1 - R.y0 < kw * 0.4
				if maly and pole2(p, { x0 = R.x0 + 3, y0 = R.y0 + 3, x1 = R.x1 - 3, y1 = R.y1 - 3 }) > 0 then
					if k == p.n.klucz then
						naCelu = true
					else
						naInnym = true
					end
				end
				if R.glowa and not maly then
					glowy[k] = (glowy[k] or 0) + pole2(p, R.glowa)
				end
			end
		end
	end
	if naCelu then
		self.statNapisow.naCelu += 1
	end
	if naInnym then
		self.statNapisow.naInnym = (self.statNapisow.naInnym or 0) + 1
	end
	for k, pole in glowy do
		local G = self.kotwice[k].glowa
		local u = pole / math.max(1, (G.x1 - G.x0) * (G.y1 - G.y0))
		self.statNapisow.naGlowie = math.max(self.statNapisow.naGlowie or 0, u)
	end
	self.prostokatyNapisow = prostokaty
end

function Interfejs:aktualizuj(dt: number, kamera: Camera, dtNapisow: number?)
	for _, p in self.paski do
		if p.pokazane ~= p.cel then
			p.pokazane += (p.cel - p.pokazane) * math.min(1, dt * 14)
			if math.abs(p.pokazane - p.cel) < 0.002 then
				p.pokazane = p.cel
			end
			p.wypelnienie.Size = UDim2.fromScale(math.max(p.pokazane, 0.001), 1)
			p.wypelnienie.Visible = p.pokazane > 0.004
		end
		if p.duchCzeka > 0 then
			p.duchCzeka -= dt
		elseif p.duchPokazany ~= p.cel then
			p.duchPokazany += (p.cel - p.duchPokazany) * math.min(1, dt * 7)
			if math.abs(p.duchPokazany - p.cel) < 0.002 then
				p.duchPokazany = p.cel
			end
		end
		p.duch.Size = UDim2.fromScale(math.max(p.duchPokazany, 0.001), 1)
		p.duch.Visible = p.duchPokazany > p.pokazane + 0.003
		if p.wstrzas > 0 then
			p.wstrzas = math.max(0, p.wstrzas - dt * 5)
			p.tabliczka.Rotation = p.obrotBazowy + math.sin(p.wstrzas * 40) * 2.2 * p.wstrzas
		end
		-- wskrzeszenie: złoty blask paska życia gaśnie w ok. 1 s
		if p.blaskZyciaCzas > 0 then
			p.blaskZyciaCzas = math.max(0, p.blaskZyciaCzas - dt)
			p.blaskZycia.BackgroundTransparency = 1 - 0.75 * p.blaskZyciaCzas
		end
		-- mana: płynny ruch do wartości z dziennika, błysk przy użyciu, puls kryształu przy gotowej
		local m = p.mana
		m.wiek += dt
		if m.pokazane ~= m.cel then
			local szybkosc = if m.cel < m.pokazane then 9 else 6
			m.pokazane += (m.cel - m.pokazane) * math.min(1, dt * szybkosc)
			if math.abs(m.pokazane - m.cel) < 0.002 then
				m.pokazane = m.cel
			end
			self:_rysujMane(m)
		end
		if m.blyskCzas > 0 then
			m.blyskCzas = math.max(0, m.blyskCzas - dt)
			m.blysk.BackgroundTransparency = 1 - math.min(1, m.blyskCzas / 0.45) * 0.85
		elseif m.blysk.BackgroundTransparency < 1 then
			m.blysk.BackgroundTransparency = 1
		end
		if m.gotowa then
			m.krysztalSkala.Scale = 1 + 0.18 * (0.5 + 0.5 * math.sin(m.wiek * 9))
			m.blysk.BackgroundTransparency = math.min(m.blysk.BackgroundTransparency, 0.82 - 0.12 * math.sin(m.wiek * 9))
		end
	end
	self:_aktualizujPasywki(dt)
	if self.pominInfoCzas > 0 then
		self.pominInfoCzas -= dt
		if self.pominInfoCzas <= 0 then
			self.pominInfo.Visible = false
		end
	end
	if #self.napisy > 0 or #self.kolejkaNapisow > 0 then
		self:_aktualizujNapisy(if dtNapisow ~= nil then dtNapisow else dt, kamera)
	end
	-- promienie Candy za wstęgami FIGHT!/VICTORY! i nad kartą wygranej kręcą się powoli
	if self.banerPromienie and self.baner.Visible and self.banerPromienie.Visible then
		self.banerPromienie.Rotation = (self.banerPromienie.Rotation + dt * 18) % 360
	end
	local w = self.wynik
	if w.promienie and w.uchwyt.Visible and w.promienie.Visible then
		w.promienie.Rotation = (w.promienie.Rotation + dt * 14) % 360
	end
	if w.uchwyt.Visible then
		local proba = w.jeszczeUchwyt.Visible
		if w.stopka.Visible ~= proba then
			w.stopka.Visible = proba
		end
		local x = if proba then 0.67 else 0.5
		if w.zamknijUchwyt.Position.X.Scale ~= x then
			w.zamknijUchwyt.Position = UDim2.fromScale(x, 0.92 - 0.17 / 2) -- środek przycisku (AnchorPoint 0,5 — 15.12.2026)
		end
	end
	if w.uchwyt.Visible and #w.liczniki > 0 then
		w.czasPokazania += dt
		for i = #w.liczniki, 1, -1 do
			local l = w.liczniki[i]
			local u = (w.czasPokazania - l.start) / l.trwa
			if u >= 1 then
				l.etykieta.Text = "+" .. C.skrot(l.cel)
				table.remove(w.liczniki, i)
			elseif u > 0 then
				l.etykieta.Text = "+" .. C.skrot(math.floor(l.cel * gladko(u) + 0.5))
			end
		end
	end
end

-- liczba obrażeń pokazywana na pasku (do testu zgodności z dziennikiem)
function Interfejs:zycie(strona: string): number?
	local p = self.paski[strona]
	return p and p.hp
end

function Interfejs:zniszcz()
	if self.zniszczony then
		return
	end
	self.zniszczony = true
	sluchaczeZdobyczy[self] = nil
	for _, p in self.polaczenia do
		p:Disconnect()
	end
	if self.polaczeniePomin then
		self.polaczeniePomin:Disconnect()
	end
	for _, c in self.polaczeniaTempa or {} do
		c:Disconnect()
	end
	if self.wynik.polJeszcze then
		self.wynik.polJeszcze:Disconnect()
	end
	if self.wynik.polZamknij then
		self.wynik.polZamknij:Disconnect()
	end
	self.wynik.naZamknij = nil
	ContextActionService:UnbindAction(AKCJA_ZAMKNIJ_WYNIK)
	-- D-292: przycisk AUTO (cudzy — src/client/AutoWalkaClient) wychodzi z miejsca przed zniszczeniem okna; skrypt AUTO
	-- widzi brak rodzica i wkłada go z powrotem do swojego ScreenGui
	if self.staty and self.staty.miejsceAuto then
		for _, c in self.staty.miejsceAuto:GetChildren() do
			pcall(function()
				c.Parent = nil
			end)
		end
	end
	self.gui:Destroy()
end

return Interfejs
