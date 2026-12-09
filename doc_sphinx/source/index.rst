FM Radio Receiver With Digital Tuning
=====================================

Welcome to the documentation of the FM Radio Receiver project.

This project implements an FM radio receiver using the Raspberry Pi Pico W
microcontroller and the Si4703 FM tuner.

The receiver provides digital station tuning, volume control, preset stations,
and station information displayed on a Nokia 5110 LCD.

Project Overview
----------------

The project consists of three main hardware-related libraries:

* **ADKeyboard** – handles input from the analog keypad.
* **Nokia5110** – controls the Nokia 5110 LCD display.
* **Si4703Library** – communicates with the Si4703 FM radio tuner.

The main application is located in ``Integrace/main.py``.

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