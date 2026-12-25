--!strict
--[[
	MistrzGier — plansza i kostka u mistrza gier w karczmie (D-053, Paweł 24.11: okno ma działać, „żeby coś robiło”).
	Wersja bazowa u Pawła; okno: src/client/OknoMistrzaGierClient.client.luau, grafika src/gui/OknoMistrzaGier.

	Zasady (D-053): rzut kostką sześcienną, pionek idzie po 25 polach planszy (od startu, razem 26), każde pole ma stałą, zawsze dodatnią
	nagrodę w Rybkach (D-146) — im dalej, tym lepszą; złota gwiazda na końcu = duża nagroda i nowa, lepsza plansza
	(nagrody × 1,5 za każdą). Bez stawek i bez ryzyka. Darmowy rzut co DARMOWY_CO sekund; kolejne rzuty płatne, cena
	rośnie z każdym płatnym rzutem (wraca do startu przy darmowym).

	Decyduje serwer (klient wysyła tylko „stan” i „rzut”). Stan planszy i licznik rzutów są w atrybutach gracza
	(MistrzPole, MistrzPlansza, MistrzDarmowy, MistrzPlatnych, MistrzPlatnyCzas); między sesjami przenosi je
	src/server/MistrzGierZapis (pakiet „mistrz” w zapisie gracza).
	Rybki (atrybut Gold) zmienia wyłącznie stan gracza Karola (Workspace/StanGracza):
	  - nagroda pola (Rybki / Diamenty): Sygnaly/SterowanieSerwera("przyznaj", gracz, lup); przedmiot: haczyk kowala
	    KowalProba/Sygnaly/SterowanieSerwera("lup", gracz, "zwykly") — w bazie to haczyk testowy Karola; docelowo
	    mistrz gier powinien mieć własne źródło nagród (pytanie dla Karola w Pytania otwarte);
	  - płatny rzut: Sygnaly/WydajZloto(gracz, { ile, zrodlo = "MistrzGier", cel = "rzut" }) — dopóki Karol nie dopisze
	    „MistrzGier” do listy źródeł wydatków (DaneStanu.wydatki.zrodla), stan gracza odmawia, a okno mówi, że płatne
	    rzuty czekają na podpięcie.
	Bez StanGracza plansza działa, ale nic nie wypłaca (komunikat w oknie).

	Zdalne: ReplicatedStorage.MistrzGier (RemoteFunction)
		"stan"           → { ok, pole, plansza, nagrody = {26}, darmowyZa, cena, pol }
		"rzut", platny   → { ok, kostka, z, do, nagroda, wyplacono, nowaPlansza, ...stan } | { ok = false, tekst }
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

-- Paweł 26.11: plansza 3D z artefaktu „Treasure Loop” — pętla 36 pól (START + 3 złote narożniki + 4 × 8 pól).
-- Pola 1..36 to pętla (1 = START), pole 37 = powrót na START: złota gwiazda i nowa, lepsza plansza (wersja robocza,
-- układ nagród do potwierdzenia — Pytania otwarte).
local POL = 37
local PETLA, BOK = 36, 9 -- pól w pętli; pól na bok razem z narożnikiem
-- Paweł 24.11 wieczorem: „usuwamy cooldown na rzucanie” — każdy rzut darmowy (0 = bez odliczania). Uwaga agenta
-- (D-114): bez odliczania i bez opłaty plansza daje nieskończenie dużo Rybek — przed wydaniem wrócić do D-053
-- (darmowy rzut na czas + płatne rzuty).
-- Karol 5.12.2026 (pierwszy przejazd): „Mistrz gier — jego gry nie powinny być darmowe” → wracamy do D-053: jeden
-- darmowy rzut co 4 h (także po ponownym wejściu; wartość robocza z komentarza Pawła 24.11), pozostałe rzuty za Rybki
-- z rosnącą ceną. Zapłata idzie przez stan gracza (Sygnaly/WydajZloto, źródło „MistrzGier” dopisane 5.12).
local DARMOWY_CO = 4 * 60 * 60
-- Karol 16.12 (D-292): „mistrz gier jest bardzo drogi” — było 50 × 1,6^n (50, 80, 128, 205, 328 …, do 2000), a licznik
-- płatnych rzutów zerował się dopiero z darmowym rzutem co 4 h. Teraz 25 × 1,35^n (25, 34, 46, 62, 83, 112 …, do 1000),
-- licznik spada o jeden co 15 min bez płatnego rzutu, a cena rośnie z planszą tak jak nagrody (× 1,5 na planszę) —
-- inaczej na dalszych planszach płatny rzut dawałby więcej, niż kosztuje (rzut daje średnio ok. 100 Rybek × 1,5^(plansza−1)
-- i ok. 2 Diamenty). Uwaga agenta (D-114): pierwsze 3–4 rzuty po przerwie są na plusie — plansza staje się małym,
-- stałym źródłem Rybek i Diamentów (ok. 4 tanie rzuty na godzinę); jeśli to za dużo, podnieść CENA_START albo SPADEK_CO.
local CENA_START, CENA_KROK, CENA_MAKS = 25, 1.35, 1000
local SPADEK_CO = 15 * 60 -- s: co tyle bez płatnego rzutu licznik płatnych spada o jeden
local LIMIT = 0.6 -- s między zapytaniami
local ZASIEG = 18 -- studów od punktu E mistrza gier

local zdalne = RS:FindFirstChild("MistrzGier") :: RemoteFunction?
if not zdalne then
	local f = Instance.new("RemoteFunction")
	f.Name = "MistrzGier"
	f.Parent = RS
	zdalne = f
end
local F = zdalne :: RemoteFunction

type Stan = { nastepnyDarmowy: number, platnych: number, ostatnie: number, ostatniPlatny: number }
local stany: { [Player]: Stan } = {}
local los = Random.new()

-- Karol 25.12.2026 (zadanie: poprawki przed premierą): licznik darmowego rzutu i cena żyły tylko w pamięci serwera, więc
-- wyjście i ponowne wejście dawało nowy darmowy rzut (a nagrody rosną × 1,5 na planszę). Teraz leżą w atrybutach gracza
-- MistrzDarmowy, MistrzPlatnych i MistrzPlatnyCzas (czas = os.time(), wspólny dla serwerów), a MistrzGierZapis przenosi je
-- między sesjami w pakiecie „mistrz” razem z pionkiem. Atrybuty są źródłem prawdy, tabela `stany` to ich kopia.
local function liczba(gracz: Player, nazwa: string): number
	local v = gracz:GetAttribute(nazwa)
	return if type(v) == "number" and v == v then v else 0
end

local function zachowaj(gracz: Player, s: Stan)
	gracz:SetAttribute("MistrzDarmowy", s.nastepnyDarmowy)
	gracz:SetAttribute("MistrzPlatnych", s.platnych)
	gracz:SetAttribute("MistrzPlatnyCzas", s.ostatniPlatny)
end

local function stan(gracz: Player): Stan
	local s = stany[gracz]
	if not s then
		s = { nastepnyDarmowy = 0, platnych = 0, ostatnie = 0, ostatniPlatny = 0 }
		stany[gracz] = s
		if gracz:GetAttribute("MistrzPole") == nil then
			gracz:SetAttribute("MistrzPole", 1)
		end
		if gracz:GetAttribute("MistrzPlansza") == nil then
			gracz:SetAttribute("MistrzPlansza", 1)
		end
	end
	-- nigdy dalej niż DARMOWY_CO od teraz (gdy kiedyś skrócimy czas albo zegar poprzedniego serwera się spieszył)
	s.nastepnyDarmowy = math.min(liczba(gracz, "MistrzDarmowy"), os.time() + DARMOWY_CO)
	s.platnych = liczba(gracz, "MistrzPlatnych")
	s.ostatniPlatny = liczba(gracz, "MistrzPlatnyCzas")
	return s
end

-- zapis jeszcze się wczytuje (albo MistrzGierZapis nie przywrócił licznika) → nie wiadomo, kiedy był ostatni darmowy rzut
local function zapisWToku(gracz: Player): boolean
	return gracz:GetAttribute("StanGraczaWczytany") ~= nil and gracz:GetAttribute("MistrzGotowy") ~= true
end

-- rodzaje pól jak w artefakcie: wzór ośmiu pól na bok, przesuwany o 3 na kolejnym boku (ryba = Rybki, diament =
-- Diamenty, skrzynka = przedmiot), złote narożniki = skarb (więcej Rybek), gwiazda = Rybki + Diamenty.
-- Kwoty dobrane tak, by na jeden rzut wypadało tyle samo co na planszy 26 pól (Rybki ok. 100, Diamenty ok. 2,
-- przedmiot co ok. 9 rzutów) — pól z Diamentami jest więcej, więc każde daje mniej.
local WZOR = { "rybki", "diamenty", "rybki", "przedmiot", "diamenty", "rybki", "diamenty", "rybki" }

type Nagroda = { typ: string, ile: number, gemy: number? }

local function nagroda(plansza: number, pole: number): Nagroda
	local mn = 1.5 ^ (plansza - 1)
	if pole >= POL then
		return { typ = "gwiazda", ile = math.floor(300 * mn + 0.5), gemy = 10 * plansza }
	end
	local j = (pole - 1) % PETLA
	local bok, k = j // BOK, j % BOK
	if k == 0 then
		return { typ = "skarb", ile = math.floor((100 + 5 * pole) * mn + 0.5) }
	end
	local rodzaj = WZOR[(k - 1 + bok * 3) % #WZOR + 1]
	if rodzaj == "diamenty" then
		return { typ = "diamenty", ile = (1 + pole // 8) * plansza }
	elseif rodzaj == "przedmiot" then
		return { typ = "przedmiot", ile = 1 }
	end
	return { typ = "rybki", ile = math.floor((10 + 6 * pole) * mn + 0.5) }
end

local function nagrody(plansza: number): { Nagroda }
	local t = {}
	for i = 1, POL do
		t[i] = if i == 1 then { typ = "start", ile = 0 } else nagroda(plansza, i)
	end
	return t
end

local function cena(gracz: Player, s: Stan, plansza: number): number
	-- D-292: licznik płatnych rzutów słabnie z czasem (krok co SPADEK_CO od ostatniego płatnego rzutu)
	if s.platnych > 0 then
		local kroki = math.floor((os.time() - s.ostatniPlatny) / SPADEK_CO)
		if kroki > 0 then
			s.platnych = math.max(0, s.platnych - kroki)
			s.ostatniPlatny += kroki * SPADEK_CO
			zachowaj(gracz, s)
		end
	end
	local mn = 1.5 ^ (math.max(1, plansza) - 1)
	return math.min(math.floor(CENA_MAKS * mn + 0.5), math.floor(CENA_START * mn * CENA_KROK ^ s.platnych + 0.5))
end

local function sygnal(nazwa: string): BindableFunction?
	local k = workspace:FindFirstChild("StanGracza")
	local sy = k and k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function przyMistrzu(gracz: Player): boolean
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart") :: BasePart?
	local gra = workspace:FindFirstChild("MiasteczkoBazarGra")
	local punkt = gra and gra:FindFirstChild("Punkty")
	local e = punkt and punkt:FindFirstChild("E mistrz_gier")
	if not hrp then
		return false
	end
	if not (e and e:IsA("BasePart")) then
		return true -- bez punktu E (inny układ mapy) nie blokujemy próby
	end
	local d = hrp.Position - e.Position
	return Vector3.new(d.X, 0, d.Z).Magnitude <= ZASIEG
end

local function widok(gracz: Player, s: Stan)
	local plansza = gracz:GetAttribute("MistrzPlansza") or 1
	return { ok = true, pole = gracz:GetAttribute("MistrzPole") or 1, plansza = plansza, nagrody = nagrody(plansza),
		darmowyZa = math.max(0, math.ceil(s.nastepnyDarmowy - os.time())), cena = cena(gracz, s, plansza), pol = POL,
		stanGracza = sygnal("SterowanieSerwera") ~= nil }
end

local function rzut(gracz: Player, platny: boolean)
	local s = stan(gracz)
	if not przyMistrzu(gracz) then
		return { ok = false, tekst = "Come closer to the Game Master" }
	end
	if zapisWToku(gracz) then
		return { ok = false, tekst = "Your save is still loading. Try again in a moment." }
	end
	local darmowy = os.time() >= s.nastepnyDarmowy
	local zaplacono = 0
	if not darmowy then
		if not platny then
			return { ok = false, tekst = "Your free roll is not ready yet" }
		end
		local wyd = sygnal("WydajZloto")
		if not wyd then
			return { ok = false, tekst = "Paid rolls are not available right now" }
		end
		local c = cena(gracz, s, gracz:GetAttribute("MistrzPlansza") or 1)
		local okW, w = pcall(function()
			return wyd:Invoke(gracz, { ile = c, zrodlo = "MistrzGier", cel = "rzut" })
		end)
		if not okW or type(w) ~= "table" or not w.ok then
			local powod = if okW and type(w) == "table" then tostring(w.powod) else "blad"
			if powod == "za_malo" then
				return { ok = false, tekst = string.format("You need %d more fish", (w :: any).brakuje or c) }
			elseif powod == "zle_zrodlo" then
				return { ok = false, tekst = "Paid rolls are not available right now" }
			end
			warn("[MistrzGier] zapłata odrzucona: " .. powod)
			return { ok = false, tekst = "The payment did not go through. Try again." }
		end
		zaplacono = c
		s.platnych += 1
		s.ostatniPlatny = os.time()
	else
		s.nastepnyDarmowy = os.time() + DARMOWY_CO
		s.platnych = 0
	end
	zachowaj(gracz, s) -- przed ruchem pionka: zapis pionka niesie już nowy licznik
	local plansza = gracz:GetAttribute("MistrzPlansza") or 1
	local z = gracz:GetAttribute("MistrzPole") or 1
	local kostka = los:NextInteger(1, 6)
	local na = math.min(POL, z + kostka)
	local n = nagroda(plansza, na)
	local wyplacono = false
	local przyznaj = sygnal("SterowanieSerwera")
	if n.typ == "przedmiot" then
		-- przedmiot: pewny łup kowala Karola (jego haczyk testowy „lup”, ranga zwykła)
		local k = workspace:FindFirstChild("KowalProba")
		local sy = k and k:FindFirstChild("Sygnaly")
		local hk = sy and sy:FindFirstChild("SterowanieSerwera")
		if hk and hk:IsA("BindableFunction") then
			local okL, w = pcall(function()
				return hk:Invoke("lup", gracz, "zwykly")
			end)
			wyplacono = okL and w ~= nil and w ~= false
		end
	elseif przyznaj then
		local lup = { zloto = 0, gemy = 0, doswiadczenie = 0, tokeny_krainy = 0, kraina = "" }
		if n.typ == "diamenty" then
			lup.gemy = n.ile
		else
			lup.zloto = n.ile
			lup.gemy = n.gemy or 0
		end
		local okP, w = pcall(function()
			return przyznaj:Invoke("przyznaj", gracz, lup)
		end)
		wyplacono = okP and type(w) == "table" and w.ok == true
	end
	local ile = n.ile
	local nowaPlansza = false
	if na >= POL then
		nowaPlansza = true
		gracz:SetAttribute("MistrzPlansza", plansza + 1)
		gracz:SetAttribute("MistrzPole", 1)
	else
		gracz:SetAttribute("MistrzPole", na)
	end
	local w = widok(gracz, s) :: any
	w.kostka, w.z, w.na, w.nagroda, w.wyplacono, w.nowaPlansza, w.zaplacono = kostka, z, na, ile, wyplacono, nowaPlansza,
		zaplacono
	w.planszaRzutu = plansza
	w.typ, w.gemy = n.typ, n.gemy
	return w
end

F.OnServerInvoke = function(gracz: Player, akcja: any, arg: any)
	local s = stan(gracz)
	local t = os.clock()
	if t - s.ostatnie < LIMIT then
		return { ok = false, tekst = "One moment..." }
	end
	s.ostatnie = t
	if akcja == "stan" then
		return widok(gracz, s)
	elseif akcja == "rzut" then
		local ok, w = pcall(rzut, gracz, arg == true)
		if ok then
			return w
		end
		warn("[MistrzGier] " .. tostring(w))
		return { ok = false, tekst = "Something went wrong. Try again." }
	end
	return { ok = false, tekst = "Something went wrong. Try again." }
end

Players.PlayerRemoving:Connect(function(g)
	stany[g] = nil
end)
