"""
Hardware Input and SI4703 Connectivity Test Script.

This module provides a diagnostic test loop for verifying the rotary encoder,
analog button keypad (ADKeyboard), and SI4703 FM radio tuner connection
over the serial console in MicroPython.
"""

from encoder import RotaryEncoder
from adkeyboard import ADKeyboard
from si4703Library import si4703Radio
import time


def main():
    """Initialize peripherals and run the interactive hardware test loop.

    Sets up the rotary encoder, analog keypad, and SI4703 FM tuner. Checks
    whether the SI4703 responds on the I2C bus, then continuously polls the
    encoder and keypad at 1 ms intervals, printing detected events to standard
    output.

    On ``KeyboardInterrupt`` (Ctrl+C), the rotary encoder interrupts are
    cleanly deinitialized before exiting.
    """
    # Initialize rotary encoder on GPIO 14 (CLK), 15 (DT), and 13 (SW)
    encoder = RotaryEncoder(
        clk_pin=14,
        dt_pin=15,
        sw_pin=13
    )

    # Initialize analog resistor-ladder keypad on ADC pin 26
    keyboard = ADKeyboard(
        adc_pin=26
    )

    # Initialize SI4703 FM tuner on I2C0
    radio = si4703Radio(
        0,
        sda_pin=4,
        scl_pin=5,
        i2c_addr=0x10,
        reset_pin=6,
        irq_pin=None,
        simulation=False
    )

    print("test")

    # Attempt to initialize and verify SI4703 communication
    try:
        radio.si4703Init()

        if radio.isConnected():
            print("Si4703: OK")
        else:
            print("Si4703: NOT FOUND")

    except Exception as error:
        print("Si4703 error:", error)

    print()
    print("Turn encoder or press buttons.")
    print("Ctrl+C to stop.")
    print()

    try:
        while True:
            # Poll rotary encoder rotation
            delta = encoder.get_delta()

            if delta > 0:
                print("Encoder: RIGHT")

            elif delta < 0:
                print("Encoder: LEFT")

            # Poll rotary encoder push-button
            if encoder.was_pressed():
                print("Encoder SW: PRESSED")

            # Poll analog keypad and print key index along with raw ADC value
            key = keyboard.was_pressed()

            if key is not None:
                print(
                    "ADKeyboard:",
                    key,
                    "ADC:",
                    keyboard.read_raw()
                )

            time.sleep_ms(1)

    except KeyboardInterrupt:
        # Release encoder hardware resources on exit
        encoder.deinit()

        print()
        print("Test stopped.")


if __name__ == "__main__":
    main()
