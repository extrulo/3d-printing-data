# 3D printing data

Print times, filament weights and empty spool weights for desktop FDM printers, as plain CSV files. The 805 slices change one thing at a time: another printer, more infill, a different pattern, an extra wall.

Collected by [Extrulo](https://extrulo.com), a site with free 3D printing calculators. Free to use, also commercially, under CC BY 4.0.

> The times and weights come from slicers. They are estimates, not timed prints.

| File | What is in it | Rows | Explained on |
| --- | --- | ---: | --- |
| [printer-speed-slices.csv](data/printer-speed-slices.csv) | The same 28 models sliced for 8 printers, plus layer height, infill and walls on three of them | 373 | [3D printer speed comparison](https://extrulo.com/3d-printer-speed-comparison) |
| [infill-slices.csv](data/infill-slices.csv) | 8 models, 12 infill percentages, 12 patterns and 2 to 4 walls, on two printers | 432 | [3D print infill guide](https://extrulo.com/guides/3d-print-infill) |
| [empty-spool-weights.csv](data/empty-spool-weights.csv) | What the empty spool weighs, 29 filament brands, with the source of every number | 40 | [Empty spool weights](https://extrulo.com/guides/empty-spool-weights) |

## How fast are the printers?

![Bar chart of the hours eight printers need for the same 28 models, from 23.9 on the Creality K1 to 103.4 on the ELEGOO Neptune 3 Pro](charts/printers.png)

The fastest needs 23.9 hours for all 28 models and the slowest 103.4. On the same part, an original Ender-3 takes about three times as long as a Bambu Lab P1S.

| Printer | All 28 models | Compared with P1S |
| --- | ---: | ---: |
| Creality K1 | 23.9 h | 0.92× |
| Bambu Lab P1S | 25.0 h | 1.00× |
| Prusa MK4 Input Shaper | 29.0 h | 1.17× |
| Bambu Lab A1 | 31.2 h | 1.21× |
| Creality Ender-3 V3 SE | 44.8 h | 1.76× |
| Creality Ender-3 | 81.9 h | 3.15× |
| Creality Ender-3 V2 | 83.5 h | 3.11× |
| ELEGOO Neptune 3 Pro | 103.4 h | 3.91× |

The last column is the median over the 28 models, so one large part doesn't decide it.

## What does infill cost?

Every row is compared with 2 walls and 15% grid on the same model and printer.

| Setting | Filament | Time, Ender-3 | Time, MK4 |
| --- | ---: | ---: | ---: |
| 2 walls, 10% | -11% | -7% | -5% |
| 2 walls, 30% | +31% | +20% | +17% |
| 2 walls, 50% | +72% | +43% | +43% |
| 2 walls, 100% | +175% | +91% | +91% |
| 3 walls, 15% | +15% | +10% | +7% |
| 4 walls, 15% | +30% | +20% | +16% |

Two extra walls cost about as much as doubling the infill.

![Bar chart of the print time of eleven infill patterns against grid at 15% on two printers. Gyroid adds 4% on an Ender-3 and 16% on a Prusa MK4](charts/infill-patterns.png)

At the same percentage most patterns use about the same filament, but the time differs, and not equally on every printer. Gyroid adds 4% on the Ender-3 and 16% on the faster MK4.

## Use the data

```python
import pandas as pd

url = "https://raw.githubusercontent.com/extrulo/3d-printing-data/main/data/printer-speed-slices.csv"
df = pd.read_csv(url)

same = df[(df.layer_height_mm == 0.2) & (df.infill_percent == 15) & (df.walls == 2)]
hours = same.groupby(["printer", "slicer"]).print_time_s.sum() / 3600
print(hours.round(1).sort_values())
```

`python3 scripts/summary.py` prints every table on this page from the CSV files. It needs nothing but Python.

### Run it on your own model

`scripts/slice_infill.py` is the script behind the infill file. Give it your STL and it slices it at several settings and writes the same kind of CSV. You need PrusaSlicer 2.7 or newer on the command line.

```
python3 scripts/slice_infill.py part.stl --patterns grid gyroid --infill 10 15 20 --walls 2 3
```

## Columns

**printer-speed-slices.csv**: `model`, `volume_cm3`, `height_mm`, `printer`, `slicer`, `layer_height_mm`, `infill_percent`, `walls`, `filament_g`, `print_time_s`

The Ender-3 is in there twice, once from OrcaSlicer and once from PrusaSlicer, to check one slicer against the other. The PrusaSlicer total is 3% higher. The table above uses the OrcaSlicer rows.

**infill-slices.csv**: `model`, `printer`, `slicer`, `walls`, `infill_pattern`, `infill_percent`, `filament_g`, `print_time_s`

Pattern names are PrusaSlicer's own: `stars` is tri-hexagon, `3dhoneycomb` is 3D honeycomb. Rows with 100% infill use `rectilinear`, because most patterns can't fill a part solid.

**empty-spool-weights.csv**: `brand`, `spool`, `filament_on_spool_g`, `empty_spool_g`, `tolerance_g`, `spool_material`, `source_type`, `source_url`, `checked`

`source_type` is `maker` when the brand publishes the weight itself, and `SpoolmanDB` when it comes from that open database.

## How it was measured

- Nozzle 0.4 mm, PLA, no supports, no brim. Speeds, top and bottom layers stay as each printer's own profile sets them, so the filament for one model differs a little between printers.
- The printer file uses OrcaSlicer 2.3.1, and PrusaSlicer 2.7.2 for the Prusa MK4. Sliced on December 23, 2026. The models are 3DBenchy in three sizes, 17 Prusa printer parts, 4 Voron parts, simple shapes and a small vase.
- The infill file uses PrusaSlicer 2.7.2 throughout, with PLA at 1.24 g/cm³. Finished on December 29, 2026. Five of its models are [free Extrulo designs](https://extrulo.com/3d-printing-ideas); the block, bracket and chess pawn are simple shapes made for the study.
- The spool weights were read on December 29, 2026. We haven't weighed the spools ourselves.

## Limits

A slicer simulates the print, and a real printer can be slower or faster. Nobody timed these prints or tested how strong the parts are. The printers are compared as they come, with their stock profiles, not at their limit. The Prusa, Voron and 3DBenchy files belong to their designers, so this repository has the results and not the files.

## Mistakes and additions

Found a wrong number, or have a spool that isn't in the list? [Open an issue](../../issues) with the brand, the spool type, the weight and where the number comes from.

## License and credit

The data, charts and scripts are under [CC BY 4.0](LICENSE). Credit Extrulo with a link to the page you used, for example:

> Data: [Extrulo, 3D printer speed comparison](https://extrulo.com/3d-printer-speed-comparison), CC BY 4.0

The rows of `empty-spool-weights.csv` marked `SpoolmanDB` come from [SpoolmanDB](https://github.com/Donkie/SpoolmanDB), copyright 2024 Donkie, MIT License. Its notice is in [NOTICE](NOTICE).

Product names belong to their owners. Extrulo is not affiliated with them.
