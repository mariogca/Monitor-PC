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
from PySide6.QtWidgets import (QApplication, QFrame, QLabel, QLineEdit,
    QPushButton, QSizePolicy, QSlider, QWidget)
import recursos1_rc

class Ui_Opciones_wnd(object):
    def setupUi(self, Opciones_wnd):
        if not Opciones_wnd.objectName():
            Opciones_wnd.setObjectName(u"Opciones_wnd")
        Opciones_wnd.resize(398, 310)
        palette = QPalette()
        brush = QBrush(QColor(255, 255, 255, 255))
        brush.setStyle(Qt.BrushStyle.SolidPattern)
        palette.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.WindowText, brush)
        brush1 = QBrush(QColor(23, 59, 91, 255))
        brush1.setStyle(Qt.BrushStyle.SolidPattern)
        palette.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Button, brush1)
        brush2 = QBrush(QColor(0, 0, 0, 255))
        brush2.setStyle(Qt.BrushStyle.SolidPattern)
        palette.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Text, brush2)
        brush3 = QBrush(QColor(0, 0, 45, 255))
        brush3.setStyle(Qt.BrushStyle.SolidPattern)
        palette.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.Window, brush3)
#if QT_VERSION >= QT_VERSION_CHECK(5, 12, 0)
        palette.setBrush(QPalette.ColorGroup.Active, QPalette.ColorRole.PlaceholderText, brush)
#endif
        palette.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.WindowText, brush)
        palette.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Button, brush1)
        palette.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Text, brush2)
        palette.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Window, brush3)
#if QT_VERSION >= QT_VERSION_CHECK(5, 12, 0)
        palette.setBrush(QPalette.ColorGroup.Inactive, QPalette.ColorRole.PlaceholderText, brush)
#endif
        palette.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, brush1)
        palette.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Base, brush3)
        palette.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Window, brush3)
#if QT_VERSION >= QT_VERSION_CHECK(5, 12, 0)
        palette.setBrush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.PlaceholderText, brush)
#endif
        Opciones_wnd.setPalette(palette)
        self.origenFrame = QFrame(Opciones_wnd)
        self.origenFrame.setObjectName(u"origenFrame")
        self.origenFrame.setGeometry(QRect(10, 100, 381, 31))
        self.origenFrame.setStyleSheet(u"QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"	color: white;\n"
"}\n"
"QPushButton{\n"
"	background-color: #173b5b;	\n"
"	color: #00BCEB;\n"
"	font-weight: bold;\n"
"	font-size: 14pt;\n"
"}\n"
"/*\n"
"QPushButton:checked {\n"
"	background-color: #173b5b;	\n"
"	color: #A96AD9;\n"
"	font-weight: bold;\n"
"	font-size: 14pt;\n"
"}\n"
"*/")
        self.origenFrame.setFrameShape(QFrame.Shape.StyledPanel)
        self.origenFrame.setFrameShadow(QFrame.Shadow.Raised)
        self.modo_lbl = QLabel(self.origenFrame)
        self.modo_lbl.setObjectName(u"modo_lbl")
        self.modo_lbl.setGeometry(QRect(10, 0, 81, 32))
        font = QFont()
        font.setFamilies([u"DejaVu Sans Mono"])
        font.setPointSize(16)
        font.setBold(True)
        self.modo_lbl.setFont(font)
        self.btnOrigen = QPushButton(self.origenFrame)
        self.btnOrigen.setObjectName(u"btnOrigen")
        self.btnOrigen.setGeometry(QRect(290, 0, 91, 31))
        self.btnOrigen.setAutoFillBackground(False)
        self.btnOrigen.setCheckable(True)
        self.btnOrigen.setChecked(False)
        self.localRemote = QLabel(self.origenFrame)
        self.localRemote.setObjectName(u"localRemote")
        self.localRemote.setGeometry(QRect(140, 0, 141, 32))
        self.localRemote.setFont(font)
        self.localRemote.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)
        self.ipFrame = QFrame(Opciones_wnd)
        self.ipFrame.setObjectName(u"ipFrame")
        self.ipFrame.setGeometry(QRect(10, 140, 381, 31))
        self.ipFrame.setStyleSheet(u"QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"	color: white;\n"
"}\n"
"QPushButton{\n"
"	background-color: #173b5b;	\n"
"	color: #00BCEB;\n"
"	font-weight: bold;\n"
"	font-size: 14pt;\n"
"}\n"
"QPushButton:checked {\n"
"	background-color: #173b5b;	\n"
"	color: #A96AD9;\n"
"	font-weight: bold;\n"
"	font-size: 14pt;\n"
"}")
        self.ipFrame.setFrameShape(QFrame.Shape.StyledPanel)
        self.ipFrame.setFrameShadow(QFrame.Shadow.Raised)
        self.btnConectar = QPushButton(self.ipFrame)
        self.btnConectar.setObjectName(u"btnConectar")
        self.btnConectar.setGeometry(QRect(290, 0, 91, 31))
        self.ipServidor = QLineEdit(self.ipFrame)
        self.ipServidor.setObjectName(u"ipServidor")
        self.ipServidor.setGeometry(QRect(50, 0, 231, 32))
        self.ipServidor.setMaximumSize(QSize(240, 32))
        font1 = QFont()
        font1.setFamilies([u"DejaVu Sans Mono"])
        font1.setPointSize(16)
        self.ipServidor.setFont(font1)
        self.ipServidor.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)
        self.IP_lbl = QLabel(self.ipFrame)
        self.IP_lbl.setObjectName(u"IP_lbl")
        self.IP_lbl.setGeometry(QRect(10, 0, 41, 32))
        self.IP_lbl.setFont(font)
        self.buttonFrame = QFrame(Opciones_wnd)
        self.buttonFrame.setObjectName(u"buttonFrame")
        self.buttonFrame.setGeometry(QRect(10, 260, 381, 31))
        self.buttonFrame.setStyleSheet(u"QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"	color: white;\n"
"}\n"
"QPushButton{\n"
"	background-color: #173b5b;	\n"
"	color: #00BCEB;\n"
"	font-weight: bold;\n"
"	font-size: 14pt;\n"
"}\n"
"QPushButton:checked {\n"
"	background-color: #173b5b;	\n"
"	color: #A96AD9;\n"
"	font-weight: bold;\n"
"	font-size: 14pt;\n"
"}")
        self.buttonFrame.setFrameShape(QFrame.Shape.StyledPanel)
        self.buttonFrame.setFrameShadow(QFrame.Shadow.Raised)
        self.btnCerrar = QPushButton(self.buttonFrame)
        self.btnCerrar.setObjectName(u"btnCerrar")
        self.btnCerrar.setGeometry(QRect(150, -6, 81, 41))
        font2 = QFont()
        font2.setFamilies([u"DejaVu Sans Mono"])
        font2.setPointSize(14)
        font2.setBold(True)
        self.btnCerrar.setFont(font2)
        self.escalaHMIFrame = QFrame(Opciones_wnd)
        self.escalaHMIFrame.setObjectName(u"escalaHMIFrame")
        self.escalaHMIFrame.setGeometry(QRect(10, 20, 381, 31))
        self.escalaHMIFrame.setStyleSheet(u"QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"	color: white;\n"
"}\n"
"QPushButton{\n"
"	background-color: #173b5b;	\n"
"	color: #00BCEB;\n"
"	font-weight: bold;\n"
"	font-size: 14pt;\n"
"}\n"
"QPushButton:checked {\n"
"	background-color: #173b5b;	\n"
"	color: #A96AD9;\n"
"	font-weight: bold;\n"
"	font-size: 14pt;\n"
"}")
        self.escalaHMIFrame.setFrameShape(QFrame.Shape.StyledPanel)
        self.escalaHMIFrame.setFrameShadow(QFrame.Shadow.Raised)
        self.escalaHMI_lbl = QLabel(self.escalaHMIFrame)
        self.escalaHMI_lbl.setObjectName(u"escalaHMI_lbl")
        self.escalaHMI_lbl.setGeometry(QRect(10, 0, 231, 32))
        self.escalaHMI_lbl.setFont(font)
        self.sliderEscala = QSlider(self.escalaHMIFrame)
        self.sliderEscala.setObjectName(u"sliderEscala")
        self.sliderEscala.setGeometry(QRect(240, 5, 141, 25))
        font3 = QFont()
        font3.setFamilies([u"DejaVu Sans Mono"])
        font3.setPointSize(12)
        self.sliderEscala.setFont(font3)
        self.sliderEscala.setMinimum(50)
        self.sliderEscala.setMaximum(200)
        self.sliderEscala.setPageStep(5)
        self.sliderEscala.setSliderPosition(100)
        self.sliderEscala.setOrientation(Qt.Orientation.Horizontal)
        self.auxFrame = QFrame(Opciones_wnd)
        self.auxFrame.setObjectName(u"auxFrame")
        self.auxFrame.setGeometry(QRect(10, 60, 381, 31))
        self.auxFrame.setStyleSheet(u"QLabel {\n"
"    background-color: transparent;\n"
"    border: none;\n"
"	color: white;\n"
"}\n"
"QPushButton{\n"
"	background-color: #173b5b;	\n"
"	color: #00BCEB;\n"
"	font-weight: bold;\n"
"	font-size: 14pt;\n"
"}\n"
"QPushButton:checked {\n"
"	background-color: #173b5b;	\n"
"	color: #A96AD9;\n"
"	font-weight: bold;\n"
"	font-size: 14pt;\n"
"}")
        self.auxFrame.setFrameShape(QFrame.Shape.StyledPanel)
        self.auxFrame.setFrameShadow(QFrame.Shadow.Raised)
        self.aux_lbl = QLabel(self.auxFrame)
        self.aux_lbl.setObjectName(u"aux_lbl")
        self.aux_lbl.setGeometry(QRect(10, 0, 231, 32))
        self.aux_lbl.setFont(font)
        self.btnAuxiliar = QPushButton(self.auxFrame)
        self.btnAuxiliar.setObjectName(u"btnAuxiliar")
        self.btnAuxiliar.setGeometry(QRect(290, 0, 91, 31))

        self.retranslateUi(Opciones_wnd)

        QMetaObject.connectSlotsByName(Opciones_wnd)
    # setupUi

    def retranslateUi(self, Opciones_wnd):
        Opciones_wnd.setWindowTitle(QCoreApplication.translate("Opciones_wnd", u"Options", None))
        self.modo_lbl.setText(QCoreApplication.translate("Opciones_wnd", u"Orgen:", None))
        self.btnOrigen.setText(QCoreApplication.translate("Opciones_wnd", u"Cambiar", None))
        self.localRemote.setText(QCoreApplication.translate("Opciones_wnd", u"LOCAL", None))
        self.btnConectar.setText(QCoreApplication.translate("Opciones_wnd", u"Conectar", None))
        self.ipServidor.setText(QCoreApplication.translate("Opciones_wnd", u"127.0.0.1", None))
        self.IP_lbl.setText(QCoreApplication.translate("Opciones_wnd", u"IP:", None))
        self.btnCerrar.setText(QCoreApplication.translate("Opciones_wnd", u"Cerrar", None))
        self.escalaHMI_lbl.setText(QCoreApplication.translate("Opciones_wnd", u"Tama\u00f1o de Ventana:", None))
        self.aux_lbl.setText(QCoreApplication.translate("Opciones_wnd", u"Ventana Auxiliar:", None))
        self.btnAuxiliar.setText(QCoreApplication.translate("Opciones_wnd", u"Abrir", None))
    # retranslateUi

