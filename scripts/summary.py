#!/usr/bin/env python3
"""Print the tables of the README from the CSV files. Standard library only.

    python3 scripts/summary.py
"""
import csv, pathlib
from collections import defaultdict
from statistics import median

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"


def rows(name):
    with open(DATA / name, newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def table(head, body):
    print("| " + " | ".join(head) + " |")
    print("| --- |" + " ---: |" * (len(head) - 1))
    for r in body:
        print("| " + " | ".join(str(x) for x in r) + " |")
    print()


def printers():
    """Same 28 models, same settings: total hours and the median ratio to a Bambu Lab P1S."""
    t = defaultdict(dict)
    for r in rows("printer-speed-slices.csv"):
        if (r["layer_height_mm"], r["infill_percent"], r["walls"]) != ("0.2", "15", "2"):
            continue
        if r["printer"] == "Creality Ender-3" and r["slicer"].startswith("Prusa"):
            continue  # the cross-check of the slicer, not a ninth printer
        t[r["printer"]][r["model"]] = int(r["print_time_s"])
    ref = t["Bambu Lab P1S"]
    out = []
    for p, m in sorted(t.items(), key=lambda x: sum(x[1].values())):
        assert len(m) == 28, p
        out.append((p, sum(m.values()) / 3600, median(m[k] / ref[k] for k in m)))
    return out


def infill():
    """Change against 2 walls and 15% grid: median of eight models, filament averaged over the two printers."""
    d = {(r["printer"], r["model"], r["walls"], r["infill_pattern"], int(r["infill_percent"])):
         (float(r["filament_g"]), int(r["print_time_s"])) for r in rows("infill-slices.csv")}
    models = {k[1] for k in d}
    e3, mk4 = "Creality Ender-3", "Prusa MK4 Input Shaper"

    def change(printer, walls, pattern, pct, i):
        return (median(d[printer, m, walls, pattern, pct][i] / d[printer, m, "2", "grid", 15][i] for m in models) - 1) * 100

    def line(walls, pattern, pct):
        grams = (change(e3, walls, pattern, pct, 0) + change(mk4, walls, pattern, pct, 0)) / 2
        return grams, change(e3, walls, pattern, pct, 1), change(mk4, walls, pattern, pct, 1)

    percent = [(f"{p}%", *line("2", "grid" if p < 100 else "rectilinear", p)) for p in (0, 5, 10, 15, 20, 30, 40, 50, 100)]
    names = sorted({k[3] for k in d if k[4] == 15 and k[2] == "2"})
    pattern = sorted(((n, *line("2", n, 15)) for n in names), key=lambda r: r[2])
    walls = [("2 walls, 15%", *line("2", "grid", 15)), ("3 walls, 15%", *line("3", "grid", 15)),
             ("4 walls, 15%", *line("4", "grid", 15)), ("2 walls, 30%", *line("2", "grid", 30)),
             ("2 walls, 50%", *line("2", "grid", 50))]
    return percent, pattern, walls


def signed(x):
    x = round(x)
    return "0%" if x == 0 else f"{x:+d}%"


def spools():
    one = [r for r in rows("empty-spool-weights.csv") if r["filament_on_spool_g"] == "1000"]
    for kind in ("cardboard", "plastic"):
        w = [float(r["empty_spool_g"]) for r in one if r["spool_material"] == kind]
        print(f"{kind}: {len(w)} spools, median {median(w):.0f} g, {min(w):.0f} to {max(w):.0f} g")
    print()


if __name__ == "__main__":
    print("## Printers\n")
    table(["Printer", "All 28 models", "Compared with P1S"], [(p, f"{h:.1f} h", f"{x:.2f}×") for p, h, x in printers()])
    percent, pattern, walls = infill()
    for title, first, body in (("Infill percentage", "Infill (grid)", percent), ("Infill pattern at 15%", "Pattern", pattern),
                               ("Walls or infill", "Setting", walls)):
        print(f"## {title}\n")
        table([first, "Filament", "Time, Ender-3", "Time, MK4"], [(r[0], *map(signed, r[1:])) for r in body])
    print("## Empty 1 kg spools\n")
    spools()
