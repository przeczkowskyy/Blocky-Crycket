--[[
	ZapisStanu — zapis postępu gracza między sesjami (ModuleScript w Workspace/StanGracza/Moduly; używa go tylko
	SerwerStanu). 18.11.2026; włączony 19.11.2026 decyzją D-110 (D.zapis.wlaczony = true; atrybut kontenera
	D.zapis.atrybut = false wyłącza, próba gry w Play — znacznik D.zapis.proba — też). Zasady: skill projektu roblox-data.

	Rekord w DataStore pod kluczem D.zapis.klucz .. UserId (identyfikator gracza jako stały kawałek klucza — usuwanie
	danych na żądanie):
		{ profil = LogikaStanu.profilDoZapisu(…) | nil, sesja = { serwer = żeton serwera, czas = os.time() } | nil,
		  zapisano = os.time() }
	Wszystko przez UpdateAsync (odczyt-zmiana-zapis w jednym kroku; bez osobnego odczytu i jego 4-sekundowej pamięci podręcznej).
	Przekształcenia nie czekają i nie zmieniają niczego poza zwracanym rekordem (mogą zostać wywołane kilka razy).

	Blokada sesji: wczytanie bierze rekord tylko, gdy nie ma sesji, sesja jest tego serwera albo przeterminowana
	(starsza niż D.zapis.blokada_s — serwer padł). Świeża cudza sesja: czekamy D.zapis.czekaj_blokada_s i próbujemy
	jeszcze D.zapis.proby_blokady razy (stary serwer zwykle właśnie zapisuje wyjście gracza); potem „zajety” — nie
	przejmujemy cudzej świeżej sesji (to cofnęłoby jej postęp); SerwerStanu wyrzuca wtedy gracza z komunikatem
	(D.zapis.wyrzuc; w Studio gra bez zapisu). Każdy zapis odświeża czas sesji; zapis, który zastanie cudzą sesję,
	NIE pisze („utracona_blokada”) i ten serwer przestaje zapisywać gracza.

	Błędy: każde wywołanie w pcall; błąd usługi → ponowienie po D.zapis.odstep_s × 2^(n−1) (+ rozrzut), najwyżej
	D.zapis.proby razy (zapis przy wyjściu: D.zapis.proby_wyjscie). Studio bez dostępu do usług danych
	(StudioAccessToApisNotAllowed) → zapis wyłącza się do końca sesji serwera, gra działa w pamięci. Zły / za duży /
	przyszły profil przy wczytaniu → odmowa bez zmiany rekordu (gracz nie jest zapisywany, stary rekord nietknięty).

	Kolejka na klucz (5.12.2026, B3): wczytania i zapisy jednego gracza na tym serwerze idą po kolei, w kolejności
	zgłoszenia — następne zaczyna się dopiero po odpowiedzi poprzedniego (z ponowieniami). Bez tego gracz, który wyszedł
	i od razu wrócił na TEN SAM serwer (ten sam żeton sesji), wczytywał rekord sprzed zapisu wyjścia, a spóźniony zapis
	wyjścia zwalniał sesję pod grającym — następny zapis cofał postęp.

	Z.nowy(D, L, srodowisko) → obiekt { wczytaj, zapisz, wylaczony, powod }
		srodowisko = { magazyn (DataStore albo atrapa), zeton, teraz() → s (os.time), opoznij(s, fn), log(tekst),
		               budzet() → liczba albo nil, los() → 0..1 }
		wczytaj(userId, gotowe(stan, profil?, powod), czeka?(n)) — stan: "ok" | "nowy" | "zajety" | "zepsuty" | "blad" |
		                                               "brak_dostepu" | "wylaczony"; czeka(n): n-te czekanie na cudzą sesję
		zapisz(userId, profil | nil, zwolnij, gotowe(ok, powod)) — profil nil: tylko zwolnienie / odświeżenie sesji;
		                                               zwolnij = true: więcej ponowień (D.zapis.proby_wyjscie)
		5.12.2026 (panel admina, kopie pod kluczem D.zapis.kopie.klucz .. UserId):
		kopie(userId, gotowe(ok, lista | powod))     — { { czas, profil } } od najnowszej
		odloz(userId, obecny, gotowe(ok, powod))     — sama kopia obecnego profilu (23.12.2026, skrót testera), rekord bez zmian
		nowaGra(userId, obecny, gotowe(ok, powod))   — obecny do kopii, rekord bez profilu i sesji (nowy gracz)
		przywroc(userId, obecny | nil, gotowe(ok, powod)) — najnowsza kopia do rekordu (bez sesji), obecny do kopii
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local Z = {}

local function brakDostepu(blad: any): boolean
	local t = tostring(blad)
	return string.find(t, "StudioAccessToApisNotAllowed", 1, true) ~= nil
		or string.find(t, "API Services", 1, true) ~= nil
end

function Z.nowy(D, L, S)
	local o = { wylaczony = false, powod = nil }
	local G = D.zapis

	local function klucz(userId: number): string
		return G.klucz .. tostring(userId)
	end

	local function odstep(n: number): number
		return G.odstep_s * 2 ^ (n - 1) + (if S.los then S.los() * 0.25 else 0)
	end

	local function wylacz(powod: string)
		if not o.wylaczony then
			o.wylaczony = true
			o.powod = powod
			S.log("zapis wyłączony do końca sesji serwera: " .. powod .. " — gra działa w pamięci")
		end
	end

	-- wywołanie UpdateAsync z bramką budżetu zapytań; → ok, wynik
	local function aktualizuj(k: string, przeksztalc)
		return pcall(function()
			return S.magazyn:UpdateAsync(k, przeksztalc)
		end)
	end

	-- kolejka na klucz (B3): start(koniec) — operacja woła koniec() dokładnie raz, po swoim gotowe(…); następna
	-- operacja tego klucza zaczyna się dopiero wtedy (w kolejności zgłoszenia)
	local kolejki: { [string]: { any } } = {}
	local function wKolejce(k: string, start)
		local q = kolejki[k]
		if q ~= nil then
			table.insert(q, start)
			return
		end
		q = {}
		kolejki[k] = q
		local function koniec()
			local nast = table.remove(q, 1)
			if nast ~= nil then
				nast(koniec)
			else
				kolejki[k] = nil
			end
		end
		start(koniec)
	end

	-- odpowiedź dla wołającego, potem następna operacja klucza (błąd w odbiorcy nie zatrzymuje kolejki)
	local function oddaj(k: string, koniec, gotowe, a: any, b: any, c: any)
		local ok, blad = pcall(gotowe, a, b, c)
		if not ok then
			S.log(k .. ": błąd odbiorcy odpowiedzi: " .. tostring(blad))
		end
		koniec()
	end

	function o.wczytaj(userId: number, gotowe, czeka)
		local k = klucz(userId)
		wKolejce(k, function(koniec)
			local function proba(n: number, blokada: number)
				if o.wylaczony then
					oddaj(k, koniec, gotowe, "wylaczony", nil, o.powod)
					return
				end
				local budzet = if S.budzet then S.budzet() else nil -- nil: nie wiadomo — idziemy
				if budzet ~= nil and budzet < G.budzet_min and n <= G.proby then
					S.opoznij(1, function()
						proba(n + 1, blokada)
					end)
					return
				end
				local wynik, profil, powod = nil, nil, nil
				local teraz = S.teraz()
				local ok, blad = aktualizuj(k, function(stary)
					wynik, profil, powod = nil, nil, nil
					if stary ~= nil and type(stary) ~= "table" then
						wynik, powod = "zepsuty", "zly_rekord"
						return nil
					end
					local rekord = stary or {}
					local sesja = rekord.sesja
					if type(sesja) == "table" and sesja.serwer ~= S.zeton and type(sesja.czas) == "number"
						and teraz - sesja.czas < G.blokada_s then
						wynik, powod = "zajety", "swieza_sesja"
						return nil
					end
					if rekord.profil == nil then
						wynik = "nowy"
					else
						local m, pm = L.migrujProfil(D, rekord.profil)
						if m == nil then
							wynik, powod = "zepsuty", pm
							return nil
						end
						local c, pc = L.czystyProfil(D, m)
						if c == nil then
							wynik, powod = "zepsuty", pc
							return nil
						end
						wynik, profil = "ok", c
					end
					-- bierzemy sesję; profil zostaje taki, jak był (zapisze go dopiero zapis — bez zapisu częściowego)
					return { profil = rekord.profil, sesja = { serwer = S.zeton, czas = teraz }, zapisano = rekord.zapisano }
				end)
				if not ok then
					if brakDostepu(blad) then
						wylacz("brak dostępu do usług danych (Studio: ustawienia gry)")
						oddaj(k, koniec, gotowe, "brak_dostepu", nil, tostring(blad))
						return
					end
					if n < G.proby then
						S.opoznij(odstep(n), function()
							proba(n + 1, blokada)
						end)
					else
						S.log(string.format("wczytanie %s nie powiodło się po %d próbach: %s", k, n, tostring(blad)))
						oddaj(k, koniec, gotowe, "blad", nil, tostring(blad))
					end
					return
				end
				if wynik == "zajety" then
					if blokada < G.proby_blokady then
						if czeka then
							pcall(czeka, blokada + 1)
						end
						S.opoznij(G.czekaj_blokada_s, function()
							proba(n, blokada + 1)
						end)
					else
						S.log(k .. ": profil używa inny serwer (świeża sesja) — nie wczytujemy")
						oddaj(k, koniec, gotowe, "zajety", nil, powod)
					end
					return
				end
				if wynik == "zepsuty" then
					S.log(k .. ": zapisany profil odrzucony (" .. tostring(powod) .. ") — rekord nietknięty")
					oddaj(k, koniec, gotowe, "zepsuty", nil, powod)
					return
				end
				oddaj(k, koniec, gotowe, wynik, profil, nil)
			end
			proba(1, 0)
		end)
	end

	function o.zapisz(userId: number, profil, zwolnij: boolean, gotowe)
		local k = klucz(userId)
		if profil ~= nil then
			local c, pc = L.czystyProfil(D, profil)
			if c == nil then
				S.log(k .. ": profil do zapisu odrzucony (" .. tostring(pc) .. ") — nic nie zapisano")
				gotowe(false, pc)
				return
			end
			profil = c
		end
		-- zapis przy wyjściu (zwolnienie sesji) ponawiamy dłużej: niezwolniona sesja zamyka graczowi wejście na blokada_s
		local prob = if zwolnij then (G.proby_wyjscie or G.proby) else G.proby
		wKolejce(k, function(koniec)
			local function proba(n: number)
				if o.wylaczony then
					oddaj(k, koniec, gotowe, false, "wylaczony")
					return
				end
				local budzet = if S.budzet then S.budzet() else nil -- nil: nie wiadomo — idziemy
				if budzet ~= nil and budzet < G.budzet_min and n <= prob then
					S.opoznij(1, function()
						proba(n + 1)
					end)
					return
				end
				local powod = nil
				local teraz = S.teraz()
				local ok, wynik = aktualizuj(k, function(stary)
					powod = nil
					if stary ~= nil and type(stary) ~= "table" then
						powod = "zly_rekord"
						return nil
					end
					local rekord = stary or {}
					local sesja = rekord.sesja
					if type(sesja) == "table" and sesja.serwer ~= S.zeton then
						powod = "utracona_blokada"
						return nil
					end
					if type(rekord.profil) == "table" and type(rekord.profil.wersja) == "number"
						and rekord.profil.wersja > D.wersja_profilu then
						powod = "przyszla_wersja"
						return nil
					end
					return { profil = if profil ~= nil then profil else rekord.profil,
						sesja = if zwolnij then nil else { serwer = S.zeton, czas = teraz }, zapisano = teraz }
				end)
				if not ok then
					if brakDostepu(wynik) then
						wylacz("brak dostępu do usług danych (Studio: ustawienia gry)")
						oddaj(k, koniec, gotowe, false, "brak_dostepu")
						return
					end
					if n < prob then
						S.opoznij(odstep(n), function()
							proba(n + 1)
						end)
					else
						S.log(string.format("zapis %s nie powiódł się po %d próbach: %s", k, n, tostring(wynik)))
						oddaj(k, koniec, gotowe, false, "blad")
					end
					return
				end
				if wynik == nil then
					S.log(k .. ": zapis odmówiony (" .. tostring(powod) .. ")")
					oddaj(k, koniec, gotowe, false, powod or "odmowa")
					return
				end
				oddaj(k, koniec, gotowe, true, nil)
			end
			proba(1)
		end)
	end

	------------------------------------------------------------------ kopie zapasowe (5.12.2026, panel admina)
	-- Karol 5.12: „nowa gra” i „przywróć poprzedni zapis” z panelu admina (swiat/panel_admina, przez SerwerStanu
	-- i Sygnaly/ZapisAdmina). Kopie leżą pod kluczem G.kopie.klucz .. UserId w tym samym magazynie:
	--   { kopie = { { czas, profil }, … } (od najnowszej, najwyżej G.kopie.maks, w granicach G.kopie.limity), zapisano }
	-- Bez sesji — pisze je tylko serwer, który trzyma sesję gracza. Każda operacja idzie przez kolejkę swojego klucza.
	local function kluczKopii(userId: number): string
		return G.kopie.klucz .. tostring(userId)
	end

	-- jedno UpdateAsync w kolejce klucza, z budżetem i ponowieniami jak zapis; przeksztalc(stary) → nowy rekord albo
	-- nil (bez zapisu) i drugi wynik: powód odmowy (nil = w porządku); gotowe(ok, powod)
	local function operacja(k: string, przeksztalc, gotowe)
		wKolejce(k, function(koniec)
			local function proba(n: number)
				if o.wylaczony then
					oddaj(k, koniec, gotowe, false, "wylaczony")
					return
				end
				local budzet = if S.budzet then S.budzet() else nil
				if budzet ~= nil and budzet < G.budzet_min and n <= G.proby then
					S.opoznij(1, function()
						proba(n + 1)
					end)
					return
				end
				local powod = nil
				local ok, blad = aktualizuj(k, function(stary)
					local nowy, p = przeksztalc(stary)
					powod = p
					if p ~= nil then
						return nil
					end
					return nowy
				end)
				if not ok then
					if brakDostepu(blad) then
						wylacz("brak dostępu do usług danych (Studio: ustawienia gry)")
						oddaj(k, koniec, gotowe, false, "brak_dostepu")
						return
					end
					if n < G.proby then
						S.opoznij(odstep(n), function()
							proba(n + 1)
						end)
					else
						S.log(string.format("operacja %s nie powiodła się po %d próbach: %s", k, n, tostring(blad)))
						oddaj(k, koniec, gotowe, false, "blad")
					end
					return
				end
				if powod ~= nil then
					S.log(k .. ": odmowa (" .. tostring(powod) .. ")")
					oddaj(k, koniec, gotowe, false, powod)
					return
				end
				oddaj(k, koniec, gotowe, true, nil)
			end
			proba(1)
		end)
	end

	local function listaKopii(rekord)
		if type(rekord) == "table" and type(rekord.kopie) == "table" then
			return rekord.kopie
		end
		return {}
	end

	-- nowa kopia na początek listy; najstarsze odpadają (maks, potem limity rozmiaru — jedna zostaje zawsze)
	local function zKopia(lista, profil, czas: number)
		local w = {}
		if profil ~= nil then
			table.insert(w, { czas = czas, profil = profil })
		end
		for _, x in lista do
			if #w >= G.kopie.maks then
				break
			end
			table.insert(w, x)
		end
		while #w > 1 and L.zapisywalne(D, { kopie = w }, G.kopie.limity) == nil do
			table.remove(w)
		end
		return { kopie = w, zapisano = czas }
	end

	-- rekord gracza, który wolno nadpisać: bez sesji albo z sesją tego serwera, nie z nowszej wersji gry
	local function cudzyRekord(stary): string?
		if stary ~= nil and type(stary) ~= "table" then
			return "zly_rekord"
		end
		local rekord = stary or {}
		local sesja = rekord.sesja
		if type(sesja) == "table" and sesja.serwer ~= S.zeton then
			return "utracona_blokada"
		end
		if type(rekord.profil) == "table" and type(rekord.profil.wersja) == "number"
			and rekord.profil.wersja > D.wersja_profilu then
			return "przyszla_wersja"
		end
		return nil
	end

	-- o.kopie(userId, gotowe(ok, lista | powod)) — lista { { czas, profil } } od najnowszej; profil po migracji
	-- i sprawdzeniu jak przy wczytaniu (zła kopia jest pomijana)
	function o.kopie(userId: number, gotowe)
		local lista = {}
		operacja(kluczKopii(userId), function(stary)
			lista = {}
			if stary ~= nil and type(stary) ~= "table" then
				return nil, "zly_rekord_kopii"
			end
			for _, x in listaKopii(stary) do
				if type(x) == "table" and type(x.czas) == "number" then
					local m = L.migrujProfil(D, x.profil)
					local c = if m ~= nil then L.czystyProfil(D, m) else nil
					if c ~= nil then
						table.insert(lista, { czas = x.czas, profil = c })
					end
				end
			end
			return nil, nil
		end, function(ok: boolean, powod)
			gotowe(ok, if ok then lista else powod)
		end)
	end

	-- o.odloz(userId, obecny, gotowe(ok, powod)) — obecny profil na początek listy kopii; rekord gracza bez zmian
	function o.odloz(userId: number, obecny, gotowe)
		local c, pc = L.czystyProfil(D, obecny)
		if c == nil then
			gotowe(false, "zly_profil_" .. tostring(pc))
			return
		end
		local czas = S.teraz()
		operacja(kluczKopii(userId), function(stary)
			if stary ~= nil and type(stary) ~= "table" then
				return nil, "zly_rekord_kopii"
			end
			return zKopia(listaKopii(stary), c, czas), nil
		end, gotowe)
	end

	-- o.nowaGra(userId, obecny, gotowe(ok, powod)) — 1) obecny profil na początek listy kopii, 2) rekord gracza bez
	-- profilu i bez sesji: następne wczytanie = nowy gracz. Gdy kopia się nie zapisze, rekord zostaje nietknięty.
	function o.nowaGra(userId: number, obecny, gotowe)
		o.odloz(userId, obecny, function(ok: boolean, powod)
			if not ok then
				gotowe(false, powod)
				return
			end
			operacja(klucz(userId), function(stary)
				local p = cudzyRekord(stary)
				if p ~= nil then
					return nil, p
				end
				return { zapisano = S.teraz() }, nil
			end, gotowe)
		end)
	end

	-- o.przywroc(userId, obecny | nil, gotowe(ok, powod)) — najnowsza kopia wraca do rekordu gracza (bez sesji: gracz
	-- wchodzi od nowa), potem lista kopii: przywrócona zdjęta, a obecny profil (gdy jest) na początek, więc przywracanie
	-- da się cofnąć. Rekord przed listą: gdy padnie zmiana listy, kopia zostaje (nic nie ginie).
	function o.przywroc(userId: number, obecny, gotowe)
		local c = nil
		if obecny ~= nil then
			c = L.czystyProfil(D, obecny)
		end
		o.kopie(userId, function(ok: boolean, lista)
			if not ok then
				gotowe(false, lista)
				return
			end
			local w = lista[1]
			if w == nil then
				gotowe(false, "brak_kopii")
				return
			end
			operacja(klucz(userId), function(stary)
				local p = cudzyRekord(stary)
				if p ~= nil then
					return nil, p
				end
				return { profil = w.profil, zapisano = S.teraz() }, nil
			end, function(ok2: boolean, powod2)
				if not ok2 then
					gotowe(false, powod2)
					return
				end
				local czas = S.teraz()
				operacja(kluczKopii(userId), function(stary)
					local reszta, zdjeta = {}, false
					for _, x in listaKopii(stary) do
						if not zdjeta and type(x) == "table" and x.czas == w.czas then
							zdjeta = true
						else
							table.insert(reszta, x)
						end
					end
					return zKopia(reszta, c, czas), nil
				end, function(ok3: boolean, powod3)
					gotowe(true, if ok3 then nil else "lista_kopii_" .. tostring(powod3))
				end)
			end)
		end)
	end

	return o
end

return Z
