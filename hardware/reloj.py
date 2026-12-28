from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import QTimer, Qt, QDateTime
from PySide6.QtGui import QFont


class Reloj(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.hora = QLabel()
        self.fecha = QLabel()

        self.hora.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.fecha.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.hora.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        self.fecha.setFont(QFont("Arial", 11))

        self.hora.setStyleSheet("color: white;")
        self.fecha.setStyleSheet("color: #65CFFF;")

        layout = QVBoxLayout(self)
        layout.addWidget(self.hora)
        layout.addWidget(self.fecha)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.actualizar)
        self.timer.start(1000)

        self.actualizar()

    def actualizar(self):

        ahora = QDateTime.currentDateTime()

        self.hora.setText(ahora.toString("HH:mm:ss"))
        self.fecha.setText(ahora.toString("dddd, dd/MM/yyyy"))
