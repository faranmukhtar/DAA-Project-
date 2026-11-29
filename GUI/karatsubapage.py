import time

from PySide6.QtWidgets import QHBoxLayout, QPlainTextEdit, QTreeWidget, QTreeWidgetItem

from algorithms.Karatsuba import Karatsuba
from GUI.Common import AlgoPage, short

TREE_DEPTH = 3


def split(x, y):
    """The same split as Karatsuba(): returns m and the 3 subproblems."""
    m = max(len(str(x)), len(str(y))) // 2
    high1, low1 = divmod(x, 10 ** m)
    high2, low2 = divmod(y, 10 ** m)
    return m, [("z2", high1, high2),
               ("z1", low1 + high1, low2 + high2),
               ("z0", low1, low2)]


def count_calls(x, y):
    if x < 10 or y < 10:
        return 1
    return 1 + sum(count_calls(a, b) for _, a, b in split(x, y)[1])


def add_node(parent, name, x, y, depth=0):
    """Add one subproblem to the tree, then its 3 children."""
    item = QTreeWidgetItem(parent, [f"{name}: {short(x)} x {short(y)} = {short(Karatsuba(x, y))}"])
    if depth < TREE_DEPTH and x >= 10 and y >= 10:
        for child_name, a, b in split(x, y)[1]:
            add_node(item, child_name, a, b, depth + 1)


class KaratsubaPage(AlgoPage):
    def __init__(self):
        super().__init__("karatsuba",
                         ["Digits in X", "Digits in Y", "Time", "Recursive calls", "Correct"])
        self.tree = QTreeWidget()
        self.tree.setHeaderLabel("Recursion tree (3 levels below the root)")
        self.tree.header().setStretchLastSection(False)
        self.text = QPlainTextEdit()
        self.text.setReadOnly(True)
        row = QHBoxLayout()
        row.addWidget(self.tree, 1)
        row.addWidget(self.text, 1)
        self.layout_.addLayout(row, 1)

    def load(self, items):                  # the file has 2 integers
        if len(items) != 2:
            raise ValueError("The file must contain exactly 2 integers.")
        x, y = int(items[0]), int(items[1])

        start = time.perf_counter()
        product = Karatsuba(x, y)
        ms = (time.perf_counter() - start) * 1000

        self.tree.clear()
        add_node(self.tree.invisibleRootItem(), "root", x, y)
        self.tree.expandToDepth(0)
        self.tree.resizeColumnToContents(0)     # allows sideways scrolling

        self.set_stats([len(str(x)), len(str(y)), f"{ms:.3f} ms", count_calls(x, y),
                        "Yes" if product == x * y else "No"])
        lines = ["Step-by-step (top level)", ""]

        if x < 10 or y < 10:
            lines.append("Base case: multiply directly.")
        else:
            m, parts = split(x, y)
            lines.append(f"1. Divide each number at m = {m} digits from the right")
            lines.append("2. Solve 3 smaller multiplications:")
            for name, a, b in parts:
                lines += ["", f"   {name} = {short(a)}",
                          f"        x {short(b)}",
                          f"        = {short(Karatsuba(a, b))}"]
            lines.append(f"\n3. Combine: z2*10^{2 * m} + (z1 - z2 - z0)*10^{m} + z0")

        lines += ["", f"Product: {product}"]
        self.text.setPlainText("\n".join(lines))