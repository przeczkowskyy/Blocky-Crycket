#!/usr/bin/env python3
"""Drzewko heksagonalne (D-204): moduł identyfikatorów grafik i pusta powłoka okna.

- src/shared/SkillTreeIcons.luau: nazwa grafiki -> rbxassetid z assets/manifest.json (dawne ikony Node*/SkillTree*,
  nowe Hex*, części i ikony sklepu Robux Sklep*/ShopIcon*, przycisk HudWideSkills) — czytają go SkillTreeClient,
  EquipmentPanelClient (ikony umiejętności) i SklepRobuxClient;
- src/gui/SkillTree.model.json i src/gui/SklepRobux.model.json: same ScreenGui — okna budują skrypty klienta.

Użycie: python tools/drzewko_heksy_build.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAN = json.loads((ROOT / "assets/manifest.json").read_text(encoding="utf-8"))["assets"]
# Karol 18.12 (zadanie: ikony składników Pustyni): + "KuzMenu" — ikony menu kuźni są w manifeście, a generator je gubił
PRZEDROSTKI = ("Node", "SkillTree", "Hex", "Sklep", "ShopIcon", "Kuznia", "KuzMenu", "Enchanter", "LosPlyta", "LosRamka", "Menu")
DODATKI = {"Gem", "EqClose", "HudWideSkills"}


def main():
    nazwy = sorted({n for n in MAN if n.startswith(PRZEDROSTKI)} | DODATKI)
    linie = ["-- WYGENEROWANE przez tools/drzewko_heksy_build.py z assets/manifest.json — nie edytuj ręcznie.",
             "-- Grafiki drzewka umiejętności i sklepu Robux: nazwa -> asset id (ReplicatedStorage.Shared.SkillTreeIcons).",
             "return {"]
    brak = []
    for n in nazwy:
        i = MAN.get(n, {}).get("roblox_image")
        if i:
            linie.append(f'\t{n} = "rbxassetid://{i}",')
        else:
            brak.append(n)
    linie.append("}")
    (ROOT / "src/shared/SkillTreeIcons.luau").write_text("\n".join(linie) + "\n", encoding="utf-8", newline="\n")
    for plik, kolejnosc in (("SkillTree", 25), ("SklepRobux", 26), ("OknoKuzni", 27), ("OknoEnchantera", 28)):
        gui = {"ClassName": "ScreenGui", "Properties": {"Enabled": False, "ResetOnSpawn": False, "IgnoreGuiInset": True,
                                                      "ZIndexBehavior": "Sibling", "DisplayOrder": kolejnosc}, "Children": []}
        (ROOT / f"src/gui/{plik}.model.json").write_text(json.dumps(gui, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"ok: {len(nazwy) - len(brak)} grafik; bez ID: {brak or '-'}")


if __name__ == "__main__":
    main()
