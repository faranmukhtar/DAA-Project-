import sys

from GUI.Common import (MONO_FAMILIES, MOSS_HI, SERIF, apply_theme, make_font, rule)
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget,
    QVBoxLayout, QWidget,
)
from GUI.karatsubapage import KaratsubaPage
from GUI.Closestpairpage import ClosestPairPage


class IndexRow(QPushButton):
    """one full-width entry in the algorithm list"""

    def __init__(self, number, name, description, complexity):
        super().__init__()
        self.setObjectName("row")
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(92)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(8, 14, 8, 14)
        lay.setSpacing(22)

        num = QLabel(number)
        num.setObjectName("rownum")
        num.setFont(make_font(MONO_FAMILIES))

        text = QVBoxLayout()
        text.setSpacing(4)
        self.name = QLabel(name)
        self.name.setObjectName("rowname")
        self.name.setFont(make_font(SERIF))
        desc = QLabel(description)
        desc.setObjectName("muted")
        text.addWidget(self.name)
        text.addWidget(desc)

        cx = QLabel(complexity)
        cx.setObjectName("rowcx")
        cx.setFont(make_font(MONO_FAMILIES))

        lay.addWidget(num)
        lay.addLayout(text, 1)
        lay.addWidget(cx)

        # let clicks and hovers reach the button underneath the labels
        for w in (num, self.name, desc, cx):
            w.setAttribute(Qt.WA_TransparentForMouseEvents)

    def enterEvent(self, e):
        self.name.setStyleSheet(f"color: {MOSS_HI};")
        super().enterEvent(e)

    def leaveEvent(self, e):
        self.name.setStyleSheet("")
        super().leaveEvent(e)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DAA Project - Divide and Conquer")
        self.resize(1100, 760)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.stack.addWidget(self.build_home())
        self.kara = KaratsubaPage(self.go_home)
        self.closest = ClosestPairPage(self.go_home)
        self.stack.addWidget(self.kara)
        self.stack.addWidget(self.closest)

    def build_home(self):
        page = QWidget()
        outer = QHBoxLayout(page)
        outer.setContentsMargins(48, 32, 48, 32)

        column = QWidget()
        column.setMinimumWidth(560)
        column.setMaximumWidth(780)
        lay = QVBoxLayout(column)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        kicker = QLabel("Design and Analysis of Algorithms")
        kicker.setObjectName("kicker")
        hero = QLabel("Divide and Conquer")
        hero.setObjectName("hero")
        hero.setFont(make_font(SERIF))
        prompt = QLabel("Select an algorithm")
        prompt.setObjectName("muted")

        b1 = IndexRow("01", "Karatsuba multiplication",
                      "Multiplies two large integers with three recursive products", "O(n^1.585)")
        b2 = IndexRow("02", "Closest pair of points",
                      "Finds the two nearest points in the plane", "O(n log² n)")
        b1.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        b2.clicked.connect(lambda: self.stack.setCurrentIndex(2))

        lay.addStretch(1)
        lay.addWidget(kicker)
        lay.addSpacing(8)
        lay.addWidget(hero)
        lay.addSpacing(48)
        lay.addWidget(prompt)
        lay.addSpacing(12)
        lay.addWidget(rule())
        lay.addWidget(b1)
        lay.addWidget(rule())
        lay.addWidget(b2)
        lay.addWidget(rule())
        lay.addStretch(2)

        outer.addStretch(1)
        outer.addWidget(column, 100)
        outer.addStretch(1)
        return page

    def go_home(self):

        self.stack.setCurrentIndex(0)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    apply_theme(app)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())