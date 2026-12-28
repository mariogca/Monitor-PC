import subprocess


class GPUNVIDIA:

    def leer_datos(self):

        datos = {
            "GPU_Usage": 0,
            "GPU_Temperature": 0,
            "GPU_Frequency": 0,
            "GPU_VRAM": 0,
            "GPU_Fan": 0
        }

        try:
            resultado = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=utilization.gpu,temperature.gpu,clocks.gr,memory.used,memory.total,fan.speed",
                    "--format=csv,noheader,nounits"
                ],
                capture_output=True,
                text=True,
                timeout=2
            )

            if resultado.returncode == 0 and resultado.stdout.strip():

                valores = resultado.stdout.strip().splitlines()[0].split(",")

                def convertir_valor(valor):
                    valor = valor.strip()

                    if valor.upper() in ("[N/A]", "N/A", ""):
                        return 0

                    return float(valor)

                datos["GPU_Usage"] = convertir_valor(valores[0])
                datos["GPU_Temperature"] = convertir_valor(valores[1])
                datos["GPU_Frequency"] = convertir_valor(valores[2])

                memoria_usada = convertir_valor(valores[3])
                memoria_total = convertir_valor(valores[4])

                datos["GPU_VRAM"] = (
                    memoria_usada / memoria_total * 100
                    if memoria_total > 0 else 0
                )

        except (
            FileNotFoundError,
            subprocess.TimeoutExpired,
            OSError,
            ValueError,
            IndexError
        ):
            pass

        return datos
