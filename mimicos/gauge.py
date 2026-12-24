
from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QPen, QColor, QFont
import math


class cpuGauge(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.valor = 0
        self.color = QColor("#00DDF5") #color
        self.setMinimumSize(180, 160)

    def setValue(self, valor):
        self.valor = max(0, min(100, int(valor)))
        self.update()

    def setColor(self, color):
        self.color = QColor(color)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()

        # Centro y dimensiones del arco
        cx = w / 2
        cy = h * 0.67
        radio = min(w * 0.43, h * 0.60)

        rect = QRectF(
            cx - radio,
            cy - radio,
            radio * 2,
            radio * 2
        )

        # Segmentos del arco
        cantidad = 24
        separacion = 3.5
        barrido = 270 / cantidad

        for i in range(cantidad):
            inicio = 225 - i * barrido

            activo = i < round(self.valor * cantidad / 100)

            pen = QPen(
                self.color if activo else QColor("#344B59"), #fondo
                max(5, radio * 0.13)
            )
            pen.setCapStyle(Qt.PenCapStyle.FlatCap)
            painter.setPen(pen)

            painter.drawArc(
                rect,
                int(inicio * 16),
                -int((barrido - separacion) * 16)
            )

        # Porcentaje central
        painter.setPen(QColor("white"))
        fuente = QFont("Arial", max(16, int(radio * 0.35)))
        fuente.setBold(True)
        painter.setFont(fuente)

        painter.drawText(
            QRectF(0, cy - radio * 0.35, w, radio * 0.55),
            Qt.AlignmentFlag.AlignCenter,
            f"{self.valor}%"
        )

        # Texto USO
        fuente.setPointSize(max(9, int(radio * 0.16)))
        fuente.setBold(False)
        painter.setFont(fuente)

        painter.drawText(
            QRectF(0, cy + radio * 0.10, w, radio * 0.30),
            Qt.AlignmentFlag.AlignCenter,
            "USO"
        )

        painter.end()
