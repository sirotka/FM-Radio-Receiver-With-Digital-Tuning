Testing and Verification
========================

This chapter describes the testing and verification activities performed
during the development of the FM radio receiver.

The individual hardware components were tested separately to verify
their functionality before and during the integration into the final
application.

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
~~~~~~~~~~~~~~~~~~~~~~~~~~~

The Nokia 5110 LCD was tested using the standalone program
``test/test_display.py``.

The test verifies SPI communication and the correct operation
of the display.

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

The ADKeyboard v3 and the additional GPIO buttons were tested
to verify correct input detection and control functionality.

The ADKeyboard v3 uses analog voltage measurements to identify
the five available buttons.

The additional GPIO buttons are used to navigate and manage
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

Instructional videos are also available:

Czech version
~~~~~~~~~~~~~

.. raw:: html

   <a href="https://youtu.be/ILbMItslnFw" target="_blank">
      <img src="https://img.youtube.com/vi/ILbMItslnFw/hqdefault.jpg"
           alt="Czech FM Radio Receiver tutorial"
           style="width: 480px; max-width: 100%; height: auto;">
   </a>

Russian version
~~~~~~~~~~~~~~

.. raw:: html

   <a href="https://youtu.be/LVZH6REYgMs" target="_blank">
      <img src="https://img.youtube.com/vi/LVZH6REYgMs/hqdefault.jpg"
           alt="Russian FM Radio Receiver tutorial"
           style="width: 480px; max-width: 100%; height: auto;">
   </a>


Testing Scope and Limitations
---------------------------------

The tests were performed using standalone programs and individual
hardware demonstrations during development.

They were intended to verify the functionality of the individual
components and support the development of the final integrated
application.

The test programs are not an automated software testing suite.
Most tests require the corresponding hardware components and
a MicroPython-compatible environment.

The file ``test_encoder.py`` belongs to an earlier version
of the project that used a rotary encoder.

The final implementation uses the ADKeyboard v3 and five
additional GPIO buttons instead.
