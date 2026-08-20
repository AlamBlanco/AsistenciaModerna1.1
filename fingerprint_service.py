"""
Servicio para manejar el sensor de huellas AS608 usando la librería pyfingerprint.

Instalación:
    pip install pyfingerprint

Conexión física (AS608 -> Raspberry Pi):
  - Si usás un conversor USB-TTL: el sensor aparece como /dev/ttyUSB0
  - Si lo conectás directo a los pines GPIO UART del Pi (TX/RX):
        - Hay que desactivar la consola serie en raspi-config
          (Interface Options > Serial Port > login shell: No, hardware: Sí)
        - El puerto suele ser /dev/serial0 o /dev/ttyS0

Wiring típico del AS608 (4 cables):
  - Rojo   -> 3.3V o 5V (revisar datasheet de tu módulo puntual)
  - Negro  -> GND
  - Blanco -> RX del sensor -> TX del Pi
  - Verde  -> TX del sensor -> RX del Pi
"""

import time
from pyfingerprint.pyfingerprint import PyFingerprint

# --- Configuración ---
PUERTO = '/dev/ttyUSB0'   # cambiar a '/dev/serial0' si usan los pines GPIO
BAUDRATE = 57600


def conectar_sensor():
    """Abre la conexión con el sensor y verifica que responda."""
    try:
        f = PyFingerprint(PUERTO, BAUDRATE, 0xFFFFFFFF, 0x00000000)
        if not f.verifyPassword():
            raise ValueError('La contraseña del sensor es incorrecta')
        print('Sensor AS608 conectado correctamente.')
        print(f'Huellas almacenadas: {f.getTemplateCount()} / {f.getStorageCapacity()}')
        return f
    except Exception as e:
        print(f'No se pudo conectar al sensor: {e}')
        raise


def enrolar_huella(f, id_alumno):
    """
    Registra una nueva huella en la posición 'id_alumno' (entero único,
    ej: el número de legajo). Pide el dedo dos veces para confirmar.
    """
    print('Paso 1/2: colocá el dedo en el sensor...')
    while not f.readImage():
        pass
    f.convertImage(0x01)

    print('Listo. Retirá el dedo.')
    time.sleep(2)

    print('Paso 2/2: colocá el MISMO dedo de nuevo...')
    while not f.readImage():
        pass
    f.convertImage(0x02)

    if f.compareCharacteristics() == 0:
        raise Exception('Las dos lecturas no coinciden. Repetí el proceso.')

    f.createTemplate()
    posicion = f.storeTemplate(id_alumno)
    print(f'Huella guardada en la posición #{posicion}')
    return posicion


def leer_huella(f):
    """
    Espera a que apoyen un dedo, lo busca en la base de huellas del sensor
    y devuelve (posicion, score). Si no encuentra coincidencia, devuelve
    (None, None).
    """
    print('Apoyá el dedo para marcar asistencia...')
    while not f.readImage():
        pass
    f.convertImage(0x01)

    posicion, puntaje = f.searchTemplate()

    if posicion == -1:
        return None, None
    return posicion, puntaje


def borrar_huella(f, id_alumno):
    """Elimina una huella almacenada (útil si un alumno se da de baja)."""
    if f.deleteTemplate(id_alumno):
        print(f'Huella #{id_alumno} eliminada.')
    else:
        print(f'No se encontró huella #{id_alumno}.')


if __name__ == '__main__':
    # Prueba rápida: conectar y mostrar cuántas huellas hay guardadas
    conectar_sensor()
