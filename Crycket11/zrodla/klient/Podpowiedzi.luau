-- Co gracz ma teraz zrobić: jedno zdanie na dole ekranu i strzałka nad celem. Liczy się kilka razy na sekundę.
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Wzory = require(Crycket:WaitForChild("Wzory"))
local Lobby = require(Crycket:WaitForChild("LobbyDane"))
local Swiat = require(Crycket:WaitForChild("Swiat"))
local Boisko = require(Crycket:WaitForChild("BoiskoDane"))
local Liczby = require(Crycket:WaitForChild("Liczby"))
local P = {}
local skrot = Liczby.skrot

local function maSkill(st)
	for _, k in Katalog.SKILLE do if not k.zawsze and (st.skille[k.id] or 0) > 0 then return true end end
	return false
end
local function pokonana(st, strefa) -- wpadł już zwierzak z tej strefy
	for _, p in Katalog.PETY do if p.strefa == strefa and st.odkryte and st.odkryte[p.id] then return true end end
	return false
end
local function nastepny(lista, mam) -- najtańsza rzecz, której gracz nie ma
	for _, x in lista do if not mam[x.id] and x.cena > 0 then return x end end
	return nil
end
-- → zdanie, cel strzałki w układzie lobby (albo nil)
function P.lobby(st, tryb, notatnik, dotyk)
	local sila = Wzory.silaRazem(st)
	local cel -- najmocniejsza strefa, którą już da się pokonać, a gdy żadna nowa: następna do zdobycia
	for i = #Katalog.STREFY, 1, -1 do
		local s = Katalog.STREFY[i]
		if pokonana(st, s.id) then break end
		cel = s
		if sila >= s.sila then break end
	end
	if notatnik then return nil, nil end -- mówi o tym zielony przycisk
	if #st.notesy > 0 and tryb ~= "trening" then return if dotyk then "TAP YOUR NOTEBOOK BELOW" else "PRESS 2 TO HOLD YOUR NOTEBOOK", nil end
	local tam = cel and Boisko.PILKA + Vector3.new(0, 0, Swiat.Z[cel.nr]) -- piłka czekająca na tym pasie
	if tryb == "trening" then
		if cel and sila < cel.sila then return "TRAIN TO " .. skrot(cel.sila) .. " POWER TO BEAT " .. cel.bramkarz:upper(), nil end
		if cel then return "STRONG ENOUGH! RUN TO " .. cel.nazwa, tam end
		return "", nil
	end
	if cel and sila >= cel.sila then return "YOU CAN BEAT " .. cel.bramkarz:upper() .. "! GO TO " .. cel.nazwa, tam end
	if cel and cel.nr == 1 then return if dotyk then "TAP THE GOAL BELOW TO TRAIN" else "PRESS 1 TO TRAIN YOUR KICK", nil end
	-- później: najpierw pierwszy notatnik, potem najtańsze ulepszenie, na które już stać
	if not maSkill(st) and st.monety >= Katalog.NOTATNIKI[1].cena then return "BUY A NOTEBOOK AND LEARN A SKILL!", Lobby.SKLEPY.notatniki.p end
	local bramka, but = nastepny(Katalog.BRAMKI, st.bramki), nastepny(Katalog.BUTY, st.buty)
	if bramka and st.monety >= bramka.cena then return "NEW GOAL: " .. bramka.nazwa:upper() .. " (+" .. skrot(bramka.kop) .. " PER KICK)", Lobby.SKLEPY.bramki.p end
	if but and st.monety >= but.cena then return "NEW BOOTS: " .. but.nazwa:upper(), Lobby.SKLEPY.buty.p end
	if cel then return "NEXT: " .. skrot(cel.sila) .. " POWER FOR " .. cel.nazwa, nil end
	return "", nil
end
function P.boisko(st, strefa, u, ma, dotyk) -- u 0–1: ile szczęścia już nabite
	local mocny = Wzory.czyGol(st, strefa)
	local dalej = Katalog.STREFY[strefa.nr + 1]
	if dalej and Wzory.czyGol(st, dalej) and u < 0.05 then return "YOU CAN BEAT " .. dalej.bramkarz:upper() .. "! RUN PAST THIS GOAL" end
	if not ma then return "GET THE BALL!" end
	if not mocny then return "TOO WEAK FOR " .. strefa.bramkarz:upper() .. ". TRAIN IN THE LOBBY!" end
	if u < 0.05 then return "RUN WITH THE BALL TO GROW YOUR LUCK" end
	if u < 0.999 then return "MORE LUCK = RARER PETS. KEEP RUNNING!" end
	return if dotyk then "MAX LUCK! TAP SHOOT!" else "MAX LUCK! PRESS E TO SHOOT!"
end
return P
