<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# __NAME__

Parametric CAD for **__NAME__**, written in code with
[build123d](https://build123d.readthedocs.io/) on the shared
[`fortney-cad`](https://github.com/FortneyManufacturingLLC/fortney-cad) toolkit.

This repository holds only the product: parameters, geometry, tests, exports and docs.
Anything reusable belongs in `fortney-cad`, not here.

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Python 3.11+ (3.13 recommended).

```powershell
uv sync
uv run pytest -q
uv run python -m __PACKAGE__.export
```

`exports/` is committed: the `CAD` workflow regenerates it and fails if the committed
files are stale.

## Layout

| Path | What it is |
|---|---|
| `src/__PACKAGE__/params.py` | Every dimension as data; each variant is an entry in `VARIANTS` |
| `src/__PACKAGE__/model.py` | build123d geometry (`build_part(params)`) |
| `src/__PACKAGE__/export.py` | Regenerates `exports/<variant>.step`, `.stl` and `metrics.json` |
| `tests/test_model.py` | Geometry regression checks (bounds, volume, invariants) |
| `exports/` | Generated CAD deliverables and metrics |

## Adding or changing a variant

1. Edit `Params` values or add an entry to `VARIANTS` in `params.py`.
2. Edit `build_part()` in `model.py` when the shape needs to change.
3. Run `uv run python -m __PACKAGE__.export` and commit the regenerated `exports/`.
4. Run `uv run pytest -q`.

## Shared tooling

- Geometry helpers, deterministic STEP export and metrics come from `fortney-cad`, pinned
  in `pyproject.toml` and in `.github/workflows/cad.yml`. Bump both together in one
  reviewed change.
- New shared helpers go upstream to
  [`fortney-cad`](https://github.com/FortneyManufacturingLLC/fortney-cad); never copy them
  into this repository.
- `.github/workflows/cad.yml` calls the reusable CAD workflow; this repository carries no
  build logic of its own.

## Licensing

Mixed-license repository following Fortney Manufacturing LLC policy:

- Hardware designs and CAD outputs (`exports/`, geometry source `model.py`, `params.py`):
  **CERN-OHL-S-2.0** (`LICENSE`, `LICENSES/CERN-OHL-S-2.0.txt`)
- Python software (`export.py`, tests): **GPL-3.0-only** (`LICENSES/GPL-3.0-only.txt`)
- Documentation (`README.md`, policy documents): **CC-BY-SA-4.0**
  (`LICENSES/CC-BY-SA-4.0.txt`)

See [`NOTICE`](NOTICE) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
