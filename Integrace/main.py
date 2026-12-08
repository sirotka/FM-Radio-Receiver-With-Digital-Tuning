"""Main application for the Raspberry Pi Pico W FM radio.

This module connects the Si4703 FM tuner, Nokia 5110 LCD, ADC-based keypad,
and additional GPIO buttons. It manages radio tuning, volume, mute, a
RAM-resident station list, and periodic RDS/display updates.

Note:
    The hardware initialization and main loop are executed when this module
    is run. Importing it on a computer without the MicroPython hardware
    modules will therefore not work without suitable mocks.
"""

from machine import SPI, Pin
import time

from adkeyboard import ADKeyboard
from nokia5110 import Nokia5110, draw_radio_screen
from Si4703Library import si4703Radio


# ---------------------------------------------------------------------------
# Hardware initialization
# ---------------------------------------------------------------------------

# Configure SPI0 for communication with the Nokia 5110 display.
spi = SPI(
    0,
    baudrate=1_000_000,
    polarity=0,
    phase=0,
    sck=Pin(18),
    mosi=Pin(19)
)

# Initialize the LCD control pins:
# GP17 = chip select, GP16 = data/command, GP20 = hardware reset.
lcd = Nokia5110(
    spi,
    Pin(17, Pin.OUT),
    Pin(16, Pin.OUT),
    Pin(20, Pin.OUT),
    rotate_180=False
)

# Initialize the ADC keypad connected to GPIO26 (ADC0).
keyboard1 = ADKeyboard(adc_pin=26)

# Initialize the Si4703 FM tuner on I2C0.
# GP4 is SDA, GP5 is SCL, GP21 is reset, and GP22 is the interrupt pin.
radio = si4703Radio(
    0,
    sda_pin=4,
    scl_pin=5,
    i2c_addr=0x10,
    reset_pin=21,
    irq_pin=22
)


# ---------------------------------------------------------------------------
# Radio state and application timing
# ---------------------------------------------------------------------------

# Initial values used by the user interface. The actual tuner values are
# read after the radio has been initialized.
frequency = 995
volume = 10
muted = False
station = "MANUAL"

# Store the last time each periodic task was performed.
lastKeyPress = time.ticks_ms()
keyPressInterval = 200
lastRdsCheck = time.ticks_ms()
rdsPollInterval_ms = 150

# When True, the user is browsing the saved station list rather than listening
# to the currently tuned station. Automatic RDS polling is paused in this mode.
listIsActive = False

# Volume value restored when the radio is unmuted.
LastVolume = 5


# ---------------------------------------------------------------------------
# Preset station list
# ---------------------------------------------------------------------------

# Each station is stored as a tuple: (station name, frequency in 100 kHz units).
# The list is held in RAM and is not preserved after a reset.
stations = []


def add_station(name, freq):
    """Add a preset station and keep the station list sorted by frequency.

    Args:
        name: Display name of the station.
        freq: Frequency in 100 kHz units (for example, 883 means 88.3 MHz).
    """
    stations.append((name, freq))
    stations.sort(key=lambda x: x[1])


# Add the default presets.
add_station("KISS", 883)
add_station("EVROPA 2", 1055)


# ---------------------------------------------------------------------------
# Button input
# ---------------------------------------------------------------------------

# Five additional active-low buttons connected to GPIO pins.
# The order here determines the button number returned by precti_tlacitka().
PINS = [3, 12, 15, 14, 13]
tlacitka = [Pin(pin, Pin.IN, Pin.PULL_UP) for pin in PINS]


def precti_tlacitka():
    """Read the five GPIO buttons.

    The buttons use pull-up resistors, so a pressed button reads as zero.

    Returns:
        int: Button number from 1 to 5, or 0 if no button is pressed.
    """
    # Scan the buttons in list order and return the first pressed button.
    for i, t in enumerate(tlacitka):
        if not t.value():
            return i + 1
    return 0


# Map keypad and GPIO button indexes to application actions.
# Index zero means that no button is pressed.
keyList = [
    [None, "volumeUp", "volumeDown", "stationDown", "stationUp", "mute"],
    [None, "listUp", "listDown", "back", "save", "choose"]
]


def getKey():
    """Return the action name corresponding to the currently pressed button.

    The ADC keypad is checked first. If it reports no key, the GPIO button
    bank is checked.

    Returns:
        str or None: Action identifier, or ``None`` if no button is pressed.
    """
    key = keyList[0][keyboard1.was_pressed()]
    if key is None:
        key = keyList[1][precti_tlacitka()]
    return key


# Supported FM band, represented in 100 kHz units:
# 875 = 87.5 MHz and 1080 = 108.0 MHz.
FM_MIN = 875
FM_MAX = 1080


# ---------------------------------------------------------------------------
# Preset station navigation and management
# ---------------------------------------------------------------------------

def next_station(current_freq, current_station, direction):
    """Find the next valid preset in the requested direction.

    Navigation wraps around at the end of the sorted preset list. Only
    frequencies inside the configured FM band are considered.

    Args:
        current_freq: Currently selected frequency in 100 kHz units.
        current_station: Current station name, returned if no preset is valid.
        direction: ``"up"`` for the next higher preset or ``"down"`` for lower.

    Returns:
        tuple: The selected station name and frequency.
    """
    if not stations:
        return current_station, current_freq

    if direction == "up":
        # The list is sorted in ascending order, so the first higher frequency
        # is the nearest higher preset.
        for name, freq in stations:
            if FM_MIN <= freq <= FM_MAX and freq > current_freq:
                return name, freq

        # Wrap to the lowest valid preset when no higher one exists.
        for name, freq in stations:
            if FM_MIN <= freq <= FM_MAX:
                return name, freq
        return current_station, current_freq

    elif direction == "down":
        # Search backwards to find the nearest lower preset.
        for name, freq in reversed(stations):
            if FM_MIN <= freq <= FM_MAX and freq < current_freq:
                return name, freq

        # Wrap to the highest valid preset when no lower one exists.
        for name, freq in reversed(stations):
            if FM_MIN <= freq <= FM_MAX:
                return name, freq
        return current_station, current_freq

    return current_station, current_freq


def save_station(name, freq):
    """Add the current station to the preset list or update an existing entry.

    If the supplied station name is empty or ``"MANUAL"``, the frequency is
    used to generate a fallback name.

    Args:
        name: Station name to save.
        freq: Frequency in 100 kHz units.

    Returns:
        bool: ``True`` after the station has been added or updated.
    """
    global stations

    # Use the frequency as the label when no RDS station name is available.
    clean_name = name if name and name != "MANUAL" else f"{freq/10.0:.1f} MHz"

    # If this frequency already exists, update its name instead of duplicating it.
    for i, (existing_name, existing_freq) in enumerate(stations):
        if existing_freq == freq:
            stations[i] = (clean_name, freq)
            print(f"Aktualizována stanice: {clean_name} ({freq/10.0} MHz)")
            return True

    # Otherwise, add a new preset and restore ascending frequency order.
    stations.append((clean_name, freq))
    stations.sort(key=lambda x: x[1])
    print(f"Uložena nová stanice: {clean_name} ({freq/10.0} MHz)")
    return True


# ---------------------------------------------------------------------------
# Radio data and display updates
# ---------------------------------------------------------------------------

def getStation(oldStation):
    """Read the station name from RDS, retaining the previous name if absent.

    Args:
        oldStation: Previously displayed station name.

    Returns:
        str: Newly received RDS station name, or ``oldStation`` if unavailable.
    """
    station = radio.si4703PollStationName(max_groups=4)
    if station:
        return station
    else:
        return oldStation


def UpdateData():
    """Refresh the global frequency, station name, and volume from the tuner."""
    global frequency
    frequency = radio.si4703GetChannel()

    global station
    station = getStation(station)

    global volume
    volume = radio.si4703GetVolume()


def update_display(updateData=True):
    """Refresh the LCD, optionally reading fresh values from the tuner.

    Args:
        updateData: If ``True``, call :func:`UpdateData` before drawing.
            Set to ``False`` when the display should show locally selected
            preset-list values without querying the tuner.
    """
    if updateData:
        UpdateData()

    draw_radio_screen(
        lcd,
        freq=frequency/10.0,
        station=station,
        volume=volume,
        si4703_ok=True,
        muted=muted
    )


# ---------------------------------------------------------------------------
# User input handling
# ---------------------------------------------------------------------------

def radioControlByKeyboard(key):
    """Execute the radio action associated with a button press.

    Supported actions control volume, seek to another station, mute/unmute,
    browse saved presets, save the current selection, and tune to a selected
    preset.

    Args:
        key: Action identifier returned by :func:`getKey`, or ``None``.
    """
    global muted
    global lastVolume
    global station
    global frequency
    global listIsActive

    if key == "volumeUp":
        muted = False
        radio.si4703SetVolume(volume + 1)
        update_display()
        print("Volume:", volume)

    # Decrease the tuner volume.
    elif key == "volumeDown":
        muted = False
        radio.si4703SetVolume(volume - 1)
        update_display()
        print("Volume:", volume)

    # Search for the next higher receivable station.
    elif key == "stationUp":
        radio.si4703SeekUp()
        update_display()

    # Search for the next lower receivable station.
    elif key == "stationDown":
        radio.si4703SeekDown()
        update_display()

    # Toggle mute. The current volume is saved before setting volume to zero.
    elif key == "mute":
        muted = not muted
        if muted:
            lastVolume = radio.si4703GetVolume()
            radio.si4703SetVolume(0)
        else:
            radio.si4703SetVolume(lastVolume)

        update_display(updateData=False)
        print("Muted: ", muted)

    # Browse upwards through the saved preset list without tuning the radio.
    if key == "listUp":
        listIsActive = True
        station, frequency = next_station(frequency, station, "up")
        update_display(updateData=False)

    # Browse downwards through the saved preset list.
    elif key == "listDown":
        listIsActive = True
        station, frequency = next_station(frequency, station, "down")
        update_display(updateData=False)

    # Leave preset browsing and return to the current tuner information.
    elif key == "back":
        listIsActive = False
        update_display()

    # Save the currently displayed station in the in-memory preset list.
    elif key == "save":
        save_station(station, frequency)

    # Tune the Si4703 to the selected preset and leave list browsing mode.
    elif key == "choose":
        radio.si4703SetChannel(frequency)
        listIsActive = False
        update_display()


# ---------------------------------------------------------------------------
# Radio startup
# ---------------------------------------------------------------------------

print("FM Radio")
print("Initializing Si4703...")

try:
    # Initialize the tuner, tune to 98.7 MHz, and set the initial volume.
    radio.si4703Init()
    radio.si4703SetChannel(987)  # 98.7 MHz
    radio.si4703SetVolume(8)
    UpdateData()

except Exception as error:
    # Report initialization errors and continue to the user interface.
    print(
        "Si4703 error:",
        error
    )


# Print a simple text diagram showing the keypad and GPIO button layout.
print()
print("            Keyboard                                           Buttons                            ")
print("   ________            ________                                                                   ")
print("  /        \\          /        \\                                                                  ")
print(" |  Volume  |        | Station  |                                                                 ")
print(" |    UP    |        |    UP    |                                                                 ")
print("  \\________/ ________ \\________/    ________     ________     ________     ________     ________  ")
print("            /        \\             /        \\   /        \\   /        \\   /        \\   /        \\ ")
print("           |   Mute   |           |   List   | |   List   | |  Choose  | |   Save   | |   Back   |")
print("           |          |           |    UP    | |   DOWN   | |          | |          | |          |")
print("   ________ \\________/ ________    \\________/   \\________/   \\________/   \\________/   \\________/ ")
print("  /        \\          /        \\                                                                  ")
print(" |  Volume  |        | Station  |                                                                 ")
print(" |   DOWN   |        |   DOWN   |                                                                 ")
print("  \\________/          \\________/                                                                  ")
print()


# Draw the initial screen after startup.
update_display()


# ---------------------------------------------------------------------------
# Main application loop and shutdown
# ---------------------------------------------------------------------------

try:
    while True:
        # Keep the loop responsive while limiting unnecessary CPU usage.
        time.sleep(0.05)
        currentTime = time.ticks_ms()

        # Periodically refresh tuner information and the LCD. RDS polling is
        # paused while the user is browsing the preset list.
        if (time.ticks_diff(currentTime, lastRdsCheck) >= rdsPollInterval_ms) and listIsActive == False:
            lastRdsCheck = currentTime
            update_display(updateData=True)

        # Poll the controls at the configured interval to reduce repeated
        # processing of a held button.
        if time.ticks_diff(currentTime, lastKeyPress) >= keyPressInterval:
            lastKeyPress = currentTime
            radioControlByKeyboard(getKey())

except KeyboardInterrupt:
    # Shut down the tuner and clear the LCD when the user interrupts the loop.
    radio.si4703ShutDown()

    lcd.fill(0)
    lcd.show()

    print("\\nProgram stopped.")

