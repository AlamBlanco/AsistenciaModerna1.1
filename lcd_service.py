"""
Servicio para el display LCD 16x2 con backpack I2C (el más común, con
chip PCF8574). Si tu display es distinto (ej: display SPI, OLED, TFT),
avisá y adaptamos esta parte.

Instalación:
    pip install RPLCD smbus2

Antes de usar, verificar que el I2C esté habilitado:
    sudo raspi-config -> Interface Options -> I2C -> Enable

Para encontrar la dirección I2C del display:
    sudo apt install i2c-tools
    i2cdetect -y 1
(Normalmente es 0x27 o 0x3F)
"""

from RPLCD.i2c import CharLCD

DIRECCION_I2C = 0x27  # ajustar según lo que devuelva i2cdetect

_lcd = None


def conectar_lcd():
    global _lcd
    _lcd = CharLCD('PCF8574', DIRECCION_I2C, cols=16, rows=2)
    _lcd.clear()
    return _lcd


def mostrar_mensaje(linea1, linea2=''):
    """Muestra hasta dos líneas de texto (16 caracteres cada una)."""
    if _lcd is None:
        conectar_lcd()
    _lcd.clear()
    _lcd.write_string(linea1[:16])
    if linea2:
        _lcd.cursor_pos = (1, 0)
        _lcd.write_string(linea2[:16])
