#CLIENTE por Ing. Mario Caraballo

# Módulos estándar de Python
import sys
from pathlib import Path
import asyncio
import threading


# Agregar la carpeta "recursos" a las rutas de búsqueda de módulos
sys.path.insert(0, str(Path(__file__).resolve().parent / "recursos"))

# PySide6 - Ventanas y aplicación
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget
# PySide6 - Hilos, señales, temporizadores y configuración persistente
from PySide6.QtCore import QThread, Signal, QTimer, QSettings, Qt
# PySide6 - Pixmaps, íconos desde el main
from PySide6.QtGui import QPixmap
#importa los svg
from recursos import recursos1_rc

#import screens
from ui.ui_HMI_pcMonitor import Ui_MainWindow
from ui.ui_OptionScreen import Ui_Opciones_wnd
from ui.ui_AuxScreen import Ui_AuxScreen

#bacnet
from recursos.pc_bacnet_hw_monitor_read import BACnetReader

#comunicación
from PySide6.QtCore import QTimer #para detectar pérdida de comunicación
from bacpypes3.apdu import AbortPDU #para recenectar al perder comunicación

#modo local
from recursos.hardware_monitor import HardwareMonitor
from datetime import datetime

#escalado HMI
from recursos.escalado_hmi import EscaladorHMI

#bacnet
class LectorBACnet(QThread):

    datos_recibidos = Signal(dict)
    estado = Signal(str)

    def __init__(self, ip):
        super().__init__()

        self.ip = ip
        self.detener = threading.Event()

    def run(self):
        asyncio.run(self.leer_continuamente())

    async def leer_continuamente(self):

        reader = BACnetReader(self.ip)

        try:

            conectado = await reader.conectar_async()

            if not conectado:
                self.estado.emit("No se encontró el dispositivo BACnet")
                return

            self.estado.emit(f"Conectado a {self.ip}")

            while not self.detener.is_set():

                valores = await reader.leer_async()

                if valores:
                    self.datos_recibidos.emit(valores)

                await asyncio.sleep(2)

        #si pierde la conexión que intente reconectar
        except AbortPDU as e:
            self.estado.emit(f"Error BACnet: {e}")
        except Exception as e:
            self.estado.emit(f"Error BACnet: {e}")

        finally:
            await reader.cerrar_async()

    def parar(self):
        self.detener.set()

#LOCAL

class LectorLocal(QThread):

    datos_recibidos = Signal(dict)
    estado = Signal(str)

    def __init__(self):
        super().__init__()
        self.detener = threading.Event()
        self.monitor = HardwareMonitor()

    def run(self):

        unidades = {
            "CPU_Usage": "percent",
            "CPU_Frequency": "megahertz",
            "CPU_Temperature": "degrees-celsius",
            "CPU_Fan": "revolutions-per-minute",
            "GPU_Usage": "percent",
            "GPU_Frequency": "megahertz",
            "GPU_VRAM": "percent",
            "GPU_Temperature": "degrees-celsius",
            "GPU_Fan": "revolutions-per-minute",
            "RAM_Usage": "percent",
            "RAM_Used": "no-units",
            "RAM_Total": "no-units",
            "NET_Ping": "milliseconds",
            "NET_Download": "kilobytes-per-second",
            "NET_Upload": "kilobytes-per-second",
        }

        for nombre in (
            "RAM_Temperature1", "RAM_Temperature2",
            "RAM_Temperature3", "RAM_Temperature4"
        ):
            unidades[nombre] = "degrees-celsius"

        for nombre in (
            "SSD_Usage1", "SSD_Usage2",
            "SSD_Used1", "SSD_Used2",
            "SSD_Total1", "SSD_Total2"
        ):
            unidades[nombre] = (
                "percent" if "Usage" in nombre else "no-units"
            )

        self.estado.emit("Conectado en LOCAL")

        while not self.detener.is_set():

            datos = self.monitor.leer_datos()
            #print("LECTURA LOCAL RECIBIDA:", datetime.now())
            valores = {}

            for nombre, valor in datos.items():

                if nombre in unidades:
                    objeto = "analog-value"
                    unidad = unidades[nombre]
                else:
                    objeto = "characterstring-value"
                    unidad = "-"

                valores[nombre] = {
                    "objeto": objeto,
                    "valor": valor,
                    "unidad": unidad
                }

            ahora = datetime.now()

            valores["DATE"] = {
                "valor": ahora.strftime("%Y-%m-%d")
            }

            valores["TIME"] = {
                "valor": ahora.strftime("%H:%M:%S")
            }

            self.datos_recibidos.emit(valores)

            self.detener.wait(2)
            #print("REPITIENDO LECTURA LOCAL")

    def parar(self):
        self.detener.set()

#ventana hmi
class Ventana(QMainWindow):

    #-------------------------------------------------------------------------------

    def __init__(self):
        super().__init__()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.escalador = EscaladorHMI(self)

        #para que le texto largo corra
        self.textos_desplazamiento = {}
        self.timers_texto = {}

        #---------------------------------------------------------------------------
        # Colores de los gauges
        self.ui.cpuGauge.setColor("#00BCEB")   # Celeste
        self.ui.gpuGauge.setColor("#A96AD9")   # Violeta
        self.ui.ramGauge.setColor("#00E879")   # Verde
        self.ui.ssdGauge_1.setColor("#FFAA18") # Naranja
        self.ui.ssdGauge_2.setColor("#FFAA18") # Naranja
        self.ui.netGraphic.setColors("#00BCEB", "#FFAA18") # Celeste - Naranja

        #---------------------------------------------------------------------------
        #abro ventana Ui_Opciones_wnd
        self.ventana_opciones = QWidget()
        #siempre por delante
        self.ventana_opciones.setWindowFlag(
            Qt.WindowType.WindowStaysOnTopHint,
            True
        )

        self.ui_opciones = Ui_Opciones_wnd()
        self.ui_opciones.setupUi(self.ventana_opciones)

        self.ui.btnOpciones.clicked.connect(self.abrir_opciones)
        self.ui_opciones.btnCerrar.clicked.connect(self.ventana_opciones.close)
        self.ui_opciones.btnConectar.clicked.connect(self.conectar_bacnet)

        #---------------------------------------------------------------------------
        # Ventana auxiliar
        # Guardar y recuperar configuración
        self.config = QSettings("MonitorSistema", "HMI")
        #ventana
        self.ventana_auxiliar = QWidget()
        self.ui_aux = Ui_AuxScreen()
        self.ui_aux.setupUi(self.ventana_auxiliar)

        # Navegación de páginas auxiliares
        self.ui_aux.btnSiguiente.clicked.connect(self.pagina_siguiente)
        self.ui_aux.btnAnterior.clicked.connect(self.pagina_anterior)

        #ventana auxiliar - escalar
        self.escalador.registrar_ventana_auxiliar(
            self.ventana_auxiliar,
            self.ui_aux
        )

        #conectar botón
        self.ui_opciones.btnAuxiliar.clicked.connect(
            self.abrir_ventana_auxiliar
        )

        # Guardar última página auxiliar seleccionada
        self.ui_aux.auxPages.currentChanged.connect(
            self.guardar_pagina_auxiliar
        )

        #---------------------------------------------------------------------------
        #EscaladorHMI
        #self.ui_opciones.escalaHMI.currentTextChanged.connect( #selector
        #self.cambiar_escala
        self.ui_opciones.sliderEscala.valueChanged.connect(     #slider
            lambda valor: self.cambiar_escala(f"{valor}%")      #slider int to %
            )


        #local y remoto bacnet
        self.ui_opciones.btnOrigen.clicked.connect(self.cambiar_origen)

        #---------------------------------------------------------------------------

        # Recuperar último escalado
        #escala_guardada = self.config.value("escala_hmi", "100%")
        #indice = self.ui_opciones.escalaHMI.findText(escala_guardada)

        #if indice >= 0:
        #    self.ui_opciones.escalaHMI.setCurrentIndex(indice)
        #    self.escalador.aplicar(escala_guardada)
        # Recuperar último escalado

        escala_guardada = self.config.value("escala_hmi", "100%")
        valor_escala = int(escala_guardada.replace("%", ""))

        self.ui_opciones.sliderEscala.blockSignals(True)
        self.ui_opciones.sliderEscala.setValue(valor_escala)
        self.ui_opciones.sliderEscala.blockSignals(False)

        self.escalador.aplicar(escala_guardada)

        ip_guardada = self.config.value("ultima_ip", "127.0.0.1:47808")
        self.ui_opciones.ipServidor.setText(ip_guardada)

        # Recuperar último origen seleccionado
        origen_bacnet = self.config.value("origen_bacnet", False, type=bool)

        self.ui_opciones.btnOrigen.setChecked(origen_bacnet)
        if origen_bacnet:
            self.ui_opciones.localRemote.setText("BACnet")
            self.ui_opciones.localRemote.setStyleSheet("color: #A96AD9;")
        else:
            self.ui_opciones.localRemote.setText("LOCAL")
            self.ui_opciones.localRemote.setStyleSheet("color: #00E879;")

        self.lector = None

        # Recuperar última página auxiliar
        pagina_guardada = self.config.value("auxiliar_pagina", "cpuPage")

        pagina = self.ventana_auxiliar.findChild(QWidget, pagina_guardada)

        if pagina:
            self.ui_aux.auxPages.setCurrentWidget(pagina)

        #---------------------------------------------------------------------------
        # Detectar pérdida de conexión
        self.estado_anterior = False

        self.timer_comunicacion = QTimer(self)
        self.timer_comunicacion.setInterval(6000)
        self.timer_comunicacion.timeout.connect(
            lambda: self.actualizar_estado("NO CONECTADO")
        )

        # Conectar automáticamente usando la última IP guardada
        QTimer.singleShot(
            0,
            self.conectar_bacnet if origen_bacnet else self.conectar_local
        )

    #-------------------------------------------------------------------------------

    #abrir Opciones
    def abrir_opciones(self):
        self.ventana_opciones.show()

    #escalar texto
    def cambiar_escala(self, texto):
        self.escalador.aplicar(texto)
        self.config.setValue("escala_hmi", texto)

    #escalar ventana auxiliar
    def cambiar_escala(self, texto):
        self.escalador.aplicar(texto)
        self.posicionar_auxiliar()
        self.config.setValue("escala_hmi", texto)

    #-------------------------------------------------------------------------------
    #
    #ventana auxiliar
    def posicionar_auxiliar(self):
        x = self.x() + self.width()
        y = self.y()
        self.ventana_auxiliar.move(x, y)

    # Abrir ventana auxiliar
    def abrir_ventana_auxiliar(self):
        self.posicionar_auxiliar()
        self.ventana_auxiliar.show()
        self.actualizar_estado_auxiliar()

    #acompañar movimiento
    def moveEvent(self, event):
        super().moveEvent(event)

        if hasattr(self, "ventana_auxiliar"):
            if self.ventana_auxiliar.isVisible():
                self.posicionar_auxiliar()

    #almacenar estado de ventana auxiliar
    def guardar_pagina_auxiliar(self, indice):
        pagina = self.ui_aux.auxPages.widget(indice)
        self.config.setValue("auxiliar_pagina", pagina.objectName())

    def actualizar_estado_auxiliar(self):
        self.config.setValue(
            "auxiliar_abierta",
            self.ventana_auxiliar.isVisible()
        )

    def cerrar_ventana_auxiliar(self):
        self.ventana_auxiliar.close()
        self.actualizar_estado_auxiliar()

    def pagina_siguiente(self):
        paginas = self.ui_aux.auxPages
        siguiente = (paginas.currentIndex() + 1) % paginas.count()

        if self.cantidad_discos <= 3:
            if paginas.widget(siguiente).objectName() == "ssdPage_2":
                siguiente = (siguiente + 1) % paginas.count()

        paginas.setCurrentIndex(siguiente)


    def pagina_anterior(self):
        paginas = self.ui_aux.auxPages
        anterior = (paginas.currentIndex() - 1) % paginas.count()

        if self.cantidad_discos <= 3:
            if paginas.widget(anterior).objectName() == "ssdPage_2":
                anterior = (anterior - 1) % paginas.count()

        paginas.setCurrentIndex(anterior)

#-------------------------------------------------------------------------------

    # Para saltar la página de discos
    def pagina_siguiente(self):
        paginas = self.ui_aux.auxPages
        siguiente = (paginas.currentIndex() + 1) % paginas.count()

        if self.cantidad_discos <= 3:
            if paginas.widget(siguiente).objectName() == "ssdPage_2":
                siguiente = (siguiente + 1) % paginas.count()

        paginas.setCurrentIndex(siguiente)


    def pagina_anterior(self):
        paginas = self.ui_aux.auxPages
        anterior = (paginas.currentIndex() - 1) % paginas.count()

        if self.cantidad_discos <= 3:
            if paginas.widget(anterior).objectName() == "ssdPage_2":
                anterior = (anterior - 1) % paginas.count()

        paginas.setCurrentIndex(anterior)

    #-------------------------------------------------------------------------------

    def conectar_bacnet(self):

        #ip = self.ui.ipServidor.text().strip()
        ip = self.ui_opciones.ipServidor.text().strip() #para que corra desde mi otra pantalla opciones

        if not ip:
            print("Ingresá una dirección IP")
            return

        self.config.setValue("ultima_ip", ip)

        #Detiene contador de detección de pérdida de conexión
        self.timer_comunicacion.stop()
        self.actualizar_estado("NO CONECTADO")

        if self.lector and self.lector.isRunning():
            self.lector.parar()
            self.lector.wait()

        self.lector = LectorBACnet(ip)

        self.lector.datos_recibidos.connect(
            self.actualizar_hmi
        )

        #estado de conexión
        #self.lector.estado.connect(print)
        self.lector.datos_recibidos.connect(self.actualizar_hmi)
        self.lector.estado.connect(self.actualizar_estado)
        self.lector.finished.connect(self.reintentar_conexion)
        self.lector.start()

    #-------------------------------------------------------------------------------

    def detener_lector(self):

        self.timer_comunicacion.stop()

        if self.lector and self.lector.isRunning():
            self.lector.parar()
            self.lector.wait()

        self.lector = None
        self.cantidad_discos = 0

    #-------------------------------------------------------------------------------

    def conectar_local(self):
        #print("1 - Entrando a LOCAL")
        self.detener_lector()
        #print("2 - Lector anterior detenido")
        self.actualizar_estado("NO CONECTADO")

        self.lector = LectorLocal()
        self.lector.datos_recibidos.connect(self.actualizar_hmi)
        self.lector.estado.connect(self.actualizar_estado)
        #print("3 - Iniciando lector LOCAL")

        self.lector.start()

    #-------------------------------------------------------------------------------

    #boton de origen local y bacnet
    def cambiar_origen(self, marcado):

        self.config.setValue("origen_bacnet", marcado)

        if marcado:
            self.ui_opciones.localRemote.setText("BACnet")
            self.ui_opciones.localRemote.setStyleSheet("color:#A96AD9;")
            self.conectar_bacnet()

        else:
            self.ui_opciones.localRemote.setText("LOCAL")
            #self.ui_opciones.localRemote.setStyleSheet("color:#00BCEB")
            self.ui_opciones.localRemote.setStyleSheet("color:#00E879;")
            self.conectar_local()

    #-------------------------------------------------------------------------------

    #reconectar bacnet
    def reintentar_conexion(self):
        if self.ui_opciones.btnOrigen.isChecked():
            print("Reintentando conexión BACnet...")
            #QTimer.singleShot(5000, self.conectar_bacnet)
            QTimer.singleShot(5000, self.reintentar_si_bacnet)

    #-------------------------------------------------------------------------------

    def actualizar_estado(self, estado):

        if estado.startswith("Conectado"):
            #para reconectar - prueba
            estado_actual = estado.startswith("Conectado")
            if estado_actual != self.estado_anterior:
                self.estado_anterior = estado_actual

            #colorear y modificar texto verde
            self.ui.estado.setText("CONECTADO")
            self.ui.estado.setStyleSheet("""
                background-color: #123B2D;
                color: #00E879;
                border: 2px solid #00E879;
                border-radius: 10px;
                font-weight: bold;
            """)
            #colorear led verde
            self.ui.ledEstado.setStyleSheet("""
                color: #00E879;
            """)

        else:
            #colorear y modificar texto rojo
            self.ui.estado.setText("NO CONECTADO")
            self.ui.estado.setStyleSheet("""
                background-color: #401C25;
                color: #FF4545;
                border: 2px solid #FF4545;
                border-radius: 10px;
                font-weight: bold;
            """)
            #colorear led rojo
            self.ui.ledEstado.setStyleSheet("""
                color: #FF4545;
            """)

    #-------------------------------------------------------------------------------

    #para desplazar texto largo
    # Iniciar desplazamiento
    def iniciar_desplazamiento(self, label, texto):

        if label not in self.timers_texto:
            self.textos_desplazamiento[label] = {
                "texto": "",
                "pos": 0
            }

            timer = QTimer(self)
            timer.setInterval(240) #duración de cada letra
            timer.timeout.connect(
                lambda l=label: self.mover_texto(l)
            )

            self.timers_texto[label] = timer

        datos = self.textos_desplazamiento[label]

        if datos["texto"] != texto:
            datos["texto"] = "  " + texto + "     "
            #datos["pos"] = 0 #apagar para que no reinicie

        self.timers_texto[label].start()

    #-------------------------------------------------------------------------------

    # Mover texto de derecha a izquierda
    # Desplazamiento por caracteres, como en Arduino
    def mover_texto(self, label):

        datos = self.textos_desplazamiento[label]
        texto = datos["texto"]

        fuente = label.fontMetrics()
        ancho = label.width() - 8

        pos = datos["pos"]
        visible = ""

        for caracter in texto[pos:]:
            if fuente.horizontalAdvance(visible + caracter) > ancho:
                break
            visible += caracter

        label.setText(visible)

        datos["pos"] += 1

        #if datos["pos"] >= len(texto):
        if datos["pos"] >= 16: #caractgeres a mostrar
            datos["pos"] = 0

    #-------------------------------------------------------------------------------

    #Unidades
    def obtener_simbolo_unidad(self, nombre, unidad):

        # Unidades que BACnet informa como no-units,
        # pero que nuestro servidor expresa en GB.
        if nombre in (
            "RAM_Used", "RAM_Total",
            "SSD_Used1", "SSD_Used2",
            "SSD_Total1", "SSD_Total2"
        ):
            return "GB"

        unidades = {
            "degrees-celsius": "°C",
            "megahertz": "MHz",
            "percent": "%",
            "milliseconds": "ms",
            "kilobytes-per-second": "KB/s",
            "no-units": "",
            "revolutions-per-minute": "RPM"
        }

        return unidades.get(unidad, unidad)

    #-------------------------------------------------------------------------------------
    #Actualizar logo
    def actualizar_logo_cpu(self, nombre_cpu):

        nombre = nombre_cpu.lower()

        if "ryzen" in nombre:
            logo = ":/iconos/SVG/ryzen_white.svg"
        elif "amd" in nombre:
            logo = ":/iconos/SVG/amd_white.svg"
        elif "intel" in nombre or "celeron" in nombre:
            logo = ":/iconos/SVG/intel_blue.svg"
        else:
            return

        self.ui_aux.cpuLogo.setPixmap(QPixmap(logo))
        self.ui_aux.cpuLogo.setScaledContents(True)

    #-------------------------------------------------------------------------------------

    #actualizar hmi
    def actualizar_hmi(self, data):
        # Actualizar cantidad de discos detectados
        if "Discos_Cantidad" in data:
            self.cantidad_discos = int(data["Discos_Cantidad"]["valor"])
        #print("HMI RECIBE CPU:", data["CPU_Usage"]["valor"])
        #Pone en marcha contador de detección pérdida de conexión
        self.timer_comunicacion.start()
        self.actualizar_estado("Conectado")

    #-------------------------------------------------------------------------------------
    #PANTALLA PRINCIPAL

        #CPU
        self.ui.cpuPerc_2.setValue( #barra
            int(data["CPU_Usage"]["valor"])
        )

        self.ui.cpuFrec_2.display(  #LCD
            round(data["CPU_Frequency"]["valor"],0)
        )
        self.ui.cpuGauge.setValue(  #GAUGE
            int(data["CPU_Usage"]["valor"])
        )

        self.ui.cpuTemp_2.display(
            round(data["CPU_Temperature"]["valor"],1)
        )
        self.ui.cpuFan.display(
            int(data["CPU_Fan"]["valor"])
        )

        #-------------------------------------------------------------------------------
        #GPU
        #self.ui.gpuPerc_2.setValue(  #barra
        #    int(data["GPU_Usage"]["valor"])
        #)

        self.ui.gpuFrec_2.display(  #LCD
            round(data["GPU_Frequency"]["valor"],0)
        )

        self.ui.gpuGauge.setValue(  #GAUGE
            int(data["GPU_Usage"]["valor"])
        )

        self.ui.gpuTemp_2.display(
            round(data["GPU_Temperature"]["valor"],1)
        )

        self.ui.gpuVram_2.setValue(
            int(data["GPU_VRAM"]["valor"])
        )

        self.ui.gpuVram_2.setValue(
            int(data["GPU_VRAM"]["valor"])
        )
        self.ui.gpuFan.display(
            int(data["GPU_Fan"]["valor"])
        )


        #-------------------------------------------------------------------------------

        #RAM-Temp
        self.ui.ramTemp_1.display(
            round(data["RAM_Temperature1"]["valor"],1)
        )
        self.ui.ramTemp_2.display(
            round(data["RAM_Temperature2"]["valor"],1)
        )
        self.ui.ramTemp_3.display(
            round(data["RAM_Temperature3"]["valor"],1)
        )
        self.ui.ramTemp_4.display(
            round(data["RAM_Temperature4"]["valor"],1)
        )

        #-------------------------------------------------------------------------------

        #RAM-Usage
        self.ui.ramGauge.setValue(   #GAUGE
            int(data["RAM_Usage"]["valor"])
        )
        self.ui.ramUsed.display(
            round(data["RAM_Used"]["valor"],1)
        )
        self.ui.ramTotal.display(
            round(data["RAM_Total"]["valor"],1)
        )

        #-------------------------------------------------------------------------------

        #SSD1
        #self.ui.ssdUsage1.display(
        self.ui.ssdGauge_1.setValue(
            int(data["SSD_Usage1"]["valor"])
        )
        self.ui.ssdUsed1.display(
            round(data["SSD_Used1"]["valor"],1)
        )
        self.ui.ssdTotal1.display(
            round(data["SSD_Total1"]["valor"],1)
        )

        #-------------------------------------------------------------------------------

        #SSD2
        #self.ui.ssdUsage1.display(
        self.ui.ssdGauge_2.setValue(
            int(data["SSD_Usage2"]["valor"])
        )
        self.ui.ssdUsed2.display(
            round(data["SSD_Used2"]["valor"],1)
        )
        self.ui.ssdTotal2.display(
            round(data["SSD_Total2"]["valor"],1)
        )

        #-------------------------------------------------------------------------------

        #NET
        self.ui.netPing.display(
            round(data["NET_Ping"]["valor"],1)
        )
        self.ui.netDownload.display(
            round(data["NET_Download"]["valor"],1)
        )
        self.ui.netUpload.display(
            round(data["NET_Upload"]["valor"],1)
        )

        self.ui.netGraphic.setValues(
            data["NET_Download"]["valor"],
            data["NET_Upload"]["valor"]
        )

        #-------------------------------------------------------------------------------

        # UNIDADES
        self.ui.cpuFrec_unit.setText(self.obtener_simbolo_unidad("CPU_Frequency", data["CPU_Frequency"]["unidad"]))
        self.ui.cpuTemp_unit.setText(self.obtener_simbolo_unidad("CPU_Temperature", data["CPU_Temperature"]["unidad"]))

        self.ui.gpuFrec_unit.setText(self.obtener_simbolo_unidad("GPU_Frequency", data["GPU_Frequency"]["unidad"]))
        self.ui.gpuTemp_unit.setText(self.obtener_simbolo_unidad("GPU_Temperature", data["GPU_Temperature"]["unidad"]))

        self.ui.ramTemp1_unit.setText(self.obtener_simbolo_unidad("RAM_Temperature1", data["RAM_Temperature1"]["unidad"]))
        self.ui.ramTemp2_unit.setText(self.obtener_simbolo_unidad("RAM_Temperature2", data["RAM_Temperature2"]["unidad"]))
        self.ui.ramTemp3_unit.setText(self.obtener_simbolo_unidad("RAM_Temperature3", data["RAM_Temperature3"]["unidad"]))
        self.ui.ramTemp4_unit.setText(self.obtener_simbolo_unidad("RAM_Temperature4", data["RAM_Temperature4"]["unidad"]))

        self.ui.ramUsed_unit.setText(self.obtener_simbolo_unidad("RAM_Used", data["RAM_Used"]["unidad"]))
        self.ui.ramTotal_unit.setText(self.obtener_simbolo_unidad("RAM_Total", data["RAM_Total"]["unidad"]))

        self.ui.diskUsed1_unit.setText(self.obtener_simbolo_unidad("SSD_Used1", data["SSD_Used1"]["unidad"]))
        self.ui.diskUsed2_unit.setText(self.obtener_simbolo_unidad("SSD_Used2", data["SSD_Used2"]["unidad"]))
        self.ui.diskTotal1_unit.setText(self.obtener_simbolo_unidad("SSD_Total1", data["SSD_Total1"]["unidad"]))
        self.ui.diskTotal2_unit.setText(self.obtener_simbolo_unidad("SSD_Total2", data["SSD_Total2"]["unidad"]))

        self.ui.netPing_unit.setText(self.obtener_simbolo_unidad("NET_Ping", data["NET_Ping"]["unidad"]))
        self.ui.netDownload_unit.setText(self.obtener_simbolo_unidad("NET_Download", data["NET_Download"]["unidad"]))
        self.ui.netUpload_unit.setText(self.obtener_simbolo_unidad("NET_Upload", data["NET_Upload"]["unidad"]))

        #-------------------------------------------------------------------------------

        # FECHA Y HORA BACnet
        #self.ui.lblFecha.setText(data["DATE"]["valor"])
        #self.ui.lblHora.setText(data["TIME"]["valor"])
        fecha = str(data["DATE"]["valor"])
        self.ui.date.display(fecha[:10])

        hora = str(data["TIME"]["valor"])
        self.ui.time.display(hora[:5])

        #nombres del hardware
        #Discos
        self.ui.ssd1_Name.setText(str(data["SSD1_Name"]["valor"]))
        self.ui.ssd2_Name.setText(str(data["SSD2_Name"]["valor"]))
        #CPU y GPU
        #self.ui.CPU_Name.setText(str(data["CPU_Name"]["valor"]))
        #self.ui.GPU_Name.setText(str(data["GPU_Name"]["valor"]))

        #nombres del hardware - rotando
        self.iniciar_desplazamiento(
            self.ui.CPU_Name,
            str(data["CPU_Name"]["valor"])
        )

        self.iniciar_desplazamiento(
            self.ui.GPU_Name,
            str(data["GPU_Name"]["valor"])
        )

        #-------------------------------------------------------------------------------

        # Nombres de los módulos RAM
        self.iniciar_desplazamiento(
            self.ui.ramBank1_name,
            str(data["RAM_Module1_Name"]["valor"])
        )

        self.iniciar_desplazamiento(
            self.ui.ramBank2_name,
            str(data["RAM_Module2_Name"]["valor"])
        )

        self.iniciar_desplazamiento(
            self.ui.ramBank3_name,
            str(data["RAM_Module3_Name"]["valor"])
        )

        self.iniciar_desplazamiento(
            self.ui.ramBank4_name,
            str(data["RAM_Module4_Name"]["valor"])
        )

        #-------------------------------------------------------------------------------
    #-------------------------------------------------------------------------------------
        #PANTALLA AUXILIAR

        #Nombre de CPU
        #self.ui_aux.CPU_Name.setText(str(data["CPU_Name"]["valor"]))
        self.actualizar_logo_cpu(
            str(data["CPU_Name"]["valor"])
        )

        #nombres del hardware CPU - rotando
        self.iniciar_desplazamiento(
            self.ui_aux.CPU_Name,
            str(data["CPU_Name"]["valor"])
        )

        #Contador de cores y threads
        self.ui_aux.CPU_Cores.setText(
            f'{data["CPU_Cores"]["valor"]} Cores'
        )
        self.ui_aux.CPU_Hilos.setText(
            f'{data["CPU_Threads"]["valor"]} Threads'
        )

        # Mostrar solamente los cores disponibles
        cantidad_cores = int(data["CPU_Cores"]["valor"])

        for i in range(1, 9):
            frame = getattr(self.ui_aux, f"coreFrame_{i}")
            frame.setVisible(i <= cantidad_cores)

        #Cores-Frec
        if "CPU_Core_Frequency1" in data:
            self.ui_aux.coreFrec_1.setText(
                f'{data["CPU_Core_Frequency1"]["valor"]:.0f} MHz'
            )
        if "CPU_Core_Frequency2" in data:
            self.ui_aux.coreFrec_2.setText(
                f'{data["CPU_Core_Frequency2"]["valor"]:.0f} MHz'
            )
        if "CPU_Core_Frequency3" in data:
            self.ui_aux.coreFrec_3.setText(
                f'{data["CPU_Core_Frequency3"]["valor"]:.0f} MHz'
            )
        if "CPU_Core_Frequency4" in data:
            self.ui_aux.coreFrec_4.setText(
                f'{data["CPU_Core_Frequency4"]["valor"]:.0f} MHz'
            )
        if "CPU_Core_Frequency5" in data:
            self.ui_aux.coreFrec_5.setText(
                f'{data["CPU_Core_Frequency5"]["valor"]:.0f} MHz'
            )
        if "CPU_Core_Frequency6" in data:
            self.ui_aux.coreFrec_6.setText(
                f'{data["CPU_Core_Frequency6"]["valor"]:.0f} MHz'
            )
        if "CPU_Core_Frequency7" in data:
            self.ui_aux.coreFrec_7.setText(
                f'{data["CPU_Core_Frequency7"]["valor"]:.0f} MHz'
            )
        if "CPU_Core_Frequency8" in data:
            self.ui_aux.coreFrec_8.setText(
                f'{data["CPU_Core_Frequency8"]["valor"]:.0f} MHz'
            )

        #Cores-Temps
        #por ahora las leo por la frecuencia, si hay nucleo clono la temperatura
        if "CPU_Core_Frequency1" in data:
            self.ui_aux.coreTemp_1.setText(
                f'{data["CPU_Temperature"]["valor"]:.1f}°C'
        )
        if "CPU_Core_Frequency2" in data:
            self.ui_aux.coreTemp_2.setText(
                f'{data["CPU_Temperature"]["valor"]:.1f}°C'
            )
        if "CPU_Core_Frequency3" in data:
            self.ui_aux.coreTemp_3.setText(
                f'{data["CPU_Temperature"]["valor"]:.1f}°C'
            )
        if "CPU_Core_Frequency4" in data:
            self.ui_aux.coreTemp_4.setText(
                f'{data["CPU_Temperature"]["valor"]:.1f}°C'
            )
        if "CPU_Core_Frequency5" in data:
            self.ui_aux.coreTemp_5.setText(
                f'{data["CPU_Temperature"]["valor"]:.1f}°C'
            )
        if "CPU_Core_Frequency6" in data:
            self.ui_aux.coreTemp_6.setText(
                f'{data["CPU_Temperature"]["valor"]:.1f}°C'
            )
        if "CPU_Core_Frequency7" in data:
            self.ui_aux.coreTemp_7.setText(
                f'{data["CPU_Temperature"]["valor"]:.1f}°C'
            )
        if "CPU_Core_Frequency8" in data:
            self.ui_aux.coreTemp_8.setText(
                f'{data["CPU_Temperature"]["valor"]:.1f}°C'
            )
        # Cores - Usage
        if "CPU_Core_Usage1" in data:
            self.ui_aux.coreUsage_1.setValue(
                int(data["CPU_Core_Usage1"]["valor"])
            )
        if "CPU_Core_Usage2" in data:
            self.ui_aux.coreUsage_2.setValue(
                int(data["CPU_Core_Usage2"]["valor"])
            )
        if "CPU_Core_Usage3" in data:
            self.ui_aux.coreUsage_3.setValue(
                int(data["CPU_Core_Usage3"]["valor"])
            )
        if "CPU_Core_Usage4" in data:
            self.ui_aux.coreUsage_4.setValue(
                int(data["CPU_Core_Usage4"]["valor"])
            )
        if "CPU_Core_Usage5" in data:
            self.ui_aux.coreUsage_5.setValue(
                int(data["CPU_Core_Usage5"]["valor"])
            )
        if "CPU_Core_Usage6" in data:
            self.ui_aux.coreUsage_6.setValue(
                int(data["CPU_Core_Usage6"]["valor"])
            )
        if "CPU_Core_Usage7" in data:
            self.ui_aux.coreUsage_7.setValue(
                int(data["CPU_Core_Usage7"]["valor"])
            )
        if "CPU_Core_Usage8" in data:
            self.ui_aux.coreUsage_8.setValue(
                    int(data["CPU_Core_Usage8"]["valor"])
            )

        #-------------------------------------------------------------------------------
        #SSD Names
        #-------------------------------------------------------------------------------

        # DISCOS FISICOS
        discos = data["Discos_Lista"]["valor"]

        for i in range(1, 7):
            frame = getattr(self.ui_aux, f"ssdFrame_{i}", None)

            if frame:
                frame.setVisible(i <= len(discos))

        for i, disco in enumerate(discos[:6], start=1):

            nombre = getattr(self.ui_aux, f"ssdName_{i}", None)
            if nombre:
                nombre.setText(f"{disco['modelo']} - {disco['capacidad']}")

            tipo = getattr(self.ui_aux, f"ssdType_{i}", None)
            if tipo:
                tipo.setText(disco["tipo"])

           # Porcentaje de uso
            barra = getattr(self.ui_aux, f"ssdUsage_{i}", None)
            dato_uso = data.get(f"SSD_Physical_Usage{i}")
            porcentaje = dato_uso["valor"] if dato_uso else None

            if barra:
                if porcentaje is not None:
                    barra.setValue(int(porcentaje))
                    barra.setFormat("%p%")
                else:
                    barra.setValue(0)
                    barra.setFormat("N/D")

        #SSD bar
        self.ui_aux.ssdUsage_1.setValue(
            int(data["SSD_Usage1"]["valor"])
        )

        self.ui_aux.discosCantidad.setText(
            f"{data['Discos_Cantidad']['valor']} discos detectados"
        )
        self.ui_aux.discosCantidad_2.setText(
            f"{data['Discos_Cantidad']['valor']} discos detectados"
        )




    #-------------------------------------------------------------------------------

    def reintentar_si_bacnet(self):
        if self.ui_opciones.btnOrigen.isChecked():
            self.conectar_bacnet()

        #-------------------------------------------------------------------------------

    def closeEvent(self, event):

        if self.lector and self.lector.isRunning():
            self.lector.parar()
            self.lector.wait()

        event.accept()

#-------------------------------------------------------------------------------


app = QApplication(sys.argv)

ventana = Ventana()
ventana.show()

sys.exit(app.exec())
