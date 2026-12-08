# FM radio receiver with digital tuning

Členové týmu

1. Ekaterina Krupenko (zodpovědná za simulaci ve Wokwi , testování na fyzické desce)
2. Rostislav Lacek (zodpovědný za softwarovou architektonickou část, obsluhu FM přijímače a integraci logiky)
3. Vojtěch Kudela (zodpovědný za hardware, fyzické zapojení obvodu na desce a správu GitHub repozitáře)



# Teoretický popis

Běžné analogové FM přijímače obvykle nenabízejí přesné digitální ladění frekvence, vizuální zpětnou vazbu o naladěné stanici, dekódování doplňkových textových informací ani pohodlnou správu uložených předvoleb. Tento projekt řeší uvedené funkce pomocí mikrokontroléru Raspberry Pi Pico W, digitálního FM tuneru Si4703 komunikujícího přes sběrnici I2C a grafického LCD displeje Nokia 5110 připojeného přes SPI. Uživatelské vstupy zajišťuje jedna odporová klávesnice ADKeyboard v3 připojená k ADC0 a pět samostatných tlačítek připojených k digitálním GPIO pinům.

Projekt realizuje digitální FM přijímač postavený na mikrokontroléru Raspberry Pi Pico W (RP2040) a naprogramovaný v jazyce MicroPython. Software je rozdělen do samostatných modulů pro obsluhu vstupů, řízení FM tuneru a vykreslování grafického rozhraní. Hlavní program pracuje v periodické smyčce; některé operace tuneru, zejména vyhledávání a přímé ladění stanic, jsou synchronní a během čekání na dokončení mohou hlavní smyčku dočasně pozastavit.

## Očekávané výsledky

Cílem finálního zařízení je vytvořit plně funkční, stabilní a přenosný rozhlasový přijímač na platformě Raspberry Pi Pico W, který nabídne následující vlastnosti:

* _**Příjem FM vysílání:**_ Digitální tuner *Si4703* umožňuje ladění v pásmu FM a poskytuje analogový audio výstup pro připojená sluchátka. Sluchátkový kabel současně slouží jako anténa.
* _**Digitální ovládání:**_ Hlasitost a vyhledávání stanic se ovládají pomocí pěti tlačítek odporové klávesnice *ADKeyboard v3*. Dalších pět samostatných tlačítek slouží k procházení a správě seznamu předvoleb.
* _**Grafické rozhraní:**_ Displej *Nokia 5110* (84 × 48 pixelů) zobrazuje stav přijímače, aktuální frekvenci, název stanice, hlasitost a indikaci režimu *MUTE*.
* _**RDS:**_ Přijímač načítá dostupné RDS skupiny a z nich sestavuje název rozhlasové stanice (PS), který zobrazuje na displeji.
* _**Modulární software:**_ Program je rozdělen do hlavního skriptu a samostatných modulů pro obsluhu klávesnice, displeje a FM tuneru.
* _**Časování:**_ Hlavní smyčka má prodlevu 50 ms, kontrola uživatelských vstupů probíhá po 200 ms a aktualizace údajů z tuneru v běžném režimu po 150 ms. Ladění a vyhledávání stanic probíhá synchronně a může čekat na dokončení operace až 5 sekund.


### Hierarchická struktura repozitáře

```text
pico-fm-radio/
├── docs/
│   ├── AN243.pdf
│   ├── DFR0075_Web.pdf
│   ├── DFR0075_sch.pdf
│   ├── Nokia5110.pdf
│   ├── OKY3431.pdf
│   ├── RP-008276-DS-5-getting-started-with-pico.pdf
│   ├── Si4703_Eval_v13.pdf
│   └── Si4703_datasheet.pdf
├── images/
│   ├── FMradio.drawio.png
│   ├── Schéma zapojení.png
│   ├── Schéma_zapojení.png
│   ├── blockdiagram.drawio.png
│   └── blockdiagram.png
├── test/
│   ├── si4703Library.py
│   ├── test.py
│   ├── test_display.py
│   └── test_encoder.py
├── .gitignore
├── LICENSE
└── README.md
```


# Hardwarový popis

Zařízení bylo oživeno a testováno na rozšiřující desce **DFRobot Pico Gravity Board** osazené mikrokontrolérem **Raspberry Pi Pico W**. Tato deska poskytuje analogové vstupy a pinové lišty využité pro připojení periferií. Hlavními periferiemi jsou digitální FM tuner **Si4703**, který komunikuje s mikrokontrolérem přes sběrnici I2C, a grafický LCD displej **Nokia 5110 (84 × 48 pixelů)** připojený přes rozhraní SPI. Pro ovládání zařízení slouží jedna odporová klávesnice **ADKeyboard v3** připojená k analogovému vstupu `ADC0` (GP26) a pět samostatných tlačítek připojených k digitálním vstupům GPIO 3, 12, 15, 14 a 13. První skupina tlačítek ovládá hlasitost, vyhledávání stanic a funkci MUTE; samostatná tlačítka slouží ke správě předvoleb. Jako audio výstup a současně anténa pro příjem FM signálu slouží sluchátka připojená prostřednictvím **3,5mm jack konektoru**.


## Schémata

### Blokové  schéma

Blokové schéma znázorňuje propojení jednotlivých komponent FM přijímače a použitá rozhraní I2C, SPI, GPIO a ADC.

![Blokové schéma FM přijímače](images/blockdiagram.png)

### Schéma zapojení

![Schéma zapojení](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/images/Sch%C3%A9ma%20zapojen%C3%AD.png)


## Komponenty

| Komponenta | Popis / Specifikace | Rozhraní / Protokol | Množství | Poznámky | Odkazy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Raspberry Pi Pico W** | Mikrokontrolér RP2040, dvoujádrový ARM Cortex-M0+ | GPIO, ADC, I2C, SPI | 1 | Logická úroveň 3,3 V | _[`Datasheet`](https://pip-assets.raspberrypi.com/categories/686-raspberry-pi-pico-w/documents/RP-008312-DS-3-pico-w-datasheet.pdf)_ |
| **FM modul** | Digitální FM tuner Si4703 | I2C, analogový audio výstup / 3,5mm jack | 1 | Sluchátkový kabel se používá jako anténa | _[`Datasheet`](https://cdn.sparkfun.com/assets/learn_tutorials/2/7/4/Si4703_datasheet.pdf)_ |
| **Displej** | Nokia 5110 s řadičem PCD8544, 84 × 48 pixelů | SPI a samostatné řídicí GPIO | 1 | Grafický LCD s podsvícením | _[`Datasheet`](https://cdn.sparkfun.com/assets/b/1/b/e/f/Nokia5110.pdf)_ |
| **Klávesnice** | ADKeyboard v3, pět tlačítek s odporovým děličem | Analogový vstup ADC0 (GP26) | 1 | Rozlišení tlačítek podle naměřené hodnoty ADC | _[`Datasheet`](https://media.digikey.com/pdf/Data%20Sheets/DFRobot%20PDFs/DFR0075_Web.pdf)_ |
| **Samostatná tlačítka** | Barevná tlačítka na nepájivém poli | Digitální vstupy GPIO | 5 | Vstupy jsou v programu nastaveny s interním pull-up rezistorem; stisk odpovídá logické 0 | N/A |
| **3,5mm sluchátka** | Sluchátka s 3,5mm jack konektorem | Analogový audio výstup | 1 | Sluchátkový kabel slouží také jako FM anténa | N/A |
| **Nepájivé pole** | Breadboard a propojovací vodiče | N/A | 1 | Propojení komponent a samostatných tlačítek | N/A |

### Původně zamýšlená komponenta

| Komponenta | Popis / Specifikace | Rozhraní / Protokol | Množství | Poznámky | Odkazy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **rotační enkodér** | KY-040 | N/A | 1 | 3,3V až 5V logická úroveň/ 2 pull-up rezistory| _[`Datasheet`](https://okystar.com/wp-content/uploads/2017/08/OKY3431.pdf)_ |

## Popis jednotlivých komponent

### _Příjem a zpracování FM signálu_
Základem rádiové části je integrovaný digitální tuner _[`Si4703`](https://pip-assets.raspberrypi.com/categories/686-raspberry-pi-pico-w/documents/RP-008312-DS-3-pico-w-datasheet.pdf)_, který s mikrokontrolérem komunikuje přes I2C sběrnici a řídicí resetovací pin. 
- ***Zpracování signálu***: Čip obstarává kompletní příjem, demodulaci a stereofonní dekódování FM vysílání v běžném rozhlasovém pásmu 87,5–108,0 MHz. K tomuto byla použita tato _[`knihovna`](https://github.com/ryedwards/si4703RaspberryPi)_.
- ***Dekódování RDS (Radio Data System)***: Kromě samotného audia přijímač průběžně čte RDS data, ze kterých software vytahuje oficiální názvy stanic (např. *EVROPA 2*, *ČRo 1*) a posílá je na displej.
- ***Hardwarová regulace hlasitosti***: Hlasitost se nastavuje digitálně přímým zápisem do vnitřních registrů čipu (v rozsahu 0–15), což zaručuje čistý výstup bez nutnosti používat vnější analogový potenciometr.
- ***Anténa***: Jako přijímací anténa pro FM signál slouží sluchátkový kabel.


### _Ladění frekvence, ovládání hlasitosti a správa předvoleb_
Modul _[`ADKeyboard v3`](https://media.digikey.com/pdf/Data%20Sheets/DFRobot%20PDFs/DFR0075_Web.pdf)_ sdružuje pět mikrospínačů připojených na jediný analogový vstup ADC0. Každé tlačítko aktivuje jiný odporový dělič a vytvoří na vstupu unikátní napěťovou úroveň (0–3,3 V). Software hodnoty filtruje proti zákmitu (*debouncing*) a rozděluje je do níže popsaných funkcí:

#### První klávesnice
- ***Tlačítka 1 a 2 (Volume UP a Volume DOWN)***: Slouží k přímé úpravě hlasitosti v registru tuneru s okamžitou odezvou na obrazovce.
- ***Tlačítka 3 a 4 (Station DOWN a Station UP)***: Slouží k přeladění na nejbližší nižší, respetive vyšší, stanici.
- ***Tlačítko 5 (MUTE)***: Slouží k vypnutí a opětovnému zapnutí hlasitosti rádia.
- 
#### Samostatná tlačítka
- ***Tlačítka 1 a 2 (List UP a List DOWN)***: Slouží k listování v seznamu uložených stanic. Samotný posun kurzoru ještě nemění frekvenci, dokud uživatel volbu nepotvrdí.
- ***Tlačítko 3 (CHOOSE)***: Přeladí rádio na právě vybranou stanici v seznamu.
- ***Tlačítko 4 (SAVE)***: Uloží právě naladěnou stanici do seznamu stanic.
- ***Tlačítko 5 (BACK)***: Slouží k vystoupení ze seznamu uložených stanic.


### _Uživatelské rozhraní_
Vizuální zpětnou vazbu obstarává LCD displej _[`Nokia 5110`]()_ (84×48 pixelů) připojený přes SPI sběrnici. Informace jsou na obrazovce rozděleny do přehledných zón:
- ***Hlavní údaj o frekvenci***: Výrazné zobrazení aktuálně naladěné frekvence v MHz (např. **105.5 MHz**).
- ***Identifikace stanice (RDS / Paměť)***: Vyhrazený řádek pro název stanice načtený z RDS nebo z uložených předvoleb.
- ***Indikátor hlasitosti***: Grafický či číselný ukazatel (0–15) reagující na stisk tlačítek hlasitosti.
- ***Seznam předvoleb (Preset List)***: Spodní část obrazovky určená k procházení uložených stanic pomocí kurzoru ovládaného tlačítky.


## Tabulka mapování hardwarových pinů 

### _FM přijímač Si4703_

| Pin komponenty | Pico Pin Name | Blok / Konektor na desce | Funkce / Popis zapojení |
| :--- | :--- | :--- | :--- |
| VCC (3.3V) | 3V3 | Blok **I2C0** (Pin 3V3) | Napájení modulu (3,3 V) |
| GND | GND | Blok **I2C0** (Pin GND) | Společná zem |
| SDIO (SDA) | GP4 | Vnitřní lišta (GP4) | I2C datová sběrnice |
| SCLK (SCL) | GP5 | Vnitřní lišta (GP5) | I2C hodinová sběrnice |
| RST | GP21 | Blok **Digital** (Pin GP21) | Resetovací pin pro aktivaci I2C režimu čipu |
| GPIO2 | GP22 | Blok **Digital** (Pin GP22) | Volitelný vývod / IRQ |

### _Nokia 5110 LCD_

| Pin komponenty | Pico Pin Name | Blok / Konektor na desce | Funkce / Popis zapojení |
| :--- | :--- | :--- | :--- |
| VCC | 3V3 | Blok **Digital** (Pin 3V3) | Napájení displeje (3,3 V) |
| GND | GND | Blok **Digital** (Pin GND) | Společná zem |
| CLK (SCK) | GP18 | Blok **SPI0** (Pin SCK/18) | SPI hodiny (Serial Clock) |
| DIN (MOSI) | GP19 | Blok **SPI0** (Pin MO/19) | SPI data (Master Out / Data In) |
| CE (CS) | GP17 | Blok **SPI0** (Pin SS/17) | Chip Select / Aktivace displeje |
| DC | GP16 | Blok **SPI0** (Pin MI/16) | Přepínání Data / Příkaz (využit MISO pin) |
| RST | GP20 | Blok **Digital** (Pin GP20) | Hardwarový reset displeje |
| BL (LIGHT) | 3V3 | Blok **Digital** (Pin GP20 / 3V3) | Podsvícení displeje (připojeno na 3,3 V) |

### _ADKeyboard v3_ (první deska)

| Pin komponenty | Pico Pin Name | Blok / Konektor na desce | Funkce / Popis zapojení |
| :--- | :--- | :--- | :--- |
| VCC | 3V3 | Blok **Analog** (Pin GP26 / 3V3) | Napájení odporové sítě tlačítek (3,3 V) |
| GND | GND | Blok **Analog** (Pin GP26 / GND) | Společná zem |
| OUT (S) | GP26 | Blok **Analog** (Pin GP26 / A) | Analogový vstup ADC0 pro čtení 5 tlačítek |

### _Samostatná tlačítka_

| Funkce tlačítka | Pico Pin Name | Blok / Konektor na desce | Funkce / Popis zapojení |
| :--- | :--- | :--- | :--- |
| List UP | GP3 | Blok **Digital** (Pin GP3 / D) | Digitální vstup pro detekci stisku |
| List DOWN | GP12 | Blok **Digital** (Pin GP12 / D) | Digitální vstup pro detekci stisku |
| CHOOSE | GP13 | Blok **Digital** (Pin GP15 / D) | Digitální vstup pro detekci stisku |
| SAVE | GP14 | Blok **Digital** (Pin GP14 / D) | Digitální vstup pro detekci stisku |
| BACK | GP15 | Blok **Digital** (Pin GP13 / D) | Digitální vstup pro detekci stisku |


# Softwarový popis

Digitálního FM přijímače je naprogramován v jazyce **MicroPython** s důrazem na přehlednost a okamžitou odezvu na uživatelské podněty v reálném čase. Architektura softwaru striktně odděluje obsluhu hardwarových ovladačů, aplikační logiku a vykreslování uživatelského rozhraní, což zajišťuje vysokou stabilitu a udržovatelnost celého systému.

## Struktura modulů

Zdrojový kód je rozdělen do několika samostatných souborů v kořenovém adresaři projektu:

- **`main.py`** – Hlavní aplikační skript. Zobrazuje spuštění zařízení a přechody mezi běžným režimem rádia a procházením seznamu předvoleb.

```mermaid
flowchart TB
    A["POČÁTEK<br/>Spuštění hlavní aplikace"] --> B["Inicializace periferií<br/>LCD, ADC0, GPIO, Si4703"]

    B --> C["Nastavení výchozích hodnot<br/>Frekvence 98,7 MHz<br/>Hlasitost 8"]

    C --> D["RADIO<br/>Běžný režim rádia"]

    D -->|Volume UP / Volume DOWN| D
    D -->|Station UP / Station DOWN| D
    D -->|MUTE| D
    D -->|SAVE| D

    D -->|List UP / List DOWN| E["BROWSE<br/>Procházení předvoleb"]

    E -->|List UP / List DOWN| E
    E -->|SAVE| E
    E -->|Volume / Station / MUTE| E

    E -->|CHOOSE - potvrzení předvolby| D
    E -->|BACK - návrat do hlavního zobrazení| D
```

Vysvětlení: Po spuštění programu se inicializují periferie a FM tuner Si4703. Následně se nastaví výchozí frekvence a hlasitost a aplikace přejde do běžného režimu rádia. Stisknutím `List UP` nebo `List DOWN` se aktivuje režim procházení předvoleb. Vybraná stanice se přeladí až po potvrzení tlačítkem `CHOOSE`. Tlačítko `BACK` ukončuje procházení seznamu a vrací zařízení do výchozího zobrazení.

  
- **`nokia5110.py`** – Ovladač grafického LCD displeje Nokia 5110. Zajišťuje SPI komunikaci, správu grafického bufferu (`framebuf`) a vykreslování hlavního rozhraní včetně stavových řádků, frekvence, názvu stanice v inverzním rámečku a dynamického ukazatele hlasitosti.

#### Stavový automat příjmu RDS a aktualizace displeje


``` mermaid
flowchart TB
    A["POČÁTEK<br/>Inicializace RDS bufferu"] --> B["Vymazání RDS bufferu<br/>Příprava 8 znakových pozic"]

    B --> C["Kontrola časového intervalu<br/>150 ms"]

    C --> D{"Je aktivní procházení předvoleb<br/>listIsActive?"}

    D -->|ANO| C
    D -->|NE| E["Aktualizace údajů z tuneru<br/>UpdateData()"]

    E --> F["Načtení aktuální frekvence<br/>si4703GetChannel()"]

    F --> G["Kontrola RDS dat<br/>si4703PollStationName()"]

    G --> H["Načtení dostupných RDS skupin<br/>Maximálně 4 skupiny"]

    H --> I{"Je příznak RDSR = 1?"}

    I -->|NE| L["Sestavení názvu stanice<br/>z dostupného bufferu"]

    I -->|ANO| J["Načtení registrů RDSB a RDSD"]

    J --> K{"Typ skupiny 0A nebo 0B?"}

    K -->|ANO| M["Zpracování dvou znaků<br/>Aktualizace RDS bufferu"]
    K -->|NE| L

    M --> L

    L --> N{"Je název stanice dostupný?"}

    N -->|ANO| O["Aktualizace názvu stanice<br/>station = name"]
    N -->|NE| P["Zachování původního názvu"]

    O --> Q["Načtení hlasitosti<br/>si4703GetVolume()"]
    P --> Q

    Q --> R["Aktualizace displeje<br/>draw_radio_screen()"]

    R --> C
```

Vysvětlení: Program kontroluje dostupnost nových RDS dat v pravidelném intervalu 150 ms, pokud není aktivní režim procházení předvoleb. Pomocí funkce si4703PollStationName() načítá dostupné RDS skupiny, přičemž zpracovává především skupiny 0A a 0B, které obsahují název rozhlasové stanice (PS). Každá zpracovaná skupina doplňuje do interního bufferu dva znaky.

Po sestavení dostupného názvu stanice se aktualizuje příslušná proměnná. Pokud nejsou k dispozici žádná použitelná RDS data, zachová se původní název stanice. Následně se načte aktuální hlasitost a pomocí funkce draw_radio_screen() se obnoví obsah LCD displeje.

Při změně frekvence nebo spuštění vyhledávání stanic se RDS buffer vymaže, aby se nezobrazovaly znaky předchozí stanice.

  
- **`adkeyboard.py`** – Modul pro obsluhu odporových klávesnic ADKeyboard v3 připojených na analogové vstupy (ADC). Třída `ADKeyboard` čte surové hodnoty z ADC (`read_u16()`) a pomocí prahových napěťových úrovní spolehlivě detekuje stisk konkrétního tlačítka (`1–5`).

#### Stavový automat obsluhy klávesnice a tlačítek

```mermaid
flowchart TB
    A["POČÁTEK<br/>Zahájení hlavní smyčky programu"] --> B["Čekání 50 ms<br/>time.sleep(0.05)"]

    B --> C["Kontrola intervalu<br/>200 ms"]

    C -->|Interval nesplněn| B
    C -->|Interval splněn| D["Načtení analogové klávesnice<br/>ADC0"]

    D --> E{"Bylo detekováno<br/>tlačítko 1–5?"}

    E -->|ANO| F["Přiřazení funkce ADC klávesnice<br/>Volume / Station / MUTE"]

    E -->|NE| G["Kontrola digitálních vstupů<br/>GPIO 3, 12, 15, 14, 13"]

    G --> H{"Bylo detekováno<br/>stisknuté tlačítko?"}

    H -->|ANO| I["Přiřazení funkce GPIO tlačítka<br/>List / SAVE / CHOOSE / BACK"]

    H -->|NE| B

    F --> J["Předání příkazu<br/>radioControlByKeyboard()"]
    I --> J

    J --> B
```
Nejprve se načítá analogová klávesnice připojená k ADC0. Pokud je detekováno stisknuté tlačítko, přiřadí se mu odpovídající funkce. V opačném případě se kontrolují digitální vstupy GPIO. Po vyhodnocení tlačítka se příkaz předá funkci radioControlByKeyboard(), která provede požadovanou operaci.


#### Stavový automat regulace hlasitosti a funkce MUTE


``` mermaid
flowchart TB
    A["POČÁTEK<br/>Výchozí stav muted = False"] --> B["ACTIVE<br/>Aktivní zvuk"]

    B -->|Stisk MUTE| C["MUTED<br/>Ztlumený zvuk"]

    C -->|Opětovný stisk MUTE| B

    B -->|Volume UP| B
    B -->|Volume DOWN| B

    C -->|Volume UP / Volume DOWN| D["Ukončení režimu MUTE<br/>Úprava hlasitosti"]

    D --> B

    B --> C
    C --> B
```

Při aktivaci MUTE program uloží aktuální hlasitost do proměnné lastVolume a nastaví hlasitost tuneru na hodnotu 0. Opětovným stisknutím tlačítka MUTE se původní hlasitost obnoví. Při stisknutí tlačítka Volume UP nebo Volume DOWN se režim MUTE automaticky ukončí a provede se úprava hlasitosti.

  
- **`si4703Library.py`** – Knihovna pro obousměrnou I2C komunikaci s FM tunerem Si4703. Zajišťuje kompletní inicializaci čipu, ladění frekvence, digitální regulaci hlasitosti v rozsahu 0–15, ovládání režimu MUTE a dekódování RDS dat (Radio Data System) pro získání názvů stanic.

#### Stavový automat inicializace FM tuner Si4703


``` mermaid
flowchart TB
    A["POČÁTEK<br/>Zahájení inicializace tuneru"] --> B["Příprava I2C pinů<br/>SDA = 0 / SCL = 1"]

    B --> C["Hardwarový reset Si4703<br/>RESET = 0 (100 ms)<br/>RESET = 1 (100 ms)"]

    C --> D["Uvolnění I2C pinů<br/>Nastavení vstupů s Pull-up"]

    D --> E["Inicializace sběrnice I2C<br/>Frekvence 100 kHz"]

    E --> F["Vymazání RDS bufferu<br/>Načtení registrů"]

    F --> G["Aktivace oscilátoru<br/>Zápis TEST1 = 0x8100"]

    G --> H["Čekání na oscilátor<br/>500 ms"]

    H --> I["Konfigurace registrů tuneru<br/>POWERCFG / SYSCONFIG1<br/>SYSCONFIG2 / SYSCONFIG3"]

    I --> J["Nastavení parametrů přijímače<br/>RDS / De-emphasis 50 µs<br/>FM krok 100 kHz<br/>Výchozí hlasitost 1"]

    J --> K["Čekání na dokončení konfigurace<br/>110 ms"]

    K --> L["TUNER READY<br/>FM tuner připraven k provozu"]
```

Inicializace začíná přípravou komunikačních pinů a hardwarovým resetem čipu. Následně se spustí sběrnice I2C a aktivuje interní oscilátor. Po jeho ustálení se nastaví potřebné registry, aktivuje příjem RDS a nakonfigurují parametry FM přijímače. Po dokončení inicializace je tuner připraven pro další operace.


#### Stavový automat ladění a vyhledávání stanic


``` mermaid
flowchart TB
    A["POČÁTEK<br/>Tuner inicializován"] --> B["READY<br/>Tuner připraven"]

    B -->|Station UP / Station DOWN| C["SEEK SETUP<br/>Nastavení směru vyhledávání"]

    C --> D["WAIT SEEK<br/>Čekání na dokončení SEEK"]

    D --> E{"Je příznak STC = 1?"}

    E -->|ANO| F["Dokončení SEEK<br/>Vymazání bitu SEEK"]

    E -->|NE| G{"Byl překročen limit<br/>5 sekund?"}

    G -->|NE| D
    G -->|ANO| F

    F --> B

    B -->|SetChannel frequency| H["TUNE SETUP<br/>Nastavení požadované frekvence"]

    H --> I["WAIT TUNE<br/>Čekání na dokončení TUNE"]

    I --> J{"Je příznak STC = 1?"}

    J -->|ANO| K["Dokončení TUNE<br/>Vymazání bitu TUNE"]

    J -->|NE| L{"Byl překročen limit<br/>5 sekund?"}

    L -->|NE| I
    L -->|ANO| K

    K --> B
```

Při stisknutí tlačítka Station UP nebo Station DOWN se spustí automatické vyhledávání stanice v požadovaném směru. Tuner aktivuje příznak SEEK a mikrokontrolér následně kontroluje stavový registr STATUSRSSI, ve kterém sleduje příznak STC (Seek/Tune Complete).

Při přímém výběru uložené stanice se využívá funkce si4703SetChannel(), která nastaví požadovanou frekvenci a aktivuje příznak TUNE. V obou případech program čeká na dokončení operace, přičemž maximální čekací doba je 5 sekund. Po dokončení nebo překročení časového limitu se příslušný řídicí příznak deaktivuje a tuner se vrací do připraveného stavu.


## Architektura ovládání a klávesnice

Namísto původně zamýšleného rotačního enkodéru využívá systém dvě odporové klávesnice ADKeyboard v3 napojené na ADC vstupy Raspberry Pi Pico W:

- **Klávesnice 1** => Obsluhuje primární funkce pro každodenní poslech:
  - ***Volume UP*** (`žluté tlačítko`) / ***Volume DOWN*** (`červené tlačítko`) pro úpravu hlasitosti.
  - ***Station UP*** (`zelené tlačítko`) / ***Station DOWN*** (`modré tlačítko`) pro vyhledávání a ladění stanic (`si4703SeekUp` / `si4703SeekDown`).
  - ***MUTE*** (`černé tlačítko`) pro okamžité ztlumení či obnovení zvuku.
   
- **Samostatná tlačítka*** => Služby pro správu předvoleb a navigaci v seznamu:
- ***List UP*** (`červené tlačítko`) / ***List DOWN*** (`žluté tlačítko`) pro procházení uložených stanic.
  - ***SAVE*** (`modré tlačítko`) pro uložení aktuálně naladěné stanice do paměti.
  - ***CHOOSE*** (`bílé tlačítko`) pro potvrzení a přeladění na vybranou předvolbu.
  - ***BACK*** (`zelené tlačítko`) pro opuštění režimu procházení seznamu předvoleb.

## Hlavní smyčka a časování

Program běží v optimalizované neblokující smyčce s periodou hlavního cyklu 50 ms (`time.sleep(0.05)`):

1. **Čtení vstupů a RDS:** Vstupy z klávesnic jsou vyhodnocovány s intervalem ošetření akcí (`keyPressInterval = 200 ms`). V hlavním režimu probíhá periodické dotazování RDS dat každých 150 ms (`rdsPollInterval_ms = 150`) pomocí funkce `si4703PollStationName()`, což umožňuje plynulou aktualizaci názvu stanice na displeji.

2. **Správa předvoleb:** Seznam stanic (`stations`) je dynamicky udržován a automaticky řazen vzestupně podle frekvence. Výchozí paměť obsahuje přednastavené stanice (např. KISS na 88.3 MHz a EVROPA 2 na 105.5 MHz).

3. **Vizuální zpětná vazba:** Displej Nokia 5110 okamžitě reaguje na změny stavu, přičemž stav FM modulu, aktuální frekvence, síť předvoleb a indikátor hlasitosti (či nápis `MUTE`) jsou přehledně vykreslovány v grafických blocích.


## Testování

### Tlačítka

Program na testování tlačítek naleznete _[`zde`](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/test/test_encoder.py)_

### Displej

Program na testování displeje naleznete _[`zde`](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/test/test_display.py)_

Testovaný kód pro displej naleznete _[`zde`](https://wokwi.com/projects/481611331371420673)_

### FM přijímač

Program na testování FM přijímače naleznete _[`zde`](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/test/test_display.py)_

Výstupem je výpis právě naladěné frekvence a nastavené hlasitosti.

### Individuální testování komponent

<table>
  <tr>
    <td align="center"><b>Si4703 FM přijímač</b></td>
    <td align="center"><b>ADKeyboar v3</b></td>
    <td align="center"><b>Nokia 5110 LCD</b></td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <video src="https://github.com/user-attachments/assets/ea2ce9a2-b096-408e-8b87-1e438e2023f0" controls width="100%"></video>
    </td>
    <td align="center" width="33%">
      <video src="https://github.com/user-attachments/assets/13a9ae38-508d-49f2-92bb-47ce1fcfc039" controls width="100%"></video>
    </td>
    <td align="center" width="33%">
      <video src="https://github.com/user-attachments/assets/d6dd7cca-1e51-40fd-a815-44030a28aa4a" controls width="100%"></video>
    </td>
  </tr>
</table>

### Simulace ve Wokwi
V prostředí Wokwi bylo vytvořeno zapojení všech používaných komponent a vlastní simulace FM modulu Si4703. Byla otestována komunikace I2C a digitální ladění frekvence pomocí MicroPythonu. Taktéž bylo otestováno ladění a MUTE enkodéru a funkčnost tlačítek ADKeyboard. 

**Odkaz na simulaci naleznete _[`zde`](https://wokwi.com/projects/480485965769085953)_**


## Časování

| Činnost | Způsob provedení | Interval | Cíl |
| :--- | :--- | :--- | :--- |
| **Čtení enkodéru (KY-040)** | Hlavní smyčka / IRQ | 10–20 ms | Plynulá detekce otáčení hřídele bez ztráty kroků |
| **Ošetření zákmitů tlačítka (Debounce)** | Softwarová detekce / Časové razítko | ~50 ms okno | Zamezení vícenásobného spuštění (double-triggering) při stisku |
| **Obnovení displeje (Nokia 5110)** | Periodická smyčka | Při změně / cca 100 ms | Vizuální zpětná vazba bez blikání displeje |
| **Čtení tuneru (Si4703 / RDS)** | Periodické dotazování | ~300–500 ms | Aktualizace stavu ladění, signálu a názvu stanice přes I2C |


## Použité knihovny a verze MicroPythonu

- **Verze MicroPythonu:** `v1.28.0` (využité prostředí ve Wokwi: `micropython-20260406-v1.28.0`)
- **Základní vestavěné knihovny:**
  - _[`machine`](https://docs.micropython.org/en/latest/library/machine.html)_ (pro obsluhu SPI, I2C, Pin a ADC)
  - _[`time`](https://docs.micropython.org/en/latest/library/time.html)_ (časové prodlevy a měření ticks)
  - _[`framebuf`](https://docs.micropython.org/en/latest/library/framebuf.html)_ (grafický buffer pro LCD)
- **Externí / převzaté knihovny:**
  - _[`si4703`](https://github.com/ryedwards/si4703RaspberryPi)_ – knihovna byla převzata a upravena pro MicroPython z výše uvedeného GitHub repozitáře


## Instrukční návod

### Popis částí

Fyzické rozhraní digitálního FM přijímače využívá několik základních prvků:

- **LCD displej Nokia 5110 (84×48 pixelů):** Slouží k přehlednému zobrazení aktuálního stavu FM modulu, právě naladěné frekvence v MHz, názvu stanice (získaného přes RDS nebo ze seznamu předvoleb), úrovně hlasitosti či indikace režimu MUTE.
- **Dvě odporové klávesnice ADKeyboard v3 (10 tlačítek celkem):** Slouží k plynulé navigaci, ovládání hlasitosti, vyhledávání stanic a správě uložených předvoleb.
- **Raspberry Pi Pico W:** Řídicí mikrokontrolér obstarávající logiku, komunikaci s tunerem, obsluhu periferií a neblokující časování.
- **3,5mm jack se sluchátky:** Slouží jako audio výstup a současně jako vestavěná anténa pro příjem FM signálu.

### Popis ovládacích prvků

Po spuštění zařízení začne rádio pracovat a na displeji se zobrazí výchozí frekvence a hlasitost. Chod zařízení řídí dvě klávesnice připojené na analogové vstupy (`ADC0` a `ADC1`). První klávesnice obstarává běžný poslech a ladění, zatímco druhá spravuje seznam uložených předvoleb.

![](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/images/Popis_desky.png)

## Ovládání a funkce tlačítek

Ovládání digitálního FM přijímače zajišťuje jedna klávesnice ADKeyboard v3 a 5 samostatných tlačítek na nepájivém poli (představuje druhou klávesnici), které jsou připojeny k analogovým či digitálním vstupům Raspberry Pi Pico W. První klávesnice umožňuje ovládat hlasitost, vyhledávat rozhlasové stanice a ztlumit zvuk. Druhá klávesnice slouží k ukládání stanic do předvoleb a následné navigaci v jejich seznamu.

### Primární ovládání

![](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/images/Popis_ADKeyboard.png)

- ***Volume UP*** (`žluté tlačítko`) / ***Volume DOWN*** (`červené tlačítko`): Slouží k postupné regulaci hlasitosti v rozsahu 0–15 s okamžitou vizuální odezvou na displeji (sloupcový graf / číselný údaj). Stiskem tlačítek hlasitosti se zároveň automaticky ruší režim `MUTE`.
- ***Station UP*** (`zelené tlačítko`) / ***Station DOWN*** (`modré tlačítko`): Slouží k automatickému vyhledávání a ladění stanic (`Seek Up` / `Seek Down`) v celém FM pásmu.
- ***MUTE*** (`černé tlačítko`): Slouží k okamžitému ztlumení audia nebo jeho obnovení na původní hodnotu hlasitosti.

### Podrobnější popis

#### *Nastavení hlasitosti*

Hlasitost přehrávaného zvuku lze upravovat pomocí tlačítek ***Volume UP*** (`žluté tlačítko`) a ***Volume DOWN*** (`červené tlačítko`). Každým stisknutím se hlasitost zvýší nebo sníží o jeden stupeň v rozsahu 0–15. Aktuální nastavená hodnota se průběžně zobrazuje na LCD displeji.


#### *Vyhledávání rozhlasových stanic*

K automatickému vyhledávání rozhlasových stanic slouží tlačítka ***Station UP*** (`zelené tlačítko`) a ***Station DOWN*** (`modré tlačítko`). Jejich stisknutím se spustí automatické ladění směrem nahoru nebo dolů v FM pásmu pomocí funkcí `si4703SeekUp` a `si4703SeekDown`. Přijímač následně vyhledá nejbližší dostupnou rozhlasovou stanici v požadovaném směru.


#### *Ztlumení zvuku*

Pro okamžité ztlumení přehrávaného zvuku slouží tlačítko ***MUTE*** (`černé tlačítko`). Jeho stisknutím dojde k nastavení hlasitosti na hodnotu 0, přičemž původní úroveň hlasitosti je zachována pro její následné obnovení. Opětovným stisknutím tlačítka MUTE se zvuk obnoví na předchozí hodnotu. Režim MUTE se zároveň automaticky ukončí při použití tlačítek pro zvýšení nebo snížení hlasitosti.


### Správa předvoleb

![](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/images/Popis%20tla%C4%8D%C3%ADtek.png)

- ***List UP*** (`červené tlačítko`) / ***List DOWN*** (`žluté tlačítko`): Slouží k procházení (listování) v seznamu uložených stanic (`stations`) bez okamžitého přeladění.
- ***SAVE*** (`modré tlačítko`): Uloží aktuálně naladěnou stanici a její název do paměti přístroje (automaticky se řadí vzestupně podle frekvence).
- ***CHOOSE*** (`bílé tlačítko`): Potvrdí a provede okamžité přeladění rádia na vybranou stanici ze seznamu předvoleb.
- ***BACK*** (`zelené tlačítko`): Slouží k opuštění režimu procházení seznamu stanic a návratu do výchozího zobrazení.

### Podrobnější popis

#### *Procházení seznamu předvoleb*

K procházení uložených rozhlasových stanic slouží tlačítka ***List UP*** (`červené tlačítko`) a ***List DOWN*** (`žluté tlačítko`) na druhé klávesnici. Pomocí těchto tlačítek se uživatel pohybuje mezi jednotlivými položkami seznamu uložených stanic. Během procházení nedochází k okamžitému přeladění přijímače, takže právě přehrávaná stanice zůstává beze změny.


#### *Ukládání rozhlasových stanic*

Pokud uživatel naladí stanici, kterou chce poslouchat i v budoucnu, může ji uložit do seznamu předvoleb pomocí tlačítka ***SAVE*** (`modré tlačítko` na druhé klávesnici). Do seznamu se uloží aktuálně naladěná frekvence včetně dostupného názvu stanice. Uložené stanice jsou automaticky řazeny vzestupně podle frekvence, což usnadňuje jejich pozdější vyhledávání.


#### *Výběr stanice a návrat do hlavního zobrazení*

Po nalezení požadované stanice lze výběr potvrdit tlačítkem ***CHOOSE*** (`bílé tlačítko`). Tím dojde k přeladění přijímače na frekvenci vybrané stanice. Pokud uživatel nechce pokračovat v procházení seznamu předvoleb, může stisknout tlačítko ***BACK*** (`zelené tlačítko`), které ukončí režim procházení a vrátí zařízení do výchozího zobrazení rádia.

Rozdělení ovládání mezi dvě samostatné klávesnice umožňuje oddělit funkce potřebné pro běžný poslech od správy uložených rozhlasových stanic. Ovládání zařízení tak zůstává přehledné a umožňuje pohodlnou regulaci hlasitosti, vyhledávání stanic i práci s uloženými předvolbami.


### Video ukázka

<div align="center">
  <a href="https://www.youtube.com/watch?v=ILbMItslnFw">
    <img src="https://img.youtube.com/vi/ILbMItslnFw/maxresdefault.jpg" alt="Video návod – česká verze" width="600">
    <p><i>▶ Kliknutím spustíte video návod v českém jazyce</i></p>
  </a>
</div>

<div align="center">
  <a href="https://www.youtube.com/watch?v=LVZH6REYgMs">
    <img src="https://img.youtube.com/vi/LVZH6REYgMs/maxresdefault.jpg" alt="Video návod – ruská verze" width="600">
    <p><i>▶ Kliknutím spustíte video návod v ruském jazyce</i></p>
  </a>
</div>

_[`Česky`](https://youtu.be/ILbMItslnFw)_
_[`Rusky`](https://youtu.be/LVZH6REYgMs)_

# Poster


# Požadavky

- [ ] Návrh blokového schématu a případné jeho přepracování do finální verze
- [ ] Otestování samostatných bloků projektu (FM přijímač, LCD displej, enkodér a tlačítka)
- [ ] Sestavení na desku se všemi částmi a její finální otestování
- [ ] Finální zpracování Githubu + README
- [ ] Plakát
- [ ] Demonstrační video


# Plán práce

### 1. Týden
- [x] Zjištění problematiky projektu a domluva na funkcích
- [x] Založení Github repozitáře
- [x] Vytvoření seznamu komponent + přiložit odkazy
- [x] Návrh blokové schématu zapojení (případně jej pak upravit)
- [x] Plán časování

### 2. Týden 
- [x] Udělat úpravy podle připomínek z excel tabulky
- [x] Vytvoření a otestování kódu pro displej (pro zobrazení přijímaného signálu -> zobrazení čísel (frekvence a hlasitost))
- [x] Vytvoření a otestování kódu pro tlačítka (zjistit, jak fungují + datasheet)
- [x] Vytvoření a otestování kódu pro FM přijímač (rozchodit knihovnu a otestovat v laboratoři)
- [x] Uložení funkčních komponentů na Github
- [x] Aktualizování schématu zapojení (blokové i ve Wowki)
- [x] Nahrát knihovnu pro FM příjem3
- [x] Nahrát kód pro tlačítka a enkodér
- [x] Nahrát kód pro displej

###  3. Týden
- [x] Vytvoření záznamu testovaných částí (foto či video) -> za minulý týden
- [x] Sestavení prototypu s klíčovými funkcemi
- [ ] Záznamy a řešené problémy integrace
- [x] Doplnění ovládání RDS do knihovny FM přijímače a jeho otestování

### 4. Týden
- [ ] Výsledky testů
- [ ] Ověření stability prototypu
- [ ] Návrh plakátu a osnova ukázky

### 5. Týden
- [ ] Kompletní finalizace projektu
- [ ] Dokončení plakátu
- [ ] Dokončení Githubu
- [ ] Natočení demonstračního videa a vložení na Github

## Reference
1. [MicroPython course labs DE2](https://gitlab.fekt.vut.cz/fryza/micropython-course-labs)
2. [Rasberry Pi Pico Pinout](https://pico.pinout.xyz/)
3. [Arduino rotary encoder uder manual](https://cdn.shopify.com/s/files/1/0672/9409/files/ky-040-rotary-encoder-datasheet-and-tutorial.pdf)
4. [si4703 Raspberry Pi GPIO Python Library](https://github.com/ryedwards/si4703RaspberryPi)

### Jiné zdroje k projektu (později budou odstraněny)
1. [Gravity: Expansion Board for Raspberry Pi Pico / Pico 2](https://www.dfrobot.com/product-2393.html)
2. [Si4703 FM Radio Receiver](https://pmdway.com/products/si4703-rds-fm-radio-tuner-evaluation-breakout-board?srsltid=AYCX9vKLGemZAaw2HZfW6TDdMDwJ-ylaad4x8F2DHs_wG2OiNv1dP0B4)
3. [Graphic LCD 84x48 - Nokia 5110](https://naylampmechatronics.com/lcd-alfanumerico/989-display-lcd-nokia-5110.html)
4. [ADKeyboard v3](https://botland.store/keyboards/3560-adkeyboard-v3-keyboard-module-with-colorful-buttons-6959420901197.html)
5. [Rotační enkodér KY-040](https://botland.store/encoders/16558-rotation-sensor-encoder-20-pulses-okystar-ky-040-5904422366278.html#product_tab_description)
