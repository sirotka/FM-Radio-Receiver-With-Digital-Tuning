from adkeyboard_lib import ADKeyboard
import time


keyboard = ADKeyboard(26)

print("ADKeyboard test")
print("Press all 5 buttons")

try:
    while True:
        key = keyboard.was_pressed()

        if key is not None:
            print("Key:", key, "ADC:", keyboard.read_raw())

        time.sleep_ms(1)

except KeyboardInterrupt:
    print("Test stopped")
