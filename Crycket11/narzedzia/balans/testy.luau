-- Testy losowania, akcji serwera i zapisu na prawdziwych modułach gry. Kończy się błędem, gdy coś nie przechodzi.
local K, W = require(RS.Crycket.Katalog), require(RS.Crycket.Wzory)
local Stan, Akcje, Zapis, Publiczne = require(SERWER.Stan), require(SERWER.Akcje), require(SERWER.Zapis), require(SERWER.Publiczne)
local dobrze, zle = 0, 0
local function spr(tak, co, ...)
	if tak then dobrze += 1 return end
	zle += 1
	print("ŹLE: " .. co, ...)
end
local function rowne(a, b, co) spr(a == b, co, "jest", a, "miało być", b) end
local function blisko(a, b, co) spr(math.abs(a - b) <= 1e-9 * math.max(1, math.abs(b)), co, a, b) end

---------------------------------------------------------------- losowanie: ile wypadło kontra teoria (do 4,5 odchylenia)
local function zgodne(ile, p, n, co)
	local odch = math.sqrt(n * p * (1 - p))
	spr(math.abs(ile - n * p) <= 4.5 * odch + 1, co, "wypadło", ile, "oczekiwane", n * p)
end
local N = 200000
print("strefa / szczęście: wypadło w " .. N .. " losowaniach | teoria")
for _, p in { { "trawa", 1 }, { "trawa", 3 }, { "pustynia", 18 }, { "candy", 120 } } do
	local strefa, S = p[1], p[2]
	local los = losowe(1000 + S)
	local ile, war, roz, razem = {}, {}, {}, {}
	for _ = 1, N do
		local z = W.losujZwierzaka(strefa, S, los)
		ile[z.id] = (ile[z.id] or 0) + 1
		war[z.wariant] = (war[z.wariant] or 0) + 1
		roz[z.rozmiar] = (roz[z.rozmiar] or 0) + 1
		local k = z.id .. "/" .. z.wariant .. "/" .. z.rozmiar
		razem[k] = (razem[k] or 0) + 1
	end
	local suma, brzW, brzR, opis = 0, {}, {}, {}
	for _, z in W.szanseStrefy(strefa, S) do
		zgodne(ile[z.id] or 0, z.p, N, strefa .. " x" .. S .. " " .. z.id)
		table.insert(opis, string.format("%s %.3f%% | %.3f%%", z.id, (ile[z.id] or 0) / N * 100, z.p * 100))
		for _, w in K.WARIANTY do
			for _, r in K.ROZMIARY do
				local q = W.prawdopodobienstwo(z.id, w.id, r.id, S)
				suma += q
				brzW[w.id], brzR[r.id] = (brzW[w.id] or 0) + q, (brzR[r.id] or 0) + q
				zgodne(razem[z.id .. "/" .. w.id .. "/" .. r.id] or 0, q, N, "razem " .. z.id .. w.id .. r.id)
			end
		end
	end
	spr(math.abs(suma - 1) < 1e-9, "szanse sumują się do 1", suma)
	for _, w in K.WARIANTY do zgodne(war[w.id] or 0, brzW[w.id], N, "wariant " .. w.id) end
	for _, r in K.ROZMIARY do zgodne(roz[r.id] or 0, brzR[r.id], N, "wielkość " .. r.id) end
	print(string.format("%-8s x%-4d %s\n               diamond %.3f%% | %.3f%%   colossal %.3f%% | %.3f%%", strefa, S, table.concat(opis, "   "),
		(war.diamond or 0) / N * 100, brzW.diamond * 100, (roz.colossal or 0) / N * 100, brzR.colossal * 100))
end
for _, n in K.NOTATNIKI do
	local los, ile = losowe(n.nr), {}
	for _ = 1, N do
		local s = W.losujSkill(n, los)
		ile[s] = (ile[s] or 0) + 1
	end
	local suma = 0
	for _, w in n.szanse do suma += w end
	spr(math.abs(suma - 100) < 1e-9, n.id .. ": szanse w procentach dają 100", suma)
	for id, w in n.szanse do
		zgodne(ile[id] or 0, w / suma, N, n.id .. " " .. id)
		spr(math.abs(1 / W.szansaSkilla(n.id, id) - w / suma) < 0.06 * w / suma, "szansaSkilla " .. id)
	end
end
-- napis to zawsze szansa bazowa
for _, p in K.PETY do
	local z = W.losujZwierzaka(p.strefa, 500, losowe(p.nr))
	rowne(z.szansa, W.szansa(z.id, z.wariant, z.rozmiar, 1), "szansa bazowa")
end
rowne(W.napisSzansy(1.4), "1 in 1.4", "napis")
rowne(W.napisSzansy(12345), "1 in 12.34K", "napis")

---------------------------------------------------------------- katalog: porządek liczb
local function rosnie(lista, pole) for i = 2, #lista do spr(lista[i][pole] > lista[i - 1][pole], lista[i].id .. "." .. pole .. " rośnie") end end
rosnie(K.BUTY, "cena") rosnie(K.BUTY, "szybkosc") rosnie(K.BRAMKI, "cena") rosnie(K.BRAMKI, "kop") rosnie(K.NOTATNIKI, "cena")
rosnie(K.STREFY, "sila") rosnie(K.STREFY, "maks") rosnie(K.SKILLE, "szczescie") rosnie(K.SKILLE, "sila") rosnie(K.WARIANTY, "mnoznik") rosnie(K.ROZMIARY, "mnoznik")
for _, b in K.BUTY do spr(b.szczescie == nil, "buty nie dają szczęścia") end
-- późniejsza strefa zawsze daje więcej: średnio i w większości pojedynczych porównań, z każdym skillem
local function strefaDaje(strefa, S)
	local los, suma, l = losowe(5), 0, {}
	for i = 1, 20000 do
		l[i] = W.losujZwierzaka(strefa, S, los).dochod
		suma += l[i]
	end
	return suma / #l, l
end
print("\nśredni dochód zwierzaka przy pełnym szczęściu (trawa / pustynia / candy)")
for _, s in K.SKILLE do
	local sr, poprz = {}, nil
	for i, x in K.STREFY do
		local a, l = strefaDaje(x.id, W.szczescie(x, s))
		sr[i] = a
		if i > 1 then
			spr(a > 4 * sr[i - 1], x.id .. " daje więcej niż poprzednia", s.id, a, sr[i - 1])
			local lepsze = 0
			for j, d in l do if d > poprz[j] then lepsze += 1 end end
			spr(lepsze / #l > 0.8, x.id .. " wygrywa pojedyncze porównania", s.id, lepsze / #l)
		end
		poprz = l
	end
	print(string.format("%-8s %10.1f %10.1f %12.1f", s.id, sr[1], sr[2], sr[3]))
end

---------------------------------------------------------------- akcje
local function nowy(proby)
	local g = Stan.nowy(losowe(7))
	g.proby = proby
	return g
end
local function niespodzianki() return { 0, -1, 1.5, 0 / 0, math.huge, -math.huge, 1e308, "", "x", "buty", string.rep("a", 5000), true, false, {}, { 1 }, { buty = 1 } } end
local g = nowy(false)
local s, t = g.stan, 0
local function a(...) t += 1 return Akcje.wykonaj(g, t, ...) end
local function odmowa(powod, ...) local ok, w = a(...) spr(ok == false and w == powod, "odmowa „" .. powod .. "”", ok, w, ...) end
rowne(s.bramka, "bramka01", "bramka na start") rowne(s.but, false, "bez butów") rowne(s.skill, "zwykly", "bez skilla") rowne(s.strefa, false, "w lobby")
rowne(W.silaRazem(s), 0, "siła na start") rowne(W.szybkosc(s), 17, "szybkość na start") rowne(W.zaKopniecie(s), 1, "+1 za kopnięcie")
odmowa("Unknown action", "proba", { monety = 1e9 }) odmowa("Unknown action", "__index") odmowa("Unknown action", nil) odmowa("Unknown action", {})
odmowa("Not enough coins", "kup", "buty", "but01") odmowa("Already owned", "kup", "bramki", "bramka01") odmowa("Bad request", "kup", "buty", "bramka01") odmowa("Bad request", "kup", "robux", "but01")
odmowa("Not owned", "zaloz", "buty", "but01") odmowa("Not owned", "zaloz", "skille", "smok") odmowa("No notebook here", "otworzNotatnik", 1)
odmowa("Enter a zone first", "strzal", 3) odmowa("Bad request", "strefa", "ksiezyc")
for _, x in niespodzianki() do
	for _, y in niespodzianki() do
		spr(a("kup", x, y) == false, "kup śmieci") spr(a("zaloz", x, y) == false, "zaloz śmieci")
		spr(a("zagroda", x, y) == false, "zagroda śmieci") spr(a("otworzNotatnik", x) == false, "otworzNotatnik śmieci")
	end
	if x ~= false then spr(a("strefa", x) == false, "strefa śmieci", x) end
end
rowne(s.monety, 0, "śmieci nic nie dały")
rowne(Stan.zmienione(g), nil, "śmieci nic nie zmieniły")
-- kupowanie
s.monety = 1e6
local ok, w = a("kup", "buty", "but02")
spr(ok and w.zalozone and s.but == "but02" and s.monety == 1e6 - K.wg.BUTY.but02.cena, "zakup butów")
ok, w = a("kup", "buty", "but01")
spr(ok and not w.zalozone and s.but == "but02", "gorsze buty nie zakładają się same")
odmowa("Already owned", "kup", "buty", "but01")
spr(a("zaloz", "buty", "but01") and s.but == "but01", "zakładanie")
blisko(W.szybkosc(s), 17 * (1 + K.wg.BUTY.but01.szybkosc / 100), "szybkość z butów")
spr(a("kup", "bramki", "bramka03") and s.bramka == "bramka03" and W.zaKopniecie(s) == K.wg.BRAMKI.bramka03.kop, "bramka")
s.monety = 1e12
for _ = 1, K.NOTESY do spr(a("kup", "notatniki", "notes3"), "notatnik") end
odmowa("Too many notebooks", "kup", "notatniki", "notes3")
ok, w = a("otworzNotatnik", K.NOTESY)
spr(ok and w.nowy and s.skille[w.skill] == 1 and #s.notesy == K.NOTESY - 1 and w.rzadkosc == K.wg.SKILLE[w.skill].rzadkosc and w.szansa == W.szansaSkilla("notes3", w.skill), "otwarcie")
spr(a("zaloz", "skille", w.skill) and s.skill == w.skill, "skill założony")
spr(a("zaloz", "skille", "zwykly") and s.skill == "zwykly", "zwykły skill zawsze można założyć")
-- tempo akcji
local n = 0
for _ = 1, 100 do if Akcje.wykonaj(g, t, "stan") then n += 1 end end
spr(n <= 10, "najwyżej 10 akcji naraz", n)
t += 100
-- trening: tempo i poziomy
g = nowy()
s = g.stan
n = 0
for i = 0, 9999 do if Akcje.kop(g, i * 0.01) then n += 1 end end -- 100 s klikania sto razy na sekundę
spr(n <= 100 / 0.9 * 1.06 + 3 and n >= 100 / 0.9, "tempo kopnięć", n)
rowne(s.sila, n, "siła = kopnięcia")
local razem, p = 0, 1
while razem + W.xpMax(p) <= n do razem += W.xpMax(p) p += 1 end
rowne(s.poziom, p, "poziom") rowne(s.xp, n - razem, "reszta paska") rowne(s.xpMax, W.xpMax(p), "długość paska")
g = nowy()
n = 0
for i = 1, 500 do if Akcje.kop(g, i * 0.9 + 0.1 * math.sin(i * 7)) then n += 1 end end
rowne(n, 500, "uczciwe kopnięcia z drżeniem sieci przechodzą wszystkie")
-- strzał i szczęście
g, t = nowy(), 1000
s = g.stan
local trawa = K.wg.STREFY.trawa
a("strefa", "trawa")
rowne(s.strefa, "trawa", "wejście")
ok, w = a("strzal", 99) -- po sekundzie
spr(ok and not w.gol and w.pet == nil and w.nabite < 1 + (trawa.maks - 1) * 0.25, "szczęście przycięte po sekundzie", w.nabite)
odmowa("Too fast", "strzal", 3)
s.sila = trawa.sila
t += K.STRZAL.odstep - 2 + trawa.droga / 17
ok, w = a("strzal", 99)
spr(ok and w.gol and w.nabite == trawa.maks and w.szczescie == trawa.maks and #s.zagroda == 1 and w.pet.uid == s.zagroda[1].uid and w.pet.nowy and s.dochod == w.pet.dochod, "gol po pełnym biegu", w.nabite)
rowne(w.sila, trawa.sila, "siła równa wymaganej wystarcza") rowne(s.gole, 1, "gole")
t += 60
s.sila = trawa.sila - 1
ok, w = a("strzal", 3)
spr(ok and not w.gol, "o jeden za mało: brak gola")
for _, x in { "3", {}, true, 0 / 0, math.huge } do
	t += 60
	odmowa("Bad request", "strzal", x)
end
t += 60
ok, w = a("strzal", -5)
rowne(w.nabite, 1, "ujemne szczęście to 1")
-- przebieranie butów tuż przed strzałem nie przyspiesza przebytej drogi
t += 60
s.buty.but12, s.buty.but01 = true, true
a("zaloz", "buty", "but01") a("strefa", "candy")
t += 9
a("zaloz", "buty", "but12")
ok, w = a("strzal", 99)
local v = W.szybkosc({ but = "but01" })
spr(w.nabite < W.nabite("candy", (11 * v + W.szybkosc(s)) * 1.12 + W.szybkosc(s)), "szybsze buty liczą się od założenia", w.nabite)
-- kto trenuje, nie biega
a("strefa", nil) rowne(s.strefa, false, "wyjście")
s.but = false
t += 10
a("strefa", "candy")
for _ = 1, 60 do t += 0.9 Akcje.kop(g, t) end
ok, w = a("strzal", 99)
spr(w.nabite < 1 + 11 * 0.25, "trening nie nabija szczęścia", w.nabite)
-- skill mnoży szczęście i dodaje siłę
t += 100
s.skille.klebek, s.skill = 1, "klebek"
ok, w = a("strzal", 12)
spr(w.nabite == 12 and w.szczescie == 24 and w.sila == W.silaRazem({ sila = s.sila, but = false, skill = "zwykly", poziom = s.poziom }) + K.wg.SKILLE.klebek.sila, "skill w strzale")

---------------------------------------------------------------- zagroda, plecak, dochód
g, t = nowy(true), 0
s = g.stan
a("proba", { pet = { "krolik" }, ile = 9 }) a("proba", { pet = { "jelen", "gold", "big" } }) a("proba", { pet = { id = "smoczek" } })
rowne(#s.zagroda, 10, "zagroda pełna") rowne(#s.plecak, 1, "nadmiar w plecaku")
rowne(s.dochod, 9 * W.dochod("krolik") + W.dochod("jelen", "gold", "big"), "dochód")
local smok = s.plecak[1].uid
odmowa("The pen is full", "zagroda", "wstaw", smok) odmowa("Already in the pen", "zagroda", "wstaw", s.zagroda[1].uid) odmowa("Already in the backpack", "zagroda", "zdejmij", smok) odmowa("Not owned", "zagroda", "sprzedaj", 999)
spr(a("zagroda", "zdejmij", s.zagroda[1].uid) and a("zagroda", "wstaw", smok) and #s.zagroda == 10 and #s.plecak == 1, "zamiana")
rowne(s.dochod, 8 * W.dochod("krolik") + W.dochod("jelen", "gold", "big") + W.dochod("smoczek"), "dochód po zamianie")
a("proba", { pet = { "owca" } })
ok, w = a("zagroda", "najlepsze")
spr(ok and s.zagroda[1].id == "smoczek" and s.zagroda[2].id == "owca" and s.zagroda[3].id == "jelen" and w.dochod == s.dochod and #s.zagroda == 10 and #s.plecak == 2, "najlepsze")
local przed = s.monety
ok, w = a("zagroda", "sprzedaj", smok)
spr(ok and w.monety == W.dochod("smoczek") * K.SPRZEDAZ and s.monety == przed + w.monety and #s.zagroda == 9, "sprzedaż")
a("proba", { pet = { "kaczka" }, ile = 200 })
rowne(#s.plecak, K.PLECAK, "plecak ma granicę")
local _, gdzie, sprz = Stan.dodajZwierzaka(g, "krolik", "zwykly", "small")
spr(gdzie == "sprzedany" and sprz.monety == W.dochod("krolik", "zwykly", "small") * K.SPRZEDAZ, "najsłabszy sprzedaje się sam")
_, gdzie, sprz = Stan.dodajZwierzaka(g, "smoczek", "diamond", "colossal")
spr(gdzie == "plecak" and sprz.pet.id ~= "smoczek", "dobry zwierzak zostaje")
s.monety, g.reszta, s.dochod = 0, 0, 7
for _ = 1, 6000 do Stan.plyn(g, 1 / 60) end
spr(math.abs(s.monety - 700) <= 1, "monety za 100 s po 1/60 s", s.monety)
a("proba", { wymusPet = { "sfinks", "diamond", "colossal" }, sila = 1e9, tempo = true })
a("strefa", "trawa")
ok, w = a("strzal", 1)
spr(w.gol and w.pet.id == "sfinks" and w.pet.wariant == "diamond" and w.pet.nowy, "wymuszony zwierzak do prób")

---------------------------------------------------------------- 60 tys. przypadkowych akcji: nic się nie psuje
g, t = nowy(true), 0
s = g.stan
a("proba", { monety = 1e12, sila = 1e6 })
g.proby = false
local los = losowe(42)
local function z(l) return l[1 + math.floor(los:NextNumber() * #l)] end
local id = {}
for _, gr in { "BUTY", "BRAMKI", "SKILLE", "NOTATNIKI", "STREFY" } do for x in K.wg[gr] do table.insert(id, x) end end
table.sort(id)
local gole = 0
for i = 1, 60000 do
	t += los:NextNumber() * 3
	local nazwa = z({ "kup", "zaloz", "otworzNotatnik", "strefa", "strzal", "strzal", "zagroda", "zagroda", "kop" })
	local x = if los:NextNumber() < 0.1 then z(niespodzianki()) else z({ "buty", "bramki", "notatniki", "skille", "wstaw", "zdejmij", "najlepsze", "sprzedaj", z(id), math.floor(los:NextNumber() * 12) })
	local y = if los:NextNumber() < 0.5 then z(id) else math.floor(los:NextNumber() * (g.uid + 2))
	if nazwa == "kop" then Akcje.kop(g, t) else
		local o, r = Akcje.wykonaj(g, t, nazwa, x, y)
		if o == false then spr(type(r) == "string", "powód jest tekstem", nazwa, r) elseif nazwa == "strzal" and r.gol then gole += 1 end
	end
	Stan.plyn(g, 0.5)
	if i % 50 == 0 then
		local suma, uidy, dobre = 0, {}, true
		for _, p in s.zagroda do suma += p.dochod end
		for _, l in { s.zagroda, s.plecak } do for _, p in l do dobre = dobre and not uidy[p.uid] uidy[p.uid] = true end end
		spr(dobre and suma == s.dochod and s.monety >= 0 and s.monety == math.floor(s.monety) and #s.zagroda <= s.miejsca and #s.plecak <= K.PLECAK and #s.notesy <= K.NOTESY and (not s.but or s.buty[s.but]) and s.bramki[s.bramka], "stan po " .. i)
	end
end
spr(gole > 500, "w przypadkowych akcjach padały gole", gole)

---------------------------------------------------------------- zapis: tam i z powrotem, zepsute dane
local function kopia(x) -- tak jak DataStore: same dane, nowe tabele
	if type(x) ~= "table" then
		assert(type(x) == "number" and x == x or type(x) == "string" or type(x) == "boolean", "tego nie da się zapisać: " .. type(x))
		return x
	end
	local w, liczby, teksty = {}, 0, 0
	for k, q in x do
		if type(k) == "number" then liczby += 1 else teksty += 1 end
		w[k] = kopia(q)
	end
	assert(liczby == 0 or teksty == 0, "mieszane klucze")
	assert(liczby == #x, "dziury w liście")
	return w
end
local dane = kopia(Stan.doZapisu(g))
local h = Stan.wczytaj(kopia(dane), losowe(1))
local function tekst(x) -- porównanie bez względu na kolejność kluczy
	if type(x) ~= "table" then return tostring(x) end
	local l = {}
	for k, q in x do table.insert(l, tostring(k) .. "=" .. tekst(q)) end
	table.sort(l)
	return "{" .. table.concat(l, ",") .. "}"
end
rowne(tekst(Stan.doZapisu(h)), tekst(dane), "zapis i odczyt dają to samo")
rowne(h.stan.dochod, s.dochod, "dochód po wczytaniu")
rowne(next(h.zmiany), nil, "po wczytaniu nic nie czeka")
for _, zepsute in { 5, "x", {}, { monety = 0 / 0, sila = -5, poziom = "a", xp = 1e9, buty = 3, but = "but99", bramka = "x", skille = { smok = -1, x = 3 }, skill = "smok", zagroda = { 1, { "nic" }, { "krolik", "zwykly", "big" } }, plecak = "?" } } do
	local q = Stan.wczytaj(zepsute, losowe(1)).stan
	spr(q.monety == 0 and q.sila == 0 and q.poziom == 1 and q.but == false and q.bramka == "bramka01" and q.skill == "zwykly" and q.xp < q.xpMax, "zepsuty zapis daje grywalny stan")
end
local duzo = nowy(true)
for i = 1, 110 do Stan.dodajZwierzaka(duzo, "skarabeusz", "rainbow", "colossal") end
spr(#tekst(Stan.doZapisu(duzo)) < 20000, "zapis mieści się z zapasem w 4 MB", #tekst(Stan.doZapisu(duzo)))

---------------------------------------------------------------- DataStore: zamek, awarie, przejęcie
local zegar = 1000000
local sklep = { dane = {}, psuje = 0, wywolan = 0 }
function sklep.UpdateAsync(self, klucz, f)
	self.wywolan += 1
	if self.psuje > 0 then
		self.psuje -= 1
		error("502: awaria")
	end
	local n, uidy = f(self.dane[klucz] and kopia(self.dane[klucz]))
	if n == nil then return nil end
	assert(uidy == nil or type(uidy[1]) == "number")
	self.dane[klucz] = kopia(n)
	return n
end
local function serwer(nazwa) return Zapis.nowy({ sklep = sklep, id = nazwa, teraz = function() return zegar end, czekaj = function(x) zegar += x end, blad = function() end }) end
local A, B = serwer("A"), serwer("B")
local co, d = A:wczytaj(7)
spr(co == "ok" and d == nil and sklep.dane.User_7.sesja.id == "A", "nowy gracz")
rowne(A:zapisz(7, function() return dane end, false), "ok", "autozapis")
local przedB = zegar
co = B:wczytaj(7)
spr(co == "zajete" and zegar - przedB < 60, "drugi serwer nie wchodzi, póki pierwszy trzyma zamek", co)
rowne(B:zapisz(7, function() return { monety = 0 } end, true), "stracona", "obcy serwer nic nie nadpisze")
rowne(A:zapisz(7, function() return dane end, true), "ok", "wyjście")
rowne(sklep.dane.User_7.sesja, nil, "zamek oddany")
co, d = B:wczytaj(7)
spr(co == "ok" and tekst(d) == tekst(dane), "drugi serwer dostaje najnowsze dane")
zegar += Zapis.WAZNA + 1 -- B padł bez oddania zamka
co, d = A:wczytaj(7)
spr(co == "ok" and tekst(d) == tekst(dane), "porzucony zamek wygasa")
rowne(B:zapisz(7, function() return { monety = 0 } end, false), "stracona", "wskrzeszony serwer nie nadpisze")
sklep.psuje = 2
rowne(A:zapisz(7, function() return dane end, false), "ok", "ponowienie po awarii")
sklep.psuje = 99
rowne(A:zapisz(7, function() return dane end, false), "blad", "długa awaria")
sklep.psuje = 99
rowne((serwer("C"):wczytaj(8)), "blad", "awaria odczytu to nie pusty zapis")
sklep.psuje = 0
sklep.dane.User_9 = { wersja = Zapis.WERSJA + 1, dane = {} }
rowne((A:wczytaj(9)), "nowsza", "nowszy zapis zostaje nietknięty")
co = A:wczytaj(10)
A:oddaj(10)
spr(co == "ok" and sklep.dane.User_10.sesja == nil and sklep.dane.User_10.dane == nil, "gracz wyszedł w czasie wczytywania")
co, d = Zapis.nowy({ id = "plik" }):wczytaj(1)
spr(co == "ok" and d == nil, "bez sklepu działa w pamięci")
rowne(next(A.zajety), nil, "kolejka pusta")

---------------------------------------------------------------- to, co widzą inni
local poszlo = {}
local function zdarzenie(nazwa) return { FireAllClients = function(_, x) table.insert(poszlo, { nazwa, "wszyscy", x }) end, FireClient = function(_, kto, x) table.insert(poszlo, { nazwa, kto, x }) end } end
local pub = Publiczne.nowe(zdarzenie("P"), zdarzenie("Z"))
local ala, ola = { UserId = 11, DisplayName = "Ala" }, { UserId = -2, DisplayName = "Ola" }
pub:stan(ala, s, nil) pub:stan(ola, h.stan, nil)
pub:wyslij()
spr(#poszlo == 1 and poszlo[1][3]["11"].nazwa == "Ala" and poszlo[1][3]["-2"].poziom == h.stan.poziom and #poszlo[1][3]["11"].pety == #s.zagroda, "wpisy publiczne")
pub:stan(ala, s, { monety = 5, sila = 3 })
pub:wyslij()
rowne(#poszlo, 1, "same monety nikogo nie obchodzą")
pub:przyjmijPoz(ala, Vector3.new(1, 0, 2), 1, 0.5, 1)
pub:przyjmijPoz(ola, Vector3.new(0 / 0, 0, 2), 1, 0.5) pub:przyjmijPoz(ola, "x", 1) pub:przyjmijPoz(ola, Vector3.new(1e9, 0, 0), 1) pub:przyjmijPoz(ola, Vector3.new(1, 0, 0), 0 / 0)
pub:wyslijPoz({ ala, ola })
spr(#poszlo == 2 and poszlo[2][2] == ola and poszlo[2][3]["11"][4] == 1 and poszlo[2][3]["-2"] == nil, "pozycja idzie do innych, śmieci nie")
pub:przyjmijPoz(ala, Vector3.new(1, 0, 2), 1, 0.5, 1)
pub:wyslijPoz({ ala, ola })
rowne(#poszlo, 2, "kto stoi, ten nie wysyła")
pub:wyszedl(ala)
pub:wyslij()
rowne(poszlo[3][3]["11"], false, "wyjście")

print(string.format("\ntesty: %d dobrze, %d źle", dobrze, zle))
if zle > 0 then error("testy nie przechodzą") end
