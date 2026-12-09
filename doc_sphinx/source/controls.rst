Controls and User Guide
=======================

The FM radio receiver is controlled using one ADKeyboard v3
analog keypad and five additional GPIO buttons.

Primary Controls
----------------

.. figure:: ../../images/button_controls.png
   :align: center
   :width: 85%

   Overview of the radio control buttons.

The ADKeyboard v3 is connected to ADC0 (GP26) and provides
five buttons for controlling the radio.

+----------------+----------------+
| Button         | Function       |
+================+================+
| Volume UP      | Increase volume|
+----------------+----------------+
| Volume DOWN    | Decrease volume|
+----------------+----------------+
| Station DOWN   | Seek down      |
+----------------+----------------+
| Station UP     | Seek up        |
+----------------+----------------+
| MUTE           | Toggle mute    |
+----------------+----------------+

Volume Control
~~~~~~~~~~~~~~

The volume can be adjusted in steps from 0 to 15.

Pressing Volume UP increases the volume by one step.
Pressing Volume DOWN decreases it by one step.

The current volume is displayed on the Nokia 5110 LCD.

Changing the volume also cancels the MUTE state.

Station Seeking
~~~~~~~~~~~~~~~

The Station UP and Station DOWN buttons start automatic
station seeking in the corresponding direction.

The receiver searches for the next available FM station
using the Si4703 tuner.

Mute
~~~~

The MUTE button temporarily disables audio output by setting
the tuner volume to zero.

The previously selected volume is stored and restored when
MUTE is pressed again.

Preset Management
-----------------

Five additional GPIO buttons are used to navigate and manage
the list of saved radio stations.

+----------------+----------------+
| Button         | Function       |
+================+================+
| List UP        | Move up        |
+----------------+----------------+
| List DOWN      | Move down      |
+----------------+----------------+
| BACK           | Exit browsing  |
+----------------+----------------+
| SAVE           | Save station   |
+----------------+----------------+
| CHOOSE         | Tune selection |
+----------------+----------------+

Browsing Presets
~~~~~~~~~~~~~~~~

List UP and List DOWN move through the saved station list.

Browsing does not immediately change the currently received
radio frequency. The selected preset is only displayed
until the user confirms the selection.

Selecting a Station
~~~~~~~~~~~~~~~~~~~

Pressing CHOOSE tunes the radio to the currently selected
preset station.

Pressing BACK exits preset browsing and returns to the
normal radio display.

Saving a Station
~~~~~~~~~~~~~~~~

Pressing SAVE adds the current station and frequency
to the preset list.

Stations are sorted in ascending order according to
their frequency.

If a station with the same frequency already exists,
its name is updated.

If no RDS station name is available, the frequency
is used as the station name.

Presets are stored in RAM. Newly saved stations are lost
when the device is restarted.

Operating Notes
---------------

The main application checks the analog keypad first.
The GPIO buttons are checked only if no analog key
is detected.

The input polling interval is approximately 200 ms.

Automatic station seeking can temporarily block the main
program while the tuner searches for a station.