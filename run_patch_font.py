#!/usr/bin/env python3
"""
Patch the fonts: all four styles, or those named, each in a process of its own.

    .venv/bin/python run_patch_font.py                          # all four
    .venv/bin/python run_patch_font.py italic semibold_italic   # only these
    .venv/bin/python run_patch_font.py --check                  # only check the data files

The data files are checked first (patch_data_check.py); nothing is built if an entry is wrong. The log of each
style is printed when it is done. If a style fails, the others are still saved, the mark zone figures are not
written, and the exit status is 1.
"""

import argparse
import contextlib
import io
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed

from libertinus_analysis.font_patching import DELETE_BAD_ANCHORS, patch_font
from libertinus_analysis.font_source import STYLES, prepare_source
from libertinus_analysis.mark_zones import write_mark_zone_figures
from libertinus_analysis.patch_data_check import check_patch_data


def run(style):
    """Patch one style; (log, traceback or None)."""
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        try:
            patch_font(style)
        except Exception:
            return log.getvalue(), traceback.format_exc()
    return log.getvalue(), None


def main():
    parser = argparse.ArgumentParser(description="Patch the fonts.")
    parser.add_argument("styles", nargs="*", metavar="style", help=f"{', '.join(STYLES)} (default: all)")
    parser.add_argument("--check", action="store_true", help="only check the data files")
    args = parser.parse_args()
    if unknown := set(args.styles) - set(STYLES):
        parser.error(f"unknown style: {', '.join(sorted(unknown))}")
    styles = [s for s in STYLES if s in args.styles] or list(STYLES)
    start, failed = time.time(), []

    with ProcessPoolExecutor(max_workers=len(STYLES)) as pool:
        problems = [line for lines in pool.map(check_patch_data, styles, [DELETE_BAD_ANCHORS] * len(styles)) for line in lines]
        if problems:
            sys.exit("Nothing was built. Wrong entries in the data files:\n" + "\n".join(problems))
        print(f"data files checked: {', '.join(styles)}")
        if args.check:
            return
        # Styles read outlines from one another, so all four sources are built (once: font_source.py keeps them).
        list(pool.map(prepare_source, STYLES))
        jobs = {pool.submit(run, style): style for style in styles}
        for job in as_completed(jobs):
            log, error = job.result()
            print(log, end="")
            if error:
                failed.append(jobs[job])
                print(f"[{jobs[job]}] FAILED\n{error}", file=sys.stderr)
    if failed:
        sys.exit(f"failed: {', '.join(failed)}; the mark zone figures were not written")

    # The mark zone figures read the patched fonts, always of all four styles.
    write_mark_zone_figures()
    print(f"patched {', '.join(styles)} in {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
