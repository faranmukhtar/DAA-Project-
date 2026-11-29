import os
import sys
import subprocess
import importlib.util

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
from Generate_inputs import generate_closestpair_dataset
from Generate_inputs import generate_karatsuba_dataset

try:
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QColor, QFont, QPalette
    from PySide6.QtWidgets import (
        QFileDialog, QFrame, QHBoxLayout, QLabel, QMessageBox, QPushButton,
        QSizePolicy, QVBoxLayout, QWidget,
    )
except ImportError:
    print("PySide6 not found. Installing it (one time only)...")
    cmd = [sys.executable, "-m", "pip", "install", "--user", "PySide6"]
    if subprocess.call(cmd) != 0:
        subprocess.check_call(cmd + ["--break-system-packages"])
    os.execv(sys.executable, [sys.executable] + sys.argv)

def load_module(file_name):
    for folder in ("algorithms", "algorithms "):
        path = os.path.join(BASE_DIR, folder, file_name)
        if os.path.isfile(path):
            spec = importlib.util.spec_from_file_location(file_name[:-3], path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    raise FileNotFoundError(f"Could not find algorithms/{file_name} next to Gui.py")


BG = "#0e0f0d"         
SURFACE = "#161814"    
RAISED = "#1f211c"    
BORDER = "#2b2e27"     
BORDER_HI = "#40443a"  
TEXT = "#dedbcc"       
MUTED = "#8c8f82"       
MOSS = "#8a9a5b"       
MOSS_HI = "#a1b072"  
MOSS_LO = "#3b4526"    
RUST = "#c8613f"       
SAND = "#e6dfc4"        

GREEN = MOSS_HI         
RED = RUST             
PAIR_A = RUST
PAIR_B = SAND

SANS = ["Inter", "Noto Sans", "Segoe UI", "Helvetica Neue", "DejaVu Sans", "Arial"]
SERIF = ["Source Serif 4", "Noto Serif", "Georgia", "DejaVu Serif", "Times New Roman"]
MONO_FAMILIES = ["JetBrains Mono", "Fira Code", "DejaVu Sans Mono", "Menlo", "Consolas", "Monospace"]


def make_font(families, px=None, bold=False):
    """A font that falls back through `families` until one is installed."""
    f = QFont(families[0])
    f.setFamilies(families)
    if px:
        f.setPixelSize(px)
    f.setBold(bold)
    return f


MONO = make_font(MONO_FAMILIES, 13)
MONO.setStyleHint(QFont.Monospace)

STYLE = f"""
QWidget {{ background: {BG}; color: {TEXT}; font-size: 14px; }}
QLabel {{ background: transparent; }}
QLabel#hero {{ font-size: 54px; }}
QLabel#title {{ font-size: 26px; }}
QLabel#kicker, QLabel#hint, QLabel#section {{ color: {MUTED}; font-size: 12px; }}
QLabel#muted {{ color: {MUTED}; }}
QLabel#path {{ color: {MUTED}; font-size: 13px; }}
QLabel#statlabel {{ color: {MUTED}; font-size: 11px; }}
QLabel#statvalue {{ font-size: 20px; }}
QLabel#rownum {{ color: {MOSS}; font-size: 14px; }}
QLabel#rowname {{ font-size: 24px; }}
QLabel#rowcx {{ color: {MUTED}; font-size: 13px; }}

QFrame#rule, QFrame#vrule {{ background: {BORDER}; }}
QFrame#statrow {{ border-top: 1px solid {BORDER}; border-bottom: 1px solid {BORDER}; }}

QPushButton {{ background: transparent; color: {TEXT}; border: 1px solid {BORDER_HI};
               border-radius: 2px; padding: 7px 16px; }}
QPushButton:hover {{ border-color: {MOSS}; color: {MOSS_HI}; }}
QPushButton:pressed {{ background: {RAISED}; }}
QPushButton#primary {{ background: {MOSS}; color: {BG}; border: 1px solid {MOSS}; font-weight: bold; }}
QPushButton#primary:hover {{ background: {MOSS_HI}; border-color: {MOSS_HI}; color: {BG}; }}
QPushButton#primary:pressed {{ background: #758449; border-color: #758449; }}
QPushButton#back {{ border: none; color: {MUTED}; padding: 6px 0px; }}
QPushButton#back:hover {{ color: {TEXT}; }}
QPushButton#row {{ border: none; border-radius: 0px; padding: 0px; text-align: left; }}
QPushButton#row:hover {{ background: {SURFACE}; }}
QPushButton#row:pressed {{ background: {RAISED}; }}

QAbstractItemView {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 0px;
                     selection-background-color: {MOSS_LO}; selection-color: {TEXT}; outline: 0; }}
QTreeView {{ font-size: 13px; }}
QTreeView::item, QListView::item {{ padding: 3px 2px; }}
QPlainTextEdit {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 0px;
                  padding: 8px; font-size: 12px;
                  selection-background-color: {MOSS_LO}; selection-color: {TEXT}; }}
QHeaderView::section {{ background: {BG}; color: {MUTED}; border: none;
                        border-bottom: 1px solid {BORDER}; padding: 6px 4px; font-size: 12px; }}
QLineEdit, QComboBox {{ background: {SURFACE}; border: 1px solid {BORDER_HI}; border-radius: 2px;
                        padding: 4px 6px; selection-background-color: {MOSS_LO}; }}
QToolTip {{ background: {RAISED}; color: {TEXT}; border: 1px solid {BORDER_HI}; padding: 4px 6px; }}
QSplitter::handle {{ background: {BORDER}; }}

QScrollBar:vertical {{ background: {SURFACE}; width: 10px; margin: 0px; border: none; }}
QScrollBar::handle:vertical {{ background: {BORDER_HI}; min-height: 28px; margin: 2px; }}
QScrollBar::handle:vertical:hover {{ background: {MUTED}; }}
QScrollBar:horizontal {{ background: {SURFACE}; height: 10px; margin: 0px; border: none; }}
QScrollBar::handle:horizontal {{ background: {BORDER_HI}; min-width: 28px; margin: 2px; }}
QScrollBar::handle:horizontal:hover {{ background: {MUTED}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0px; height: 0px; border: none; background: none; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}
"""


def apply_theme(app):
    app.setStyle("Fusion")
    pal = QPalette()
    for role, colour in (
        (QPalette.Window, BG), (QPalette.WindowText, TEXT),
        (QPalette.Base, SURFACE), (QPalette.AlternateBase, RAISED),
        (QPalette.Text, TEXT), (QPalette.Button, RAISED), (QPalette.ButtonText, TEXT),
        (QPalette.Highlight, MOSS_LO), (QPalette.HighlightedText, TEXT),
        (QPalette.ToolTipBase, RAISED), (QPalette.ToolTipText, TEXT),
        (QPalette.PlaceholderText, MUTED), (QPalette.BrightText, SAND),
    ):
        pal.setColor(role, QColor(colour))
    for role in (QPalette.Text, QPalette.ButtonText, QPalette.WindowText):
        pal.setColor(QPalette.Disabled, role, QColor(MUTED))
    app.setPalette(pal)
    app.setFont(make_font(SANS))
    app.setStyleSheet(STYLE)


def short(n, keep=10):
    s = str(n)
    if len(s) <= 2 * keep + 6:
        return s
    return f"{s[:keep]}…{s[-keep:]} ({len(s)}d)"


def rule():
    """A one-pixel horizontal line"""
    r = QFrame()
    r.setObjectName("rule")
    r.setFixedHeight(1)
    return r


class StatCard(QFrame):
    """One labelled value"""

    def __init__(self, title):
        super().__init__()
        self.setObjectName("stat")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        t = QLabel(title.upper())
        t.setObjectName("statlabel")
        f = t.font()
        f.setLetterSpacing(QFont.AbsoluteSpacing, 1)
        t.setFont(f)
        self.value = QLabel("–")
        self.value.setObjectName("statvalue")
        self.value.setFont(make_font(MONO_FAMILIES))
        lay.addWidget(t)
        lay.addWidget(self.value)

    def set(self, text, color=None):
        self.value.setText(text)
        self.value.setStyleSheet(f"color: {color or TEXT};")


class StatRow(QFrame):
    """strip of stat cards."""

    def __init__(self, cards):
        super().__init__()
        self.setObjectName("statrow")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 14, 0, 14)
        lay.setSpacing(0)
        for i, card in enumerate(cards):
            if i:
                divider = QFrame()
                divider.setObjectName("vrule")
                divider.setFixedWidth(1)
                lay.addWidget(divider)
            card.layout().setContentsMargins(20 if i else 0, 0, 12, 0)
            lay.addWidget(card, 1)


class AlgoPage(QWidget):
    """Common header"""

    def __init__(self, title, go_home, dataset_folder):
        super().__init__()
        self.dataset_folder = dataset_folder
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(32, 22, 32, 22)
        self.root.setSpacing(16)

        head = QHBoxLayout()
        back = QPushButton("←  Back")
        back.setObjectName("back")
        back.setCursor(Qt.PointingHandCursor)
        back.clicked.connect(go_home)
        label = QLabel(title)
        label.setObjectName("title")
        label.setFont(make_font(SERIF))
        head.addWidget(back)
        head.addSpacing(24)
        head.addWidget(label)
        head.addStretch()
        self.root.addLayout(head)
        self.root.addWidget(rule())

        bar = QHBoxLayout()
        bar.setSpacing(16)
        pick = QPushButton("Choose input file…")
        pick.setObjectName("primary")
        pick.setCursor(Qt.PointingHandCursor)
        pick.clicked.connect(self.choose_file)
        self.path_label = QLabel("")
        self.path_label.setObjectName("path")
        self.path_label.setFont(make_font(MONO_FAMILIES))
        self.path_label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        bar.addWidget(pick)
        bar.addWidget(self.path_label, stretch=1)
        self.root.addLayout(bar)

    def choose_file(self):
        start = os.path.join(BASE_DIR, "datasets", self.dataset_folder)
        if not os.path.isdir(start):
            start = BASE_DIR
        print("DIALOG START:", start, os.path.isdir(start),
      os.listdir(start) if os.path.isdir(start) else None)
        path, _ = QFileDialog.getOpenFileName(
            self, "Select input file", start, "Text files (*.txt);;All files (*)",
            options=QFileDialog.Option.DontUseNativeDialog)
        if not path:
            return
        try:
            with open(path, "r") as f:
                lines = f.readlines()
        except Exception as e:
            QMessageBox.critical(self, "File Error", f"Could not read file: {e}")
            return
        self.path_label.setText(os.path.join(os.path.basename(os.path.dirname(path)),
                                             os.path.basename(path)))
        self.path_label.setToolTip(path)
        self.load(lines)

    def load(self, lines):
        raise NotImplementedError

    def error(self, msg):
        QMessageBox.critical(self, "Invalid Format", msg)