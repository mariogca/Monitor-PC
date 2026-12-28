
from PySide6.QtWidgets import QWidget
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QPen, QColor, QFont
from collections import deque


class GraficaUso(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.descarga = deque([0.0] * 60, maxlen=60)
        self.subida = deque([0.0] * 60, maxlen=60)

        self.colorDescarga = QColor("#43C9FF")
        self.colorSubida = QColor("#FFAA18")

        self.setMinimumSize(250, 120)

    def setValues(self, descarga, subida):
        self.descarga.append(max(0, float(descarga)))
        self.subida.append(max(0, float(subida)))
        self.update()

    def setColors(self, descarga, subida):
        self.colorDescarga = QColor(descarga)
        self.colorSubida = QColor(subida)
        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()

        margenIzq = 42
        margenDer = 10
        margenSup = 12
        margenInf = 22

        area = QRectF(
            margenIzq,
            margenSup,
            w - margenIzq - margenDer,
            h - margenSup - margenInf
        )

        maximo = max(
            max(self.descarga),
            max(self.subida),
            10
        ) * 1.2

        # Cuadricula
        pen = QPen(QColor("#536573"), 1, Qt.PenStyle.DashLine)
        painter.setPen(pen)

        for i in range(5):
            y = area.top() + i * area.height() / 4
            painter.drawLine(
                int(area.left()), int(y),
                int(area.right()), int(y)
            )

            valor = maximo * (4 - i) / 4
            painter.setFont(QFont("Arial", 8))
            painter.drawText(
                QRectF(0, y - 7, margenIzq - 5, 15),
                Qt.AlignmentFlag.AlignRight,
                f"{valor:.0f}"
            )

        # Dibujar curvas
        def dibujar(datos, color):

            puntos = []

            for i, valor in enumerate(datos):
                x = area.left() + i * area.width() / 59
                y = area.bottom() - (valor / maximo) * area.height()
                puntos.append((int(x), int(y)))

            pen = QPen(color, 2)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            painter.setPen(pen)

            for i in range(len(puntos) - 1):
                painter.drawLine(
                    puntos[i][0], puntos[i][1],
                    puntos[i + 1][0], puntos[i + 1][1]
                )

        dibujar(self.descarga, self.colorDescarga)
        dibujar(self.subida, self.colorSubida)

        # Tiempo
        painter.setPen(QColor("#B5C5D0"))
        painter.setFont(QFont("Arial", 8))

        painter.drawText(
            QRectF(area.left(), area.bottom() + 3, 50, 17),
            Qt.AlignmentFlag.AlignLeft,
            "-60 s"
        )

        painter.drawText(
            QRectF(area.right() - 45, area.bottom() + 3, 45, 17),
            Qt.AlignmentFlag.AlignRight,
            "AHORA"
        )

        painter.end()
netGraphic = GraficaUso
