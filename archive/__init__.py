"""KiCad Plugin: Place By Schematic Recursive"""

import os
import traceback
from pathlib import Path

BASE_DIR = Path(__file__).parent
LOG_FILE = os.path.join(BASE_DIR, "Error.log")

try:
    from .format_painter import FormatPainter
    FormatPainter().register()

    os.remove(LOG_FILE)  # Clear log on successful load

except Exception:
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(traceback.format_exc())
        f.write("\n\n")