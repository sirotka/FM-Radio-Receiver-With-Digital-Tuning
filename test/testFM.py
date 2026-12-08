"""
SI4703 FM Radio Interactive Console Application.

This script demonstrates basic control of the SI4703 FM radio tuner over a
serial/REPL console in MicroPython, including station seeking, frequency tuning,
volume adjustment, and RDS station name retrieval.
"""

import time
from machine import Pin, I2C
from Si4703Library import si4703Radio


def main():
    """Initialize the SI4703 radio and run the interactive command loop.

    Configures the radio on I2C bus 0, tunes to 98.7 MHz at volume level 8,
    and waits for user commands via standard input:

    - ``1``: Seek down to the previous station.
    - ``2``: Seek up to the next station.
    - ``3``: Reset frequency to 98.7 MHz.
    - ``+``: Increase volume by 1.
    - ``-``: Decrease volume by 1.

    On ``KeyboardInterrupt`` (Ctrl+C), the radio is cleanly powered down.
    """
    # Parameters: (i2c_id, sda_pin, scl_pin, i2c_addr, reset_pin, irq_pin)
    radio = si4703Radio(0, sda_pin=4, scl_pin=5, i2c_addr=0x10, reset_pin=21, irq_pin=22)

    print("Inicializace rádia...")
    radio.si4703Init()

    # Set initial frequency to 98.7 MHz and medium volume
    radio.si4703SetChannel(987)
    radio.si4703SetVolume(8)

    print("Aktuální kanál:", radio.si4703GetChannel() / 10.0, "MHz")
    print("Aktuální hlasitost:", radio.si4703GetVolume())

    try:
        while True:
            kb_input = input("Příkaz (1=SeekDown, 2=SeekUp, 3=Reset 98.7, +=Vol+, -=Vol-): ")

            if kb_input == "1":
                radio.si4703SeekDown()
                print("Naladěno:", radio.si4703GetChannel() / 10.0, "MHz")

            elif kb_input == "2":
                radio.si4703SeekUp()
                print("Naladěno:", radio.si4703GetChannel() / 10.0, "MHz")

            elif kb_input == "3":
                radio.si4703SetChannel(987)
                print("Naladěno:", radio.si4703GetChannel() / 10.0, "MHz")

            elif kb_input == "+":
                radio.si4703SetVolume(radio.si4703GetVolume() + 1)
                print("Hlasitost:", radio.si4703GetVolume())

            elif kb_input == "-":
                radio.si4703SetVolume(radio.si4703GetVolume() - 1)
                print("Hlasitost:", radio.si4703GetVolume())

            # Attempt to read the RDS Program Service (PS) station name
            nazev = radio.si4703GetStationName(timeout_ms=2000)
            if nazev:
                print("Stanice:", nazev)
            else:
                print("Čekám na RDS název...")

    except KeyboardInterrupt:
        print("\nUkončování programu...")

    # Power down the tuner before exiting
    print("Vypínám rádio...")
    radio.si4703ShutDown()


if __name__ == "__main__":
    main()
