"""KiCad Plugin: Place By Schematic Recursive"""

import os
import traceback
from pathlib import Path

BASE_DIR = Path(__file__).parent
LOG_FILE = os.path.join(BASE_DIR, "log.log")

try:
    from .frormat_painter import FormatPainter
    FormatPainter().register()

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("Plugin loaded successfully.")

except Exception:
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(traceback.format_exc())
        f.write("\n\n")