"""closest pair page, shows the closest pair of points (point A and point B)

mouse: hover a point = see its coordinates, drag = pan, double-click = reset view.
zoom: mouse wheel, or pinch in / pinch out (touchpad or touchscreen)
"""
import math
import time

from GUI.Common import (BORDER, BORDER_HI, MONO_FAMILIES, MOSS, MUTED, PAIR_A, PAIR_B,
                        RAISED, TEXT, AlgoPage, StatCard, StatRow, load_module, make_font,
                        generate_closestpair_dataset)
from PySide6.QtCore import QEvent, Qt, QPointF, QRectF
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPinchGesture, QPushButton, QWidget

closest_pair = load_module("closest_pair.py").closest_pair

SHOW_ALL_POINTS = True   # when this is false, draw only the two closest points
PAD = 44                 #empty margin around the plot, holds the axis labels
HOVER_RADIUS = 10        # how close the mouse must be to a point

PLOT_BG = "#0a0b09"     
GRID = "#1b1d18"      
DOT = "#5d6153"        

class PairCanvas(QWidget):
    def __init__(self):
        super().__init__()
        self.points = []
        self.pair = None
        self.view = None          # visible data range: [x0, x1, y0, y1]
        self.hover = None         # point under the mouse
        self.last_mouse = None    # for dragging
        self.axis_font = make_font(MONO_FAMILIES, 11)
        self.setMinimumSize(420, 320)
        self.setMouseTracking(True)
        self.grabGesture(Qt.PinchGesture)   # touchscreen pinch

    # ---------- data / view ----------
    def set_data(self, points, pair):
        self.points = points
        self.pair = pair
        self.hover = None
        self.reset_view()

    def reset_view(self):
        if not self.points:
            return
        xs, ys = [p[0] for p in self.points], [p[1] for p in self.points]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        self.view = [x0, x0 + max(x1 - x0, 1), y0, y0 + max(y1 - y0, 1)]
        self.update()

    def zoom_to_pair(self):
        """Zoom in around the two closest points """
        if not self.pair:
            return
        (ax, ay), (bx, by) = self.pair
        span = max(abs(ax - bx), abs(ay - by), 1) * 4
        pw, ph = max(self.width() - 2 * PAD, 1), max(self.height() - 2 * PAD, 1)
        per_px = span / min(pw, ph)                    # data units per pixel
        cx, cy = (ax + bx) / 2, (ay + by) / 2
        self.view = [cx - per_px * pw / 2, cx + per_px * pw / 2,
                     cy - per_px * ph / 2, cy + per_px * ph / 2]
        self.update()

    def to_px(self, q):
        x0, x1, y0, y1 = self.view
        pw, ph = self.width() - 2 * PAD, self.height() - 2 * PAD
        return QPointF(PAD + (q[0] - x0) / (x1 - x0) * pw,
                       self.height() - (PAD + (q[1] - y0) / (y1 - y0) * ph))

    def to_data(self, px, py):
        x0, x1, y0, y1 = self.view
        pw, ph = self.width() - 2 * PAD, self.height() - 2 * PAD
        return (x0 + (px - PAD) / pw * (x1 - x0),
                y0 + (self.height() - py - PAD) / ph * (y1 - y0))

    def zoom_at(self, px, py, factor):
        if not self.points:
            return
        cx, cy = self.to_data(px, py)
        x0, x1, y0, y1 = self.view
        if factor > 1 and min(x1 - x0, y1 - y0) / factor < 1e-3:
            return                                      # so we don't zoom in forever
        self.view = [cx - (cx - x0) / factor, cx + (x1 - cx) / factor,
                     cy - (cy - y0) / factor, cy + (y1 - cy) / factor]
        self.update()

    # ------ pinch zoom ----------
    def event(self, e):
        t = e.type()
        if t == QEvent.NativeGesture and e.gestureType() == Qt.ZoomNativeGesture:
            pos = e.position()
            self.zoom_at(pos.x(), pos.y(), max(1 + e.value(), 0.05))
            return True
        # touchscreen pinch
        if t == QEvent.Gesture:
            pinch = e.gesture(Qt.PinchGesture)
            if pinch is not None:
                if pinch.changeFlags() & QPinchGesture.ScaleFactorChanged:
                    c = pinch.centerPoint()
                    self.zoom_at(c.x(), c.y(), max(pinch.scaleFactor(), 0.05))
                e.accept()
                return True
        return super().event(e)

    # ----- mouse ----------
    def wheelEvent(self, e):
        step = e.angleDelta().y()
        if step:
            self.zoom_at(e.position().x(), e.position().y(), 1.25 ** (step / 120))

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.last_mouse = e.position()

    def mouseReleaseEvent(self, e):
        self.last_mouse = None

    def mouseDoubleClickEvent(self, e):
        self.reset_view()

    def mouseMoveEvent(self, e):
        if not self.points:
            return
        pos = e.position()
        if self.last_mouse is not None:                 # dragging = pan
            dx, dy = pos.x() - self.last_mouse.x(), pos.y() - self.last_mouse.y()
            x0, x1, y0, y1 = self.view
            pw, ph = self.width() - 2 * PAD, self.height() - 2 * PAD
            sx, sy = dx / pw * (x1 - x0), dy / ph * (y1 - y0)
            self.view = [x0 - sx, x1 - sx, y0 + sy, y1 + sy]
            self.last_mouse = pos
            self.hover = None
        else:                                           # hovering = find nearest point
            self.hover = self.nearest(pos)
        self.update()

    def leaveEvent(self, _):
        self.hover = None
        self.update()

    def nearest(self, pos):
        best, best_d = None, HOVER_RADIUS ** 2
        for q in self.points:
            c = self.to_px(q)
            d = (c.x() - pos.x()) ** 2 + (c.y() - pos.y()) ** 2
            if d <= best_d:
                best, best_d = q, d
        return best

    # ----- drawing ----------
    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(PLOT_BG))
        if not self.points:
            return

        plot = QRectF(PAD, PAD, self.width() - 2 * PAD, self.height() - 2 * PAD)

        p.setClipRect(plot.adjusted(-5, -5, 5, 5))   # keeps edge points whole, never reaches the labels
        if SHOW_ALL_POINTS:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(DOT))
            for q in self.points:
                p.drawEllipse(self.to_px(q), 2.5, 2.5)

        a, b = self.pair
        pa, pb = self.to_px(a), self.to_px(b)

        # a thin ring around the pair so it can be found among many points
        mid = QPointF((pa.x() + pb.x()) / 2, (pa.y() + pb.y()) / 2)
        r = math.hypot(pa.x() - pb.x(), pa.y() - pb.y()) / 2 + 12
        p.setPen(QPen(QColor(MOSS), 1))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(mid, r, r)

        p.setPen(QPen(QColor(MOSS), 1, Qt.DashLine))
        p.drawLine(pa, pb)
        p.setPen(QPen(QColor(PLOT_BG), 1.5))
        p.setBrush(QColor(PAIR_A))
        p.drawEllipse(pa, 5, 5)
        p.setBrush(QColor(PAIR_B))
        p.drawEllipse(pb, 5, 5)
        p.setClipping(False)

        if self.hover is not None:
            self.draw_hover(p, a, b)

    def draw_hover(self, p, a, b):
        c = self.to_px(self.hover)
        p.setPen(QPen(QColor(TEXT), 1.5))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(c, 8, 8)

        text = f"({self.hover[0]:g}, {self.hover[1]:g})"
        if self.hover == a:
            text += "  A"
        elif self.hover == b:
            text += "  B"
        p.setFont(self.axis_font)
        fm = p.fontMetrics()
        w, h = fm.horizontalAdvance(text) + 16, fm.height() + 8
        x = min(max(c.x() + 12, 2), self.width() - w - 2)
        y = min(max(c.y() - h - 8, 2), self.height() - h - 2)
        p.setPen(QPen(QColor(BORDER_HI), 1))
        p.setBrush(QColor(RAISED))
        p.drawRect(QRectF(x, y, w, h))
        p.setPen(QColor(TEXT))
        p.drawText(QRectF(x, y, w, h), Qt.AlignCenter, text)


class ClosestPairPage(AlgoPage):
    def __init__(self, go_home):
        super().__init__("Closest pair of points", go_home, "closest_pair")
        generate_closestpair_dataset()

        self.c_n = StatCard("Points")
        self.c_time = StatCard("Time taken")
        self.c_dist = StatCard("Closest distance")
        self.root.addWidget(StatRow([self.c_n, self.c_time, self.c_dist]))

        self.canvas = PairCanvas()
        self.root.addWidget(self.canvas, stretch=1)

        bottom = QHBoxLayout()
        bottom.setSpacing(10)
        self.legend = QLabel("")
        self.legend.setTextFormat(Qt.RichText)
        self.legend.setFont(make_font(MONO_FAMILIES))
        zoom_btn = QPushButton("Zoom to closest pair")
        zoom_btn.clicked.connect(self.canvas.zoom_to_pair)
        reset_btn = QPushButton("Reset view")
        reset_btn.clicked.connect(self.canvas.reset_view)
        bottom.addWidget(self.legend, stretch=1)
        bottom.addWidget(zoom_btn)
        bottom.addWidget(reset_btn)
        self.root.addLayout(bottom)

        hint = QLabel("Hover a point for its coordinates  ·  pinch or scroll to zoom  ·  "
                      "drag to pan  ·  double-click to reset")
        hint.setObjectName("hint")
        self.root.addWidget(hint)

    def load(self, lines):
        points = []
        for line in lines:
            try:
                x, y = map(float, line.strip().split(","))
                points.append((x, y))
            except ValueError:
                continue
        if len(points) < 2:
            self.error("Closest pair needs a file with at least 2 points (format: x,y).")
            return

        t0 = time.perf_counter()
        min_dist, pair = closest_pair(points)
        elapsed = time.perf_counter() - t0

        self.c_n.set(f"{len(points):,}")
        self.c_time.set(f"{elapsed * 1000:.3f} ms")
        self.c_dist.set(f"{min_dist:.4f}")
        self.canvas.set_data(points, pair)

        a, b = pair
        self.legend.setText(
            f'<span style="color:{PAIR_A}">●</span>&nbsp;Point A ({a[0]:g}, {a[1]:g})'
            f'&nbsp;&nbsp;&nbsp;&nbsp;'
            f'<span style="color:{PAIR_B}">●</span>&nbsp;Point B ({b[0]:g}, {b[1]:g})')