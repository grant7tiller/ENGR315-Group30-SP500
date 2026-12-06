"""ENGR 315 Group 30 - Top-level script: runs the analysis for Q2, Q3, and Q4.

Run from any folder with:  python run_all.py
Each question script prints its statistics and saves its figures to figures/.
"""

import os
import runpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
QUESTION_FILES = [
    "Q2 Dividends.py",
    "Q3 52 Week High.py",
    "Q4 EPS and Price.py",
]

for file_name in QUESTION_FILES:
    print("=" * 70)
    print(f"Running {file_name}")
    print("=" * 70)
    runpy.run_path(os.path.join(SCRIPT_DIR, file_name), run_name="__main__")
    print()

print("All three questions finished. Figures are in the figures/ folder.")
