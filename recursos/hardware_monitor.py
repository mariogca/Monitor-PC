#monitor de recursos by ing. mariogca

#importar librerías
import psutil
import subprocess
import time
import re
import glob #para temperaturas ram
from pathlib import Path

#----------------------------------------------------------------------------------------------

# Graphics

# GPU AMD
try:
    from hardware.gpu_amd import GPUAMD
except ImportError:
    GPUAMD = None

# GPU INTEL
try:
    from hardware.gpu_intel import GPUIntel #para GPU Intel

except ImportError:
    GPUIntel = None

# GPU NVIDIA
try:
    from hardware.gpu_nvidia import GPUNVIDIA
except ImportError:
    GPUNVIDIA = None

#----------------------------------------------------------------------------------------------

# RAM
try:
    from hardware.ram import RAMMonitor
except ImportError:
    RAMMonitor = None

#----------------------------------------------------------------------------------------------

# CPU
try:
    from hardware.cpu import CPUMonitor
except ImportError:
    CPUMonitor = None

#----------------------------------------------------------------------------------------------

# Discos
try:
    from hardware.disco import DiscoMonitor
except ImportError:
    DiscoMonitor = None

#----------------------------------------------------------------------------------------------

# Red
try:
    from hardware.red import RedMonitor
except ImportError:
    RedMonitor = None

#----------------------------------------------------------------------------------------------

# Programa
class HardwareMonitor:
    def __init__(self):

        # Detectar GPU AMD, Intel y Nvidia
        self.gpu_intel = None
        self.tipo_gpu = None
        self.gpu_nvidia = None

        resultado = subprocess.run(
            ["lspci"],
            capture_output=True,
            text=True
        )

        for linea in resultado.stdout.splitlines():

            if any(tipo in linea for tipo in [
                "VGA compatible controller",
                "3D controller",
                "Display controller"
            ]):

                descripcion = linea.lower()

                if "nvidia" in descripcion:
                    self.gpu_nvidia = GPUNVIDIA()
                    self.tipo_gpu = "nvidia"
                    break

                elif "amd" in descripcion or "ati technologies" in descripcion:
                    self.gpu_amd = GPUAMD()
                    self.tipo_gpu = "amd"
                    break

                elif "intel" in descripcion:
                    self.gpu_intel = GPUIntel()
                    self.tipo_gpu = "intel"
                    break

#----------------------------------------------------------------------------------------------

        # Contadores de red
        self.red = RedMonitor()

        # Inicializar CPU
        psutil.cpu_percent(interval=None)

        # Nombres del hardware
        #cpu
        self.cpu = CPUMonitor()
        self.cpu_nombre = self.cpu.obtener_nombre_cpu()
        #gpu
        self.gpu_nombre = self.obtener_nombre_gpu()
        #ram
        self.ram = RAMMonitor()
        self.modulos_ram = self.ram.obtener_modulos_ram()
        #disco
        self.disco = DiscoMonitor()
        self.disco_root = self.disco.obtener_disco("/")
        self.disco_home = self.disco.obtener_disco("/home")
        self.discos_detectados = self.disco.detectar_discos()

#----------------------------------------------------------------------------------------------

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

#----------------------------------------------------------------------------------------------

    def obtener_nombre_gpu(self):

        resultado = subprocess.run(
            ["lspci"],
            capture_output=True,
            text=True
        )

        nombre = "GPU no detectada"

        for linea in resultado.stdout.splitlines():
            if "VGA compatible controller" in linea or "3D controller" in linea:
                descripcion = linea.split(": ", 2)[-1].strip()

                if "Radeon RX" in descripcion:
                    nombre = descripcion[descripcion.find("Radeon RX"):]
                    nombre = nombre.split("/")[0]
                else:
                    nombre = descripcion

                break

        return nombre

#----------------------------------------------------------------------------------------------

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

#----------------------------------------------------------------------------------------------

    def obtener_disco(self, montaje):

        try:
            resultado = subprocess.run(
                ["findmnt", "-n", "-o", "SOURCE", "--target", montaje],
                capture_output=True,
                text=True,
                check=True
            )

            particion = resultado.stdout.strip()

            resultado = subprocess.run(
                ["lsblk", "-s", "-n", "-o", "TYPE,MODEL,SIZE", particion],
                capture_output=True,
                text=True,
                check=True
            )

            for linea in resultado.stdout.splitlines():

                partes = linea.split(None, 2)

                if len(partes) == 3 and partes[0] == "disk":
                    return f"{partes[1]} {partes[2]}"

        except Exception:
            pass

        return "Disco no identificado"

#----------------------------------------------------------------------------------------------

    def leer_datos(self):

        # RED

        datos_red = self.red.leer_datos()

        #--------------------------------------------------------------------------------------

        # CPU
        datos_cpu = self.cpu.leer_datos()

        #--------------------------------------------------------------------------------------

        # GPU AMD e Intel y Nvidia
        gpu_usage = 0
        gpu_temp = 0
        gpu_freq = 0
        gpu_vram = 0
        gpu_fan = 0

        # CPU AMD
        cpu_fan = 0

        #si detecta gpu amd
        if self.tipo_gpu == "amd" and self.gpu_amd is not None:
            datos_gpu = self.gpu_amd.leer_datos()
            gpu_usage = datos_gpu["GPU_Usage"]
            gpu_temp = datos_gpu["GPU_Temperature"]
            gpu_freq = datos_gpu["GPU_Frequency"]
            gpu_vram = datos_gpu["GPU_VRAM"]
            gpu_fan = datos_gpu["GPU_Fan"]

        #si detecta gpu intel
        elif self.tipo_gpu == "intel" and self.gpu_intel is not None:

            datos_gpu = self.gpu_intel.leer_datos()

            gpu_usage = datos_gpu["GPU_Usage"]
            gpu_temp = datos_gpu["GPU_Temperature"]
            gpu_freq = datos_gpu["GPU_Frequency"]
            gpu_vram = datos_gpu["GPU_VRAM"]

        #si detecta gpu nvidia
        elif self.tipo_gpu == "nvidia" and self.gpu_nvidia is not None:

            datos_gpu = self.gpu_nvidia.leer_datos()

            gpu_usage = datos_gpu["GPU_Usage"]
            gpu_temp = datos_gpu["GPU_Temperature"]
            gpu_freq = datos_gpu["GPU_Frequency"]
            gpu_vram = datos_gpu["GPU_VRAM"]
            gpu_fan = datos_gpu["GPU_Fan"]

        #--------------------------------------------------------------------------------------

        # RAM
        datos_ram = self.ram.leer_datos()

        #--------------------------------------------------------------------------------------

        # Discos
        datos_disco = self.disco.leer_datos()
        uso_discos = self.disco.detectar_uso_discos()
        #--------------------------------------------------------------------------------------

        # Red

        #--------------------------------------------------------------------------------------

        # Mediciones
        valores = {
            #CPU
            **datos_cpu,
            #GPU
            "GPU_Usage": gpu_usage,
            "GPU_Frequency": gpu_freq,
            "GPU_VRAM": gpu_vram,
            "GPU_Temperature": gpu_temp,
            "GPU_Fan": gpu_fan,
            #RAM
            **datos_ram,
            #SSD
            **datos_disco,
            #NET
           **datos_red,

        }

        #--------------------------------------------------------------------------------------

        # Nombres del hardware
        valores["CPU_Name"] = self.cpu_nombre
        valores["GPU_Name"] = self.gpu_nombre
        valores["SSD1_Name"] = self.disco_root
        valores["SSD2_Name"] = self.disco_home
        # Discos físicos
        valores["Discos_Cantidad"] = self.discos_detectados["cantidad"]
        valores["Discos_Lista"] = self.discos_detectados["discos"]
        for numero in range(1, 5):
            valores[f"RAM_Module{numero}_Name"] = self.modulos_ram.get(
                str(numero),
                f"Banco {numero} - No detectado"
            )
        # Porcentaje de uso de cada disco físico
        for i, disco in enumerate(self.discos_detectados["discos"], start=1):
            valores[f"SSD_Physical_Usage{i}"] = uso_discos.get(
                disco["nombre"]
            )

        return valores
