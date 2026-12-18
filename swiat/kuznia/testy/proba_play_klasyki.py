#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba Play: dawne bronie zestawów jako przedmioty kuźni klasyk_* (Karol 18.12.2026, zadanie: stare bronie zestawów —
swiat/postacie/bronie_stare_zestawy_sklep.py). Jedna sesja, znacznik próby (SesjaPlay → tools/zapis_prob.py: prawdziwy
zapis gracza nietknięty).

    python -B swiat/kuznia/testy/proba_play_klasyki.py [--studio <id>] [--bez-zrzutow]

  C01 start: serwer kuźni gotowy, zgodność logiki
  C02 przygotowanie: Rybki, poziom, składniki Lasu, Bagna i Dżungli
  dla każdej broni (Wojownik: miecz i tarcza Lasu; Zwiadowca: łuk Lasu z kołczanem; Mag: kostur Bagna):
    Cx wykucie: klasa gracza (atrybut Class), składnik i ziarno wybrane symulacją L.plan / L.wykonaj (ten sam szczebel
       drabiny co przedmiot zwykły krainy) → haczyk wykuj_ziarno → egzemplarz klasyk_*
    Cx założenie: "zaloz" z okna → atrybut StrojKuzni_<klasa> z id, kot w świecie (KotyRasSwiatLokalne): broń „Bron”
       z siatką wzoru z ReplicatedStorage/BronieKlas, tarcza „Tarcza”, kołczan „Kolczan” przyspawany do UpperTorso;
       zrzut z bronią w łapie (atrybut PrzymiarkaAdmina tylko na czas zrzutu, jak w panelu admina)
  C09 Index: zakładka ITEMS, kraina Las (Zwiadowca): kafle Item_klasyk_* zamiast starych id, ikona wykutego łuku z
      Shared.IkonyPrzedmiotow; zrzut
  C10 konsola bez błędów kuźni, stanu, strojów i kota
Wynik: testy/wynik_play_klasyki.json (bez nazwy konta; nie do repozytorium), zrzuty: testy/klatki_klasyki/*.jpg.
"""
import argparse
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TESTY = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TESTY)))
sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2", "testy"))
sys.path.insert(0, TESTY)
from sesja_play import SesjaPlay  # noqa: E402
import proba_play as PP  # noqa: E402

KLATKI = os.path.join(TESTY, "klatki_klasyki")
SRV, KL = PP.SRV, PP.KL

# (kod, klasa gry, klasa kuźni, id, kraina, slot, zrzut) — kolejność ważna: miecz przed tarczą (bez broni w ręku
# kuźnia zamienia slot OffHand na Weapon, D-280)
BRONIE = (
    ("C03", "Warrior", "wojownik", "klasyk_rycerz_las_miecz", "las", "Weapon", None),
    ("C04", "Warrior", "wojownik", "klasyk_rycerz_las_tarcza", "las", "OffHand", "01_wojownik_miecz_tarcza"),
    ("C05", "Scout", "zwiadowca", "klasyk_zwiadowca_las_luk", "las", "Weapon", "02_zwiadowca_luk"),
    ("C06", "Mage", "mag", "klasyk_kot_mag_bagno_kostur", "bagno", "Weapon", "04_mag_kostur"),
    ("C07", "Scout", "zwiadowca", "klasyk_zwiadowca_dzungla_sztylet", "dzungla", "Weapon", "05_zwiadowca_sztylet"),
)

KODY = {
    "przygotuj": SRV + '''
local M = workspace.Kuznia.Moduly
local D = require(M.DaneKuzni)
SG.SterowanieSerwera:Invoke("przyznaj", g, { zloto = 300000, doswiadczenie = 1000000 })
local wsad = {}
for _, s in D.skladniki do
	if s.kraina == "las" or s.kraina == "bagno" or s.kraina == "dzungla" then wsad[s.id] = 40 end
end
local a = SK:Invoke("daj_skladniki", g, wsad)
local E = workspace.KowalProba.Kuznia.E
g.Character:PivotTo(CFrame.new(E.Position + Vector3.new(0, 3, 5)))
task.wait(0.5)
return js({ poziom = g:GetAttribute("Level"), rybki = g:GetAttribute("Gold"), ok = a and a.ok })''',
    # wykucie celu: składnik krainy (każda pozycja po kolei) i ziarno, przy których L.wykonaj daje __CEL__; premia
    # drzewka i poziom jak w serwerze (wykuj)
    "wykuj": SRV + '''
local CEL, KRAINA, SLOT, KLASA = "__CEL__", "__KRAINA__", "__SLOT__", "__KLASA__"
local M = workspace.Kuznia.Moduly
local L, D = require(M.LogikaKuzni), require(M.DaneKuzni)
g:SetAttribute("Class", KLASA)
task.wait(0.6)
local st = SK:Invoke("stan", g)
local klasa = D.klasyGracza[KLASA]
local premia, jest = {}, false
for i = 2, #D.rzadkosci.kolejnosc do
	local r = D.rzadkosci.kolejnosc[i]
	local v = g:GetAttribute(D.szanse.drzewko.atrybut .. r)
	if type(v) == "number" and v > 0 then premia[r] = v jest = true end
end
local poziom = g:GetAttribute("Level") or 1
local znalezione, proby = nil, {}
for _, s in D.skladniki do
	if s.kraina == KRAINA and not znalezione then
		local wsad = { [s.id] = 4 }
		local ok, pl = L.plan(D, st.dane, klasa, KRAINA, SLOT, wsad, { [KRAINA] = 99 }, poziom, if jest then premia else nil)
		table.insert(proby, s.id .. ":" .. (if ok then "plan" else tostring(pl)))
		if ok then
			for z = 1, 4000 do
				local r = Random.new(z)
				local losy = {}
				for i = 1, 6 + 2 * #D.statystyki do losy[i] = r:NextNumber() end
				local _n, e = L.wykonaj(D, st.dane, pl, wsad, losy, 0)
				if e and e.id == CEL then znalezione = { ziarno = z, wsad = wsad, skladnik = s.id } break end
			end
		end
	end
end
if not znalezione then return js({ ok = false, powod = "brak_ziarna", proby = proby, klasa = klasa }) end
local w = SK:Invoke("wykuj_ziarno", g, znalezione.ziarno, KRAINA, SLOT, znalezione.wsad)
return js({ ok = w.ok, powod = w.powod, tekst = w.tekst, ziarno = znalezione.ziarno, skladnik = znalezione.skladnik, klasa = klasa,
	przedmiot = w.przedmiot and { id = w.przedmiot.id, uid = w.przedmiot.uid, kraina = w.przedmiot.kraina,
	rzadkosc = w.przedmiot.rzadkosc, poziom = w.przedmiot.poziom } })''',
    # założenie z okna i kot w świecie po przebudowie (broń „Bron”, tarcza „Tarcza”, kołczan „Kolczan”)
    "zaloz": KL + '''
local UID, CEL, KLASA, SLOT = "__UID__", "__CEL__", "__KLASAK__", "__SLOT__"
local RS = game:GetService("ReplicatedStorage")
local p = game:GetService("Players").LocalPlayer
local r = w("zaloz", UID)
local f = workspace:FindFirstChild("KotyRasSwiatLokalne")
local wzor = RS.BronieKlas:FindFirstChild(CEL)
local kot, el
for _ = 1, 30 do
	task.wait(0.3)
	kot = f and f:FindFirstChild(p.Name)
	el = kot and (if SLOT == "OffHand" then kot:FindFirstChild("Tarcza") else kot:FindFirstChild("Bron"))
	local h = el and (if el:IsA("BasePart") then el else el:FindFirstChild("Handle"))
	if h and wzor and h.MeshId == wzor.Handle.MeshId then break end
end
local h = el and (if el:IsA("BasePart") then el else el:FindFirstChild("Handle"))
local k = kot and kot:FindFirstChild("Kolczan")
local sp = k and k:FindFirstChild("SpawKolczana")
local ut = kot and kot:FindFirstChild("UpperTorso")
return js({ ok = r.ok, powod = r.powod, stroj = p:GetAttribute("StrojKuzni_" .. KLASA), kot = kot ~= nil,
	siatka = h and h.MeshId, wzor = wzor and wzor.Handle.MeshId, tekstura = h and h.TextureID ~= "",
	kolczan = k ~= nil, kolczanSiatka = k and k.MeshId, kolczanWzor = wzor and wzor:FindFirstChild("Kolczan") and wzor.Kolczan.MeshId,
	spawKolczana = sp and sp.Part0 and sp.Part0.Name, kolczanOdTulowia = (k and ut) and (k.Position - ut.Position).Magnitude,
	kolczanZaPlecami = (k and ut) and ut.CFrame:PointToObjectSpace(k.Position).Z })''',
    "przymiarka": PP.H + 'g:SetAttribute("PrzymiarkaAdmina", __WART__) task.wait(1.5) return "ok"',
    # broń w łapie widoczna (przymiarka admina) — część „Bron” kota w świecie nieprzezroczysta
    "widac": '''
local p = game:GetService("Players").LocalPlayer
local kot = workspace.KotyRasSwiatLokalne:FindFirstChild(p.Name)
local b = kot and kot:FindFirstChild("Bron")
local h = b and b:FindFirstChild("Handle")
local rh = kot and kot:FindFirstChild("RightHand")
return game:GetService("HttpService"):JSONEncode({ bron = h ~= nil, przezr = h and h.Transparency,
	odLapy = (h and rh) and (h.Position - rh.Position).Magnitude })''',
    # kadr: kot na otwartym terenie (z dala od jasnego wnętrza kuźni; miejsce szukane promieniami raz na sesję,
    # zapamiętane w atrybucie klienta), kamera z przodu lub z tyłu, lekko z boku
    "kamera": '''
local p = game:GetService("Players").LocalPlayer
local ch = p.Character
local hrp = ch.HumanoidRootPart
local P, F = p:GetAttribute("ProbaKadrP"), p:GetAttribute("ProbaKadrF")
if not P then
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Exclude
	op.FilterDescendantsInstances = { ch, workspace.KotyRasSwiatLokalne }
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	rp.FilterDescendantsInstances = { ch, workspace.KotyRasSwiatLokalne }
	local o = hrp.Position
	for _, r in { 24, 34, 46, 60 } do
		for a = 0, 330, 30 do
			local x, z = o.X + r * math.cos(math.rad(a)), o.Z + r * math.sin(math.rad(a))
			local h = workspace:Raycast(Vector3.new(x, o.Y + 80, z), Vector3.new(0, -160, 0), rp)
			if h and h.Instance.CanCollide and h.Normal.Y > 0.9 then
				local q = h.Position + Vector3.new(0, 3, 0)
				local f = Vector3.new(math.cos(math.rad(a + 90)), 0, math.sin(math.rad(a + 90)))
				local k1, k2 = q + f * 7 + Vector3.new(0, 1.6, 0), q - f * 7 + Vector3.new(0, 1.6, 0)
				local s = q + Vector3.new(0, 0.7, 0)
				if #workspace:GetPartBoundsInRadius(q + Vector3.new(0, 2.6, 0), 5, op) == 0
					and #workspace:GetPartBoundsInRadius(k1, 2, op) == 0 and #workspace:GetPartBoundsInRadius(k2, 2, op) == 0
					and not workspace:Raycast(s, k1 - s, rp) and not workspace:Raycast(s, k2 - s, rp) then
					P, F = q, f
					break
				end
			end
		end
		if P then break end
	end
	if P then p:SetAttribute("ProbaKadrP", P) p:SetAttribute("ProbaKadrF", F) end
end
if P then
	ch:PivotTo(CFrame.lookAt(P, P + F))
	task.wait(1.5)
end
local cf = hrp.CFrame
local c = hrp.Position + Vector3.new(0, 0.5, 0)
local k = c + cf.LookVector * (__PRZOD__) + cf.RightVector * (__BOK__) + Vector3.new(0, 1.4, 0)
return string.format("%f,%f,%f,%f,%f,%f", k.X, k.Y, k.Z, c.X, c.Y, c.Z)''',
    "index_otworz": ('local p = game:GetService("Players").LocalPlayer local g = p.PlayerGui:WaitForChild("OknoIndeksu", 10) '
                     'if not g then return "brak" end if not g.Enabled then game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("Index") '
                     'task.wait(1) end return tostring(g.Enabled)'),
    "index_zamknij": ('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("OknoIndeksu") '
                      'if g and g.Enabled then game:GetService("ReplicatedStorage").HUDButtonPressed:Fire("Index") end return "ok"'),
    "index_kafle": '''
local HS = game:GetService("HttpService")
local Ik = require(game:GetService("ReplicatedStorage").Shared.IkonyPrzedmiotow)
local IP = require(game:GetService("ReplicatedStorage").Shared.IndeksPrzedmioty)
local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("OknoIndeksu")
local l = g and g.Holder.Panel.Wnetrze.List
local klasyki, stare, ikony, grupy = {}, {}, {}, {}
local STARE = { zwiadowca_sztylet = true, zwiadowca_luk = true, zwiadowca_las_luk = true, zwiadowca_las_sztylet = true }
for _, d in (l and l:GetDescendants() or {}) do
	if d.Name:find("^Item_") then
		local id = d.Name:sub(6)
		if id:find("^klasyk_") then
			table.insert(klasyki, id)
			local ic = d:FindFirstChild("Icon")
			if ic then ikony[id] = { obraz = ic.Image, wzor = Ik[id] } end
		end
		if STARE[id] then table.insert(stare, id) end
	end
end
for _, d in (l and l:GetChildren() or {}) do
	if d:IsA("GuiObject") then table.insert(grupy, d.Name) end
end
local wDanych, stareWDanych = 0, 0
for _, p in IP.przedmioty do
	if p.id:find("^klasyk_") then wDanych += 1 end
	if STARE[p.id] or p.id == "rycerz_miecz" or p.id == "kot_mag_kostur" then stareWDanych += 1 end
end
return HS:JSONEncode({ otwarte = g and g.Enabled, klasyki = klasyki, stare = stare, ikony = ikony, grupy = grupy,
	wDanych = wDanych, stareWDanych = stareWDanych })''',
}


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--bez-zrzutow", action="store_true")
    a = ap.parse_args()
    wyniki, oceny = {}, []
    os.makedirs(KLATKI, exist_ok=True)

    def ocen(nazwa, warunek, opis=""):
        oceny.append((nazwa, bool(warunek), opis))
        print("  %s %s %s" % ("TAK" if warunek else "NIE", nazwa, str(opis)[:500]), flush=True)

    with SesjaPlay(a.studio) as S:
        def luau(nazwa, dm, kod=None):
            t = S.luau(kod or KODY.get(nazwa) or PP.KODY[nazwa], dm, timeout=240).strip()
            try:
                v = json.loads(t[t.index("{"):]) if "{" in t else t
            except ValueError:
                v = {"blad": t[:1500]}
            wyniki[nazwa] = v
            return v

        def zrzut(plik, przod, bok):
            if a.bez_zrzutow:
                return
            kod = KODY["kamera"].replace("__PRZOD__", str(przod)).replace("__BOK__", str(bok))
            k = [float(x) for x in S.luau(kod, "Client").strip().split(",")]
            try:
                S.zrzut(k[:3], k[3:]).save(os.path.join(KLATKI, plik + ".jpg"), quality=88)
            except Exception as e:  # noqa: BLE001
                print("  zrzut %s: %s" % (plik, e))

        try:
            c = luau("czekaj", "Server")
            ocen("C01 start", c.get("ok") and str(c.get("zgodnosc", "")).startswith("ok"), json.dumps(
                {k: c.get(k) for k in ("zgodnosc", "walki", "klasa", "poziom")}, ensure_ascii=False))
            if not c.get("ok"):
                raise RuntimeError("serwer kuźni nie wstał")
            klasa0 = c.get("klasa")
            pr = luau("przygotuj", "Server")
            ocen("C02 przygotowanie", pr.get("ok"), json.dumps(pr, ensure_ascii=False))
            for kod, klasa_gry, klasa_k, cel, kraina, slot, plik in BRONIE:
                wk = luau("wykuj_" + kod, "Server", KODY["wykuj"].replace("__CEL__", cel).replace("__KRAINA__", kraina)
                          .replace("__SLOT__", slot).replace("__KLASA__", klasa_gry))
                prz = wk.get("przedmiot") or {}
                ocen(kod + " wykucie " + cel, wk.get("ok") and prz.get("id") == cel and prz.get("kraina") == kraina,
                     json.dumps(wk, ensure_ascii=False))
                if not prz.get("uid"):
                    continue
                zl = luau("zaloz_" + kod, "Client", KODY["zaloz"].replace("__UID__", prz["uid"]).replace("__CEL__", cel)
                          .replace("__KLASAK__", klasa_k).replace("__SLOT__", slot))
                luk = "_luk" in cel
                ok_luk = (not luk) or (zl.get("kolczan") and zl.get("spawKolczana") == "UpperTorso"
                                       and zl.get("kolczanSiatka") == zl.get("kolczanWzor")
                                       and (zl.get("kolczanOdTulowia") or 9) < 1.6)
                ocen(kod + " założenie i kot w świecie", zl.get("ok") and cel in str(zl.get("stroj") or "").split(",")
                     and zl.get("kot") and zl.get("siatka") and zl.get("siatka") == zl.get("wzor") and zl.get("tekstura")
                     and ok_luk, json.dumps(zl, ensure_ascii=False))
                if plik:
                    # broń w łapie tylko w przymiarce admina (D-244: w świecie schowana) — na czas zrzutu
                    napis = cel if slot == "Weapon" else "klasyk_rycerz_las_miecz," + cel
                    luau("przymiarka", "Server", KODY["przymiarka"].replace("__WART__", '"%s"' % napis))
                    zrzut(plik, 3.0, 6.5)   # z prawego boku kota, lekko z przodu: broń w prawej łapie
                    wd = luau("widac_" + kod, "Client", KODY["widac"])
                    ocen(kod + " broń w łapie (przymiarka)", wd.get("bron") and wd.get("przezr") == 0
                         and wd.get("odLapy") is not None and wd["odLapy"] < 2.5, json.dumps(wd, ensure_ascii=False))
                    if luk:
                        zrzut("03_zwiadowca_kolczan_na_plecach", -5.5, 1.8)
                    luau("przymiarka", "Server", KODY["przymiarka"].replace("__WART__", "nil"))
            # Index: Zwiadowca, kraina Las — kafle klasyk_* zamiast starych broni zestawów, ikona wykutego łuku
            luau("wykuj_klasa", "Server", PP.H + 'g:SetAttribute("Class", "Scout") task.wait(0.6) return "{}"')
            ok_o = S.luau(KODY["index_otworz"], "Client").strip()
            time.sleep(1.0)
            S.klik("OknoIndeksu.Holder.Panel.TabItems")
            time.sleep(1.0)
            S.klik("OknoIndeksu.Holder.Panel.Wnetrze.RealmTabs.Realm_las")
            time.sleep(1.5)
            ix = luau("index_kafle", "Client")
            # lista przewinięta do grupy MORE WEAPONS (tam są bronie klasyk_* — poza zestawami)
            S.luau('local l = game:GetService("Players").LocalPlayer.PlayerGui.OknoIndeksu.Holder.Panel.Wnetrze.List '
                   'local g = l:FindFirstChild("Set_MORE WEAPONS") if g then l.CanvasPosition = Vector2.new(0, '
                   'g.AbsolutePosition.Y - l.AbsolutePosition.Y + l.CanvasPosition.Y - 8) end task.wait(0.6) return "ok"', "Client")
            if not a.bez_zrzutow:
                try:
                    S.zrzut().save(os.path.join(KLATKI, "06_index_las_zwiadowca.jpg"), quality=88)
                except Exception as e:  # noqa: BLE001
                    print("  zrzut index:", e)
            S.luau(KODY["index_zamknij"], "Client")
            ik = (ix.get("ikony") or {}).get("klasyk_zwiadowca_las_luk") or {}
            ocen("C09 Index", ok_o == "true" and ix.get("wDanych") == 20 and ix.get("stareWDanych") == 0
                 and len(ix.get("klasyki") or []) >= 4 and not ix.get("stare") and ik.get("obraz")
                 and ik.get("obraz") == ik.get("wzor"), json.dumps(ix, ensure_ascii=False))
            if klasa0:
                S.luau(PP.H + 'g:SetAttribute("Class", "%s") return "ok"' % klasa0, "Server")
        finally:
            kon = S.konsola()
        zle = [l for l in kon.splitlines() if re.search(r"(Kuznia|StanGracza|Stroje|KotRasy|Indeks|Ekwipunek|Equipment)", l)
               and re.search(r"(?i)(error|stack|attempt to|błąd|odrzuc)", l)]
        ocen("C10 konsola", not zle, "\n    ".join(zle[:12]))
        wyniki["konsola_bledy"] = [l for l in kon.splitlines() if re.search(r"(?i)(error|attempt to)", l)][-30:]
    wyniki["oceny"] = oceny
    tekst = json.dumps(wyniki, ensure_ascii=False, indent=1)
    nazwa = (wyniki.get("czekaj") or {}).get("gracz") if isinstance(wyniki.get("czekaj"), dict) else None
    if nazwa:  # bez nazw kont w repozytorium
        tekst = tekst.replace(nazwa, "gracz")
    tekst = re.sub(r"Players\.[A-Za-z0-9_]+", "Players.<gracz>", tekst)
    with open(os.path.join(TESTY, "wynik_play_klasyki.json"), "w", encoding="utf-8") as f:
        f.write(tekst)
    ok = all(o[1] for o in oceny)
    print("WYNIK: %s (%d/%d)" % ("OK" if ok else "BŁĘDY", sum(o[1] for o in oceny), len(oceny)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
