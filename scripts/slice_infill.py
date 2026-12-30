#!/usr/bin/env python3
"""Slice your own STL files at different infill settings and write one CSV row per slice.

This is how data/infill-slices.csv was made. It needs PrusaSlicer 2.7 or newer
on the command line and its vendor profiles (the .ini files that ship with it).

    python3 scripts/slice_infill.py part.stl bracket.stl -o my-slices.csv
    python3 scripts/slice_infill.py part.stl --patterns grid gyroid --infill 10 15 20 --walls 2 3

The times are the slicer's own estimates. Nothing is printed.
"""
import argparse, csv, pathlib, re, subprocess, sys, tempfile

PRINTERS = {
    "ender3": ("Creality Ender-3", "Creality", "Creality Ender-3 (0.4 mm nozzle)",
               "0.20 mm NORMAL (0.4 mm nozzle) @CREALITY", "Generic PLA @CREALITY"),
    "mk4is": ("Prusa MK4 Input Shaper", "PrusaResearch", "Original Prusa MK4 Input Shaper 0.4 nozzle",
              "0.20mm SPEED @MK4IS 0.4", "Generic PLA @PGIS"),
}
SKIP = ("compatible_", "printer_", "default_", "variants", "family", "technology", "renamed")
UNIT = {"d": 86400, "h": 3600, "m": 60, "s": 1}


def read_bundle(path):
    """Read a PrusaSlicer vendor bundle into {section: {key: value}}."""
    out, cur = {}, None
    for line in path.read_text(encoding="utf8").splitlines():
        if re.match(r"\[.+\]$", line):
            cur = out.setdefault(line[1:-1], {})
        elif cur is not None and "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            cur[key.strip()] = value.strip()
    return out


def flatten(bundle, kind, name):
    """Follow 'inherits' and return the full preset."""
    section = bundle[f"{kind}:{name}"]
    out = {}
    for parent in filter(None, (p.strip() for p in section.get("inherits", "").split(";"))):
        out.update(flatten(bundle, kind, parent))
    out.update({k: v for k, v in section.items() if k != "inherits"})
    return out


def base_config(profiles, key):
    label, vendor, printer, process, filament = PRINTERS[key]
    bundle = read_bundle(profiles / f"{vendor}.ini")
    try:
        cfg = {**flatten(bundle, "filament", filament), **flatten(bundle, "print", process),
               **flatten(bundle, "printer", printer)}
    except KeyError as missing:
        sys.exit(f"Preset {missing} is not in {vendor}.ini. Your PrusaSlicer version may have renamed it.")
    cfg = {k: v for k, v in cfg.items() if k == "printer_technology" or not k.startswith(SKIP)}
    cfg.update(filament_density="1.24", skirts="0", brim_width="0", binary_gcode="0", support_material="0")
    return label, cfg


def slice_one(slicer, cfg, stl, folder):
    ini, gcode = folder / "c.ini", folder / "c.gcode"
    ini.write_text("\n".join(f"{k} = {v}" for k, v in cfg.items()))
    gcode.unlink(missing_ok=True)
    run = subprocess.run([slicer, "--load", ini, "-g", "-o", gcode, stl], capture_output=True, text=True)
    if not gcode.exists():
        sys.exit(f"Slicing {stl} failed: {run.stderr[-300:]}")
    text = gcode.read_text(errors="ignore")
    grams = float(re.search(r"; filament used \[g\] = ([\d.]+)", text)[1])
    clock = re.search(r"normal mode\) = (.+)", text)[1]
    return grams, sum(int(n) * UNIT[u] for n, u in re.findall(r"(\d+)([dhms])", clock))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("stl", nargs="+", type=pathlib.Path)
    a.add_argument("-o", "--out", default="slices.csv")
    a.add_argument("--printers", nargs="+", choices=PRINTERS, default=list(PRINTERS))
    a.add_argument("--patterns", nargs="+", default=["grid"])
    a.add_argument("--infill", nargs="+", type=int, default=[0, 10, 15, 20, 30, 50])
    a.add_argument("--walls", nargs="+", type=int, default=[2])
    a.add_argument("--profiles", type=pathlib.Path, default=pathlib.Path("/usr/share/PrusaSlicer/profiles"))
    a.add_argument("--slicer", default="prusa-slicer")
    o = a.parse_args()
    for stl in o.stl:
        if not stl.is_file():
            sys.exit(f"No such file: {stl}")
    with tempfile.TemporaryDirectory() as tmp, open(o.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "printer", "walls", "infill_pattern", "infill_percent", "filament_g", "print_time_s"])
        for key in o.printers:
            label, cfg = base_config(o.profiles, key)
            for stl in o.stl:
                for walls in o.walls:
                    # most patterns cannot fill solid, so 100% is always rectilinear and sliced once
                    jobs = dict.fromkeys(("rectilinear" if pct == 100 else p, pct) for p in o.patterns for pct in o.infill)
                    for pattern, pct in jobs:
                        g, t = slice_one(o.slicer, {**cfg, "perimeters": walls, "fill_pattern": pattern,
                                                    "fill_density": f"{pct}%"}, stl, pathlib.Path(tmp))
                        row = [stl.stem, label, walls, pattern, pct, g, t]
                        w.writerow(row)
                        print(*row)
    print(f"Wrote {o.out}")


if __name__ == "__main__":
    main()
