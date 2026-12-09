Hardware and Pin Connections
============================

Hardware Overview
-----------------

The FM radio receiver is built around the Raspberry Pi Pico W
microcontroller. The system combines an FM tuner, an LCD display
and several input devices.

The block diagram below illustrates the main hardware components
and their connections.

.. figure:: ../../images/blockdiagram.png
   :align: center
   :width: 85%

   Block diagram of the FM radio receiver.


The FM radio receiver is built around the Raspberry Pi Pico W.
It uses three main hardware components: a Nokia 5110 LCD display,
an Si4703 FM tuner and an analog keypad. Five additional GPIO
buttons provide user input.

Hardware Connections
--------------------

Circuit Diagram
---------------

The circuit diagram shows the physical connections between
the Raspberry Pi Pico W and the peripheral components.

It includes the Si4703 FM tuner, Nokia 5110 LCD display,
ADKeyboard v3 and the additional GPIO buttons.

.. figure:: ../../images/circuit_diagram_components.png
   :align: center
   :width: 90%

   Circuit diagram of the FM radio receiver.

.. figure:: ../../images/blockdiagram.png
   :align: center
   :width: 85%

   Block diagram of the FM radio receiver.

Nokia 5110 LCD Display
~~~~~~~~~~~~~~~~~~~~~~

The display communicates with the Raspberry Pi Pico W using the SPI0
interface.

+----------------+----------------+
| Display Signal | Pico W GPIO    |
+================+================+
| SCK            | GP18           |
+----------------+----------------+
| MOSI           | GP19           |
+----------------+----------------+
| CS             | GP17           |
+----------------+----------------+
| D/C            | GP16           |
+----------------+----------------+
| RESET          | GP20           |
+----------------+----------------+

The SPI interface is configured with a baud rate of 1 MHz,
polarity 0 and phase 0.

Si4703 FM Tuner
~~~~~~~~~~~~~~~

The Si4703 FM tuner communicates with the Raspberry Pi Pico W
using the I2C0 interface.

+----------------+----------------+
| Tuner Signal   | Pico W GPIO    |
+================+================+
| SDA            | GP4            |
+----------------+----------------+
| SCL            | GP5            |
+----------------+----------------+
| RESET          | GP21           |
+----------------+----------------+
| IRQ            | GP22           |
+----------------+----------------+

The I2C address is ``0x10``.

Analog Keypad
~~~~~~~~~~~~~

The ADKeyboard v3 analog keypad is connected to GPIO26,
which corresponds to ADC0 on the Raspberry Pi Pico W.

It contains five buttons used for volume control, station seeking
and mute functionality. The application identifies individual
buttons by measuring the analog input voltage.

Additional GPIO Buttons
~~~~~~~~~~~~~~~~~~~~~~~

The project also uses five additional buttons connected to GPIO pins.

+-------------+----------------+----------------+
| Button      | Pico W GPIO    | Function       |
+=============+================+================+
| Button 1    | GP3            | List UP        |
+-------------+----------------+----------------+
| Button 2    | GP12           | List DOWN      |
+-------------+----------------+----------------+
| Button 3    | GP15           | BACK           |
+-------------+----------------+----------------+
| Button 4    | GP14           | SAVE           |
+-------------+----------------+----------------+
| Button 5    | GP13           | CHOOSE         |
+-------------+----------------+----------------+

All five buttons are configured as inputs with internal pull-up
resistors (``Pin.PULL_UP``).

The buttons are active-low: a pressed button reads as ``0``,
while a released button reads as ``1``.

The application scans the buttons in the order shown in the table.

Input Processing
----------------

The application checks the analog keypad first. If no analog
key is detected, it scans the five additional GPIO buttons.

This behavior is implemented in the ``getKey()`` function
in ``Integrace/main.py``.