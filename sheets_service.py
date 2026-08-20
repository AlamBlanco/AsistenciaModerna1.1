"""
Servicio para escribir asistencia en una hoja de Google Sheets usando gspread.

Instalación:
    pip install gspread google-auth

Configuración previa (una sola vez):
1. Entrar a Google Cloud Console (console.cloud.google.com) y crear un proyecto.
2. Habilitar las APIs "Google Sheets API" y "Google Drive API".
3. Crear una cuenta de servicio (Service Account) en "Credenciales".
4. Generar una clave para esa cuenta (tipo JSON) y descargarla.
5. Renombrar el archivo descargado a 'credenciales.json' y ponerlo en esta carpeta.
6. Crear una Google Sheet llamada "Asistencia" (o el nombre que quieran) con
   estas columnas en la primera fila: ID | Nombre | Fecha | Hora | Estado
7. Compartir esa Sheet con el email de la cuenta de servicio (algo como
   nombre@proyecto.iam.gserviceaccount.com) dándole permiso de Editor.
"""

from datetime import datetime

import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive',
]

ARCHIVO_CREDENCIALES = 'credenciales.json'
NOMBRE_HOJA = 'Asistencia'  # nombre exacto de la spreadsheet en Drive


def conectar_hoja():
    creds = Credentials.from_service_account_file(ARCHIVO_CREDENCIALES, scopes=SCOPES)
    cliente = gspread.authorize(creds)
    hoja = cliente.open(NOMBRE_HOJA).sheet1
    return hoja


def marcar_presente(hoja, id_alumno, nombre_alumno):
    """
    Agrega una fila de presente. Si el alumno ya fue marcado hoy, no
    duplica el registro (evita que dos lecturas del mismo dedo en el
    mismo día generen filas repetidas).
    """
    ahora = datetime.now()
    fecha = ahora.strftime('%Y-%m-%d')
    hora = ahora.strftime('%H:%M:%S')

    registros = hoja.get_all_records()
    for fila in registros:
        if str(fila.get('ID')) == str(id_alumno) and fila.get('Fecha') == fecha:
            print(f'{nombre_alumno} ya estaba marcado presente hoy ({fecha}).')
            return False

    hoja.append_row([id_alumno, nombre_alumno, fecha, hora, 'Presente'])
    print(f'{nombre_alumno} (ID {id_alumno}) marcado presente a las {hora}.')
    return True
