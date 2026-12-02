#!/usr/bin/env python3
"""Extract schematic sheets from an EasyEDA Pro project (.eprj2).

Usage: python3 eda2spice.py "../hardware/Vortex Drive.eprj2" > netlist.txt

The project is opened read-only. Connectivity comes from the schematic sheets,
not the PCB. Only the features used by this project are supported.
"""
import base64
import collections
import gzip
import json
import math
import re
import sqlite3
import sys
from pathlib import Path

SCALE = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "": 1, "k": 1e3, "M": 1e6}


def _text(data):
    return gzip.decompress(base64.b64decode(data[6:])).decode() if data.startswith("base64") else data


def _rows(text):
    return [json.loads(line.rstrip().rstrip("|")) for line in text.splitlines() if line.strip()]


def value(text):
    """'4.7nF' -> 4.7e-9, '20kΩ' -> 20000, 'B10K' -> 10000."""
    m = re.match(r"\s*[ABC]?([\d.]+)\s*([pnumkKM]?)", text)
    if not m:
        raise ValueError(f"cannot read value {text!r}")
    return float(m[1]) * SCALE["k" if m[2] == "K" else m[2]]


def load(path, sheet):
    """Return {reference: {"device", "value", "pins": {number: net}}} for one sheet."""
    db = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)
    symbols = {u: _text(d) for u, d in db.execute("select uuid, dataStr from components") if d}
    by_title = {t.lower(): u for u, t in db.execute("select uuid, title from components")
                if u in symbols and '"PIN"' in symbols[u] and "SYMBOL" in symbols[u][:60]}
    devices = {u: (t, d or "") for u, t, d in
               db.execute("select uuid, title, description from devices")}
    row = db.execute("select dataStr from documents where lower(title) = ? and docType = 1",
                     (sheet.lower(),)).fetchone()
    if not row:
        raise ValueError(f"no schematic sheet called {sheet!r}")
    items = _rows(_text(row[0]))

    attrs = collections.defaultdict(dict)
    for e in items:
        if e[0] == "ATTR":
            attrs[e[2]][e[3]] = e[4]
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x

    def join(a, b):
        parent[find(a)] = find(b)

    segments = []
    for e in items:
        if e[0] == "WIRE":
            for s in e[2]:
                for i in range(0, len(s) - 2, 2):
                    p, q = (s[i], s[i + 1]), (s[i + 2], s[i + 3])
                    segments.append((p, q, e[1]))
                    join(("w", e[1]), ("p", p))
                    join(("w", e[1]), ("p", q))
            if attrs[e[1]].get("NET"):
                join(("w", e[1]), ("N", attrs[e[1]]["NET"]))

    placed = []
    for e in items:
        if e[0] != "COMPONENT":
            continue
        cid, part, x, y, rot, mirror = e[1:7]
        a = attrs[cid]
        symbol = a.get("Symbol")
        if symbol not in symbols:
            symbol = by_title.get(part.rsplit(".", 1)[0].lower())
        if symbol is None:
            raise ValueError(f"{sheet}: no symbol for {a.get('Designator', part)}")
        current, pins, numbers = None, [], {}
        for s in _rows(symbols[symbol]):
            if s[0] == "PART":
                current = s[1]
            elif s[0] == "PIN":
                pins.append((current, s[1], s[4], s[5]))
            elif s[0] == "ATTR" and s[3] == "NUMBER":
                numbers[s[2]] = s[4]
        if len({p[0] for p in pins}) > 1:
            pins = [p for p in pins if p[0] == part]
        keys = {}
        for _, pin, px, py in pins:
            r = math.radians(rot)
            rx = px * math.cos(r) - py * math.sin(r)
            ry = px * math.sin(r) + py * math.cos(r)
            if mirror:                      # EasyEDA mirrors after rotating
                rx = -rx
            X, Y = round(x + rx, 3), round(y + ry, 3)
            key = ("p", (X, Y))
            find(key)
            for p, q, w in segments:
                if (p[0] == q[0] == X and min(p[1], q[1]) <= Y <= max(p[1], q[1])) or \
                   (p[1] == q[1] == Y and min(p[0], q[0]) <= X <= max(p[0], q[0])):
                    join(key, ("w", w))
            keys[numbers.get(pin)] = key
        reference = a.get("Designator")
        if not reference or reference.endswith("?"):
            label = a.get("Global Net Name") or a.get("Name")
            if label:                       # net ports and power flags
                for key in keys.values():
                    join(key, ("N", label))
        else:
            placed.append((reference, a, keys))

    names = {find(k): k[1] for k in list(parent) if k[0] == "N"}
    prefix, count, parts = sheet[0].lower(), 0, {}
    for reference, a, keys in placed:
        title, description = devices.get(a.get("Device"), ("?", ""))
        found = re.search(r"(?:Resistance|Capacitance):\s*([\d.]+\s*[pnumkM]?)", description)
        val = a.get("Value") or a.get("Resistance") or (found[1] if found else "")
        if val.startswith("="):
            val = ""
        if not val:                         # blank library field: use the part number
            code = re.match(r"cl10[abc](\d\d)(\d)", title.lower())
            if code:
                val = f"{int(code[1]) * 10 ** int(code[2]) / 1000:g}n"
        part = parts.setdefault(reference, {"device": title, "value": val, "pins": {}})
        for number, key in keys.items():
            root = find(key)
            if root not in names:
                count += 1
                names[root] = f"{prefix}{count}"
            part["pins"][number] = names[root]
    return parts


if __name__ == "__main__":
    for name in ("Input Output", "Filter", "Distortion", "Switching"):
        print(f"[{name}]")
        for ref, part in sorted(load(sys.argv[1], name).items()):
            pins = " ".join(f"{n}={v}" for n, v in sorted(part["pins"].items()))
            print(f"{ref:6} {part['device']:24} {part['value']:8} {pins}")
