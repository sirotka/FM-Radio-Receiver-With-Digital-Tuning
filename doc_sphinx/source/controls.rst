
Controls and User Guide
=======================

The FM radio receiver is controlled using one ADKeyboard v3
analog keypad and five additional GPIO buttons.

Primary Controls
----------------

.. figure:: ../../images/Popis_ADKeyboard.png
   :align: center
   :width: 85%

   ADKeyboard v3 with color-coded control buttons.

The ADKeyboard v3 is connected to ADC0 (GP26) and provides
five buttons for controlling the main radio functions.

+--------------+--------------+----------------+
| Button Color | Button       | Function       |
+==============+==============+================+
| Yellow       | Volume UP    | Increase volume|
+--------------+--------------+----------------+
| Red          | Volume DOWN  | Decrease volume|
+--------------+--------------+----------------+
| Green        | Station UP   | Seek up        |
+--------------+--------------+----------------+
| Blue         | Station DOWN | Seek down      |
+--------------+--------------+----------------+
| Black        | MUTE         | Toggle mute    |
+--------------+--------------+----------------+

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

The seeking operation may temporarily block the main program
while the tuner searches for a station.

Mute
~~~~

The MUTE button temporarily disables audio output by setting
the tuner volume to zero.

The previously selected volume is stored and restored when
MUTE is pressed again.

Preset Management
-----------------

.. figure:: ../../images/button_controls.png
   :align: center
   :width: 85%

   Overview of the five GPIO buttons used for preset management.

Five additional GPIO buttons are used to navigate and manage
the list of saved radio stations.

The buttons use active-low input signals with internal
pull-up resistors.

+--------------+--------------+----------------+----------+
| Button Color | Button       | Function       | GPIO Pin |
+==============+==============+================+==========+
| Red          | List UP      | Move up        | GP3      |
+--------------+--------------+----------------+----------+
| Yellow       | List DOWN    | Move down      | GP12     |
+--------------+--------------+----------------+----------+
| Green        | BACK         | Exit browsing  | GP15     |
+--------------+--------------+----------------+----------+
| Blue         | SAVE         | Save station   | GP14     |
+--------------+--------------+----------------+----------+
| White        | CHOOSE       | Tune selection | GP13     |
+--------------+--------------+----------------+----------+

Browsing Presets
~~~~~~~~~~~~~~~~

List UP and List DOWN move through the saved station list.

Browsing does not immediately change the currently received
radio frequency. The selected preset is displayed until
the user confirms the selection.

Selecting a Station
~~~~~~~~~~~~~~~~~~~

Pressing CHOOSE tunes the radio to the currently selected
preset station.

Pressing BACK exits preset browsing and returns to the
normal radio display without selecting a different station.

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
when the device is restarted or powered off.

Operating Notes
---------------

The main application checks the analog keypad first.
The GPIO buttons are checked only if no analog key
is detected.

The input polling interval is approximately 200 ms.

Automatic station seeking can temporarily block the main
program while the tuner searches for a station.
