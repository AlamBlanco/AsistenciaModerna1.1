# Sistema de asistencia con huella digital (AS608 + Raspberry Pi)

## Arquitectura

```
[Sensor AS608] --UART-- [Raspberry Pi corriendo main.py] --API-- [Google Sheets]
                              |
                          [LCD 16x2 I2C]
```

Nada de esto necesita Django: es un script en loop, no una app web.
Si más adelante quieren un dashboard con gráficos/reportes, ahí sí conviene
armar una segunda app (Django o Flask) que **lea** los datos de la Sheet o
de una base de datos — pero eso es una fase 2, no lo necesario para probar.

## 1. Preparar la Raspberry Pi

```bash
sudo raspi-config
# -> Interface Options -> Serial Port
#    "¿Login shell sobre serial?" -> No
#    "¿Habilitar puerto serie hardware?" -> Sí
# -> Interface Options -> I2C -> Enable (si van a usar el LCD)
sudo reboot
```

## 2. Instalar dependencias

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 3. Conectar el sensor

- Si usan un adaptador USB-TTL: debería aparecer como `/dev/ttyUSB0`
  (verificar con `ls /dev/ttyUSB*`).
- Si lo conectan directo a los pines GPIO (TX/RX del Pi): usar
  `/dev/serial0` en `fingerprint_service.py` (variable `PUERTO`).

Prueba rápida de conexión:
```bash
python fingerprint_service.py
```
Debería imprimir "Sensor AS608 conectado correctamente." y la cantidad
de huellas guardadas.

## 4. Configurar Google Sheets

1. Ir a [console.cloud.google.com](https://console.cloud.google.com), crear un proyecto.
2. Habilitar **Google Sheets API** y **Google Drive API**.
3. Crear una **cuenta de servicio** (IAM & Admin > Cuentas de servicio).
4. Generar una clave JSON para esa cuenta y descargarla.
5. Renombrarla a `credenciales.json` y ponerla en esta misma carpeta
   (⚠️ no subirla a un repo público, tiene credenciales sensibles).
6. Crear una Google Sheet llamada `Asistencia` con esta primera fila:
   `ID | Nombre | Fecha | Hora | Estado`
7. Compartir esa Sheet (botón "Compartir") con el email de la cuenta de
   servicio, que aparece en el JSON como `client_email`. Dar rol Editor.

## 5. Registrar huellas de alumnos

```bash
python enrolar.py
```
Va a pedir un ID numérico (por ejemplo el número de legajo) y luego el
dedo dos veces para confirmar. Después, agregar ese ID y el nombre en
`alumnos.json`:

```json
{
    "1": "Juan Pérez",
    "2": "María López"
}
```

## 6. Probar el sistema completo

```bash
python main.py
```

Si todavía no tienen el LCD conectado, dejen `USAR_LCD = False` en
`main.py` (así prueban sensor + Sheets primero, y suman el display
después sin tocar el resto).

## Próximos pasos sugeridos para el proyecto final

- Guardar los datos también en una base local (SQLite) como respaldo
  por si se cae la conexión a internet, y sincronizar con Sheets después.
- Agregar manejo de horarios (marcar "Tarde" si llega después de cierta hora).
- Dashboard web simple (Flask o Django) para que el profesor vea reportes
  sin entrar a la Sheet.
- Botón físico o pantalla táctil para "modo enrolamiento" sin tener que
  correr un script aparte desde la terminal.
