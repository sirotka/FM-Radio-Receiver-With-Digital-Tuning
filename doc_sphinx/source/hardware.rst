Hardware and Pin Connections
============================

Hardware Overview
-----------------

The FM radio receiver is built around the DFRobot Pico Gravity Board
equipped with a Raspberry Pi Pico W microcontroller based on the
RP2040 chip. The application is written in MicroPython.

The system combines an Si4703 FM tuner, a Nokia 5110 LCD display,
an ADKeyboard v3 analog keypad and five additional GPIO buttons.

The block diagram below illustrates the main hardware components
and their connections.

.. figure:: ../../images/blockdiagram.png
   :align: center
   :width: 85%

   Block diagram of the FM radio receiver.

Hardware Connections
--------------------

Circuit Diagram
~~~~~~~~~~~~~~~

The circuit diagram shows the physical connections between
the Raspberry Pi Pico W and the peripheral components.

It includes the Si4703 FM tuner, Nokia 5110 LCD display,
ADKeyboard v3 and five additional GPIO buttons.

.. figure:: ../../images/circuit_diagram_components.png
   :align: center
   :width: 90%

   Circuit diagram of the FM radio receiver.

Nokia 5110 LCD Display
~~~~~~~~~~~~~~~~~~~~~~

The Nokia 5110 LCD display uses the PCD8544 controller
and has a resolution of 84 × 48 pixels.

The display communicates with the Raspberry Pi Pico W
using the SPI0 interface.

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

The display provides information about the current radio
frequency, received station name, volume level and mute state.

Si4703 FM Tuner
~~~~~~~~~~~~~~~

The Si4703 FM tuner is responsible for receiving FM radio
broadcasts. It communicates with the Raspberry Pi Pico W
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

The I2C address is ``0x10`` and the bus operates
at a frequency of 100 kHz.

The receiver operates in the FM band from 87.5 MHz
to 108.0 MHz. RDS information is used to retrieve
radio station names when available.

The 3.5 mm headphone connection provides the audio output.
The connected headphones also serve as the FM antenna.

Analog Keypad
~~~~~~~~~~~~~

The ADKeyboard v3 analog keypad is connected to GPIO26,
which corresponds to ADC0 on the Raspberry Pi Pico W.

It contains five buttons used for volume control,
station seeking and mute functionality.

The application identifies individual buttons
by measuring the analog input voltage.

Additional GPIO Buttons
~~~~~~~~~~~~~~~~~~~~~~~

The project also uses five additional buttons connected
to GPIO pins. They are used to navigate and manage
the list of preset radio stations.

+--------------+--------------+----------------+----------+
| Button Color | Pico W GPIO  | Function       |          |
+==============+==============+================+==========+
| Red          | GP3          | List UP        |          |
+--------------+--------------+----------------+----------+
| Yellow       | GP12         | List DOWN      |          |
+--------------+--------------+----------------+----------+
| Green        | GP15         | BACK           |          |
+--------------+--------------+----------------+----------+
| Blue         | GP14         | SAVE           |          |
+--------------+--------------+----------------+----------+
| White        | GP13         | CHOOSE         |          |
+--------------+--------------+----------------+----------+

All five buttons are configured as inputs with internal pull-up
resistors (``Pin.PULL_UP``).

The buttons are active-low: a pressed button reads as ``0``,
while a released button reads as ``1``.

Input Processing
----------------

The application checks the analog keypad first. If no analog
key is detected, it scans the five additional GPIO buttons.

The GPIO buttons are checked in the following order:

* GP3 – List UP
* GP12 – List DOWN
* GP15 – BACK
* GP14 – SAVE
* GP13 – CHOOSE

This behavior is implemented in the ``getKey()`` function
in ``Integrace/main.py``.
