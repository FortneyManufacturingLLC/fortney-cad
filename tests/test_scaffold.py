# SPDX-License-Identifier: GPL-3.0-only
"""Tests for the product repository scaffolder."""
from __future__ import annotations

import ast

import pytest

from fortney_cad.scaffold import main, scaffold_product

_PLACEHOLDERS = ("__PACKAGE__", "__NAME__", "__SLUG__", "__FORTNEY_CAD_REF__", "__YEAR__")


def test_scaffold_renders_product_template(tmp_path):
    target = scaffold_product(
        tmp_path / "my-widget",
        name="My Widget",
        fortney_cad_ref="v0.9.9",
        lock=False,
    )

    model = target / "src" / "my_widget" / "model.py"
    assert model.is_file()
    assert (target / "tests" / "test_model.py").is_file()
    assert (target / ".github" / "workflows" / "cad.yml").is_file()
    assert (target / "LICENSE").is_file()
    assert (target / "LICENSES" / "CERN-OHL-S-2.0.txt").is_file()

    pyproject = (target / "pyproject.toml").read_text(encoding="utf-8")
    assert 'name = "my-widget"' in pyproject
    assert "fortney-cad@v0.9.9" in pyproject

    readme = (target / "README.md").read_text(encoding="utf-8")
    assert readme.startswith("<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->")
    assert "# My Widget" in readme
    assert "python -m my_widget.export" in readme

    workflow = (target / ".github" / "workflows" / "cad.yml").read_text(encoding="utf-8")
    assert "FortneyManufacturingLLC/fortney-cad/.github/workflows/cad-ci.yml@v0.9.9" in workflow
    assert "build-command: uv run python -m my_widget.export" in workflow

    for path in target.rglob("*"):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        for token in _PLACEHOLDERS:
            assert token not in text, f"{token} left in {path}"
        if path.suffix == ".py":
            ast.parse(text)


def test_scaffold_refuses_non_empty_directory(tmp_path):
    target = tmp_path / "taken"
    target.mkdir()
    (target / "keep.txt").write_text("x", encoding="utf-8")
    with pytest.raises(FileExistsError):
        scaffold_product(target, lock=False)


def test_scaffold_rejects_invalid_slug(tmp_path):
    with pytest.raises(ValueError):
        scaffold_product(tmp_path / "Bad Slug!", lock=False)


def test_cli_writes_template(tmp_path):
    target = tmp_path / "cli-product"
    assert main([str(target), "--no-lock", "--fortney-cad-ref", "v0.1.0"]) == 0
    assert (target / "src" / "cli_product" / "params.py").is_file()
