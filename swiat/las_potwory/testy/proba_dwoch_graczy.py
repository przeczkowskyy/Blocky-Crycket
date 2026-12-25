#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba z dwoma prawdziwymi graczami naraz (25.12.2026, prośba: „Niech każdy gracz ma swoje potwory i nie kradnie innym
graczom — sprawdź również to i integracje z innymi graczami”). Bez zrzutów, bez prawdziwych zapisów.

    python -B swiat/las_potwory/testy/proba_dwoch_graczy.py [--studio <id>] [--trwa] [--zostaw] [--tylko w,p,s,o]

Studio (StudioTestService:ExecuteMultiplayerTestAsync) uruchamia trzy osobne okna: serwer i dwóch graczy (UserId −1 i −2).
Każde okno to osobny proces z własnym id na liście mostka MCP; w oknie serwera kod idzie z datamodel_type „Server”,
w oknach graczy — „Client”. Potrzeba ok. 4 GB wolnej pamięci i 1–2 minut na start. Znacznik próby (tools/zapis_prob.py)
stoi na kontenerze stanu gracza PRZED startem, więc okna próby nie czytają ani nie piszą prawdziwych zapisów.
  w) wejście: wybór klasy i samouczek każdego gracza osobno, oboje widzą swoje koty, stroje i pety, przechodzą przez siebie,
     tablica w mieście pokazuje dwoje graczy;
  p) potwory: A wygrywa → potwór znika tylko u A, B widzi go dalej i sam go pokonuje; dwie walki z jednym potworem naraz;
     walka A nie rusza kamery, HUD-u, muzyki ani podpowiedzi B; łup dostaje każdy swój;
  s) Strażnik: brama otwiera się tylko temu, kto wygrał; oboje biją Strażnika naraz;
  o) odejście: B wychodzi w środku walki → potwór wolny, A gra dalej, kot B znika.
Na końcu: czerwone błędy w dziennikach wszystkich trzech okien. Kod 0 = wszystko dobrze.
--trwa: podłącz się do próby, która już trwa; --zostaw: nie kończ jej na końcu (praca nad samą próbą).
"""
import argparse
import json
import os
import re
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, os.path.join(REPO, "tools", "studio"))
import film_walk_krain as F  # noqa: E402
import zapis_prob as Z  # noqa: E402
from cel_studio import wybierz_studio  # noqa: E402
from studio_mcp import StudioError, StudioMCP  # noqa: E402

K = "LasPasGra"
KP = 'local k = workspace.LasPasGra local H = game:GetService("HttpService") '
SER = 'local S = k.Sygnaly.SterowanieSerwera '
PIERWSZY = 'game:GetService("Players"):GetPlayers()[1]'
A, B = -1, -2
WYNIKI = []

STAN = KP + ('local s = k.Sygnaly.SterowanieKlienta:Invoke("stan") return H:JSONEncode({ walka = s.walka, cel = s.najblizszy, '
             'podp = s.podpowiedz, ukryte = s.ukryte, bledy = s.bledy, widoki = s.widoki })')
WIDOK = KP + ('local s = k.Sygnaly.SterowanieKlienta:Invoke("stan") return H:JSONEncode({ ukryte = s.ukryte, cel = s.najblizszy, podp = s.podpowiedz, '
              'walka = s.walka, bledy = s.bledy, widok = k.Widoki:FindFirstChild("%s") ~= nil })')
STREFA = KP + ('local w = {} for _, c in k.Stan:GetChildren() do if c:GetAttribute("Strefa") == "%s" then local p = c:GetAttribute("Pozycja") '
               'table.insert(w, { id = c.Name, stan = c:GetAttribute("Stan"), x = p.X, y = p.Y, z = p.Z }) end end return H:JSONEncode(w)')
POTWOR = KP + SER + ('local p = S:Invoke("potwor", "%s") if not p then return H:JSONEncode({ brak = true }) end '
                     'return H:JSONEncode({ walk = p.walk, stan = p.stanAtrybutu })')
OSTATNIA = KP + 'return tostring(k:GetAttribute("SerwerOstatniaWalka"))'
WALCZ = KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s"))'
EKRAN = ('local H = game:GetService("HttpService") local lp = game:GetService("Players").LocalPlayer local pg = lp.PlayerGui '
         'local kl, hud = pg:FindFirstChild("ClassSelect"), pg:FindFirstChild("HUD") local m = workspace:FindFirstChild("DzwiekGra") '
         'return H:JSONEncode({ kamera = workspace.CurrentCamera.CameraType.Name, wybor = kl ~= nil and kl.Enabled, hud = hud ~= nil and hud.Enabled, '
         'klasa = lp:GetAttribute("Class") or false, muzyka = m and m:GetAttribute("MuzykaKontekst") or false, '
         'strefa = m and m:GetAttribute("MuzykaStrefa") or false })')
KOTY = ('local H = game:GetService("HttpService") local w = {} for _, m in workspace.KotyRasSwiatLokalne:GetChildren() do '
        'local id = m:GetAttribute("WlascicielId") local g = id and game:GetService("Players"):GetPlayerByUserId(id) '
        'local c = g and g.Character and g.Character:FindFirstChild("HumanoidRootPart") local h = m:FindFirstChild("HumanoidRootPart") '
        'local n, u = 0, 0 for _, d in m:GetDescendants() do if d:IsA("BasePart") then n += 1 if d.Transparency < 0.95 then u += 1 end end end '
        'if id then w[tostring(id)] = { czesci = n, widac = u, odl = c and h and math.floor((c.Position - h.Position).Magnitude * 10) / 10 or -1, '
        'rasa = g and g:GetAttribute("Race") or false } end end return H:JSONEncode(w)')
PETY = ('local H = game:GetService("HttpService") local f = workspace.PetyProba:FindFirstChild("PetyLokalne") local w = {} '
        'for _, m in (if f then f:GetChildren() else {}) do if m:IsA("Model") then table.insert(w, m.Name) end end return H:JSONEncode(w)')
BRAMY = ('local H = game:GetService("HttpService") local s = workspace.BramyKrain.Sygnaly.SterowanieKlienta:Invoke("stan") '
         ' local w = {} for k, x in s do w[k] = { stan = x.stan, przed = x.przed, pokonany = x.pokonany } end '
         'return H:JSONEncode({ bramy = w, etap = tostring(workspace.BramyKrain:GetAttribute("BramaKrainyEtap")), '
         'kamera = workspace.CurrentCamera.CameraType.Name })')
# które okno ma fokus: zdarzenia WindowFocused/WindowFocusReleased liczy atrybut kontenera u klienta (FOKUS_START raz)
FOKUS_START = ('local U = game:GetService("UserInputService") local k = workspace.LasPasGra k:SetAttribute("ProbaFokus", false) '
               'U.WindowFocused:Connect(function() k:SetAttribute("ProbaFokus", true) end) '
               'U.WindowFocusReleased:Connect(function() k:SetAttribute("ProbaFokus", false) end) return "ok"')
FOKUS = 'return tostring(workspace.LasPasGra:GetAttribute("ProbaFokus"))'
BLEDY = ('local H = game:GetService("HttpService") local w = {} for _, l in game:GetService("LogService"):GetLogHistory() do '
         'if l.messageType == Enum.MessageType.MessageError then table.insert(w, string.sub(l.message, 1, 260)) end end return H:JSONEncode(w)')
IDZ = ('local ch = game:GetService("Players").LocalPlayer.Character local h, r = ch:FindFirstChildOfClass("Humanoid"), ch.HumanoidRootPart '
       'local c = Vector3.new(%f, r.Position.Y, %f) h:MoveTo(c) local t = os.clock() '
       'while os.clock() - t < %f and (Vector3.new(r.Position.X - c.X, 0, r.Position.Z - c.Z)).Magnitude > 1.5 do task.wait(0.05) end '
       'return game:GetService("HttpService"):JSONEncode({ r.Position.X, r.Position.Y, r.Position.Z })')


def punkt(nazwa, dobrze, opis):
    WYNIKI.append((nazwa, bool(dobrze)))
    F.log("%s %s: %s" % ("OK  " if dobrze else "ŹLE ", nazwa, maska(opis)))
    return bool(dobrze)


def maska(t):
    return re.sub(r"(Players\.)[A-Za-z0-9_]+", r"\1<gracz>", t if isinstance(t, str) else json.dumps(t, ensure_ascii=False))


class Okna:
    """Trzy okna próby: serwer, gracz A, gracz B."""

    def __init__(self, s, glowne):
        self.s, self.glowne, self.id = s, glowne, {}

    def surowe(self, ident, dm, kod, t=60):
        try:
            r = self.s._call("execute_luau", {"studio_id": ident, "code": kod, "datamodel_type": dm}, t)
        except StudioError as e:                # okno, które się dopiero wczytuje, nie odpowiada w czasie
            return True, str(e)
        return bool(r["is_error"]), (r["text"] or "").strip()

    def lista(self):
        return [x["id"] for x in json.loads(self.s._call("list_roblox_studios", {}, 30)["text"])["studios"] if x["id"] != self.glowne]

    def znajdz(self, stare, limit=240):
        t0 = time.time()
        while time.time() - t0 < limit:
            for i in self.lista():
                if i in stare or i in self.id.values():
                    continue
                zle, w = self.surowe(i, "Server", 'return "S" .. #game:GetService("Players"):GetPlayers()', 10)
                if not zle and w.startswith("S"):
                    self.id["S"] = i
                    continue
                zle, w = self.surowe(i, "Client", 'local p = game:GetService("Players").LocalPlayer return "K" .. tostring(p and p.UserId)', 10)
                if not zle and w in ("K-1", "K-2"):
                    self.id[int(w[1:])] = i
            if len(self.id) == 3:
                return True
            time.sleep(3)
        return False

    # --- kod w oknach
    def ser(self, kod, gracz=None, t=60):
        if gracz is not None:
            kod = kod.replace(PIERWSZY, 'game:GetService("Players"):GetPlayerByUserId(%d)' % gracz)
        zle, w = self.surowe(self.id["S"], "Server", kod, t)
        if zle:
            raise RuntimeError("serwer: " + w[:400])
        return w

    def kl(self, gracz, kod, t=60):
        zle, w = self.surowe(self.id[gracz], "Client", kod, t)
        if zle:
            raise RuntimeError("gracz %d: %s" % (gracz, w[:400]))
        return w

    def js(self, kod, gracz=None, t=60):
        return json.loads(self.ser(F.J + kod, gracz, t) or "null")

    def kj(self, gracz, kod, t=60):
        return json.loads(self.kl(gracz, F.J + kod, t) or "null")

    # --- skróty
    def faza(self, gracz):
        return self.kj(gracz, F.KOD["odtw"] % '"stan"').get("faza")

    def ruszyla(self, gracz):
        return czekaj(lambda: self.faza(gracz) == "odtwarzanie", 15, 0.2)

    def przyspiesz(self, gracz, ile=4):
        self.kl(gracz, F.J + F.KOD["odtw"] % ('"tempo", %d' % ile))

    def do_konca(self, gracz):
        czekaj(lambda: self.faza(gracz) not in ("odtwarzanie", "wejscie"), 120, 0.3)
        f = self.faza(gracz)
        time.sleep(1.0)
        self.kl(gracz, F.J + F.KOD["odtw"] % '"zamknij"')
        czekaj(lambda: not self.kj(gracz, STAN).get("walka"), 20, 0.3)
        time.sleep(0.6)
        return f

    def atr(self, gracz, nazwa):
        return self.ser('local g = %s return tostring(g:GetAttribute("%s"))' % (PIERWSZY, nazwa), gracz)

    def ustaw(self, gracz, x, y, z, zwrot=1.0):
        self.ser(F.KOD["przestaw"] % (x, y, z, zwrot), gracz)

    def obok(self, gracz, p, dx):
        for _ in range(2):
            self.ustaw(gracz, p["x"] + dx, p["y"] + 3.5, p["z"], -1.0 if dx > 0 else 1.0)
            time.sleep(0.8)


def czekaj(f, limit, co=0.3):
    t0 = time.time()
    while time.time() - t0 < limit:
        w = f()
        if w:
            return w
        time.sleep(co)
    return None


# ------------------------------------------------------------------ w) wejście
def wybor_klas(o):
    czekaj(lambda: o.kj(A, EKRAN).get("wybor") and o.kj(B, EKRAN).get("wybor"), 60, 1)
    ea, eb = o.kj(A, EKRAN), o.kj(B, EKRAN)
    punkt("w1 oboje mają ekran wyboru klasy", ea["wybor"] and eb["wybor"], {"A": ea, "B": eb})
    klawisze = F.bez_ruchu() >= F.BEZ_RUCHU     # okna wysuwamy na wierzch tylko, gdy przy komputerze nikogo nie ma
    if klawisze:
        for g in (A, B):
            o.kl(g, FOKUS_START)
        # prawdziwy ekran, prawdziwe klawisze: A bierze pierwszą klasę i rasę, B — drugą klasę i trzecią rasę
        okA = okno_gracza(o, A)
        klik(o, A, okA, "Return")
        czekaj(lambda: o.atr(A, "Class") != "nil", 10, 0.3)
        time.sleep(1.5)
        eb = o.kj(B, EKRAN)
        punkt("w2 klasa A nie rusza B", o.atr(A, "Class") != "nil" and eb["wybor"] and not eb["klasa"], {"A": o.atr(A, "Class"), "B": eb})
        okB = okno_gracza(o, B)
        for k in ("Right", "Return"):
            klik(o, B, okB, k)
            time.sleep(1.2)
        czekaj(lambda: o.atr(B, "Class") != "nil", 10, 0.3)
        time.sleep(1.5)
        for k in ("Right", "Right", "Return"):
            klik(o, B, okB, k)
            time.sleep(1.0)
        klik(o, A, okA, "Return")
    else:
        F.log("     (ktoś jest przy komputerze — wybór kota bez klawiszy, okna zostają w tle)")
        BEZ_EKRANU = ('local sk = game:GetService("Players").LocalPlayer.PlayerScripts:FindFirstChild("ClassSelectClient", true) '
                      'if sk then sk:Destroy() end game:GetService("ProximityPromptService").Enabled = true ')
        o.kl(A, F.WYBOR_ZDALNY.replace("pcall(function() game", BEZ_EKRANU + "pcall(function() game", 1))
        o.kl(B, F.WYBOR_ZDALNY.replace("pcall(function() game", BEZ_EKRANU + "pcall(function() game", 1).replace('"Warrior"', '"Mage"').replace('"Elf"', '"DarkElf"'))
    czekaj(lambda: o.kj(A, EKRAN)["kamera"] == "Custom" and o.kj(B, EKRAN)["kamera"] == "Custom", 15, 0.5)
    time.sleep(1.0)
    ea, eb = o.kj(A, EKRAN), o.kj(B, EKRAN)
    kto = {str(g): (o.atr(g, "Class"), o.atr(g, "Race")) for g in (A, B)}
    punkt("w3 każdy ma swoją klasę i rasę, kamera i HUD wracają", all(e["kamera"] == "Custom" and e["hud"] and not e["wybor"] for e in (ea, eb))
          and "nil" not in kto["-1"] + kto["-2"] and kto["-1"][0] != kto["-2"][0] and kto["-1"][1] != kto["-2"][1], {"kto": kto, "A": ea, "B": eb})


def okno_gracza(o, gracz):
    """Uchwyt okna tego gracza: po kolei wysuwa okna próby i patrzy, które widzi fokus."""
    import studio_okno as SO
    for h, tytul, _ in SO.okna_studio():
        if not tytul.startswith("Place1"):
            continue
        SO.na_wierzch(h)
        time.sleep(0.8)
        if o.kl(gracz, FOKUS) == "true":
            return h
    return None


def klik(o, gracz, okno, klawisz):
    import studio_okno as SO
    if okno:
        SO.na_wierzch(okno)
        time.sleep(0.3)
    o.s._call("user_keyboard_input", {"studio_id": o.id[gracz], "datamodel_type": "Client",
                                      "actions": [{"action": "keyPress", "key_code": klawisz}]}, 30)


def wejscie(o):
    if o.atr(A, "Class") == "nil":
        wybor_klas(o)
    # samouczek w próbach nie rusza sam (odmowa „proba_gry”), więc startuje haczykiem, u każdego z osobna
    P = 'local H = game:GetService("HttpService") local s = workspace.Poradnik.Sygnaly.SterowanieProby return H:JSONEncode(J(s:Invoke("%s", ' + PIERWSZY + ')))'
    for g in (A, B):
        o.js(P % "start", g)
    czekaj(lambda: o.js(P % "stan", A).get("aktywny") and o.js(P % "stan", B).get("aktywny"), 40, 1)
    sa, sb = o.js(P % "stan", A), o.js(P % "stan", B)
    o.js(P % "pomin", A)
    time.sleep(1.5)
    sa2, sb2 = o.js(P % "stan", A), o.js(P % "stan", B)
    punkt("w4 samouczek każdego gracza osobno", sa.get("aktywny") and sb.get("aktywny") and not sa2.get("aktywny") and sb2.get("aktywny"),
          {"A": [sa.get("krok"), sa2.get("aktywny")], "B": [sb.get("krok"), sb2.get("aktywny"), sb2.get("krok")]})
    o.js(P % "pomin", B)
    time.sleep(1.0)
    czekaj(lambda: len(o.kj(A, KOTY)) == 2 and len(o.kj(B, KOTY)) == 2, 30, 1)
    ka, kb = o.kj(A, KOTY), o.kj(B, KOTY)
    dobrze = all(str(i) in kk and kk[str(i)]["widac"] > 5 and 0 <= kk[str(i)]["odl"] < 4 for kk in (ka, kb) for i in (A, B))
    punkt("w5 oba koty u obu graczy", dobrze, {"u A": ka, "u B": kb})

    # strój A widać u B
    przed = o.kj(B, KOTY)[str(A)]["czesci"]
    zle = o.ser(F.UBIERZ % (", ".join('"%s"' % i for i in F.LAS1), "common", "las"), A)
    po = czekaj(lambda: (lambda n: n if n > przed else None)(o.kj(B, KOTY).get(str(A), {}).get("czesci", 0)), 20, 0.5)
    punkt("w6 strój A widać u B", po, "części kota A u B: %s → %s, odrzucone: %s" % (przed, po, zle))

    # pet A widać u B
    kup = o.js('local g = %s local s = workspace.PetyProba.Sygnaly.SterowanieSerwera '
               'local w = workspace.StanGracza.Sygnaly.SterowanieSerwera w:Invoke("przyznaj", g, { zloto = 5000, doswiadczenie = 0 }) '
               'local r = s:Invoke("kup", g) local p = r and (r.pet or (r.wynik and r.wynik.pet)) '
               'local x = p and s:Invoke("wybierz", g, p, true) return H:JSONEncode(J({ kup = r, wybierz = x }))' % PIERWSZY, A)
    za = lambda g: [x for x in o.kj(g, PETY) if x.startswith("Pet ")]  # noqa: E731 („Zagroda …” to pety w zagrodzie)
    pb, pa = czekaj(lambda: za(B), 20, 0.5) or [], czekaj(lambda: za(A), 20, 0.5) or []
    punkt("w7 pet A widać u obu", pa and pb, {"u A": pa, "u B": pb, "zakup": str(kup)[:300]})

    # przechodzą przez siebie i nie przepychają się
    x, y, z = 990.0, 3.3, -697.0
    for g, dx in ((A, 0.0), (B, -9.0)):
        o.ustaw(g, x + dx, y, z)
    time.sleep(1.5)
    pa0 = json.loads(o.ser(F.J + F.KOD["poz"], A))
    kon = json.loads(o.kl(B, IDZ % (x + 9.0, z, 4.0)))
    pa1 = json.loads(o.ser(F.J + F.KOD["poz"], A))
    ruch = ((pa1[0] - pa0[0]) ** 2 + (pa1[2] - pa0[2]) ** 2) ** 0.5
    punkt("w8 B przechodzi przez A", kon[0] > x + 6 and ruch < 0.6, "B doszedł do x = %.1f (cel %.1f), A przesunął się o %.2f" % (kon[0], x + 9, ruch))
    n = czekaj(lambda: o.ser('return tostring(workspace.MiasteczkoBazarGra:GetAttribute("TablicaWierszy"))') == "2", 15, 1)
    punkt("w9 tablica pokazuje dwoje graczy", n, o.ser('return tostring(workspace.MiasteczkoBazarGra:GetAttribute("TablicaWierszy"))'))


# ------------------------------------------------------------------ p) potwory
def do_lasu(o, lv=14):
    for g in (A, B):
        o.ser(F.KOD["cutscenki_oznacz"], g)
        o.ser(F.POZIOM % lv, g)
    czekaj(lambda: o.js(F.KOD["kont_atr"] % (K, '"SerwerPasaGotowy"')).get("SerwerPasaGotowy"), 60, 1)


def wolny(o, strefa="s1"):
    return czekaj(lambda: next((x for x in o.js(STREFA % strefa) if x["stan"] != "zajety"), None), 20, 0.5)


def wygraj(o, gracz, p, dx, prob=5):
    """Gracz bije potwora p do skutku → (wygrał, id ostatniego)"""
    for _ in range(prob):
        zl0 = float(o.atr(gracz, "Gold"))
        o.obok(gracz, p, dx)
        o.kl(gracz, WALCZ % p["id"])
        if not o.ruszyla(gracz):
            return False
        wynik = o.ser(OSTATNIA).split("|")[0].split("/")[-1]      # serwer liczy wynik od razu po przyjęciu walki
        o.przyspiesz(gracz)
        o.do_konca(gracz)
        if czekaj(lambda: float(o.atr(gracz, "Gold")) > zl0, 45 if wynik == "wygrana" else 2, 0.5):
            return True
    return False


def potwory(o):
    do_lasu(o)
    p = wolny(o)
    o.obok(A, p, -6.0)
    o.obok(B, p, 6.0)
    w = czekaj(lambda: (lambda a, b: (a, b) if a["widok"] and b["widok"] else None)(o.kj(A, WIDOK % p["id"]), o.kj(B, WIDOK % p["id"])), 15, 0.5)
    punkt("p1 oboje widzą tego samego potwora", w, {"id": p["id"], "stan": w})

    # A walczy, B stoi obok
    zb0 = o.atr(B, "Gold")
    za0 = float(o.atr(A, "Gold"))
    o.kl(A, WALCZ % p["id"])
    ok = o.ruszyla(A)
    time.sleep(1.5)
    eb, wb, ea = o.kj(B, EKRAN), o.kj(B, WIDOK % p["id"]), o.kj(A, EKRAN)
    punkt("p2 walka A nie rusza ekranu B", ok and eb["kamera"] == "Custom" and eb["hud"] and not wb["walka"] and wb["widok"] and wb["podp"]
          and eb["muzyka"] is False, {"B": eb, "B potwór": wb, "A": ea})
    o.przyspiesz(A)
    o.do_konca(A)
    wygral = czekaj(lambda: float(o.atr(A, "Gold")) > za0, 45, 0.5)
    if not wygral:
        F.log("     (A przegrał za pierwszym razem — jeszcze raz)")
        wygral = wygraj(o, A, p, -6.0)
    time.sleep(0.6)
    wa, wb, ps = o.kj(A, WIDOK % p["id"]), o.kj(B, WIDOK % p["id"]), o.js(POTWOR % p["id"])
    punkt("p3 po wygranej A potwór znika tylko u A", wygral and not wa["widok"] and wb["widok"] and wb["podp"] and not ps.get("brak"),
          {"A": wa, "B": wb, "serwer": ps})
    punkt("p4 wygrana A nic nie daje B", o.atr(B, "Gold") == zb0, "Rybki B: %s → %s" % (zb0, o.atr(B, "Gold")))

    # B pokonuje tego samego potwora
    wygral = wygraj(o, B, p, 6.0)
    punkt("p5 B pokonuje tego samego potwora", wygral and float(o.atr(B, "Gold")) > float(zb0), "Rybki B: %s → %s" % (zb0, o.atr(B, "Gold")))
    ea = o.kj(A, EKRAN)
    punkt("p6 walka B nie rusza ekranu A", ea["kamera"] == "Custom" and ea["hud"], ea)

    # dwie walki z jednym potworem naraz
    time.sleep(2.5)
    p = wolny(o)
    o.obok(A, p, -6.0)
    o.obok(B, p, 6.0)
    za0, zb0 = float(o.atr(A, "Gold")), float(o.atr(B, "Gold"))
    o.kl(A, WALCZ % p["id"])
    o.kl(B, WALCZ % p["id"])
    ra, rb = o.ruszyla(A), o.ruszyla(B)
    ps = o.js(POTWOR % p["id"])
    punkt("p7 dwie walki z jednym potworem naraz", ra and rb and ps.get("walk") == 2, ps)
    o.przyspiesz(A)
    fa = o.do_konca(A)
    fb1 = o.faza(B)
    o.przyspiesz(B)
    fb = o.do_konca(B)
    ea, eb = o.kj(A, EKRAN), o.kj(B, EKRAN)
    punkt("p8 obie walki dochodzą do wyniku", ea["kamera"] == "Custom" and eb["kamera"] == "Custom" and fa and fb,
          {"A": fa, "B, gdy A skończył": fb1, "B": fb, "kamery": [ea["kamera"], eb["kamera"]]})
    czekaj(lambda: float(o.atr(A, "Gold")) > za0 and float(o.atr(B, "Gold")) > zb0, 45, 0.5)
    F.log("     Rybki A %.0f → %s, B %.0f → %s" % (za0, o.atr(A, "Gold"), zb0, o.atr(B, "Gold")))

    # AUTO obu graczy w jednej strefie: nikt nie czeka na drugiego i nikt nikomu nie zabiera potwora
    p = wolny(o)
    o.obok(A, p, -6.0)
    o.obok(B, p, 6.0)
    AUTO = 'local H = game:GetService("HttpService") return H:JSONEncode(game.ReplicatedStorage.AutoWalkaZdalna:InvokeServer("%s", %s))'
    WALK = KP + 'return tostring(k:GetAttribute("SerwerLicznikWalk"))'
    for g in (A, B):
        o.ser('local g = %s g:SetAttribute("AutoPass", true) g:SetAttribute("ST_BattleSpeed", 2) return "ok"' % PIERWSZY, g)
    time.sleep(1.0)
    za0, zb0, n0 = float(o.atr(A, "Gold")), float(o.atr(B, "Gold")), int(float(o.ser(WALK)))
    st = [o.kj(g, AUTO % ("start", "nil")) for g in (A, B)]
    postoj, ile = {A: 0.0, B: 0.0}, 0
    t0 = ostatni = time.time()
    while time.time() - t0 < 60:
        time.sleep(0.5)
        teraz = time.time()
        for g in (A, B):
            if not o.kj(g, STAN).get("walka"):
                postoj[g] += teraz - ostatni
        ostatni, ile = teraz, ile + 1
    for g in (A, B):
        o.kj(g, AUTO % ("stop", "nil"))
    for g in (A, B):
        o.przyspiesz(g)
        o.do_konca(g)
    za1, zb1, n1 = float(o.atr(A, "Gold")), float(o.atr(B, "Gold")), int(float(o.ser(WALK)))
    punkt("p9 AUTO obu graczy w jednej strefie", all(x.get("ok") for x in st) and za1 > za0 and zb1 > zb0 and max(postoj.values()) < 30,
          {"walk razem": n1 - n0, "Rybki A": za1 - za0, "Rybki B": zb1 - zb0, "bez walki [s z 60]": {str(g): round(v, 1) for g, v in postoj.items()},
           "odpowiedzi": [str(x)[:120] for x in st]})


# ------------------------------------------------------------------ s) Strażnik
def straznik(o):
    do_lasu(o, 45)          # próba sprawdza bramy, nie siłę bohatera: poziom, przy którym Strażnik Lasu pada za pierwszym razem
    st = wolny(o, "straznik")
    o.obok(B, st, 9.0)
    ok = wygraj(o, A, st, -9.0)
    czekaj(lambda: o.atr(A, "PokonalStraznikaLasu") == "true", 20, 0.5)
    pa, pb = o.atr(A, "PokonalStraznikaLasu"), o.atr(B, "PokonalStraznikaLasu")
    punkt("s1 Strażnika pokonał tylko A", ok and pa == "true" and pb != "true", {"A": pa, "B": pb})
    # scena bramy leci tylko u A; B ma zwykłą kamerę i HUD
    kamery, etapy = set(), []
    brama = lambda g: o.kj(g, BRAMY)["bramy"].get("bagno") or {}  # noqa: E731
    t0 = time.time()
    while time.time() - t0 < 45:
        a, e = o.kj(A, BRAMY), o.kj(B, EKRAN)
        kamery.add("%s, HUD %s" % (e["kamera"], "jest" if e["hud"] else "schowany"))
        etapy.append(a["etap"])
        if (a["bramy"].get("bagno") or {}).get("stan") == "otwarta" and a["kamera"] == "Custom":
            break
        time.sleep(0.5)
    ba, bb = brama(A), brama(B)
    punkt("s2 brama otwarta tylko u A", ba.get("stan") == "otwarta" and bb.get("stan") == "zamknieta" and kamery == {"Custom, HUD jest"},
          {"A": ba.get("stan"), "B": bb.get("stan"), "etapy A": sorted(set(etapy)), "ekran B": sorted(kamery)})
    # przejście przez bramę: A idzie na drugą stronę, B się od niej odbija
    x0, y0, z0 = ba["przed"]
    gdzie = {}
    for g in (A, B):
        o.ustaw(g, x0 - 6, y0 + 3.5, z0)
        time.sleep(1.2)
        gdzie[g] = json.loads(o.kl(g, IDZ % (x0 + 22, z0, 5.0)))[0]
    punkt("s2b przez bramę przechodzi tylko A", gdzie[A] > x0 + 14 and gdzie[B] < x0 + 10, "przedbramie x = %.0f; A doszedł do %.0f, B do %.0f" % (x0, gdzie[A], gdzie[B]))
    time.sleep(1.5)

    # oboje naraz
    st = wolny(o, "straznik") or st
    st = czekaj(lambda: next(iter(o.js(STREFA % "straznik")), None), 45, 1) or st
    o.obok(A, st, -9.0)
    o.obok(B, st, 9.0)
    czekaj(lambda: o.kj(A, WIDOK % st["id"])["widok"], 45, 0.5)
    o.kl(A, WALCZ % st["id"])
    o.kl(B, WALCZ % st["id"])
    ps = czekaj(lambda: (lambda x: x if x.get("walk") == 2 else None)(o.js(POTWOR % st["id"])), 6, 0.1) or o.js(POTWOR % st["id"])
    ra, rb = o.ruszyla(A), o.ruszyla(B)
    punkt("s3 oboje biją Strażnika naraz", ra and rb and ps.get("walk") == 2, ps)
    o.przyspiesz(A)
    o.przyspiesz(B)
    fa, fb = o.do_konca(A), o.do_konca(B)
    ea = o.kj(A, EKRAN)
    punkt("s4 obie walki do wyniku", fa and fb and ea["kamera"] == "Custom", {"A": fa, "B": fb, "kamera A": ea["kamera"]})
    for _ in range(4):
        if czekaj(lambda: o.atr(B, "PokonalStraznikaLasu") == "true", 25, 0.5):
            break
        st = czekaj(lambda: next(iter(o.js(STREFA % "straznik")), None), 45, 1)
        wygraj(o, B, st, 9.0)
    czekaj(lambda: brama(B).get("stan") == "otwarta", 45, 0.7)
    punkt("s5 potem brama otwiera się także B", brama(B).get("stan") == "otwarta", brama(B))
    czekaj(lambda: o.kj(B, BRAMY)["kamera"] == "Custom", 20, 0.5)


# ------------------------------------------------------------------ o) odejście w środku walki
def odejscie(o):
    do_lasu(o)
    p = wolny(o)
    o.obok(A, p, -6.0)
    o.obok(B, p, 6.0)
    o.kl(B, WALCZ % p["id"])
    rb = o.ruszyla(B)
    w1 = o.js(POTWOR % p["id"])
    o.ser('local g = %s g:Kick("koniec próby") return "ok"' % PIERWSZY, B)
    wolne = czekaj(lambda: (lambda x: x if x.get("walk") == 0 else None)(o.js(POTWOR % p["id"])), 20, 0.5)
    n = o.ser('return tostring(#game:GetService("Players"):GetPlayers())')
    punkt("o1 wyjście w środku walki zwalnia potwora", rb and w1.get("walk") == 1 and wolne and n == "1", {"przed": w1, "po": wolne, "graczy": n})
    koty = czekaj(lambda: (lambda x: x if len(x) == 1 else None)(o.kj(A, KOTY)), 15, 0.5)
    punkt("o2 kot B znika u A", koty, o.kj(A, KOTY))
    punkt("o3 A gra dalej", wygraj(o, A, p if not o.js(POTWOR % p["id"]).get("brak") else wolny(o), -6.0), o.kj(A, WIDOK % p["id"]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--studio", default=None)
    ap.add_argument("--trwa", action="store_true")
    ap.add_argument("--zostaw", action="store_true")
    ap.add_argument("--tylko", default="w,p,s,o")
    a = ap.parse_args()
    czesci = a.tylko.split(",")
    with StudioMCP() as s:
        time.sleep(1.0)
        glowne = wybierz_studio(s, a.studio) if a.studio is None else a.studio
        glowne = glowne if isinstance(glowne, str) else glowne["id"]
        SID = {"studio_id": glowne}
        o = Okna(s, glowne)
        stare = set() if a.trwa else set(o.lista())
        znacznik = False
        blad = None
        try:
            if not a.trwa:
                w = o.surowe(glowne, "Edit", Z.LUAU_START)[1]
                F.log("znacznik próby:", w)
                if not w.startswith("OK"):
                    raise SystemExit("bez znacznika próby nie startuję (prawdziwe zapisy)")
                znacznik = True
                o.surowe(glowne, "Edit", 'local STS = game:GetService("StudioTestService") task.spawn(function() '
                                         'pcall(function() STS:ExecuteMultiplayerTestAsync(2, "proba dwoch graczy") end) end) return "ok"')
            if not o.znajdz(stare):
                raise SystemExit("okna próby się nie zgłosiły: %s" % o.id)
            F.log("okna próby: serwer i gracze", sorted(k for k in o.id if k != "S"))
            z = czekaj(lambda: (lambda t: t if t not in ("nil", "") else None)(o.ser('return tostring(workspace.StanGracza:GetAttribute("ZapisStan"))')), 30, 1)
            F.log("zapis w próbie:", z)
            if "wył" not in str(z):
                raise SystemExit("zapis nie jest wyłączony — przerywam")
            if znacznik:
                Z.koniec(s._call, SID)
                znacznik = False
            czekaj(lambda: o.ser('local n = 0 for _, p in game:GetService("Players"):GetPlayers() do if p.Character then n += 1 end end return tostring(n)') == "2", 60, 1)
            for litera, f in (("w", wejscie), ("p", potwory), ("s", straznik), ("o", odejscie)):
                if litera in czesci:
                    try:
                        f(o)
                    except (RuntimeError, KeyError, TypeError, ValueError) as e:
                        punkt("%s przerwane" % litera, False, "%s: %s" % (type(e).__name__, str(e)[:400]))
            for nazwa, ident, dm in (("serwer", "S", "Server"), ("gracz A", A, "Client"), ("gracz B", B, "Client")):
                if ident == B and "o" in czesci:
                    continue
                zle, w = o.surowe(o.id[ident], dm, BLEDY)
                bledy = sorted(set(json.loads(w))) if not zle else ["(nie da się odczytać: %s)" % w[:120]]
                punkt("z dziennik: %s" % nazwa, not bledy, bledy[:8] if bledy else "bez czerwonych błędów")
        except SystemExit as e:
            blad = e
        finally:
            if znacznik:
                Z.koniec(s._call, SID)
            if not a.zostaw and "S" in o.id:
                F.log("koniec próby:", o.surowe(o.id["S"], "Server", 'game:GetService("StudioTestService"):EndTest("koniec") return "ok"', 20)[1][:120])
                czekaj(lambda: not (set(o.lista()) & set(o.id.values())), 40, 2)
        if blad:
            raise blad
    dobrze = sum(1 for _, x in WYNIKI if x)
    F.log("RAZEM: %d/%d" % (dobrze, len(WYNIKI)))
    return 0 if WYNIKI and dobrze == len(WYNIKI) else 1


if __name__ == "__main__":
    sys.exit(main())
