import sys

from PySide6.QtWidgets import QApplication, QTabWidget

from Generate_inputs import generate_closestpair_dataset, generate_karatsuba_dataset
from GUI.Closestpairpage import ClosestPairPage
from GUI.Common import STYLE
from GUI.karatsubapage import KaratsubaPage

if __name__ == "__main__":
    generate_karatsuba_dataset()
    generate_closestpair_dataset()

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)

    window = QTabWidget()
    window.setWindowTitle("DAA Project - Divide and Conquer")
    window.resize(1100, 720)
    window.setDocumentMode(True)
    window.addTab(KaratsubaPage(), "Karatsuba multiplication")
    window.addTab(ClosestPairPage(), "Closest pair of points")
    window.tabBar().setDrawBase(False)   # removes the white line beside the tabs
    window.show()

    sys.exit(app.exec())