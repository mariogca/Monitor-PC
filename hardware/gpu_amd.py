
import pyamdgpuinfo
import glob
from pathlib import Path


class GPUAMD:

    def __init__(self):
        self.gpu = None

        try:
            pyamdgpuinfo.detect_gpus()
            self.gpu = pyamdgpuinfo.get_gpu(0)
        except Exception:
            self.gpu = None

    def leer_datos(self):

        datos = {
            "GPU_Usage": 0,
            "GPU_Temperature": 0,
            "GPU_Frequency": 0,
            "GPU_VRAM": 0,
            "GPU_Fan": 0
        }

        if self.gpu is None:
            return datos

        try:
            datos["GPU_Usage"] = self.gpu.query_load() * 100
            datos["GPU_Temperature"] = self.gpu.query_temperature()
            datos["GPU_Frequency"] = self.gpu.query_sclk() / 1000000

            mem_used = self.gpu.query_vram_usage() / 1024 / 1024
            mem_total = self.gpu.memory_info["vram_size"] / 1024 / 1024

            datos["GPU_VRAM"] = (
                (mem_used / mem_total) * 100 if mem_total else 0
            )

            datos["GPU_Fan"] = self.obtener_fan_rpm()

        except Exception:
            pass

        return datos

    def obtener_fan_rpm(self):

        archivos = glob.glob(
            "/sys/class/drm/card*/device/hwmon/hwmon*/name"
        )

        for ruta in archivos:
            try:
                nombre = Path(ruta).read_text().strip()

                if nombre != "amdgpu":
                    continue

                archivo_fan = Path(ruta).parent / "fan1_input"

                if archivo_fan.exists():
                    return int(archivo_fan.read_text().strip())

            except (OSError, ValueError):
                continue

        return 0
