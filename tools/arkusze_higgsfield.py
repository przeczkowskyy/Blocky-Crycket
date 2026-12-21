#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Arkusze ikon przedmiotów z Higgsfield (wiersz poleceń `higgsfield`) według pliku JSON z opisami.

    python -B tools/arkusze_higgsfield.py <opis.json> [--tylko a,b] [--seed-plus N] [--sucho]

Prompt = stały początek + "wspolne" + "srodek" arkusza + stały koniec + negative (trzy stałe części czytane 1:1 z
.claude/skills/asset/references/prompt-templates.md). Opis JSON: {"wyjscie": folder, "model", "rozdzielczosc",
"wspolne", "referencje": [pliki wspólne], "arkusze": {id: {"seed", "proporcje", "siatka", "ref": [pliki], "srodek"}}}.
Wynik: <wyjscie>/<id>_s<seed>.png i wpis w <wyjscie>/wynik.json. Płatne (kredyty) — uruchamiać po zgodzie człowieka.
"""
import argparse, concurrent.futures as cf, json, os, re, shutil, subprocess, sys, urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SZABLONY = os.path.join(REPO, ".claude/skills/asset/references/prompt-templates.md")


def stale():
    t = open(SZABLONY, encoding="utf-8").read()
    def blok(naglowek):
        return re.search(re.escape(naglowek) + r".*?```text\n(.*?)\n```", t, re.S).group(1).strip()
    return blok("## STAŁY POCZĄTEK"), blok("## STAŁY KONIEC"), blok("## STAŁY NEGATIVE PROMPT")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("opis"); ap.add_argument("--tylko"); ap.add_argument("--seed-plus", type=int, default=0)
    ap.add_argument("--sucho", action="store_true")
    a = ap.parse_args()
    d = json.load(open(a.opis, encoding="utf-8"))
    poczatek, koniec, negative = stale()
    wyj = os.path.join(REPO, d["wyjscie"]); os.makedirs(wyj, exist_ok=True)
    chce = set(a.tylko.split(",")) if a.tylko else set(d["arkusze"])
    # Windows: `higgsfield.cmd` przechodzi przez cmd.exe, które ucina prompt na „&” (21.12.2026: 9 pustych zleceń) —
    # dlatego wołamy program z paczki npm bezpośrednio.
    hf = shutil.which("higgsfield") or "higgsfield"
    exe = os.path.join(os.path.dirname(hf), "node_modules", "@higgsfield", "cli", "vendor", "hf.exe")
    if os.name == "nt":
        if not os.path.isfile(exe): sys.exit("brak %s — nie wołam pliku .cmd (ucina prompt)" % os.path.basename(exe))
        hf = exe

    def jeden(k):
        s = d["arkusze"][k]; seed = s["seed"] + a.seed_plus
        prompt = " ".join([poczatek, d["wspolne"].replace("{siatka}", s["siatka"]), s["srodek"], koniec]) + "\n\n" + negative
        refs = [os.path.join(REPO, r) for r in d["referencje"] + s.get("ref", [])]
        brak = [r for r in refs if not os.path.isfile(r)]
        if brak: return k, "BRAK referencji: %s" % brak
        if a.sucho: return k, "%d znaków, %d referencji, seed %d" % (len(prompt), len(refs), seed)
        cmd = [hf, "generate", "create", d["model"], "--prompt", prompt, "--resolution", d["rozdzielczosc"],
               "--aspect_ratio", s["proporcje"], "--thinking_level", "high", "--seed", str(seed),
               "--wait", "--wait-timeout", "10m", "--json"]
        for r in refs: cmd += ["--image-references", r]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        url = re.search(r'https://[^"\s]+\.(?:png|jpe?g|webp)', p.stdout or "")
        jid = re.search(r'"id":\s*"([0-9a-f-]{36})"', p.stdout or "")
        if not url: return k, "BŁĄD: " + re.sub(r"\S+@\S+", "<mail>", ((p.stderr or "") + (p.stdout or ""))[-400:])
        cel = os.path.join(wyj, "%s_s%d.png" % (k, seed))
        with urllib.request.urlopen(urllib.request.Request(url.group(0), headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as r, open(cel, "wb") as f:
            f.write(r.read())
        return k, {"plik": os.path.relpath(cel, REPO).replace("\\", "/"), "seed": seed, "zadanie": jid.group(1) if jid else None}

    dziennik = os.path.join(wyj, "wynik.json")
    log = json.load(open(dziennik, encoding="utf-8")) if os.path.isfile(dziennik) else []
    with cf.ThreadPoolExecutor(3) as ex:
        for k, w in ex.map(jeden, [k for k in d["arkusze"] if k in chce]):
            print(k, "→", w, flush=True)
            if isinstance(w, dict): log.append(dict(id=k, **w))
    if not a.sucho: json.dump(log, open(dziennik, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
