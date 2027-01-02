--[[
	Stale — wspólne stałe pakietu „potwory w ruchu” (serwer i klient czytają je z jednego miejsca).
	Liczby zasad (odstęp, smycz, blokada domu, prędkości) są w DanePotworow (z potwory.json), nie tutaj.

	Drugi kontener (16.11.2026): ten sam kod potworów działa też w Workspace/LasPasGra (las-pas, swiat/las_pas_gra).
	Kontener może nadpisać wybrane stałe atrybutem „Stale_<NAZWA>” ustawionym przy budowie — patrz koniec pliku.
	Stary las (Workspace/LasPotwory) takich atrybutów nie ma, więc u niego wszystko zostaje jak niżej.
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local S = {}
S.WERSJA = "las_potwory etap A (2026-11-15)"
S.NAZWA_KONTENERA = "LasPotwory"
S.NAZWA_BIOMU = "BiomLas"
S.NAZWA_PROTOTYPU = "TestWalki2"
S.NAZWA_SZABLONOW = "LasPotworySzablony"         -- ReplicatedStorage
S.SZABLONY = { "lesny_slime", "cierniowy_wilk", "muchomornik", "straznik_lasu" }
S.PREFIKS = "[LasPotwory] "
S.GADATLIWY = false           -- true: serwer drukuje każde odrodzenie i wejście na pętlę

------------------------------------------------------------------ serwer
S.OKRES_RUCHU = 0.25          -- s (4 Hz)
S.OKRES_ODRADZANIA = 1.0      -- s
S.ODSTEP_PROSB = 1.0          -- s, jak SerwerWalki2
S.ZAPAS_SESJI = 0.4           -- s, jak SerwerWalki2
S.ZAPAS_ZAJETOSCI = 1.0       -- s ponad czas zajętości (niżej)
-- 25.12.2026 (agent Karola, przegląd przed premierą, propozycja): jednego potwora może bić kilku graczy naraz. Walka i
-- tak toczy się na arenie każdego gracza osobno, a przy 20 nowych graczach w jednym Lesie czekanie na wolnego potwora
-- zabierało 1/5 czasu gry (2 na 5 walk zaczynało się po ponad 10 s czekania). false = dawna zasada „jeden potwór, jeden
-- gracz” (także atrybutem kontenera Stale_WSPOLNY_POTWOR)
S.WSPOLNY_POTWOR = true
S.KARA_ZAJETEGO = 30          -- studs doliczane zajętemu potworowi przy wyborze celu (E i AUTO: najpierw wolne potwory)
-- 25.12.2026 (Karol: „Niech każdy gracz ma również swoje potwory i nie kradnie innym graczom”): wygrana zabiera potwora
-- tylko zwycięzcy. Inni gracze w pobliżu widzą go dalej i mogą go pokonać sami (własny łup i postęp), a do zwycięzcy
-- potwór wraca po chwili: zwykły po WLASNE_UKRYCIE_S, rzadki i Strażnik po czasie odrodzenia swojej strefy. Gdy nikogo
-- innego w pobliżu nie ma, jest jak dotąd: potwór schodzi z mapy, a nowy wychodzi z domu. false = wygrana zabiera
-- potwora wszystkim (także atrybutem kontenera Stale_WLASNE_POTWORY)
S.WLASNE_POTWORY = true
S.WIDZI_POTWORA = 190         -- studs w poziomie: tak blisko gracz może widzieć potwora (widok do 135 od kamery + zapas)
S.ATRYBUT_POKONANY = "Pokonany_" -- atrybut Configuration + UserId zwycięzcy = czas serwera, od którego potwór do niego wraca
S.WLASNE_UKRYCIE_S = 8        -- s od końca pokazu walki: najwcześniej wtedy potwór wraca do widoku zwycięzcy…
S.WLASNE_DALEKO = 20          -- studs: …i dopiero, gdy zwycięzca odszedł tak daleko (nie wyrasta pod nogami)…
S.WLASNE_NAJDLUZEJ_S = 20     -- s: …albo minęło tyle (gracz stoi w miejscu)
S.POJAWIENIE_S = 0.5          -- s: powracający potwór pojawia się płynnie
-- D-107 (19.11.2026, walka bez przestojów): po walce NIE MA czekania. Blokada sesji gracza i zajętość potwora trwają
-- walka.czas / TEMPO_POKAZU_MAKS — tyle co najmniej trwa pokaz przy najszybszym tempie odtwarzacza (×4), a do tego
-- dochodzą wejście i wynik, więc gracz, który obejrzał walkę (także przegraną), jest wolny, zanim wróci na pas, a
-- potwór po przegranej jest od razu do rewanżu. Zostaje tylko ochrona przed podwójnym startem (ta blokada +
-- ODSTEP_PROSB). Było: pełny czas walki przy tempie ×1 („Odpoczywasz po walce — następna za … s”). 1 = jak dawniej.
S.TEMPO_POKAZU_MAKS = 4       -- najszybsze tempo odtwarzacza walki (×1 / ×2 / ×3 / ×4)
-- D-291 (Karol 16.12.2026): blokada i zajętość liczą się z tempa, które GRACZ odblokował w drzewku (1 + ST_BattleSpeed,
-- węzły SPEED ×2 / ×3 / ×4), najwyżej TEMPO_POKAZU_MAKS — SerwerPotworow.tempoGracza
S.ZASIEG_E = 8                -- studs w poziomie od punktu bazowego + promień gatunku
S.ZAPAS_E_SERWER = 10         -- studs zapasu po stronie serwera (opóźnienie, ruch 4 Hz; M6 17.11: było 6 — chodzący
                              -- potwór uciekał z bramki w czasie reakcji gracza, patrz HISTEREZA_E niżej)
S.MAKS_ROZNICA_WYSOKOSCI = 6
-- zatrzymanie przy graczu (17.11.2026, propozycja): potwór staje i patrzy na najbliższego gracza w zasięgu E + zapas
S.ZATRZYMANIE_ZAPAS = 4       -- studs ponad ZASIEG_E + promień (stoi nieco wcześniej, niż pojawi się podpowiedź)
S.ZATRZYMANIE_MAKS_S = 20     -- s: najdłużej stoi naraz przy tym samym graczu
S.ZATRZYMANIE_PRZERWA_S = 5   -- s: potem idzie co najmniej tyle, zanim znów stanie (nie da się go zamrozić)
S.ATRYBUT_BEZ_ZATRZYMAN = "TestBezZatrzyman" -- atrybut kontenera (serwer, testy przed/po): true = bez zatrzymań
S.PRZEDPOLE = 6               -- studs od węzła w stronę domu
S.PROG_POZYCJI = 0.05         -- studs: mniejszej zmiany nie zapisujemy
S.PROG_KIERUNKU = math.rad(2)
S.KLASY = { "wojownik", "zwiadowca", "mag" }
S.POZIOMY_BOHATERA = { "auto", "1", "5", "10" }
S.ARENA_PROTOTYPU = Vector3.new(0, 1, 250)  -- = Ustawienia.scena().Position w swiat/test_walki2
-- wdrożenie 15.11: miejsce ma StreamOutBehavior = Opportunistic, więc arena prototypu wypadała u klienta zaraz po
-- prośbie (postać stoi 2000+ studów dalej) i walka szła na gołej płycie. Serwer ponawia prośbę co sekundę przez
-- walka.czas + tyle sekund (wejście, wynik, okno łupu).
S.PODTRZYMANIE_ARENY = 45     -- s ponad walka.czas
S.PODTRZYMANIE_CO = 1.0       -- s między prośbami o arenę

------------------------------------------------------------------ klient
S.PROMIEN_WIDOKU = 120
S.PROMIEN_USUNIECIA = 135
S.MAKS_WIDOKOW = 12           -- budujemy i animujemy najwyżej tylu najbliższych
S.MAKS_WIDOKOW_TWARDO = 14
S.BUDZET_CZESCI = 4000        -- suma brył wszystkich widoków (telefon: zacząć od 1500, rozdz. 10)
S.BUDOWA_CO = 0.1             -- s między kolejnymi klonami
S.WYBOR_CO = 0.5              -- s między przeliczeniami listy widoków
S.PODPOWIEDZ_CO = 0.1
S.SKOK_WYGLADZANIA = 20
S.OBROT_NA_S = 8              -- rad/s
S.CZERWONA_OD = 3             -- poziomów ponad poziom bohatera
S.TABLICZKA_ZASIEG = 80
-- 27.11.2026 (tabliczka z nazwą i rangą): nazwę zwykłego potwora widać do tej odległości od kamery (dalej samo „LV”,
-- żeby strefa 7–8 slime’ów nie była lasem napisów); rzadki i Strażnik pokazują nazwę zawsze i dalej
S.TABLICZKA_NAZWA_DO = 55
S.TABLICZKA_ZASIEG_RZADKIEGO = 110
S.TABLICZKA_ZASIEG_STRAZNIKA = 140
S.BANER_S = 5
-- wdrożenie 15.11 (pomiar w Studio, rozdz. 9.3): dalsze widoki przestawiamy i animujemy rzadziej, z sumą dt
S.KLATKA_PELNA_RANGA = 3      -- tylu najbliższych kamerze widoków zawsze co klatkę
S.KLATKA_PELNA_DO = 25        -- studs od kamery: bliżej zawsze co klatkę
S.KLATKA_POLOWA_DO = 70       -- do tej odległości co KLATKA_CO_DALEJ klatek, dalej co KLATKA_CO_DALEKO
S.KLATKA_CO_DALEJ = 2
S.KLATKA_CO_DALEKO = 3

------------------------------------------------------------------ kolory (jak Ustawienia.KOLORY prototypu)
local function hex(h: string): Color3
	return Color3.fromHex(h)
end
S.KOLORY = {
	tusz = hex("#17121F"), bialy = hex("#FFFFFF"), krem = hex("#FFF3D1"), zolty = hex("#FFD23F"),
	czerwony = hex("#E8364F"), zielony = hex("#52D273"), fiolet = hex("#7B4DFF"), szary = hex("#8D93A6"),
}
S.KOLOR_BURSZTYNOWY = hex("#F2B030")

------------------------------------------------------------------ drugi kontener (16.11.2026, swiat/las_pas_gra)
S.GUI_BOHATERA = "LasPotworyBohater"   -- ScreenGui panelu bohatera (dwa kontenery = dwie nazwy)
S.GUI_BANERA = "LasPotworyBaner"       -- ScreenGui banera po Strażniku
S.PANEL_Y = 8                          -- px od góry: przycisk panelu bohatera (drugi kontener stawia go niżej)
S.PANEL_PREFIKS = ""                   -- przed napisem „Bohater: …” (drugi kontener: skąd jest panel)
S.SYGNAL_WYNIKU = "WynikWalki"         -- opcjonalny BindableEvent w Sygnaly: serwer strzela nim po przyjęciu walki
S.ATRYBUT_BLOKADY = "BlokadaWalki"     -- atrybut gracza (ustawia inny skrypt serwera, np. przelot kamery): bez walk
-- jeden komplet na ekranie (17.11.2026): gdy w miejscu stoją dwa kontenery potworów (stary las i las-pas), panel
-- bohatera każdego z nich widać tylko w jego lesie (prostokąt płyty biomu z DanePotworow + zapas), więc nigdy dwa naraz
S.PANEL_TYLKO_W_LESIE = true
S.PANEL_ZAPAS = 40                     -- studs wokół płyty biomu, w których panel jeszcze widać
S.TYTUL_BANERA_STRAZNIKA = "GROVE GUARDIAN DEFEATED!" -- tytuł banera po Strażniku (Bagno: Stale_TYTUL_BANERA_STRAZNIKA)
S.PODPIS_STRAZNIKA = "Back in a moment" -- podpis banera po Strażniku (D-107: wraca po odrodzenieS z danych, było „za 2 min”);
                                       -- inny skrypt kontenera może go podmienić lokalnym
                                       -- atrybutem kontenera PodpisBaneraStraznika (las-pas: „brama otwarta”) — jeden baner
-- stan gracza (17.11.2026, swiat/stan_gracza, propozycja): gdy w Workspace jest kontener KONTENER_STANU (Wygenerowane),
-- bohater walki jest z danych gracza (klasa z atrybutu Class, poziom z Level, sześć statystyk), a łup trafia do gracza;
-- atrybut kontenera lasu ATRYBUT_TESTU_BOHATERA = true przywraca regułę testową T1 (klasa i poziom z panelu, bez łupu)
S.KONTENER_STANU = "StanGracza"
S.SYGNAL_BOHATERA = "Bohater"          -- BindableFunction w KONTENER_STANU/Sygnaly: Invoke(gracz) → opis postaci | nil
S.SYGNAL_LUPU = "PrzyznajLup"          -- BindableFunction w KONTENER_STANU/Sygnaly: Invoke(gracz, { lup, wynik, czas, zrodlo })
S.ATRYBUT_TESTU_BOHATERA = "TestBohater"
S.ATRYBUT_KLASY_GRACZA = "Class"       -- atrybut gracza (src/server/ClassSelect.server.luau, Paweł)
S.ATRYBUT_POZIOMU_GRACZA = "Level"     -- atrybut gracza (PlayerStatsDefaults Pawła; awans: swiat/stan_gracza)
S.KLASY_GRACZA = { Warrior = "wojownik", Scout = "zwiadowca", Mage = "mag" } -- Class → klasa silnika walki
-- M6 (17.11.2026, przejście gry: E przy chodzących potworach działało w 6 z 15 prób, bez żadnego komunikatu)
-- pomiar w Play 17.11 (14:05, E po 1,5 s od stanięcia 4,5 studa od potwora): slime idzie 6 studs/s, więc wychodził
-- z bramki klienta (8 + promień) i podpowiedź gasła — walka ruszała w 5 z 15 prób; histereza 4 przy zapasie serwera 6
-- dała 8 z 15. Teraz histereza 7 przy zapasie serwera 10 (≥ 2 studs zapasu na opóźnienie i ruch 4 Hz)
S.HISTEREZA_E = 7                      -- studs: bieżący kandydat E zostaje do ZASIEG_E + promień + tyle (< ZAPAS_E_SERWER)
S.MARGINES_EKRANU_E = 0.04             -- ułamek ekranu: kotwica bliżej brzegu kadru = „poza ekranem”
S.KOTWICA_KU_POTWOROWI = 1.5           -- studs: kotwica przy postaci (gdy punkt nad potworem jest poza kadrem)
S.KOTWICA_NAD_POSTACIA = 2.5           -- studs nad HumanoidRootPart
S.KOTWICA_PRZED_KAMERA = 6             -- studs: ostatnia deska ratunku — kotwica przed kamerą, gdy i postać jest poza kadrem
S.ZASIEG_DYMKU_E = 12                  -- studs ponad bramkę E: E bez podpowiedzi przy takim potworze → dymek „Podejdź bliżej”
S.ATRYBUT_KOTWICY_STAREJ = "TestKotwicaStara" -- lokalny atrybut kontenera u klienta (próba przed/po): dawna kotwica i zasięg E
S.GUI_KOMUNIKATU = "LasPotworyKomunikat"      -- ScreenGui dymku odmowy walki
S.GUI_KOMUNIKATU_PROTOTYPU = "TestWalki2Komunikat" -- ogólny dymek odmowy z KlientWalki2 — w lesie zastępujemy go własnym
S.KOMUNIKAT_S = 3
S.KOMUNIKATY_ODMOWY = {
	zly_wybor = "That monster is busy right now — try again in a moment or pick another",
	za_daleko = "Get closer to the monster and press E",
	walka_trwa = "The previous fight is still going — try again in a moment",
	walka_trwa_lokalnie = "The previous fight is still going — try again in a moment",
	za_szybko = "Too fast — try again in a moment",
	brak_postaci = "Wait a moment — your character cannot fight right now",
	blad_silnika = "The fight did not start — try again",
	odpoczynek = "The previous fight is still going — next one in %d s", -- D-107: tylko po przerwanym pokazie (ochrona przed podwójnym startem)
	brak_odtwarzacza = "Fight unavailable — the fight player did not load",
	-- auto-walka (D-287): odmowy serwera dla walki z serii AUTO (powód "auto_<kod>" z src/server/AutoWalka.server)
	auto_wylaczona = "AUTO is off",
	auto_straznik = "AUTO never fights the Guardian — fight it yourself",
	auto_nowy_gatunek = "Win 5 fights with this monster yourself to AUTO it",
	auto_koniec_serii = "AUTO series done",
	auto_pelny_plecak = "Your ingredient bag is full",
	auto_niedostepna = "AUTO is not available right now",
	-- 13.12.2026 (OdtwarzaczWalki2): serwer nie odpowiedział na prośbę o walkę w czasie LIMIT_ODPOWIEDZI
	brak_odpowiedzi = "The server didn't answer, try again in a moment",
	-- D-321: próg poziomu przed Strażnikiem (klient zwykle pokaże PROG_KOMUNIKAT z liczbami, to jest odmowa serwera)
	poziom_straznika = "The Guardian is too strong for you — level up first",
}

-- Próg poziomu przed Strażnikiem (D-321, 22.12.2026, pytanie 253 wariant a): na Strażnika krainy wchodzi się od podanego
-- poziomu, żeby krainy nie dało się przebiec w kilkanaście minut. Kto pokonał go wcześniej, walczy dalej bez progu.
-- JEDNO miejsce na liczby. Wyłączenie wszędzie: PROG_WLACZONY = false; w jednej krainie: poziom = 0 albo atrybut
-- kontenera Stale_PROG_STRAZNIKA = 0.
S.PROG_WLACZONY = true
S.PROG_KRAIN = {
	LasPasGra = { poziom = 7, pokonany = "PokonalStraznikaLasu" },
	BagnoPasGra = { poziom = 20, pokonany = "PokonalStraznikaBagna" },
	DzunglaPasGra = { poziom = 40, pokonany = "PokonalStraznikaDzungli" },
	PustyniaPasGra = { poziom = 55, pokonany = "PokonalStraznikaPustyni" },
	GoryPasGra = { poziom = 75, pokonany = "PokonalStraznikaGor" }, -- 23.12.2026: Strażnik LV 85 (ta sama różnica co w Pustyni)
}
S.PROG_PODPOWIEDZ = "Reach LV %d"
S.PROG_KOMUNIKAT = "Reach level %d to fight the Guardian — you are level %d"

-- Auto-walka (D-287, Karol 16.12.2026; agent Karola): serię trzyma src/server/AutoWalka.server.luau w atrybutach gracza,
-- ten pakiet tylko z niej korzysta — serwer potworów pyta ServerStorage/<AUTO_FOLDER>/Sprawdz przed walką z serii,
-- klient prowadzi postać do potwora i prosi o walkę z polem auto = true (bez pomijania, okno wyniku zamyka się samo).
S.AUTO_FOLDER = "AutoWalka"            -- ServerStorage/AutoWalka/Sprawdz (BindableFunction, tylko serwer)
S.ATRYBUT_AUTO = "AutoWalka"           -- atrybut gracza (serwer): seria trwa
S.ATRYBUT_AUTO_GATUNKI = "AutoGatunki" -- atrybut gracza (serwer): gatunki z ≥ 5 wygranymi, po przecinku
S.ATRYBUT_AUTO_WYMAGANE = "AutoWymagane" -- atrybut gracza (serwer, D-303 19.12): próg własnych wygranych; 0 = każdy gatunek
S.ATRYBUT_AUTO_PELNE = "AutoPelne"     -- atrybut gracza (serwer): gatunki, których składnik ma już limit
S.ATRYBUT_AUTO_KONIEC = "AutoKoniecKlienta" -- lokalny atrybut gracza: „powód#czas” — przycisk AUTO wysyła „stop”
S.AUTO_ZASIEG = 90                     -- studs: cel serii szukany w tym promieniu od postaci
S.AUTO_DOJSCIE_S = 7                   -- s: tyle postać idzie do celu, potem inny cel
S.AUTO_POMIN_S = 8                     -- s: cel, do którego nie doszła albo który odmówił, czeka tyle
S.AUTO_BEZ_CELU_S = 12                 -- s bez żadnego celu (z zapasem na odrodzenie) = koniec serii
S.AUTO_ZAMKNIJ_WYNIK_S = 1.2           -- s: okno wyniku walki z serii zamyka się samo
S.AUTO_CO = 0.25                       -- s między krokami serii u klienta

-- Poradnik (agent Karola, 2.01.2027, zadanie: poradnik v3, pytanie 307): w dwóch walkach poradnika serwer liczy kilka
-- przebiegów tej samej walki i gra ten, który gracz wygrywa z zapasem życia, o długości najbliższej `czas` sekund.
-- Pierwsza walka jest spokojna, druga krótka. Jeden rzut dawał często drugą walkę dłuższą od pierwszej (premia
-- początkującego kończy się z pierwszą bronią), choć król mówi, że nowa broń bije mocniej. Statystyki, ciosy i łup bez
-- zmian, wybierany jest tylko przebieg. Strażnik, AUTO i wszystko poza tymi krokami: jeden rzut jak dotąd.
-- Symulacja 2.01 (3 klasy × 150 walk): 18 s i 11 tur, potem 10 s i 5 tur, średnio ponad 80% życia na koniec w obu.
S.ATRYBUT_PORADNIKA = "PoradnikTrwa"   -- atrybuty gracza od swiat/poradnik; klucz niżej = krok poradnika
S.ATRYBUT_KROKU_PORADNIKA = "PoradnikKrok"
S.WALKI_PORADNIKA = {
	slime = { proby = 12, czas = 18, zycie = 0.6 },
	slime2 = { proby = 12, czas = 0, zycie = 0.6 },
}

------------------------------------------------------------------ nadpisania z atrybutów kontenera
-- Atrybut kontenera „Stale_<NAZWA>” (ustawia zbuduj.py drugiego kontenera) zastępuje istniejącą stałą tego samego
-- typu: napis, liczbę albo wartość logiczną; listę napisów (np. SZABLONY) podaje się jako napis z przecinkami.
-- Inne typy i nieznane nazwy są pomijane z ostrzeżeniem. Bez atrybutów (stary las) nic się nie zmienia.
local kontenerStalych = script.Parent and script.Parent.Parent
local progKrainy = kontenerStalych and S.PROG_KRAIN[kontenerStalych.Name]
S.PROG_STRAZNIKA = if progKrainy then progKrainy.poziom else 0
if kontenerStalych then
	for nazwa, stara in S do
		local nowa = kontenerStalych:GetAttribute("Stale_" .. nazwa)
		if nowa ~= nil then
			if type(stara) == "table" and type(stara[1]) == "string" and type(nowa) == "string" then
				local lista = {}
				for _, kawalek in string.split(nowa, ",") do
					local x = string.match(kawalek, "^%s*(.-)%s*$")
					if x and x ~= "" then
						table.insert(lista, x)
					end
				end
				S[nazwa] = lista
			elseif type(stara) == type(nowa) and type(stara) ~= "table" then
				S[nazwa] = nowa
			else
				warn("[Stale] atrybut Stale_" .. nazwa .. " ma typ " .. type(nowa) .. ", a stała " .. type(stara) .. " — pomijam")
			end
		end
	end
end

-- D-321: brakujący poziom gracza przed Strażnikiem tej krainy → wymagany poziom; nil = wolno walczyć. Ta sama reguła
-- u serwera (rozstrzyga) i u klienta (napis przy podpowiedzi E). Bohater wzorcowy (próby) i walka bez stanu gracza: bez progu.
function S.brakPoziomu(gracz: Player): number?
	local prog = S.PROG_STRAZNIKA
	if S.PROG_WLACZONY ~= true or prog <= 0 or not progKrainy then
		return nil
	end
	if kontenerStalych:GetAttribute(S.ATRYBUT_TESTU_BOHATERA) == true or gracz:GetAttribute(progKrainy.pokonany) == true then
		return nil
	end
	local poziom = gracz:GetAttribute("Level")
	if type(poziom) ~= "number" or poziom >= prog then
		return nil
	end
	return prog
end

return S
