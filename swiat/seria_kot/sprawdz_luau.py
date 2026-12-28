#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prosta kontrola plików Luau bez Studio: nawiasy, bloki (function/do/then/repeat … end/until), nieznane nazwy.

    python -B swiat/seria_kot/sprawdz_luau.py swiat/seria_kot/zrodla/*.luau
Nie zastępuje próby w Play: typów, pól i metod nie sprawdza. Nazwy globalne spoza listy trafiają do „nieznane”.
"""
import re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TOK = re.compile(r"""--\[(=*)\[.*?\]\1\]|--[^\n]*|\[(=*)\[.*?\]\2\]|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`|\d[\w.]*(?:e[+-]?\d+)?|[A-Za-z_]\w*|\.\.\.|\.\.=?|::|->|[=~<>+\-*/%^]=|//|\S""", re.S)
WYR = set("= ( , { [ return + - * / // % ^ .. == ~= < > <= >= and or not += -= *= /= ..= :: in".split())
for plik in sys.argv[1:]:
    s = open(plik, encoding="utf-8").read()
    stos, bledy, poprz = [], [], None
    for m in TOK.finditer(s):
        t = m.group(0)
        if t.startswith("--"):
            continue
        ln = s.count("\n", 0, m.start()) + 1
        if t in "([{" and len(t) == 1:
            stos.append((t, ln))
        elif t in ")]}" and len(t) == 1:
            para = {")": "(", "]": "[", "}": "{"}[t]
            while stos and stos[-1][0] == "ifw+":           # koniec wyrażenia if … else …
                stos.pop()
            if not stos or stos[-1][0] != para:
                bledy.append((ln, "zły nawias %s, na stosie %s" % (t, stos[-1:] )))
                break
            stos.pop()
        elif t == "if":
            if poprz in WYR or (poprz in ("then", "else") and stos and stos[-1][0] in ("ifw", "ifw+")):
                stos.append(("ifw", ln))
            else:
                stos.append(("if", ln))
        elif t == "elseif":
            while stos and stos[-1][0] == "ifw+":
                stos.pop()
            if not stos or stos[-1][0] not in ("if", "ifw"):
                bledy.append((ln, "elseif bez if: %s" % stos[-1:])); break
        elif t == "else":
            while stos and stos[-1][0] == "ifw+":
                stos.pop()
            if not stos or stos[-1][0] not in ("if", "ifw"):
                bledy.append((ln, "else bez if: %s" % stos[-1:])); break
            if stos[-1][0] == "ifw":
                stos[-1] = ("ifw+", stos[-1][1])
        elif t in ("function", "do", "repeat"):
            while stos and stos[-1][0] == "ifw+" and t == "do":
                stos.pop()
            # „for/while … do” to jeden blok
            stos.append((t, ln))
        elif t in ("end", "until"):
            while stos and stos[-1][0] == "ifw+":
                stos.pop()
            ocz = ("repeat",) if t == "until" else ("function", "do", "if")
            if not stos or stos[-1][0] not in ocz:
                bledy.append((ln, "%s zamyka %s" % (t, stos[-1:]))); break
            stos.pop()
        poprz = t
    while stos and stos[-1][0] == "ifw+":
        stos.pop()
    print(plik, "OK" if not bledy and not stos else "BŁĄD %s stos=%s" % (bledy, stos[-3:]))
    # nazwy użyte, a nigdzie nie zdefiniowane w pliku (zgrubnie)
    czysty = re.sub(r"--\[\[.*?\]\]|--[^\n]*", "", s, flags=re.S)
    czysty = re.sub(r'"(?:\\.|[^"\\\n])*"', '""', czysty)
    zdef = set(re.findall(r"\blocal\s+function\s+(\w+)", czysty)) | set("math table string workspace game require task os tick pcall warn print tostring tonumber typeof type assert error ipairs pairs next select unpack setmetatable getmetatable Instance Vector3 Vector2 CFrame Color3 Enum UDim2 UDim Random RaycastParams NumberSequence NumberRange ColorSequence ColorSequenceKeypoint NumberSequenceKeypoint RunService self nil true false and or not if then else elseif end for in do while repeat until return local function break continue export".split())
    for g_ in re.findall(r"\blocal\s+([^=\n]+?)\s*(?:=|\n)", czysty):
        for n in g_.split(","):
            n = n.split(":")[0].strip()
            if re.fullmatch(r"\w+", n): zdef.add(n)
    for g_ in re.findall(r"\bfor\s+([^=\n]+?)\s*(?:=|\bin\b)", czysty):
        for n in g_.split(","): zdef.add(n.split(":")[0].strip())
    for g_ in re.findall(r"\bfunction\b[^()\n]*\(([^)]*)\)", czysty):
        for n in g_.split(","): zdef.add(n.split(":")[0].strip())
    uzyte = {}
    for m in re.finditer(r"(?<![\w.:])([A-Za-z_]\w*)", czysty):
        n = m.group(1)
        po = czysty[m.end():m.end() + 3].lstrip()
        if n in zdef: continue
        if re.match(r"=[^=]", po + " ") : continue                    # pole tabeli
        uzyte.setdefault(n, czysty.count("\n", 0, m.start()) + 1)
    print("   nieznane:", {k: v for k, v in uzyte.items()})
