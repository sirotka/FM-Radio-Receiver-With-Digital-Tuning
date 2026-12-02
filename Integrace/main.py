from machine import SPI, Pin
import time

from adkeyboard import ADKeyboard
from nokia5110 import Nokia5110, draw_radio_screen
from Si4703Library import si4703Radio


# Set SPi of display
spi = SPI(
    0,
    baudrate=1_000_000,
    polarity=0,
    phase=0,
    sck=Pin(18),
    mosi=Pin(19)
)
#Set Pins of display
lcd = Nokia5110(
    spi,
    Pin(17, Pin.OUT),
    Pin(16, Pin.OUT),
    Pin(20, Pin.OUT),
    rotate_180=False
)

# ADKeyboard
keyboard1 = ADKeyboard(adc_pin=26)


# FM modul
# Parametry: (i2c_objekt, i2c_adresa, reset_pin, irq_pin)
radio = si4703Radio(0, sda_pin=4, scl_pin=5, i2c_addr=0x10, reset_pin=21, irq_pin=22)

# Radio initial state
frequency = 995
volume = 10
muted = False
station = "MANUAL"

#Vnitrni promenne
lastKeyPress = time.ticks_ms()
keyPressInterval = 200
lastRdsCheck = time.ticks_ms()
rdsPollInterval_ms = 150
listIsActive = False
LastVolume = 5

stations = []  # prázdný list na začátku
def add_station(name, freq):
    stations.append((name, freq))  # přidá dvojici (název, frekvence) na konec
    stations.sort(key=lambda x: x[1]) #srovnání podle od nejnižší frekvence k nejvyšší
# pridani defaultnich stanic do seznamu
add_station("KISS", 883)
add_station("EVROPA 2", 1055)

#piny tlacitek
PINS = [3, 12, 15, 14, 13]
tlacitka = [Pin(pin, Pin.IN, Pin.PULL_UP) for pin in PINS]

def precti_tlacitka():
    # Projede tlačítka; pokud je některé stisknuté (value() == 0), vrátí jeho pořadí 1 až 5
    for i, t in enumerate(tlacitka):
        if not t.value():
            return i + 1
    return 0  # Žádné tlačítko není stisknuté

keyList = [
    [None, "volumeUp", "volumeDown", "stationDown", "stationUp", "mute"], # keyboard 1
    [None, "listUp", "listDown", "back", "save", "choose"]               # tlacitka
]

# Vrátí stisknutou klávesu nebo None
def getKey():
    key = keyList[0][keyboard1.was_pressed()]
    if key is None:
        key = keyList[1][precti_tlacitka()]
    return key

FM_MIN = 875   # 87.5 MHz (nebo 87.5, pokud používáte float)
FM_MAX = 1080  # 108.0 MHz (nebo 108.0)

#listování v seznamu stanic
def next_station(current_freq, current_station, direction):
    if not stations:
        return current_station, current_freq

    if direction == "up":
        # Seznam stations je seřazený vzestupně -> první vyšší je nejbližší vyšší
        for name, freq in stations:
            if FM_MIN <= freq <= FM_MAX and freq > current_freq:
                return name, freq
        # Žádná vyšší není -> vrať nejnižší platnou stanici
        for name, freq in stations:
            if FM_MIN <= freq <= FM_MAX:
                return name, freq
        return current_station, current_freq

    elif direction == "down":
        # Projdeme od konce -> první nižší je nejbližší nižší
        for name, freq in reversed(stations):
            if FM_MIN <= freq <= FM_MAX and freq < current_freq:
                return name, freq
        # Žádná nižší není -> vrať nejvyšší platnou stanici
        for name, freq in reversed(stations):
            if FM_MIN <= freq <= FM_MAX:
                return name, freq
        return current_station, current_freq

    return current_station, current_freq

def save_station(name, freq):
    global stations
    
    # Ošetření prázdného/chybějícího názvu
    clean_name = name if name and name != "MANUAL" else f"{freq/10.0:.1f} MHz"

    # Projdeme existující stanice a zkontrolujeme, zda už tato frekvence v seznamu není
    for i, (existing_name, existing_freq) in enumerate(stations):
        if existing_freq == freq:
            # Stanice se stejnou frekvencí už existuje -> přepíšeme její název
            stations[i] = (clean_name, freq)
            print(f"Aktualizována stanice: {clean_name} ({freq/10.0} MHz)")
            return True

    # Jinak přidáme novou stanici a seřadíme seznam
    stations.append((clean_name, freq))
    stations.sort(key=lambda x: x[1])  # Seřadit od nejnižší frekvence k nejvyšší
    print(f"Uložena nová stanice: {clean_name} ({freq/10.0} MHz)")
    return True

#Zjistí název stanice pomocí RDS, pokud nezjistí, tak vrátí název původní stanice
def getStation(oldStation):
    station = radio.si4703PollStationName(max_groups=4)
    if station:
        return station
    else:
        return oldStation

#Updatuje hodnoty globálních proměnných
def UpdateData():
    global frequency
    frequency=radio.si4703GetChannel() 
    global station
    station = getStation(station)
    global volume
    volume = radio.si4703GetVolume()
    
    
#Obnovuje hodnoty na displeji
def update_display(updateData = True):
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
def radioControlByKeyboard(key):
    global muted
    global lastVolume
    global station
    global frequency
    global listIsActive
    if key == "volumeUp":
        muted = False
        radio.si4703SetVolume(volume + 1)
        update_display()
        print("Volume:",volume)
    
    # Volume -
    elif key == "volumeDown":
        muted = False
        radio.si4703SetVolume(volume - 1)
        update_display()
        print("Volume:",volume)
    
    # tune frequency up
    elif key == "stationUp":
        radio.si4703SeekUp()
        update_display()

                    
    # tune frequency down
    elif key == "stationDown":
        radio.si4703SeekDown()
        update_display()

    #mute/unmute radio   
    elif key == "mute":

        muted = not muted
        if muted:
            lastVolume = radio.si4703GetVolume()
            radio.si4703SetVolume(0)
        else:
            radio.si4703SetVolume(lastVolume)
        update_display(updateData=False)
        print("Muted: ",muted)
    #prochazeni listu ulozenych stanic nahoru         
    if key == "listUp":
        listIsActive =True
        station, frequency = next_station(frequency, station, "up")
        update_display(updateData = False)
    #prochazeni listu ulozenych stanic dolu     
    elif key == "listDown":
        listIsActive =True
        station, frequency = next_station(frequency, station, "down")
        update_display(updateData = False)
    #vraceni se z listu
    elif key == "back":
        listIsActive = False
        update_display()  
    #ulozeni nove stanice            
    elif key == "save":
        save_station(station, frequency)
    #vybrani stanice z listu               
    elif key == "choose":
        radio.si4703SetChannel(frequency)
        listIsActive = False
        update_display()
    
print("FM Radio")
print("Initializing Si4703...")


try:
    #inicializace rádia
    radio.si4703Init()
    radio.si4703SetChannel(987)  # 98.7 MHz
    radio.si4703SetVolume(8)
    UpdateData()


except Exception as error:
    print(
        "Si4703 error:",
        error
    )
    
print()                                                        
print("            Keyboard                                           Buttons                            ")
print("   ________            ________                                                                   ")
print("  /        \          /        \                                                                  ")
print(" |  Volume  |        | Station  |                                                                 ")
print(" |    UP    |        |    UP    |                                                                 ")
print("  \________/ ________ \________/    ________     ________     ________     ________     ________  ")
print("            /        \             /        \   /        \   /        \   /        \   /        \ ")
print("           |   Mute   |           |   List   | |   List   | |  Choose  | |   Save   | |   Back   |")
print("           |          |           |    UP    | |   DOWN   | |          | |          | |          |")
print("   ________ \________/ ________    \________/   \________/   \________/   \________/   \________/ ")
print("  /        \          /        \                                                                  ")
print(" |  Volume  |        | Station  |                                                                 ")
print(" |   DOWN   |        |   DOWN   |                                                                 ")
print("  \________/          \________/                                                                  ")
print()


update_display()


try:
    while True:
        
        time.sleep(0.05)
        currentTime = time.ticks_ms()
        
        #Obnovovani displeje
        if (time.ticks_diff(currentTime, lastRdsCheck) >= rdsPollInterval_ms) and listIsActive == False:
            lastRdsCheck = currentTime
            update_display(updateData=True)
                
        # reakce na stisknute tlacitka       
        if time.ticks_diff(currentTime, lastKeyPress) >= keyPressInterval:
            lastKeyPress = currentTime
            radioControlByKeyboard(getKey())

            

except KeyboardInterrupt:

    radio.si4703ShutDown()

    lcd.fill(0)
    lcd.show()

    print("\nProgram stopped.")


