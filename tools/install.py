#!/usr/bin/env python3
"""Compatibility entrypoint for checkout-based BrainWhisk installs."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "skills" / "brainwhisk" / "tools" / "install.py"), run_name="__main__")
