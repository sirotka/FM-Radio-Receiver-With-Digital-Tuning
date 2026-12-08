"""
MicroPython driver for the ADKeyboard v3 resistive keypad.

The ADKeyboard v3 module contains five push buttons connected through
a resistor network. Each button produces a different analog voltage
when pressed. The voltage is read by the Raspberry Pi Pico W analog-to-
digital converter (ADC) and mapped to a button number.

The driver returns the following button identifiers:

    * ``1`` – first button
    * ``2`` – second button
    * ``3`` – third button
    * ``4`` – fourth button
    * ``5`` – fifth button
    * ``0`` – no button detected

In this project, the keypad output is connected to GP26, which is ADC0
on the Raspberry Pi Pico W.

The mapping from button numbers to application actions is defined in
the main application, not in this module.

.. note::
    The current implementation does not perform software debounce.
    The ``debounce_ms`` argument of :meth:`ADKeyboard.was_pressed` is
    retained in the method signature but is not used.
"""

from machine import ADC
import time


class ADKeyboard:
    """
    Read and identify the five buttons of an ADKeyboard v3 module.

    The class initializes an ADC input and provides methods for reading
    the raw ADC value and converting it into a button identifier.

    The voltage ranges are interpreted using fixed threshold values.
    These thresholds depend on the resistor network used by the keypad.

    :ivar adc: MicroPython ADC object associated with the selected pin.
    :ivar _raw_key: Reserved variable for a previously read raw key value.
    :ivar _stable_key: Reserved variable for a debounced key value.
    :ivar _last_change: Timestamp initialized when the object is created.

    .. note::
        ``_raw_key``, ``_stable_key`` and ``_last_change`` are initialized
        for possible future debounce handling, but are not used by the
        current implementation.
    """

    def __init__(self, adc_pin):
        """
        Initialize the keypad on the specified ADC-capable GPIO pin.

        The constructor creates a MicroPython ADC object for the selected
        pin and initializes internal variables.

        :param adc_pin: GPIO pin number connected to the keypad analog output.
        :type adc_pin: int
        :return: None.
        :rtype: None

        In the project, GP26 is used. On the Raspberry Pi Pico W, GP26
        corresponds to ADC0.
        """

        # Create the ADC interface used to measure the keypad output voltage.
        self.adc = ADC(adc_pin)

        # Reserved variables for potential future key-state tracking
        # and software debounce implementation.
        self._raw_key = None
        self._stable_key = None

        # Store the initialization timestamp in MicroPython ticks.
        self._last_change = time.ticks_ms()

    def read_raw(self):
        """
        Read the raw 16-bit value from the keypad ADC input.

        The ADC measurement represents the voltage produced by the
        keypad resistor network. MicroPython's ``read_u16()`` method
        returns a value in the range 0–65535.

        :return: Raw ADC measurement.
        :rtype: int
        """

        return self.adc.read_u16()

    def read_key(self):
        """
        Convert the raw ADC measurement into a keypad button identifier.

        The measured value is compared with fixed threshold values.
        Each interval corresponds to one of the five physical buttons.

        The thresholds are evaluated in ascending order:

            * ADC value below 51000: button 1.
            * ADC value from 51000 to 52999: button 2.
            * ADC value from 53000 to 54999: button 3.
            * ADC value from 55000 to 57999: button 4.
            * ADC value from 58000 to 61999: button 5.
            * ADC value of 62000 or higher: no button detected.

        :return: Button identifier from 1 to 5, or ``0`` when no button
            is detected.
        :rtype: int

        .. note::
            The thresholds are hardware-dependent. They should be checked
            against the actual keypad module and ADC readings if the
            hardware setup changes.
        """

        # Read the current analog voltage as a 16-bit ADC value.
        value = self.read_raw()

        # Identify the pressed button using the configured ADC thresholds.
        if value < 51000:
            return 1

        elif value < 53000:
            return 2

        elif value < 55000:
            return 3

        elif value < 58000:
            return 4

        elif value < 62000:
            return 5

        # Values outside all button ranges indicate that no button is pressed.
        else:
            return 0

    def was_pressed(self, debounce_ms=20):
        """
        Return the button currently detected by the ADC input.

        The method calls :meth:`read_key` and directly returns its result.
        Despite the method name and the ``debounce_ms`` argument, the
        current implementation does not detect a new press edge and does
        not apply time-based debounce filtering.

        :param debounce_ms: Reserved debounce interval in milliseconds.
            The current implementation does not use this argument.
        :type debounce_ms: int
        :return: Current button identifier from 1 to 5, or ``0`` when
            no button is detected.
        :rtype: int

        .. warning::
            If a button remains pressed while this method is called
            repeatedly, the same button identifier may be returned on
            every call. The main application controls the polling interval,
            but this method itself does not prevent repeated detections.
        """

        # Return the current button state without debounce filtering.
        key = self.read_key()
        return key

