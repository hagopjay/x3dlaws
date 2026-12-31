# Same scene, another stack: laws of USD layering

A USD scene is a stack of layers, joined by references, payloads, inherits, variants and specializes. This part rewrites a scene in ways that must not change what it says, reads both with one library, and compares the two answers.
There are 48 such laws ([LAWS-USD.md](LAWS-USD.md)). 40 rest on a theorem in `lean/Laws/Usd.lean`.

| Library | Laws broken | Pairs |
| --- | --- | --- |
| Pixar OpenUSD 26.11 | 2, and some scenes never open | 1,897 |
| openusd (Rust) 0.9.0 | 4 | 1,897 |
| the same with `usd/fixes/openusd-rust.patch` | 0 | 1,897 |
| LightUSD 1.1 release candidate | 6 | 1,897 |

## Run it
```bash
python3 -m venv ~/usd-venv && ~/usd-venv/bin/pip install usd-core==26.11
export PXR_PYTHON=~/usd-venv/bin/python
cd usd
$PXR_PYTHON check.py pixar 10                       # every law, ten pairs each
$PXR_PYTHON check.py pixar 40 --law "go-between file"
$PXR_PYTHON lawwhy.py pixar "go-between file" 8     # makes a broken pair small
$PXR_PYTHON fuzz.py pixar rust 0 100                # two libraries against each other
python3 -m pytest ../tests/test_usd.py
```
The Rust library: clone `mxpv/openusd` at cdc1ce8 into `rs/` in this folder, run `cargo build --release` in `usd/engines/rust`, and set `USD_READ` to the program. LightUSD: build `lusdcat` and set `LUSDCAT`.

## Files
- `usd/world.py` a random scene as plain data, and its text. `usd/laws.py` the laws. `usd/engines.py` the libraries. `usd/check.py` runs, `usd/shrink.py` makes small.
- `usd/desk.py`, `usd/page.py` the desk of the page: 48 writings, four contents, all answers.
- `reports/openusd.md`, `openusd-rust.md`, `lightusd.md`, `three-usd.md`: drafts, not sent. `usd/hang/` holds two files that hang Pixar's library. Keep them private until Pixar has them.

## Beside other work
The LightUSD team has a far larger Lean model of the whole specification ([usdspec-conformance](https://github.com/lighttransport/usdspec-conformance)) and compares libraries with Pixar's. Laws need no library as the judge, so they can also find what is wrong in Pixar's own.
