#CLIENTE por Ing. Mario Caraballo
import sys
import asyncio
import threading

from PySide6.QtWidgets import QApplication, QMainWindow, QWidget
from PySide6.QtCore import QThread, Signal, QTimer, QSettings

from ui_HMI_pcMonitor import Ui_MainWindow
from ui_OptionScreen import Ui_Opciones_wnd
from pc_bacnet_hw_monitor_read import BACnetReader

from PySide6.QtCore import QTimer #para detectar pérdida de comunicación
from bacpypes3.apdu import AbortPDU #para recenectar al perder comunicación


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


class Ventana(QMainWindow):


    def __init__(self):
        super().__init__()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        #para que le texto largo corra
        self.textos_desplazamiento = {}
        self.timers_texto = {}

        # Colores de los gauges
        self.ui.cpuGauge.setColor("#00BCEB")   # Celeste
        self.ui.gpuGauge.setColor("#A96AD9")   # Violeta
        self.ui.ramGauge.setColor("#00E879")   # Verde
        self.ui.ssdGauge_1.setColor("#FFAA18") # Naranja
        self.ui.ssdGauge_2.setColor("#FFAA18") # Naranja
        self.ui.netGraphic.setColors("#00BCEB", "#FFAA18") # Celeste - Naranja

        #abro ventana Ui_Opciones_wnd
        self.ventana_opciones = QWidget()
        self.ui_opciones = Ui_Opciones_wnd()
        self.ui_opciones.setupUi(self.ventana_opciones)

        self.ui.btnOpciones.clicked.connect(self.abrir_opciones)
        self.ui_opciones.btnCerrar.clicked.connect(self.ventana_opciones.close)
        self.ui_opciones.btnConectar.clicked.connect(self.conectar_bacnet)

        # Guardar y recuperar configuración
        self.config = QSettings("MonitorSistema", "HMI")
        ip_guardada = self.config.value("ultima_ip", "127.0.0.1:47808")
        #ip_guardada = self.config.value("ultima_ip", "127.0.0.1")
        self.ui_opciones.ipServidor.setText(ip_guardada)

        self.lector = None
        #Detectar pérdida de conexión
        self.estado_anterior = False #para reconectar - prueba de desconexión
        self.timer_comunicacion = QTimer(self)
        self.timer_comunicacion.setInterval(6000)
        self.timer_comunicacion.timeout.connect(
            lambda: self.actualizar_estado("NO CONECTADO")
        )

        # Conectar automáticamente usando la última IP guardada
        QTimer.singleShot(0, self.conectar_bacnet)

    #abrir Opciones
    def abrir_opciones(self):
        self.ventana_opciones.show()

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

    def reintentar_conexion(self):
        print("Reintentando conexión BACnet...")
        QTimer.singleShot(5000, self.conectar_bacnet)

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

    #para desplazar texto largo
    def iniciar_desplazamiento(self, label, texto):

        if label not in self.timers_texto:
            self.textos_desplazamiento[label] = {
                "texto": "",
                "pos": 0
            }

            timer = QTimer(self)
            timer.setInterval(250) #velocidad de rotar texto
            timer.timeout.connect(
                lambda l=label: self.mover_texto(l)
            )

            self.timers_texto[label] = timer

        datos = self.textos_desplazamiento[label]

        if datos["texto"] != texto:
            datos["texto"] = texto + "     "
            datos["pos"] = 0

        self.timers_texto[label].start()

    def mover_texto(self, label):

        datos = self.textos_desplazamiento[label]
        texto = datos["texto"]

        ancho = label.width() - 8
        fuente = label.fontMetrics()

        desplazado = texto[datos["pos"]:] + texto[:datos["pos"]]

        visible = ""

        for caracter in desplazado:
            if fuente.horizontalAdvance(visible + caracter) > ancho:
                break
            visible += caracter

        label.setText(visible)

        datos["pos"] = (datos["pos"] + 1) % len(texto)


    def actualizar_hmi(self, data):

        #Pone en marcha contador de detección pérdida de conexión
        self.timer_comunicacion.start()
        self.actualizar_estado("Conectado")

        #datos para bacnet ---------------------------------------------------------------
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

    def closeEvent(self, event):

        if self.lector and self.lector.isRunning():
            self.lector.parar()
            self.lector.wait()

        event.accept()


app = QApplication(sys.argv)

ventana = Ventana()
ventana.show()

sys.exit(app.exec())
