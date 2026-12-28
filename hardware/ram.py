import psutil
import glob
from pathlib import Path


class RAMMonitor:

    def obtener_modulos_ram(self):

        modulos = {}

        fabricantes = {
            "029E": "Corsair",
            "04CD": "G.Skill",
            "04CB": "ADATA",
            "017A": "Apacer",
            "0198": "HyperX",
        }

        archivos = sorted(
            glob.glob("/sys/bus/i2c/devices/*/eeprom")
        )

        numero = 1

        for ruta in archivos:
            try:
                datos = Path(ruta).read_bytes()

                if len(datos) < 349 or datos[2] != 0x0C:
                    continue

                codigo = datos[320:322].hex().upper()
                fabricante = fabricantes.get(
                    codigo, f"Desconocido ({codigo})"
                )

                modelo = datos[329:349].decode(
                    "ascii", errors="replace"
                ).strip()

                if modelo:
                    modulos[str(numero)] = f"{fabricante} - {modelo}"
                    numero += 1

            except (OSError, IndexError):
                continue

        return modulos

    def leer_datos(self):

        ram = psutil.virtual_memory()

        ram_total = ram.total / (1024 ** 3)
        ram_used = ram.used / (1024 ** 3)
        ram_usage = ram.percent

        temps = psutil.sensors_temperatures()
        ram_temps = []

        for nombre, entradas in temps.items():
            if nombre.startswith("jc42"):
                for entrada in entradas:
                    ram_temps.append(entrada.current)

        ram_temps = sorted(ram_temps)
        ram_temps += [0] * (4 - len(ram_temps))

        return {
            "RAM_Usage": ram_usage,
            "RAM_Used": ram_used,
            "RAM_Total": ram_total,
            "RAM_Temperature1": ram_temps[0],
            "RAM_Temperature2": ram_temps[1],
            "RAM_Temperature3": ram_temps[2],
            "RAM_Temperature4": ram_temps[3],
        }
