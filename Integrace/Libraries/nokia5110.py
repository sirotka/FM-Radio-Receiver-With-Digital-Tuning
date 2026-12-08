"""Nokia 5110 LCD driver and radio-screen drawing helpers.

This module provides a small MicroPython driver for a Nokia 5110 / PCD8544
monochrome LCD connected over SPI. It also contains helper functions for
drawing a volume bar and the FM radio status screen.
"""

from machine import Pin
import time
import framebuf


class Nokia5110:
    """Control an 84 x 48 pixel Nokia 5110 LCD.

    The display is driven through an SPI interface. The class maintains a
    framebuffer in RAM; drawing methods modify this buffer, and :meth:`show`
    transfers its contents to the LCD.

    Args:
        spi: Initialized SPI bus used to communicate with the display.
        cs: Chip-select pin.
        dc: Data/command selection pin. Low selects commands; high selects data.
        rst: Hardware reset pin.
        rotate_180: If ``True``, rotate the framebuffer by 180 degrees before
            sending it to the display.
    """

    def __init__(self, spi, cs, dc, rst, rotate_180=False):
        """Initialize the display pins, framebuffer, and LCD controller."""
        self.spi = spi
        self.cs = cs
        self.dc = dc
        self.rst = rst
        self.rotate_180 = rotate_180

        # Allocate one bit per pixel for the 84 x 48 monochrome display.
        self.buffer = bytearray(84 * 48 // 8)
        self.framebuf = framebuf.FrameBuffer(
            self.buffer,
            84,
            48,
            framebuf.MONO_VLSB
        )

        # Configure the control pins and keep the display deselected.
        self.cs.init(Pin.OUT, value=1)
        self.dc.init(Pin.OUT, value=0)
        self.rst.init(Pin.OUT, value=1)

        # Perform a hardware reset. The short delays allow the controller
        # to complete its reset sequence before configuration commands arrive.
        self.rst.value(0)
        time.sleep_ms(20)
        self.rst.value(1)
        time.sleep_ms(20)

        # Configure the PCD8544 controller:
        # 0x21: extended instruction set; 0xB8: LCD contrast (Vop);
        # 0x04: temperature coefficient; 0x14: bias system;
        # 0x20: basic instruction set; 0x0C: normal display mode.
        self.write_cmd(0x21)
        self.write_cmd(0xB8)
        self.write_cmd(0x04)
        self.write_cmd(0x14)
        self.write_cmd(0x20)
        self.write_cmd(0x0C)

    def write_cmd(self, cmd):
        """Send one command byte to the LCD controller.

        Args:
            cmd: Command byte understood by the PCD8544 controller.
        """
        self.dc.value(0)
        self.cs.value(0)
        self.spi.write(bytearray([cmd]))
        self.cs.value(1)

    def write_data(self, data):
        """Send display data bytes to the LCD controller.

        Args:
            data: Byte sequence containing framebuffer data.
        """
        self.dc.value(1)
        self.cs.value(0)
        self.spi.write(data)
        self.cs.value(1)

    def show(self):
        """Transfer the current framebuffer to the LCD.

        When ``rotate_180`` is enabled, pixels are copied into a temporary
        buffer in reverse horizontal and vertical order before transmission.
        """
        # Set the LCD's X and Y address counters to the start of its RAM.
        self.write_cmd(0x40)
        self.write_cmd(0x80)

        if not self.rotate_180:
            self.write_data(self.buffer)
            return

        # Build a rotated framebuffer. The PCD8544 stores the display as
        # vertical groups of eight pixels, so each pixel's destination byte
        # and bit position must be recalculated.
        rotated = bytearray(84 * 48 // 8)

        for x in range(84):
            for y in range(48):
                if self.framebuf.pixel(x, y):
                    index = ((47 - y) // 8) * 84 + (83 - x)
                    rotated[index] |= 1 << ((47 - y) % 8)

        self.write_data(rotated)

    def fill(self, col):
        """Fill the entire framebuffer with one color.

        Args:
            col: Pixel value; ``0`` clears pixels and ``1`` sets them.
        """
        self.framebuf.fill(col)

    def text(self, string, x, y, col=1):
        """Draw text into the framebuffer.

        Args:
            string: Text to render using the built-in framebuf font.
            x: Horizontal position of the text's top-left corner.
            y: Vertical position of the text's top-left corner.
            col: Pixel value used for the text (default: ``1``).
        """
        self.framebuf.text(string, x, y, col)

    def pixel(self, x, y, col):
        """Set a single framebuffer pixel.

        Args:
            x: Horizontal pixel coordinate.
            y: Vertical pixel coordinate.
            col: Pixel value to write (``0`` or ``1``).
        """
        self.framebuf.pixel(x, y, col)

    def line(self, x1, y1, x2, y2, col):
        """Draw a line between two framebuffer coordinates.

        Args:
            x1: Starting horizontal coordinate.
            y1: Starting vertical coordinate.
            x2: Ending horizontal coordinate.
            y2: Ending vertical coordinate.
            col: Pixel value used to draw the line.
        """
        self.framebuf.line(x1, y1, x2, y2, col)

    def rect(self, x, y, w, h, col):
        """Draw an unfilled rectangle in the framebuffer.

        Args:
            x: Horizontal coordinate of the top-left corner.
            y: Vertical coordinate of the top-left corner.
            w: Rectangle width in pixels.
            h: Rectangle height in pixels.
            col: Pixel value used to draw the rectangle.
        """
        self.framebuf.rect(x, y, w, h, col)

    def fill_rect(self, x, y, w, h, col):
        """Draw a filled rectangle in the framebuffer.

        Args:
            x: Horizontal coordinate of the top-left corner.
            y: Vertical coordinate of the top-left corner.
            w: Rectangle width in pixels.
            h: Rectangle height in pixels.
            col: Pixel value used to fill the rectangle.
        """
        self.framebuf.fill_rect(x, y, w, h, col)


def draw_bar(lcd, x, y, width, value, maximum):
    """Draw a horizontal value bar.

    The bar has a one-pixel outline and a six-pixel-high interior. The filled
    portion represents ``value`` relative to ``maximum``; values outside the
    valid range are clamped.

    Args:
        lcd: Initialized :class:`Nokia5110` display instance.
        x: Horizontal coordinate of the bar's top-left corner.
        y: Vertical coordinate of the bar's top-left corner.
        width: Total bar width in pixels (must be at least 3).
        value: Current value represented by the bar.
        maximum: Value corresponding to a completely filled bar.

    Raises:
        ValueError: If ``width`` is less than 3 or ``maximum`` is not positive.
    """
    if width < 3:
        raise ValueError("Bar width must be at least 3 pixels")

    if maximum <= 0:
        raise ValueError("Maximum must be greater than zero")

    # Keep the displayed value within the supported range.
    value = max(0, min(value, maximum))

    inner_width = width - 2
    filled_width = int(inner_width * value / maximum)

    # Draw the outline, clear the interior, and then fill the proportional
    # section from left to right.
    lcd.rect(x, y, width, 8, 1)
    lcd.fill_rect(x + 1, y + 1, inner_width, 6, 0)

    if filled_width > 0:
        lcd.fill_rect(
            x + 1,
            y + 1,
            filled_width,
            6,
            1
        )


def draw_radio_screen(
    lcd,
    freq,
    station,
    volume,
    si4703_ok=True,
    muted=False
):
    """Draw the FM radio's main status screen.

    The screen shows the tuner status, frequency, station name, and either
    the mute indicator or the current volume with a graphical level bar.

    Args:
        lcd: Initialized :class:`Nokia5110` display instance.
        freq: Tuned FM frequency in MHz.
        station: Station name or other text to display.
        volume: Current volume level, expected to use a 0-15 scale.
        si4703_ok: ``True`` when the radio module should be shown as active.
        muted: ``True`` to show the mute indicator instead of the volume.
    """
    # Clear the previous screen contents before drawing the new status.
    lcd.fill(0)

    status = "FM: ON" if si4703_ok else "FM: OFF"
    lcd.text(status, 0, 0, 1)

    # Display the frequency with one decimal place.
    lcd.text("Freq:", 0, 10, 1)
    lcd.text("{:.1f}".format(freq), 42, 10, 1)

    # Use an inverted band to make the station name stand out.
    lcd.fill_rect(0, 21, 84, 9, 1)
    lcd.text(station[:10], 2, 22, 0)

    if muted:
        lcd.text("MUTE", 0, 32, 1)
    else:
        lcd.text("Vol:{}".format(volume), 0, 32, 1)
        draw_bar(
            lcd,
            49,
            31,
            34,
            volume,
            15
        )

    # Send the completed framebuffer to the physical LCD.
    lcd.show()

