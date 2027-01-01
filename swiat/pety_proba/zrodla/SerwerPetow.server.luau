--[[
	SerwerPetow — jajka i pety na próbę (Script, RunContext = Server, w kontenerze Workspace/PetyProba; budowa:
	swiat/pety_proba/zbuduj.py; status: propozycja, opis w swiat/pety_proba/PROJEKT.md).

	Decyduje WYŁĄCZNIE serwer (klient nie losuje i nie podaje ceny):
		1. Zakup jajka (D.jajka: las, Bagno, Dżungla) — od 26.11.2026 TYLKO przy nowych jajkach ze scenką Pawła
		   (src/server/JajkoKorowe.server.luau sprawdza, że gracz stoi przy jajku, i woła haczyk
		   Sygnaly/SterowanieSerwera("kup", gracz, id, { bezPokazu = true })); starych inkubatorów z własnym E nie ma.
		   kup(gracz, jajko): blokada (D.wyklucie.blokada_s) USTAWIONA PRZED wywołaniem stanu gracza — drugi zakup
		   w tym czasie dostaje odmowę „trwa wyklucie” (scenka zdejmuje ją haczykiem „zwolnij”);
		   cena = LogikaPetow.cena(…) — od 17.11 stała dla każdego jajka (decyzja Karola; licznik kupionych z profilu
		   liczy się tylko w trybie „rosnaca”, osobny albo wspólny — D.licznik_ceny);
		   pet = LogikaPetow.losuj(Random:NextNumber(), n) z jawnych szans; od 20.12.2026 (D-309) z UKRYTĄ litością na
		   legendarnego peta: n = otwarcia tego jajka od ostatniego legendarnego z niego (osobno dla każdego jajka,
		   pakiet zapisu PetyProba → litosc, zapisywany przy każdym otwarciu; gracz go nie widzi); Złoto i pet — JEDNYM wywołaniem
		   Workspace/StanGracza/Sygnaly/Pety("kup") (właściciel stanu gracza: wydatek + kopia peta bez przerwy);
		   za mało Złota → odmowa z kwotą, której brakuje; potem "wyklucie" do klienta (animację gra klient).
		2. Zdalne/ZdarzeniaPetow od klienta: "lista" (pety gracza do zagrody), "wybierz", id (aktywny pet — tylko
		   posiadany i tylko przy zagrodzie), "odstaw", "czekaj", tak/nie (pet znika na czas walki, przelotu, chmur
		   i mini-gry — atrybut gracza widzą inni klienci). Każde zdarzenie najwyżej co D.limity.odstep_zdarzen_s.
		3. Zapasowe E przy tablicy zagrody (Zagroda/"E wybor") — włączone tylko, gdy nie ma Workspace/MiasteczkoBazarGra
		   (wtedy E opiekunki nie istnieje); otwiera okno wyboru u klienta.
		4. Skill aktywnego peta (D-101) → StanGracza/Sygnaly/Modyfikatory("ustaw", gracz, "pety", LogikaPetow.modPeta):
		   przy wejściu gracza, po zakupie, wyborze i odstawieniu ("usun"). Stan gracza składa go z innymi źródłami
		   w bohatera walki (procent statystyk → pole silnika pet, pasywki żywiołu → premie) i w premię do łupu.
		5. Zagroda daje Rybki (25.11.2026, sesja główna, propozycja — LICZBY ROBOCZE w ustawienia.json → zagroda):
		   co D.zagroda.tik_s serwer liczy pety STOJĄCE w zagrodzie (LogikaPetow.stanZagrody: posiadane, bez aktywnego
		   — on daje skill — i bez petów na wyprawie; wybór gracza albo najrzadsze; najwyżej tyle, ile miejsc ma poziom
		   zagrody) i dopisuje całe Rybki przez StanGracza/Sygnaly/Pety("przychod") — tylko graczom w grze, bez
		   zaległości (dt przycięte do tik_maks_s, przychodu offline nie ma); klient dostaje "zagroda_plus", ile (napis).
		   Miejsca 2 → 4 → 6 → 8: "ulepsz_zagrode" od klienta (przy zagrodzie) → Sygnaly/WydajZloto (cel
		   D.zagroda.cel_ulepszenia — licznik wydatków na ten cel w profilu JEST poziomem, zakup i poziom w jednym
		   wywołaniu). Wybór petów do zagrody ("zagroda_dodaj" / "zagroda_zdejmij", id; "zagroda_auto" = najrzadsze)
		   żyje w profilu przez Sygnaly/DanePakietu (pakiet D.zagroda.pakiet_danych, pole zagroda = lista id).
		6. Sprzedaż petów (26.11.2026, propozycja): Zdalne/SprzedajPety (RemoteFunction, okno Pets) albo haczyk
		   "sprzedaj" → sprzedaj(gracz, lista): lista = { id | { pet = id, ile = n } }; decyzja LogikaPetow.sprzedaz
		   (posiadane kopie, nie ostatnia kopia peta za graczem ani peta stojącego w zagrodzie, nie ostatni pet, suma do
		   D.sprzedaz.maks_kwoty), cena kopii z danych (D.pety[].sprzedaz), kopie i Rybki JEDNYM wywołaniem
		   StanGracza/Sygnaly/Pety("sprzedaj"); najwyżej raz na D.sprzedaz.odstep_s na gracza, jedna sprzedaż naraz.
		   Odpowiedź: { ok, powod, tekst (EN, HUD), tekst_pl, suma, sztuk, zloto, wyniki = { { pet, ile, ok, powod,
		   cena, tekst, tekst_pl } } }.
		8. D-286 (16.12.2026, Karol): łączenie w gwiazdki — polacz(gracz, pet): LogikaPetow.polaczenie (trzy kopie →
		   +1 gwiazdka gatunku, najwyżej D.zagroda.gwiazdki.maks), kopie zabiera StanGracza/Sygnaly/Pety("polacz"),
		   od D-292 (16.12 wieczór) razem z ceną w Rybkach (pet.cena_laczenia; brak Rybek → powod "za_malo_rybek"),
		   gwiazdki żyją w pakiecie zapisu (DanePakietu PetyProba, pole gwiazdki) i mnożą Rybki z zagrody. Dochód poza
		   grą — dochodPozaGra(gracz) kilka sekund po wczytaniu profilu: znacznik os.time() z pakietu (pole widziany,
		   zapisywany co D.zagroda.offline.zapis_co_s i przy wyjściu), LogikaPetow.offline (ułamek stawki zagrody, limit
		   godzin z węzłem drzewka SLEEPY PEN), Rybki przez Pety("przychod"), klient dostaje "offline", { ile, sek }.
		7. Drzewko umiejętności, zakładka PETS (D-276 C, 14.12.2026): EGG DEAL — cena każdego jajka po rabacie
		   (atrybut gracza D.drzewko.atrybut_rabatu = ST_EggDiscount, %; LogikaPetow.cenaZDrzewkiem), FISH FEAST —
		   Rybki/s zagrody z premią (D.drzewko.atrybut_premii_zagrody = ST_FishIncome, %; LogikaPetow.premiaZagrody).
		9. Drzewko PETS od 22.12.2026 (Karol: użyteczniejsze otwieranie jajek): LUCKY EGGS (ST_EggLuck) i LUCKY NEST
		   (ST_EggNest — co 8. / 6. / 5. jajko tylko Rare lub lepszy; licznik jaj wspólny dla wszystkich jajek, pakiet zapisu
		   PetyProba → gniazdo) zmieniają szanse w kup() (LogikaPetow.szanseJajka), TWIN YOLK (ST_EggTwin) dokłada darmowego
		   drugiego peta (StanGracza/Sygnaly/Pety("dodaj")), PET BOND (ST_PetBond) wzmacnia premie petów, MERGE DEAL
		   (ST_MergeDeal) obniża cenę łączenia. Drużyna z okna Pets (miejsca 2 i 3) żyje w tym samym pakiecie (druzyna).
	Stan petów żyje w profilu StanGracza (jeden właściciel, pod przyszły zapis). Bez StanGracza: zakup odmawia
	z komunikatem, zagroda pokazuje „brak”, żadnych błędów. Atrybuty gracza tego pakietu: dla każdego jajka
	jajko.atrybuty.cena (cena następnego jajka — napis przy E i wskazówki celu) i jajko.atrybuty.kupione (ile takich
	jajek gracz kupił — wskazówka „stać cię na pierwsze jajko biomu”), oraz D.atrybuty_gracza.czeka.
	Haczyk (scenka jajka, okno Pets i testy): Sygnaly/SterowanieSerwera ("kup", gracz?, jajko, r? | { r?, bezPokazu?, blizniak? })
	| ("zwolnij", gracz?) | ("stan", gracz?) | ("sprzedaj", gracz?, lista, bezLimitu?)
	| ("wybierz", gracz?, pet, bezZasiegu?) | ("odstaw", gracz?, bezZasiegu?) | ("zgodnosc") | ("zagroda", gracz?) | ("nalicz", gracz?)
	| ("ulepsz", gracz?) | ("zagroda_zmien", gracz?, pet, tak) | ("zagroda_auto", gracz?) — bez sprawdzania zasięgu.
	| ("polacz", gracz?, pet) | ("offline", gracz?, { widziany = os.time() próby }) — D-286 (łączenie, dochód poza grą).
	| ("szanse", gracz?, jajko) — szanse następnego jajka gracza z drzewkiem, do pokazania na karcie jajka: { szanse,
	  szczescie = %, gniazdo = { za, co }?, blizniak = % }
	| ("druzyna", gracz?, lista?) — pety z miejsc 2 i 3 w zapisie: { wczytany, pety }; z listą — zapisuje.
	| ("litosc", gracz?, { [id jajka] = n }?) — D-309, tylko próby (w wydaniu wycięte): odczyt / ustawienie licznika litości.
	| ("premium_losuj", gracz, idJajka, ile) → { ok, wyniki = { { pet, nazwa, rzadkosc, rzadkoscNazwa, kolor, skill } } } —
	  D-332 (Paweł 24.12.2026): losowanie jajek za Robuxy (D.jajkaPremium), same jawne szanse; nic nie zapisuje
	| ("premium_daj", gracz, { id petów }) → { ok, dane = { { pet, nowy, kopie } }, reszta = { id nieprzyjętych } } — pety
	  z zakupu do magazynu gracza. Oba woła tylko src/server/SklepRobux przy paragonie (jajka nie kupi się za Rybki).
	Działa tylko w Roblox Studio: poza Studio usuwa cały kontener, jak pozostałe prototypy.
]]
if not game:GetService("RunService"):IsStudio() then
	script.Parent:Destroy()
	return
end

local Players = game:GetService("Players")

local kontener = script.Parent
local moduly = kontener:WaitForChild("Moduly")
local D = require(moduly:WaitForChild("DanePetow"))
local L = require(moduly:WaitForChild("LogikaPetow"))
local zdarzenia: RemoteEvent = kontener:WaitForChild("Zdalne"):WaitForChild("ZdarzeniaPetow")
local sterowanie: BindableFunction = kontener:WaitForChild("Sygnaly"):WaitForChild("SterowanieSerwera")

local P = D.prefiks
local S = D.stan_gracza
local AG = D.atrybuty_gracza
local los = Random.new()

local function dolicz(nazwa: string)
	kontener:SetAttribute(nazwa, (kontener:GetAttribute(nazwa) or 0) + 1)
end

kontener:SetAttribute("SerwerPetowGotowy", false)
for _, n in { "LicznikZakupow", "LicznikOdmow", "LicznikWyborow", "LicznikModyfikatorow", "LicznikPrzychodow",
	"LicznikUlepszen", "LicznikZmianZagrody", "LicznikSprzedazy", "LicznikOdmowSprzedazy", "LicznikPolaczen", "LicznikOffline",
	"LicznikBlizniakow", "LicznikPetowPremium" } do
	kontener:SetAttribute(n, 0)
end

local function zgodnosc(): string
	local ok, n, bledy = L.sprawdzPrzypadki(D)
	local tekst
	if ok then
		tekst = string.format("OK %d/%d", n, n)
	else
		tekst = string.format("BŁĄD %d/%d: %s", n - #bledy, n, tostring(bledy[1]))
		warn(P .. "zgodność logiki: " .. tostring(bledy[1]))
	end
	kontener:SetAttribute("ZgodnoscLogikiPetow", tekst)
	return tekst
end
zgodnosc()

local function teraz(): number
	return workspace:GetServerTimeNow()
end

local function graczOk(gracz: any): boolean
	return typeof(gracz) == "Instance" and gracz:IsA("Player") and gracz.Parent == Players
end

------------------------------------------------------------------ stan gracza (Workspace/StanGracza — tylko przez sygnał)
local function sygnalStanu(nazwa: string): BindableFunction?
	local k = workspace:FindFirstChild(S.kontener)
	if not k or k:GetAttribute("Wygenerowane") ~= true or k:GetAttribute(S.gotowy) ~= true then
		return nil
	end
	local s = k:FindFirstChild("Sygnaly")
	local f = s and s:FindFirstChild(nazwa)
	if f and f:IsA("BindableFunction") then
		return f
	end
	return nil
end

local function sygnalPetow(): BindableFunction?
	return sygnalStanu(S.sygnal_petow)
end

-- jedno wywołanie innego sygnału stanu gracza (WydajZloto, DanePakietu) → wynik albo nil
local function wolajSygnal(nazwa: string, a: any, b: any, c: any, d: any): any
	local f = sygnalStanu(nazwa)
	if not f then
		return nil
	end
	local ok, w = pcall(function()
		if d ~= nil then
			return f:Invoke(a, b, c, d)
		end
		return f:Invoke(a, b, c)
	end)
	if not ok then
		warn(P .. "StanGracza/" .. nazwa .. ": " .. tostring(w))
		return nil
	end
	return w
end

-- skill aktywnego peta (D-101) jako modyfikator bohatera: StanGracza/Sygnaly/Modyfikatory, źródło "pety" — procent
-- statystyk, premia do łupu, pasywki żywiołu. Pierwsze "ustaw" / "usun" przejmuje źródło w stanie gracza: od tej chwili
-- dawna premia z Pety("kup"/"aktywny") się nie liczy (bez podwójnej premii). Bez sygnału (starszy stan gracza) — nic:
-- premia do łupu idzie wtedy jak dawniej, przez Pety.
local function ustawModyfikator(gracz: Player, pet: string?)
	local f = sygnalStanu(S.sygnal_modyfikatorow)
	if not f or not graczOk(gracz) then
		return nil
	end
	local wiez = gracz:GetAttribute(D.drzewko.atrybut_wiezi) -- PET BOND z drzewka (Karol 22.12)
	local mod = if pet then L.modPeta(D, pet, wiez) else nil
	local ok, w = pcall(function()
		if mod then
			return f:Invoke("ustaw", gracz, S.zrodlo_modyfikatora, mod)
		end
		return f:Invoke("usun", gracz, S.zrodlo_modyfikatora)
	end)
	if ok and type(w) == "table" and w.ok then
		dolicz("LicznikModyfikatorow")
		kontener:SetAttribute("OstatniModyfikator", string.format("%s:%s", gracz.Name, tostring(if mod then pet else "brak")))
		return w
	end
	warn(P .. "StanGracza/Modyfikatory: " .. tostring(if ok and type(w) == "table" then w.powod else w))
	return nil
end

local function wolajPety(polecenie: string, gracz: Player, info: any)
	local f = sygnalPetow()
	if not f then
		return nil
	end
	local ok, w = pcall(function()
		return f:Invoke(polecenie, gracz, info)
	end)
	if ok and type(w) == "table" then
		return w
	end
	if not ok then
		warn(P .. "StanGracza/Pety " .. polecenie .. ": " .. tostring(w))
	end
	return nil
end

local function wydatki(st)
	return if st and type(st.wydatki) == "table" then st.wydatki else {}
end

-- węzły PETS drzewka umiejętności (D-276 C, 14.12.2026): src/server/SkillTree.server.luau publikuje sumy poziomów jako
-- atrybuty gracza ST_<stat> — EGG DEAL (D.drzewko.atrybut_rabatu, % taniej) i FISH FEAST (atrybut_premii_zagrody,
-- % więcej Rybek z zagrody). Brak atrybutu = 0.
local function zDrzewka(gracz: Player, atrybut: string): number
	local v = gracz:GetAttribute(atrybut)
	return if type(v) == "number" then v else 0
end

-- cena jajka dla gracza: cena z danych (L.cena) po rabacie EGG DEAL
local function cenaJajka(gracz: Player, j, wyd): number
	return L.cenaZDrzewkiem(D, L.cena(D, j, L.kupione(D, j, wyd)), zDrzewka(gracz, D.drzewko.atrybut_rabatu))
end

-- atrybuty każdego jajka: cena następnego (licznik osobny albo wspólny, po rabacie z drzewka) i ile takich jajek gracz kupił
local function ustawCeny(gracz: Player, wyd)
	for _, j in D.jajka do
		gracz:SetAttribute(j.atrybuty.cena, cenaJajka(gracz, j, wyd))
		gracz:SetAttribute(j.atrybuty.kupione, L.kupione(D, j, wyd, "osobny"))
	end
end


------------------------------------------------------------------ kupno i wyklucie
local zajety: { [Player]: number } = {}
-- D-309 (Karol 20.12.2026, „bez widocznego licznika”): ukryta litość na legendarnego peta — licznik otwarć każdego
-- jajka od ostatniego legendarnego z niego ({ [id jajka] = n }, pakiet zapisu PetyProba, pole litosc; stare zapisy bez
-- pola = 0). Pakiet czytają i zapisują wczytajWybor / zapiszPakiet niżej (przy zagrodzie) — kup() woła je wcześniej.
local wczytanyWybor: { [Player]: boolean } = {}
local litoscG: { [Player]: any } = {}
local gniazdoG: { [Player]: number } = {} -- LUCKY NEST (Karol 22.12): jajka od ostatniego pewnego; pakiet, pole gniazdo
local druzynaG: { [Player]: any } = {} -- pety z miejsc 2 i 3 okna Pets (Karol 22.12); pakiet, pole druzyna
local wczytajWybor, zapiszPakiet

local function odmowa(gracz: Player, powod: string, tekst: string)
	dolicz("LicznikOdmow")
	kontener:SetAttribute("OstatniaOdmowa", powod)
	zdarzenia:FireClient(gracz, "odmowa", tekst, powod)
	return { ok = false, powod = powod, tekst = tekst }
end

local function polozenie(gracz: Player): Vector3?
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	return if hrp and hrp:IsA("BasePart") then hrp.Position else nil
end

-- bezPokazu: zakup ze scenki jajka w świecie (src/server/JajkoKorowe.server.luau, 26.11.2026) — klient nie gra
-- żadnej animacji, a napis „Wykluł się…” pokazuje dopiero, gdy scenka odsłoni peta (Sygnaly/PokazWyklucia u klienta)
-- zBlizniakiem (Karol 22.12): wolno dołożyć darmowego peta z TWIN YOLK (scenka i magazyn mają na niego miejsce)
local function kup(gracz: any, idJajka: any, wymuszoneR: any, bezPokazu: boolean?, zBlizniakiem: any)
	if not graczOk(gracz) then
		return { ok = false, powod = "zly_gracz" }
	end
	local t = teraz()
	local d = L.decyzja(D, { stan_gracza = sygnalPetow() ~= nil, jajko = idJajka,
		zajety = zajety[gracz] ~= nil and t < zajety[gracz] })
	if not d.ok then
		return odmowa(gracz, d.powod, d.tekst)
	end
	local j = L.jajko(D, idJajka)
	zajety[gracz] = t + D.wyklucie.blokada_s -- przed wywołaniem: drugi E w tym czasie dostaje „trwa wyklucie”
	local st = wolajPety("stan", gracz)
	if not st or not st.ok then
		zajety[gracz] = nil
		return odmowa(gracz, "brak_stanu", D.teksty.brak_stanu)
	end
	local wyd = wydatki(st)
	local cena = cenaJajka(gracz, j, wyd)
	local r = if type(wymuszoneR) == "number" and wymuszoneR >= 0 and wymuszoneR < 1 then wymuszoneR else los:NextNumber()
	-- D-309: losowanie z ukrytym licznikiem litości tego jajka (każde jajko z Double / Triple Hatch to osobne kup())
	if not wczytanyWybor[gracz] then
		wczytajWybor(gracz)
	end
	local li = litoscG[gracz] or {}
	local n = li[j.id] or 0
	-- Karol 22.12: LUCKY EGGS i LUCKY NEST z drzewka
	local DR = D.drzewko
	local szczescie = zDrzewka(gracz, DR.atrybut_szczescia)
	local poziomGniazda = zDrzewka(gracz, DR.atrybut_gniazda)
	local wGniezdzie = gniazdoG[gracz] or 0
	local pet = L.losuj(D, j, r, n, szczescie, L.jajkoPewne(D, wGniezdzie, poziomGniazda))
	local w = wolajPety("kup", gracz, { ile = cena, zrodlo = D.kontener, cel = j.id, pet = pet,
		premia = L.premiaPeta(D, pet) })
	if not w or not w.ok then
		zajety[gracz] = nil
		if w and w.powod == "za_malo" then
			return odmowa(gracz, "za_malo", L.tekstBraku(D, w.brakuje, w.zloto, cena))
		end
		return odmowa(gracz, if w then tostring(w.powod) else "brak_stanu", if w then D.teksty.blad else D.teksty.brak_stanu)
	end
	local poLitosci = L.licznikPo(D, j, n, pet)
	li[j.id] = if poLitosci > 0 then poLitosci else nil
	litoscG[gracz] = li
	gniazdoG[gracz] = L.gniazdoPo(D, wGniezdzie, poziomGniazda)
	zapiszPakiet(gracz, true)
	-- TWIN YOLK: darmowy drugi pet z tego samego jajka (ze szczęściem, ale bez pewnego jajka i bez liczników)
	local blizniak: any = nil
	if zBlizniakiem == true and L.blizniak(D, los:NextNumber(), zDrzewka(gracz, DR.atrybut_blizniaka)) then
		local drugiPet = L.losuj(D, j, los:NextNumber(), nil, szczescie)
		local wb = wolajPety("dodaj", gracz, { pet = drugiPet, zrodlo = D.kontener, cel = j.id })
		if wb and wb.ok then
			blizniak = { pet = drugiPet, nowy = wb.nowy == true, kopie = wb.kopie }
			dolicz("LicznikBlizniakow")
			if drugiPet == pet then
				w.kopie = wb.kopie
			end
		elseif wb and wb.powod ~= "limit_petow" then
			warn(P .. "StanGracza/Pety dodaj odmówił: " .. tostring(wb.powod))
		end
	end
	local poZakupie = {}
	for k, v in wyd do
		poZakupie[k] = v
	end
	poZakupie[j.id] = if type(w.licznik) == "number" then w.licznik else L.kupione(D, j, wyd, "osobny") + 1
	ustawCeny(gracz, poZakupie)
	local nastepna = cenaJajka(gracz, j, poZakupie)
	local info = { jajko = j.id, pet = pet, nowy = w.nowy == true, kopie = w.kopie, aktywny = w.aktywny, cena = cena,
		nastepna = nastepna, zloto = w.zloto, bezPokazu = bezPokazu == true, blizniak = blizniak }
	zdarzenia:FireClient(gracz, "wyklucie", info)
	ustawModyfikator(gracz, if type(w.aktywny) == "string" then w.aktywny else nil)
	dolicz("LicznikZakupow")
	kontener:SetAttribute("OstatniZakup", string.format("%s:%s:%s:%dz", gracz.Name, j.id, pet, cena))
	info.ok = true
	return info
end

------------------------------------------------------------------ zagroda: Rybki, miejsca, wybór (25.11.2026)
local wyborZagrody: { [Player]: any } = {} -- lista id (wybór gracza) albo nil (najrzadsze)
-- (wczytanyWybor i litoscG — wyżej, przy kupnie jajka; D-309)
-- D-286 (16.12.2026): pakiet zapisu PetyProba = { zagroda = wybór?, gwiazdki = { [id] = 1..maks }?, widziany = os.time()?,
-- litosc = { [id jajka] = n }? (D-309), gniazdo = n? (LUCKY NEST), druzyna = { id petów z miejsc 2 i 3 }? (Karol 22.12) }
local OF = D.zagroda.offline
local gwiazdkiG: { [Player]: any } = {} -- gwiazdki gatunków (łączenie)
local widzianyG: { [Player]: number } = {} -- znacznik obecności z zegara serwera (dochód poza grą)
local offlineZrobiony: { [Player]: boolean } = {} -- dochód poza grą policzony w tej sesji (potem znacznik co zapis_co_s)
local laczyTeraz: { [Player]: boolean } = {}
local offlinePlan: { [Player]: boolean } = {} -- wypłata poza grą zaplanowana po wczytaniu profilu
local OFFLINE_ZWLOKA_S = 4
local tikZagrody: { [Player]: number } = {}
local resztaZagrody: { [Player]: number } = {}
local zmianaZagrody: { [Player]: boolean } = {} -- blokada na czas ulepszenia (dwa kliknięcia naraz nie kupią dwa razy)
local ostrzezonyPrzychod = false

-- Pety zabrane na wyprawę nie stoją w zagrodzie i nie dają Rybek. Wypraw jeszcze nie ma (25.11.2026): tu wpiąć ich
-- stan — tabela { [id peta] = true } albo nil.
local function naWyprawie(_gracz: Player): any
	return nil
end

-- Karol 19.12 (zadanie: D-306 — VIP): karnet VIP (atrybut gracza Vip — nadaje go tylko serwer src/server/Przepustki)
-- daje jedno miejsce w zagrodzie więcej. Dane z +1 miejscem na każdym poziomie zagrody (dziś jeden poziom: 5 → 6);
-- wszystko, co liczy miejsca gracza (stan, wybór, ulepszenie), bierze dane przez dZagrody.
local ATR_VIP = "Vip"
local DVip = table.clone(D)
DVip.zagroda = table.clone(D.zagroda)
DVip.zagroda.poziomy = {}
for i, poz in D.zagroda.poziomy do
	local k = table.clone(poz)
	k.miejsc = poz.miejsc + 1
	DVip.zagroda.poziomy[i] = k
end
local function dZagrody(gracz: Player): any
	return if gracz:GetAttribute(ATR_VIP) == true then DVip else D
end

-- FISH FEAST (D-276 C): stawka zagrody z premią drzewka — z niej idzie naliczanie (tik) i napis „+N fish/min” w oknach
local function stanZagrody(gracz: Player, st)
	local z = L.stanZagrody(dZagrody(gracz), st.kopie, st.aktywny, wyborZagrody[gracz], st.wydatki, naWyprawie(gracz),
		gwiazdkiG[gracz]) -- Karol 19.12 (zadanie: D-306 — VIP): dZagrody zamiast D
	local premia = zDrzewka(gracz, D.drzewko.atrybut_premii_zagrody)
	if premia > 0 then
		z.stawka_s = L.premiaZagrody(D, z.stawka_s, premia)
		z.opis = L.opisPrzychodu(D, z.stawka_s)
	end
	return z
end

-- wybór gracza z profilu (Sygnaly/DanePakietu); bez sygnału (starszy stan gracza) — tylko w pamięci serwera
-- (funkcja zadeklarowana wyżej, przy kupnie jajka — D-309)
function wczytajWybor(gracz: Player)
	local v = wolajSygnal(S.sygnal_danych, "czytaj", gracz, D.zagroda.pakiet_danych)
	wyborZagrody[gracz] = if type(v) == "table" then L.czystyWybor(D, v.zagroda) else nil
	gwiazdkiG[gracz] = L.czysteGwiazdki(D, if type(v) == "table" then v.gwiazdki else nil)
	widzianyG[gracz] = if type(v) == "table" and type(v.widziany) == "number" then v.widziany else nil
	litoscG[gracz] = L.czystaLitosc(D, if type(v) == "table" then v.litosc else nil) -- D-309: stare zapisy bez pola = 0
	gniazdoG[gracz] = L.czysteGniazdo(D, if type(v) == "table" then v.gniazdo else nil)
	druzynaG[gracz] = L.czystaDruzyna(D, if type(v) == "table" then v.druzyna else nil)
	wczytanyWybor[gracz] = true
end

-- cały pakiet naraz (wybór zagrody, gwiazdki, znacznik obecności, licznik litości); przed wczytaniem profilu nic nie
-- zapisujemy — częściowy pakiet nadpisałby zapisane gwiazdki (funkcja zadeklarowana wyżej, przy kupnie jajka — D-309)
function zapiszPakiet(gracz: Player, cicho: boolean?)
	if not wczytanyWybor[gracz] or gracz:GetAttribute(S.atrybut_wczytania) == false then
		return -- profil się (prze)wczytuje: stan gracza i tak odmówi, pakiet zapisze się przy następnej zmianie
	end
	local t = {}
	if wyborZagrody[gracz] ~= nil then
		t.zagroda = wyborZagrody[gracz]
	end
	local gw = gwiazdkiG[gracz]
	if type(gw) == "table" and next(gw) ~= nil then
		t.gwiazdki = gw
	end
	if widzianyG[gracz] ~= nil then
		t.widziany = widzianyG[gracz]
	end
	local li = litoscG[gracz]
	if type(li) == "table" and next(li) ~= nil then
		t.litosc = li
	end
	if (gniazdoG[gracz] or 0) > 0 then
		t.gniazdo = gniazdoG[gracz]
	end
	if type(druzynaG[gracz]) == "table" and #druzynaG[gracz] > 0 then
		t.druzyna = druzynaG[gracz]
	end
	local r = wolajSygnal(S.sygnal_danych, "zapisz", gracz, D.zagroda.pakiet_danych, t)
	if not cicho and r ~= nil and (type(r) ~= "table" or not r.ok) then
		warn(P .. "DanePakietu zapisz: " .. tostring(if type(r) == "table" then r.powod else r))
	end
end

local function zapiszWybor(gracz: Player, w: any)
	wyborZagrody[gracz] = w
	zapiszPakiet(gracz)
end

-- 3.12.2026 (rozmowa z przewodnikiem 2.12: „najwyżej 5 petów”): licznik na tablicy zagrody „PETS n / 5” — ile petów
-- gracza stoi teraz w zagrodzie i ile ma ona miejsc; atrybuty gracza czyta KlientPetow (tablica_limitu)
local function licznikZagrody(gracz: Player, z)
	local TL = D.zagroda.tablica_limitu
	if type(TL) ~= "table" or type(z) ~= "table" or type(z.stoja) ~= "table" then
		return
	end
	if gracz:GetAttribute(TL.atrybut_w_zagrodzie) ~= #z.stoja then
		gracz:SetAttribute(TL.atrybut_w_zagrodzie, #z.stoja)
	end
	if gracz:GetAttribute(TL.atrybut_miejsc) ~= z.miejsc then
		gracz:SetAttribute(TL.atrybut_miejsc, z.miejsc)
	end
end

-- co D.zagroda.tik_s: Rybki za pety stojące w zagrodzie od poprzedniego razu (tylko gracz w grze, z wczytanym profilem)
local function naliczZagrode(gracz: Player, t: number)
	if not graczOk(gracz) or gracz:GetAttribute(S.atrybut_wczytania) == false or not wczytanyWybor[gracz] then
		tikZagrody[gracz] = nil
		return nil
	end
	local poprz = tikZagrody[gracz]
	tikZagrody[gracz] = t
	local st = wolajPety("stan", gracz)
	if not st or not st.ok then
		return nil
	end
	local z = stanZagrody(gracz, st)
	licznikZagrody(gracz, z)
	-- D-286: znacznik obecności dla dochodu poza grą — co OF.zapis_co_s, dopiero po policzeniu dochodu z tej przerwy
	local czas = os.time()
	if offlineZrobiony[gracz] and (widzianyG[gracz] == nil or czas - widzianyG[gracz] >= OF.zapis_co_s) then
		widzianyG[gracz] = czas
		zapiszPakiet(gracz)
	end
	if poprz == nil then
		return nil
	end
	local ile, reszta = L.tik(D, resztaZagrody[gracz] or 0, z.stawka_s, t - poprz)
	resztaZagrody[gracz] = reszta
	if ile < 1 then
		return 0
	end
	local w = wolajPety("przychod", gracz, { ile = ile, zrodlo = D.kontener, cel = D.zagroda.cel_przychodu })
	if w and w.ok then
		dolicz("LicznikPrzychodow")
		kontener:SetAttribute("OstatniPrzychod", string.format("%s:+%d:%d", gracz.Name, ile, #z.stoja))
		zdarzenia:FireClient(gracz, "zagroda_plus", ile)
		return ile
	end
	if not ostrzezonyPrzychod then
		ostrzezonyPrzychod = true
		warn(P .. "StanGracza/Pety przychod odmówił (" .. tostring(if w then w.powod else "brak sygnału")
			.. ") — zagroda nie daje Rybek; przebuduj stan gracza (swiat/stan_gracza/zbuduj.py --skrypty)")
	end
	return nil
end

local function tikWszystkich()
	local t = teraz()
	for _, g in Players:GetPlayers() do
		local ok, blad = pcall(naliczZagrode, g, t)
		if not ok then
			warn(P .. "zagroda: " .. tostring(blad))
		end
	end
	task.delay(D.zagroda.tik_s, tikWszystkich)
end
task.delay(D.zagroda.tik_s, tikWszystkich)

------------------------------------------------------------------ D-286: dochód poza grą (pytanie 207 a, Karol 16.12)
-- raz na wejście: znacznik `widziany` z pakietu (zegar serwera) → LogikaPetow.offline (ułamek stawki zagrody, limit
-- godzin z węzłem SLEEPY PEN). Najpierw nowy znacznik (drugie wczytanie profilu nie wypłaci drugi raz), potem Rybki
-- po OF.kwota_naraz przez StanGracza/Pety("przychod"). widzianyProby: tylko haczyk testowy (symulowana przerwa).
local function dochodPozaGra(gracz: Player, widzianyProby: number?)
	if not graczOk(gracz) or not wczytanyWybor[gracz] then
		return { ok = false, powod = "brak_stanu", ile = 0, sek = 0 }
	end
	if gracz:GetAttribute(S.atrybut_wczytania) == false then
		offlinePlan[gracz] = nil -- profil wczytuje się od nowa: zaplanuje to zProfilu po wczytaniu
		return { ok = false, powod = "wczytywanie", ile = 0, sek = 0 }
	end
	if offlineZrobiony[gracz] and widzianyProby == nil then
		return { ok = false, powod = "juz", ile = 0, sek = 0 }
	end
	offlineZrobiony[gracz] = true
	local widz = if widzianyProby ~= nil then widzianyProby else widzianyG[gracz]
	local czas = os.time()
	widzianyG[gracz] = czas
	zapiszPakiet(gracz)
	local st = wolajPety("stan", gracz)
	if not st or not st.ok then
		return { ok = false, powod = "brak_stanu", ile = 0, sek = 0 }
	end
	local z = stanZagrody(gracz, st)
	local maksH = L.limitOffline(D, zDrzewka(gracz, D.drzewko.atrybut_offline))
	local ile, sek = L.offline(D, widz, czas, z.stawka_s, maksH)
	local wyplacone = 0
	while wyplacone < ile do
		local n = math.min(ile - wyplacone, OF.kwota_naraz)
		local w = wolajPety("przychod", gracz, { ile = n, zrodlo = D.kontener, cel = OF.cel })
		if not w or not w.ok then
			warn(P .. "dochód poza grą: StanGracza/Pety przychod odmówił (" .. tostring(if w then w.powod else "brak sygnału") .. ")")
			break
		end
		wyplacone += n
	end
	if wyplacone > 0 then
		dolicz("LicznikOffline")
		-- 22.12.2026 (Paweł): po dłuższej przerwie zamiast napisu okno raportu (src/client/RaportZagrodyClient) — dane
		-- w atrybucie gracza, bo skrypt okna może wystartować po tym zdarzeniu
		local przerwa = czas - (if widz then widz else czas)
		local okno = przerwa >= OF.okno_od_s
		if okno then
			local pety = {}
			for i, n in L.podzialOffline(D, z.stoja, gwiazdkiG[gracz], wyplacone) do
				local id = z.stoja[i]
				local p = L.pet(D, id)
				pety[i] = string.format("%s,%s,%d,%d", id, if p then p.rzadkosc else "", (gwiazdkiG[gracz] or {})[id] or 0, n)
			end
			-- znacznik czasu | wypłata | przerwa s | limit h | 1 = limit można jeszcze podnieść | pet,rzadkość,gwiazdki,Rybki;…
			gracz:SetAttribute("RaportZagrody", string.format("%d|%d|%d|%s|%d|%s", czas, wyplacone, przerwa, tostring(maksH),
				if maksH < OF.maks_h_drzewko then 1 else 0, table.concat(pety, ";")))
		end
		zdarzenia:FireClient(gracz, "offline", wyplacone, sek, okno)
	end
	return { ok = true, ile = wyplacone, sek = sek, maks_h = maksH, stawka_s = z.stawka_s }
end

------------------------------------------------------------------ zagroda: lista, wybór, odstawienie
local function przyZagrodzie(gracz: Player): boolean
	local p = polozenie(gracz)
	if not p then
		return false
	end
	local e = D.polozenia.zagroda_e
	local dx, dz = p.X - e[1], p.Z - e[3]
	return dx * dx + dz * dz <= D.zagroda.zasieg_wyboru * D.zagroda.zasieg_wyboru
end

local function wyslijListe(gracz: Player)
	local st = wolajPety("stan", gracz)
	if not st or not st.ok then
		zdarzenia:FireClient(gracz, "lista", { brak = true, tekst = D.teksty.brak_stanu })
		return
	end
	local z = stanZagrody(gracz, st)
	licznikZagrody(gracz, z)
	local wiersze = L.wierszeZagrody(D, st.kopie, st.aktywny)
	local gw = gwiazdkiG[gracz] or {}
	for _, w in wiersze do -- D-286: gwiazdki gatunku mnożą Rybki z zagrody
		local n = gw[w.pet]
		if n then
			w.gwiazdki = n
			w.rybki_s = w.rybki_s * L.mnoznikGwiazdek(D, n)
			w.rybki = L.rybkiTekst(w.rybki_s)
		end
	end
	zdarzenia:FireClient(gracz, "lista", { wiersze = wiersze, aktywny = st.aktywny, zagroda = z })
end

local function wybierz(gracz: Player, pet: any, bezZasiegu: boolean?)
	if type(pet) ~= "string" or #pet > D.limity.dlugosc_id or L.pet(D, pet) == nil then
		return odmowa(gracz, "nie_masz", D.teksty.nie_masz)
	end
	if not bezZasiegu and not przyZagrodzie(gracz) then
		return odmowa(gracz, "za_daleko", D.teksty.za_daleko)
	end
	local przed = wolajPety("stan", gracz)
	local stary = if przed and przed.ok and type(przed.aktywny) == "string" then przed.aktywny else nil
	local w = wolajPety("aktywny", gracz, { pet = pet, premia = L.premiaPeta(D, pet) })
	if not w then
		return odmowa(gracz, "brak_stanu", D.teksty.brak_stanu)
	end
	if not w.ok then
		return odmowa(gracz, tostring(w.powod), D.teksty.nie_masz)
	end
	dolicz("LicznikWyborow")
	if wyborZagrody[gracz] ~= nil then -- wybór ręczny: nowy pet za graczem zwalnia miejsce w zagrodzie dla starego
		zapiszWybor(gracz, L.poWyborze(D, wyborZagrody[gracz], stary, pet))
	end
	ustawModyfikator(gracz, pet)
	zdarzenia:FireClient(gracz, "wybrany", pet)
	wyslijListe(gracz)
	return { ok = true, aktywny = pet }
end

-- bezZasiegu (10.12.2026): okno Pets w HUD odstawia peta z dowolnego miejsca (haczyk "odstaw"); E przy zagrodzie jak dotąd
local function odstaw(gracz: Player, bezZasiegu: boolean?)
	if not bezZasiegu and not przyZagrodzie(gracz) then
		return odmowa(gracz, "za_daleko", D.teksty.za_daleko)
	end
	local przed = wolajPety("stan", gracz)
	local stary = if przed and przed.ok and type(przed.aktywny) == "string" then przed.aktywny else nil
	local w = wolajPety("aktywny", gracz, { odstaw = true })
	if not w or not w.ok then
		return odmowa(gracz, "brak_stanu", D.teksty.brak_stanu)
	end
	if wyborZagrody[gracz] ~= nil then -- wybór ręczny: odstawiony pet wraca do zagrody (gdy jest miejsce)
		zapiszWybor(gracz, L.poOdstawieniu(D, wyborZagrody[gracz], stary))
	end
	ustawModyfikator(gracz, nil)
	zdarzenia:FireClient(gracz, "wybrany", nil)
	wyslijListe(gracz)
	return { ok = true }
end

-- „Do zagrody” / „Z zagrody” (tak = true / false): wybór ręczny od tego, co dziś stoi
local function zmienZagrode(gracz: Player, pet: any, tak: boolean, bezZasiegu: boolean?)
	if type(pet) ~= "string" or #pet > D.limity.dlugosc_id then
		return odmowa(gracz, "nie_masz", D.teksty.nie_masz)
	end
	if not bezZasiegu and not przyZagrodzie(gracz) then
		return odmowa(gracz, "za_daleko", D.teksty.za_daleko)
	end
	local st = wolajPety("stan", gracz)
	if not st or not st.ok or not wczytanyWybor[gracz] then
		return odmowa(gracz, "brak_stanu", D.teksty.brak_stanu)
	end
	local nowy, powod = L.zmienWybor(dZagrody(gracz), st.kopie, st.aktywny, wyborZagrody[gracz], st.wydatki,
		naWyprawie(gracz), pet, tak) -- Karol 19.12 (zadanie: D-306 — VIP): dZagrody zamiast D
	if powod == "ok" then
		zapiszWybor(gracz, nowy)
		dolicz("LicznikZmianZagrody")
	elseif powod ~= "juz" and powod ~= "nie_stoi" then
		local teksty = { nie_masz = D.teksty.nie_masz, aktywny = D.teksty.aktywny_nie_w_zagrodzie, pelna = D.teksty.pelna }
		return odmowa(gracz, powod, teksty[powod] or D.teksty.blad)
	end
	wyslijListe(gracz)
	return { ok = true, powod = powod, wybor = wyborZagrody[gracz] }
end

local function zagrodaAuto(gracz: Player, bezZasiegu: boolean?)
	if not bezZasiegu and not przyZagrodzie(gracz) then
		return odmowa(gracz, "za_daleko", D.teksty.za_daleko)
	end
	zapiszWybor(gracz, nil)
	dolicz("LicznikZmianZagrody")
	wyslijListe(gracz)
	return { ok = true }
end

-- więcej miejsc u opiekunki: cena z poziomu (licznik wydatków na cel ulepszenia), Rybki przez WydajZloto — ten sam
-- licznik jest poziomem, więc zakup i poziom zapisują się razem; za mało Rybek = odmowa z kwotą, nic nie zmienione
local function ulepszZagrode(gracz: Player, bezZasiegu: boolean?)
	if not bezZasiegu and not przyZagrodzie(gracz) then
		return odmowa(gracz, "za_daleko", D.teksty.za_daleko)
	end
	if zmianaZagrody[gracz] then
		return odmowa(gracz, "zajeta", D.teksty.zagroda_zajeta)
	end
	zmianaZagrody[gracz] = true -- przed pierwszym wywołaniem stanu: drugie kliknięcie w tym czasie dostaje odmowę
	local ok, w = pcall(function()
		local st = wolajPety("stan", gracz)
		if not st or not st.ok or not sygnalStanu(S.sygnal_wydatkow) then
			return odmowa(gracz, "brak_stanu", D.teksty.brak_stanu)
		end
		local poziom = L.poziomZagrody(D, st.wydatki)
		local cena = L.cenaUlepszenia(D, poziom)
		if cena == nil then
			-- Karol 19.12 (zadanie: D-306 — VIP): liczba miejsc z dZagrody (u VIP o jedno więcej)
			return odmowa(gracz, "max", string.format(D.teksty.ulepsz_max, L.miejscaZagrody(dZagrody(gracz), poziom)))
		end
		local r = wolajSygnal(S.sygnal_wydatkow, gracz, { ile = cena, zrodlo = D.kontener, cel = D.zagroda.cel_ulepszenia })
		if type(r) ~= "table" then
			return odmowa(gracz, "brak_stanu", D.teksty.brak_stanu)
		end
		if not r.ok then
			if r.powod == "za_malo" then
				return odmowa(gracz, "za_malo", L.tekstBrakuUlepszenia(D, r.brakuje, r.zloto, cena))
			end
			return odmowa(gracz, tostring(r.powod), D.teksty.blad)
		end
		local nowy = L.poziomZagrody(D, { [D.zagroda.cel_ulepszenia] = r.licznik })
		local miejsc = L.miejscaZagrody(dZagrody(gracz), nowy) -- Karol 19.12 (zadanie: D-306 — VIP)
		dolicz("LicznikUlepszen")
		kontener:SetAttribute("OstatnieUlepszenie", string.format("%s:%d:%d:%dz", gracz.Name, nowy, miejsc, cena))
		zdarzenia:FireClient(gracz, "zagroda_ulepszona", miejsc)
		return { ok = true, poziom = nowy, miejsc = miejsc, cena = cena, zloto = r.zloto }
	end)
	zmianaZagrody[gracz] = nil
	if not ok then
		warn(P .. "ulepszenie zagrody: " .. tostring(w))
		return odmowa(gracz, "blad", D.teksty.blad)
	end
	if w.ok then
		wyslijListe(gracz)
	end
	return w
end

------------------------------------------------------------------ sprzedaż petów (26.11.2026, propozycja)
local SP = D.sprzedaz
local sprzedajeTeraz: { [Player]: boolean } = {}
local ostatniaSprzedaz: { [Player]: number } = {}

local function tekstSprzedazy(powod: string, jezyk: string): string
	local t = SP.teksty[powod] or SP.teksty.blad
	return t[jezyk] or ""
end

local function odmowaSprzedazy(powod: string)
	dolicz("LicznikOdmowSprzedazy")
	kontener:SetAttribute("OstatniaOdmowaSprzedazy", powod)
	return { ok = false, powod = powod, tekst = tekstSprzedazy(powod, "en"), tekst_pl = tekstSprzedazy(powod, "pl"),
		suma = 0, sztuk = 0, wyniki = {} }
end

-- „3 pets for 120 fish” / „3 pety za 120 Rybek”
local function tekstSprzedanych(sztuk: number, suma: number): (string, string)
	local en = SP.formy_peta.en[if sztuk == 1 then 1 else 2]
	return string.format(SP.teksty.ok.en, string.format("%d %s", sztuk, en), string.format("%d %s", suma, SP.jednostka_en)),
		string.format(SP.teksty.ok.pl, string.format("%d %s", sztuk, L.forma(SP.formy_peta.pl, sztuk)),
			string.format("%d %s", suma, L.forma(SP.formy_rybek_pl, suma)))
end

local function sprzedaj(gracz: any, lista: any, bezLimitu: boolean?)
	if not graczOk(gracz) then
		return { ok = false, powod = "zly_gracz", wyniki = {}, suma = 0, sztuk = 0 }
	end
	local t = os.clock()
	if sprzedajeTeraz[gracz] then
		return odmowaSprzedazy("zajete")
	end
	if not bezLimitu and ostatniaSprzedaz[gracz] and t - ostatniaSprzedaz[gracz] < SP.odstep_s then
		return odmowaSprzedazy("za_szybko")
	end
	ostatniaSprzedaz[gracz] = t
	sprzedajeTeraz[gracz] = true -- przed pierwszym wywołaniem stanu: druga sprzedaż w tym czasie dostaje odmowę
	local ok, w = pcall(function()
		local st = wolajPety("stan", gracz)
		if not st or not st.ok or not wczytanyWybor[gracz] then
			return odmowaSprzedazy("brak_stanu")
		end
		local d = L.sprzedaz(D, st.kopie, st.aktywny, stanZagrody(gracz, st).stoja, lista)
		for _, r in d.wyniki do
			r.tekst, r.tekst_pl = tekstSprzedazy(r.powod, "en"), tekstSprzedazy(r.powod, "pl")
		end
		if not d.ok then
			local o = odmowaSprzedazy(d.powod)
			o.wyniki = d.wyniki
			return o
		end
		-- kopie i Rybki jednym wywołaniem właściciela stanu (sprawdza kopie i peta za graczem jeszcze raz)
		local r = wolajPety("sprzedaj", gracz, { pety = d.pozycje, ile = d.suma, zrodlo = D.kontener, cel = SP.cel })
		if not r or not r.ok then
			local powod = if r == nil then "brak_stanu" elseif r.powod == "nie_masz" or r.powod == "aktywny" then r.powod
				else "blad"
			if r and powod == "blad" then
				warn(P .. "StanGracza/Pety sprzedaj odmówił: " .. tostring(r.powod))
			end
			return odmowaSprzedazy(powod)
		end
		-- wybór ręczny zagrody bez petów, których gracz już nie ma; D-286: ich gwiazdki też znikają
		local zmiana = false
		local wyb = wyborZagrody[gracz]
		if wyb ~= nil and type(r.kopie) == "table" then
			local nowy = {}
			for _, id in wyb do
				if type(r.kopie[id]) == "number" and r.kopie[id] > 0 then
					table.insert(nowy, id)
				end
			end
			if #nowy ~= #wyb then
				wyborZagrody[gracz] = nowy
				zmiana = true
			end
		end
		if type(r.kopie) == "table" and gwiazdkiG[gracz] then
			local gw = gwiazdkiG[gracz]
			local zostaja = L.czysteGwiazdki(D, gw, r.kopie)
			for id in gw do
				if zostaja[id] == nil then
					zmiana = true
				end
			end
			gwiazdkiG[gracz] = zostaja
		end
		if zmiana then
			zapiszPakiet(gracz)
		end
		dolicz("LicznikSprzedazy")
		kontener:SetAttribute("OstatniaSprzedaz", string.format("%s:%d:%dz", gracz.Name, d.sztuk, d.suma))
		d.zloto = r.zloto
		d.tekst, d.tekst_pl = tekstSprzedanych(d.sztuk, d.suma)
		wyslijListe(gracz) -- tablica, zagroda i tymczasowe okno u klienta
		return d
	end)
	sprzedajeTeraz[gracz] = nil
	if not ok then
		warn(P .. "sprzedaż: " .. tostring(w))
		return odmowaSprzedazy("blad")
	end
	return w
end

------------------------------------------------------------------ D-286: łączenie w gwiazdki (pytanie 207 a, Karol 16.12)
-- klient prosi tylko id peta; serwer sprawdza kopie (LogikaPetow.polaczenie), StanGracza zabiera kopie bez Rybek,
-- gwiazdka gatunku idzie do pakietu zapisu. Jeden zapis naraz na gracza (dwa kliknięcia nie zabiorą kopii dwa razy).
local function tekstGwiazdek(n: number): string
	local t = "" -- ★ (U+2605); bez string.rep — interpreter prób (luau_mini) go nie ma
	for _ = 1, n do
		t ..= "★"
	end
	return t
end

local function polacz(gracz: any, pet: any)
	local T = D.teksty
	if not graczOk(gracz) then
		return { ok = false, powod = "zly_gracz" }
	end
	if type(pet) ~= "string" or #pet > D.limity.dlugosc_id or L.pet(D, pet) == nil then
		return { ok = false, powod = "nie_masz", tekst = T.nie_masz }
	end
	if laczyTeraz[gracz] then
		return { ok = false, powod = "zajete" }
	end
	if not wczytanyWybor[gracz] then
		return { ok = false, powod = "brak_stanu", tekst = T.brak_stanu }
	end
	laczyTeraz[gracz] = true
	local ok, w = pcall(function()
		local st = wolajPety("stan", gracz)
		if not st or not st.ok then
			return { ok = false, powod = "brak_stanu", tekst = T.brak_stanu }
		end
		local gw = gwiazdkiG[gracz] or {}
		local d = L.polaczenie(D, st.kopie, gw, pet, zDrzewka(gracz, D.drzewko.atrybut_laczenia)) -- MERGE DEAL
		if not d.ok then
			local tekst = if d.powod == "maks" then T.polacz_maks
				elseif d.powod == "za_malo" then string.format(T.polacz_za_malo, d.potrzeba) else T.nie_masz
			return { ok = false, powod = d.powod, tekst = tekst, gwiazdki = d.gwiazdki, potrzeba = d.potrzeba }
		end
		-- D-292 (Karol 16.12 wieczór: „Mergowanie petów powinno kosztować”): cena w Rybkach idzie razem z kopiami —
		-- StanGracza sprawdza Rybki i kopie, pobiera i zabiera w jednym wywołaniu (bez przerwy)
		local G = D.zagroda.gwiazdki
		local cel = if type(G.ceny) == "table" and type(G.ceny.cel) == "string" then G.ceny.cel else "polacz_petow"
		local cena = if type(d.cena) == "number" then d.cena else 0
		local r = wolajPety("polacz", gracz, { pet = pet, zabrac = d.zabrac, ile = cena, zrodlo = D.kontener, cel = cel })
		if not r or not r.ok then
			if r and r.powod == "za_malo" then
				local brak = if type(r.brakuje) == "number" then r.brakuje else cena
				return { ok = false, powod = "za_malo_rybek", cena = cena, brakuje = brak,
					tekst = string.format(T.polacz_rybki or "You need %s fish to merge", tostring(cena)) }
			end
			if r and r.powod ~= "nie_masz" then
				warn(P .. "StanGracza/Pety polacz odmówił: " .. tostring(r.powod))
			end
			return { ok = false, powod = if r then r.powod else "brak_stanu",
				tekst = if r and r.powod == "nie_masz" then T.nie_masz else T.brak_stanu }
		end
		local nowe = {}
		for id, n in gw do
			nowe[id] = n
		end
		nowe[pet] = d.gwiazdki
		gwiazdkiG[gracz] = nowe
		zapiszPakiet(gracz)
		dolicz("LicznikPolaczen")
		local p = L.pet(D, pet)
		local tekst = string.format(T.polaczony, p.nazwa, tekstGwiazdek(d.gwiazdki))
		zdarzenia:FireClient(gracz, "polaczony", pet, d.gwiazdki, tekst)
		wyslijListe(gracz)
		return { ok = true, powod = "ok", pet = pet, gwiazdki = d.gwiazdki, kopie = r.kopie, tekst = tekst,
			mnoznik = L.mnoznikGwiazdek(D, d.gwiazdki) }
	end)
	laczyTeraz[gracz] = nil
	if not ok then
		warn(P .. "łączenie: " .. tostring(w))
		return { ok = false, powod = "blad", tekst = T.brak_stanu }
	end
	return w
end

local zdalnaSprzedaz = kontener:WaitForChild("Zdalne"):FindFirstChild("SprzedajPety")
if zdalnaSprzedaz and zdalnaSprzedaz:IsA("RemoteFunction") then
	zdalnaSprzedaz.OnServerInvoke = function(gracz: Player, lista: any)
		return sprzedaj(gracz, lista, false) -- bez liczb od klienta: tylko id petów i liczba kopii
	end
else
	warn(P .. "brak Zdalne/SprzedajPety — przebuduj kontener (zbuduj.py); sprzedaż działa tylko przez haczyk")
end

------------------------------------------------------------------ zdarzenia od klienta (bez liczb, z limitem)
local ostatnie: { [Player]: number } = {}
-- „czekaj” ma własny limit serii (przegląd 30.11.2026: bez limitu spam true/false przełączał atrybut gracza
-- widoczny dla wszystkich klientów): najwyżej CZEKAJ_NA_S zmian na sekundę — szybkie true → false (walka odrzucona
-- od razu) przechodzi, a „false” nie ginie; nie zabiera limitu innym poleceniom
local ostatnieCzekaj: { [Player]: { od: number, ile: number } } = {}
local CZEKAJ_NA_S = 8
zdarzenia.OnServerEvent:Connect(function(gracz: Player, polecenie: any, a: any)
	if type(polecenie) ~= "string" then
		return
	end
	local t = os.clock()
	local klucz = gracz
	if polecenie == "czekaj" then
		local c = ostatnieCzekaj[klucz]
		if not c or t - c.od >= 1 then
			c = { od = t, ile = 0 }
			ostatnieCzekaj[klucz] = c
		end
		c.ile += 1
		if c.ile > CZEKAJ_NA_S then
			return
		end
	else
		if ostatnie[klucz] and t - ostatnie[klucz] < D.limity.odstep_zdarzen_s then
			return
		end
		ostatnie[klucz] = t
	end
	local ok, blad = pcall(function()
		if polecenie == "lista" then
			wyslijListe(gracz)
		elseif polecenie == "wybierz" then
			wybierz(gracz, a, false)
		elseif polecenie == "odstaw" then
			odstaw(gracz)
		elseif polecenie == "zagroda_dodaj" then
			zmienZagrode(gracz, a, true, false)
		elseif polecenie == "zagroda_zdejmij" then
			zmienZagrode(gracz, a, false, false)
		elseif polecenie == "zagroda_auto" then
			zagrodaAuto(gracz, false)
		elseif polecenie == "ulepsz_zagrode" then
			ulepszZagrode(gracz, false)
		elseif polecenie == "czekaj" then
			local czeka = if a == true then true else nil
			if gracz:GetAttribute(AG.czeka) ~= czeka then
				gracz:SetAttribute(AG.czeka, czeka)
			end
		end
	end)
	if not ok then
		warn(P .. "zdarzenie " .. polecenie .. ": " .. tostring(blad))
	end
end)

------------------------------------------------------------------ zapasowe E zagrody (część z budowy w Edit)
local function podpowiedz(sciezka: { string }): ProximityPrompt?
	local o: Instance? = kontener
	for _, n in sciezka do
		o = o and o:FindFirstChild(n)
	end
	return if o and o:IsA("ProximityPrompt") then o else nil
end

local promptZagrody = podpowiedz({ "Zagroda", "E wybor", "Podpowiedz" })
local function zapasoweE()
	if promptZagrody then
		-- zapasowe E otwiera okno „YOUR PETS”, więc przy schowanym oknie (zagroda.pokaz_okno = false) zostaje wyłączone
		promptZagrody.Enabled = D.zagroda.pokaz_okno ~= false and workspace:FindFirstChild(D.zagroda.kontener_bazaru) == nil
		kontener:SetAttribute("ZapasoweEZagrody", promptZagrody.Enabled)
	end
end
if promptZagrody then
	promptZagrody.Triggered:Connect(function(gracz: Player)
		zdarzenia:FireClient(gracz, "okno")
	end)
end
zapasoweE()
workspace.ChildAdded:Connect(function(o)
	if o.Name == D.zagroda.kontener_bazaru then
		zapasoweE()
	end
end)
workspace.ChildRemoved:Connect(function(o)
	if o.Name == D.zagroda.kontener_bazaru then
		zapasoweE()
	end
end)

------------------------------------------------------------------ gracze
-- ceny jajek i skill aktywnego peta z profilu stanu gracza
local function zProfilu(gracz: Player)
	local st = wolajPety("stan", gracz)
	ustawCeny(gracz, wydatki(st))
	wczytajWybor(gracz) -- wybór petów do zagrody (DanePakietu); od teraz zagroda nalicza Rybki
	-- modyfikator od razu przy wejściu (przejmuje źródło "pety" w stanie gracza, zanim przyjdzie pierwszy łup)
	ustawModyfikator(gracz, if st and type(st.aktywny) == "string" then st.aktywny else nil)
	-- D-286: dochód poza grą raz na wejście (zProfilu bywa wołane dwa razy); po OFFLINE_ZWLOKA_S, bo drzewko
	-- (SkillTree.server) ustawia ST_PenNap i ST_FishIncome dopiero po wczytaniu własnego pakietu
	if not offlinePlan[gracz] then
		offlinePlan[gracz] = true
		task.delay(OFFLINE_ZWLOKA_S, function()
			if graczOk(gracz) and offlinePlan[gracz] then
				local ok, blad = pcall(dochodPozaGra, gracz)
				if not ok then
					warn(P .. "dochód poza grą: " .. tostring(blad))
				end
			end
		end)
	end
end

-- zapis postępu (D-110, 19.11.2026): StanGracza wczytuje profil po wejściu; do końca (atrybut gracza
-- StanGraczaWczytany = false) Pety i Modyfikatory odmawiają — ceny i skill peta ustawiamy, gdy atrybut zmieni się na true
local ATR_WCZYTANIA = S.atrybut_wczytania

local function nowyGracz(gracz: Player)
	ustawCeny(gracz, {})
	-- EGG DEAL kupiony (albo wczytany z profilu) — nowa cena przy jajkach od razu (D-276 C)
	gracz:GetAttributeChangedSignal(D.drzewko.atrybut_rabatu):Connect(function()
		if graczOk(gracz) then
			local st = if gracz:GetAttribute(ATR_WCZYTANIA) ~= false and sygnalPetow() then wolajPety("stan", gracz) else nil
			ustawCeny(gracz, wydatki(if st and st.ok then st else nil))
		end
	end)
	-- PET BOND kupiony (albo wczytany z profilu drzewka) — mocniejsza premia peta z miejsca 1 od razu (Karol 22.12)
	gracz:GetAttributeChangedSignal(D.drzewko.atrybut_wiezi):Connect(function()
		if graczOk(gracz) and gracz:GetAttribute(ATR_WCZYTANIA) ~= false and sygnalPetow() then
			local st = wolajPety("stan", gracz)
			if st and st.ok and type(st.aktywny) == "string" then
				ustawModyfikator(gracz, st.aktywny)
			end
		end
	end)
	gracz:GetAttributeChangedSignal(ATR_WCZYTANIA):Connect(function()
		if gracz:GetAttribute(ATR_WCZYTANIA) == true and graczOk(gracz) and sygnalPetow() then
			zProfilu(gracz)
		end
	end)
	-- Karol 19.12 (zadanie: D-306 — VIP): karnet VIP przyszedł (wejście albo zakup) — odśwież zagrodę (6. miejsce)
	gracz:GetAttributeChangedSignal(ATR_VIP):Connect(function()
		if graczOk(gracz) and wczytanyWybor[gracz] then
			local ok, blad = pcall(wyslijListe, gracz)
			if not ok then
				warn(P .. "zagroda po VIP: " .. tostring(blad))
			end
		end
	end)
	-- stan gracza może ruszyć później (kolejność skryptów) — cena z profilu, gdy będzie
	for _ = 1, 20 do
		if not graczOk(gracz) or gracz:GetAttribute(ATR_WCZYTANIA) == false then
			return -- wczytywanie profilu: resztę zrobi słuchacz atrybutu
		end
		if sygnalPetow() then
			zProfilu(gracz)
			return
		end
		task.wait(1)
	end
end
Players.PlayerAdded:Connect(nowyGracz)
for _, g in Players:GetPlayers() do
	task.spawn(nowyGracz, g)
end
Players.PlayerRemoving:Connect(function(gracz: Player)
	zajety[gracz] = nil
	ostatnie[gracz] = nil
	ostatnieCzekaj[gracz] = nil
	sprzedajeTeraz[gracz] = nil
	ostatniaSprzedaz[gracz] = nil
	-- D-286: ostatni znacznik obecności (dochód poza grą). Kolejność słuchaczy wyjścia nie jest pewna — jeśli stan
	-- gracza zapisał już profil, ten zapis przepada i zostaje znacznik sprzed najwyżej OF.zapis_co_s sekund
	if offlineZrobiony[gracz] then
		widzianyG[gracz] = os.time()
		pcall(zapiszPakiet, gracz, true)
	end
	gwiazdkiG[gracz] = nil
	widzianyG[gracz] = nil
	offlineZrobiony[gracz] = nil
	offlinePlan[gracz] = nil
	laczyTeraz[gracz] = nil
	wyborZagrody[gracz] = nil
	wczytanyWybor[gracz] = nil
	litoscG[gracz] = nil -- D-309: licznik jest już w pakiecie zapisu (zapisywany przy każdym otwarciu jajka)
	gniazdoG[gracz] = nil
	druzynaG[gracz] = nil
	tikZagrody[gracz] = nil
	resztaZagrody[gracz] = nil
	zmianaZagrody[gracz] = nil
end)

------------------------------------------------------------------ jajko premium (D-332): losowanie i pety z zakupu
local PREMIUM_MAKS = 100 -- najwięcej jajek / petów w jednym wywołaniu

local function premiumLosuj(gracz: any, idJajka: any, ile: any): any
	local j = L.jajkoPremium(D, idJajka)
	if not graczOk(gracz) or not j then
		return { ok = false, powod = "nieznane_jajko" }
	end
	if type(ile) ~= "number" or ile ~= math.floor(ile) or ile < 1 or ile > PREMIUM_MAKS then
		return { ok = false, powod = "zla_liczba" }
	end
	local losy = {}
	for i = 1, ile do
		losy[i] = los:NextNumber()
	end
	local wyniki = {}
	for _, id in L.losujPremium(D, j, losy) do
		local p = L.pet(D, id)
		local rz = L.rzadkosc(D, p.rzadkosc)
		table.insert(wyniki, { pet = id, nazwa = p.nazwa, rzadkosc = p.rzadkosc, rzadkoscNazwa = rz.nazwa, kolor = rz.kolor,
			skill = L.opisSkillaKrotki(D, p) })
	end
	return { ok = true, wyniki = wyniki }
end

local function premiumDaj(gracz: any, pety: any): any
	if not graczOk(gracz) or type(pety) ~= "table" or #pety < 1 or #pety > PREMIUM_MAKS then
		return { ok = false, powod = "zle_dane" }
	end
	if not sygnalPetow() then
		return { ok = false, powod = "brak_stanu" }
	end
	local dane, reszta = {}, {}
	for _, id in pety do
		local p = L.pet(D, id)
		if p and p.premium == true then
			local w = wolajPety("dodaj", gracz, { pet = id, zrodlo = D.kontener, cel = p.jajko })
			if w and w.ok then
				table.insert(dane, { pet = id, nowy = w.nowy == true, kopie = w.kopie })
				dolicz("LicznikPetowPremium")
			else
				table.insert(reszta, id)
			end
		else
			warn(P .. "premium_daj: nieznany pet " .. tostring(id)) -- zostaje w reszcie: nic z zakupu nie ginie
			table.insert(reszta, id)
		end
	end
	if #dane > 0 then
		-- po oddaniu wyniku: lista petów u klienta (zagroda, tablica) — bez przerwy w środku paragonu
		task.defer(function()
			if gracz.Parent then
				wyslijListe(gracz)
			end
		end)
	end
	return { ok = true, dane = dane, reszta = reszta }
end

-- losowe pety danej rzadkości z jajek krain (bez petów premium) — nagrody dzienne i ranking (D-373, D-374)
-- tylko = id jednego peta (nagroda 7. dnia: legenda z najlepszego odblokowanego jajka)
local function nagrodaPety(gracz: any, rzadkosc: any, ile: any, tylko: any): any
	if not graczOk(gracz) or type(ile) ~= "number" or ile ~= math.floor(ile) or ile < 1 or ile > 10 or not sygnalPetow() then
		return { ok = false, powod = "zle_dane" }
	end
	local pula = {}
	for _, p in D.pety do
		if p.rzadkosc == rzadkosc and p.premium ~= true and (tylko == nil or p.id == tylko) then
			table.insert(pula, p)
		end
	end
	local dane = {}
	for _ = 1, if #pula > 0 then ile else 0 do
		local p = pula[los:NextInteger(1, #pula)]
		local w = wolajPety("dodaj", gracz, { pet = p.id, zrodlo = D.kontener, cel = p.jajko })
		if w and w.ok then
			table.insert(dane, { pet = p.id, nazwa = p.nazwa, rzadkosc = p.rzadkosc, nowy = w.nowy == true })
		end
	end
	if #dane > 0 then
		task.defer(function()
			if gracz.Parent then
				wyslijListe(gracz)
			end
		end)
	end
	return { ok = true, dane = dane }
end

------------------------------------------------------------------ haczyk testowy
local function ktory(g: any): Player?
	if typeof(g) == "Instance" and g:IsA("Player") then
		return g
	end
	return Players:GetPlayers()[1]
end

sterowanie.OnInvoke = function(polecenie: string, a: any, b: any, c: any, d: any)
	if polecenie == "zgodnosc" then
		return zgodnosc()
	elseif polecenie == "premium_losuj" then -- D-332: tylko podany gracz, bez zastępstwa z ktory()
		return premiumLosuj(a, b, c)
	elseif polecenie == "premium_daj" then
		return premiumDaj(a, b)
	elseif polecenie == "nagroda_pety" then -- (gracz, rzadkosc, ile) → { ok, dane = { { pet, nazwa, rzadkosc, nowy } } }
		return nagrodaPety(a, b, c, d)
	end
	local g = ktory(a)
	if not g then
		return nil
	end
	if polecenie == "kup" then
		-- c: wymuszone r (liczba) albo opcje { r = liczba?, bezPokazu = true?, blizniak = true? } (scenka jajka w świecie)
		local opcje = if type(c) == "table" then c else nil
		return kup(g, b or D.jajka[1].id, if opcje then opcje.r else c, opcje ~= nil and opcje.bezPokazu == true,
			opcje ~= nil and opcje.blizniak == true)
	elseif polecenie == "szanse" then
		-- Karol 22.12: szanse następnego jajka TEGO gracza (karta przy jajku, src/server/JajkoKorowe) — to, co dają
		-- węzły drzewka: szczęście, pewne jajko z gniazda (za = 1: następne) i szansa na bliźniaka
		local j = L.jajko(D, b)
		if not j then
			return nil
		end
		if not wczytanyWybor[g] then
			wczytajWybor(g)
		end
		local DR = D.drzewko
		local sz, poziom = zDrzewka(g, DR.atrybut_szczescia), zDrzewka(g, DR.atrybut_gniazda)
		local co, wGniezdzie = L.coGniazdo(D, poziom), gniazdoG[g] or 0
		return { szanse = L.szanseJajka(D, j, nil, sz, L.jajkoPewne(D, wGniezdzie, poziom)),
			szczescie = math.max(0, math.min(sz, DR.szczescie_maks)),
			gniazdo = if co then { za = math.max(co - wGniezdzie, 1), co = co } else nil,
			blizniak = math.max(0, math.min(zDrzewka(g, DR.atrybut_blizniaka), DR.blizniak_maks)) }
	elseif polecenie == "druzyna" then
		-- Karol 22.12: pety z miejsc 2 i 3 okna Pets (src/server/OknoPetow) w zapisie gracza; b = lista → zapisz
		if g:GetAttribute(S.atrybut_wczytania) == false or not wczytanyWybor[g] then
			return { wczytany = false, pety = {} }
		end
		if type(b) == "table" then
			druzynaG[g] = L.czystaDruzyna(D, b)
			zapiszPakiet(g)
		end
		local pety = {}
		for _, id in druzynaG[g] or {} do
			table.insert(pety, id)
		end
		return { wczytany = true, pety = pety }
	elseif polecenie == "sprzedaj" then
		return sprzedaj(g, b, c == true)
	elseif polecenie == "zwolnij" then
		zajety[g] = nil
		return true
	elseif polecenie == "wybierz" then
		return wybierz(g, b, c == true)
	elseif polecenie == "odstaw" then -- b = true: bez zasięgu zagrody (okno Pets w HUD)
		return odstaw(g, b == true)
	elseif polecenie == "zagroda" then
		local st = wolajPety("stan", g)
		return { stan = if st and st.ok then stanZagrody(g, st) else nil, wybor = wyborZagrody[g],
			wczytany = wczytanyWybor[g] == true, reszta = resztaZagrody[g], tik = tikZagrody[g] }
	elseif polecenie == "nalicz" then
		return naliczZagrode(g, teraz())
	elseif polecenie == "ulepsz" then
		return ulepszZagrode(g, true)
	elseif polecenie == "zagroda_zmien" then
		return zmienZagrode(g, b, c == true, true)
	elseif polecenie == "zagroda_auto" then
		return zagrodaAuto(g, true)
	elseif polecenie == "polacz" then -- D-286: okno Pets (src/server/OknoPetow) i próby
		return polacz(g, b)
	elseif polecenie == "offline" then -- D-286, tylko próby: b = { widziany = os.time() sprzed przerwy }
		return dochodPozaGra(g, if type(b) == "table" and type(b.widziany) == "number" then b.widziany else nil)
	-- @proby: D-309, tylko próby (w wydaniu wycięte — tools/publikacja_bc.py): ukryty licznik litości gracza;
	-- b = { [id jajka] = n } ustawia liczniki (czystaLitosc) i zapisuje pakiet; zwraca kopię liczników
	elseif polecenie == "litosc" then
		if not wczytanyWybor[g] then
			wczytajWybor(g)
		end
		if type(b) == "table" then
			litoscG[g] = L.czystaLitosc(D, b)
			zapiszPakiet(g, true)
		end
		local kopia = {}
		for k, v in litoscG[g] or {} do
			kopia[k] = v
		end
		return kopia
	-- @/proby
	elseif polecenie == "stan" then
		local st = wolajPety("stan", g)
		local ceny, kupioneJ = {}, {}
		for _, j in D.jajka do
			ceny[j.id] = g:GetAttribute(j.atrybuty.cena)
			kupioneJ[j.id] = g:GetAttribute(j.atrybuty.kupione)
		end
		local fm = sygnalStanu(S.sygnal_modyfikatorow)
		local mod = nil
		if fm then
			local okm, wm = pcall(function()
				return fm:Invoke("czytaj", g)
			end)
			mod = if okm then wm else nil
		end
		return { stanGracza = sygnalPetow() ~= nil, modyfikatory = mod, zajety = zajety[g] ~= nil and teraz() < zajety[g],
			cena = ceny[D.jajka[1].id], ceny = ceny, kupione = kupioneJ, czeka = g:GetAttribute(AG.czeka), pety = st,
			zapasoweE = kontener:GetAttribute("ZapasoweEZagrody"),
			-- 26.11.2026: stan zagrody (kto stoi i daje Rybki) — okno Pets oznacza nim pety „w zagrodzie”
			zagroda = if st and st.ok then stanZagrody(g, st) else nil,
			-- D-286: gwiazdki gatunków (łączenie) i dochód poza grą
			gwiazdki = gwiazdkiG[g] or {}, widziany = widzianyG[g], offline = offlineZrobiony[g] == true }
	end
	warn(P .. "SterowanieSerwera: nieznane polecenie " .. tostring(polecenie))
	return nil
end

kontener:SetAttribute("SerwerPetowGotowy", true)
local opisJajek = {}
for _, j in D.jajka do
	table.insert(opisJajek, string.format("%s od %d", j.id, L.cena(D, j, 0)))
end
print(string.format("%sgotowy: logika %s, stan gracza %s, jajka: %s (licznik ceny %s)", P,
	tostring(kontener:GetAttribute("ZgodnoscLogikiPetow")), if sygnalPetow() then "jest" else "BRAK (zakup odmawia)",
	table.concat(opisJajek, ", "), D.licznik_ceny.tryb))
