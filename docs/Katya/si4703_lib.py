import time
from machine import Pin, I2C


class Si4703Radio:
    POWERCFG = 0x02
    CHANNEL = 0x03
    SYSCONFIG1 = 0x04
    SYSCONFIG2 = 0x05
    SYSCONFIG3 = 0x06
    TEST1 = 0x07
    STATUSRSSI = 0x0A
    READCHAN = 0x0B
    RDSB = 0x0D
    RDSD = 0x0F

    DMUTE = 14
    SKMODE = 10
    SEEKUP = 9
    SEEK = 8
    TUNE = 15

    STCIEN = 14
    RDS = 12
    DE = 11
    GPIO2 = 2

    SEEKTH = 8
    SPACE0 = 4
    VOLUME_MASK = 0x000F

    SKSNR = 4
    SKCNT = 0

    RDSR = 15
    STC = 14
    SFBL = 13

    READCHAN_MASK = 0x03FF
    GROUPTYPE_OFFST = 11
    TYPE0_INDEX_MASK = 0x0003

    SEEK_DOWN = 0
    SEEK_UP = 1

    def __init__(
        self,
        i2c_id=0,
        sda_pin=4,
        scl_pin=5,
        i2c_addr=0x10,
        reset_pin=6,
        irq_pin=7
    ):
        self.i2c_id = i2c_id
        self.sda_pin_num = sda_pin
        self.scl_pin_num = scl_pin
        self.i2c_addr = i2c_addr
        self.i2c = None

        self.reset_pin = Pin(reset_pin, Pin.OUT) if reset_pin is not None else None
        self.irq_pin = Pin(irq_pin, Pin.IN, Pin.PULL_UP) if irq_pin is not None else None

        self.registers = [0] * 16
        self.rds_ps = [" "] * 8
        self.rds_ps_mask = 0x00

    def _clear_rds(self):
        self.rds_ps = [" "] * 8
        self.rds_ps_mask = 0x00

    def init(self):
        Pin(self.sda_pin_num, Pin.OUT, value=0)
        Pin(self.scl_pin_num, Pin.OUT, value=1)
        time.sleep_ms(10)

        if self.reset_pin:
            self.reset_pin.value(0)
            time.sleep_ms(100)
            self.reset_pin.value(1)
            time.sleep_ms(100)

        Pin(self.sda_pin_num, Pin.IN, Pin.PULL_UP)
        Pin(self.scl_pin_num, Pin.IN, Pin.PULL_UP)
        time.sleep_ms(10)

        self.i2c = I2C(
            self.i2c_id,
            sda=Pin(self.sda_pin_num),
            scl=Pin(self.scl_pin_num),
            freq=100000
        )
        time.sleep_ms(50)

        self._clear_rds()

        self._read_registers()
        self.registers[self.TEST1] = 0x8100
        self._write_registers()
        time.sleep_ms(500)

        self._read_registers()
        self.registers[self.POWERCFG] = 0x4001
        self.registers[self.SYSCONFIG1] |= (1 << self.RDS)
        self.registers[self.SYSCONFIG1] |= (1 << self.DE)

        if self.irq_pin:
            self.registers[self.SYSCONFIG1] |= (1 << self.GPIO2)
            self.registers[self.SYSCONFIG1] |= (1 << self.STCIEN)

        self.registers[self.SYSCONFIG2] |= (0x19 << self.SEEKTH)
        self.registers[self.SYSCONFIG2] |= (1 << self.SPACE0)
        self.registers[self.SYSCONFIG2] &= 0xFFF0
        self.registers[self.SYSCONFIG2] |= 0x0001

        self.registers[self.SYSCONFIG3] |= (0x04 << self.SKSNR)
        self.registers[self.SYSCONFIG3] |= (0x08 << self.SKCNT)

        self._write_registers()
        time.sleep_ms(110)

    def is_connected(self):
        return self.i2c is not None and self.i2c_addr in self.i2c.scan()

    def set_channel(self, channel_tenths):
        self._clear_rds()
        new_channel = int((channel_tenths * 10 - 8750) / 10)

        self._read_registers()
        self.registers[self.CHANNEL] &= 0xFE00
        self.registers[self.CHANNEL] |= new_channel
        self.registers[self.CHANNEL] |= (1 << self.TUNE)
        self._write_registers()

        start = time.ticks_ms()
        while True:
            self._read_registers()
            if self.registers[self.STATUSRSSI] & (1 << self.STC):
                break
            if time.ticks_diff(time.ticks_ms(), start) > 5000:
                break
            time.sleep_ms(20)

        self._read_registers()
        self.registers[self.CHANNEL] &= ~(1 << self.TUNE)
        self._write_registers()

    def get_channel(self):
        self._read_registers()
        return (self.registers[self.READCHAN] & self.READCHAN_MASK) + 875

    def set_volume(self, volume):
        self._read_registers()
        volume = max(0, min(15, volume))
        self.registers[self.SYSCONFIG2] &= 0xFFF0
        self.registers[self.SYSCONFIG2] |= volume
        self._write_registers()

    def get_volume(self):
        self._read_registers()
        return self.registers[self.SYSCONFIG2] & self.VOLUME_MASK

    def seek_up(self):
        return self._seek(self.SEEK_UP)

    def seek_down(self):
        return self._seek(self.SEEK_DOWN)

    def _seek(self, direction):
        self._clear_rds()
        self._read_registers()
        self.registers[self.POWERCFG] |= (1 << self.SKMODE)

        if direction == self.SEEK_DOWN:
            self.registers[self.POWERCFG] &= ~(1 << self.SEEKUP)
        else:
            self.registers[self.POWERCFG] |= (1 << self.SEEKUP)

        self.registers[self.POWERCFG] |= (1 << self.SEEK)
        self._write_registers()

        start = time.ticks_ms()
        success = False

        while True:
            self._read_registers()
            status = self.registers[self.STATUSRSSI]

            if status & (1 << self.STC):
                success = (status & (1 << self.SFBL)) == 0
                break

            if time.ticks_diff(time.ticks_ms(), start) > 5000:
                break

            time.sleep_ms(20)

        self._read_registers()
        self.registers[self.POWERCFG] &= ~(1 << self.SEEK)
        self._write_registers()

        return success

    def update_rds(self, max_groups=4):
        updated = False

        for _ in range(max_groups):
            self._read_registers()
            status = self.registers[self.STATUSRSSI]

            if (status & (1 << self.RDSR)) == 0:
                break

            rds_b = self.registers[self.RDSB]
            rds_d = self.registers[self.RDSD]
            group_type = (rds_b >> self.GROUPTYPE_OFFST) & 0x1F

            if group_type in (0, 1):
                idx = (rds_b & self.TYPE0_INDEX_MASK) * 2
                c1_code = (rds_d >> 8) & 0x7F
                c2_code = rds_d & 0x7F

                c1 = chr(c1_code) if 32 <= c1_code <= 126 else " "
                c2 = chr(c2_code) if 32 <= c2_code <= 126 else " "

                if idx + 1 < 8:
                    self.rds_ps[idx] = c1
                    self.rds_ps[idx + 1] = c2
                    self.rds_ps_mask |= (1 << idx) | (1 << (idx + 1))
                    updated = True

        return updated

    def get_station_name(self, timeout_ms=100):
        start = time.ticks_ms()

        while time.ticks_diff(time.ticks_ms(), start) < timeout_ms:
            self.update_rds(max_groups=4)

            if self.rds_ps_mask == 0xFF:
                break

            time.sleep_ms(25)

        name = "".join(self.rds_ps).strip()
        return name if name else None

    def shutdown(self):
        self._read_registers()
        self.registers[self.TEST1] = 0x7C04
        self.registers[self.POWERCFG] = 0x002A
        self.registers[self.SYSCONFIG1] = 0x0041
        self._write_registers()

    def _write_registers(self):
        buf = bytearray(12)

        for i in range(6):
            value = self.registers[i + 2]
            buf[i * 2] = (value >> 8) & 0xFF
            buf[i * 2 + 1] = value & 0xFF

        self.i2c.writeto(self.i2c_addr, buf)

    def _read_registers(self):
        data = self.i2c.readfrom(self.i2c_addr, 32)
        reg_index = 0x0A

        for i in range(16):
            self.registers[reg_index] = (data[i * 2] << 8) | data[i * 2 + 1]
            reg_index += 1

            if reg_index == 0x10:
                reg_index = 0
