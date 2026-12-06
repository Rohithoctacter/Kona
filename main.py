from PySide6.QtWidgets import QWidget, QApplication, QMenu
from PySide6.QtCore import Qt, QPointF, QTimer, QRectF
from PySide6.QtGui import QCursor, QPainter, QColor, QPen, QLinearGradient, QAction
import random 
import math
import sys 

w, h = 200 ,134 
MARGIN = 14
FOLLOW_RANGE = 260
EASING = 0.2
ACCENT = QColor(56,232,255)

def alpha(a: QColor, b: float):
    out = QColor(a)
    out.setAlpha(max(0,min(255, int(b))))
    return out

class Kona(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.timer = 0
        self.target = QPointF(0,0)
        self.look = QPointF(0,0)
        self.blink_t = None
        self.jitter = QPointF(0,0)

        self.t = QTimer(self)
        self.t.timeout.connect(self.tick)
        self.t.start(16)

        self.blink_timer = QTimer(self, singleShot=True)
        self.blink_timer.timeout.connect(self._blink)
        self.blink_timer.start(random.randint(1500,4000))

        self.jitter_timer = QTimer(self, singleShot=True)
        self.jitter_timer.timeout.connect(self._jitter)
        self.jitter_timer.start(1500)

    def _blink(self):
        self.blink_t = 0
        if random.uniform(0,1) < 0.2:
            QTimer.singleShot(240, lambda: setattr(self,"blink_t",0))
        self.blink_timer.start(random.randint(2200, 6000))

    def _jitter(self):
        self.jitter = QPointF(random.uniform(-0.08,0.08),random.uniform(-0.06,0.06))
        self.jitter_timer.start(random.randint(1200, 3500))

    def tick(self):
        self.timer += 1/60
        cur = QCursor.pos()
        c = self.mapToGlobal(self.rect().center())
        dx, dy = cur.x() - c.x(), cur.y() - c.y()
        dist = math.hypot(dx,dy)
        if dist > 0.5:
            s = min(dist/FOLLOW_RANGE , 1)
            self.target = QPointF(dx/dist * s, dy/dist * s)
            self.target += self.jitter
        else:
            self.target = QPointF(0,0)
            self.target += self.jitter
        self.look += (self.target - self.look) * EASING
        if self.blink_t is not None:
            self.blink_t += 0.14
            if self.blink_t >= 1:
                self.blink_t = None
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        body = QRectF(MARGIN, MARGIN, w - MARGIN*2, h - MARGIN*2)
        rad = 26
        col = ACCENT
        breath = 0.85 + 0.15 * math.sin(self.timer * 2.2)

        for i in range(1,5):
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(alpha(col, (26 - i*5)*breath),2))
            p.drawRoundedRect(body.adjusted(-i*1.5, -i*1.5, i*1.5, i*1.5), rad + i*1.5, rad + i*1.5)

        grad = QLinearGradient(body.topLeft(), body.bottomLeft())
        grad.setColorAt(0, QColor(20, 28, 46, 242))
        grad.setColorAt(1, QColor(6, 9, 16, 245))
        p.setPen(QPen(alpha(col,150), 1.5))
        p.setBrush(grad)
        p.drawRoundedRect(body, rad, rad)

        cx, cy = body.center().x(), body.center().y() - 6
        ox, oy = self.look.x() * 12, self.look.y() * 8
        base_w, base_h = 30, 40
        closure = math.sin(math.pi * self.blink_t) if self.blink_t is not None else 0.0
        eye_h = max(base_h * (1 - closure * 0.8), 3)
        
        for side in (-1, 1):
            far = max(0.0, -side * self.look.x())        # far eye foreshortens
            ew = base_w * (1 - 0.2* far)
            ex = cx + side * 38 + ox
            ey = cy + oy
            rect = QRectF(ex - ew / 2, ey - eye_h / 2, ew, eye_h)
            rad = min(8, eye_h / 2)
        
            p.setPen(Qt.PenStyle.NoPen)
            for g, a in ((10, 10), (6.5, 18), (3.5, 30)):
                p.setBrush(alpha(col, a * breath))
                p.drawRoundedRect(rect.adjusted(-g, -g, g, g), rad + g, rad + g)
            p.setBrush(col)
            p.drawRoundedRect(rect, rad, rad)
            if eye_h > 14:                                # glassy highlight
                hl = QRectF(rect.left() + 4, rect.top() + 3, rect.width() - 8, 4)
                p.setBrush(QColor(255, 255, 255, 110))
                p.drawRoundedRect(hl, 2, 2)
    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._press = e.globalPosition().toPoint()
            self._offset = self._press - self.frameGeometry().topLeft()
            self._moved = False

    def mouseMoveEvent(self, e):
        if self._offset is not None and e.buttons() & Qt.MouseButton.LeftButton:
            pos = e.globalPosition().toPoint()
            if (pos - self._press).manhattanLength() > 3:
                self._moved = True
            self.move(pos - self._offset)

    def mouseReleaseEvent(self, _):
        self._offset = None

    def contextMenuEvent(self, e):
        menu = QMenu(self)
        act = QAction("Quit Kona", self)
        act.triggered.connect(QApplication.quit)
        menu.addAction(act)
        menu.exec(e.globalPos())


app = QApplication(sys.argv)
window = Kona()
window.show()
app.exec()
