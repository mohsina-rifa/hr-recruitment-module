"""BR6.3: every module loads on its own, the seed command included, with no circular import.

Each module is imported first thing in a fresh interpreter, because inside the
test process earlier imports would hide a cycle.
"""

import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from django.conf import settings

AREAS = ("config", "core", "accounts", "audit", "jobs", "applications", "interviews", "offers")
SKIPPED_PARTS = {"tests", "migrations"}


def _modules():
    base = Path(settings.BASE_DIR)
    for area in AREAS:
        for path in sorted((base / area).rglob("*.py")):
            relative = path.relative_to(base).with_suffix("")
            if SKIPPED_PARTS.intersection(relative.parts):
                continue
            parts = relative.parts[:-1] if relative.name == "__init__" else relative.parts
            yield ".".join(parts)


IMPORT_ALONE = "import django, importlib, sys; django.setup(); importlib.import_module(sys.argv[1])"


def _import_alone(module):
    result = subprocess.run(
        [sys.executable, "-c", IMPORT_ALONE, module],
        cwd=settings.BASE_DIR,
        env={**os.environ, "DJANGO_SETTINGS_MODULE": "config.settings"},
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    return module, result.returncode, result.stderr


def test_every_module_including_the_seed_command_imports_on_its_own():
    modules = list(_modules())
    assert "accounts.management.commands.seed" in modules

    with ThreadPoolExecutor(max_workers=8) as pool:
        failures = [
            f"{module}:\n{stderr}"
            for module, code, stderr in pool.map(_import_alone, modules)
            if code != 0
        ]

    assert failures == []
