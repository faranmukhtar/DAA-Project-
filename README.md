# DAA Project: Divide and Conquer

Karatsuba Multiplication and Closest Pair of Points with a desktop GUI.

## Run
From the project folder:
```bash
pip install PySide6
python3 Gui.py
```
Each launch regenerates 10 input files per algorithm in `datasets/`.

## Use
Select a tab, then click **Choose input file**. Results and first-level steps are shown.  
Closest pair plot: hover for coordinates, scroll or pinch to zoom, drag to move, double-click to reset.

## Algorithms
- **Karatsuba, O(n^1.585):** splits both numbers and uses 3 recursive multiplications instead of 4.
- **Closest Pair, O(n log² n):** splits points by `x`, solves both halves, then checks the strip near the dividing line.

## Input Format
- **Karatsuba:** two positive integers, one per line.
- **Closest Pair:** one `x,y` point per line.

## Team Members
- Faran Mukhtar – 24k-0646
- Alyan Ahmed – 24k-0743