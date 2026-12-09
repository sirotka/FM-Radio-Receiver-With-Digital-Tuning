
Testing and Verification
========================

This chapter describes the testing and verification activities performed
during the development of the FM radio receiver.

The hardware components were tested individually to verify their
functionality before and during integration into the final application.
The tests were performed using standalone MicroPython programs and
manual hardware demonstrations.

Component Testing
-----------------

Si4703 FM Tuner
~~~~~~~~~~~~~~~

The Si4703 FM tuner was tested using a standalone interactive test
program located in ``test/testFM.py``.

The test verifies the following functionality:

* Initialization of the Si4703 tuner.
* I2C communication with the tuner.
* Manual frequency selection.
* Automatic station seeking in both directions.
* Volume adjustment.
* Retrieval of station names using RDS information.

The test program provides a simple console interface that allows
the user to control the radio and observe the received station
information.

The initial frequency is set to 98.7 MHz and the initial volume
to level 8.

Nokia 5110 LCD Display
~~~~~~~~~~~~~~~~~~~~~

The Nokia 5110 LCD was tested using the standalone program
``test/test_display.py``.

The test verifies SPI communication and the correct operation
of the 84 × 48 pixel display.

Several graphical test patterns are displayed, including:

* A completely cleared display.
* A fully filled display.
* Dot patterns.
* Horizontal and vertical lines.
* A grid and cross pattern.
* Nested rectangles and diagonal lines.

After completing the graphical tests, the program displays
a sample radio screen containing the frequency, station name
and volume level.

The test also checks I2C communication with the Si4703 tuner
to indicate whether the tuner is detected.

ADKeyboard v3 and GPIO Buttons
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The ADKeyboard v3 and the five additional GPIO buttons were tested
to verify correct input detection and control functionality.

The ADKeyboard v3 is connected to ADC0 (GP26) and uses analog
voltage measurements to identify the five available buttons.

The additional GPIO buttons use active-low input signals with
internal pull-up resistors. They are used to navigate and manage
the list of preset radio stations.

The tests focused on verifying that individual button presses
are detected correctly and that the corresponding radio
functions are triggered.

Testing Demonstrations
----------------------

The following videos demonstrate the testing of individual
hardware components.

* **Si4703 FM tuner**

  .. raw:: html

     <video controls preload="metadata" playsinline width="720" style="max-width: 100%;">
        <source src="https://github.com/user-attachments/assets/ea2ce9a2-b096-408e-8b87-1e438e2023f0" type="video/mp4">
        Your browser does not support HTML video.
     </video>

* **ADKeyboard v3**

  .. raw:: html

     <video controls preload="metadata" playsinline width="720" style="max-width: 100%;">
        <source src="https://github.com/user-attachments/assets/13a9ae38-508d-49f2-92bb-47ce1fcfc039" type="video/mp4">
        Your browser does not support HTML video.
     </video>

* **Nokia 5110 LCD**

  .. raw:: html

     <video controls preload="metadata" playsinline width="720" style="max-width: 100%;">
        <source src="https://github.com/user-attachments/assets/d6dd7cca-1e51-40fd-a815-44030a28aa4a" type="video/mp4">
        Your browser does not support HTML video.
     </video>

Additional Instructions
-----------------------

Instructional videos are also available.

Czech version
~~~~~~~~~~~~~

.. image:: https://i.ytimg.com/vi/ILbMItslnFw/hqdefault.jpg
   :target: https://youtu.be/ILbMItslnFw
   :alt: Czech FM Radio Receiver tutorial
   :width: 480px

Russian version
~~~~~~~~~~~~~~

.. image:: https://i.ytimg.com/vi/LVZH6REYgMs/hqdefault.jpg
   :target: https://youtu.be/LVZH6REYgMs
   :alt: Russian FM Radio Receiver tutorial
   :width: 480px

Testing Scope and Limitations
-----------------------------

The tests were performed using standalone programs and individual
hardware demonstrations during development.

They were intended to verify the functionality of the individual
components and support the development of the final integrated
application.

The test programs do not constitute an automated software testing
suite. Most tests require the corresponding hardware components
and a MicroPython-compatible environment.

The file ``test_encoder.py`` belongs to an earlier version
of the project that used a rotary encoder.

The final implementation uses the ADKeyboard v3 and five
additional GPIO buttons instead.
