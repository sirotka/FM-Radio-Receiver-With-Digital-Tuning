from machine import ADC
import time


class ADKeyboard:
    VOL_UP = "VOL+"
    VOL_DOWN = "VOL-"
    SEEK_NEAREST = "SEEK"
    FREQ_UP = "FREQ+"
    FREQ_DOWN = "FREQ-"

    DEFAULT_LIMITS = (
        (8000, VOL_UP),
        (13000, VOL_DOWN),
        (18000, SEEK_NEAREST),
        (24000, FREQ_UP),
        (30000, FREQ_DOWN),
    )

    def __init__(self, adc_pin=26, limits=None):
        self.adc = ADC(adc_pin)
        self.limits = limits if limits is not None else self.DEFAULT_LIMITS
        self._raw_key = None
        self._stable_key = None
        self._last_change = time.ticks_ms()

    def read_raw(self):
        return self.adc.read_u16()

    def read_key(self):
        value = self.read_raw()

        for limit, key in self.limits:
            if value < limit:
                return key

        return None

    def was_pressed(self, debounce_ms=30):
        key = self.read_key()

        if key != self._raw_key:
            self._raw_key = key
            self._last_change = time.ticks_ms()

        elapsed = time.ticks_diff(time.ticks_ms(), self._last_change)

        if elapsed >= debounce_ms and key != self._stable_key:
            self._stable_key = key

            if key is not None:
                return key

        return None
