# record_script.py
"""
The guard of the sheet scripts that are kept as a record: what they proposed is in the patch, so a new run would compare
the patch with itself and write over the sheet, and in most cases its test fonts. Without --again they stop at once.
"""

import sys

AGAIN = "--again"


def stop_unless_again():
    """Call it before the script does anything. --again is taken out of sys.argv, so that the script's own options work."""
    if AGAIN in sys.argv:
        sys.argv.remove(AGAIN)
        return
    sys.exit(f"{sys.argv[0]} is kept as a record and was not run: its proposal is decided, and a new run would write over "
             f"its test sheet and test fonts. To run it all the same, add {AGAIN}.")
