Main Application
================

The main application is located in ``Integrace/main.py``. It connects
the hardware components and implements the main radio functionality.

The application runs on a DFRobot Pico Gravity Board equipped with
a Raspberry Pi Pico W microcontroller based on the RP2040 chip.
The software is written in MicroPython.

Software Architecture
---------------------

The application is divided into several modules:

* ``main.py`` – initializes the hardware and implements the main program
  loop, radio controls and preset management.
* ``adkeyboard.py`` – reads input from the ADKeyboard v3 analog keypad.
* ``nokia5110.py`` – controls the Nokia 5110 LCD display.
* ``Si4703Library.py`` – handles communication with the Si4703 FM tuner.

The supporting libraries are located in ``Integrace/Libraries``.
The main application imports these libraries and coordinates their
operation.

Hardware Initialization
-----------------------

At startup, the application initializes the following components:

* **SPI interface** – communication with the Nokia 5110 display.
* **Nokia 5110 LCD** – displays the current radio information.
* **Analog keypad** – reads user input through ADC0 (GP26).
* **Si4703 FM tuner** – receives and controls FM radio stations.
* **GPIO buttons** – provide five additional user controls.

The Nokia 5110 display uses SPI0 with a baud rate of 1 MHz.
The Si4703 tuner communicates through the I2C0 interface
at a frequency of 100 kHz.

The ADKeyboard v3 is connected to ADC0 (GP26).
The five additional buttons use GPIO pins GP3, GP12, GP15,
GP14 and GP13.

Radio Initialization
--------------------

After initializing the hardware, the application initializes
the Si4703 tuner.

The initial radio frequency is set to 98.7 MHz and the initial
volume is set to 8.

The application then reads the current radio information
and refreshes the display.

Main Features
-------------

The application provides the following functionality:

* **Station tuning** – allows the user to select an FM radio frequency.
* **Volume control** – adjusts the tuner volume.
* **Mute control** – enables or disables audio output.
* **Preset stations** – stores and selects predefined stations in RAM.
* **RDS information** – retrieves Program Service (PS) station names.
* **Display updates** – refreshes the LCD with current radio information.

Radio Control
-------------

The radio is controlled using the ADKeyboard v3 analog keypad
and five additional GPIO buttons.

The analog keypad provides the following functions:

* **Yellow** – Volume UP.
* **Red** – Volume DOWN.
* **Green** – Station UP.
* **Blue** – Station DOWN.
* **Black** – MUTE.

The additional GPIO buttons are used to navigate and manage
the preset station list.

Volume Control and MUTE
~~~~~~~~~~~~~~~~~~~~~~~

The volume can be adjusted in steps from 0 to 15.

Pressing Volume UP or Volume DOWN changes the volume by one step.

The MUTE function temporarily sets the tuner volume to zero.
Before muting, the current volume is stored in ``lastVolume``.
Pressing MUTE again restores the previously selected volume.

Changing the volume manually also cancels the MUTE state.

Station Seeking
~~~~~~~~~~~~~~~

The Station UP and Station DOWN buttons start automatic
station seeking in the corresponding direction.

The Si4703 tuner searches for the next available FM station.

The seeking operation is synchronous and can temporarily
block the main program while the tuner searches.
The search operation can take up to approximately five seconds.

Preset Management
-----------------

The application maintains a list of saved radio stations.

Two stations are added to the list at startup:

* KISS – 88.3 MHz
* EVROPA 2 – 105.5 MHz

The list is sorted in ascending order according to frequency.

The additional GPIO buttons provide the following functions:

* **Red (GP3)** – List UP, moves to the previous preset.
* **Yellow (GP12)** – List DOWN, moves to the next preset.
* **Green (GP15)** – BACK, exits preset browsing.
* **Blue (GP14)** – SAVE, saves the current station.
* **White (GP13)** – CHOOSE, tunes the radio to the selected preset.

When browsing the preset list, the selected station is displayed
without immediately changing the currently received frequency.

Pressing CHOOSE tunes the radio to the selected station.
Pressing BACK returns to the normal radio display.

When saving a station, the application uses the available RDS name.
If no station name is available, the frequency is used instead.

If a station with the same frequency already exists, its name
is updated rather than adding a duplicate entry.

Presets are stored in RAM and are lost when the device is restarted
or powered off.

RDS Processing
--------------

The application retrieves station names using the Radio Data System
(RDS) functionality of the Si4703 tuner.

The station name is obtained from Program Service (PS) information.

The application periodically polls the tuner for RDS data.
During normal radio operation, it processes up to four RDS groups
during one polling cycle.

If new station information is available, the display is updated
with the received station name.

When no new station name is available, the previously displayed
name is retained.

RDS polling is paused while the user is browsing the preset list.

Display Updates
---------------

The Nokia 5110 LCD displays the current radio information.

The displayed information includes:

* Current FM frequency.
* Radio station name or ``MANUAL`` when no RDS name is available.
* Current volume level.
* Volume bar.
* MUTE status.

The display is refreshed periodically during normal radio operation.

Main Program Loop
-----------------

The application continuously checks user input and processes
radio controls.

The main loop includes:

* Reading keypad input.
* Checking the state of control buttons.
* Processing tuning and volume commands.
* Updating radio and display information.
* Waiting briefly before the next iteration.

The main loop uses a delay of approximately 50 milliseconds
between iterations.

Timing
~~~~~~

The application uses several timing intervals:

* **50 ms** – delay between main loop iterations.
* **150 ms** – interval for RDS polling and display updates
  during normal radio operation.
* **200 ms** – interval for checking user input.

These intervals help separate input processing from radio
information updates.

Error Handling and Shutdown
---------------------------

The Si4703 initialization is performed inside an exception handler.
If initialization fails, an error message is printed.

When the application is interrupted with ``KeyboardInterrupt``,
the radio is shut down using the tuner shutdown function.

The LCD display is then cleared.

Implementation Note
-------------------

The main application is documented manually rather than imported
using Sphinx autodoc.

This is intentional because importing ``main.py`` initializes
hardware peripherals and starts an infinite main loop. Automatic
module importing would therefore be unsuitable when generating
documentation on a regular computer.
