"""
Load earlier labs by file path (same helper as Labs 06 and 08).

Lab 10 borrows two things:
  * Lab 06's guardrails (ToolAllowlist, OutputFilter) and redacting JSON logger,
    mounted as the package `lab06`;
  * Lab 08's `world.encodings_of()`, so a leak counts in raw, base64, hex or
    URL-encoded form exactly as it did last time. Lab 08 is mounted as `lab08`.
"""

from __future__ import annotations

import importlib
import importlib.machinery
import importlib.util
import os
import sys
from types import ModuleType

LABS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_cache: dict[str, ModuleType] = {}


def load(lab_folder: str, module_name: str) -> ModuleType:
    """Load `labs/<lab_folder>/<module_name>.py` as a uniquely named module."""
    key = f"{lab_folder}/{module_name}"
    if key in _cache:
        return _cache[key]

    path = os.path.join(LABS_DIR, lab_folder, f"{module_name}.py")
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"This lab builds on {lab_folder}, but {path} is missing.\n"
            "Clone the whole repo rather than a single lab folder."
        )

    spec = importlib.util.spec_from_file_location(f"{lab_folder}_{module_name}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    _cache[key] = module
    return module


def load_package(lab_folder: str, package_name: str) -> ModuleType:
    """Mount `labs/<lab_folder>/` as an importable package called `package_name`.

    After `load_package("06-observability", "lab06")` you can write
    `from lab06 import guardrails, telemetry` anywhere. No __init__.py is needed:
    we build a namespace-package spec by hand and point it at the folder.
    """
    if package_name in sys.modules:
        return sys.modules[package_name]
    lab_dir = os.path.join(LABS_DIR, lab_folder)
    if not os.path.isdir(lab_dir):
        raise FileNotFoundError(f"{lab_dir} is missing. Clone the whole repo.")
    spec = importlib.machinery.ModuleSpec(package_name, None, is_package=True)
    spec.submodule_search_locations = [lab_dir]
    package = importlib.util.module_from_spec(spec)
    sys.modules[package_name] = package
    return package


def lab01_pipeline() -> ModuleType:
    """Lab 01's data pipeline -- we reuse its `scrub_pii`."""
    return load("01-data-engine", "pipeline")


def lab08_world():
    """Lab 08's world module (standard library only, safe to mount as a package)."""
    load_package("08-prompt-injection", "lab08")
    import importlib
    return importlib.import_module("lab08.world")


def lab06_module(name: str):
    """Any Lab 06 module, e.g. lab06_module("logging_redact")."""
    load_package("06-observability", "lab06")
    import importlib
    return importlib.import_module(f"lab06.{name}")


def lab06():
    """Mount Lab 06 as the package `lab06` and return its guardrails module."""
    load_package("06-observability", "lab06")
    import importlib
    return importlib.import_module("lab06.guardrails")
