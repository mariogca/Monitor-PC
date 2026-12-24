#CLIENTE y lector bacnet para HMI creado por Ing. Mario Caraballo
import asyncio

from bacpypes3.argparse import SimpleArgumentParser
from bacpypes3.app import Application
from bacpypes3.pdu import Address


class BACnetReader:

    #def __init__(self, ip="127.0.0.1", port=47810):
    def __init__(self, destino="127.0.0.1:47808"):

        self.destino = destino

        #self.ip = ip
        #self.port = port

        self.app = None
        self.dispositivo = None
        self.direccion = None
        self.objetos = {}

    async def conectar_async(self):

        parser = SimpleArgumentParser()
        args = parser.parse_args(["--address", "0.0.0.0/0:47810"])
        #args = parser.parse_args(["--address", "127.0.0.1:47810"])
        #args = parser.parse_args()

        self.app = Application.from_args(args)

        print(f"Consultando dispositivo BACnet en: {self.destino}")

        respuestas = await self.app.who_is(
            address=Address(self.destino),
            #address=Address(f"{self.ip}:{self.port}"),
            #address=Address("192.168.1.10:47808"),
            timeout=3
        )

        if not respuestas:
            return False

        respuesta = respuestas[0]

        print("Respuesta BACnet desde:", respuesta.pduSource)
        print("Identificador:", respuesta.iAmDeviceIdentifier)

        self.dispositivo = respuesta.iAmDeviceIdentifier
        self.direccion = respuesta.pduSource

        objetos = await self.app.read_object_list(
            str(self.direccion),
            self.dispositivo
        )

        print("Dispositivo:", self.dispositivo)
        print("Lista de objetos:", objetos)

        for objeto in objetos:

            if str(objeto[0]) == "characterstring-value":
                nombre = await self.app.read_property(
                    str(self.direccion), objeto, "object-name"
                )
                valor = await self.app.read_property(
                    str(self.direccion), objeto, "present-value"
                )

                print("TEXTO LEIDO:", nombre, valor)
                #nuevo lo de abajo
                self.objetos[str(nombre)] = {
                    "objeto": str(objeto),
                    "referencia": objeto,
                    "unidad": "-"
                }
                #nuevo lo de arriba
                continue

            if str(objeto[0]) != "analog-value":
                continue

            propiedades = await self.app.read_property(
                str(self.direccion),
                objeto,
                "property-list"
            )
            #comentar lo de arriba


            nombre = await self.app.read_property(
                str(self.direccion), objeto, "object-name"
            )

            try:
                unidad = await self.app.read_property(
                    str(self.direccion), objeto, "units"
                )
            except BaseException:
                unidad = "-"

            self.objetos[str(nombre)] = {
                "objeto": str(objeto),
                "referencia": objeto,
                "unidad": str(unidad)
            }

        return True

    async def leer_async(self):

        valores = {}

        for nombre, datos in self.objetos.items():

            valor = await self.app.read_property(
                str(self.direccion),
                datos["referencia"],
                "present-value"
            )

            #if nombre in ("CPU_Name", "GPU_Name"):
            if datos["objeto"].startswith("characterstring-value"):
                valor = str(valor)
            else:
                valor = float(valor)

            valores[nombre] = {
                "objeto": datos["objeto"],
                "valor": valor,
                "unidad": datos["unidad"]
            }

        # Fecha y hora BACnet
        fecha = await self.app.read_property(
            str(self.direccion),
            self.dispositivo,
            "local-date"
        )

        hora = await self.app.read_property(
            str(self.direccion),
            self.dispositivo,
            "local-time"
        )

        valores["DATE"] = {"valor": str(fecha)}
        valores["TIME"] = {"valor": str(hora)}

        return valores

    async def cerrar_async(self):

        if self.app:
            self.app.close()
            self.app = None


# Prueba independiente
async def main():

    reader = BACnetReader()

    try:

        if not await reader.conectar_async():
            print("No se encontró el dispositivo BACnet")
            return

        print("Conectado al monitor BACnet")

        while True:

            valores = await reader.leer_async()

            for nombre, datos in valores.items():

                print(
                    f"{datos['objeto']:<20} "
                    f"{nombre:<25} "
                    f"{datos['valor']:<15} "
                    f"{datos['unidad']}"
                )

            print("-" * 80)

            await asyncio.sleep(2)

    finally:
        await reader.cerrar_async()


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("Lector detenido")
