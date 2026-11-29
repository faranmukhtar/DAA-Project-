import time

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from algorithms.closest_pair import closest_pair
from GUI.Common import PANEL, TEXT, AlgoPage

SHOW_ALL_POINTS = True   # False = draw only the closest pair
PAD = 24                 # margin around the plot


class Plot(QWidget):
    def __init__(self):
        super().__init__()
        self.points = []
        self.pair = None
        self.setMinimumHeight(300)
        self.setMouseTracking(True)         # get mouse moves without clicking
        self.reset_view()

    def reset_view(self):
        self.zoom = 1.0
        self.offset = QPointF(0, 0)
        self.hover = None                   # point under the mouse
        self.update()

    def zoom_at(self, pos, factor):
        """Zoom while keeping the spot under the mouse in place."""
        new_zoom = min(max(self.zoom * factor, 1), 1000)
        self.offset = pos - (pos - self.offset) * (new_zoom / self.zoom)
        self.zoom = new_zoom
        self.hover = None
        if self.zoom == 1:
            self.offset = QPointF(0, 0)
        self.update()

    def wheelEvent(self, event):
        self.zoom_at(event.position(), 1.25 ** (event.angleDelta().y() / 120))

    def event(self, e):                     # touchpad pinch
        if e.type() == QEvent.NativeGesture and e.gestureType() == Qt.ZoomNativeGesture:
            self.zoom_at(e.position(), max(1 + e.value(), 0.1))
            return True
        return super().event(e)

    def mousePressEvent(self, event):
        self.last_pos = event.position()

    def mouseMoveEvent(self, event):
        pos = event.position()
        if event.buttons() & Qt.LeftButton:     # drag to move
            self.offset += pos - self.last_pos
            self.hover = None
        elif self.points:                       # hover: nearest point within 10 pixels
            def gap(p):
                return (self.to_screen(p) - pos).manhattanLength()
            shown = self.points if SHOW_ALL_POINTS else self.pair
            nearest = min(shown, key=gap)
            self.hover = nearest if gap(nearest) <= 10 else None
        self.last_pos = pos
        self.update()

    def leaveEvent(self, event):
        self.hover = None
        self.update()

    def mouseDoubleClickEvent(self, event):
        self.reset_view()

    def show_points(self, points, pair):
        self.points, self.pair = points, pair
        self.reset_view()                   # also redraws

    def to_screen(self, point):
        """Convert a data point to a position on the widget."""
        xs, ys = zip(*self.points)
        width = max(xs) - min(xs) or 1      # "or 1" avoids dividing by zero
        height = max(ys) - min(ys) or 1
        x = PAD + (point[0] - min(xs)) / width * (self.width() - 2 * PAD)
        y = PAD + (max(ys) - point[1]) / height * (self.height() - 2 * PAD)
        return QPointF(x, y) * self.zoom + self.offset

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(PANEL))
        if not self.points:
            return
        painter.setRenderHint(QPainter.Antialiasing)

        if SHOW_ALL_POINTS:
            painter.setBrush(QColor("#6b705f"))
            painter.setPen(Qt.NoPen)
            for p in self.points:
                painter.drawEllipse(self.to_screen(p), 3, 3)

        a, b = (self.to_screen(p) for p in self.pair)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#c8613f"))
        painter.drawEllipse(a, 7, 7)
        painter.setBrush(QColor("#6f9bd1"))
        painter.drawEllipse(b, 4, 4)        # smaller, so A stays visible if they overlap

        painter.setBrush(Qt.NoBrush)
        painter.setPen(QColor("#c8613f"))
        painter.drawEllipse(a, 15, 15)      # ring to help find the pair

        if self.hover:
            self.draw_hover(painter)

    def draw_hover(self, painter):
        text = f"({self.hover[0]:g}, {self.hover[1]:g})"
        if self.hover == self.pair[0]:
            text += "  A"
        elif self.hover == self.pair[1]:
            text += "  B"
        width = painter.fontMetrics().horizontalAdvance(text) + 16
        pos = self.to_screen(self.hover)
        x = max(min(pos.x() + 12, self.width() - width), 0)    # keep the box inside
        y = max(pos.y() - 34, 0)
        box = QRectF(x, y, width, 26)
        painter.setPen(QColor(TEXT))
        painter.setBrush(QColor("#1f211c"))
        painter.drawRect(box)
        painter.drawText(box, Qt.AlignCenter, text)


class ClosestPairPage(AlgoPage):
    def __init__(self):
        super().__init__("closest_pair", ["Points", "Time", "Closest distance"])
        self.plot = Plot()
        self.text = QLabel("Choose a file to begin.")
        self.text.setObjectName("card")
        self.text.setWordWrap(True)
        self.text.setAlignment(Qt.AlignTop)
        self.text.setFixedWidth(330)
        self.text.setTextInteractionFlags(Qt.TextSelectableByMouse)
        row = QHBoxLayout()
        row.addWidget(self.plot, 1)
        row.addWidget(self.text)
        self.layout_.addLayout(row, 1)

    def load(self, items):                  # each item is "x,y"
        points = []
        for item in items:
            x, y = item.split(",")
            points.append((float(x), float(y)))
        if len(points) < 2:
            raise ValueError("At least 2 points are needed.")

        start = time.perf_counter()
        distance, (a, b) = closest_pair(points)
        ms = (time.perf_counter() - start) * 1000

        self.plot.show_points(points, (a, b))
        self.set_stats([len(points), f"{ms:.3f} ms", f"{distance:.4f}"])
        self.text.setText(
            f"{self.working(points)}\n"
            f"A (red) = ({a[0]:g}, {a[1]:g})\n"
            f"B (blue) = ({b[0]:g}, {b[1]:g})\n\n"
            "Hover: coordinates\nScroll or pinch: zoom\nDrag: move\nDouble-click: reset")

    def working(self, points):
        """Steps of the first (top-level) split."""
        if len(points) <= 3:
            return "3 points or fewer:\nevery pair is checked directly.\n"
        pts = sorted(points, key=lambda p: p[0])
        mid = len(pts) // 2
        mid_x = pts[mid][0]
        left = closest_pair(pts[:mid])[0]
        right = closest_pair(pts[mid:])[0]
        delta = min(left, right)
        strip = [p for p in pts if abs(p[0] - mid_x) < delta]
        return (f"Step-by-step (top level)\n\n"
                f"1. Sort by x, divide at x = {mid_x:g}\n\n"
                f"2. Left half distance = {left:.4f}\n\n"
                f"3. Right half distance = {right:.4f}\n\n"
                f"4. delta = smaller one = {delta:.4f}\n\n"
                f"5. Check the strip (points inside: {len(strip)})\n")