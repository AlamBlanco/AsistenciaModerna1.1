"""
Loop principal del sistema de asistencia.

Flujo:
  1. Espera que un alumno apoye el dedo en el sensor.
  2. Busca la huella en la base del sensor (AS608).
  3. Si coincide, busca el nombre en alumnos.json.
  4. Marca "Presente" en la Google Sheet.
  5. Muestra el resultado en el LCD (si está conectado).

Uso: python main.py
"""

import json
import time

from fingerprint_service import conectar_sensor, leer_huella
from sheets_service import conectar_hoja, marcar_presente

# Poné en False si todavía no conectaste el LCD y querés probar sin él
USAR_LCD = False

if USAR_LCD:
    from lcd_service import conectar_lcd, mostrar_mensaje


def cargar_alumnos():
    with open('alumnos.json', 'r', encoding='utf-8') as archivo:
        return json.load(archivo)


def main():
    print('Iniciando sistema de asistencia...')
    sensor = conectar_sensor()
    hoja = conectar_hoja()
    alumnos = cargar_alumnos()

    if USAR_LCD:
        conectar_lcd()
        mostrar_mensaje('Sistema listo', 'Apoye el dedo')

    print('Sistema listo. Esperando huellas (Ctrl+C para salir)...\n')

    while True:
        try:
            posicion, puntaje = leer_huella(sensor)

            if posicion is None:
                print('Huella no reconocida.\n')
                if USAR_LCD:
                    mostrar_mensaje('No reconocido', 'Probá de nuevo')
                time.sleep(1)
                continue

            nombre = alumnos.get(str(posicion), f'ID desconocido #{posicion}')
            marcar_presente(hoja, posicion, nombre)

            if USAR_LCD:
                mostrar_mensaje('Presente:', nombre)

            print()  # línea en blanco entre lecturas
            time.sleep(2)  # pequeña pausa para evitar doble lectura del mismo dedo

        except KeyboardInterrupt:
            print('\nSaliendo del sistema.')
            break
        except Exception as e:
            print(f'Error durante la lectura: {e}')
            time.sleep(1)


if __name__ == '__main__':
    main()
