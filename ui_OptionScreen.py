# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'OptionScreen.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QSizePolicy, QWidget)

class Ui_Opciones_wnd(object):
    def setupUi(self, Opciones_wnd):
        if not Opciones_wnd.objectName():
            Opciones_wnd.setObjectName(u"Opciones_wnd")
        Opciones_wnd.resize(408, 300)
        palette = QPalette()
        brush = QBrush(QColor(255, 255, 255, 255))
        brush.setStyle(Qt.BrushStyle.SolidPattern)
        palette.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.WindowText, brush)
        brush1 = QBrush(QColor(23, 59, 91, 255))
        brush1.setStyle(Qt.BrushStyle.SolidPattern)
        palette.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush1)
        brush2 = QBrush(QColor(0, 0, 45, 255))
        brush2.setStyle(Qt.BrushStyle.SolidPattern)
        palette.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Window, brush2)
        palette.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.WindowText, brush)
        palette.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush1)
        palette.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Window, brush2)
        palette.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush1)
        palette.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Base, brush2)
        palette.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Window, brush2)
        Opciones_wnd.setPalette(palette)
        self.btnCerrar = QPushButton(Opciones_wnd)
        self.btnCerrar.setObjectName(u"btnCerrar")
        self.btnCerrar.setGeometry(QRect(170, 260, 80, 25))
        font = QFont()
        font.setFamilies([u"DejaVu Sans Mono"])
        font.setPointSize(12)
        self.btnCerrar.setFont(font)
        self.horizontalLayoutWidget_8 = QWidget(Opciones_wnd)
        self.horizontalLayoutWidget_8.setObjectName(u"horizontalLayoutWidget_8")
        self.horizontalLayoutWidget_8.setGeometry(QRect(20, 50, 381, 34))
        self.HL_cpuFREC_2 = QHBoxLayout(self.horizontalLayoutWidget_8)
        self.HL_cpuFREC_2.setObjectName(u"HL_cpuFREC_2")
        self.HL_cpuFREC_2.setContentsMargins(0, 0, 10, 0)
        self.IP_lbl = QLabel(self.horizontalLayoutWidget_8)
        self.IP_lbl.setObjectName(u"IP_lbl")
        font1 = QFont()
        font1.setFamilies([u"DejaVu Sans Mono"])
        font1.setPointSize(16)
        font1.setBold(True)
        self.IP_lbl.setFont(font1)

        self.HL_cpuFREC_2.addWidget(self.IP_lbl)

        self.ipServidor = QLineEdit(self.horizontalLayoutWidget_8)
        self.ipServidor.setObjectName(u"ipServidor")
        self.ipServidor.setMaximumSize(QSize(240, 32))
        font2 = QFont()
        font2.setFamilies([u"DejaVu Sans Mono"])
        font2.setPointSize(16)
        self.ipServidor.setFont(font2)
        self.ipServidor.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)

        self.HL_cpuFREC_2.addWidget(self.ipServidor)

        self.btnConectar = QPushButton(self.horizontalLayoutWidget_8)
        self.btnConectar.setObjectName(u"btnConectar")

        self.HL_cpuFREC_2.addWidget(self.btnConectar)


        self.retranslateUi(Opciones_wnd)

        QMetaObject.connectSlotsByName(Opciones_wnd)
    # setupUi

    def retranslateUi(self, Opciones_wnd):
        Opciones_wnd.setWindowTitle(QCoreApplication.translate("Opciones_wnd", u"Form", None))
        self.btnCerrar.setText(QCoreApplication.translate("Opciones_wnd", u"Cerrar", None))
        self.IP_lbl.setText(QCoreApplication.translate("Opciones_wnd", u"IP:", None))
        self.ipServidor.setText(QCoreApplication.translate("Opciones_wnd", u"127.0.0.1", None))
        self.btnConectar.setText(QCoreApplication.translate("Opciones_wnd", u"Conectar", None))
    # retranslateUi

