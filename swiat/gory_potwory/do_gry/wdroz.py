#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Potwory Gór do Studio: siatka na kość, stawy Motor6D i klipy — ta sama droga techniczna co potwory Pustyni.

    python -B swiat/gory_potwory/do_gry/wdroz.py siatki  [id …]   # Blender → GLB (siatka na kość, neon osobno)
    python -B swiat/gory_potwory/do_gry/wdroz.py wgraj   [id …]   # GLB → zasób Model (Open Cloud przez Studio; tylko tryb Edit)
    python -B swiat/gory_potwory/do_gry/wdroz.py wstaw   [id …]   # biblioteka ReplicatedStorage/SiatkiPotworow/<id>
    python -B swiat/gory_potwory/do_gry/wdroz.py szablon [id …]   # rig w ReplicatedStorage/GoryPotwory/Aktorzy
    python -B swiat/gory_potwory/do_gry/wdroz.py klipy   [id …]   # próbki klipów (Blender) → moduły Dane/<id>/<klip>
    python -B swiat/gory_potwory/do_gry/wdroz.py pokaz            # tabela stref i skrypt klienta (potwory na szkicu pasa)
    python -B swiat/gory_potwory/do_gry/wdroz.py walka            # próbne walki („Fight” przy potworze, tylko Studio)
    python -B swiat/gory_potwory/do_gry/wdroz.py usun             # zabiera pokaz i rigi (biblioteka siatek zostaje)

Wspólne części (bez zmian w nich): wgrywanie, dopasowanie importu i biblioteka siatek — `swiat/las_potwory_candy/wdroz.py`
(Karol); eksport siatek — `swiat/pustynia_potwory/do_gry/eksport_blender.py`; rig — `swiat/test_walki2/budowa/szablon.luau`;
klipy gra `swiat/test_walki2/zrodla/Klipy.luau`. Własne dla Gór: lista potworów, strefy ze szkicu pasa `swiat/gory_pas`,
skrypty pokazu i walki oraz efekty umiejętności (`EfektyGor.luau`). Pokaz nie rusza walk, zapisów ani cudzych kontenerów.
"""
import glob
import importlib
import json
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (REPO, os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "postacie")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
from swiat.las_potwory_candy import wdroz as W  # noqa: E402

IDS = ["baran_dzwonnik", "swistak_skalnik", "kopczyk_wichrow", "yeti_szronobrody", "kamienny_pasterz", "orzel_wichroskrzydly"]
ORZEL = IDS[5]                                               # propozycja zastępcy kopczyka (D-316): tylko próbne walki, bez pokazu na mapie
PRZESUN_X = 600.0                                              # szkic pasa stoi w Studio o tyle dalej (README pasa)
WYJ = os.path.join(REPO, "swiat", "postacie", "wynik", "gory_potwory")      # folder zatwierdzony w Studio do wgrywania
STAN, DANE = os.path.join(TU, "zasoby.json"), os.path.join(TU, "dane")
KONT = "GoryPotwory"
CHRON = ('local C = RS:FindFirstChild("%s")\nif C and C:GetAttribute("Wygenerowane") ~= true then return "STOP: '
         'ReplicatedStorage/%s bez atrybutu Wygenerowane" end\n' % (KONT, KONT))


def model(i):
    p = importlib.import_module("swiat.gory_potwory." + i).zbuduj()
    bledy, _u = p.sprawdz()
    if bledy:
        sys.exit("%s: %s" % (i, "; ".join(bledy)))
    return p


def zapisz_stan(s):
    s = dict(s, opis="Zasoby Model potworów Gór (siatka na kość). Pisze swiat/gory_potwory/do_gry/wdroz.py.",
             zgoda="Paweł 2026-12-21: „Tak, wgraj” (pytanie agenta o wgranie siatek pięciu potworów Gór)")
    with open(STAN + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(s, ensure_ascii=False, indent=2) + "\n")
    os.replace(STAN + ".tmp", STAN)


def stan():
    return json.load(open(STAN, encoding="utf-8")) if os.path.isfile(STAN) else {}


def siatki(ids):
    from swiat.biblioteka.podglad import blender_exe, zajmij_blender, zwolnij_blender
    os.makedirs(WYJ, exist_ok=True)
    pj = os.path.join(WYJ, "zadanie.json")
    json.dump([model(i).json() for i in ids], open(pj, "w", encoding="utf-8"))
    blok = zajmij_blender()
    try:
        r = subprocess.run([blender_exe(), "-b", "--factory-startup", "--python-exit-code", "1", "--python",
                            os.path.join(REPO, "swiat", "pustynia_potwory", "do_gry", "eksport_blender.py"), "--", pj, WYJ], capture_output=True, timeout=600)
    finally:
        zwolnij_blender(blok)
        os.remove(pj)
    t = (r.stdout + r.stderr).decode("utf-8", "replace")
    print("\n".join(x for x in t.splitlines() if x.startswith("E |")))
    if r.returncode:
        sys.exit(t[-2500:])


class _Bez:                                                    # rig bez brył: kształty ciosane idą siatkami, nie częściami
    def __init__(self, p):
        self._p = p

    def __getattr__(self, n):
        return getattr(self._p, n)

    def json(self):
        return dict(self._p.json(), czesci=[], akcesoria=[], skora={})


def rig(p, probki=None):
    from swiat.postacie.biblioteka.roblox_klocki import rig as zbuduj
    return zbuduj(_Bez(p), probki)


def wgraj(ids, luau, s, sid):
    import roblox_import as RI
    for i in ids:
        st = stan()
        z = st.setdefault(i, {})
        glb = os.path.join(WYJ, i + ".glb")
        if z.get("asset") and z.get("sha256") == W.sha256(glb):
            print(" ", i, "zasób", z["asset"], "aktualny")
            continue
        if z.get("asset"):                                     # nowa wersja modelu = nowy zasób, stary do historii
            z = st[i] = {"poprzednie": z.get("poprzednie", []) + [z["asset"]]}
        if z.get("etap") in ("wysylanie", "nieznane") and not z.get("operacja"):
            sys.exit("%s: poprzednia wysyłka ma nieznany wynik — sprawdź Creator Hub, nie wysyłam drugi raz" % i)
        if not z.get("operacja"):
            uz = luau('return tostring(game:GetService("StudioService"):GetUserId())')
            if not uz.isdigit() or uz == "0":
                sys.exit("Studio nie podało konta — nic nie wysłano")
            z.update(etap="wysylanie", sha256=W.sha256(glb), czas=time.strftime("%Y-%m-%d %H:%M"))
            zapisz_stan(st)
            kod, dane, tekst, blad = W.chmura(s, sid, "POST", "/assets/v1/assets", {"request": {
                "assetType": "Model", "displayName": ("BC potwor " + i)[:50],
                "description": "Blocky&Crycket: potwór Gór, siatki na kość", "creationContext": {"creator": {"userId": uz}}}},
                files=[{"name": "fileContent", "path": glb}], scopes=("asset:read", "asset:write"))
            etap, op, opis = RI.ocen_wyslanie(kod, dane, tekst, None, blad)
            if etap in ("nie_wyslano", "odrzucone_zadanie"):
                del st[i]
                zapisz_stan(st)
                sys.exit("nie wysłano (%s): %s" % (opis, tekst[:300]))
            z.update(etap=etap if etap == "operacja" else "nieznane", **({"operacja": op} if etap == "operacja" else {}))
            zapisz_stan(st)
            if etap != "operacja":
                sys.exit("%s: nieznany wynik wysyłki (%s)" % (i, opis))
        koniec, wo = time.time() + 180, {}
        while time.time() < koniec:
            wo = RI.wynik_operacji(W.chmura(s, sid, "GET", "/assets/v1/operations/%s" % z["operacja"])[1])
            if wo["gotowe"] or wo["blad"]:
                break
            time.sleep(4)
        if not wo.get("asset"):
            sys.exit("%s: operacja bez zasobu (%s)" % (i, wo.get("blad")))
        z.update(etap="zasob", asset=wo["asset"], moderacja=wo.get("moderacja") or "")
        z.pop("operacja", None)
        zapisz_stan(st)
        koniec = time.time() + 200
        while RI.klasa_moderacji(z.get("moderacja")) in ("oczekuje", "nieznany") and time.time() < koniec:
            time.sleep(8)
            d = W.chmura(s, sid, "GET", "/assets/v1/assets/%s?readMask=moderationResult" % z["asset"])[1]
            z["moderacja"] = RI.moderacja_z_zasobu(d) or z.get("moderacja")
        _k, d, t, _b = W.chmura(s, sid, "PATCH", "/asset-permissions-api/v1/assets/permissions", {
            "subjectType": "Universe", "subjectId": luau("return tostring(game.GameId)"), "action": "Use",
            "requests": [{"assetId": int(z["asset"])}]}, scopes=("asset-permissions:write",))
        z["use"] = str(z["asset"]) in [str(x) for x in (d or {}).get("successAssetIds") or []]
        zapisz_stan(st)
        print(" ", i, "zasób", z["asset"], "moderacja", z["moderacja"], "prawo Use", z["use"])


# świecące siatki: Neon zamiast tekstury; poświata półprzezroczysta
KOD_NEON = r'''
local m = K:FindFirstChild("__KLUCZ__")
local n = 0
for _, p in m:GetChildren() do
	local typ, hex = string.match(p.Name, "^(%a)_.*_(%x%x%x%x%x%x)$")
	if typ == "N" or typ == "P" then
		p.TextureID = ""
		p.Material = Enum.Material.Neon
		p.Color = Color3.fromHex(if hex == "FF7A0A" then "FF5E00" else hex) -- Neon w świetle gry rozjaśnia pomarańcz do żółtego
		p.Transparency = if typ == "P" then 0.55 else 0
		p.CastShadow = false
		n += 1
	else
		p.Material = Enum.Material.SmoothPlastic
		p.Color = Color3.new(1, 1, 1)
	end
end
return "świecących " .. n
'''


def wstaw(ids, luau, s, sid):
    opis = json.load(open(os.path.join(WYJ, "siatki.json"), encoding="utf-8"))
    for i in ids:
        z, imp = stan()[i], "_import_" + i
        luau(W.KOD_KONTENER.replace("__IMP__", imp))
        r = s.call("insert_asset", {"assetId": str(z["asset"]), "assetName": imp, "assetType": "Model",
                                    "parentPath": "game.ReplicatedStorage." + W.KONTENER, "studio_id": sid}, timeout=300)
        if r["is_error"]:
            sys.exit("insert_asset: " + (r["text"] or "")[:400])
        pomiar = json.loads(luau(W.KOD_POMIAR.replace("__IMP__", imp)))
        sr = {x["n"]: [-(x["mn"][0] + x["mx"][0]) / 2, (x["mn"][1] + x["mx"][1]) / 2, -(x["mn"][2] + x["mx"][2]) / 2]
              for x in opis[i]}                                 # układ rigu Roblox = dane obrócone o 180° wokół pionu
        brak = sorted(set(sr) - set(pomiar))
        wsp = [n for n in sr if n in pomiar]
        R, sk, t, rms = W.dopasuj([sr[n] for n in wsp], [pomiar[n]["pos"] for n in wsp])
        blad, plan = 0.0, []
        for x in opis[i]:
            if x["n"] not in pomiar:
                continue
            q = pomiar[x["n"]]
            M = W._mm(W._t(R), [q["rot"][0:3], q["rot"][3:6], q["rot"][6:9]])
            wym = [sum(abs(M[a][b]) * q["size"][b] for b in range(3)) / sk for a in range(3)]
            blad = max([blad] + [abs(wym[a] - (x["mx"][a] - x["mn"][a])) for a in range(3)])
            plan.append({"n": x["n"], "kosc": x["kosc"], "skala": 1 / sk,
                         "rel": [round(v, 4) for v in sr[x["n"]]] + [round(v, 6) for w in M for v in w]})
        if brak or rms > 0.02 or blad > 0.03:
            luau('local i = K:FindFirstChild("%s")\nif i then i:Destroy() end\nreturn "ok"' % imp)
            sys.exit("%s: import się nie zgadza (brak %s, położenia %.3f, wymiary %.3f)" % (i, brak, rms, blad))
        print(" ", i, luau(W.KOD_BUDUJ.replace("__IMP__", imp).replace("__KLUCZ__", i).replace("__PLAN__", json.dumps(plan))
                           .replace("__ZASOB__", str(z["asset"]))), "| położenia ±%.3f, wymiary ±%.3f |" % (rms, blad),
              luau(KOD_NEON.replace("__KLUCZ__", i)))


KOD_START = r'''
game:GetService("ChangeHistoryService"):SetWaypoint("GoryPotwory: przed")
if not C then
	C = Instance.new("Folder")
	C.Name = "GoryPotwory"
	C:SetAttribute("Wygenerowane", true)
	C:SetAttribute("Zrodlo", "swiat/gory_potwory/do_gry/wdroz.py")
	C.Parent = RS
end
for _, n in { "Aktorzy", "Galeria", "Dane" } do
	if not C:FindFirstChild(n) then
		local f = Instance.new("Folder")
		f.Name = n
		f.Parent = C
	end
end
return "kontener"
'''


def szablon(ids, luau, s, sid):
    from swiat.test_walki2.zbuduj import luau as lua
    zr = open(os.path.join(REPO, "swiat", "test_walki2", "budowa", "szablon.luau"), encoding="utf-8").read()
    stare = 'workspace:FindFirstChild("TestWalki2")'
    assert stare in zr, "szablon.luau zmienił się — sprawdź podmianę kontenera"
    luau(CHRON + KOD_START)
    for i in ids:
        p = model(i)
        d = rig(p)
        D = {"klucz": i, "nazwa": p.nazwa, "rola": "przeciwnik", "zastepczy": "", "poz": [0, 0, 0], "patrz": [0, -1],
             "hrp": d["hrp"], "kosci": d["kosci"], "czesci": [], "grupy": d["grupy"], "materialy": d["materialy"],
             "zaczepy": d["zaczepy"], "punkty": [], "szer": 4, "glab": 4, "przod": 2}
        print(" ", luau(CHRON + zr.replace(stare, 'RS:FindFirstChild("%s")' % KONT).replace("__DANE__", lua(D))))
    luau(CHRON + 'local g = C:FindFirstChild("Galeria")\nif g then g:Destroy() end\nreturn "ok"')


def licz_klipy(ids):
    """Próbki z Blendera → dane/<id>.json (kości, klipy, chwile trafienia, długość kroku)."""
    from swiat.postacie.roblox_postac import probki_z_blendera
    os.makedirs(DANE, exist_ok=True)
    ps = [model(i) for i in ids]
    pr = probki_z_blendera(ps)
    for i, p in zip(ids, ps):
        d = rig(p, pr[p.id])
        for u in d["uwagi"]:
            print("   uwaga", i, u)
        m = importlib.import_module("swiat.gory_potwory.klipy." + i)
        json.dump({"kosci": d["kosci"], "klipy": d["klipy"], "chwile": m.CHWILE, "krok": getattr(m, "KROK_STUDY", None)},
                  open(os.path.join(DANE, i + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print(" ", i, ", ".join("%s %d" % (k["n"], k["dl"]) for k in d["klipy"]))


SKRYPT = r'''
local rodzic, nazwa, klasa = C, nil, "__KLASA__"
for czlon in string.gmatch("__SCIEZKA__", "[^/]+") do
	if nazwa then
		rodzic = rodzic:FindFirstChild(nazwa) or error("brak " .. nazwa)
	end
	nazwa = czlon
end
local x = rodzic:FindFirstChild(nazwa)
if x and x.ClassName ~= klasa then x:Destroy() x = nil end
if not x then
	x = Instance.new(klasa)
	x.Name = nazwa
end
__KONTEKST__
game:GetService("ScriptEditorService"):UpdateSourceAsync(x, function() return __ZRODLO__ end)
x.Parent = rodzic
return nazwa
'''


def skrypt(luau, sciezka, tekst, klasa="ModuleScript", kontekst=""):
    n = "="
    while "]" + n + "]" in tekst:
        n += "="
    return luau(CHRON + SKRYPT.replace("__KLASA__", klasa).replace("__SCIEZKA__", sciezka).replace("__KONTEKST__", kontekst)
                .replace("__ZRODLO__", "[%s[\n%s]%s]" % (n, tekst, n)))


def klipy(ids, luau, s, sid):
    from swiat.test_walki2.zbuduj import luau as lua
    luau(CHRON + KOD_START)
    for i in ids:
        d = json.load(open(os.path.join(DANE, i + ".json"), encoding="utf-8"))
        luau(CHRON + 'local x = C.Dane:FindFirstChild("%s")\nif x then x:Destroy() end\nreturn "ok"' % i)
        skrypt(luau, "Dane/" + i, "-- Wygenerowane przez swiat/gory_potwory/do_gry/wdroz.py\nlocal klipy = {}\n"
               "for _, m in script:GetChildren() do\n\tklipy[m.Name] = require(m)\nend\nreturn { klucz = %s, kosci = %s, klipy = "
               "klipy, skora = {}, wydluzenia = {}, chowane = {}, chwile = %s, krok = %s }\n"
               % (lua(i), lua([[k[0], k[1], k[11]] for k in d["kosci"]]), lua(d["chwile"]), lua(d["krok"] or 0)))
        for k in d["klipy"]:
            t = "return " + lua({a: k[a] for a in ("fps", "petla", "dl", "kosci", "klatki")}) + "\n"
            if len(t) > 199000:
                sys.exit("%s/%s: %d znaków — za dużo na jeden moduł" % (i, k["n"], len(t)))
            skrypt(luau, "Dane/%s/%s" % (i, k["n"]), t)
        print(" ", i, len(d["klipy"]), "klipów")


def strefy_mapy(z_orlem=False):
    """Strefy potworów ze szkicu pasa (`swiat/gory_pas/znaczniki.json`), przesunięte tak, jak szkic stoi w Studio."""
    z = json.load(open(os.path.join(REPO, "swiat", "gory_pas", "znaczniki.json"), encoding="utf-8"))

    def sw(w):
        return [round(w[0] + PRZESUN_X, 2)] + list(w[1:])
    kto = {"Bellhorn Ram": IDS[0], "Cragtooth Marmot": IDS[1], "Windcairn": IDS[2], "Rimebeard Yeti": IDS[3]}
    strefy = []
    for x in z["strefy"]:
        wz = [sw(w) for w in x["wezly_swiat"]]
        strefy.append({"id": x["id"], "klucz": kto[x["potwor"]], "nazwa": x["potwor"], "naraz": min(3, x["naraz"]), "wezly": wz,
                       "scena": [round(1100.0 + x["srodek"][0] + PRZESUN_X, 2), x["srodek"][1], round(-700.0 + x["srodek"][2], 2), 1]})
    st = z["straznik"]
    strefy.append({"id": "straznik", "klucz": IDS[4], "nazwa": st["potwor"], "naraz": 1, "wezly": [sw(st["miejsce_swiat"])],
                   "patrz": [-1, 0], "scena": sw(st["arena_srodek_swiat"]) + [1]})
    if z_orlem:                                              # scena próbnej walki orła = zagroda kopczyka (Windy Pass)
        wz = [x for x in strefy if x["klucz"] == IDS[2]][0]
        strefy.append(dict(wz, id="orzel_proba", klucz=ORZEL, nazwa="Galewing Eagle", wezly=[], naraz=0))
    return strefy


def walka(ids, luau, s, sid):
    """Próbne walki: dane z walka.py i dwa skrypty (tylko Studio)."""
    import walka as WP
    from swiat.test_walki2.zbuduj import luau as lua
    luau(CHRON + KOD_START)
    skrypt(luau, "DaneWalki", "-- Wygenerowane: swiat/gory_potwory/do_gry/wdroz.py walka\nreturn " + lua(WP.modul(ids, strefy_mapy(True))) + "\n")
    skrypt(luau, "EfektyGor", open(os.path.join(TU, "EfektyGor.luau"), encoding="utf-8").read())
    for n, r in (("WalkaSerwer.server", "Server"), ("WalkaKlient.client", "Client")):
        skrypt(luau, n.split(".")[0], open(os.path.join(TU, n + ".luau"), encoding="utf-8").read(), "Script",
               "x.RunContext = Enum.RunContext." + r)
    print("  walka:", luau(CHRON + 'local g = C:FindFirstChild("Galeria")\nif g then g:Destroy() end\nreturn "gotowe"'))


def pokaz(_ids, luau, s, sid):
    from swiat.test_walki2.zbuduj import luau as lua
    strefy = strefy_mapy()
    luau(CHRON + KOD_START)
    skrypt(luau, "Strefy", "-- Wygenerowane: swiat/gory_potwory/do_gry/wdroz.py pokaz\nreturn " + lua(strefy) + "\n")
    skrypt(luau, "PokazPotworow", open(os.path.join(TU, "PokazPotworow.client.luau"), encoding="utf-8").read(), "Script",
           "x.RunContext = Enum.RunContext.Client")
    print("  pokaz:", luau(CHRON + 'local g = C:FindFirstChild("Galeria")\nif g then g:Destroy() end\n'
                           'game:GetService("ChangeHistoryService"):SetWaypoint("GoryPotwory: po")\nreturn #C.Aktorzy:GetChildren() .. " rigów"'))


def main():
    for x in (sys.stdout, sys.stderr):
        x.reconfigure(encoding="utf-8")
    co, ids = sys.argv[1], sys.argv[2:] or IDS
    assert set(ids) <= set(IDS), ids
    if co == "siatki":
        return siatki(ids)
    if co == "klipy":
        licz_klipy(ids)

    def praca(luau, s, sid):
        if co == "usun":
            return print(luau(CHRON + 'if C then C:Destroy() end\nreturn "usunięte"'))
        {"wgraj": wgraj, "wstaw": wstaw, "szablon": szablon, "klipy": klipy, "pokaz": pokaz, "walka": walka}[co](ids, luau, s, sid)
    W._studio(type("A", (), {"studio": None}), praca)


if __name__ == "__main__":
    main()
