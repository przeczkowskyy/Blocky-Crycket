# -*- coding: utf-8 -*-
"""Index → ITEMS → PEAKS prawdziwym dotykiem na symulowanym telefonie (Play; sama włącza i wyłącza Play i symulator).

    python -B swiat/gory_pas_gra/testy/proba_index_telefon.py <folder wyników POZA repo> --studio <id>

I01 dotyk dochodzi, I02 zakładka PEAKS cała na ekranie, I03 dotknięcie pokazuje przedmioty Gór (grupy setów), I04 napis podpowiedzi
schowany albo obok zakładek. Główna próba (proba_play.py --telefon) klika myszą i na telefonie nie trafia w zakładki.
"""
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
sys.path.insert(0, os.path.join(REPO, "tools", "studio"))
from dotyk_telefon import Telefon  # noqa: E402

STAN = r'''
local g = game:GetService("Players").LocalPlayer.PlayerGui.OknoIndeksu
local w = g.Holder.Panel.Wnetrze local rt = w.RealmTabs local pu = rt:FindFirstChild("Realm_gory") local h = rt:FindFirstChild("Hint")
local kafle, grupy = 0, {}
for _, d in w.List:GetDescendants() do if string.find(d.Name, "^Item_") then kafle += 1 end end
for _, d in w.List:GetChildren() do if d:IsA("GuiObject") then table.insert(grupy, d.Name) end end
local ek = workspace.CurrentCamera.ViewportSize
return game:GetService("HttpService"):JSONEncode({ x = pu.AbsolutePosition.X, y = pu.AbsolutePosition.Y, sz = pu.AbsoluteSize.X, wy = pu.AbsoluteSize.Y,
	widoczna = pu.Visible and rt.Visible, etykieta = pu.Label.Text, licznik = pu.Count.Text, kafle = kafle, grupy = grupy, ekran = { ek.X, ek.Y },
	hint = h ~= nil and h.Visible, hintLewy = h and (h.AbsolutePosition.X + h.AbsoluteSize.X - h.TextBounds.X) })'''


def main():
    if len(sys.argv) < 4 or "--studio" not in sys.argv:
        sys.exit(__doc__)
    with Telefon(sys.argv[1], sys.argv[sys.argv.index("--studio") + 1]) as t:
        t.otworz("IndexItems")
        s = json.loads(t.lu(STAN))
        x, y = s["x"] + s["sz"] / 2, s["y"] + s["wy"] / 2
        t.zmierz(x, y)
        t.dotknij(x, y, czekaj=1.8)
        s = json.loads(t.lu(STAN))
        t.zrzut("index_peaks_telefon")
        t.punkt("zakładka PEAKS na ekranie", s["widoczna"] and s["etykieta"] == "PEAKS" and s["x"] >= 0 and s["x"] + s["sz"] <= s["ekran"][0], s)
        t.punkt("przedmioty Gór po dotknięciu", s["kafle"] >= 30 and any("STONE SHEPHERD" in g for g in s["grupy"]), "%s kafli" % s["kafle"])
        t.punkt("podpowiedź nie nachodzi", not s["hint"] or s["hintLewy"] >= s["x"] + s["sz"], s["hint"])
        return t.kod()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
