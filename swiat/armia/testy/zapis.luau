-- Zapis graczy na udawanym magazynie: opóźnienia, awarie, dwa serwery naraz. Uruchamia go zapis.py (wkleja źródło modułu w miejsce znacznika).
local D0 = require("../gra/wspolne/Dane")
local R0 = require("../gra/wspolne/Rachunki")
local function modul(game, task, os, warn, require): any
--@ZAPIS@
end
------------------------------------------------------------------ udawany czas, wątki i magazyn
local teraz = 1000000
local watki = {}
local function uruchom(f, ...)
	table.insert(watki, { t = teraz, co = coroutine.create(f), a = { ... } })
end
local function krec(sek: number)
	local doo = teraz + sek
	while true do
		local naj
		for _, w in watki do if w.t <= doo and (not naj or w.t < naj.t) then naj = w end end
		if not naj then break end
		teraz = math.max(teraz, naj.t)
		local ok, s = coroutine.resume(naj.co, table.unpack(naj.a))
		if not ok then error(s) end
		naj.a = {}
		if coroutine.status(naj.co) == "dead" then table.remove(watki, table.find(watki, naj)) else naj.t = teraz + (s or 0) end
	end
	teraz = doo
end
local function kopia(x) if type(x) ~= "table" then return x end local w = {} for k, v in x do w[k] = kopia(v) end return w end
local baza = {} -- wspólny dla wszystkich serwerów
local function serwer(job: string)
	local s = { opoznienie = 0.3, awarie = 0, zywy = true, ostrzezenia = 0 }
	local sklep = {}
	function sklep:UpdateAsync(k, f)
		local op = s.opoznienie
		coroutine.yield(op)
		if not s.zywy then coroutine.yield(1e9) end
		if s.awarie > 0 then s.awarie -= 1; error("HTTP 503 (udawane)") end
		local n = f(kopia(baza[k]))
		if n ~= nil then baza[k] = kopia(n) end
		return n
	end
	local gra = { JobId = job }
	function gra:GetService(n)
		if n == "DataStoreService" then return { GetDataStore = function() return sklep end, GetOrderedDataStore = function() error("bez rankingu") end } end
		if n == "RunService" then return { IsStudio = function() return false end } end
		return { WaitForChild = function() return { WaitForChild = function(_, m) return m end } end }
	end
	s.Z = modul(gra, { wait = function(t) coroutine.yield(t or 0) end }, { time = function() return math.floor(teraz) end }, function() s.ostrzezenia += 1 end, function(m) return if m == "Dane" then D0 else R0 end)
	return s
end
local K = "gracz_7"
local ile = 0
local function sprawdz(tak, co) ile += 1; if not tak then error("NIE: " .. co, 2) end end

------------------------------------------------------------------ 1. nowy gracz, zapis i powrót na innym serwerze
local A, B = serwer("A"), serwer("B")
local p, wolno
uruchom(function() p, wolno = A.Z.wczytaj(7) end); krec(2)
sprawdz(wolno and p.rybki == 0, "nowy gracz dostaje czysty profil z zapisem")
p.rybki = 500; R0.dodaj(p, "box", 1); p.rekord = 4; p.etap = 5
uruchom(function() sprawdz(A.Z.zapisz(7, p), "autozapis") end); krec(2)
sprawdz(baza[K].p.rybki == 500 and baza[K].sesja.job == "A", "autozapis trzyma blokadę")
p.rybki = 900
uruchom(function() sprawdz(A.Z.zapisz(7, p, true), "zapis na wyjściu") end); krec(2)
sprawdz(baza[K].sesja == nil and baza[K].p.rybki == 900, "wyjście oddaje blokadę")
local q
uruchom(function() q, wolno = B.Z.wczytaj(7) end); krec(2)
sprawdz(wolno and q.rybki == 900 and q.koty["box:0:1"] == 1 and q.etap == 5, "powrót na innym serwerze ma wszystko")
------------------------------------------------------------------ 2. szybkie przejście: stary serwer jeszcze zapisuje
B.opoznienie = 6; q.rybki = 1200
uruchom(function() B.Z.zapisz(7, q, true) end)
A = serwer("A2")
local r; local t0 = teraz; local t1
uruchom(function() r, wolno = A.Z.wczytaj(7); t1 = teraz end); krec(40)
sprawdz(wolno and r.rybki == 1200, "czekamy na zapis ze starego serwera")
sprawdz(t1 - t0 < 12, "czekanie krótsze niż 12 s, było " .. (t1 - t0))
------------------------------------------------------------------ 3. serwer padł bez zapisu na wyjściu
r.rybki = 2000
uruchom(function() A.Z.zapisz(7, r) end); krec(5)
r.rybki = 2100 -- tego już nie zdążył zapisać
B = serwer("B2")
local s; t0 = teraz
uruchom(function() s, wolno = B.Z.wczytaj(7); t1 = teraz end); krec(60)
sprawdz(wolno and s.rybki == 2000, "po awarii gracz wraca z ostatnim zapisem i z włączonym zapisem")
sprawdz(t1 - t0 < 30, "po awarii czeka najwyżej pół minuty, było " .. (t1 - t0))
s.rybki = 3000
uruchom(function() sprawdz(B.Z.zapisz(7, s), "nowy serwer zapisuje") end); krec(2)
uruchom(function() sprawdz(A.Z.zapisz(7, r) == false, "spóźniony serwer nie nadpisuje") end); krec(20)
sprawdz(baza[K].p.rybki == 3000, "postęp z nowego serwera zostaje")
------------------------------------------------------------------ 4. spóźniony zapis już po wyjściu gracza z nowego serwera
uruchom(function() B.Z.zapisz(7, s, true) end); krec(2)
uruchom(function() sprawdz(A.Z.zapisz(7, r, true) == false, "stary serwer odbity także bez blokady") end); krec(20)
sprawdz(baza[K].p.rybki == 3000 and baza[K].sesja == nil, "nadal nowszy postęp")
------------------------------------------------------------------ 5. autozapis z ponowieniem nie zakłada blokady po wyjściu
local C = serwer("C")
local u
uruchom(function() u = C.Z.wczytaj(7) end); krec(2)
u.rybki = 3300; C.awarie = 1
uruchom(function() C.Z.zapisz(7, u) end) -- pierwsza próba pada, druga za półtorej sekundy
krec(0.35)
u.rybki = 3400
uruchom(function() C.Z.zapisz(7, u, true) end); krec(20)
sprawdz(baza[K].sesja == nil and baza[K].p.rybki == 3400, "po wyjściu nikt nie trzyma blokady")
------------------------------------------------------------------ 6. ten sam serwer: szybki powrót i stary autozapis
uruchom(function() u = C.Z.wczytaj(7) end); krec(2)
local stary = u; stary.rybki = 3500; C.opoznienie = 0.3
uruchom(function() C.Z.zapisz(7, stary, true) end); krec(1)
local v
uruchom(function() v = C.Z.wczytaj(7) end); krec(2)
v.rybki = 4000
uruchom(function() C.Z.zapisz(7, v) end); krec(2)
uruchom(function() C.Z.zapisz(7, stary) end); krec(10)
sprawdz(baza[K].p.rybki == 4000, "stary profil z tego samego serwera nie wraca")
uruchom(function() C.Z.zapisz(7, v, true) end); krec(2)
------------------------------------------------------------------ 7. magazyn leży: gramy bez zapisu, nic nie nadpisujemy
local E = serwer("E"); E.awarie = 99
local w, powod
uruchom(function() w, wolno, powod = E.Z.wczytaj(7) end); krec(90)
sprawdz(w and wolno == false and powod, "awaria magazynu: gra bez zapisu")
E.awarie = 0; w.rybki = 1
uruchom(function() sprawdz(E.Z.zapisz(7, w, true) == false, "profil bez zapisu nigdy nie trafia do magazynu") end); krec(5)
sprawdz(baza[K].p.rybki == 4000, "dane całe po awarii")
------------------------------------------------------------------ 8. śmieci w zapisie
baza[K].p.koty = { ["box:0:1"] = 2, ["triton:0:0"] = 1, ["usuniety:0:1"] = 3, ["loaf:1:2"] = 0, ["sock:0:9"] = 1, ["yarn:2:3"] = 1 }
baza[K].p.przedmioty = { spoon = 2, stary = 1 }; baza[K].p.przedmiot = "stary"
baza[K].p.rybki = -5; baza[K].p.etap = 99; baza[K].p.misje = { data = 1, l = { { id = "nieznana", cel = 1, ile = 0 } } }; baza[K].p.ustaw = "x"; baza[K].p.talia = { "usuniety:0:1", "box:0:1" }
uruchom(function() v, wolno = C.Z.wczytaj(7) end); krec(2)
local n = 0
for _ in v.koty do n += 1 end
sprawdz(wolno and n == 2 and v.koty["box:0:1"] == 2 and v.koty["yarn:2:3"] == 1, "nieznane koty znikają, znane zostają")
sprawdz(v.przedmiot == nil and v.przedmioty.spoon == 2 and v.przedmioty.stary == nil, "nieznany przedmiot znika")
sprawdz(v.rybki == 0 and v.etap == D0.OSTATNI + 1 and v.ustaw.muzyka == true and v.misje.data == 0, "liczby i ustawienia naprawione")
R0.poprawTalie(v)
sprawdz(#v.talia == 1 and R0.mocArmii(v) > 0 and R0.dochod(v) > 0, "talia i dochód liczą się bez błędu")
------------------------------------------------------------------ 9. „od nowa”: czysty profil naprawdę zastępuje stary
v.rybki = 777
local czysty, zapisany = C.Z.odNowa(v), false
uruchom(function() zapisany = C.Z.zapisz(7, czysty, true) end); krec(2)
sprawdz(zapisany and baza[K].p.rybki == 0 and baza[K].p.etap == 1 and baza[K].sesja == nil, "gra od nowa kasuje stary postęp i oddaje blokadę")
uruchom(function() sprawdz(C.Z.zapisz(7, v) == false, "spóźniony autozapis starego profilu odbity") end); krec(5)
uruchom(function() v, wolno = B.Z.wczytaj(7) end); krec(8)
sprawdz(wolno and v.rybki == 0 and v.wstep ~= true, "po powrocie gracz zaczyna od wstępu")
------------------------------------------------------------------ 10. zapis z wersji 74 (30 baz, bez par i bez snu) w nowej grze
local w74 = { wersja = 1, rybki = 5e9, etap = 31, rekord = 30, zycia = 2, zdobyte = 9e9, wygrane = 140, ulep = { sila = 50, armia = 22, pazury = 50, energia = 16, rybki = 20, szczescie = 12 },
	koty = { ["shark:1:1"] = 1, ["galaxy:1:1"] = 1, ["donut:2:1"] = 2, ["box:4:2"] = 1 }, talia = { "shark:1:1", "galaxy:1:1", "donut:2:1" }, ksiega = { box1 = true }, otwarte = { razem = 90, karton = 40 }, licznik = {}, przedmioty = { duck = 2 },
	przedmiot = "duck", pchniecia = 12, bezPolki = 3, dzien = { nr = 1, data = 5 }, prezenty = { data = 5, ile = 2 }, kody = { MEOW = true }, darmowe = {}, karnety = {}, szczescieDo = 0, oferta = { data = 5, kot = "chef", pudlo = 2, kupiony = false },
	ostatnio = 1, czas = 7000, wstep = true, krok = 20, swiat = 3, przyj = 0, misje = { data = 0, runda = 0, l = {} }, ustaw = { muzyka = false, dzwiek = true, auto = true, najlepsze = true } }
baza[K] = { p = kopia(w74) }
uruchom(function() v, wolno = B.Z.wczytaj(7) end); krec(8)
sprawdz(wolno and v.rybki == 5e9 and v.etap == 31 and v.rekord == 30 and v.zycia == 2 and v.koty["donut:2:1"] == 2 and v.przedmiot == "duck" and v.ustaw.muzyka == false, "postęp z wersji 74 zostaje")
sprawdz(type(v.pary) == "table" and v.sen.naj == 0 and v.sen.ile == 0, "nowe pola dopisane")
R0.poprawTalie(v)
sprawdz(#v.talia >= 3 and R0.mocArmii(v) > 0 and R0.dochod(v) > 0 and D0.swiat(v.etap) == 4, "stary gracz może iść do ogrodu")
------------------------------------------------------------------ 11. rada po przegranej: ruch, który najbardziej wzmocni gracza
local g = kopia(w74)
g.zycia, g.etap, g.rekord, g.rybki, g.ustaw = 0, 36, 35, 0, { najlepsze = true }
sprawdz(R0.najlepszyRuch(g, 1, 0.1) == "zycie" and R0.najlepszyRuch(g, 1, 0.9) ~= "zycie" and R0.najlepszyRuch(g, 2, 0.9) == "zycie", "utknął bez nowego życia: gra je proponuje, a gdy prawie wygrał, dopiero za drugim razem")
g.zycia = 9
sprawdz(R0.najlepszyRuch(g, 5, 0.1) == nil, "wszystkie życia zużyte i zero rybek: nie ma czego radzić")
local najP = 1
for i = 1, #D0.skrzynki do if R0.odblokowana(g, i) then najP = i end end
g.darmowe = { karton = 2, [D0.skrzynki[najP].id] = 3 }
local ruch, ileR = R0.najlepszyRuch(g, 1, 0.1)
sprawdz(ruch == "darmowe" and ileR == 3, "darmowe pudła przed ulepszeniami, ale tylko te na poziomie gracza")
g.darmowe, g.rybki = {}, R0.cenaUlepszenia("sila", 50) * 2.5
ruch, ileR = R0.najlepszyRuch(g, 1, 0.1)
sprawdz(ruch == "ulep" and ileR >= 2, "liczy, ile ulepszeń już można kupić")
g.ustaw.najlepsze, g.talia = false, { "box:4:2" }
sprawdz(R0.najlepszyRuch(g, 1, 0.1) == "talia", "słaba talia ułożona ręcznie: rada, żeby wziąć mocniejsze koty")
print("zapis: " .. ile .. " sprawdzeń, wszystko dobrze")
