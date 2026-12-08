"""
MicroPython driver for the Si4703 FM radio tuner.

This module provides a class for controlling the Si4703 FM tuner through
the I2C bus. It implements device initialization, channel tuning, station
seeking, volume control, RDS Program Service (PS) name decoding, register
access, and device shutdown.

The driver uses the ``machine.I2C`` and ``machine.Pin`` interfaces provided
by MicroPython.

Typical hardware connections used by the project:

    * I2C SDA: GP4
    * I2C SCL: GP5
    * Reset: GP21
    * IRQ: GP22 (configured as an input; the current application polls
      the tuner status registers instead of using an interrupt handler)

The project creates the driver as follows::

    radio = si4703Radio(
        0,
        sda_pin=4,
        scl_pin=5,
        i2c_addr=0x10,
        reset_pin=21,
        irq_pin=22
    )

Notes:
    * The I2C bus is initialized at 100 kHz.
    * The channel values used by this driver are expressed in tenths of MHz.
      For example, 98.7 MHz is passed as ``987``.
    * The volume range supported by the driver is 0–15.
    * The RDS decoder implemented here extracts the eight-character
      Program Service (PS) name from RDS group types 0A and 0B.
"""

import time
from machine import Pin


class si4703Radio:
    """
    Control an Si4703 FM tuner over an I2C bus.

    The class stores a local copy of the Si4703 register map. Methods read
    registers from the tuner before modifying them and write the relevant
    configuration registers back to the device.

    RDS Program Service characters are collected in an eight-character
    buffer. A bit mask records which character positions have been received.

    :ivar i2c_id: Identifier of the MicroPython I2C peripheral.
    :vartype i2c_id: int
    :ivar sda_pin_num: GPIO number used for I2C SDA.
    :vartype sda_pin_num: int
    :ivar scl_pin_num: GPIO number used for I2C SCL.
    :vartype scl_pin_num: int
    :ivar i2c_addr: Seven-bit I2C address used by the tuner.
    :vartype i2c_addr: int
    :ivar i2c: Initialized I2C peripheral object, or ``None`` before
        initialization.
    :ivar reset_pin: Reset GPIO object, or ``None`` when no reset pin is used.
    :ivar irq_pin: IRQ GPIO input object, or ``None`` when no IRQ pin is used.
    :ivar si4703_registers: Local cache containing all 16 16-bit registers.
    :ivar si4703_rds_ps: Eight-character RDS Program Service buffer.
    :ivar si4703_rds_ps_mask: Bit mask indicating which PS character
        positions have been received.
    """

    # ------------------------------------------------------------------
    # Si4703 register addresses
    # ------------------------------------------------------------------
    # The Si4703 exposes 16 registers. The addresses below identify the
    # registers in the device's register map.

    SI4703_DEVICEID = 0x00
    SI4703_CHIPID = 0x01
    SI4703_POWERCFG = 0x02
    SI4703_CHANNEL = 0x03
    SI4703_SYSCONFIG1 = 0x04
    SI4703_SYSCONFIG2 = 0x05
    SI4703_SYSCONFIG3 = 0x06
    SI4703_TEST1 = 0x07
    SI4703_TEST2 = 0x08
    SI4703_BOOTCONFIG = 0x09
    SI4703_STATUSRSSI = 0x0A
    SI4703_READCHAN = 0x0B
    SI4703_RDSA = 0x0C
    SI4703_RDSB = 0x0D
    SI4703_RDSC = 0x0E
    SI4703_RDSD = 0x0F

    # ------------------------------------------------------------------
    # POWERCFG register bit positions
    # ------------------------------------------------------------------
    # These constants contain bit positions, not bit masks. A bit is
    # selected with an expression such as (1 << SI4703_SEEK).

    SI4703_SMUTE = 15
    SI4703_DMUTE = 14
    SI4703_SKMODE = 10
    SI4703_SEEKUP = 9
    SI4703_SEEK = 8
    SI4703_ENABLE = 0

    # CHANNEL register bit position.
    SI4703_TUNE = 15

    # ------------------------------------------------------------------
    # SYSCONFIG1 register bit positions
    # ------------------------------------------------------------------

    SI4703_RDSIEN = 15
    SI4703_STCIEN = 14
    SI4703_RDS = 12
    SI4703_DE = 11
    SI4703_BLNDADJ = 6
    SI4703_GPIO3 = 4
    SI4703_GPIO2 = 2
    SI4703_GPIO1 = 0

    # ------------------------------------------------------------------
    # SYSCONFIG2 register bit positions and masks
    # ------------------------------------------------------------------

    SI4703_SEEKTH = 8
    SI4703_SPACE1 = 5
    SI4703_SPACE0 = 4
    SI4703_VOLUME_MASK = 0x000F

    # SYSCONFIG3 register bit positions.
    SI4703_SKSNR = 4
    SI4703_SKCNT = 0

    # TEST1 register bit positions.
    SI4703_AHIZEN = 14
    SI4703_XOSCEN = 15

    # ------------------------------------------------------------------
    # STATUSRSSI register bit positions
    # ------------------------------------------------------------------

    SI4703_RDSR = 15
    SI4703_STC = 14
    SI4703_SFBL = 13
    SI4703_AFCRL = 12
    SI4703_RDSS = 11
    SI4703_STEREO = 8

    # READCHAN register mask.
    SI4703_READCHAN_MASK = 0x03FF

    # ------------------------------------------------------------------
    # RDS decoding constants
    # ------------------------------------------------------------------

    # Bit offset used to extract the RDS group type from register RDSB.
    SI4703_GROUPTYPE_OFFST = 11

    # Mask used to extract the segment index of a type 0 group.
    SI4703_TYPE0_INDEX_MASK = 0x0003

    # Mask reserved for extracting the segment index of a type 2 group.
    SI4703_TYPE2_INDEX_MASK = 0x000F

    # Direction values used by si4703Seek().
    SI4703_SEEK_DOWN = 0
    SI4703_SEEK_UP = 1

    def __init__(
        self,
        i2c_id,
        sda_pin,
        scl_pin,
        i2c_addr=0x10,
        reset_pin=15,
        irq_pin=None
    ):
        """
        Create an Si4703 driver instance and configure its GPIO objects.

        This constructor stores the I2C configuration and creates the reset
        and optional IRQ pin objects. It does not initialize the I2C bus or
        communicate with the tuner; call :meth:`si4703Init` to initialize
        the device.

        :param i2c_id: Identifier of the hardware I2C peripheral.
        :type i2c_id: int
        :param sda_pin: GPIO number connected to the tuner's SDA/SDIO pin.
        :type sda_pin: int
        :param scl_pin: GPIO number connected to the tuner's SCL/SCLK pin.
        :type scl_pin: int
        :param i2c_addr: I2C address of the tuner. Defaults to ``0x10``.
        :type i2c_addr: int
        :param reset_pin: GPIO number connected to the tuner's reset pin.
            Set to ``None`` to omit hardware reset control. Defaults to 15.
        :type reset_pin: int or None
        :param irq_pin: Optional GPIO number connected to the tuner's IRQ
            output. When provided, the pin is configured as an input with
            an internal pull-up resistor. Defaults to ``None``.
        :type irq_pin: int or None
        :return: None.
        :rtype: None
        """

        # Store the I2C peripheral configuration for later initialization.
        self.i2c_id = i2c_id
        self.sda_pin_num = sda_pin
        self.scl_pin_num = scl_pin
        self.i2c_addr = i2c_addr

        # The I2C object is created by si4703Init().
        self.i2c = None

        # Configure the optional hardware reset output.
        self.reset_pin = (
            Pin(reset_pin, Pin.OUT) if reset_pin is not None else None
        )

        # Configure the optional IRQ input with an internal pull-up.
        self.irq_pin = (
            Pin(irq_pin, Pin.IN, Pin.PULL_UP) if irq_pin is not None else None
        )

        # Local cache for all 16 16-bit Si4703 registers.
        self.si4703_registers = [0] * 16

        # The RDS Program Service name consists of eight characters.
        self.si4703_rds_ps = [' '] * 8

        # Each bit represents whether the corresponding PS character
        # position has been received at least once.
        self.si4703_rds_ps_mask = 0x00

    def _clearRDS(self):
        """
        Clear the local RDS Program Service buffer and its validity mask.

        All eight character positions are reset to spaces. The mask is reset
        to zero, indicating that no character position has yet been received
        for the current station.

        This helper is called after initialization and before operations
        that may change the received station.

        :return: None.
        :rtype: None
        """

        self.si4703_rds_ps = [' '] * 8
        self.si4703_rds_ps_mask = 0x00

    def si4703Init(self):
        """
        Initialize the I2C interface and configure the Si4703 tuner.

        The initialization sequence performs the following operations:

            1. Set SDA low and SCL high before entering two-wire mode.
            2. Perform a hardware reset when a reset pin is configured.
            3. Release SDA and SCL and configure the I2C peripheral.
            4. Clear the local RDS buffer.
            5. Enable the tuner's oscillator through the TEST1 register.
            6. Enable the device and configure RDS, de-emphasis, GPIO,
               seek threshold, channel spacing, and seek parameters.
            7. Write the configuration registers to the tuner.

        The I2C bus is configured for 100 kHz operation. The channel spacing
        is configured for 100 kHz, and the de-emphasis setting is 50
        microseconds, as commonly used in Europe.

        The method sets the tuner's initial volume to 1. The main application
        may subsequently select a different listening volume.

        :return: None.
        :rtype: None

        .. note::
            This method uses blocking delays during reset and oscillator
            startup. It must be called before any other method that accesses
            the I2C peripheral.
        """

        from machine import I2C

        # 1. Prepare the pin levels for the Si4703 two-wire (I2C) mode.
        Pin(self.sda_pin_num, Pin.OUT, value=0)
        Pin(self.scl_pin_num, Pin.OUT, value=1)
        time.sleep_ms(10)

        # 2. Perform a hardware reset when a reset pin is available.
        if self.reset_pin:
            self.reset_pin.value(0)
            time.sleep_ms(100)
            self.reset_pin.value(1)
            time.sleep_ms(100)

        # 3. Release the bus pins and enable their pull-up resistors before
        #    assigning them to the hardware I2C peripheral.
        Pin(self.sda_pin_num, Pin.IN, Pin.PULL_UP)
        Pin(self.scl_pin_num, Pin.IN, Pin.PULL_UP)
        time.sleep_ms(10)

        # 4. Create the hardware I2C interface with a 100 kHz clock.
        self.i2c = I2C(
            self.i2c_id,
            sda=Pin(self.sda_pin_num),
            scl=Pin(self.scl_pin_num),
            freq=100000
        )
        time.sleep_ms(50)

        # Start with an empty RDS Program Service name.
        self._clearRDS()

        # 5. Read the current register map, enable the oscillator, and
        #    write the TEST1 register configuration to the tuner.
        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_TEST1] = 0x8100
        self.si4703WriteRegisters()
        time.sleep_ms(500)

        # 6. Enable the tuner and configure the required operating features.
        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_POWERCFG] = 0x4001

        # Enable RDS reception.
        self.si4703_registers[self.SI4703_SYSCONFIG1] |= (
            1 << self.SI4703_RDS
        )

        # Select 50 us de-emphasis for the European broadcast standard.
        self.si4703_registers[self.SI4703_SYSCONFIG1] |= (
            1 << self.SI4703_DE
        )

        # Configure GPIO2 according to the project's tuner configuration.
        self.si4703_registers[self.SI4703_SYSCONFIG1] |= (
            1 << self.SI4703_GPIO2
        )

        # Enable the seek/tune complete interrupt output when an IRQ pin
        # has been configured. The current application still polls STC
        # by reading STATUSRSSI.
        if self.irq_pin:
            self.si4703_registers[self.SI4703_SYSCONFIG1] |= (
                1 << self.SI4703_STCIEN
            )

        # Configure the seek signal threshold.
        self.si4703_registers[self.SI4703_SYSCONFIG2] |= (
            0x19 << self.SI4703_SEEKTH
        )

        # Select 100 kHz channel spacing (used in the European FM band).
        self.si4703_registers[self.SI4703_SYSCONFIG2] |= (
            1 << self.SI4703_SPACE0
        )

        # Clear the four volume bits and set the initial volume to 1.
        self.si4703_registers[self.SI4703_SYSCONFIG2] &= 0xFFF0
        self.si4703_registers[self.SI4703_SYSCONFIG2] |= 0x0001

        # Configure seek SNR and seek count parameters.
        self.si4703_registers[self.SI4703_SYSCONFIG3] |= (
            0x04 << self.SI4703_SKSNR
        )
        self.si4703_registers[self.SI4703_SYSCONFIG3] |= (
            0x08 << self.SI4703_SKCNT
        )

        # Send the final configuration to the Si4703.
        self.si4703WriteRegisters()
        time.sleep_ms(110)

    def si4703SeekUp(self):
        """
        Search for the next available station in the upward direction.

        This is a convenience wrapper around :meth:`si4703Seek` using
        the ``SI4703_SEEK_UP`` direction.

        :return: None.
        :rtype: None
        """

        self.si4703Seek(self.SI4703_SEEK_UP)

    def si4703SeekDown(self):
        """
        Search for the next available station in the downward direction.

        This is a convenience wrapper around :meth:`si4703Seek` using
        the ``SI4703_SEEK_DOWN`` direction.

        :return: None.
        :rtype: None
        """

        self.si4703Seek(self.SI4703_SEEK_DOWN)

    def si4703Seek(self, seek_direction):
        """
        Start an automatic station search and wait for its completion.

        The method selects the search direction, sets the SEEK bit in the
        POWERCFG register, and polls the STATUSRSSI register until the STC
        (Seek/Tune Complete) bit is set or the five-second timeout expires.

        After the operation, the SEEK bit is cleared and the updated
        register values are written to the tuner.

        :param seek_direction: Search direction. Use ``SI4703_SEEK_UP``
            for upward search or ``SI4703_SEEK_DOWN`` for downward search.
        :type seek_direction: int
        :return: None.
        :rtype: None

        .. note::
            This is a blocking operation. The method checks the tuner every
            20 ms and may block for up to approximately five seconds.
        """

        # Clear the previous station name because the tuner is about to
        # search for a different station.
        self._clearRDS()

        # Read the current register values before changing POWERCFG.
        self.si4703ReadRegisters()

        # Enable the seek mode.
        self.si4703_registers[self.SI4703_POWERCFG] |= (
            1 << self.SI4703_SKMODE
        )

        # Select the requested search direction.
        if seek_direction == self.SI4703_SEEK_DOWN:
            self.si4703_registers[self.SI4703_POWERCFG] &= ~(
                1 << self.SI4703_SEEKUP
            )
        else:
            self.si4703_registers[self.SI4703_POWERCFG] |= (
                1 << self.SI4703_SEEKUP
            )

        # Start the seek operation.
        self.si4703_registers[self.SI4703_POWERCFG] |= (
            1 << self.SI4703_SEEK
        )
        self.si4703WriteRegisters()

        # Poll STATUSRSSI until the STC bit is set or the timeout expires.
        start_time = time.ticks_ms()
        while True:
            self.si4703ReadRegisters()

            if (
                self.si4703_registers[self.SI4703_STATUSRSSI]
                & (1 << self.SI4703_STC)
            ) != 0:
                break

            if time.ticks_diff(time.ticks_ms(), start_time) > 5000:
                break

            time.sleep_ms(20)

        # Clear the SEEK bit after completion or timeout.
        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_POWERCFG] &= ~(
            1 << self.SI4703_SEEK
        )
        self.si4703WriteRegisters()

    def si4703SetChannel(self, channel):
        """
        Tune the receiver to a specified FM channel.

        The input value is expressed in tenths of MHz. For example,
        ``987`` represents 98.7 MHz and ``1034`` represents 103.4 MHz.

        The Si4703 CHANNEL register stores a channel index relative to the
        configured lower band limit of 87.5 MHz. This method converts the
        supplied frequency value to that channel index, sets the TUNE bit,
        and waits for the STC (Seek/Tune Complete) flag.

        :param channel: Target frequency in tenths of MHz, for example
            ``987`` for 98.7 MHz.
        :type channel: int
        :return: None.
        :rtype: None

        .. note::
            The operation blocks while polling the STATUSRSSI register.
            Polling occurs every 20 ms and stops when STC is set or after
            the five-second timeout.
        """

        # Clear the previous station name because the tuned station changes.
        self._clearRDS()

        # Convert the frequency (in tenths of MHz) to the Si4703 channel
        # index relative to the 87.5 MHz lower band limit.
        new_channel = int((channel * 10 - 8750) / 10)

        # Read the current register values before modifying CHANNEL.
        self.si4703ReadRegisters()

        # Clear the channel field while preserving the other register bits.
        self.si4703_registers[self.SI4703_CHANNEL] &= 0xFE00

        # Write the new channel index.
        self.si4703_registers[self.SI4703_CHANNEL] |= new_channel

        # Start the tuning operation.
        self.si4703_registers[self.SI4703_CHANNEL] |= (
            1 << self.SI4703_TUNE
        )
        self.si4703WriteRegisters()

        # Poll STATUSRSSI until the STC bit is set or the timeout expires.
        start_time = time.ticks_ms()
        while True:
            self.si4703ReadRegisters()

            if (
                self.si4703_registers[self.SI4703_STATUSRSSI]
                & (1 << self.SI4703_STC)
            ) != 0:
                break

            if time.ticks_diff(time.ticks_ms(), start_time) > 5000:
                break

            time.sleep_ms(20)

        # Clear the TUNE bit after completion or timeout.
        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_CHANNEL] &= ~(
            1 << self.SI4703_TUNE
        )
        self.si4703WriteRegisters()

    def si4703SetVolume(self, volume):
        """
        Set the digital audio volume of the Si4703 tuner.

        The volume value is limited to the range 0–15 and written to the
        four least significant bits of the SYSCONFIG2 register.

        :param volume: Requested volume level. Values below 0 are clamped
            to 0 and values above 15 are clamped to 15.
        :type volume: int
        :return: None.
        :rtype: None
        """

        # Read the current register values to preserve unrelated settings.
        self.si4703ReadRegisters()

        # Clamp the requested volume to the valid four-bit range.
        volume = max(0, min(15, volume))

        # Clear the current volume field.
        self.si4703_registers[self.SI4703_SYSCONFIG2] &= 0xFFF0

        # Insert the new volume value into the lower four bits.
        self.si4703_registers[self.SI4703_SYSCONFIG2] |= volume

        # Write the modified configuration registers to the tuner.
        self.si4703WriteRegisters()

    def si4703GetVolume(self):
        """
        Read the current digital volume setting from the tuner.

        The method reads the register map and extracts the four volume bits
        from SYSCONFIG2.

        :return: Current volume level in the range 0–15.
        :rtype: int
        """

        self.si4703ReadRegisters()
        return (
            self.si4703_registers[self.SI4703_SYSCONFIG2]
            & self.SI4703_VOLUME_MASK
        )

    def si4703GetChannel(self):
        """
        Read the currently tuned FM frequency.

        The method extracts the channel index from READCHAN and adds the
        87.5 MHz band offset. The returned value is expressed in tenths
        of MHz; for example, ``987`` represents 98.7 MHz.

        :return: Current tuned frequency in tenths of MHz.
        :rtype: int
        """

        self.si4703ReadRegisters()
        return (
            self.si4703_registers[self.SI4703_READCHAN]
            & self.SI4703_READCHAN_MASK
        ) + 875

    def si4703UpdateRDS(self, max_groups=4):
        """
        Read available RDS groups and update the Program Service buffer.

        The method checks the RDSR (RDS Ready) flag in STATUSRSSI. When
        a new RDS group is available, registers RDSB and RDSD are read.
        Group types 0A and 0B are processed because they contain the
        eight-character Program Service (PS) station name.

        Each accepted group provides two characters. The segment index
        determines the positions at which those characters are stored
        in the local eight-character buffer.

        :param max_groups: Maximum number of available RDS groups to
            process during this call. Defaults to 4.
        :type max_groups: int
        :return: ``True`` if at least one supported PS group updated the
            buffer; otherwise ``False``.
        :rtype: bool

        .. note::
            This method does not wait for future RDS data. It processes
            only groups that are already available when the registers
            are read.
        """

        updated = False

        # Process no more than the requested number of RDS groups.
        for _ in range(max_groups):
            self.si4703ReadRegisters()
            status = self.si4703_registers[self.SI4703_STATUSRSSI]

            # Stop when the tuner has no unread RDS group.
            if (status & (1 << self.SI4703_RDSR)) == 0:
                break

            # Read the RDS group information and its data field.
            rds_b = self.si4703_registers[self.SI4703_RDSB]
            rds_d = self.si4703_registers[self.SI4703_RDSD]

            # Extract the five-bit RDS group type from register RDSB.
            group_type = (
                rds_b >> self.SI4703_GROUPTYPE_OFFST
            ) & 0x1F

            # RDS group types 0A and 0B carry the station's PS name.
            # Each segment contains two characters.
            if group_type in (0, 1):
                idx = (
                    rds_b & self.SI4703_TYPE0_INDEX_MASK
                ) * 2

                # Extract the two seven-bit character codes from RDSD.
                c1_code = (rds_d >> 8) & 0x7F
                c2_code = rds_d & 0x7F

                # Convert printable ASCII codes to characters.
                # Non-printable values are represented by a space.
                c1 = chr(c1_code) if 32 <= c1_code <= 126 else ' '
                c2 = chr(c2_code) if 32 <= c2_code <= 126 else ' '

                # Store both characters if the segment index is valid.
                if idx + 1 < 8:
                    self.si4703_rds_ps[idx] = c1
                    self.si4703_rds_ps[idx + 1] = c2

                    # Mark both character positions as received.
                    self.si4703_rds_ps_mask |= (
                        (1 << idx) | (1 << (idx + 1))
                    )
                    updated = True

        return updated

    def si4703GetStationName(self, timeout_ms=400):
        """
        Wait for and return the current station's RDS Program Service name.

        The method repeatedly processes available RDS groups until all
        eight PS character positions have been received or the timeout
        expires. It then joins the current buffer, removes leading and
        trailing whitespace, and returns the resulting string.

        :param timeout_ms: Maximum time to wait for the eight PS character
            positions, in milliseconds. Defaults to 400 ms.
        :type timeout_ms: int
        :return: The assembled station name, or ``None`` if the buffer
            contains no non-whitespace characters.
        :rtype: str or None

        .. note::
            If the timeout expires before all eight positions are
            received, a non-empty partial station name may be returned.
            This method is blocking for up to ``timeout_ms`` milliseconds.
        """

        start = time.ticks_ms()

        # Continue polling until the timeout expires or all eight
        # character positions have been received at least once.
        while time.ticks_diff(time.ticks_ms(), start) < timeout_ms:
            self.si4703UpdateRDS(max_groups=4)

            # A mask of 0xFF means that all eight PS positions are valid.
            if self.si4703_rds_ps_mask == 0xFF:
                break

            time.sleep_ms(25)

        # Join the character buffer and remove surrounding whitespace.
        name = "".join(self.si4703_rds_ps).strip()
        return name if name else None

    def si4703PollStationName(self, max_groups=4):
        """
        Perform a non-waiting RDS check and return the current PS name.

        The method processes up to ``max_groups`` RDS groups that are
        already available and immediately returns the current contents
        of the local Program Service buffer.

        Unlike :meth:`si4703GetStationName`, this method does not wait
        for the remaining characters to arrive.

        :param max_groups: Maximum number of available RDS groups to
            process. Defaults to 4.
        :type max_groups: int
        :return: The currently assembled station name, or ``None`` if
            the buffer contains no non-whitespace characters.
        :rtype: str or None

        .. note::
            A partially assembled station name may be returned.
            The method avoids a time-based wait, but it still performs
            synchronous I2C register reads.
        """

        self.si4703UpdateRDS(max_groups=max_groups)
        name = "".join(self.si4703_rds_ps).strip()
        return name if name else None

    def si4703ShutDown(self):
        """
        Write the shutdown configuration to the Si4703 tuner.

        The method reads the current register map, places the TEST1,
        POWERCFG, and SYSCONFIG1 registers into the shutdown values used
        by this driver, and writes the configuration to the device.

        :return: None.
        :rtype: None

        .. note::
            The I2C interface must have been initialized before this
            method is called.
        """

        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_TEST1] = 0x7C04
        self.si4703_registers[self.SI4703_POWERCFG] = 0x002A
        self.si4703_registers[self.SI4703_SYSCONFIG1] = 0x0041
        self.si4703WriteRegisters()

    def si4703WriteRegisters(self):
        """
        Write the writable configuration registers to the Si4703.

        The driver writes six consecutive 16-bit registers, starting at
        register address 0x02 and ending at register address 0x07. Each
        register is serialized in big-endian byte order, producing a
        12-byte buffer that is transmitted over I2C.

        :return: None.
        :rtype: None

        .. note::
            This method writes the register range 0x02–0x07 only.
            The local register cache is not modified by the write itself.
        """

        # The Si4703 write sequence contains six 16-bit registers:
        # POWERCFG, CHANNEL, SYSCONFIG1, SYSCONFIG2, SYSCONFIG3, and TEST1.
        buf = bytearray(12)

        for i in range(6):
            val = self.si4703_registers[i + 2]

            # Serialize each 16-bit register in big-endian byte order.
            buf[i * 2] = (val >> 8) & 0xFF
            buf[i * 2 + 1] = val & 0xFF

        # Transmit all six registers in a single I2C write operation.
        self.i2c.writeto(self.i2c_addr, buf)

    def si4703ReadRegisters(self):
        """
        Read the complete 16-register map from the Si4703.

        The device returns 32 bytes containing 16 consecutive 16-bit
        registers. The read sequence begins at STATUSRSSI (0x0A), continues
        through RDSD (0x0F), and wraps around to DEVICEID (0x00) through
        BOOTCONFIG (0x09).

        The values are decoded in big-endian byte order and stored in
        ``self.si4703_registers`` at their corresponding register indexes.

        :return: None.
        :rtype: None

        .. note::
            The I2C interface must be initialized before this method
            is called.
        """

        # Read all 16 registers as 32 bytes (two bytes per register).
        data = self.i2c.readfrom(self.i2c_addr, 32)

        # The Si4703 read sequence starts at register 0x0A.
        reg_index = 0x0A

        for i in range(16):
            # Combine the high and low bytes into a 16-bit register value.
            self.si4703_registers[reg_index] = (
                (data[i * 2] << 8) | data[i * 2 + 1]
            )

            # Move to the next register and wrap after address 0x0F.
            reg_index += 1
            if reg_index == 0x10:
                reg_index = 0

