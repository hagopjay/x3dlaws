# One house, six readers

An IFC file can be written in many ways that mean the same building. This part rewrites random walls, slabs, columns, gables and small buildings by 63 laws, lets six geometry engines read both files, and compares volume, surface, centre and box of every element.

| Engine | Laws broken, 1,260 pairs each | Elements of 34 real files: with the others / apart / none |
| --- | --- | --- |
| IFC++ 2.7 | 0 | 1,478 / 1 / 0 |
| IfcOpenShell 0.9.0, OpenCASCADE | 1 | 1,479 / 0 / 0 |
| IfcOpenShell 0.9.0, CGAL | 2 | 1,478 / 0 / 1 |
| IFClite 41.0.0 | 1, repaired 0 | 1,479 / 0 / 0 |
| web-ifc 0.0.81 | 2 | 1,479 / 0 / 0 |
| ifcfast 0.6.5 | 11 | 1,479 / 0 / 0 |

"With the others" means the same surface, and the same volume where the shells are closed. None of the 34 files uses a way of writing on which the engines part.

## Run it

```
python check.py webifc 20                       # 63 laws, 20 pairs each
python check.py cgal 20 --law "long way up"
python real.py FOLDER_OF_IFCS                   # real files, all engines
python house.py house.json                      # the house of the page, ten writings
node mend.mjs in.ifc out.ifc                    # rewrites a file into forms that engines read alike
```

Run in `ifc/`. `IFC_PYTHON` is a Python with ifcopenshell, ifcfast, numpy and shapely. `IFC_JS` is a folder in which `npm install web-ifc` was run. `IFCLITE` is `engines/ifclite`, built with cargo. `IFCPP` is `engines/ifcplusplus/read.cpp`, built against IFC++.

`mend.mjs` uses the laws in reverse. It joins a second index into the first, turns "kept" into "cut away", gives directions length 1, and works mirrors into outlines. On the house, nine of the eleven places are rewritten. Unions stay as they are.

The laws are in [LAWS-BUILDING.md](LAWS-BUILDING.md), the theorems in `lean/Laws/Building.lean`, the repair in `ifc/fixes/`, and drafts for the makers in `reports/`.

## Limits

Only bodies are compared: no colours, properties or relations. Curved profiles are compared with a tolerance of 3 %. The real files are samples, not projects of a building firm. Prior work: the GeoBIM benchmark of 2019 (arXiv 2007.10951) compared how programs read and measure the same files.
