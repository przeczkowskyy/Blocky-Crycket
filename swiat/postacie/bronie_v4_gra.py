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
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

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

STARTOWE = {"kij_z_kamieniem": ("Warrior", "miecz"), "kostur_spiralny": ("Mage", "drzewce"), "proca": ("Scout", "proca")}
CHWYT_STARTOWEJ = {"KotZaczep": "KosturAttachment", "KotPos": "-0.08,0,0", "KotRot": "-90,0,0"}      # jak w pomiarach v4

# akcesorium złożone przez bronie_klas_roblox (uchwyt, zaczep dłoni, gumka procy) → model startowy: niewidzialny Handle
# w punkcie chwytu i uchwyt jako „Siatka”; w walce wkłada go do łapy Aktorzy.bronStartowa według Kot*
MODEL_STARTOWY = r'''
local f = game:GetService("ReplicatedStorage"):FindFirstChild("WyborKlasyModele")
if not (f and f:GetAttribute("Wygenerowane")) then return "STOP: brak WyborKlasyModele" end
local a = game:GetService("ReplicatedStorage").BronieKlas:FindFirstChild("__ID__")
local s = a and a:FindFirstChild("Handle")
local z = s and s:FindFirstChild("RightGripAttachment")
if not z then return "STOP: brak akcesorium __ID__" end
local CHS = game:GetService("ChangeHistoryService")
CHS:SetWaypoint("Bron startowa __KLASA__: przed")
local nazwa = "Weapon___KLASA___Kot"
local m = Instance.new("Model")
m.Name = nazwa
m:SetAttribute("Wygenerowane", true)
m:SetAttribute("Bron", "__ID__")
m:SetAttribute("ZasobModelu", "__ZASOB__")
m:SetAttribute("KotZaczep", "__KotZaczep__")
m:SetAttribute("KotPos", "__KotPos__")
m:SetAttribute("KotRot", "__KotRot__")
local h = Instance.new("Part")
h.Name, h.Size, h.Transparency = "Handle", Vector3.new(0.2, 0.2, 0.2), 1
h.Anchored, h.CanCollide, h.CanTouch, h.CanQuery, h.Massless = true, false, false, false, true
h.CFrame = CFrame.new()
h.Parent = m
local cel = z.CFrame:Inverse()
for _, c in s:GetChildren() do -- kieszonka i kamyk procy: położenie według swojego spawu
	if c:IsA("BasePart") then
		local w = c:FindFirstChild("RuchEfektu")
		if w then c.CFrame = cel * w.C0 end
	end
end
s.Name = "Siatka"
s.CFrame = cel
s.Parent = m
m.PrimaryPart = h
-- „Siatka” i części gumki zostają niezakotwiczone jak w BronieKlas (walka klonuje je do łapy; ekran klas kotwiczy sam)
a:Destroy()
local stary = f:FindFirstChild(nazwa)
if stary then stary:Destroy() end
m.Parent = f
CHS:SetWaypoint("Bron startowa __KLASA__: po")
local _, r = m:GetBoundingBox()
return string.format("OK %s: %.2f×%.2f×%.2f, gumka: %s", nazwa, r.X, r.Y, r.Z, tostring(s:FindFirstChild("Guma_Naciag") ~= nil))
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


def neon_w_grze(hex_):
    """Złoto i pomarańcz części Neon pod światło gry: ekspozycja miasteczka podnosi zielony kanał do pełna i FFC63A
    wychodzi cytrynowo (zrzut ze Studio 25.12.2026), więc zielony i niebieski schodzą do 0,62. Zieleń traci część
    niebieskiego. Reszta barw bez zmian."""
    r, g, b = (int(hex_[i:i + 2], 16) for i in (0, 2, 4))
    if r >= 235 and 130 <= g <= 235 and b <= 150:
        g, b = round(g * 0.62), round(b * 0.62)
    elif g >= 200 and r <= 130 and b <= 0.75 * g:             # szmaragd i zielona kula: bez tego turkusowe
        b = round(b * 0.7)
    return "%02X%02X%02X" % (r, g, b)


def _cieplo(a):
    """Żółcie i kremy palety (n×3, 0–255) o ton cieplej: światło gry zazielenia żółty (pomiar 22.12.2026, ZLECENIE_GORY.md:
    FFC93A → FFB036, F9E6C6 → FFD7A3). Brązy, zielenie i reszta barw bez zmian."""
    a = np.asarray(a, float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    h = np.where(mx == r, 60 * (g - b) / np.maximum(mx - mn, 1e-6), 999)
    zolty = (h >= 36) & (h <= 56) & (r >= 195)
    zloto, krem = zolty & (s >= 0.4), zolty & (s >= 0.15) & (s < 0.4)
    w = a.copy()
    w[..., 1] = np.where(zloto, g * 0.88, np.where(krem, g * 0.93, g))
    w[..., 2] = np.where(zloto, b * 0.90, np.where(krem, b * 0.84, b))
    return np.clip(np.round(w), 0, 255).astype("uint8")


def glb_gry(id_):
    """GLB do wgrania: ten sam model z paletą po _cieplo(). Plik obok (folder gra/, *.glb poza gitem); plansze i pomiary
    czytają dalej model bez korekty."""
    src, cel = os.path.join(WYNIK, id_ + ".glb"), os.path.join(WYNIK, "gra", id_ + ".glb")
    with open(src, "rb") as f:
        d = f.read()
    dl = struct.unpack("<I", d[12:16])[0]
    g, bin_ = json.loads(d[20:20 + dl]), bytearray(d[20 + dl + 8:])
    zmiana = False
    for im in g.get("images", []):
        bv = g["bufferViews"][im["bufferView"]]
        o = bv.get("byteOffset", 0)
        obraz = Image.open(io.BytesIO(bytes(bin_[o:o + bv["byteLength"]])))
        a = np.asarray(obraz.convert("RGBA"))
        n = np.dstack([_cieplo(a[..., :3]), a[..., 3]])
        if (n == a).all():
            continue
        zmiana, q = True, io.BytesIO()
        Image.fromarray(n, "RGBA").convert(obraz.mode if obraz.mode in ("RGB", "RGBA") else "RGB").save(q, "PNG")
        bin_ += b"\0" * (-len(bin_) % 4)
        bv["byteOffset"], bv["byteLength"] = len(bin_), len(q.getvalue())
        bin_ += q.getvalue()
    if not zmiana:
        return src
    bin_ += b"\0" * (-len(bin_) % 4)
    g["buffers"][0]["byteLength"] = len(bin_)
    js = json.dumps(g, separators=(",", ":")).encode("utf-8")
    js += b" " * (-len(js) % 4)
    wyn = struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(bin_)) + struct.pack("<I4s", len(js), b"JSON") + js + \
        struct.pack("<I4s", len(bin_), b"BIN\0") + bytes(bin_)
    os.makedirs(os.path.dirname(cel), exist_ok=True)
    with open(cel, "wb") as f:
        f.write(wyn)
    return cel


def wpis(id_, w_grze):
    """Wpis w formacie bronie_klas_roblox.bronie(), z danymi akcesorium stojącego w grze."""
    a, ef = w_grze["atrybuty"], efekty(id_)
    if bool(ef) != bool(w_grze.get("tag")):
        sys.exit("%s: efekty w grze: %s, w nowych plikach: %s — nie podmieniam" % (id_, w_grze.get("tag"), bool(ef)))
    if ef and w_grze.get("efekty") != ef["efekty"]:
        sys.exit("%s: inna lista efektów niż w grze (%s ≠ %s)" % (id_, ef["efekty"], w_grze.get("efekty")))
    b = {"id": id_, "nazwa": a["Nazwa"], "klasa": a["Klasa"], "chwyt": a["Chwyt"], "klucz": None,
         "zestaw": bool(a.get("Zestaw")), "glb": glb_gry(id_), "lapa": a["Lapa"],
         "zaczep": w_grze["zaczep"], "zrodlo": "swiat/postacie/bronie_v4_gra.py (styl pilota, D-345)",
         "ikona": a.get("Ikona") or "", "glowna": id_,
         "dodatki": {n: v for n, v in a.items() if n not in STALE}}
    if ef:
        for c in ef["czesci"].values():
            if c.get("neon"):
                c["neon"] = neon_w_grze(c["neon"])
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


def startowa(id_):
    """Wpis broni startowej w formacie bronie_klas_roblox.bronie()."""
    klasa, chwyt = STARTOWE[id_]
    b = {"id": id_, "nazwa": id_, "klasa": klasa, "chwyt": chwyt, "klucz": None, "zestaw": False, "lapa": "prawa",
         "glb": os.path.join(WYNIK, id_ + ".glb"), "zaczep": "RightGripAttachment", "glowna": id_,
         "zrodlo": "swiat/postacie/bronie_v4_gra.py", "cieciwa": None}
    p = os.path.join(WYNIK, id_ + "_cieciwa.json")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            b["cieciwa"] = json.load(f)
    return b


def modele_startowe(lista, st, luau):
    for b in lista:
        k = MODEL_STARTOWY
        for n, v in {"ID": b["id"], "KLASA": b["klasa"], "ZASOB": st[b["id"]]["asset"], **CHWYT_STARTOWEJ}.items():
            k = k.replace("__%s__" % n, str(v))
        print("  " + luau(k))
        st[b["id"]]["kontener"] = "ReplicatedStorage/WyborKlasyModele/Weapon_%s_Kot" % b["klasa"]
    BKR.zapisz_stan(st)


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
                                  if not z else "w grze ten model" if z.get("kontener") and z.get("sha256") == BKR.sha256(
                                      p if id_ in STARTOWE else glb_gry(id_)) else
                                  "w grze ten model, ale bez cieplejszego złota" if z.get("sha256") == BKR.sha256(p) else "do podmiany (dziś zasób %s)" % z.get("asset")))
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
            lista = [startowa(i) for i in ids]
            if co == "startowe-wgraj":
                do_historii(lista, st)
                BKR.wgraj(lista, st, luau, chmura, RI, StudioError)
            else:
                for b in lista:
                    if (st.get(b["id"]) or {}).get("sha256") != BKR.sha256(b["glb"]):
                        sys.exit("zasób nie z tego pliku (najpierw startowe-wgraj): " + b["id"])
                BKR.wstaw(lista, st, s, sid, luau)
                modele_startowe(lista, st, luau)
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
