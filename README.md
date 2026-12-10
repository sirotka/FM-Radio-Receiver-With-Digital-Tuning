[![Documentation](https://img.shields.io/badge/Documentation-Sphinx-blue?logo=sphinx&logoColor=white)](https://sirotka.github.io/FM-Radio-Receiver-With-Digital-Tuning/)
[![MicroPython](https://img.shields.io/badge/Firmware-MicroPython-blue?logo=python&logoColor=white)](https://micropython.org/)
[![Raspberry Pi Pico](https://img.shields.io/badge/Hardware-Raspberry%20Pi%20Pico%20W-red?logo=raspberrypi&logoColor=white)](https://www.raspberrypi.com/products/raspberry-pi-pico/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/LICENSE)

# FM radio receiver with digital tuning

Členové týmu

1. Ekaterina Krupenko (zodpovědná za simulaci ve Wokwi, testování na fyzické desce)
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
FM-Radio-Receiver-With-Digital-Tuning/
├── .github/
│   └── workflows/
│       └── documentation.yml
├── 3D_model/
│   ├── FM_Radio.blend
│   ├── FM_Radio.glb
│   └── FM_Radio.png
├── Integrace/
│   ├── Libraries/
│   │   ├── Si4703Library.py
│   │   ├── adkeyboard.py
│   │   └── nokia5110.py
│   └── main.py
├── doc_sphinx/
│   ├── requirements.txt
│   ├── source/
│   │   ├── api/
│   │   ├── _static/
│   │   ├── conf.py
│   │   ├── index.rst
│   │   ├── main_application.rst
│   │   ├── hardware.rst
│   │   ├── controls.rst
│   │   └── testing.rst
│   └── build/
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
│   ├── videos/
│   │   ├── test_FM_tuner.mp4
│   │   ├── test_buttons.mp4
│   │   └── test_display.mp4
│   ├── Compact FM Radio Product Design Render.png
│   ├── FM_Radio_Poster_A2-1.jpg
│   ├── FM_Radio_Poster_A2.pdf
│   ├── FMradio.drawio.png
│   ├── Popis tlačítek.png
│   ├── Popis_ADKeyboard.png
│   ├── Popis_desky.png
│   ├── Schéma zapojení komponent.png
│   ├── Schéma zapojení.png
│   ├── Technical FM Radio Receiver Interface.png
│   ├── blockdiagram.drawio.png
│   ├── blockdiagram.png
│   ├── button_controls.png
│   └── circuit_diagram_components.png
├── lab/
│   └── BPC-DE2 TEAM PROJECT FM RADIO/
│       └── [další projektové soubory]
├── test/
│   ├── preposlani/
│   ├── si4703Library.py
│   ├── testFM.py
│   ├── test_display.py
│   └── test_encoder.py
├── .gitignore
├── .readthedocs.yaml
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

![Schéma zapojení](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/images/Sch%C3%A9ma%20zapojen%C3%AD%20komponent.png)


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
Základem rádiové části je digitální FM tuner _[`Si4703`](https://cdn.sparkfun.com/assets/learn_tutorials/2/7/4/Si4703_datasheet.pdf)_, který s mikrokontrolérem komunikuje přes sběrnici I2C. Kromě datových vodičů SDA a SCL je připojen také resetovací pin a vývod GPIO2/IRQ. 
- ***Zpracování signálu***: Čip obstarává kompletní příjem, demodulaci a stereofonní dekódování FM vysílání v běžném rozhlasovém pásmu 87,5–108,0 MHz. K tomuto byla použita tato _[`knihovna`](https://github.com/ryedwards/si4703RaspberryPi)_.
- ***Dekódování RDS (Radio Data System)***: Přijímač načítá dostupné RDS skupiny 0A a 0B, které nesou název stanice (PS). Software z přijatých znaků postupně sestavuje název stanice a zobrazuje jej na displeji. Název může být zobrazen i před přijetím všech osmi znaků.
- ***Regulace hlasitosti***: Hlasitost se nastavuje digitálně zápisem do registru tuneru v rozsahu 0–15. Funkce MUTE je v hlavním programu realizována nastavením hlasitosti na 0 a uložením předchozí hodnoty pro její pozdější obnovení.
- ***Anténa***: Jako přijímací anténa pro FM signál slouží sluchátkový kabel.


### _Ovládání hlasitosti, ladění frekvence a správa předvoleb_
Pro ovládání zařízení se používá jedna odporová klávesnice _[`ADKeyboard v3`](https://media.digikey.com/pdf/Data%20Sheets/DFRobot%20PDFs/DFR0075_Web.pdf)_ připojená k analogovému vstupu `ADC0` (GP26). Klávesnice obsahuje pět tlačítek zapojených přes odporovou síť. Každé tlačítko vytváří jinou napěťovou úroveň, kterou program vyhodnocuje pomocí prahových hodnot naměřených funkcí `ADC.read_u16()`.

Druhou skupinu ovládacích prvků tvoří pět samostatných tlačítek na nepájivém poli připojených k digitálním vstupům GP3, GP12, GP15, GP14 a GP13. V programu jsou tyto vstupy nastaveny jako `Pin.IN` s interním `Pin.PULL_UP`; stisk tlačítka je proto detekován logickou nulou.

#### První klávesnice
- ***Tlačítka 1 a 2 (Volume UP a Volume DOWN)***: Slouží k přímé úpravě hlasitosti v registru tuneru s okamžitou odezvou na obrazovce.
- ***Tlačítka 3 a 4 (Station DOWN a Station UP)***: Slouží k přeladění na nejbližší nižší, respektive vyšší, stanici.
- ***Tlačítko 5 (MUTE)***: Slouží k vypnutí a opětovnému zapnutí hlasitosti rádia.
- 
#### Samostatná tlačítka
- ***Tlačítka 1 a 2 (List UP a List DOWN)***: Slouží k listování v seznamu uložených stanic. Samotný posun kurzoru ještě nemění frekvenci, dokud uživatel volbu nepotvrdí.
- ***Tlačítko 3 (BACK)***: Slouží k vystoupení ze seznamu uložených stanic.
- ***Tlačítko 4 (SAVE)***: Uloží stanici do seznamu předvoleb.
- ***Tlačítko 5 (CHOOSE)***: Přeladí rádio na právě vybranou stanici v seznamu.

Software v dodané podobě neimplementuje časové odrušení zákmitů tlačítek (*debounce*). Hlavní program kontroluje uživatelské vstupy v intervalu 200 ms; při držení tlačítka tak může být stejný příkaz vyvolán opakovaně.


### _Uživatelské rozhraní_
Vizuální zpětnou vazbu obstarává LCD displej _[`Nokia 5110`](https://cdn.sparkfun.com/assets/b/1/b/e/f/Nokia5110.pdf)_ (84 × 48 pixelů) připojený přes SPI sběrnici. Funkce `draw_radio_screen()` vykresluje následující údaje:
- ***Stav přijímače***: Textové označení `FM: ON` (v současném programu je tento stav předáván funkci napevno jako `True`).
- ***Hlavní údaj o frekvenci***: Aktuálně naladěná frekvence v MHz.
- ***Identifikace stanice***: Název stanice sestavený z dostupných RDS dat nebo výchozí text `MANUAL`.
- ***Indikátor hlasitosti***: Číselný údaj v rozsahu 0–15 a grafický sloupcový ukazatel.
- ***Indikace MUTE***: Při aktivním ztlumení se místo údaje o hlasitosti zobrazí nápis `MUTE`.

Displej nezobrazuje celý seznam uložených předvoleb. Při procházení seznamu se na displeji zobrazuje právě vybraná stanice a její frekvence.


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
| VCC | 3V3 | Blok **Analog** (Pin 3V3) | Napájení odporové sítě tlačítek (3,3 V) |
| GND | GND | Blok **Analog** (Pin GND) | Společná zem |
| OUT (S) | GP26 | Blok **Analog** (Pin GP26 / A) | Analogový vstup ADC0 pro čtení pěti tlačítek |

### _Samostatná tlačítka_

| Funkce tlačítka | Pico Pin Name | Blok / Konektor na desce | Funkce / Popis zapojení |
| :--- | :--- | :--- | :--- |
| List UP | GP3 | Blok **Digital** (Pin GP3 / D) | Digitální vstup s interním pull-up; stisk je aktivní v logické 0 |
| List DOWN | GP12 | Blok **Digital** (Pin GP12 / D) | Digitální vstup s interním pull-up; stisk je aktivní v logické 0 |
| BACK | GP15 | Blok **Digital** (Pin GP15 / D) | Digitální vstup s interním pull-up; stisk je aktivní v logické 0 |
| SAVE | GP14 | Blok **Digital** (Pin GP14 / D) | Digitální vstup s interním pull-up; stisk je aktivní v logické 0 |
| CHOOSE | GP13 | Blok **Digital** (Pin GP13 / D) | Digitální vstup s interním pull-up; stisk je aktivní v logické 0 |


# Softwarový popis

Software digitálního FM přijímače je naprogramován v jazyce **MicroPython**. Hlavní skript zajišťuje inicializaci periferií, načítání ovládacích prvků, řízení FM tuneru a aktualizaci displeje. Samostatné moduly obsluhují odporovou klávesnici, LCD displej a komunikaci s tunerem Si4703.

## Struktura modulů

Zdrojový kód je rozdělen do samostatných souborů. Hlavní aplikační moduly jsou umístěny v kořenovém adresáři projektu:

- **`main.py`** – Hlavní aplikační skript. Inicializuje displej, klávesnici a FM tuner, nastavuje výchozí frekvenci a hlasitost, zpracovává příkazy z tlačítek a aktualizuje údaje zobrazované na LCD. Obsahuje také hlavní provozní smyčku a správu seznamu předvoleb.

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 80, "rankSpacing": 90, "curve": "linear"}, "themeVariables": {"fontSize": "16px"}}}%%
flowchart TB
    A["POČÁTEK<br/>Spuštění hlavní aplikace"]
    B["Inicializace periferií<br/>LCD, ADC0, GPIO, Si4703"]
    C["Inicializace tuneru<br/>Naladění 98,7 MHz<br/>Nastavení hlasitosti 8"]
    D["RADIO<br/>Běžný režim rádia"]
    E["BROWSE<br/>Procházení předvoleb"]

    A --> B
    B --> C
    C --> D

    D -->|Volume UP / DOWN<br/>Station UP / DOWN<br/>MUTE| D
    D -->|List UP / DOWN| E

    E -->|List UP / DOWN<br/>SAVE<br/>Volume / Station / MUTE| E
    E -->|CHOOSE - přeladění na vybranou stanici| D
    E -->|BACK - návrat k naladěné stanici| D
```

Vysvětlení: Po spuštění programu se inicializují periferie a tuner Si4703. Hlavní program následně nastaví frekvenci 98,7 MHz a hlasitost 8 a načte aktuální údaje z tuneru. Stisknutím `List UP` nebo `List DOWN` se aktivuje procházení předvoleb. Výběr se na tuner přenese až tlačítkem `CHOOSE`; tlačítko `BACK` ukončí procházení a znovu načte údaje o skutečně naladěné stanici. V režimu procházení zůstávají dostupné i další příkazy. Příkazy pro změnu hlasitosti nebo SEEK mohou přes `update_display()` znovu načíst údaje z tuneru a přepsat právě prohlíženou položku. Tlačítko `SAVE` v tomto režimu ukládá hodnoty aktuálně uložené v proměnných `station` a `frequency`, které mohou představovat vybranou předvolbu.

  
- **`nokia5110.py`** – Ovladač grafického LCD displeje Nokia 5110. Zajišťuje SPI komunikaci, správu grafického bufferu (`framebuf`) a vykreslování stavu přijímače, frekvence, názvu stanice v inverzním rámečku, číselné hlasitosti, sloupcového ukazatele nebo nápisu `MUTE`.


#### Stavový automat příjmu RDS a aktualizace displeje

```mermaid
flowchart TB
    A["POČÁTEK<br/>Spuštění hlavní smyčky"] --> B["Čekání v hlavní smyčce<br/>50 ms"]
    B --> C{"Uplynulo 150 ms<br/>od poslední aktualizace?"}
    C -->|NE| B
    C -->|ANO| D{"Je aktivní procházení předvoleb<br/>listIsActive?"}
    D -->|ANO| B
    D -->|NE| E["UpdateData()<br/>Aktualizace údajů z tuneru"]
    E --> F["Načtení frekvence<br/>si4703GetChannel()"]
    F --> G["Kontrola RDS<br/>si4703PollStationName(max_groups=4)"]
    G --> H["Načtení dostupných RDS skupin<br/>Dokud je RDSR = 1, maximálně 4 skupiny"]
    H --> I{"Obsahuje skupina typ 0A nebo 0B?"}
    I -->|ANO| J["Zpracování znaků PS<br/>Doplnění až dvou znaků do bufferu"]
    I -->|NE| H
    J --> L["Sestavení dostupného názvu stanice"]
    L --> M{"Je sestavený název neprázdný?"}
    M -->|ANO| N["Aktualizace proměnné station"]
    M -->|NE| O["Zachování předchozího názvu stanice"]
    N --> P["Načtení hlasitosti<br/>si4703GetVolume()"]
    O --> P
    P --> Q["Vykreslení displeje<br/>draw_radio_screen()"]
    Q --> B
```

Vysvětlení: Hlavní smyčka kontroluje časový interval 150 ms. Pokud interval uplynul a není aktivní procházení předvoleb, zavolá se `UpdateData()`. Ta načte aktuální frekvenci, zavolá `si4703PollStationName(max_groups=4)` a načte hlasitost tuneru. Funkce RDS zpracuje nejvýše čtyři dostupné skupiny v jednom volání a skončí dříve, pokud příznak `RDSR` signalizuje, že žádná další skupina není připravena.

Název stanice se sestavuje ze skupin 0A a 0B, které nesou osm znaků PS, po dvou znacích v jedné skupině. Použitá funkce `si4703PollStationName()` však nečeká na úplné přijetí všech osmi znaků; může proto vrátit i částečně sestavený název. Pokud zatím žádný znak není k dispozici, hlavní program zachová předchozí hodnotu proměnné `station`.

Při změně frekvence nebo spuštění SEEK se RDS buffer vymaže. Během procházení předvoleb je pravidelná aktualizace RDS a displeje přes hlavní časovač pozastavena.

  
- **`adkeyboard.py`** – Modul pro obsluhu jedné odporové klávesnice ADKeyboard v3 připojené k ADC0 (GP26). Třída `ADKeyboard` čte surové hodnoty ADC pomocí `read_u16()` a podle prahových hodnot rozlišuje pět tlačítek. Funkce `was_pressed()` v dodané podobě pouze vrací aktuálně rozpoznané tlačítko a neprovádí časové odrušení zákmitů (*debounce*). Pět samostatných tlačítek pro správu předvoleb je obsluhováno přímo v `main.py` přes digitální vstupy GPIO.
  
#### Stavový automat obsluhy klávesnice a tlačítek

```mermaid
flowchart TB
    A["POČÁTEK<br/>Spuštění hlavní smyčky"] --> B["Čekání 50 ms<br/>time.sleep(0.05)"]
    B --> C{"Uplynulo 200 ms<br/>od poslední kontroly tlačítek?"}
    C -->|NE| B
    C -->|ANO| D["Načtení ADKeyboard v3<br/>ADC0 / GP26"]
    D --> E{"Bylo rozpoznáno tlačítko 1–5?"}
    E -->|ANO| F["Přiřazení funkce ADKeyboard<br/>Volume / Station / MUTE"]
    E -->|NE| G["Kontrola samostatných tlačítek<br/>GPIO 3, 12, 15, 14, 13"]
    G --> H{"Byl detekován stisk?"}
    H -->|ANO| I["Přiřazení funkce GPIO tlačítka<br/>List / BACK / SAVE / CHOOSE"]
    H -->|NE| J["Žádný příkaz<br/>key = None"]
    F --> K["radioControlByKeyboard(key)"]
    I --> K
    J --> K
    K --> B
```

Hlavní smyčka se opakuje s prodlevou 50 ms, ale funkce `getKey()` se volá pouze po uplynutí intervalu 200 ms. Nejprve se načte analogová klávesnice na ADC0. Pokud není rozpoznáno žádné tlačítko, program prochází samostatné digitální vstupy v pořadí GP3, GP12, GP15, GP14 a GP13. Pokud je tlačítko nalezeno, jeho funkce se předá do `radioControlByKeyboard()`. Analogová klávesnice má přednost před samostatnými tlačítky, protože se kontroluje jako první. Vstupy jsou aktivní v logické nule. Funkce `was_pressed()` v dodaném modulu neprovádí debounce a při podržení tlačítka může být stejný příkaz vyvoláván opakovaně v dalších kontrolních intervalech.


#### Stavový automat regulace hlasitosti a funkce MUTE

```mermaid
flowchart TB
    A["POČÁTEK<br/>Výchozí stav muted = False"] --> B["ACTIVE<br/>Zvuk není ztlumen"]
    B -->|Stisk MUTE| C["Uložení aktuální hlasitosti<br/>lastVolume = aktuální hlasitost"]
    C --> D["MUTED<br/>Nastavení hlasitosti na 0"]
    D -->|Opětovný stisk MUTE| E["Obnovení hlasitosti<br/>si4703SetVolume(lastVolume)"]
    E --> B
    B -->|Volume UP / Volume DOWN| F["Změna hlasitosti o jeden stupeň"]
    F --> B
    D -->|Volume UP / Volume DOWN| G["Ukončení MUTE<br/>Změna hlasitosti o jeden stupeň"]
    G --> B
```

Při aktivaci MUTE program načte aktuální hlasitost tuneru do proměnné `lastVolume` a nastaví hlasitost na 0. Opětovným stisknutím tlačítka MUTE se uložená hodnota obnoví. Stisknutí tlačítka Volume UP nebo Volume DOWN nastaví `muted = False` a upraví hlasitost o jeden stupeň. Omezení rozsahu 0–15 zajišťuje metoda `si4703SetVolume()` v knihovně tuneru.

  
- **`si4703Library.py`** – Knihovna pro obousměrnou komunikaci I2C s FM tunerem Si4703. Zajišťuje inicializaci čipu, přímé ladění frekvence, automatické vyhledávání stanic, nastavení a čtení hlasitosti v rozsahu 0–15 a načítání RDS dat. Samostatná funkce MUTE není v knihovně implementována; hlavní program ji realizuje uložením předchozí hlasitosti a nastavením hlasitosti tuneru na 0.

#### Stavový automat inicializace FM tuneru Si4703

```mermaid
flowchart TB
    A["POČÁTEK<br/>Zahájení inicializace tuneru"] --> B["Příprava I2C pinů<br/>SDA = 0 / SCL = 1"]
    B --> C["Hardwarový reset Si4703<br/>RESET = 0 (100 ms)<br/>RESET = 1 (100 ms)"]
    C --> D["Uvolnění I2C pinů<br/>Vstupy s pull-up"]
    D --> E["Inicializace I2C<br/>100 kHz"]
    E --> F["Vymazání interního RDS bufferu<br/>Načtení registrů"]
    F --> G["Aktivace oscilátoru<br/>Zápis TEST1 = 0x8100"]
    G --> H["Čekání na oscilátor<br/>500 ms"]
    H --> I["Konfigurace registrů<br/>POWERCFG / SYSCONFIG1<br/>SYSCONFIG2 / SYSCONFIG3"]
    I --> J["Aktivace RDS a nastavení parametrů<br/>De-emphasis 50 µs<br/>Krok 100 kHz<br/>Výchozí hlasitost 1"]
    J --> K["Čekání po konfiguraci<br/>110 ms"]
    K --> L["TUNER READY<br/>Inicializace dokončena"]
    L --> M["Následné nastavení v main.py<br/>Frekvence 98,7 MHz<br/>Hlasitost 8"]
```

Inicializace začíná nastavením SDA a SCL do požadovaných stavů a hardwarovým resetem čipu. Poté se piny uvolní pro I2C a spustí se sběrnice s frekvencí 100 kHz. Knihovna aktivuje oscilátor zápisem do registru `TEST1` a čeká 500 ms. Následně nastaví registry tuneru, aktivuje RDS, evropskou de-emfázi 50 µs a krok ladění 100 kHz. V rámci inicializace se nastaví hlasitost na 1. Po dokončení inicializace hlavní program nastaví frekvenci 98,7 MHz a hlasitost 8.


#### Stavový automat ladění a vyhledávání stanic

```mermaid
flowchart TB
    A["POČÁTEK<br/>Tuner inicializován"] --> B["READY<br/>Tuner připraven"]
    B -->|Station UP / Station DOWN| C["SEEK SETUP<br/>Nastavení směru SEEK"]
    C --> D["WAIT SEEK<br/>Čtení registru STATUSRSSI"]
    D --> E{"Je STC = 1?"}
    E -->|ANO| F["Ukončení SEEK<br/>Vymazání bitu SEEK"]
    E -->|NE| G{"Uplynulo 5 sekund?"}
    G -->|NE| H["Čekání 20 ms"]
    H --> D
    G -->|ANO| F
    F --> B
    B -->|Přímé naladění frekvence| I["TUNE SETUP<br/>Volání si4703SetChannel<br/>Nastavení požadované frekvence"]
    I --> J["WAIT TUNE<br/>Čtení registru STATUSRSSI"]
    J --> K{"Je STC = 1?"}
    K -->|ANO| L["Ukončení TUNE<br/>Vymazání bitu TUNE"]
    K -->|NE| M{"Uplynulo 5 sekund?"}
    M -->|NE| N["Čekání 20 ms"]
    N --> J
    M -->|ANO| L
    L --> B
```

Při stisknutí tlačítka Station UP nebo Station DOWN se spustí automatické vyhledávání stanice v požadovaném směru. Knihovna nastaví příznak `SEEK` a v cyklu čte registr `STATUSRSSI`, ve kterém sleduje příznak `STC` (Seek/Tune Complete). Mezi kontrolami čeká 20 ms.

Při přímém výběru uložené stanice se využívá funkce `si4703SetChannel()`, která nastaví požadovanou frekvenci a aktivuje příznak `TUNE`. U obou operací je čekání omezeno na 5 sekund. Po zaznamenání `STC` nebo po uplynutí časového limitu knihovna provede závěrečné čtení registrů, deaktivuje řídicí bit a vrátí řízení hlavnímu programu. Operace jsou synchronní, takže během jejich provádění se hlavní smyčka neprovádí.


## Architektura ovládání a klávesnice

Namísto původně zamýšleného rotačního enkodéru využívá finální zařízení jednu  klávesnici **ADKeyboard v3** připojenou na `ADC0` (GP26) a pět samostatných tlačítek připojených na digitální vstupy GPIO mikrokontroléru Raspberry Pi Pico W:

- **ADKeyboard v3** => Obsluhuje primární funkce pro každodenní poslech:
  - ***Volume UP*** (`žluté tlačítko`) / ***Volume DOWN*** (`červené tlačítko`) pro úpravu hlasitosti.
  - ***Station UP*** (`zelené tlačítko`) / ***Station DOWN*** (`modré tlačítko`) pro automatické vyhledávání stanic (`si4703SeekUp` / `si4703SeekDown`).
  - ***MUTE*** (`černé tlačítko`) pro okamžité ztlumení nebo obnovení zvuku.

- **Samostatná tlačítka** => Slouží pro správu předvoleb a navigaci v seznamu:
  - ***List UP*** (`červené tlačítko`, GP3) / ***List DOWN*** (`žluté tlačítko`, GP12) pro procházení uložených stanic.
  - ***BACK*** (`zelené tlačítko`, GP15) pro opuštění režimu procházení.
  - ***SAVE*** (`modré tlačítko`, GP14) pro uložení aktuálně vybraných hodnot stanice a frekvence do seznamu předvoleb v RAM.
  - ***CHOOSE*** (`bílé tlačítko`, GP13) pro potvrzení výběru a přeladění na zvolenou předvolbu.


## Hlavní smyčka a časování

Program běží v periodické hlavní smyčce s prodlevou 50 ms (`time.sleep(0.05)`). Ne všechny operace jsou neblokující: funkce ladění a vyhledávání stanic čekají synchronně na dokončení operace tuneru.

1. **Čtení vstupů:** Funkce `getKey()` se volá, jakmile od předchozí kontroly uplyne alespoň `keyPressInterval = 200 ms`. Nejprve se načte ADKeyboard v3 na ADC0 a při absenci stisku se zkontrolují samostatná tlačítka na GPIO. V modulu `adkeyboard.py` není v aktuální podobě implementováno časové odrušení zákmitů.

2. **Aktualizace RDS a displeje:** V běžném režimu se po uplynutí alespoň `rdsPollInterval_ms = 150 ms` volá `update_display()`, která načte aktuální frekvenci, dostupná RDS data a hlasitost a následně překreslí displej. Skutečný interval může být delší, pokud hlavní smyčku zdržuje jiná synchronní operace. Během procházení předvoleb (`listIsActive = True`) se tato pravidelná aktualizace neprovádí.

3. **Ladění a vyhledávání:** Funkce SEEK a TUNE kontrolují registr `STATUSRSSI` v intervalu 20 ms a čekají nejvýše 5 sekund. Během této synchronní operace je hlavní smyčka pozastavena.

4. **Správa předvoleb:** Seznam `stations` je uložen v operační paměti RAM a automaticky řazen vzestupně podle frekvence. Po spuštění obsahuje výchozí položky KISS (88,3 MHz) a EVROPA 2 (105,5 MHz). Změny provedené tlačítkem SAVE se v aktuálním programu neukládají do trvalé paměti a po restartu se ztratí.

5. **Vizuální zpětná vazba:** Displej Nokia 5110 zobrazuje stav přijímače, aktuální frekvenci, název stanice, hlasitost nebo indikaci `MUTE`. Při procházení předvoleb zobrazuje právě vybranou položku, nikoliv celý seznam stanic.


### Časování

| Činnost | Způsob provedení | Interval / limit | Poznámka |
| :--- | :--- | :--- | :--- |
| **Hlavní smyčka** | Periodická smyčka | 50 ms | `time.sleep(0.05)` |
| **Kontrola tlačítek** | Periodická kontrola | 200 ms | `keyPressInterval` |
| **Aktualizace RDS a displeje** | Periodické dotazování | 150 ms | Pouze mimo procházení předvoleb |
| **Kontrola dokončení SEEK/TUNE** | Čtení registru `STATUSRSSI` | 20 ms | Opakuje se do nastavení `STC` |
| **Maximální čekání SEEK/TUNE** | Časový limit | 5 s | Po limitu se operace ukončí |
| **I2C komunikace se Si4703** | Sběrnice I2C | 100 kHz | Nastavení v `si4703Init()` |


# Instalace a spuštění projektu

## Příprava Raspberry Pi Pico W

Pro provoz FM přijímače je potřeba vývojová deska **Raspberry Pi Pico W** s nainstalovaným firmwarem **MicroPython**.

1. Stáhněte firmware MicroPython určený pro Raspberry Pi Pico W z _[`oficiálních stránek MicroPythonu`](https://micropython.org/download/RPI_PICO_W/)_.
2. Připojte desku k počítači pomocí USB kabelu při současném držení tlačítka **BOOTSEL**.
3. Po zobrazení jednotky `RPI-RP2` zkopírujte stažený soubor s firmwarem `.uf2` na tuto jednotku.
4. Deska se automaticky restartuje a bude připravena pro práci s MicroPythonem.

## Nahrání programu do Raspberry Pi Pico W

Zdrojové soubory potřebné pro spuštění aplikace se nacházejí v adresáři `Integrace/`.

Pro nahrání programu lze použít například vývojové prostředí _[`Thonny`](https://thonny.org/)_, které podporuje práci s MicroPythonem a souborovým systémem desky.

1. Připojte Raspberry Pi Pico W k počítači.
2. V prostředí Thonny nastavte interpret **MicroPython (Raspberry Pi Pico)** a vyberte odpovídající sériový port.
3. Nahrajte hlavní soubor `Integrace/main.py` do kořenového adresáře souborového systému desky.
4. Nahrajte všechny tři knihovny z adresáře `Integrace/Libraries/` rovněž do kořenového adresáře desky:
   - `adkeyboard.py`
   - `nokia5110.py`
   - `Si4703Library.py`

**Důležité:** Hlavní program a všechny tři knihovny musí být umístěny ve stejném adresáři na desce. Hlavní program totiž importuje knihovny přímo podle jejich názvů.

Po nahrání uložte hlavní program na desku pod názvem `main.py`. Při následném restartu Raspberry Pi Pico W se aplikace automaticky spustí.

## Generování technické dokumentace Sphinx

Projekt obsahuje zdrojové soubory technické dokumentace vytvořené pomocí nástroje **Sphinx**. Dokumentaci lze sestavit lokálně na počítači s nainstalovaným Pythonem.

Použité závislosti jsou uvedeny v souboru `doc_sphinx/requirements.txt`.

### Instalace potřebných nástrojů

Doporučená je instalace **Pythonu 3.12**. V kořenovém adresáři repozitáře otevřete PowerShell a postupujte následovně:

1. **Vytvoření virtuálního prostředí:**

   ```powershell
   py -3.12 -m venv .venv
   ```

2. **Aktivace virtuálního prostředí:**

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

3. **Instalace potřebných knihoven:**

   ```powershell
   python -m pip install -r .\doc_sphinx\requirements.txt
   ```

### Sestavení HTML dokumentace

Po instalaci závislostí spusťte v kořenovém adresáři repozitáře následující příkaz:

```powershell
sphinx-build -E -a -b html .\doc_sphinx\source .\doc_sphinx\build\html
```

Vygenerované HTML soubory budou uloženy do adresáře `doc_sphinx/build/html/`.

Hlavní stránku dokumentace lze otevřít příkazem:

```powershell
Start-Process .\doc_sphinx\build\html\index.html
```

### Online dokumentace

Dokumentace je automaticky sestavována a publikována prostřednictvím **GitHub Actions** při změnách ve větvi `main`.

Veřejná verze dokumentace je dostupná na následujícím odkazu:

[![Sphinx Documentation](https://img.shields.io/badge/Documentation-Sphinx-blue?logo=sphinx&logoColor=white)](https://sirotka.github.io/FM-Radio-Receiver-With-Digital-Tuning/)

Případně lze otevřít přímo [FM Radio Receiver – Sphinx Documentation](https://sirotka.github.io/FM-Radio-Receiver-With-Digital-Tuning/).



## Testování

### Tlačítka

Obsluha finální kombinace klávesnice ADKeyboard v3 a pěti samostatných tlačítek je integrována v `main.py`. Soubor `test_encoder.py` souvisí s původně zamýšleným rotačním enkodérem KY-040 a nepředstavuje test finálního ovládání.

Původní test enkodéru a klávesnice ADKeyboard naleznete _[`zde`](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/test/test_encoder.py)_

### Displej

Program na testování displeje naleznete _[`zde`](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/test/test_display.py)_

Testovaný kód pro displej naleznete _[`zde`](https://wokwi.com/projects/481611331371420673)_

### FM přijímač

Program na testování FM přijímače naleznete _[`zde`](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/test/testFM.py)_

Výstupem je výpis právě naladěné frekvence a nastavené hlasitosti.

### Individuální testování komponent

<table>
  <tr>
    <td align="center"><b>Si4703 FM přijímač</b></td>
    <td align="center"><b>ADKeyboard v3</b></td>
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

Simulace odpovídá finálnímu zapojení a využívá stejnou řídicí logiku jako fyzické zařízení. Pro Si4703 a ADKeyboard v3 byly vytvořeny vlastní modely pomocí Custom Chips API.

Simulace umožňuje ověřit ovládání rádia, vyhledávání stanic, regulaci hlasitosti, RDS, práci s předvolbami a aktualizaci displeje. Skutečný příjem FM signálu ani reprodukce zvuku nejsou simulovány.

**Odkaz na simulaci naleznete [zde](https://wokwi.com/projects/480485965769085953).**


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
- **ADKeyboard v3 a pět samostatných tlačítek (10 tlačítek celkem):** Slouží k ovládání hlasitosti, vyhledávání stanic, funkci MUTE a správě uložených předvoleb.
- **Raspberry Pi Pico W:** Řídicí mikrokontrolér obstarávající logiku, komunikaci s tunerem, obsluhu periferií a časování.
- **3,5mm jack se sluchátky:** Slouží jako audio výstup a současně jako vestavěná anténa pro příjem FM signálu.

### Popis ovládacích prvků

Po spuštění zařízení se inicializuje FM tuner a na displeji se zobrazí aktuálně naladěná frekvence a hlasitost. Ovládání zajišťuje jedna odporová klávesnice ADKeyboard v3 připojená na analogový vstup `ADC0` (GP26) a pět samostatných tlačítek připojených na digitální vstupy GPIO. První skupina ovládá běžný poslech a ladění, druhá slouží ke správě uložených předvoleb.

![](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/images/Popis_desky.png)

## Ovládání a funkce tlačítek

Ovládání digitálního FM přijímače zajišťuje jedna odporová klávesnice ADKeyboard v3 a pět samostatných tlačítek na nepájivém poli. Klávesnice ADKeyboard v3 je připojena k analogovému vstupu `ADC0` (GP26) a slouží k regulaci hlasitosti, vyhledávání stanic a funkci MUTE. Samostatná tlačítka jsou připojena k digitálním vstupům GPIO a slouží k navigaci v seznamu předvoleb, ukládání stanic a potvrzení nebo opuštění výběru.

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
- ***SAVE*** (`modré tlačítko`): Uloží stanici a frekvenci aktuálně uloženou v proměnných programu do seznamu předvoleb v operační paměti RAM. Položky jsou řazeny vzestupně podle frekvence; po restartu programu se nově uložené položky ztratí.
- ***CHOOSE*** (`bílé tlačítko`): Potvrdí a provede okamžité přeladění rádia na vybranou stanici ze seznamu předvoleb.
- ***BACK*** (`zelené tlačítko`): Slouží k opuštění režimu procházení seznamu stanic a návratu do výchozího zobrazení.

### Podrobnější popis

#### *Procházení seznamu předvoleb*

K procházení uložených rozhlasových stanic slouží tlačítka ***List UP*** (`červené tlačítko`) a ***List DOWN*** (`žluté tlačítko`) na nepájivém poli. Pomocí těchto tlačítek se uživatel pohybuje mezi jednotlivými položkami seznamu uložených stanic. Během procházení nedochází k okamžitému přeladění přijímače, takže právě přehrávaná stanice zůstává beze změny.


#### *Ukládání rozhlasových stanic*

Pokud uživatel naladí stanici, kterou chce mít dostupnou v seznamu předvoleb, může ji přidat tlačítkem ***SAVE*** (`modré tlačítko`). Program uloží frekvenci a dostupný název stanice do seznamu `stations` v operační paměti RAM. Pokud není dostupný název z RDS nebo má stanice označení `MANUAL`, použije se jako název text s frekvencí (například `98.7 MHz`). Stanice jsou automaticky řazeny vzestupně podle frekvence. Pokud již seznam obsahuje stejnou frekvenci, aktualizuje se její název. Při stisknutí SAVE během procházení předvoleb se ukládají hodnoty právě uložené v proměnných `station` a `frequency`, které v tomto režimu představují vybranou položku. Uložené změny nejsou zapisovány do trvalé paměti, a po restartu programu se proto ztratí.


#### *Výběr stanice a návrat do hlavního zobrazení*

Po nalezení požadované stanice lze výběr potvrdit tlačítkem ***CHOOSE*** (`bílé tlačítko`). Tím dojde k přeladění přijímače na frekvenci vybrané stanice. Pokud uživatel nechce pokračovat v procházení seznamu předvoleb, může stisknout tlačítko ***BACK*** (`zelené tlačítko`), které ukončí režim procházení a vrátí zařízení do výchozího zobrazení rádia.

Rozdělení ovládání mezi odporovou klávesnici a pět samostatných tlačítek odděluje funkce potřebné pro běžný poslech od správy uložených rozhlasových stanic. Ovládání tak umožňuje regulaci hlasitosti, vyhledávání stanic i práci s předvolbami. Při procházení seznamu se výběr mění bez okamžitého přeladění; skutečné přeladění provede až tlačítko `CHOOSE`. Funkce `BACK` vrátí zobrazení k aktuálně naladěné stanici.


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


# Poster

![](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/blob/main/images/FM_Radio_Poster_A2-1.jpg)

## Návrh 3D modelu

Koncepční návrh pouzdra přenosného FM přijímače byl vytvořený v programu Blender na jehož model se můžete podívat [zde](https://github.com/sirotka/FM-Radio-Receiver-With-Digital-Tuning/tree/main/3D_model).


## Odkaz na dokumentaci

[![Sphinx Documentation](https://img.shields.io/badge/Documentation-Sphinx-blue?logo=sphinx&logoColor=white)](https://sirotka.github.io/FM-Radio-Receiver-With-Digital-Tuning/)

# Požadavky

- [x] Návrh blokového schématu a případné jeho přepracování do finální verze
- [x] Otestování samostatných bloků projektu (FM přijímač, LCD displej, enkodér a tlačítka)
- [x] Sestavení na desku se všemi částmi a její finální otestování
- [x] Finální zpracování Githubu + README
- [x] Plakát
- [x] Demonstrační video


# Plán práce

### 1. Týden
- [x] Zjištění problematiky projektu a domluva na funkcích
- [x] Založení Github repozitáře
- [x] Vytvoření seznamu komponent + přiložit odkazy
- [x] Návrh blokového schématu zapojení (případně jej pak upravit)
- [x] Plán časování

### 2. Týden 
- [x] Udělat úpravy podle připomínek z excel tabulky
- [x] Vytvoření a otestování kódu pro displej (pro zobrazení přijímaného signálu -> zobrazení čísel (frekvence a hlasitost))
- [x] Vytvoření a otestování kódu pro tlačítka (zjistit, jak fungují + datasheet)
- [x] Vytvoření a otestování kódu pro FM přijímač (rozchodit knihovnu a otestovat v laboratoři)
- [x] Uložení funkčních komponentů na Github
- [x] Aktualizování schématu zapojení (blokové i ve Wokwi)
- [x] Nahrát knihovnu pro FM příjem
- [x] Nahrát kód pro tlačítka a enkodér
- [x] Nahrát kód pro displej

###  3. Týden
- [x] Vytvoření záznamu testovaných částí (foto či video) -> za minulý týden
- [x] Sestavení prototypu s klíčovými funkcemi
- [x] Záznamy a řešené problémy integrace
- [x] Doplnění ovládání RDS do knihovny FM přijímače a jeho otestování

### 4. Týden
- [x] Výsledky testů
- [x] Ověření stability prototypu
- [x] Návrh plakátu a osnova ukázky

### 5. Týden
- [x] Kompletní finalizace projektu
- [x] Dokončení plakátu
- [x] Dokončení GitHubu
- [x] Natočení demonstračního videa a vložení na Github

## Reference
1. [MicroPython course labs DE2](https://gitlab.fekt.vut.cz/fryza/micropython-course-labs)
2. [Raspberry Pi Pico Pinout](https://pico.pinout.xyz/)
3. [Arduino rotary encoder user manual](https://cdn.shopify.com/s/files/1/0672/9409/files/ky-040-rotary-encoder-datasheet-and-tutorial.pdf)
4. [si4703 Raspberry Pi GPIO Python Library](https://github.com/ryedwards/si4703RaspberryPi)
5. [Wokwi – online simulátor elektronických obvodů a mikrokontrolérů](https://wokwi.com/)


### Jiné zdroje k projektu
1. [Gravity: Expansion Board for Raspberry Pi Pico / Pico 2](https://www.dfrobot.com/product-2393.html)
2. [Si4703 FM Radio Receiver](https://pmdway.com/products/si4703-rds-fm-radio-tuner-evaluation-breakout-board?srsltid=AYCX9vKLGemZAaw2HZfW6TDdMDwJ-ylaad4x8F2DHs_wG2OiNv1dP0B4)
3. [Graphic LCD 84x48 - Nokia 5110](https://naylampmechatronics.com/lcd-alfanumerico/989-display-lcd-nokia-5110.html)
4. [ADKeyboard v3](https://botland.store/keyboards/3560-adkeyboard-v3-keyboard-module-with-colorful-buttons-6959420901197.html)
5. [Rotační enkodér KY-040](https://botland.store/encoders/16558-rotation-sensor-encoder-20-pulses-okystar-ky-040-5904422366278.html#product_tab_description)
