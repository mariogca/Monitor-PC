import psutil #lectura de variables cpu
from pathlib import Path #lectura cores y temps


class CPUMonitor:

    def obtener_nombre_cpu(self):

        with open("/proc/cpuinfo", "r") as archivo:
            cpu_info = archivo.read()

        nombre = next(
            (linea.split(":", 1)[1].strip()
             for linea in cpu_info.splitlines()
             if linea.startswith("model name")),
            None
        )

        if not nombre:
            nombre = next(
                (linea.split(":", 1)[1].strip()
                 for linea in cpu_info.splitlines()
                 if linea.startswith("Hardware")),
                "CPU no identificada"
            )

        return nombre

    #-------------------------------------------------------------------

    def obtener_nucleos(self):

        cores = psutil.cpu_count(logical=False) or 0
        threads = psutil.cpu_count(logical=True) or 0

        return {
            "CPU_Cores": cores,
            "CPU_Threads": threads
        }

    #-------------------------------------------------------------------

    def obtener_frecuencias_cores(self):

        frecuencias = {}

        for cpu in sorted(Path("/sys/devices/system/cpu").glob("cpu[0-9]*")):

            topology = cpu / "topology"

            try:
                core_id = int((topology / "core_id").read_text().strip())
                package_id = int((topology / "physical_package_id").read_text().strip())

                clave = (package_id, core_id)

                if clave in frecuencias:
                    continue

                ruta = cpu / "cpufreq/scaling_cur_freq"

                if ruta.exists():
                    mhz = int(ruta.read_text().strip()) / 1000
                    frecuencias[clave] = round(mhz, 0)

            except (OSError, ValueError):
                continue

        return {
            f"CPU_Core_Frequency{i + 1}": frecuencia
            for i, frecuencia in enumerate(frecuencias.values())
        }

    #-------------------------------------------------------------------

    def leer_datos(self):

        cpu_usage = psutil.cpu_percent(interval=None)

        freq = psutil.cpu_freq()
        cpu_freq = freq.current if freq else 0

        temps = psutil.sensors_temperatures()
        cpu_temp = 0

        frecuencias_cores = self.obtener_frecuencias_cores()

        for nombre in ["coretemp", "k10temp", "cpu_thermal"]:
            if nombre in temps:
                cpu_temp = temps[nombre][0].current
                break

        nucleos = self.obtener_nucleos()

        frecuencias_cores = self.obtener_frecuencias_cores()

        uso_cores = self.obtener_uso_cores()

        return {
            "CPU_Usage": cpu_usage,
            "CPU_Frequency": cpu_freq,
            "CPU_Temperature": cpu_temp,
            "CPU_Fan": 0,
            "CPU_Cores": nucleos["CPU_Cores"],
            "CPU_Threads": nucleos["CPU_Threads"],
            **frecuencias_cores,
            **uso_cores

            #el último no lleva coma, recordar
        }

    #-------------------------------------------------------------------

    def obtener_uso_cores(self):

        uso_logico = psutil.cpu_percent(interval=None, percpu=True)
        cores = {}

        for cpu in sorted(Path("/sys/devices/system/cpu").glob("cpu[0-9]*")):

            topology = cpu / "topology"

            try:
                cpu_id = int(cpu.name.replace("cpu", ""))
                core_id = int((topology / "core_id").read_text().strip())
                package_id = int((topology / "physical_package_id").read_text().strip())

                clave = (package_id, core_id)

                if cpu_id < len(uso_logico):
                    cores.setdefault(clave, []).append(uso_logico[cpu_id])

            except (OSError, ValueError):
                continue

        return {
            f"CPU_Core_Usage{i + 1}": round(sum(valores) / len(valores), 1)
            for i, valores in enumerate(cores.values())
        }

    #-------------------------------------------------------------------
