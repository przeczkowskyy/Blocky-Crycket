#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Czytelność na TELEFONIE w poziomie — emulacja ekranu w trybie Play (sam wraca do trybu Edit).

    python -B swiat/test_walki2/testy/telefon.py                 # 844×390 i 667×375 → klatki/telefon_*.jpg + raport
    python -B swiat/test_walki2/testy/telefon.py --rozmiary 844x390
    python -B swiat/test_walki2/testy/telefon.py --urzadzenie iphone_14 --wyj <folder poza repo>
        # 15.12.2026: prawdziwy Device Simulator Studio (wcięcie, obszar bezpieczny) zamiast emulacji: urządzenie
        # ustawiane w trybie Edit przed Play, na koniec symulacja wyłączona; dodatkowo cele dotyku (przyciski ≥ 44 pkt
        # i w obszarze bezpiecznym) oraz pasy, zasłona i przyciemnienie od krawędzi do krawędzi ekranu

Studio nie daje przez MCP emulatora urządzeń, więc interfejs prototypu ma własną emulację: atrybut kontenera
EmulacjaEkranu = Vector2 (rozmiar ekranu telefonu w punktach). Panel wyboru i interfejs walki układają się wtedy
w prostokącie o tych proporcjach na środku okna (pomniejszonym, jeśli okno Studio jest mniejsze), a kamera walki
kadruje jak na tym ekranie. Skrypt wycina ten prostokąt ze zrzutu i mierzy wysokość każdego widocznego napisu
w punktach telefonu (TextBounds ÷ skala emulacji). Próg czytelności: napisy stałe ≥ 12 punktów.

Czego to NIE sprawdza: wydajności telefonu, dotyku, gęstości pikseli ani wyglądu w pionie (gra jest pozioma).
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
KATALOG = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(KATALOG))
for _s in (TU, os.path.join(REPO, "tools", "walka")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import silnik as S  # noqa: E402
import wzorcowe as WZ  # noqa: E402
from sesja_play import SesjaPlay, log  # noqa: E402

PROG = 12.0
WYBOR_WALKI = ("zwiadowca", "lesny_troll", 10, 950601)  # wszystkie rodzaje zdarzeń, efekty na obu stronach

POMIAR = r'''
local TS = game:GetService("TextService")
local pg = game:GetService("Players").LocalPlayer.PlayerGui
local M = workspace.TestWalki2.Moduly
local I = require(M.InterfejsWalki2)
local ox, oy, sz, wys, f = I.ekran()
local vp = workspace.CurrentCamera.ViewportSize
local gui = pg:FindFirstChild("__GUI__")
local lista = {}
local function widoczny(o)
	local p = o
	while p and p ~= gui do
		if p:IsA("GuiObject") and not p.Visible then return false end
		p = p.Parent
	end
	return gui and gui.Enabled
end
if gui then
	for _, t in gui:GetDescendants() do
		if (t:IsA("TextLabel") or t:IsA("TextButton")) and t.Text ~= "" and t.TextTransparency < 0.9 and widoczny(t)
			and not string.find(t.Name, "Cien") then
			local h = t.TextBounds.Y
			local linii = 1
			if t.TextWrapped and h > 0 then
				for n = 1, 3 do
					local r = TS:GetTextSize(t.Text, h / n, t.Font, Vector2.new(t.AbsoluteSize.X, 1e5))
					if math.abs(r.Y - h) < h * 0.12 then linii = n break end
				end
			end
			local sciezka = string.gsub(t:GetFullName(), "^.-__GUI__%.", "")
			table.insert(lista, { n = sciezka, t = t.Text, pkt = math.floor(h / linii / f * 10 + 0.5) / 10, linii = linii })
		end
	end
end
-- cele dotyku i tła (15.12.2026): przyciski widoczne (rozmiar w pkt) i pełny ekran z GUI ScreenInsets None
local przyciski, tla = {}, {}
if gui then
	for _, b in gui:GetDescendants() do
		if (b:IsA("TextButton") or b:IsA("ImageButton")) and widoczny(b) and b.AbsoluteSize.X > 1 then
			local sciezka = string.gsub(b:GetFullName(), "^.-__GUI__%.", "")
			table.insert(przyciski, { n = sciezka, w = math.floor(b.AbsoluteSize.X / f + 0.5), h = math.floor(b.AbsoluteSize.Y / f + 0.5),
				x = math.floor(b.AbsolutePosition.X), y = math.floor(b.AbsolutePosition.Y) })
		end
	end
	for _, nazwa in { "PasGorny", "PasDolny", "Zaslona" } do
		local o = gui:FindFirstChild(nazwa)
		if o then
			table.insert(tla, { n = nazwa, x = o.AbsolutePosition.X, y = o.AbsolutePosition.Y, w = o.AbsoluteSize.X, h = o.AbsoluteSize.Y, v = o.Visible })
		end
	end
	local pr = gui:FindFirstChild("Przyciemnienie", true)
	if pr then
		table.insert(tla, { n = "Przyciemnienie", x = pr.AbsolutePosition.X, y = pr.AbsolutePosition.Y, w = pr.AbsoluteSize.X, h = pr.AbsoluteSize.Y, v = pr.Visible })
	end
end
local pelny = Instance.new("ScreenGui")
pelny.ScreenInsets = Enum.ScreenInsets.None
pelny.IgnoreGuiInset = true
pelny.Parent = pg
local bezp = Instance.new("ScreenGui")
bezp.IgnoreGuiInset = true
bezp.Parent = pg
task.wait()
local ekranPelny = { x = pelny.AbsolutePosition.X, y = pelny.AbsolutePosition.Y, w = pelny.AbsoluteSize.X, h = pelny.AbsoluteSize.Y }
local ekranBezp = { x = bezp.AbsolutePosition.X, y = bezp.AbsolutePosition.Y, w = bezp.AbsoluteSize.X, h = bezp.AbsoluteSize.Y }
pelny:Destroy()
bezp:Destroy()
local wst = game:GetService("GuiService"):GetGuiInset()
return game:GetService("HttpService"):JSONEncode({ ox = ox, oy = oy, sz = sz, wys = wys, f = f, vp = { vp.X, vp.Y }, napisy = lista,
	przyciski = przyciski, tla = tla, pelny = ekranPelny, bezpieczny = ekranBezp, wstawka = { wst.X, wst.Y },
	clip = gui and gui.ClipToDeviceSafeArea, insets = gui and tostring(gui.ScreenInsets) })
'''


def zmierz(s, gui):
    return json.loads(s.luau(POMIAR.replace("__GUI__", gui)))


def wytnij(im, p):
    """Prostokąt emulowanego ekranu ze zrzutu (zrzut może mieć inną rozdzielczość niż ViewportSize)."""
    kx, ky = im.size[0] / p["vp"][0], im.size[1] / p["vp"][1]
    return im.crop((int(p["ox"] * kx), int(p["oy"] * ky), int((p["ox"] + p["sz"]) * kx), int((p["oy"] + p["wys"]) * ky)))


def podsumuj(nazwa, p, drobne_dozwolone=()):
    napisy = sorted(p["napisy"], key=lambda x: x["pkt"])
    drobne = [x for x in napisy if x["pkt"] < PROG and not any(d in x["n"] for d in drobne_dozwolone)]
    najm = napisy[0] if napisy else None
    log("%s: %d napisów, najmniejszy %.1f pkt (%s: %r); poniżej %g pkt: %d" % (
        nazwa, len(napisy), najm["pkt"] if najm else 0, najm["n"] if najm else "-", najm["t"] if najm else "", PROG, len(drobne)))
    for x in drobne[:12]:
        log("   drobny: %.1f pkt  %s  %r" % (x["pkt"], x["n"], x["t"][:40]))
    return {"napisow": len(napisy), "najmniejszy_pkt": najm["pkt"] if najm else None, "najmniejszy": najm,
            "ponizej_progu": drobne, "wszystkie": napisy}


def dotyk(p):
    """Cele dotyku (≥ 44 pkt), obszar ekranu i tła (pasy, zasłona, przyciemnienie) — urządzenie z Device Simulatora."""
    male = [b for b in p.get("przyciski", []) if min(b["w"], b["h"]) < 44]
    log("  ekran pełny %s, bezpieczny %s, wstawka paska %s, GUI %s clip=%s" % (
        p.get("pelny"), p.get("bezpieczny"), p.get("wstawka"), p.get("insets"), p.get("clip")))
    for b in p.get("przyciski", []):
        log("  przycisk %-60s %4d × %-4d pkt  (x %d, y %d)%s" % (b["n"][-60:], b["w"], b["h"], b["x"], b["y"],
                                                              "  ← poniżej 44" if b in male else ""))
    for t in p.get("tla", []):
        log("  tło %-15s x %.0f y %.0f  %.0f × %.0f  widoczne=%s" % (t["n"], t["x"], t["y"], t["w"], t["h"], t["v"]))
    return {"przyciski": p.get("przyciski"), "male": male, "tla": p.get("tla"), "pelny": p.get("pelny"),
            "bezpieczny": p.get("bezpieczny"), "wstawka": p.get("wstawka")}


def ustaw_urzadzenie(studio, urzadzenie):
    """Device Simulator: urządzenie w trybie Edit przed Play (w Play setery nie działają); None = wyłącz symulację."""
    from studio_mcp import StudioMCP  # noqa: E402
    from cel_studio import wybierz_studio  # noqa: E402
    kod = ('local s = game:GetService("StudioDeviceSimulatorService") ' + (
        'pcall(function() s:StopSimulationAsync() end) task.wait(0.3) return "stop"' if urzadzenie is None else
        's:SetDeviceAsync("%s") task.wait(0.4) pcall(function() s:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft) end) '
        'task.wait(0.3) return tostring(s:GetDeviceAsync()) .. " " .. tostring(workspace.CurrentCamera.ViewportSize)' % urzadzenie))
    with StudioMCP(timeout=120) as m:
        sid = wybierz_studio(m, studio)
        r = m.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=60)
        log("urządzenie:", r["text"][:200])


def chwila_walki():
    """Chwila w walce pokazowej: umiejętność z nazwą na wstędze i co najmniej jeden efekt aktywny."""
    w = S.symuluj(WZ.postac(WYBOR_WALKI[0], WYBOR_WALKI[2]), {"potwor": WYBOR_WALKI[1], "poziom": WYBOR_WALKI[2]}, WYBOR_WALKI[3])
    aktywne = set()
    for z in w["dziennik"]:
        if z["typ"] == "efekt_nalozony":
            aktywne.add((z["cel"], z["efekt"]))
        elif z["typ"] == "efekt_koniec":
            aktywne.discard((z["cel"], z["efekt"]))
        elif z["typ"] == "umiejetnosc" and z["kto"] != z["cel"] and aktywne:
            return z["t"] + z["trwa"] * 0.62
    return w["dziennik"][len(w["dziennik"]) // 2]["t"]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--rozmiary", default="844x390,667x375")
    ap.add_argument("--wyj", default=os.path.join(KATALOG, "klatki"))
    ap.add_argument("--studio", default=None)
    ap.add_argument("--urzadzenie", default=None, help="id urządzenia Device Simulatora (np. iphone_14) — bez emulacji")
    a = ap.parse_args()
    rozmiary = [tuple(int(v) for v in r.split("x")) for r in a.rozmiary.split(",")]
    if a.urzadzenie:
        # kilka urządzeń po przecinku: pierwsze ustawiane w Edit przed Play, kolejne w tym samym Play (setery
        # Device Simulatora działają z modelu klienta; gdy nie — urządzenie jest pomijane z wpisem w raporcie)
        rozmiary = a.urzadzenie.split(",")
        os.makedirs(a.wyj, exist_ok=True)
        ustaw_urzadzenie(a.studio, rozmiary[0])
    raport = {"prog_pkt": PROG, "data": time.strftime("%Y-%m-%d %H:%M"), "ekrany": {}}
    tau = chwila_walki()
    with SesjaPlay(a.studio) as s:
        for _ in range(40):  # ekran ładowania gry
            if s.luau('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("LoadingScreen") '
                      'local b = g and g:FindFirstChild("Background") '
                      'return tostring(g == nil or not g.Enabled or b == nil or not b.Visible or b.BackgroundTransparency >= 0.99)').strip() == "true":
                break
            time.sleep(0.5)
        s.przy_tablicy()
        s.luau('workspace.TestWalki2:SetAttribute("TestBezSesji", true) return "ok"', "Server")
        try:
            for rozmiar in rozmiary:
                if isinstance(rozmiar, str):
                    klucz = rozmiar
                    s.luau('workspace.TestWalki2:SetAttribute("EmulacjaEkranu", nil) return "ok"')
                    if rozmiar != rozmiary[0]:
                        try:
                            log("urządzenie w Play:", s.luau(
                                'local d = game:GetService("StudioDeviceSimulatorService") d:SetDeviceAsync("%s") task.wait(0.5) '
                                'pcall(function() d:SetOrientationAsync(Enum.ScreenOrientation.LandscapeLeft) end) task.wait(0.5) '
                                'return tostring(d:GetDeviceAsync()) .. " " .. tostring(workspace.CurrentCamera.ViewportSize)' % rozmiar)[:120])
                        except Exception as e:  # noqa: BLE001
                            log("urządzenie %s: nie da się ustawić w Play (%s)" % (rozmiar, str(e)[:120]))
                            raport["ekrany"][klucz] = {"blad": "Device Simulator w Play: " + str(e)[:200]}
                            continue
                else:
                    w, h = rozmiar
                    klucz = "%dx%d" % (w, h)
                    s.luau('workspace.TestWalki2:SetAttribute("EmulacjaEkranu", Vector2.new(%d, %d)) return "ok"' % (w, h))
                log("ekran", klucz)
                wynik = {}
                # 1) panel wyboru przy tablicy
                s.steruj('"zamknij"')
                time.sleep(0.8)
                s.steruj('"wybor"')
                time.sleep(1.2)
                p = zmierz(s, "TestWalki2Wybor")
                im = s.zrzut()
                wytnij(im, p).save(os.path.join(a.wyj, "telefon_%s_panel.jpg" % klucz), "JPEG", quality=88)
                wynik["panel"] = podsumuj("panel wyboru " + klucz, p)
                wynik["skala_emulacji"] = p["f"]
                wynik["okno_studio"] = p["vp"]
                s.luau('local g = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("TestWalki2Wybor") if g then g:Destroy() end return "ok"')
                # 2) walka: umiejętność, efekty, liczby
                s.ziarno(WYBOR_WALKI[3])
                s.start(WYBOR_WALKI[0], WYBOR_WALKI[1], str(WYBOR_WALKI[2]), "{ reczny = true }")
                st, _ = s.czekaj(("odtwarzanie",), 15)
                if st.get("OstatniStan") == "odtwarzanie":
                    s.steruj('"przewinDo", %f' % tau)
                    # od 15.11 napisy w trybie poklatkowym starzeją się tylko przy przewijaniu — 0,25 s „jak w grze”,
                    # żeby świeże napisy skończyły powiększanie przy wejściu (inaczej mierzymy je w pół animacji)
                    s.steruj('"przewin", 0.25')
                    time.sleep(0.3)
                    p = zmierz(s, "TestWalki2Cutscenka")
                    im, _ = s.zrzut_odtwarzacza()
                    wytnij(im, p).save(os.path.join(a.wyj, "telefon_%s_walka.jpg" % klucz), "JPEG", quality=88)
                    # napisy nad postaciami są duże z założenia; mierzymy wszystkie, a stopka panelu wyniku (ziarno, czas)
                    # jest informacją techniczną dla testów — ją dopuszczamy jako drobną
                    wynik["walka"] = podsumuj("walka " + klucz, p)
                    if a.urzadzenie:
                        wynik["dotyk_walka"] = dotyk(p)
                        im.save(os.path.join(a.wyj, "telefon_%s_walka_caly.jpg" % klucz), "JPEG", quality=88)
                    s.steruj('"przewinDo", 1000')
                    time.sleep(1.8)
                    p = zmierz(s, "TestWalki2Cutscenka")
                    im, _ = s.zrzut_odtwarzacza()
                    wytnij(im, p).save(os.path.join(a.wyj, "telefon_%s_wynik.jpg" % klucz), "JPEG", quality=88)
                    wynik["wynik"] = podsumuj("panel wyniku " + klucz, p, drobne_dozwolone=("Stopka",))
                    if a.urzadzenie:
                        wynik["dotyk_wynik"] = dotyk(p)
                        im.save(os.path.join(a.wyj, "telefon_%s_wynik_caly.jpg" % klucz), "JPEG", quality=88)
                else:
                    log("walka nie wystartowała:", st.get("OstatniStan"), st.get("OstatniaOdmowa"))
                s.steruj('"zamknij"')
                time.sleep(0.8)
                raport["ekrany"][klucz] = wynik
        finally:
            try:
                s.luau('workspace.TestWalki2:SetAttribute("EmulacjaEkranu", nil) return "ok"')
                s.luau('workspace.TestWalki2:SetAttribute("TestBezSesji", nil) workspace.TestWalki2:SetAttribute("ZiarnoTestowe", nil) return "ok"', "Server")
            except Exception:  # noqa: BLE001
                pass
    if a.urzadzenie:
        ustaw_urzadzenie(a.studio, None)
    zle = sum(len(v.get(c, {}).get("ponizej_progu", [])) for v in raport["ekrany"].values() for c in ("panel", "walka", "wynik"))
    raport["ponizej_progu_razem"] = zle
    with open(os.path.join(a.wyj, "raport_telefonu.json"), "w", encoding="utf-8") as f:
        json.dump(raport, f, ensure_ascii=False, indent=1)
    log("WYNIK: napisów poniżej %g pkt: %d; Studio w trybie Edit: %s" % (PROG, zle, s.edit_po))
    sys.exit(0 if zle == 0 and s.edit_po else 1)


if __name__ == "__main__":
    main()
