# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Create a new product CAD repository from the shared FortneyMFG product template."""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

TEMPLATE_DIR = Path(__file__).resolve().parent / "templates" / "product"
_SLUG_RE = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")


def scaffold_product(
    directory: str | Path,
    *,
    name: str | None = None,
    slug: str | None = None,
    fortney_cad_ref: str = "v0.1.0",
    lock: bool = True,
) -> Path:
    """Render the product template into ``directory`` and return its resolved path.

    The directory name is the default repository slug; ``slug`` and ``name`` override
    it. With ``lock=True`` (default) ``uv lock`` is run in the new repository when
    ``uv`` is on PATH; failure is reported as a warning rather than aborting.
    """
    target = Path(directory).resolve()
    slug = (slug or target.name).lower()
    if not _SLUG_RE.match(slug):
        raise ValueError(
            f"invalid product slug {slug!r}: use lowercase letters, digits and single hyphens"
        )
    package = slug.replace("-", "_")
    name = name or " ".join(part.capitalize() for part in slug.split("-"))
    if not name.strip() or any(ch in name for ch in "\r\n"):
        raise ValueError("product name must be a non-empty single line")
    if not fortney_cad_ref.strip():
        raise ValueError("fortney-cad ref must not be empty")
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise FileExistsError(f"{target} already exists and is not empty")

    replacements = {
        "__SLUG__": slug,
        "__PACKAGE__": package,
        "__NAME__": name.strip(),
        "__FORTNEY_CAD_REF__": fortney_cad_ref.strip(),
        "__YEAR__": str(date.today().year),
    }

    for src in sorted(TEMPLATE_DIR.rglob("*")):
        rel = src.relative_to(TEMPLATE_DIR)
        rel = Path(*(part.replace("__PACKAGE__", package).replace("__SLUG__", slug) for part in rel.parts))
        dest = target / rel
        if src.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        data = src.read_bytes()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            pass
        else:
            for token, value in replacements.items():
                text = text.replace(token, value)
            data = text.encode("utf-8")
        dest.write_bytes(data)

    if lock:
        _try_uv_lock(target)
    return target


def _try_uv_lock(target: Path) -> None:
    uv = shutil.which("uv")
    if uv is None:
        print("warning: uv not found; run 'uv lock' in the new repository", file=sys.stderr)
        return
    result = subprocess.run([uv, "lock"], cwd=target, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        print(
            "warning: 'uv lock' failed; run it yourself once network/ref is available:\n"
            + (result.stderr or result.stdout).strip(),
            file=sys.stderr,
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="fortney-cad-new",
        description="Create a new FortneyMFG product CAD repository from the shared template.",
    )
    parser.add_argument("directory", help="directory to create (its name is the default slug)")
    parser.add_argument("--name", help="human product name (default: derived from the slug)")
    parser.add_argument("--slug", help="repository/product slug (default: directory name)")
    parser.add_argument(
        "--fortney-cad-ref",
        default="v0.1.0",
        help="fortney-cad git tag/commit the new product pins (default: v0.1.0)",
    )
    parser.add_argument("--no-lock", action="store_true", help="skip running 'uv lock'")
    args = parser.parse_args(argv)
    try:
        target = scaffold_product(
            args.directory,
            name=args.name,
            slug=args.slug,
            fortney_cad_ref=args.fortney_cad_ref,
            lock=not args.no_lock,
        )
    except (ValueError, FileExistsError) as exc:
        parser.error(str(exc))
    print(f"Created {target}")
    print("Next steps:")
    print(f"  cd {target}")
    print("  uv sync")
    print("  uv run pytest -q")
    print("  uv run python -m <package>.export")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
