#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zbroje gładkie kota (swiat/postacie/zbroje_gladkie.py) → Roblox: zasoby Model z GLB i kontener
ReplicatedStorage/ZbrojeKota z wzorami przedmiotów (Model <id> z siatkami MeshPart). Status: propozycja (pilot 3.12.2026).

    python -B swiat/postacie/zbroje_gladkie_roblox.py plan  [zestaw]   # bez Studio: pliki i stan wgrań
    python -B swiat/postacie/zbroje_gladkie_roblox.py wgraj [zestaw]   # GLB → zasoby Model (konto ze Studio), prawo Use
    python -B swiat/postacie/zbroje_gladkie_roblox.py wstaw [zestaw]   # insert_asset + wzory w ReplicatedStorage/ZbrojeKota
    (--studio <id>, --nowa-wersja — przedmiot, którego GLB zmienił się od wgrania, dostaje nowy zasób;
     --tylko helm,pas — tylko wskazane przedmioty zestawu)

Wgrywanie i ochrona przed podwójnym wgraniem: funkcje bronie_klas_roblox.py (te same zasady: zgoda Karola z 14.11.2026
na modele bez pytania, stan zapisywany przed wysłaniem), własny plik stanu zbroje_gladkie_zasoby.json.

Wzór przedmiotu w kontenerze: Model <id> (atrybuty Wygenerowane, Slot, Nazwa, NazwaPL, Zestaw, Klasa, Rzadkosc,
UszyKolor, UszySrodek, Ukrywa, Zakrywa, ZasobModelu), w nim siatki MeshPart o nazwach z GLB. Atrybuty siatki: Kosc
(kość kota), Poz (Vector3 — środek siatki względem środka kości, układ kości Roblox), Para („x” / „y180” — ta sama
siatka także na kości Right…), Neon (świecąca: Material Neon, kolor z opisu), Ruch* (część ruchoma: RuchPunkt, RuchOs,
RuchPredkosc, RuchKat, RuchOkres, RuchFaza, RuchUnos, RuchUnosOkres, RuchRodzic — z pola „ruch” siatki). Kota ubiera moduł
src/shared/StrojeKotaSiatki.luau (ReplicatedStorage.Shared).

Importer GLB obraca układ o 180° wokół Y (pomiar z broni, bronie_klas_zasoby.json „_import”): siatka bez obrotu na
kości ma przód kota (+Z danych) na −Z Roblox. Skrypt sprawdza to jeszcze raz na każdej siatce (rozmiar i środek
ciężkości wierzchołków względem skrzynki) i przerywa, gdy pomiar się nie zgadza.

Zasady (wspólne miejsce Team Create): tylko tryb Edit i właściwe PlaceId; ruszany jest wyłącznie własny kontener
(obiekt o tej nazwie bez atrybutu Wygenerowane → STOP); punkty historii przed i po; nic nie jest publikowane.
"""
import argparse
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
KONTENER = "ZbrojeKota"
STAN = os.path.join(TU, "zbroje_gladkie_zasoby.json")
ZRODLO = "swiat/postacie/zbroje_gladkie.py (agent Pawła 3.12.2026): zbroje gładkie kota z ikon, propozycja"

KONTENER_KOD = r'''
local RS = game:GetService("ReplicatedStorage")
local k = RS:FindFirstChild("__K__")
if k and k:GetAttribute("Wygenerowane") ~= true then
	return "STOP: w ReplicatedStorage jest obiekt '__K__' bez atrybutu Wygenerowane — nie ruszam cudzej pracy"
end
game:GetService("ChangeHistoryService"):SetWaypoint("__K__: przed")
if not k then
	k = Instance.new("Folder")
	k.Name = "__K__"
	k:SetAttribute("Wygenerowane", true)
	k:SetAttribute("Zrodlo", "__ZRODLO__")
	k.Parent = RS
end
local stary = k:FindFirstChild("__IMPORT__")
if stary then stary:Destroy() end
return "OK"
'''

USTAW = r'''
local HS = game:GetService("HttpService")
local AS = game:GetService("AssetService")
local k = game:GetService("ReplicatedStorage"):FindFirstChild("__K__")
if not k or k:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera" end
local spec = HS:JSONDecode([==[__SPEC__]==])
local imp = k:FindFirstChild("__IMPORT__")
if not imp then return HS:JSONEncode({ blad = "brak importu" }) end
local siatki = {}
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") then siatki[d.Name] = d end
end
local raport, bledy = {}, {}
local m = Instance.new("Model")
m.Name = spec.id
for a, v in pairs(spec.atrybuty) do m:SetAttribute(a, v) end
m:SetAttribute("Wygenerowane", true)
for _, s in ipairs(spec.siatki) do
	local mp = siatki[s.nazwa]
	if not mp then
		table.insert(bledy, "brak siatki " .. s.nazwa)
		continue
	end
	local wpis = { nazwa = s.nazwa, size = { mp.Size.X, mp.Size.Y, mp.Size.Z } }
	-- pomiar: środek ciężkości unikalnych wierzchołków względem środka skrzynki (układ siatki)
	local ok, em = pcall(function() return AS:CreateEditableMeshAsync(Content.fromUri(mp.MeshId)) end)
	if ok and em then
		local mn, mx = Vector3.one * math.huge, Vector3.one * -math.huge
		local suma, n, byly = Vector3.zero, 0, {}
		for _, v in em:GetVertices() do
			local p = em:GetPosition(v)
			mn, mx = mn:Min(p), mx:Max(p)
			local klucz = string.format("%.3f,%.3f,%.3f", p.X, p.Y, p.Z)
			if not byly[klucz] then byly[klucz] = true suma += p n += 1 end
		end
		pcall(function() em:Destroy() end)
		local c = (mn + mx) / 2
		local sr = suma / math.max(n, 1) - c
		wpis.ciezkosc = { sr.X, sr.Y, sr.Z }
	else
		wpis.blad_mesh = tostring(em)
	end
	local p = mp:Clone()
	for _, dz in ipairs(p:GetChildren()) do
		if not dz:IsA("SurfaceAppearance") then dz:Destroy() end
	end
	p.Name = s.nazwa
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = true, false, false, false, true
	p.CastShadow = false
	p.CFrame = CFrame.new(s.poz[1], s.poz[2], s.poz[3])
	if s.neon then
		local sa = p:FindFirstChildWhichIsA("SurfaceAppearance")
		if sa then sa:Destroy() end
		p.TextureID = ""
		p.Material = Enum.Material.Neon
		p.Color = Color3.fromHex(s.neon)
		p:SetAttribute("Neon", s.neon)
	else
		p.Material = Enum.Material.SmoothPlastic
		p.Color = Color3.new(1, 1, 1)
	end
	p:SetAttribute("Kosc", s.kosc)
	p:SetAttribute("Poz", Vector3.new(s.poz[1], s.poz[2], s.poz[3]))
	if s.para then p:SetAttribute("Para", s.para) end
	if s.puls then p:SetAttribute("Puls", s.puls) end
	if s.migotanie then p:SetAttribute("Migotanie", true) end
	if s.ruch then
		-- część ruchoma (StrojeKotaSiatki: Weld „RuchZbroi” i pętla klienta) — punkt i oś w układzie kości Roblox
		local r = s.ruch
		p:SetAttribute("Ruch", true)
		p:SetAttribute("RuchPunkt", Vector3.new(r.punkt[1], r.punkt[2], r.punkt[3]))
		p:SetAttribute("RuchOs", Vector3.new(r.os[1], r.os[2], r.os[3]))
		p:SetAttribute("RuchPredkosc", r.predkosc or 0)
		p:SetAttribute("RuchKat", r.kat or 0)
		p:SetAttribute("RuchOkres", r.okres or 2.5)
		p:SetAttribute("RuchFaza", r.faza or 0)
		if r.unos then
			p:SetAttribute("RuchUnos", Vector3.new(r.unos[1], r.unos[2], r.unos[3]))
			p:SetAttribute("RuchUnosOkres", r.unos_okres or 2.5)
		end
		if r.rodzic then p:SetAttribute("RuchRodzic", r.rodzic) end
		-- ruch zależny od biegu kota: amplituda i okres przy pełnej prędkości, stałe odchylenie
		if r.bieg_kat then p:SetAttribute("RuchBiegKat", r.bieg_kat) end
		if r.bieg_okres then p:SetAttribute("RuchBiegOkres", r.bieg_okres) end
		if r.odchyl then p:SetAttribute("RuchOdchyl", r.odchyl) end
	end
	if s.glowna then
		p:SetAttribute("Glowna", true)
		for _, z in ipairs(s.zaczepy or {}) do
			local a = Instance.new("Attachment")
			a.Name = z.nazwa
			a.Position = Vector3.new(z.pos[1], z.pos[2], z.pos[3])
			a.Parent = p
		end
		if s.efekty then
			p:SetAttribute("Efekty", s.efekty.Efekty)
			p:SetAttribute("Rzadkosc", s.efekty.Rzadkosc)
			if s.efekty.KolorEfektu then p:SetAttribute("KolorEfektu", Color3.fromHex(s.efekty.KolorEfektu)) end
			if s.efekty.KolorEfektu2 then p:SetAttribute("KolorEfektu2", Color3.fromHex(s.efekty.KolorEfektu2)) end
		end
	end
	wpis.tekstura = p.TextureID ~= "" or p:FindFirstChildWhichIsA("SurfaceAppearance") ~= nil
	p.Parent = m
	table.insert(raport, wpis)
end
if #bledy > 0 then
	m:Destroy()
	return HS:JSONEncode({ blad = table.concat(bledy, "; ") })
end
local stary = k:FindFirstChild(spec.id)
if stary then stary:Destroy() end
m.Parent = k
imp:Destroy()
for a, v in pairs(spec.kontener or {}) do k:SetAttribute(a, v) end
game:GetService("ChangeHistoryService"):SetWaypoint("__K__: " .. spec.id)
return HS:JSONEncode({ siatki = raport })
'''


def kod(szablon, **zm):
    for k, v in dict(K=KONTENER, ZRODLO=ZRODLO, **zm).items():
        szablon = szablon.replace("__%s__" % k, v)
    return szablon


def przedmioty(zestaw_id):
    from swiat.postacie import cien_wierzcholkow as CW
    from swiat.postacie import zbroje_gladkie as ZG
    z = ZG.opis_zestawu(zestaw_id)
    lista = []
    for p in z["przedmioty"]:
        ZG._uzupelnij(p)
        # Karol 21.12 (zadanie: Góry): cień zagłębień w kolorach wierzchołków, tylko przedmioty z listy modułu
        glb = CW.dla_gry(p["id"], os.path.join(ZG.WYNIK, p["id"] + ".glb"))
        lista.append({"id": p["id"], "glb": glb, "nazwa": p["nazwa"],
                      "klasa": z["klasa"], "opis": p, "zestaw": z})
    return z, lista


def spec_przedmiotu(b, asset):
    """Opis wzoru dla Studio: siatki z położeniem w układzie kości Roblox (importer: Y180) i wartości oczekiwane."""
    from swiat.postacie import zbroje_gladkie as ZG
    p, z = b["opis"], b["zestaw"]
    with open(os.path.join(ZG.WYNIK, p["id"] + "_siatki.json"), encoding="utf-8") as f:
        dane = json.load(f)
    siatki, oczek = [], {}
    for nazwa, opis in p["siatki"].items():
        v = sorted({(round(q[0], 3), round(q[1], 3), round(q[2], 3)) for q in dane[nazwa]["v"]})
        mn = [min(q[i] for q in v) for i in range(3)]
        mx = [max(q[i] for q in v) for i in range(3)]
        c = [(mn[i] + mx[i]) / 2 for i in range(3)]
        sr = [sum(q[i] for q in v) / len(v) - c[i] for i in range(3)]
        siatki.append({"nazwa": nazwa, "kosc": opis["kosc"], "para": opis.get("para"), "neon": opis.get("neon"),
                       "poz": [round(-c[0], 4), round(c[1], 4), round(-c[2], 4)], "_c": c})
        oczek[nazwa] = {"size": [mx[i] - mn[i] for i in range(3)], "ciezkosc": [-sr[0], sr[1], -sr[2]]}
    atr = {"Slot": ZG.SLOT[p["rzecz"]], "Nazwa": p["nazwa_en"], "NazwaPL": p["nazwa"], "Zestaw": z["id"],
           "Klasa": z["klasa"], "Rzadkosc": z["rzadkosc"], "ZasobModelu": str(asset), "Zrodlo": ZRODLO}
    if p.get("uszy"):
        atr["UszyKolor"], atr["UszySrodek"] = p["uszy"]["kolor"], p["uszy"]["srodek"]
    if p.get("ukrywa"):
        atr["Ukrywa"] = ",".join(p["ukrywa"])
    if p.get("zakrywa"):
        atr["Zakrywa"] = ",".join(p["zakrywa"])
    kontener = {"Zestaw_" + z["id"] + "_zbroja": ",".join(x["id"] for x in z["przedmioty"])}
    # bryła główna przedmiotu = „uchwyt” dla klienta efektów broni (swiat/efekty_broni): w niej zaczepy Efekt_* i
    # atrybuty efektów, pod nią w grze wiszą pozostałe siatki (Swiec_* pulsują, obwódka Unique obejmuje całość)
    glowna = p.get("glowna") or next(n for n, o in p["siatki"].items() if not o.get("neon"))
    ef = p.get("efekty") or {}
    for s in siatki:
        c = s.pop("_c")
        dane_cz = (ef.get("czesci") or {}).get(s["nazwa"]) or {}
        if s["neon"] and dane_cz.get("puls") is not None:
            s["puls"] = dane_cz["puls"]
        if dane_cz.get("migotanie"):
            s["migotanie"] = True
        r = p["siatki"][s["nazwa"]].get("ruch")
        if r:
            # układ kości Roblox = układ danych obrócony o 180° wokół Y (jak „poz”); kąt obrotu bez zmiany znaku
            sk = p["siatki"][s["nazwa"]]["srodek"]
            pl = [r["punkt"][i] - sk[i] for i in range(3)]
            s["ruch"] = {"punkt": [round(-pl[0], 4), round(pl[1], 4), round(-pl[2], 4)],
                         "os": [round(-r["os"][0], 5), round(r["os"][1], 5), round(-r["os"][2], 5)],
                         "predkosc": r.get("predkosc", 0.0), "kat": r.get("kat", 0.0), "okres": r.get("okres", 2.5),
                         "faza": r.get("faza", 0.0), "rodzic": r.get("rodzic")}
            if r.get("unos"):
                u = r["unos"]
                s["ruch"]["unos"] = [round(-u[0], 4), round(u[1], 4), round(-u[2], 4)]
                s["ruch"]["unos_okres"] = r.get("unos_okres", 2.5)
            for pole in ("bieg_kat", "bieg_okres", "odchyl"):     # ruch zależny od biegu kota
                if r.get(pole) is not None:
                    s["ruch"][pole] = r[pole]
        if s["nazwa"] == glowna:
            s["glowna"] = True
            sr = p["siatki"][glowna]["srodek"]
            s["zaczepy"] = [{"nazwa": n, "pos": [round(-(d["pos"][0] - sr[0] - c[0]), 4),
                                                 round(d["pos"][1] - sr[1] - c[1], 4),
                                                 round(-(d["pos"][2] - sr[2] - c[2]), 4)]}
                            for n, d in (ef.get("zaczepy") or {}).items()]
            if ef.get("efekty"):
                s["efekty"] = {"Efekty": ef["efekty"], "Rzadkosc": ef.get("rzadkosc") or z["rzadkosc"],
                               "KolorEfektu": ef.get("kolor_efektu"), "KolorEfektu2": ef.get("kolor_efektu2")}
    return {"id": p["id"], "atrybuty": atr, "siatki": siatki, "kontener": kontener}, oczek


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Zbroje gładkie kota → Roblox (ReplicatedStorage/ZbrojeKota)")
    ap.add_argument("co", nargs="?", default="plan", choices=["plan", "wgraj", "wstaw"])
    ap.add_argument("zestaw", nargs="?", default="unique_smok")
    ap.add_argument("--studio", default=None)
    ap.add_argument("--nowa-wersja", action="store_true")
    ap.add_argument("--tylko", default=None, help="tylko te przedmioty zestawu (id albo rzeczy po przecinku, np. helm,pas)")
    a = ap.parse_args()
    from swiat.postacie import bronie_klas_roblox as BK
    BK.STAN = STAN                                         # własny plik stanu, te same zasady wgrywania
    _z, lista = przedmioty(a.zestaw)
    if a.tylko:
        chce = {x.strip() for x in a.tylko.split(",") if x.strip()}
        lista = [b for b in lista if b["id"] in chce or b["id"].rsplit("_", 1)[-1] in chce]
        if not lista:
            sys.exit("--tylko: żaden przedmiot zestawu %s nie pasuje do %s" % (a.zestaw, sorted(chce)))
    st = BK.stan()
    print("Kontener: ReplicatedStorage/%s · placeId %d" % (KONTENER, BK.MIEJSCE))
    for b in lista:
        if not os.path.isfile(b["glb"]):
            sys.exit("brak %s — najpierw: python -B swiat/postacie/zbroje_gladkie.py buduj" % b["glb"])
        zz = st.get(b["id"]) or {}
        zmieniony = zz.get("sha256") and zz["sha256"] != BK.sha256(b["glb"])
        print("  %-24s zasób: %s%s" % (b["id"], zz.get("asset") or ("etap " + zz["etap"] if zz.get("etap") else "brak"),
                                       "  (GLB zmienił się od wgrania)" if zmieniony else ""))
    if a.co == "plan":
        return
    sys.path.insert(0, os.path.join(REPO, "tools"))
    sys.path.insert(0, TU)
    import roblox_import as RI
    from studio_mcp import StudioError, StudioMCP, first_studio_id

    with StudioMCP(timeout=300) as s:
        sid = a.studio or first_studio_id(s)
        if "Current Studio Mode: Edit" not in s.call("get_studio_state", {"studio_id": sid})["text"]:
            sys.exit("Studio nie jest w trybie Edit — zatrzymaj Play i spróbuj ponownie.")

        def luau(k):
            r = s.call("execute_luau", {"code": BK.NAGLOWEK + k, "datamodel_type": "Edit", "studio_id": sid},
                       timeout=240)
            if r["is_error"]:
                raise StudioError(r["text"][:2000])
            w = (r["text"] or "").strip()
            if w.startswith('"') and w.endswith('"'):
                try:
                    w = json.loads(w)
                except ValueError:
                    w = w.strip('"')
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

        if a.co == "wgraj":
            if a.nowa_wersja:
                for b in lista:
                    zz = st.get(b["id"]) or {}
                    if zz.get("asset") and zz.get("sha256") != BK.sha256(b["glb"]):
                        stare = {k: v for k, v in zz.items() if k != "poprzednie"}
                        st[b["id"]] = {"poprzednie": (zz.get("poprzednie") or []) + [stare]}
                        print("  %s: poprzedni zasób %s do historii — wgrywam nową wersję" % (b["id"], zz["asset"]))
                BK.zapisz_stan(st)
            BK.wgraj(lista, st, luau, chmura, RI, StudioError)
            return
        # wstaw
        for b in lista:
            asset = (st.get(b["id"]) or {}).get("asset")
            if not asset:
                print("  %s: brak zasobu (najpierw: wgraj) — pomijam" % b["id"])
                continue
            imp = b["id"] + "_import"
            luau(kod(KONTENER_KOD, IMPORT=imp))
            r = s.call("insert_asset", {"assetId": str(asset), "assetName": imp, "assetType": "Model",
                                        "parentPath": "game.ReplicatedStorage.%s" % KONTENER, "studio_id": sid},
                       timeout=300)
            if r["is_error"]:
                sys.exit("%s: insert_asset nie wstawił zasobu %s: %s" % (b["id"], asset, (r["text"] or "")[:400]))
            spec, oczek = spec_przedmiotu(b, asset)
            w = json.loads(luau(kod(USTAW, IMPORT=imp, SPEC=json.dumps(spec, ensure_ascii=False))))
            if w.get("blad"):
                sys.exit("%s: %s" % (b["id"], w["blad"]))
            for sw in w["siatki"]:
                o = oczek[sw["nazwa"]]
                d_size = max(abs(sw["size"][i] - o["size"][i]) for i in range(3))
                d_c = (max(abs(sw["ciezkosc"][i] - o["ciezkosc"][i]) for i in range(3))
                       if "ciezkosc" in sw else None)
                print("  %-22s %-24s rozmiar ±%.3f, środek ciężkości %s, tekstura: %s" % (
                    b["id"], sw["nazwa"], d_size, ("±%.3f" % d_c) if d_c is not None else sw.get("blad_mesh"),
                    "tak" if sw.get("tekstura") else "nie"))
                if d_size > 0.02 or (d_c is not None and d_c > 0.03):
                    print("    UWAGA: pomiar nie zgadza się z GLB (obrót importera inny niż Y180?) — sprawdź w Studio")


if __name__ == "__main__":
    main()
