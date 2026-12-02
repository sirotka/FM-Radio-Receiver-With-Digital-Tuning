from machine import SPI, Pin
import time

from adkeyboard_lib import ADKeyboard
from nokia5110_lib import Nokia5110, draw_radio_screen
from si4703_lib import Si4703Radio


FM_SDA = 4
FM_SCL = 5
FM_RST = 6
FM_GPIO2 = 7

LCD_DC = 16
LCD_CS = 17
LCD_CLK = 18
LCD_DIN = 19
LCD_RST = 20

KEYBOARD_ADC = 26

MIN_FREQ = 87.5
MAX_FREQ = 108.0
STEP = 0.1
RDS_INTERVAL_MS = 400

frequency = 99.5
volume = 5
station = "MANUAL"
radio_ok = False
last_rds_ms = time.ticks_ms()
last_rds_station = None


spi = SPI(
    0,
    baudrate=1_000_000,
    polarity=0,
    phase=0,
    sck=Pin(LCD_CLK),
    mosi=Pin(LCD_DIN)
)

lcd = Nokia5110(
    spi,
    Pin(LCD_CS, Pin.OUT),
    Pin(LCD_DC, Pin.OUT),
    Pin(LCD_RST, Pin.OUT),
    rotate_180=False
)

keyboard = ADKeyboard(KEYBOARD_ADC)

radio = Si4703Radio(
    0,
    sda_pin=FM_SDA,
    scl_pin=FM_SCL,
    i2c_addr=0x10,
    reset_pin=FM_RST,
    irq_pin=FM_GPIO2
)


def update_display():
    draw_radio_screen(
        lcd,
        frequency,
        station,
        volume,
        radio_ok
    )


def tune(new_frequency):
    global frequency, station, last_rds_ms, last_rds_station

    new_frequency = round(new_frequency, 1)
    new_frequency = max(MIN_FREQ, min(MAX_FREQ, new_frequency))

    if radio_ok:
        radio.set_channel(int(round(new_frequency * 10)))
        frequency = radio.get_channel() / 10.0
    else:
        frequency = new_frequency

    station = "MANUAL"
    last_rds_station = None
    last_rds_ms = time.ticks_ms()

    print("Frequency:", frequency, "MHz")
    update_display()


def seek_nearest():
    global frequency, station, last_rds_ms, last_rds_station

    if not radio_ok:
        print("Si4703 is not connected")
        return

    original = radio.get_channel()
    candidates = []

    radio.set_channel(original)
    if radio.seek_up():
        up_channel = radio.get_channel()
        candidates.append(up_channel)

    radio.set_channel(original)
    if radio.seek_down():
        down_channel = radio.get_channel()
        candidates.append(down_channel)

    if not candidates:
        radio.set_channel(original)
        print("No station found")
        return

    nearest = min(candidates, key=lambda channel: abs(channel - original))
    radio.set_channel(nearest)

    frequency = radio.get_channel() / 10.0
    station = "SEARCH"
    last_rds_station = None
    last_rds_ms = time.ticks_ms()

    print("Nearest station:", frequency, "MHz")
    update_display()


print("FM Radio")
print("Initializing Si4703...")

try:
    radio.init()
    radio_ok = radio.is_connected()

    if radio_ok:
        print("Si4703: OK")
        radio.set_channel(int(round(frequency * 10)))
        radio.set_volume(volume)
        frequency = radio.get_channel() / 10.0
        volume = radio.get_volume()
    else:
        print("Si4703: NOT FOUND")

except Exception as error:
    print("Si4703 error:", error)
    radio_ok = False


print("UL: Volume +")
print("LL: Volume -")
print("UR: Frequency +0.1 MHz")
print("LR: Frequency -0.1 MHz")
print("CENTER: Find nearest station")

update_display()


try:
    while True:
        now_ms = time.ticks_ms()
        key = keyboard.was_pressed()

        if key == ADKeyboard.VOL_UP:
            volume = min(15, volume + 1)

            if radio_ok:
                radio.set_volume(volume)
                volume = radio.get_volume()

            print("Volume:", volume)
            update_display()

        elif key == ADKeyboard.VOL_DOWN:
            volume = max(0, volume - 1)

            if radio_ok:
                radio.set_volume(volume)
                volume = radio.get_volume()

            print("Volume:", volume)
            update_display()

        elif key == ADKeyboard.FREQ_UP:
            tune(frequency + STEP)

        elif key == ADKeyboard.FREQ_DOWN:
            tune(frequency - STEP)

        elif key == ADKeyboard.SEEK_NEAREST:
            seek_nearest()

        if (
            radio_ok
            and time.ticks_diff(now_ms, last_rds_ms) >= RDS_INTERVAL_MS
        ):
            last_rds_ms = now_ms

            try:
                rds_station = radio.get_station_name(timeout_ms=100)

                if rds_station and rds_station != last_rds_station:
                    last_rds_station = rds_station
                    station = rds_station
                    print("RDS:", station)
                    update_display()

            except Exception as error:
                print("RDS error:", error)

        time.sleep_ms(1)

except KeyboardInterrupt:
    if radio_ok:
        radio.shutdown()

    lcd.fill(0)
    lcd.show()
    print("Program stopped")
