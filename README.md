# DAA Project: Divide and Conquer Algorithms

A Design and Analysis of Algorithms project implementing **Karatsuba Multiplication** and **Closest Pair of Points** with random dataset generation and a desktop GUI.

| Problem | Algorithm | Time Complexity |
|---|---|---|
| Integer Multiplication | Karatsuba | O(n^log₂3) ≈ O(n^1.585) |
| Closest Pair of Points | Divide by x-coordinate + strip check | O(n log² n) |

## Setup & Running

**Requirements:** Python 3.8+ and [PySide6](https://pypi.org/project/PySide6/) (auto-installed on first run, or run `pip install PySide6`).

```bash
python3 Gui.py
```

Each launch generates 20 new random files in `datasets/` (10 per algorithm), overwriting previous ones. Copy the `datasets/` folder elsewhere if you want to save a specific run.

## Using the GUI

1. Select **Karatsuba** or **Closest Pair** on the main screen.
2. Click **Choose input file…** and pick a file from `datasets/<algorithm>/` to run it immediately.
3. Click **Back** to switch algorithms.

- **Karatsuba view:** Displays digit counts, runtime, recursive call count, verification against Python's `x * y`, a partial recursion tree (`z2`, `z1`, `z0`), top-level steps, and the final product.
- **Closest Pair view:** Displays point count, runtime, closest distance, coordinates, and a plot highlighting the closest pair in red and blue. (Set `SHOW_ALL_POINTS = False` in `Closestpairpage.py` to hide other points.)

## Input Formats

All generated inputs have size > 100.

- **Karatsuba** (`datasets/karatsuba/input_N.txt`): Two positive integers (150–300 digits each), one per line.
- **Closest Pair** (`datasets/closest_pair/input_N.txt`): 150–500 points formatted as `x,y` per line, with integer coordinates in `[-10000, 10000]`.

## Algorithms

### Karatsuba Multiplication
Splits two numbers around `m = ⌊n/2⌋` digits (`x = a·10^m + b`, `y = c·10^m + d`) and computes the product using three recursive multiplications instead of four:

- `z2 = a·c`
- `z0 = b·d`
- `z1 = (a + b)(c + d)`
- `x·y = z2·10^(2m) + (z1 − z2 − z0)·10^m + z0`

Base case: either number has a single digit.

### Closest Pair of Points
1. For ≤ 3 points, check all pairs directly.
2. Sort points by `x` using the custom `mergesort()` and split at the midpoint.
3. Recursively solve both halves to find `d = min(dl, dr)`.
4. Collect points within distance `d` of the dividing line, sort them by `y`, and check each point only against points above it with a `y`-gap less than `d`.
5. Return `(distance, (p1, p2))` using Euclidean distance.

## Team Members
- Faran Mukhtar – 24k-0646
- Alyan Ahmed – 24k-0743