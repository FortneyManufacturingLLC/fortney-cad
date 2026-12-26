<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 Fortney Manufacturing LLC -->
# FortneyMFG CAD Toolkit

Shared build123d toolkit for Fortney Manufacturing LLC mechanical/product CAD. The
reusable code lives here once; each product repository carries only its own parameters,
geometry, tests and exports.

This repo is the CAD counterpart to
[`hardware-viewer`](https://github.com/FortneyManufacturingLLC/hardware-viewer) and
[`engineering-standards`](https://github.com/FortneyManufacturingLLC/engineering-standards):
product repositories consume it at a pinned tag and never copy geometry helpers.

## What is shared

| Piece | Where | Purpose |
|---|---|---|
| Coloured STEP writer | `src/fortney_cad/step_builder.py` | `StepBuilder`: queue coloured primitives/solids, write a STEP with per-face XCAF colours that KiCad's 3D importer and GLB exporter read |
| Deterministic STEP export | `src/fortney_cad/export.py` | `export_step`: `build123d.export_step` with a normalised `FILE_NAME` timestamp, pcurves omitted and real literals rounded to 11 significant digits (needed for byte-reproducible STEP files across Windows and Linux runners) |
| Shape metrics | `src/fortney_cad/metrics.py` | `shape_metrics`: volume, bounding box/size, solid count and optional mass for tests and export manifests |
| Product scaffold | `src/fortney_cad/scaffold.py`, `src/fortney_cad/templates/product/` | `fortney-cad-new` creates a new product repository from the standard template |
| Reusable CI workflow | `.github/workflows/cad-ci.yml` | Locks deps, runs product tests, regenerates exports and fails if committed exports are stale |

There is deliberately no product geometry, parameter set, board-specific catalog or vendor
CAD in this repository.

## Using it from a product repository

`pyproject.toml`:

```toml
dependencies = [
  "fortney-cad @ git+https://github.com/FortneyManufacturingLLC/fortney-cad@v0.1.0",
]
```

`.github/workflows/cad.yml`:

```yaml
name: CAD
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  cad:
    uses: FortneyManufacturingLLC/fortney-cad/.github/workflows/cad-ci.yml@v0.1.4
    with:
      build-command: uv run python -m my_product.export
```

Bump the dependency ref and the workflow ref together in one reviewed change. `main` is
development; tag refs are the stable consumption points (track `main` only during pilots).

### Reusable workflow inputs

| Input | Default | Meaning |
|---|---|---|
| `python-version` | `3.13` | Python used to install and run the project |
| `test-command` | `uv run pytest -q` | Product test command; empty skips the step |
| `build-command` | *(empty)* | Command that regenerates committed exports; empty skips the build and drift check |
| `export-paths` | `exports` | Space-separated repo-relative paths whose regenerated files must match what is committed |

The workflow expects a committed `uv.lock` (`uv sync --frozen`). The drift step fails with
the list of changed/new files in `export-paths`; run the build command locally and commit
the result.

### Private git dependencies

If a product depends on another private repository (for example the
`fortney-click-stop-box` geometry engine), add a read-only SSH **deploy key** to that
dependency repository and store the matching private key as an Actions secret in the
product repository, then pass it to the reusable workflow:

```yaml
jobs:
  cad:
    uses: FortneyManufacturingLLC/fortney-cad/.github/workflows/cad-ci.yml@v0.1.4
    secrets:
      deploy_key: ${{ secrets.CAD_DEPLOY_KEY }}
    with:
      build-command: uv run python -m my_product.export
```

The workflow writes the key to a private file, trusts GitHub's SSH host key and rewrites
`https://github.com/` git URLs to SSH for the run, so `uv sync --frozen` can fetch private
`git+https` pins without exposing a personal access token. Omit `secrets:` when all
dependencies are public.

## Creating a new product repository

```powershell
uvx --from git+https://github.com/FortneyManufacturingLLC/fortney-cad@v0.1.0 `
  fortney-cad-new ../my-product --name "My Product"
cd ../my-product
uv sync
uv run pytest -q
uv run python -m my_product.export
```

`fortney-cad-new` renders `templates/product/` with the product slug/package/name, pins
`--fortney-cad-ref` (default `v0.1.0`) in both `pyproject.toml` and the CI caller, and
runs `uv lock` when `uv` is available (`--no-lock` skips it). The template ships a starter
parametric mounting plate with variants, geometry tests, export script, mixed-license
layout (CERN-OHL-S-2.0 hardware, GPL-3.0-only scripts, CC-BY-SA-4.0 docs) and the CI
caller.

## What stays in a product repository

- `src/<package>/params.py` — every dimension as data; variants are entries in `VARIANTS`
- `src/<package>/model.py` — build123d geometry
- `src/<package>/export.py` — regenerates `exports/` (`*.step`, `*.stl`, `metrics.json`)
- `tests/` — geometry regression checks
- `exports/` — committed deliverables
- product docs, `LICENSE`/`NOTICE`/`THIRD_PARTY_NOTICES.md`, and the small CI caller

If a file would be useful in a second product, it belongs here instead.

## House style

- Units are millimetres; STEP is the exchange format and is written with
  `fortney_cad.export_step` for byte-reproducible output (normalised timestamp, no
  pcurves, 11-significant-digit reals). Pass `write_pcurves=True` only when a consumer
  explicitly needs pcurves.
- `StepBuilder` accumulates solids in the model frame used by the hardware repos:
  +X right, +Y up the board/forward, +Z out of the board (height above the PCB).
- Pin `build123d==0.13.0` via this toolkit's dependency and lockfile; bump it here, never
  per product.

## Current consumers

| Product | Consumption |
|---|---|
| [CRSF / ELRS Receiver Bay](https://github.com/FortneyManufacturingLLC/CRSF-ELRS-Receiver-Bay) | `StepBuilder` for coloured receiver/header STEP bodies |
| [Click Stop Rimfire Ammo Boxes](https://github.com/FortneyManufacturingLLC/click-stop-rimfire-ammo-boxes) | Private product repo: `export_step` deterministic STEP exports, `shape_metrics` and the reusable CAD CI (`v0.1.4`) |

## Licensing

Mixed-license repository following Fortney Manufacturing LLC policy:

- Python package, tests, workflows and scaffold template source (`src/`, `tests/`,
  `.github/workflows/`): **GPL-3.0-only** (`LICENSE`, `LICENSES/GPL-3.0-only.txt`)
- Documentation (`README.md`, `NOTICE`): **CC-BY-SA-4.0**
  (`LICENSES/CC-BY-SA-4.0.txt`)

Repositories generated from the scaffold are separate works with their own license files
(CERN-OHL-S-2.0 for hardware, GPL-3.0-only for scripts, CC-BY-SA-4.0 for docs). Third-party
dependencies (build123d, OCP/OpenCascade, uv, pytest) are not bundled or relicensed here.
See [`NOTICE`](NOTICE).
