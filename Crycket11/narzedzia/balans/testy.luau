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
-- miejsca w zagrodzie: na każde jest cena, coraz wyższa
rowne(#K.CENY_MIEJSC, K.MIEJSCA_MAKS - K.MIEJSCA, "tyle cen, ile miejsc do kupienia")
for i = K.MIEJSCA, K.MIEJSCA_MAKS - 1 do
	spr(W.cenaMiejsca(i) == K.CENY_MIEJSC[i - K.MIEJSCA + 1] and (i == K.MIEJSCA or W.cenaMiejsca(i) > W.cenaMiejsca(i - 1)), "cena miejsca " .. i + 1)
end
rowne(W.cenaMiejsca(K.MIEJSCA_MAKS), nil, "więcej się nie da")

---------------------------------------------------------------- ładowanie szczęścia: szybszy kotek nabija wyraźnie szybciej
blisko(W.ladowanie(17), 17, "bez butów: tyle, ile przebiegł")
blisko(W.ladowanie(8), 8, "wolny chód: tyle, ile przeszedł") -- bez kary
for _, x in { 0, -5, 0 / 0 } do rowne(W.ladowanie(x), 0, "ładowanie z " .. tostring(x)) end
print("\nsekundy biegu do pełnego szczęścia (trawa / pustynia / candy)")
local poprz
for i = 0, #K.BUTY do
	local b = K.BUTY[i]
	local lad = W.ladowanie(W.szybkosc({ but = b and b.id }))
	if poprz then spr(lad > poprz * 1.06, b.id .. " ładują wyraźnie szybciej niż poprzednie", lad / poprz) end
	poprz = lad
	local w = {}
	for j, x in K.STREFY do w[j] = string.format("%5.1f", x.droga / lad) end
	print(string.format("%-6s x%.2f  %s", b and b.id or "bez", lad / 17, table.concat(w, " ")))
end
spr(poprz > 3 * 17, "najlepsze buty: ponad 3 razy szybciej")
spr(K.wg.STREFY.trawa.droga / 17 < 15, "pierwszy bieg na trawie do 15 s")
spr(K.wg.STREFY.candy.droga / poprz > 7, "na candy nawet najszybszy biegnie ponad 7 s, więc obrońcy zdążą")

---------------------------------------------------------------- klasa zwierzaka (barwa orbu)
for _, x in K.STREFY do
	local l = {}
	for _, p in K.PETY do
		if p.strefa == x.id then
			local nr = K.RZADKOSCI[p.rzadkosc].nr
			rowne(W.klasa(p.id, "zwykly", "normal"), nr, "zwykły " .. p.id) rowne(W.klasa(p.id, "zwykly", "small"), nr, "mały " .. p.id) rowne(W.klasa(p.id), nr, "domyślny " .. p.id)
			for i, w in K.WARIANTY do
				for j, r in K.ROZMIARY do
					local k = W.klasa(p.id, w.id, r.id)
					table.insert(l, { n = W.szansa(p.id, w.id, r.id), k = k, co = p.id .. "/" .. w.id .. "/" .. r.id })
					spr(k >= nr and k <= 5 and k % 1 == 0, "klasa nie niższa niż rodzaj", p.id, w.id, r.id, k)
					if p.rzadkosc == "common" then spr((k == 1) == (i == 1 and j <= 2), "szary tylko zwykły common", p.id, w.id, r.id, k) end
					if i > 1 then spr(k >= W.klasa(p.id, K.WARIANTY[i - 1].id, r.id), "lepszy wariant nie obniża klasy", p.id, w.id, r.id) end
					if j > 1 then spr(k >= W.klasa(p.id, w.id, K.ROZMIARY[j - 1].id), "większy nie obniża klasy", p.id, w.id, r.id) end
				end
			end
			spr(W.klasa(p.id, "diamond", "colossal") == 5, "diamentowy kolos zawsze złoty", p.id)
		end
	end
	table.sort(l, function(a, b) return if a.n ~= b.n then a.n < b.n else a.k < b.k end)
	for i = 2, #l do spr(l[i].k >= l[i - 1].k, "większe N nie ma niższej klasy", l[i - 1].co, l[i - 1].n, l[i].co, l[i].n) end
	for nr = 1, 5 do
		local ma = false
		for _, z in l do ma = ma or z.k == nr end
		spr(ma, "klasa " .. nr .. " istnieje w " .. x.id)
	end
end
local ep, le, co = K.RZADKOSCI.epic.kolor, K.RZADKOSCI.legendary.kolor, K.RZADKOSCI.common.kolor
spr(ep[3] > ep[1] and ep[1] > ep[2], "epic fioletowy") spr(le[1] > le[2] and le[2] > 2 * le[3], "legendary złoty") spr(math.max(co[1], co[2], co[3]) - math.min(co[1], co[2], co[3]) <= 20, "common szary")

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
local BEZ = W.ladowanie(17) -- droga na sekundę bez butów
g, t = nowy(), 1000
s = g.stan
local trawa = K.wg.STREFY.trawa
a("strefa", "trawa")
rowne(s.strefa, "trawa", "wejście")
ok, w = a("strzal", 99) -- po sekundzie
spr(ok and not w.gol and w.pet == nil and w.nabite < 1 + (trawa.maks - 1) * 0.25, "szczęście przycięte po sekundzie", w.nabite)
odmowa("Too fast", "strzal", 3)
s.sila = trawa.sila
t += K.STRZAL.odstep - 2 + trawa.droga / BEZ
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
local v, vv = W.ladowanie(W.szybkosc({ but = "but01" })), W.ladowanie(W.szybkosc(s))
spr(w.nabite < W.nabite("candy", (11 * v + vv) * 1.12 + vv) and w.nabite < 12, "szybsze buty liczą się od założenia", w.nabite)
-- kto uczciwie biegnie w swoich butach, temu serwer nic nie obcina; kto podaje więcej, dostaje tylko tyle, ile dało się nabiegać
for _, b in { false, "but01", "but05", "but12" } do
	for _, x in K.STREFY do
		for _, czesc in { 0.3, 0.6, 1 } do
			local h, c = nowy(), 500
			if b then h.stan.buty[b], h.stan.but = true, b end
			Akcje.wykonaj(h, c, "strefa", x.id)
			local lad = W.ladowanie(W.szybkosc(h.stan))
			local sek = x.droga * czesc / lad
			local droga = 0
			for _ = 1, math.floor(sek * 60 + 0.5) do droga += W.ladowanie(W.szybkosc(h.stan)) / 60 end -- jak pętla klienta
			local chce = W.nabite(x, droga)
			local _, r = Akcje.wykonaj(h, c + sek - 0.3, "strzal", chce) -- wejście szło do serwera o 0,3 s dłużej niż strzał
			spr(math.abs(r.nabite - chce) < 1e-9, "uczciwy bieg bez cięcia", b, x.id, czesc, r.nabite, chce)
			h = nowy()
			if b then h.stan.buty[b], h.stan.but = true, b end
			Akcje.wykonaj(h, c, "strefa", x.id)
			_, r = Akcje.wykonaj(h, c + sek * 0.5, "strzal", 1e9)
			spr(r.nabite <= W.nabite(x, x.droga * czesc * 0.5 * K.STRZAL.zapas + lad * K.STRZAL.sekundy) + 1e-9, "oszust dostaje najwyżej tyle, ile dało się nabiegać", b, x.id, czesc, r.nabite)
		end
	end
end
-- bieganie przez granicę pasów: każda zmiana pasa zeruje szczęście, powtórka tego samego pasa nie, zakupy się nie blokują
g, t = nowy(), 1000
s = g.stan
s.sila, s.monety, s.buty.but12, s.but = 1e9, 1e9, true, "but12"
local pelna = W.ladowanie(W.szybkosc(s))
a("strefa", "trawa")
t += 60
for i = 1, 8 do spr(Akcje.wykonaj(g, t + i * 0.05, "strefa", if i % 2 == 1 then "pustynia" else "trawa"), "szybkie zmiany pasa przechodzą", i) end
t += 0.45
spr(Akcje.wykonaj(g, t, "strefa", "candy"), "i jeszcze jedna") rowne(s.strefa, "candy", "liczy się ostatni pas")
for i = 1, 10 do spr(Akcje.wykonaj(g, t, "stan"), "zmiany pasa nie zjadają limitu akcji", i) end
g.tempo.akcja = nil
ok, w = Akcje.wykonaj(g, t + 0.2, "strzal", 99)
spr(ok and w.wymagana == K.wg.STREFY.candy.sila and w.nabite <= W.nabite("candy", 0.2 * pelna * K.STRZAL.zapas + pelna * K.STRZAL.sekundy) + 1e-9 and w.nabite < 3, "minuta na trawie nie daje szczęścia na candy", w.nabite)
odmowa("Too fast", "strzal", 99) -- zmiana pasa po strzale nie skraca przerwy
a("strefa", "trawa")
odmowa("Too fast", "strzal", 99)
t += 60
a("strefa", "pustynia")
local od = t
for _ = 1, 40 do t += 0.25 spr(Akcje.wykonaj(g, t, "strefa", "pustynia"), "powtórka pasa") end
ok, w = Akcje.wykonaj(g, od + 10, "strzal", 99)
rowne(w.nabite, K.wg.STREFY.pustynia.maks, "powtórzenie tego samego pasa nie zeruje biegu")
t += 60
a("strefa", nil)
t += 60
odmowa("Enter a zone first", "strzal", 99)
a("strefa", "candy")
ok, w = Akcje.wykonaj(g, t, "strzal", 99)
spr(w.nabite < 3, "czas na placu nie daje szczęścia", w.nabite)
n = 0
for _ = 1, 1000 do if Akcje.wykonaj(g, t, "strefa", if n % 2 == 0 then "trawa" else "candy") then n += 1 end end
spr(n <= 20, "zalew zmian pasa ma granicę", n)
g, t = nowy(), 5000
s = g.stan
s.sila = trawa.sila
a("strefa", "trawa")
t += 60
s.buty.but12, s.buty.but01 = true, true
-- kto trenuje, nie biega
a("strefa", nil) rowne(s.strefa, false, "wyjście")
s.but = false
t += 10
a("strefa", "candy")
for _ = 1, 60 do t += 0.9 Akcje.kop(g, t) end
ok, w = a("strzal", 99)
spr(w.nabite < 1 + 11 * 0.25, "trening nie nabija szczęścia", w.nabite)
s.buty.but12, s.but = true, "but12" -- w szybkich butach tak samo
t += 10
a("strefa", nil) a("strefa", "candy")
for _ = 1, 60 do t += 0.9 Akcje.kop(g, t) end
ok, w = a("strzal", 99)
spr(w.nabite <= W.nabite("candy", 2.1 * pelna), "trening w szybkich butach nie nabija szczęścia", w.nabite)
s.but = false
-- skill mnoży szczęście i dodaje siłę
t += 100
s.skille.klebek, s.skill = 1, "klebek"
ok, w = a("strzal", 12)
spr(w.nabite == 12 and w.szczescie == 24 and w.sila == W.silaRazem({ sila = s.sila, but = false, skill = "zwykly", poziom = s.poziom }) + K.wg.SKILLE.klebek.sila, "skill w strzale")

---------------------------------------------------------------- zagroda, plecak, dochód
g, t = nowy(true), 0
s = g.stan
rowne(s.miejsca, 5, "miejsca na start")
a("proba", { miejsca = 10 })
-- panel admina: komplet rzeczy, założone najlepsze, liczby z limitem; bez uprawnień nic z tego
do
	local h = nowy(true)
	local ok = Akcje.wykonaj(h, 1, "proba", { wszystko = "buty" }) and Akcje.wykonaj(h, 1, "proba", { wszystko = "bramki" }) and Akcje.wykonaj(h, 1, "proba", { wszystko = "skille", monety = 1e300, sila = 0 / 0 })
	spr(ok, "panel admina: akcje")
	local ile = 0
	for _ in h.stan.skille do ile += 1 end
	spr(h.stan.but == K.BUTY[#K.BUTY].id and h.stan.bramka == K.BRAMKI[#K.BRAMKI].id and ile == #K.SKILLE - 1 and h.stan.skille.zwykly == nil, "panel admina: komplet", h.stan.but, h.stan.bramka, ile)
	spr(h.stan.monety == 1e15 and h.stan.sila == 0, "panel admina: limit liczb", h.stan.monety, h.stan.sila)
	spr(Stan.doZapisu(h).admin == nil, "uprawnienie nie trafia do zapisu")
	local n = nowy(false)
	spr(not Akcje.wykonaj(n, 1, "proba", { wszystko = "buty" }) and next(n.stan.buty) == nil, "bez uprawnień panel nic nie daje")
end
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

---------------------------------------------------------------- powiększanie zagrody za monety
g, t = nowy(false), 0
s = g.stan
odmowa("Not enough coins", "zagroda", "powieksz")
s.monety = W.cenaMiejsca(5) - 1
odmowa("Not enough coins", "zagroda", "powieksz")
spr(s.miejsca == 5 and s.monety == W.cenaMiejsca(5) - 1, "odmowa nic nie zabiera")
for _, x in { "krolik", "krolik", "krolik", "krolik", "krolik", "kaczka", "lis", "kaczka" } do Stan.dodajZwierzaka(g, x, "zwykly", "normal") end
spr(#s.zagroda == 5 and #s.plecak == 3, "pięć w zagrodzie, reszta w plecaku")
s.monety += 1
Stan.zmienione(g)
ok, w = a("zagroda", "powieksz", 99) -- dodatkowy argument (np. cudza liczba miejsc) nic nie znaczy
spr(ok and w.miejsca == 6 and w.dochod == s.dochod and s.miejsca == 6 and s.monety == 0, "powiększenie", ok, w)
spr(#s.zagroda == 6 and s.zagroda[6].id == "lis" and #s.plecak == 2 and s.dochod == 5 * W.dochod("krolik") + W.dochod("lis"), "wolne miejsce bierze najlepszy z plecaka")
local zm = Stan.zmienione(g)
spr(zm.miejsca == 6 and zm.monety == 0 and #zm.zagroda == 6 and #zm.plecak == 2 and zm.dochod == s.dochod, "zmiany idą do klienta")
odmowa("Not enough coins", "zagroda", "powieksz")
s.monety = W.cenaMiejsca(6)
a("zagroda", "powieksz")
rowne(s.zagroda[7].uid, 6, "z dwóch takich samych starszy")
s.monety = W.cenaMiejsca(7)
a("zagroda", "powieksz")
local uklad = {}
for i, p in s.zagroda do uklad[i] = p.uid end
table.sort(uklad)
a("zagroda", "najlepsze")
local po = {}
for i, p in s.zagroda do po[i] = p.uid end
table.sort(po)
spr(#s.plecak == 0 and table.concat(uklad, " ") == table.concat(po, " "), "zgodne z „najlepsze”")
s.monety = W.cenaMiejsca(8)
ok, w = a("zagroda", "powieksz")
spr(ok and w.miejsca == 9 and #s.zagroda == 8, "pusty plecak: miejsce czeka")
_, gdzie = Stan.dodajZwierzaka(g, "krolik", "zwykly", "small")
spr(gdzie == "zagroda" and #s.zagroda == 9, "następny zwierzak staje na nowym miejscu")
s.monety = 1e15
local wydane = 0
for i = 9, 19 do
	wydane += W.cenaMiejsca(i)
	ok, w = a("zagroda", "powieksz")
	spr(ok and w.miejsca == i + 1, "miejsce " .. i + 1)
end
rowne(s.monety, 1e15 - wydane, "cena każdego miejsca")
odmowa("Your pen is already max size", "zagroda", "powieksz")
spr(s.miejsca == 20 and s.monety == 1e15 - wydane, "ponad 20 się nie da i nic nie kosztuje")
for _ = 1, 15 do Stan.dodajZwierzaka(g, "jez", "zwykly", "normal") end
spr(#s.zagroda == 20 and #s.plecak == 4, "dwadzieścia zwierzaków", #s.zagroda)
rowne(Stan.wczytaj(Stan.doZapisu(g), losowe(1)).stan.miejsca, 20, "miejsca zapisują się")
-- sto próśb naraz: płaci się za każde, najwyżej tyle, ile puści limit
g = nowy(false)
g.stan.monety = 2000
n = 0
for _ = 1, 100 do if Akcje.wykonaj(g, 50, "zagroda", "powieksz") then n += 1 end end
spr(n == 2 and g.stan.miejsca == 7 and g.stan.monety == 2000 - W.cenaMiejsca(5) - W.cenaMiejsca(6), "seria próśb kupuje tylko to, na co stać", n)
-- ustawienie do prób
g, t = nowy(true), 0
for _, p in { { 12, 12 }, { 99, 20 }, { -3, 5 }, { 7.9, 7 } } do
	a("proba", { miejsca = p[1] })
	rowne(g.stan.miejsca, p[2], "proba miejsca " .. p[1])
end
a("proba", { miejsca = 0 / 0 }) a("proba", { miejsca = "8" })
rowne(g.stan.miejsca, 7, "proba: śmieci")
a("proba", { miejsca = 20, pet = { "krolik" }, ile = 12 }) a("proba", { pet = { "jelen" } }) a("proba", { miejsca = 5 })
spr(#g.stan.zagroda == 5 and #g.stan.plecak == 8 and g.stan.zagroda[1].id == "jelen", "proba: mniejsza zagroda oddaje nadmiar do plecaka")
a("proba", { reset = true })
rowne(g.stan.miejsca, 5, "reset")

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
	local x = if los:NextNumber() < 0.1 then z(niespodzianki()) else z({ "buty", "bramki", "notatniki", "skille", "wstaw", "zdejmij", "najlepsze", "sprzedaj", "powieksz", z(id), math.floor(los:NextNumber() * 12) })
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
		spr(dobre and suma == s.dochod and s.monety >= 0 and s.monety == math.floor(s.monety) and #s.zagroda <= s.miejsca and s.miejsca >= 5 and s.miejsca <= 20 and #s.plecak <= K.PLECAK and #s.notesy <= K.NOTESY and (not s.but or s.buty[s.but]) and s.bramki[s.bramka], "stan po " .. i)
	end
end
spr(gole > 500, "w przypadkowych akcjach padały gole", gole)
spr(s.miejsca > 10, "w przypadkowych akcjach rosła zagroda", s.miejsca)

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
-- miejsca w zepsutym i w starym zapisie
for _, p in { { nil, 5 }, { 0 / 0, 5 }, { -4, 5 }, { "a", 5 }, { {}, 5 }, { true, 5 }, { 0, 5 }, { 8.7, 8 }, { 20, 20 }, { 21, 20 }, { 1e300, 20 }, { math.huge, 20 } } do
	local q = Stan.wczytaj({ miejsca = p[1], monety = 3 }, losowe(1)).stan
	spr(q.miejsca == p[2] and q.monety == 3 and (W.cenaMiejsca(q.miejsca) ~= nil) == (q.miejsca < 20), "miejsca z zapisu", p[1], q.miejsca)
end
local stary = { monety = 10, zagroda = {}, plecak = { { "kaczka", "zwykly", "normal" } } } -- zapis sprzed zmiany: dziesięć w zagrodzie, bez pola `miejsca`
for i = 1, 9 do stary.zagroda[i] = { "krolik", "zwykly", "normal" } end
stary.zagroda[10] = { "smoczek", "gold", "big" }
local q = Stan.wczytaj(kopia(stary), losowe(1))
spr(#q.stan.zagroda == 5 and #q.stan.plecak == 6 and q.stan.zagroda[1].id == "smoczek" and q.stan.dochod == W.dochod("smoczek", "gold", "big") + W.dochod("kaczka") + 3 * W.dochod("krolik"), "stary zapis: zostają najlepsze, nic nie ginie")
rowne(next(q.zmiany), nil, "po starym zapisie nic nie czeka")
local uidy = {}
for _, l in { q.stan.zagroda, q.stan.plecak } do for _, p in l do spr(not uidy[p.uid], "różne uid") uidy[p.uid] = true end end
local duzo = nowy(true)
Stan.ustaw(duzo, "miejsca", 20)
for i = 1, 120 do Stan.dodajZwierzaka(duzo, "skarabeusz", "rainbow", "colossal") end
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
-- na pasach widać się tak samo: układ lobby, z od +100 do −450
h.stan.strefa = "candy"
pub:stan(ola, h.stan, { strefa = "candy" })
pub:przyjmijPoz(ola, Vector3.new(-12, 0, -450), 7, 1, 3)
pub:wyslij()
rowne(poszlo[3][3]["-2"].strefa, "candy", "wpis mówi, na którym pasie jest gracz")
pub:stan(ola, h.stan, { strefa = "candy" }) -- wejście na pas nie gubi pozycji, która już przyszła
pub:wyslijPoz({ ala, ola })
spr(#poszlo == 4 and poszlo[4][2] == ala and poszlo[4][3]["-2"][1].Z == -450 and poszlo[4][3]["-2"][4] == 3 and math.abs(poszlo[4][3]["-2"][2] - 7 % (2 * math.pi)) < 1e-9, "pozycja z pasa idzie do innych")
pub:przyjmijPoz(ola, Vector3.new(-12, 0, -450), 7, 1, 3)
pub:wyslijPoz({ ala, ola })
rowne(#poszlo, 4, "ta sama pozycja z dużym kątem nie idzie drugi raz")
pub:przyjmijPoz(ola, Vector3.new(0, 0, -1500), 1) pub:przyjmijPoz(ola, Vector3.new(0, math.huge, 0), 1) pub:przyjmijPoz(ola, nil) pub:przyjmijPoz(ola, Vector3.new(0, 0, 0), "1")
pub:przyjmijPoz(ola, Vector3.new(0, 0, -300), 1, 0 / 0, math.huge)
pub:wyslijPoz({ ala })
spr(poszlo[5][3]["-2"][1].Z == -300 and poszlo[5][3]["-2"][3] == 0 and poszlo[5][3]["-2"][4] == 0, "śmieci w dodatkach to zera")
-- raz na sekundę idą wszyscy, także ci, którzy stoją (zgubiony pakiet, nowy gracz)
local nowa = { UserId = 33, DisplayName = "Nowa" }
local widzi = {}
local przedP = #poszlo
for _ = 1, 10 do pub:wyslijPoz({ ala, ola, nowa }) end
for i = przedP + 1, #poszlo do if poszlo[i][2] == nowa then for x in poszlo[i][3] do widzi[x] = (widzi[x] or 0) + 1 end end end
spr(widzi["11"] == 1 and widzi["-2"] == 1, "nowy gracz widzi stojących w ciągu sekundy", widzi["11"], widzi["-2"])
pub:wyszedl(ala)
pub:wyslij()
rowne(poszlo[#poszlo][3]["11"], false, "wyjście")
przedP = #poszlo
for _ = 1, 10 do pub:wyslijPoz({ ola, nowa }) end
for i = przedP + 1, #poszlo do spr(poszlo[i][3]["11"] == nil, "kto wyszedł, tego pozycja znika") end

print(string.format("\ntesty: %d dobrze, %d źle", dobrze, zle))
if zle > 0 then error("testy nie przechodzą") end
