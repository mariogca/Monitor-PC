import psutil
import subprocess
import json #para leer discos con espacio en su nombre


class DiscoMonitor:
    #----------------------------------------------------------------------------
    #Detección de discos
    def detectar_discos(self):

        try:
            resultado = subprocess.run(
                ["lsblk", "--json", "-d", "-o", "NAME,MODEL,SIZE,TRAN"],
                capture_output=True,
                text=True,
                check=True
            )

            discos = []

            bloques = json.loads(resultado.stdout)["blockdevices"]

            for bloque in bloques:

                nombre = bloque["name"]

                # Excluir memorias especiales de arranque MMC
                if "boot" in nombre:
                    continue

                discos.append({
                    "nombre": nombre,
                    "modelo": bloque.get("model") or "Sin modelo",
                    "capacidad": bloque.get("size") or "N/D",
                    "tipo": (bloque.get("tran") or "N/D").upper()
                })

            #-----------------------------------
            # Prioridad: / y /home
            #-----------------------------------

            discos_prioritarios = []

            for montaje in ["/", "/home"]:

                nombre = self.obtener_disco(
                    montaje,
                    solo_nombre=True
                )

                if nombre and nombre != "Disco no identificado":
                    if nombre not in discos_prioritarios:
                        discos_prioritarios.append(nombre)

            #-----------------------------------
            # Ordenar discos
            #-----------------------------------

            discos_ordenados = []

            for nombre in discos_prioritarios:

                for disco in discos:

                    if disco["nombre"] == nombre:
                        discos_ordenados.append(disco)
                        break

            for disco in discos:

                if disco["nombre"] not in discos_prioritarios:
                    discos_ordenados.append(disco)

            return {
                "cantidad": len(discos_ordenados),
                "discos": discos_ordenados
            }

        except Exception:
            return {
                "cantidad": 0,
                "discos": []
            }
            #-----------------------------------
            # Ordenar discos
            #-----------------------------------

            discos_ordenados = []

            for nombre in discos_prioritarios:

                for disco in discos:

                    if disco["nombre"] == nombre:
                        discos_ordenados.append(disco)

            for disco in discos:

                if disco["nombre"] not in discos_prioritarios:
                    discos_ordenados.append(disco)

            return {
                "cantidad": len(discos_ordenados),
                "discos": discos_ordenados
            }

        except Exception:
            return {
                "cantidad": 0,
                "discos": []
            }

    #----------------------------------------------------------------------------

    # Uso de cada disco físico
        #----------------------------------------------------------------------------
    # Uso de cada disco físico
    def detectar_uso_discos(self):

        resultado = self.detectar_discos()
        usos = {}

        for disco in resultado["discos"]:

            nombre_disco = disco["nombre"]

            try:
                salida = subprocess.run(
                    [
                        "lsblk", "--json",
                        "-o", "NAME,TYPE,MOUNTPOINT",
                        f"/dev/{nombre_disco}"
                    ],
                    capture_output=True,
                    text=True,
                    check=True
                )

                bloques = json.loads(salida.stdout)["blockdevices"]

                espacio_usado = 0
                espacio_total = 0

                def recorrer(nodos):
                    nonlocal espacio_usado, espacio_total

                    for nodo in nodos:

                        montaje = nodo.get("mountpoint")

                        if montaje and montaje != "[SWAP]":
                            uso = psutil.disk_usage(montaje)
                            espacio_usado += uso.used
                            espacio_total += uso.total

                        recorrer(nodo.get("children", []))

                recorrer(bloques)

                if espacio_total > 0:
                    porcentaje = espacio_usado / espacio_total * 100
                else:
                    porcentaje = None

                usos[nombre_disco] = porcentaje

            except Exception:
                usos[nombre_disco] = None

        return usos
    #----------------------------------------------------------------------------

    #Almacenamiento de disco
    def obtener_disco(self, montaje, solo_nombre=False):

        try:
            resultado = subprocess.run(
                ["findmnt", "-n", "-o", "SOURCE", "--target", montaje],
                capture_output=True,
                text=True,
                check=True
            )

            particion = resultado.stdout.strip()

            resultado = subprocess.run(
                ["lsblk", "-s", "-n", "-r", "-o", "NAME,TYPE,MODEL,SIZE", particion],
                capture_output=True,
                text=True,
                check=True
            )

            for linea in resultado.stdout.splitlines():

                partes = linea.split(None, 3)

                if len(partes) == 4 and partes[1] == "disk":

                    if solo_nombre:
                        return partes[0]

                    return f"{partes[2]} {partes[3]}"

        except Exception:
            pass

        return "Disco no identificado"

    def leer_datos(self):

        ssd1 = psutil.disk_usage("/")
        ssd2 = psutil.disk_usage("/home")

        return {
            "SSD_Usage1": ssd1.percent,
            "SSD_Usage2": ssd2.percent,
            "SSD_Used1": ssd1.used / (1024 ** 3),
            "SSD_Used2": ssd2.used / (1024 ** 3),
            "SSD_Total1": ssd1.total / (1024 ** 3),
            "SSD_Total2": ssd2.total / (1024 ** 3),
        }
