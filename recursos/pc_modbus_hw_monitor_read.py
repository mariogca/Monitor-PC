
import time
from pymodbus.client import ModbusTcpClient


class ModbusReader:

    def __init__(self, ip='127.0.0.1'):
        self.client = ModbusTcpClient(ip, port=5020)

    def conectar(self):
        return self.client.connect()

    def leer(self):
        try:
            result = self.client.read_holding_registers(
                address=0,
                count=7
            )

            if not result.isError():
                return result.registers

            return None

        except Exception as e:
            print("Error:", e)
            return None

    def cerrar(self):
        self.client.close()


# Ejecución independiente
if __name__ == "__main__":

    modbus = ModbusReader()

    if modbus.conectar():
        print("Conectado al Slave Modbus")

        while True:
            data = modbus.leer()

            if data:
                print(f"CPU -> {data[0]}% | {data[1]}MHz | {data[2]}°C")
                print(f"GPU -> {data[3]}% | {data[4]}MHz | VRAM: {data[5]}% | {data[6]}°C")
            else:
                print("Error leyendo registros")

            time.sleep(10)

    else:
        print("No se pudo conectar al Slave")

    modbus.cerrar()
