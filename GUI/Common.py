from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QFileDialog, QHBoxLayout, QLabel, QMessageBox,
                               QPushButton, QVBoxLayout, QWidget)

BG, PANEL, BORDER = "#0e0f0d", "#161814", "#2b2e27"
TEXT, MUTED, MOSS = "#dedbcc", "#8c8f82", "#8a9a5b"

STYLE = f"""
QWidget {{ background: {BG}; color: {TEXT}; font-size: 14px; }}
QLabel {{ background: transparent; }}

QTabWidget::pane {{ border: none; border-top: 1px solid {BORDER}; }}
QTabBar::tab {{ color: {MUTED}; padding: 12px 24px; border-bottom: 2px solid transparent; }}
QTabBar::tab:selected {{ color: {TEXT}; border-bottom: 2px solid {MOSS}; }}

QPushButton {{ background: {MOSS}; color: {BG}; border: none; border-radius: 4px;
               padding: 8px 18px; font-weight: bold; }}
QPushButton:hover {{ background: #a1b072; }}

QLabel#card {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 4px; padding: 10px 14px; }}
QLabel#muted {{ color: {MUTED}; }}

QTreeWidget, QPlainTextEdit, QListView, QTreeView {{
    background: {PANEL}; border: 1px solid {BORDER}; border-radius: 4px; padding: 6px; }}
QHeaderView {{ background: {PANEL}; border: none; }}
QHeaderView::section {{ background: {PANEL}; color: {MUTED}; border: none; padding: 4px; }}
QTreeView::item {{ padding: 3px; }}
QTreeView::item:selected {{ background: #3b4526; }}

QScrollBar {{ background: {PANEL}; border: none; width: 8px; height: 8px; }}
QScrollBar::handle {{ background: #40443a; border-radius: 4px; min-width: 28px; min-height: 28px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0px; height: 0px; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}
"""


class AlgoPage(QWidget):
    """File button, a row of stat cards, then the page's own content."""

    def __init__(self, dataset_folder, stat_names):
        super().__init__()
        self.folder = f"datasets/{dataset_folder}"
        self.layout_ = QVBoxLayout(self)
        self.layout_.setContentsMargins(24, 18, 24, 24)
        self.layout_.setSpacing(14)

        top = QHBoxLayout()
        button = QPushButton("Choose input file")
        button.setCursor(Qt.PointingHandCursor)
        button.clicked.connect(self.choose_file)
        self.file_label = QLabel("No file selected")
        self.file_label.setObjectName("muted")
        top.addWidget(button)
        top.addWidget(self.file_label, 1)
        self.layout_.addLayout(top)

        row = QHBoxLayout()
        self.stat_names = stat_names
        self.cards = [QLabel() for _ in stat_names]
        for card in self.cards:
            card.setObjectName("card")
            row.addWidget(card, 1)
        self.layout_.addLayout(row)
        self.set_stats(["-"] * len(stat_names))

    def set_stats(self, values):
        for card, name, value in zip(self.cards, self.stat_names, values):
            card.setText(f"<span style='color:{MUTED}; font-size:11px'>{name.upper()}</span>"
                         f"<br><span style='font-size:20px'>{value}</span>")

    def choose_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select input file", self.folder, "Text files (*.txt)",
            options=QFileDialog.Option.DontUseNativeDialog)
        if not path:
            return
        try:
            with open(path) as f:
                self.load(f.read().split())
            self.file_label.setText(path.split("/")[-1])
        except (OSError, ValueError) as e:
            QMessageBox.critical(self, "Invalid file", str(e))


def short(n):
    """Shorten a long number for display."""
    s = str(n)
    if len(s) <= 24:
        return s
    return f"{s[:4]}...{s[-4:]} ({len(s)}d)"