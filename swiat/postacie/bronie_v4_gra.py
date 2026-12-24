#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bronie v4 (styl pilota, D-345) → gra: podmiana samych modeli w ReplicatedStorage/BronieKlas.

    python -B swiat/postacie/bronie_v4_gra.py plan   [id,id]                  # bez Studio
    python -B swiat/postacie/bronie_v4_gra.py wgraj  id,id --studio <id>      # GLB → nowe zasoby Model, prawo Use
    python -B swiat/postacie/bronie_v4_gra.py wstaw  id,id --studio <id>      # akcesoria w kontenerze (tylko Edit)
    python -B swiat/postacie/bronie_v4_gra.py startowe-wgraj|startowe-wstaw id,id --studio <id>

Bronie startowe (STARTOWE) nie są akcesoriami: stoją jako modele ReplicatedStorage/WyborKlasyModele/Weapon_<Klasa>_Kot
(ekran wyboru klasy i walka gracza bez broni). Wstawienie zamienia bryły na jedną siatkę w tym samym układzie chwytu
(pivot modelu = środek łapy, broń wzdłuż +Y). Powrót do brył: python -B tools/studio/bronie_kot.py.

Nazwa, klasa, chwyt, łapa, ikona, rzadkość, kraina i zestaw NIE są tu wpisane: skrypt bierze je z akcesorium, które już
stoi w grze, więc podmienia się wyłącznie siatka, części świecące i zaczepy efektów. Wgrywanie, pomiar obrotu importera
i składanie akcesorium robi bronie_klas_roblox.py (te same funkcje); poprzedni zasób zostaje w jego pliku stanu
(bronie_klas_zasoby.json → „poprzednie”), więc powrót do starej broni to wstawienie zasobu z historii.

Modele: wynik/bronie_v4/<id>.glb (poza gitem) — odtwarzają je bronie_ikony_v4*.py buduj <id>.
Zgoda na wgrywanie serii: Paweł 24.12.2026 (D-342, D-345); gry skrypt nie publikuje.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (REPO, TU, os.path.join(REPO, "tools")):
    if _s not in sys.path:
        sys.path.insert(0, _s)

from swiat.postacie import bronie_klas_roblox as BKR  # noqa: E402

WYNIK = os.path.join(TU, "wynik", "bronie_v4")
STALE = ("Wygenerowane", "Zrodlo", "IdPrzedmiotu", "Nazwa", "Klasa", "Chwyt", "Lapa", "Zestaw", "Ikona", "ZasobModelu",
         "ObrotImportu")                                       # te atrybuty wpisuje samo bronie_klas_roblox.wstaw

STARTOWE = {"kij_z_kamieniem": "Warrior", "kostur_spiralny": "Mage", "proca": "Scout"}

# model startowy: niewidzialny Handle w punkcie chwytu i siatka obrócona przez importer o 180° wokół Y (__SRODEK__ =
# środek skrzynki GLB po tym obrocie); atrybuty starego modelu zostają
WSTAW_STARTOWA = r'''
local f = game:GetService("ReplicatedStorage"):FindFirstChild("WyborKlasyModele")
if not (f and f:GetAttribute("Wygenerowane")) then return "STOP: brak WyborKlasyModele" end
local stary = f:FindFirstChild("Weapon___KLASA___Kot")
local k = game:GetService("ReplicatedStorage").BronieKlas
local imp = k:FindFirstChild("__IMPORT__")
if not (stary and imp) then return "STOP: brak starego modelu albo importu" end
local CHS = game:GetService("ChangeHistoryService")
CHS:SetWaypoint("Bron startowa __KLASA__: przed")
local m = Instance.new("Model")
m.Name = stary.Name
for n, v in stary:GetAttributes() do m:SetAttribute(n, v) end
m:SetAttribute("ZasobModelu", "__ZASOB__")
local h = Instance.new("Part")
h.Name, h.Size, h.Transparency = "Handle", Vector3.new(0.2, 0.2, 0.2), 1
h.Anchored, h.CanCollide, h.CanTouch, h.CanQuery = true, false, false, false
h.CFrame = CFrame.new()
h.Parent = m
local gl = nil
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") and d.Name == "__GLOWNA__" then gl = d end
end
if not gl then return "STOP: import bez siatki __GLOWNA__" end
local baza, n = gl.CFrame, 0
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") then
		local wzgl = baza:ToObjectSpace(d.CFrame)
		local c = d:Clone()
		c:ClearAllChildren()
		for _, x in d:GetChildren() do
			if x:IsA("SurfaceAppearance") then x:Clone().Parent = c end
		end
		c.Anchored, c.CanCollide, c.CanTouch, c.CanQuery, c.Massless = true, false, false, false, true
		c.CFrame = CFrame.new(__SRODEK__) * wzgl
		c.Parent = m
		n += 1
	end
end
m.PrimaryPart = h
stary:Destroy()
m.Parent = f
imp:Destroy()
CHS:SetWaypoint("Bron startowa __KLASA__: po")
local _, r = m:GetBoundingBox()
return string.format("OK %s: siatek %d, %.2f×%.2f×%.2f, %s", m.Name, n, r.X, r.Y, r.Z, if gl.TextureID ~= "" then "TextureID" else "SurfaceAppearance")
'''

OPIS_W_GRZE = r'''
local HS = game:GetService("HttpService")
local k = game:GetService("ReplicatedStorage"):FindFirstChild("BronieKlas")
local w = {}
for _, id in HS:JSONDecode(__IDS__) do
	local a = k and k:FindFirstChild(id)
	local h = a and a:FindFirstChild("Handle")
	if h then
		local z = h:FindFirstChild("RightGripAttachment") or h:FindFirstChild("LeftGripAttachment")
		w[id] = { atrybuty = a:GetAttributes(), zaczep = z and z.Name, efekty = h:GetAttribute("Efekty"),
			tag = h:HasTag("EfektyBroni") }
	end
end
return HS:JSONEncode(w)
'''


def efekty(id_):
    p = os.path.join(WYNIK, id_ + "_efekty.json")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def wpis(id_, w_grze):
    """Wpis w formacie bronie_klas_roblox.bronie(), z danymi akcesorium stojącego w grze."""
    a, ef = w_grze["atrybuty"], efekty(id_)
    if bool(ef) != bool(w_grze.get("tag")):
        sys.exit("%s: efekty w grze: %s, w nowych plikach: %s — nie podmieniam" % (id_, w_grze.get("tag"), bool(ef)))
    if ef and w_grze.get("efekty") != ef["efekty"]:
        sys.exit("%s: inna lista efektów niż w grze (%s ≠ %s)" % (id_, ef["efekty"], w_grze.get("efekty")))
    b = {"id": id_, "nazwa": a["Nazwa"], "klasa": a["Klasa"], "chwyt": a["Chwyt"], "klucz": None,
         "zestaw": bool(a.get("Zestaw")), "glb": os.path.join(WYNIK, id_ + ".glb"), "lapa": a["Lapa"],
         "zaczep": w_grze["zaczep"], "zrodlo": "swiat/postacie/bronie_v4_gra.py (styl pilota, D-345)",
         "ikona": a.get("Ikona") or "", "glowna": id_,
         "dodatki": {n: v for n, v in a.items() if n not in STALE}}
    if ef:
        b["efekty"] = ef
    b["cieciwa"] = BKR.cieciwa_broni(b)
    return b


def do_historii(lista, st):
    """Broń ze zmienionym GLB: stary zasób do „poprzednie”, nowy plik dostanie nowy zasób."""
    for b in lista:
        z = st.get(b["id"]) or {}
        if z.get("asset") and z.get("sha256") != BKR.sha256(b["glb"]):
            st[b["id"]] = {"poprzednie": (z.get("poprzednie") or []) + [{k: v for k, v in z.items() if k != "poprzednie"}]}
            print("  %s: poprzedni zasób %s do historii" % (b["id"], z["asset"]))
    BKR.zapisz_stan(st)


def wstaw_startowa(id_, st, s, sid, luau):
    glb = os.path.join(WYNIK, id_ + ".glb")
    imp = id_ + "_import"
    luau(BKR.kod(BKR.PRZED_WSTAWIENIEM, IMPORT=imp))
    r = s.call("insert_asset", {"assetId": str(st[id_]["asset"]), "assetName": imp, "assetType": "Model",
                                "parentPath": "game.ReplicatedStorage." + BKR.KONTENER, "studio_id": sid}, timeout=300)
    if r["is_error"]:
        sys.exit("%s: insert_asset: %s" % (id_, (r["text"] or "")[:300]))
    w = json.loads(luau(BKR.kod(BKR.POMIAR, IMPORT=imp, GLOWNA=id_)))
    mn, mx, sr = BKR.glb_ciezkosc(glb, id_)
    bledy = BKR.ocen_obrot(sr, w["ciezkosc"], [mx[i] - mn[i] for i in range(3)], w["skrzynka"])
    if min(bledy, key=bledy.get) != "Y180" or any(abs(w["size"][i] - (mx[i] - mn[i])) > 0.02 for i in range(3)):
        sys.exit("%s: inny obrót importera albo rozmiar niż zwykle (%s, %s) — import zostaje do obejrzenia" % (id_, bledy, w["size"]))
    c = [(mn[i] + mx[i]) / 2 * (-1, 1, -1)[i] for i in range(3)]
    k = WSTAW_STARTOWA
    for n, v in {"KLASA": STARTOWE[id_], "IMPORT": imp, "GLOWNA": id_, "ZASOB": st[id_]["asset"],
                 "SRODEK": "%.4f, %.4f, %.4f" % tuple(c)}.items():
        k = k.replace("__%s__" % n, v)
    print("  " + luau(k))
    st[id_]["kontener"] = "ReplicatedStorage/WyborKlasyModele/Weapon_%s_Kot" % STARTOWE[id_]


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    argi = sys.argv[1:]
    studio = None
    if "--studio" in argi:
        i = argi.index("--studio")
        studio = argi[i + 1]
        del argi[i:i + 2]
    co = argi[0] if argi else "plan"
    ids = [x for x in (argi[1] if len(argi) > 1 else "").split(",") if x]
    st = BKR.stan()
    if co == "plan":
        for id_ in ids or sorted(n[:-4] for n in os.listdir(WYNIK) if n.endswith(".glb")):
            p, z = os.path.join(WYNIK, id_ + ".glb"), st.get(id_) or {}
            print("  %-28s %s" % (id_, "BRAK GLB" if not os.path.isfile(p) else "nie ma jej w bronie_klas_zasoby.json"
                                  if not z else "w grze ten model" if z.get("sha256") == BKR.sha256(p) and
                                  z.get("kontener") else "do podmiany (dziś zasób %s)" % z.get("asset")))
        return
    if co not in ("wgraj", "wstaw", "startowe-wgraj", "startowe-wstaw") or not ids:
        sys.exit(__doc__)
    brak = [i for i in ids if not os.path.isfile(os.path.join(WYNIK, i + ".glb"))]
    if brak:
        sys.exit("brak GLB: " + ", ".join(brak))

    import roblox_import as RI
    from studio_mcp import StudioError, StudioMCP, first_studio_id
    with StudioMCP(timeout=300) as s:
        sid = studio or first_studio_id(s)
        if "Current Studio Mode: Edit" not in s.call("get_studio_state", {"studio_id": sid})["text"]:
            sys.exit("Studio nie jest w trybie Edit — spróbuj ponownie później (cudzego Play nie zatrzymuję).")

        def luau(k):
            r = s.call("execute_luau", {"code": BKR.NAGLOWEK + k, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
            if r["is_error"]:
                raise StudioError(r["text"][:2000])
            w = (r["text"] or "").strip().strip('"')
            if w.startswith("STOP"):
                sys.exit(w)
            return w

        def chmura(metoda, endpoint, body=None, files=None, scopes=("asset:read",)):
            arg = {"method": metoda, "endpoint": endpoint, "scopes": list(scopes), "studio_id": sid}
            if body is not None:
                arg["body"] = json.dumps(body)
            if files:
                arg["files"] = files
            r = s.call("open_cloud_invoke", arg, timeout=300)
            kod_http, dane = RI.rozbierz_odpowiedz(r["text"] or "")
            return kod_http, dane, r["text"] or "", bool(r["is_error"])

        if co.startswith("startowe-"):
            zle = [i for i in ids if i not in STARTOWE]
            if zle:
                sys.exit("to nie są bronie startowe: " + ", ".join(zle))
            lista = [{"id": i, "nazwa": i, "klasa": STARTOWE[i], "glb": os.path.join(WYNIK, i + ".glb")} for i in ids]
            if co == "startowe-wgraj":
                do_historii(lista, st)
                BKR.wgraj(lista, st, luau, chmura, RI, StudioError)
            else:
                for b in lista:
                    if (st.get(b["id"]) or {}).get("sha256") != BKR.sha256(b["glb"]):
                        sys.exit("zasób nie z tego pliku (najpierw startowe-wgraj): " + b["id"])
                    wstaw_startowa(b["id"], st, s, sid, luau)
                BKR.zapisz_stan(st)
            return
        w_grze = json.loads(luau(OPIS_W_GRZE.replace("__IDS__", json.dumps(json.dumps(ids)))))
        obce = [i for i in ids if i not in w_grze]
        if obce:
            sys.exit("nie ma ich w ReplicatedStorage/BronieKlas: " + ", ".join(obce))
        lista = [wpis(i, w_grze[i]) for i in ids]
        if co == "wgraj":
            do_historii(lista, st)
            BKR.wgraj(lista, st, luau, chmura, RI, StudioError)
        else:
            zle = [b["id"] for b in lista if (st.get(b["id"]) or {}).get("sha256") != BKR.sha256(b["glb"])]
            if zle:
                sys.exit("zasób nie z tego pliku (najpierw wgraj): " + ", ".join(zle))
            BKR.wstaw(lista, st, s, sid, luau)


if __name__ == "__main__":
    main()
