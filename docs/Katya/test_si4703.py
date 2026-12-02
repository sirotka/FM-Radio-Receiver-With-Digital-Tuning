from si4703_lib import Si4703Radio


radio = Si4703Radio(
    0,
    sda_pin=4,
    scl_pin=5,
    i2c_addr=0x10,
    reset_pin=6,
    irq_pin=7
)

print("Si4703 test")

try:
    radio.init()
    print("I2C:", [hex(x) for x in radio.i2c.scan()])
    print("Connected:", radio.is_connected())

    if radio.is_connected():
        radio.set_channel(995)
        radio.set_volume(5)
        print("Frequency:", radio.get_channel() / 10.0, "MHz")
        print("Volume:", radio.get_volume())

except Exception as error:
    print("Si4703 error:", error)
