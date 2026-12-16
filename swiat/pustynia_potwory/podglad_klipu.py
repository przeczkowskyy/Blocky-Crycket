# -*- coding: utf-8 -*-
"""Film i arkusz klatek klipu potwora z tego folderu: zwykły podglad_postaci.py na blender_gladkie.py (nowe bryły).

    python -B swiat/pustynia_potwory/podglad_klipu.py <id> <folder_wyników> <klip>[,<klip>…] [szerokość]
"""
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(TU)))
from swiat.postacie.biblioteka import podglad_postaci as pp  # noqa: E402

pp.SKRYPT = os.path.join(TU, "blender_gladkie.py")


def main():
    mid, wyj, klipy = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
    for k in klipy:
        sys.argv = ["podglad_postaci.py", "--modul", os.path.join(TU, mid + ".py"), "--wyj", wyj, "--klip", k, "--szer", sys.argv[4] if len(sys.argv) > 4 and sys.argv[4].isdigit() else "480"]
        pp.main()


if __name__ == "__main__":
    main()
