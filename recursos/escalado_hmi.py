#escalado de HMI

from PySide6.QtWidgets import QWidget, QAbstractButton
from PySide6.QtGui import QFont
#from PySide6.QtWidgets import QWidget

class EscaladorHMI:

    def __init__(self, ventana):

        self.ventana = ventana
        self.tamano_base = ventana.size()

        self.geometrias_base = []
        self.fuentes_base = []
        self.iconos_base = []

        # Ventana auxiliar
        self.ventana_auxiliar = None
        self.tamano_auxiliar_base = None
        self.geometrias_auxiliar = []
        self.fuentes_auxiliar = []
        self.iconos_auxiliar = []

        # Registrar widgets de la pantalla principal
        for widget in ventana.ui.centralwidget.findChildren(QWidget):
            self.geometrias_base.append(
                (widget, widget.geometry())
            )

            self.fuentes_base.append(
                (widget, widget.font())
            )

            if isinstance(widget, QAbstractButton) and not widget.icon().isNull():

                self.iconos_base.append(
                    (widget, widget.iconSize())
                )

    #------------------------------------------------------------------------------
    #ventana auxiliar
    def registrar_ventana_auxiliar(self, ventana, ui):
        self.ventana_auxiliar = ventana
        self.tamano_auxiliar_base = ventana.size()

        for widget in ventana.findChildren(QWidget):

            self.geometrias_auxiliar.append(
                (widget, widget.geometry())
            )

            self.fuentes_auxiliar.append(
                (widget, widget.font())
            )

            if isinstance(widget, QAbstractButton) and not widget.icon().isNull():

                self.iconos_auxiliar.append(
                    (widget, widget.iconSize())
                )

    #------------------------------------------------------------------------------

    def aplicar(self, texto):

        escala = float(texto.replace("%", "")) / 100

        # Escalar geometrías
        for widget, geometria in self.geometrias_base:

            widget.setGeometry(
                round(geometria.x() * escala),
                round(geometria.y() * escala),
                round(geometria.width() * escala),
                round(geometria.height() * escala)
            )

        # Escalar fuentes desde sus valores originales
        for widget, fuente_original in self.fuentes_base:

            fuente = QFont(fuente_original)

            if fuente_original.pointSizeF() > 0:

                fuente.setPointSizeF(
                    fuente_original.pointSizeF() * escala
                )

            elif fuente_original.pixelSize() > 0:

                fuente.setPixelSize(
                    max(1, round(fuente_original.pixelSize() * escala))
                )

            widget.setFont(fuente)

        # Escalar iconos
        for widget, tamano_original in self.iconos_base:

            widget.setIconSize(
                tamano_original * escala
            )

        #----- Escalar ventana auxiliar

        if self.ventana_auxiliar is not None:

            # Escalar geometrías
            for widget, geometria in self.geometrias_auxiliar:

                widget.setGeometry(
                    round(geometria.x() * escala),
                    round(geometria.y() * escala),
                    round(geometria.width() * escala),
                    round(geometria.height() * escala)
                )

            # Escalar fuentes
            for widget, fuente_original in self.fuentes_auxiliar:

                fuente = QFont(fuente_original)

                if fuente_original.pointSizeF() > 0:
                    fuente.setPointSizeF(
                        fuente_original.pointSizeF() * escala
                    )

                elif fuente_original.pixelSize() > 0:
                    fuente.setPixelSize(
                        max(1, round(fuente_original.pixelSize() * escala))
                    )

                widget.setFont(fuente)

            # Escalar iconos
            for widget, tamano_original in self.iconos_auxiliar:
                widget.setIconSize(tamano_original * escala)

            # Ajustar tamaño de ventana auxiliar
            ancho_aux = round(self.tamano_auxiliar_base.width() * escala)
            alto_aux = round(self.tamano_auxiliar_base.height() * escala)

            self.ventana_auxiliar.setFixedSize(ancho_aux, alto_aux)

        # Ajustar ventana principal
        ancho = round(self.tamano_base.width() * escala)
        alto = round(self.tamano_base.height() * escala)

        self.ventana.setFixedSize(ancho, alto)
