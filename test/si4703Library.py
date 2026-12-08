# SI4703 MicroPython Library
# Přepsáno pro MicroPython (machine.I2C a machine.Pin)

"""
SI4703 FM Radio Tuner MicroPython Library.

This module provides a driver for the Silicon Labs SI4703 FM radio tuner IC,
ported for MicroPython using ``machine.I2C`` and ``machine.Pin``.
"""

import time
from machine import Pin


class si4703Radio:
    """Driver class for controlling the SI4703 FM radio receiver over I2C.

    Handles hardware initialization, frequency tuning, seeking, volume control,
    power management, and basic RDS (Radio Data System) Program Service (PS)
    station name decoding.
    """

    # Register addresses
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

    # Bit positions and masks (POWERCFG)
    SI4703_SMUTE = 15
    SI4703_DMUTE = 14
    SI4703_SKMODE = 10
    SI4703_SEEKUP = 9
    SI4703_SEEK = 8
    SI4703_ENABLE = 0

    # Bit positions (CHANNEL)
    SI4703_TUNE = 15

    # Bit positions (SYSCONFIG1)
    SI4703_RDSIEN = 15
    SI4703_STCIEN = 14
    SI4703_RDS = 12
    SI4703_DE = 11
    SI4703_BLNDADJ = 6
    SI4703_GPIO3 = 4
    SI4703_GPIO2 = 2
    SI4703_GPIO1 = 0

    # Bit positions and masks (SYSCONFIG2)
    SI4703_SEEKTH = 8
    SI4703_SPACE1 = 5
    SI4703_SPACE0 = 4
    SI4703_VOLUME_MASK = 0x000F

    # Bit positions (SYSCONFIG3)
    SI4703_SKSNR = 4
    SI4703_SKCNT = 0

    # Bit positions (TEST1)
    SI4703_AHIZEN = 14
    SI4703_XOSCEN = 15

    # Bit positions (STATUSRSSI)
    SI4703_RDSR = 15
    SI4703_STC = 14
    SI4703_SFBL = 13
    SI4703_AFCRL = 12
    SI4703_RDSS = 11
    SI4703_STEREO = 8

    # Bit masks (READCHAN)
    SI4703_READCHAN_MASK = 0x03FF

    # RDS constants
    SI4703_GROUPTYPE_OFFST = 11
    SI4703_TYPE0_INDEX_MASK = 0x0003
    SI4703_TYPE2_INDEX_MASK = 0x000F

    # Seek direction constants
    SI4703_SEEK_DOWN = 0
    SI4703_SEEK_UP = 1

    def __init__(self, i2c_id, sda_pin, scl_pin, i2c_addr=0x10, reset_pin=15, irq_pin=None):
        """Initialize the SI4703 radio instance and configure control pins.

        :param i2c_id: Hardware I2C peripheral ID.
        :type i2c_id: int
        :param sda_pin: GPIO pin number for I2C SDA.
        :type sda_pin: int
        :param scl_pin: GPIO pin number for I2C SCL.
        :type scl_pin: int
        :param i2c_addr: 7-bit I2C address of the SI4703 chip (default is ``0x10``).
        :type i2c_addr: int, optional
        :param reset_pin: GPIO pin number connected to the chip's RST pin, or ``None`` if unused.
        :type reset_pin: int or None, optional
        :param irq_pin: GPIO pin number connected to the chip's GPIO2 interrupt pin, or ``None`` if unused.
        :type irq_pin: int or None, optional
        """
        self.i2c_id = i2c_id
        self.sda_pin_num = sda_pin
        self.scl_pin_num = scl_pin
        self.i2c_addr = i2c_addr
        self.i2c = None

        self.reset_pin = Pin(reset_pin, Pin.OUT) if reset_pin is not None else None
        self.irq_pin = Pin(irq_pin, Pin.IN, Pin.PULL_UP) if irq_pin is not None else None

        self.si4703_registers = [0] * 16
        self.si4703_rds_ps = [' '] * 8
        self.si4703_rds_ps_mask = 0x00  # 8-bit mask tracking received PS character pairs

    def _clearRDS(self):
        """Reset the internal RDS Program Service (PS) buffer and bitmask."""
        self.si4703_rds_ps = [' '] * 8
        self.si4703_rds_ps_mask = 0x00

    def si4703Init(self):
        """Perform hardware reset, select 2-wire I2C mode, and configure the SI4703.

        Configures the chip for European FM band settings (50 us de-emphasis,
        100 kHz channel spacing), enables the internal oscillator and RDS,
        and sets the initial volume to minimum.
        """
        from machine import I2C

        # 1. Set pin states for 2-wire (I2C) mode before reset: SDA=0, SCL=1
        Pin(self.sda_pin_num, Pin.OUT, value=0)
        Pin(self.scl_pin_num, Pin.OUT, value=1)
        time.sleep_ms(10)

        # 2. Hardware reset sequence
        if self.reset_pin:
            self.reset_pin.value(0)
            time.sleep_ms(100)
            self.reset_pin.value(1)
            time.sleep_ms(100)

        # 3. Release pins before handing them over to the hardware I2C peripheral
        Pin(self.sda_pin_num, Pin.IN, Pin.PULL_UP)
        Pin(self.scl_pin_num, Pin.IN, Pin.PULL_UP)
        time.sleep_ms(10)

        # 4. Initialize I2C bus at standard 100 kHz
        self.i2c = I2C(self.i2c_id, sda=Pin(self.sda_pin_num), scl=Pin(self.scl_pin_num), freq=100000)
        time.sleep_ms(50)

        self._clearRDS()

        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_TEST1] = 0x8100  # Enable internal oscillator
        self.si4703WriteRegisters()
        time.sleep_ms(500)

        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_POWERCFG] = 0x4001  # Power up the IC and unmute

        self.si4703_registers[self.SI4703_SYSCONFIG1] |= (1 << self.SI4703_RDS)    # Enable RDS
        self.si4703_registers[self.SI4703_SYSCONFIG1] |= (1 << self.SI4703_DE)     # 50 us de-emphasis (Europe)
        self.si4703_registers[self.SI4703_SYSCONFIG1] |= (1 << self.SI4703_GPIO2)

        if self.irq_pin:
            self.si4703_registers[self.SI4703_SYSCONFIG1] |= (1 << self.SI4703_STCIEN)

        self.si4703_registers[self.SI4703_SYSCONFIG2] |= (0x19 << self.SI4703_SEEKTH)
        self.si4703_registers[self.SI4703_SYSCONFIG2] |= (1 << self.SI4703_SPACE0)  # 100 kHz spacing (Europe)
        self.si4703_registers[self.SI4703_SYSCONFIG2] &= 0xFFF0
        self.si4703_registers[self.SI4703_SYSCONFIG2] |= 0x0001  # Minimum volume

        self.si4703_registers[self.SI4703_SYSCONFIG3] |= (0x04 << self.SI4703_SKSNR)
        self.si4703_registers[self.SI4703_SYSCONFIG3] |= (0x08 << self.SI4703_SKCNT)

        self.si4703WriteRegisters()
        time.sleep_ms(110)

    def si4703SeekUp(self):
        """Seek upwards to the next valid FM station."""
        self.si4703Seek(self.SI4703_SEEK_UP)

    def si4703SeekDown(self):
        """Seek downwards to the previous valid FM station."""
        self.si4703Seek(self.SI4703_SEEK_DOWN)

    def si4703Seek(self, seek_direction):
        """Seek for a valid FM station in the specified direction.

        Blocks until the Seek/Tune Complete (STC) flag is set or a 5-second
        timeout expires.

        :param seek_direction: Direction to seek (``SI4703_SEEK_UP`` or ``SI4703_SEEK_DOWN``).
        :type seek_direction: int
        """
        self._clearRDS()
        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_POWERCFG] |= (1 << self.SI4703_SKMODE)

        if seek_direction == self.SI4703_SEEK_DOWN:
            self.si4703_registers[self.SI4703_POWERCFG] &= ~(1 << self.SI4703_SEEKUP)
        else:
            self.si4703_registers[self.SI4703_POWERCFG] |= (1 << self.SI4703_SEEKUP)

        self.si4703_registers[self.SI4703_POWERCFG] |= (1 << self.SI4703_SEEK)
        self.si4703WriteRegisters()

        start_time = time.ticks_ms()
        while True:
            self.si4703ReadRegisters()
            if (self.si4703_registers[self.SI4703_STATUSRSSI] & (1 << self.SI4703_STC)) != 0:
                break
            if time.ticks_diff(time.ticks_ms(), start_time) > 5000:
                break
            time.sleep_ms(20)

        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_POWERCFG] &= ~(1 << self.SI4703_SEEK)
        self.si4703WriteRegisters()

    def si4703SetChannel(self, channel):
        """Tune the receiver to a specific FM frequency.

        Blocks until the Seek/Tune Complete (STC) flag is set or a 5-second
        timeout expires.

        :param channel: Target frequency in tenths of MHz (e.g., ``1034`` for 103.4 MHz).
        :type channel: int
        """
        self._clearRDS()
        new_channel = int((channel * 10 - 8750) / 10)

        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_CHANNEL] &= 0xFE00
        self.si4703_registers[self.SI4703_CHANNEL] |= new_channel
        self.si4703_registers[self.SI4703_CHANNEL] |= (1 << self.SI4703_TUNE)
        self.si4703WriteRegisters()

        start_time = time.ticks_ms()
        while True:
            self.si4703ReadRegisters()
            if (self.si4703_registers[self.SI4703_STATUSRSSI] & (1 << self.SI4703_STC)) != 0:
                break
            if time.ticks_diff(time.ticks_ms(), start_time) > 5000:
                break
            time.sleep_ms(20)

        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_CHANNEL] &= ~(1 << self.SI4703_TUNE)
        self.si4703WriteRegisters()

    def si4703SetVolume(self, volume):
        """Set the audio output volume level.

        The value is automatically clamped to the valid hardware range of 0 to 15.

        :param volume: Desired volume level (0 = mute, 15 = maximum).
        :type volume: int
        """
        self.si4703ReadRegisters()
        volume = max(0, min(15, volume))
        self.si4703_registers[self.SI4703_SYSCONFIG2] &= 0xFFF0
        self.si4703_registers[self.SI4703_SYSCONFIG2] |= volume
        self.si4703WriteRegisters()

    def si4703GetVolume(self):
        """Read the current audio output volume level.

        :return: Current volume level (0 to 15).
        :rtype: int
        """
        self.si4703ReadRegisters()
        return self.si4703_registers[self.SI4703_SYSCONFIG2] & self.SI4703_VOLUME_MASK

    def si4703GetChannel(self):
        """Read the currently tuned FM frequency.

        :return: Current frequency in tenths of MHz (e.g., ``1034`` for 103.4 MHz).
        :rtype: int
        """
        self.si4703ReadRegisters()
        return (self.si4703_registers[self.SI4703_READCHAN] & self.SI4703_READCHAN_MASK) + 875

    def si4703UpdateRDS(self, max_groups=4):
        """Poll available RDS groups and update the Program Service (PS) station name.

        Decodes RDS group types 0A and 0B, which carry the 8-character station
        name in 2-character segments.

        :param max_groups: Maximum number of RDS groups to read in a single call.
        :type max_groups: int, optional
        :return: ``True`` if the station name buffer was updated, ``False`` otherwise.
        :rtype: bool
        """
        updated = False
        for _ in range(max_groups):
            self.si4703ReadRegisters()
            status = self.si4703_registers[self.SI4703_STATUSRSSI]

            # Stop if no new RDS group is ready
            if (status & (1 << self.SI4703_RDSR)) == 0:
                break

            rds_b = self.si4703_registers[self.SI4703_RDSB]
            rds_d = self.si4703_registers[self.SI4703_RDSD]

            group_type = (rds_b >> self.SI4703_GROUPTYPE_OFFST) & 0x1F

            # Groups 0A (0) and 0B (1) carry the station name (8 chars, 2 chars per packet)
            if group_type in (0, 1):
                idx = (rds_b & self.SI4703_TYPE0_INDEX_MASK) * 2
                c1_code = (rds_d >> 8) & 0x7F
                c2_code = rds_d & 0x7F

                c1 = chr(c1_code) if 32 <= c1_code <= 126 else ' '
                c2 = chr(c2_code) if 32 <= c2_code <= 126 else ' '

                if idx + 1 < 8:
                    self.si4703_rds_ps[idx] = c1
                    self.si4703_rds_ps[idx + 1] = c2
                    self.si4703_rds_ps_mask |= (1 << idx) | (1 << (idx + 1))
                    updated = True

        return updated

    def si4703GetStationName(self, timeout_ms=400):
        """Retrieve the current station's RDS Program Service (PS) name.

        Polls RDS data until all 8 character positions have been received or
        the timeout expires.

        :param timeout_ms: Maximum time in milliseconds to wait for a complete PS name.
        :type timeout_ms: int, optional
        :return: Stripped station name string, or ``None`` if no RDS data is available.
        :rtype: str or None
        """
        start = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), start) < timeout_ms:
            self.si4703UpdateRDS(max_groups=4)
            # Return early once all 8 character positions have been populated
            if self.si4703_rds_ps_mask == 0xFF:
                break
            time.sleep_ms(25)

        name = "".join(self.si4703_rds_ps).strip()
        return name if name else None

    def si4703ShutDown(self):
        """Power down the SI4703 chip into low-power mode."""
        self.si4703ReadRegisters()
        self.si4703_registers[self.SI4703_TEST1] = 0x7C04
        self.si4703_registers[self.SI4703_POWERCFG] = 0x002A
        self.si4703_registers[self.SI4703_SYSCONFIG1] = 0x0041
        self.si4703WriteRegisters()

    def si4703WriteRegisters(self):
        """Write shadow registers ``0x02`` through ``0x07`` to the SI4703 over I2C.

        The SI4703 expects consecutive writes starting at register ``0x02``
        (6 16-bit big-endian words, totaling 12 bytes).
        """
        buf = bytearray(12)
        for i in range(6):
            val = self.si4703_registers[i + 2]
            buf[i * 2] = (val >> 8) & 0xFF
            buf[i * 2 + 1] = val & 0xFF
        self.i2c.writeto(self.i2c_addr, buf)

    def si4703ReadRegisters(self):
        """Read all 16 registers from the SI4703 over I2C into the shadow buffer.

        The SI4703 returns 32 bytes starting from register ``0x0A`` through
        ``0x0F``, then wraps around to ``0x00`` through ``0x09``.
        """
        data = self.i2c.readfrom(self.i2c_addr, 32)
        reg_index = 0x0A
        for i in range(16):
            self.si4703_registers[reg_index] = (data[i * 2] << 8) | data[i * 2 + 1]
            reg_index += 1
            if reg_index == 0x10:
                reg_index = 0
