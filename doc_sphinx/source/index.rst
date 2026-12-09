FM Radio Receiver With Digital Tuning
=====================================

Welcome to the documentation of the FM Radio Receiver project.

The project focuses on the design and implementation of a digital FM radio
receiver based on the Raspberry Pi Pico W microcontroller and the Si4703
FM tuner. The device supports digital frequency tuning, automatic station
search, volume control, mute functionality, and station presets.

The receiver uses a Nokia 5110 LCD with a resolution of 84 × 48 pixels
to display the current frequency, station name obtained through RDS,
and audio volume. User input is handled by one ADKeyboard v3 analog
keypad and five additional GPIO buttons.

The entire application is written in MicroPython.

Project Overview
----------------

The main components of the project are:

* **DFRobot Pico Gravity Board with Raspberry Pi Pico W** – the main
  control unit based on the RP2040 microcontroller.
* **Si4703 FM tuner** – receives FM radio broadcasts in the
  87.5–108.0 MHz frequency range and provides RDS information.
* **Nokia 5110 LCD** – displays the radio status, frequency,
  station name, and volume level.
* **ADKeyboard v3** – provides analog user input for volume control,
  station searching, and mute functionality.
* **Five additional GPIO buttons** – provide navigation and
  management of station presets.

The audio output is provided through a 3.5 mm headphone connection.
The connected headphones also serve as the FM antenna.

Software Architecture
---------------------

The main application is located in ``Integrace/main.py``.
Hardware-related functions are separated into individual libraries
located in ``Integrace/Libraries``:

* ``adkeyboard.py`` – handles input from the ADKeyboard v3 keypad.
* ``nokia5110.py`` – controls the Nokia 5110 LCD and draws the radio screen.
* ``Si4703Library.py`` – communicates with the Si4703 FM tuner.

The main application coordinates these libraries and manages
the radio operation, user input, preset stations, and display updates.

Documentation Contents
----------------------

.. toctree::
   :maxdepth: 2
   :caption: Documentation

   main_application
   hardware
   controls
   testing
   api/modules

Project Repository
------------------

The complete source code, hardware diagrams, and additional project
materials are available in the
`FM Radio Receiver With Digital Tuning repository
<https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning>`_.
