
import glob
import os
import time


class GPUIntel:

    def __init__(self):

        self.ruta_gt = "/sys/class/drm/card0/gt/gt0"

        self.uso_anterior = None
        self.tiempo_anterior = None

    def leer_frecuencia(self):

        try:
            with open(f"{self.ruta_gt}/rps_act_freq_mhz") as archivo:
                return float(archivo.read().strip())

        except (OSError, ValueError):
            return 0

    def leer_memoria(self):

        memoria_total = 0

        for ruta in glob.glob("/proc/[0-9]*/fdinfo/*"):

            try:
                with open(ruta) as archivo:
                    contenido = archivo.read()

                if "drm-driver:\ti915" not in contenido:
                    continue

                if "drm-client-id:" not in contenido:
                    continue

                for linea in contenido.splitlines():
                    if linea.startswith("drm-total-system0:"):
                        memoria_total = max(
                            memoria_total,
                            float(linea.split()[1])
                        )

            except (OSError, ValueError):
                continue

        return memoria_total / 1024

    def leer_actividad(self):

        clientes = {}

        for ruta in glob.glob("/proc/[0-9]*/fdinfo/*"):

            try:
                with open(ruta) as archivo:
                    contenido = archivo.read()

                if "drm-driver:\ti915" not in contenido:
                    continue

                cliente = None
                motores = {}

                for linea in contenido.splitlines():

                    if linea.startswith("drm-client-id:"):
                        cliente = linea.split(":", 1)[1].strip()

                    elif linea.startswith("drm-engine-"):
                        partes = linea.split(":", 1)
                        motor = partes[0]
                        valor = int(partes[1].strip().split()[0])
                        motores[motor] = valor

                if cliente is not None:
                    if cliente not in clientes:
                        clientes[cliente] = motores
                    else:
                        for motor, valor in motores.items():
                            clientes[cliente][motor] = max(
                                clientes[cliente].get(motor, 0),
                                valor
                            )

            except (OSError, ValueError, IndexError):
                continue

        actividad = sum(
            motores.get("drm-engine-render", 0)
            for motores in clientes.values()
        )

        return actividad

    def leer_uso(self):

        actividad = self.leer_actividad()
        tiempo_actual = time.monotonic()

        uso = 0

        if self.uso_anterior is not None:

            diferencia_actividad = actividad - self.uso_anterior
            diferencia_tiempo = (
                tiempo_actual - self.tiempo_anterior
            ) * 1_000_000_000

            if diferencia_tiempo > 0 and diferencia_actividad >= 0:
                uso = diferencia_actividad / diferencia_tiempo * 100

        self.uso_anterior = actividad
        self.tiempo_anterior = tiempo_actual

        return min(100, max(0, uso))

    def leer_datos(self):

        return {
            "GPU_Usage": self.leer_uso(),
            "GPU_Frequency": self.leer_frecuencia(),
            "GPU_VRAM": 0,
            "GPU_Temperature": 0,
            "GPU_Memory_Used": self.leer_memoria()
        }
