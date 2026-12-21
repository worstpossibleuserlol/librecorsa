"""Regression checks for the integrated LC-GT3 engine-bay asset and its generated PBR maps.

Run with:
    python scripts/verify/verify-lc-gt3-photoreal.py

This does not replace the Blender GLB build or rendered visual review. It checks the actual builder hooks and executes
the deterministic texture generator twice, validating the generated maps' dimensions, content and reproducibility.
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BODY = ROOT / "scripts/cars/build_lc_gt3_body.py"
V2 = ROOT / "scripts/cars/build_lc_gt3_v2.py"
ENGINE = ROOT / "scripts/cars/lc_gt3_v2/lc_gt3_engine_bay.py"
MATERIALS = ROOT / "scripts/cars/lc_gt3_v2/lc_gt3_materials.py"
GENERATOR = ROOT / "scripts/cars/lc_gt3_v2/textures/make_lc_gt3_textures.py"
WHEELS = ROOT / "scripts/cars/lc_gt3_v2/lc_gt3_wheels.py"

def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"FAIL: {message}")
    print(f"PASS: {message}")

body = BODY.read_text(encoding="utf-8")
v2 = V2.read_text(encoding="utf-8")
engine = ENGINE.read_text(encoding="utf-8")
materials = MATERIALS.read_text(encoding="utf-8")
wheels = WHEELS.read_text(encoding="utf-8")

# The v2 builder relies on dynamic hooks installed on the imported base module. Registering the
# module before exec_module is essential because build_car resolves its module through sys.modules.
require("import importlib.util" in v2, "v2 builder imports the importlib.util loader API")
register = v2.find("sys.modules[spec.name] = v1")
execute = v2.find("spec.loader.exec_module(v1)")
require(register >= 0 and execute > register, "v2 base builder is registered before module execution")
require("cabin = cockpit(shell, pal)" in body, "base car build respects the v2 cockpit/panel hook")
require("steer, col = steering_wheel(pal)" in body, "base car build respects the v2 steering-wheel hook")
require("engine_bay = LC_GT3_ENGINE_BAY.build(v1, pal)" in body, "engine bay is attached to the actual BODY build")
require('"engine_radiator_core"' in engine and '"engine_crankcase"' in engine, "engine and cooling assembly includes named mechanical components")
require("RAD_SHIFT = 0.28" in engine and "radiator_behind_fascia" in engine, "radiator and cooling pack sit behind the front fascia")
require('"engine_cast_aluminium"' in materials and '"engine_cast"' in materials, "cast-aluminium material and PBR texture set are registered")
require('"engine_cast_normal.jpg"' in materials or 'engine_cast_normal.jpg' in materials, "normal map is linked into the material pipeline")
require('"tyre_rubber_normal.jpg"' in materials, "tyre normal map is registered in the material pipeline")
require("TYRE_SEGS = 128" in wheels, "GT3 tyre circumference uses 128 radial segments")

# Build into two separate temporary output directories; the texture set must be stable across runs.
def generate(out: Path) -> dict[str, str]:
    subprocess.run(
        [sys.executable, str(GENERATOR), "--only", "engine_cast", "--out", str(out)],
        check=True,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    result: dict[str, str] = {}
    for name in ("engine_cast_color.jpg", "engine_cast_normal.jpg", "engine_cast_orm.jpg"):
        path = out / name
        require(path.is_file() and path.stat().st_size > 1024, f"{name} was generated")
        with Image.open(path) as image:
            require(image.size == (512, 512) and image.mode == "RGB", f"{name} is 512x512 RGB")
            pixels = np.asarray(image, dtype=np.float32) / 255.0
            require(float(pixels.std()) > 0.004, f"{name} contains non-flat surface detail")
        result[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result

with tempfile.TemporaryDirectory(prefix="lc-gt3-engine-a-") as first, tempfile.TemporaryDirectory(prefix="lc-gt3-engine-b-") as second:
    hashes_a = generate(Path(first))
    hashes_b = generate(Path(second))
    require(hashes_a == hashes_b, "engine-cast texture generation is deterministic")


# The GT3 tyre's rubber grain, circumferential scuff and micro-porosity use full 1024px PBR maps.
# Run twice into fresh folders to catch accidental non-determinism before Blender consumes the maps.
def generate_tyre(out: Path) -> dict[str, str]:
    subprocess.run(
        [sys.executable, str(GENERATOR), "--only", "tyre", "--out", str(out)],
        check=True,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    result: dict[str, str] = {}
    for name in ("tyre_rubber_color.jpg", "tyre_rubber_normal.jpg", "tyre_rubber_orm.jpg"):
        path = out / name
        require(path.is_file() and path.stat().st_size > 4096, f"{name} was generated at high resolution")
        with Image.open(path) as image:
            require(image.size == (1024, 1024) and image.mode == "RGB", f"{name} is 1024x1024 RGB")
            pixels = np.asarray(image, dtype=np.float32) / 255.0
            require(float(pixels.std()) > 0.004, f"{name} contains non-flat tyre surface detail")
        result[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result

with tempfile.TemporaryDirectory(prefix="lc-gt3-tyre-a-") as first, tempfile.TemporaryDirectory(prefix="lc-gt3-tyre-b-") as second:
    hashes_a = generate_tyre(Path(first))
    hashes_b = generate_tyre(Path(second))
    require(hashes_a == hashes_b, "1024px tyre PBR texture generation is deterministic")

print("All LC-GT3 photoreal asset checks passed.")
