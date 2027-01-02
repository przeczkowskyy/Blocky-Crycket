--!strict
--[[
	MistrzGier — plansza i kostka u mistrza gier w karczmie (D-053, Paweł 24.11: okno ma działać, „żeby coś robiło”).
	Wersja bazowa u Pawła; okno: src/client/OknoMistrzaGierClient.client.luau, grafika src/gui/OknoMistrzaGier.

	Zasady (D-053): rzut kostką sześcienną, pionek idzie po 25 polach planszy (od startu, razem 26), każde pole ma stałą, zawsze dodatnią
	nagrodę w Rybkach (D-146) — im dalej, tym lepszą; złota gwiazda na końcu = duża nagroda i nowa, lepsza plansza
	(+10% nagród za każdą). Bez stawek i bez ryzyka. Rzut jest TYLKO darmowy, raz na DARMOWY_CO sekund.
	Karol 27.12.2026 (zadanie: ankieta treści przed premierą): płatne rzuty usunięte — rzut za Rybki, w którym można
	wygrać Rybki, Roblox i IARC liczą jako symulowany hazard. NIE przywracać opłaty za rzut w żadnej walucie.

	Decyduje serwer (klient wysyła tylko „stan” i „rzut”). Stan planszy i licznik rzutów są w atrybutach gracza
	(MistrzPole, MistrzPlansza, MistrzDarmowy); między sesjami przenosi je
	src/server/MistrzGierZapis (pakiet „mistrz” w zapisie gracza).
	Rybki (atrybut Gold) zmienia wyłącznie stan gracza Karola (Workspace/StanGracza):
	  - nagroda pola (Rybki / Diamenty): Sygnaly/SterowanieSerwera("przyznaj", gracz, lup); przedmiot: haczyk kowala
	    KowalProba/Sygnaly/SterowanieSerwera("lup", gracz, "zwykly") — w bazie to haczyk testowy Karola; docelowo
	    mistrz gier powinien mieć własne źródło nagród (pytanie dla Karola w Pytania otwarte);
	Bez StanGracza plansza działa, ale nic nie wypłaca (komunikat w oknie).

	Zdalne: ReplicatedStorage.MistrzGier (RemoteFunction)
		"stan"           → { ok, pole, plansza, nagrody = {37}, darmowyZa, pol }
		"rzut"           → { ok, kostka, z, do, nagroda, wyplacono, nowaPlansza, ...stan } | { ok = false, tekst }
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

-- Paweł 26.11: plansza 3D z artefaktu „Treasure Loop” — pętla 36 pól (START + 3 złote narożniki + 4 × 8 pól).
-- Pola 1..36 to pętla (1 = START), pole 37 = powrót na START: złota gwiazda i nowa, lepsza plansza (wersja robocza,
-- układ nagród do potwierdzenia — Pytania otwarte).
local POL = 37
local PETLA, BOK = 36, 9 -- pól w pętli; pól na bok razem z narożnikiem
-- Karol 27.12.2026: jeden darmowy rzut co 15 minut (także po ponownym wejściu, nie zbiera się na zapas), bez płatnych.
-- Rzut jest wart ok. 3–4 wygranych walk na poziomie gracza i ok. 2 Diamentów — cztery rzuty na godzinę to miły dodatek,
-- nie lepszy zarobek niż walki; plansza (ok. 11 rzutów) to niecałe 3 godziny gry.
local DARMOWY_CO = 15 * 60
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

type Stan = { nastepnyDarmowy: number, ostatnie: number }
local stany: { [Player]: Stan } = {}
local los = Random.new()
local Dzienne = require(RS:WaitForChild("Shared"):WaitForChild("NagrodyDzienneDane")) :: any -- Rybki za N walk na poziomie

-- Karol 25.12.2026 (zadanie: poprawki przed premierą): czas następnego rzutu leży w atrybucie gracza MistrzDarmowy
-- (os.time(), wspólny dla serwerów), a MistrzGierZapis przenosi go między sesjami w pakiecie „mistrz” razem z pionkiem —
-- wyjście i ponowne wejście nie daje nowego rzutu. Atrybut jest źródłem prawdy, tabela `stany` to jego kopia.
local function liczba(gracz: Player, nazwa: string): number
	local v = gracz:GetAttribute(nazwa)
	return if type(v) == "number" and v == v then v else 0
end

local function zachowaj(gracz: Player, s: Stan)
	gracz:SetAttribute("MistrzDarmowy", s.nastepnyDarmowy)
end

local function stan(gracz: Player): Stan
	local s = stany[gracz]
	if not s then
		s = { nastepnyDarmowy = 0, ostatnie = 0 }
		stany[gracz] = s
		if gracz:GetAttribute("MistrzPole") == nil then
			gracz:SetAttribute("MistrzPole", 1)
		end
		if gracz:GetAttribute("MistrzPlansza") == nil then
			gracz:SetAttribute("MistrzPlansza", 1)
		end
	end
	-- nigdy dalej niż DARMOWY_CO od teraz (gdy kiedyś skrócimy czas albo zegar poprzedniego serwera się spieszył)
	local zapisany, najdalej = liczba(gracz, "MistrzDarmowy"), os.time() + DARMOWY_CO
	s.nastepnyDarmowy = math.min(zapisany, najdalej)
	if zapisany > najdalej then
		zachowaj(gracz, s) -- raz przycięty czas zostaje w atrybucie, inaczej odliczanie stałoby w miejscu
	end
	return s
end

-- zapis jeszcze się wczytuje (albo MistrzGierZapis nie przywrócił licznika) → nie wiadomo, kiedy był ostatni darmowy rzut
local function zapisWToku(gracz: Player): boolean
	return gracz:GetAttribute("StanGraczaWczytany") ~= nil and gracz:GetAttribute("MistrzGotowy") ~= true
end

-- rodzaje pól jak w artefakcie: wzór ośmiu pól na bok, przesuwany o 3 na kolejnym boku (ryba = Rybki, diament =
-- Diamenty, skrzynka = przedmiot), złote narożniki = skarb (więcej Rybek), gwiazda = Rybki + Diamenty.
-- Karol 27.12.2026 (nowy balans po usunięciu płatnych rzutów): Rybki liczone w wygranych walkach na poziomie gracza
-- (Dzienne.rybki, jak w nagrodach dziennych), żeby rzut był coś wart i na 5., i na 50. poziomie. Zwykłe pole 2–5 walk,
-- złoty narożnik 6–8, gwiazda 15 walk i 10 Diamentów, pole z Diamentami 1–3. Każda plansza +10%, najwyżej × 2.
local WZOR = { "rybki", "diamenty", "rybki", "przedmiot", "diamenty", "rybki", "diamenty", "rybki" }

type Nagroda = { typ: string, ile: number, gemy: number? }

local function nagroda(plansza: number, pole: number, poziom: any): Nagroda
	local mn = math.min(2, 1 + 0.1 * (plansza - 1))
	if pole >= POL then
		return { typ = "gwiazda", ile = Dzienne.rybki(15 * mn, poziom), gemy = math.floor(10 * mn + 0.5) }
	end
	local j = (pole - 1) % PETLA
	local bok, k = j // BOK, j % BOK
	if k == 0 then
		return { typ = "skarb", ile = Dzienne.rybki((5 + 0.1 * pole) * mn, poziom) }
	end
	local rodzaj = WZOR[(k - 1 + bok * 3) % #WZOR + 1]
	if rodzaj == "diamenty" then
		return { typ = "diamenty", ile = math.floor((1 + pole // 13) * mn + 0.5) }
	elseif rodzaj == "przedmiot" then
		return { typ = "przedmiot", ile = 1 }
	end
	return { typ = "rybki", ile = Dzienne.rybki((1.5 + 0.1 * pole) * mn, poziom) }
end

local function nagrody(plansza: number, poziom: any): { Nagroda }
	local t = {}
	for i = 1, POL do
		t[i] = if i == 1 then { typ = "start", ile = 0 } else nagroda(plansza, i, poziom)
	end
	return t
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

-- krok samouczka „mistrz” kończy się rzutem: kto rzucił wcześniej (albo wrócił do gry), nie może w nim czekać
local function rzutSamouczka(gracz: Player): boolean
	return gracz:GetAttribute("PoradnikTrwa") == true and gracz:GetAttribute("PoradnikKrok") == "mistrz"
end

local function widok(gracz: Player, s: Stan)
	local plansza = gracz:GetAttribute("MistrzPlansza") or 1
	return { ok = true, pole = gracz:GetAttribute("MistrzPole") or 1, plansza = plansza,
		nagrody = nagrody(plansza, gracz:GetAttribute("Level")),
		darmowyZa = if rzutSamouczka(gracz) then 0 else math.max(0, math.ceil(s.nastepnyDarmowy - os.time())), pol = POL,
		stanGracza = sygnal("SterowanieSerwera") ~= nil }
end

local function rzut(gracz: Player)
	local s = stan(gracz)
	if not przyMistrzu(gracz) then
		return { ok = false, tekst = "Come closer to the Game Master" }
	end
	if zapisWToku(gracz) then
		return { ok = false, tekst = "Your save is still loading. Try again in a moment." }
	end
	if os.time() < s.nastepnyDarmowy and not rzutSamouczka(gracz) then
		return { ok = false, tekst = "Your free roll is not ready yet" }
	end
	s.nastepnyDarmowy = os.time() + DARMOWY_CO
	zachowaj(gracz, s) -- przed ruchem pionka: zapis pionka niesie już nowy czas
	local plansza = gracz:GetAttribute("MistrzPlansza") or 1
	local z = gracz:GetAttribute("MistrzPole") or 1
	local kostka = los:NextInteger(1, 6)
	local na = math.min(POL, z + kostka)
	local n = nagroda(plansza, na, gracz:GetAttribute("Level"))
	local wyplacono = false
	local rybkiZaDuplikat = 0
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
			wyplacono = okL and type(w) == "table" and w.ok == true
			-- Karol 2.01.2027 (zadanie: uwagi graczy): przedmiot, który gracz już ma, kowal od razu sprzedał za Rybki
			if wyplacono and type(w.lup) == "table" and type(w.lup.rybki) == "number" then
				rybkiZaDuplikat = w.lup.rybki
			end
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
	w.kostka, w.z, w.na, w.nagroda, w.wyplacono, w.nowaPlansza = kostka, z, na, ile, wyplacono, nowaPlansza
	w.planszaRzutu = plansza
	w.darmowyZa = math.max(0, math.ceil(s.nastepnyDarmowy - os.time())) -- po rzucie zawsze czas do następnego
	w.typ, w.gemy, w.rybkiZaDuplikat = n.typ, n.gemy, rybkiZaDuplikat
	return w
end

F.OnServerInvoke = function(gracz: Player, akcja: any)
	local s = stan(gracz)
	local t = os.clock()
	if t - s.ostatnie < LIMIT then
		return { ok = false, tekst = "One moment..." }
	end
	s.ostatnie = t
	if akcja == "stan" then
		return widok(gracz, s)
	elseif akcja == "rzut" then
		local ok, w = pcall(rzut, gracz)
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
