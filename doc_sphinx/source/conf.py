# Configuration file for Sphinx documentation.

import sys
from pathlib import Path

# Paths to the project and MicroPython libraries
PROJECT_ROOT = Path(__file__).resolve().parents[2]
LIBRARY_DIR = PROJECT_ROOT / "Integrace" / "Libraries"

sys.path.insert(0, str(LIBRARY_DIR))

# Project information
project = "FM Radio Receiver With Digital Tuning"
copyright = "2026, FM Radio Receiver project team"
author = "FM Radio Receiver project team"
release = "1.0"

# General configuration
language = "en"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "myst_parser",
    "sphinx_copybutton",
]

# Mock MicroPython-specific modules so documentation can be built on a PC
autodoc_mock_imports = [
    "machine",
    "framebuf",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "build"]

# HTML output
html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]

# Autodoc options
autoclass_content = "both"
autodoc_member_order = "bysource"