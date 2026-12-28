import psutil
import subprocess
import re
import time


class RedMonitor:

    def __init__(self):
        self.net_anterior = psutil.net_io_counters()
        self.tiempo_anterior = time.time()

    def leer_datos(self):

        # Ping
        resultado = subprocess.run(
            ["ping", "-c", "1", "-W", "1", "8.8.8.8"],
            capture_output=True,
            text=True
        )

        net_ping = 0.0

        if resultado.returncode == 0:
            coincidencia = re.search(
                r"time[=<]([\d.]+)", resultado.stdout
            )

            if coincidencia:
                net_ping = float(coincidencia.group(1))

        # Velocidad de red
        net_actual = psutil.net_io_counters()
        tiempo_actual = time.time()

        dt = tiempo_actual - self.tiempo_anterior

        net_download = (
            (net_actual.bytes_recv - self.net_anterior.bytes_recv)
            / 1024 / dt
        )

        net_upload = (
            (net_actual.bytes_sent - self.net_anterior.bytes_sent)
            / 1024 / dt
        )

        self.net_anterior = net_actual
        self.tiempo_anterior = tiempo_actual

        return {
            "NET_Ping": net_ping,
            "NET_Download": net_download,
            "NET_Upload": net_upload
        }
