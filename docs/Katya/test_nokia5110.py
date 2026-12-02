from machine import SPI, Pin
import time

from nokia5110_lib import Nokia5110, draw_radio_screen


spi = SPI(
    0,
    baudrate=1_000_000,
    polarity=0,
    phase=0,
    sck=Pin(18),
    mosi=Pin(19)
)

lcd = Nokia5110(
    spi,
    Pin(17, Pin.OUT),
    Pin(16, Pin.OUT),
    Pin(20, Pin.OUT)
)

draw_radio_screen(lcd, 99.5, "DISPLAY OK", 5, True)
print("Nokia 5110: check display")

try:
    while True:
        time.sleep_ms(100)
except KeyboardInterrupt:
    lcd.fill(0)
    lcd.show()
