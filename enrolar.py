"""
Script para registrar huellas nuevas en el sensor.
Uso: python enrolar.py
"""

from fingerprint_service import conectar_sensor, enrolar_huella

if __name__ == '__main__':
    f = conectar_sensor()

    id_alumno = int(input('ID del alumno (número entero único, ej: legajo): '))

    try:
        enrolar_huella(f, id_alumno)
        print('¡Huella registrada con éxito!')
        print('No te olvides de agregar el ID y nombre en alumnos.json')
    except Exception as e:
        print(f'Error al enrolar: {e}')
