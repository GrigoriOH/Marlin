# Tronxy X5SA – Marlin 2.1.3
## Technische Projektdokumentation und Übergabe an einen Console-Agenten

**Projektziel:** Sichere Umstellung eines funktionierenden Tronxy X5SA (Standardmodell) mit Chitu-V6-Mainboard auf Marlin 2.1.3.

**Dokumenttyp:** Technische Bestandsaufnahme, Projektplanung, Arbeitsanweisungen und Sicherheitsvorgaben.

**Repository:** Eigener Fork `https://github.com/GrigoriOH/Marlin.git` (`origin`), projektbezogener Branch `tronxy-x5sa-v6` auf Basis `release-2.1.3` (Tag `2.1.3`).

**Wichtiger Hinweis (Stand 01.01.2027):** Marlin 2.1.3 wurde am 31.12.2026 über die SD-Karte (`update.cbd`, originaler Chitu-Bootloader bleibt erhalten) erfolgreich geflasht. Der Drucker startet mit Marlin 2.1.3, Display/Touch/Menüs/Kalibrierung funktionieren. Mehrere relevante Marlin-2.1.3-Bugs wurden per Cherry-Pick lokal behoben und gebaut: TFT-Keypad-Artefakt (`bc77fba7f9`), SDIO-Init auf STM32F1 (`4a20d485f0`), SDIO-Blocktransfers mit unausgerichtetem Puffer (`d8318a5c65`) und STM32-Stepper-Timerperioden (`e09a35de9c`). Dieser Fix-Stand ist inklusive der neuen PID-Defaults (`17.01/1.06/68.38`) am 01.01.2027 per SD-Karte geflasht worden (Build `Jan 1 2027 08:53:55`, `.pio/build/chitu_f103/update.cbd` 268.300 Bytes, SHA256 `2290dc79f42b88009048653148fe7564b167a0f77bb262a824c68aec4c141102`; der Hash weicht vom früheren Build ab, Speicherwerte und Quellstand sind identisch). Das EEPROM enthielt noch die alten gespeicherten PID-Werte (`17.48/1.07/71.14`) und überschrieb damit die neuen Defaults; per `M301` wurden die neuen Werte im RAM gesetzt und durch `G29` zusammen mit dem Bett-Mesh dauerhaft im EEPROM gespeichert (`Settings Stored (659 bytes; crc 59456)`, Abschnitt 18.13). Danach wurde am 01.01.2027 zusätzlich der 5×5-Mesh-Build mit `PROBING_MARGIN 35` geflasht (Build `Jan 1 2027 09:37:01`, `update.cbd` 266.252 Bytes, SHA256 `1f47edc4ecf4c042eca03f9f895bd67141d532c41fa4825fa2d8b9bd76bb3e0c`) und bei 80 °C ein 5×5-Mesh gespeichert (Abschnitt 18.15). Der Stand ist noch **nicht** auf `origin` gepusht.

Inbetriebnahme (Abschnitte 17 und 18): X-Min, Y-Min, Z-Probe (PG9) und Runout-Sensor im Stillstand verifiziert; SD-Karte gemountet/Dateiliste gelesen; langsame Bewegungen und alle Achsrichtungen (+/-X, +/-Y, +/-Z) bestätigt; X/Y-Homing, Probe am Bett und Z-Homing (`G28 Z`) erfolgreich; Hotend-Heiztest bis 60 °C mit funktionierendem Auto-Lüfter (an/aus bei ca. 50 °C) durchgeführt. Der 60-°C-Test zeigte starkes Überschwingen (ca. 71,8 °C bei Ziel 60 °C). **Hotend-PID-Autotune bei 230 °C (PET-G-Arbeitspunkt)** mit 5 Zyklen erfolgreich: `Kp 17.01 / Ki 1.06 / Kd 68.38`, Test-Aufheizfahrt auf 230 °C mit neuem PID nur bis 230,56 °C überschwungen und 20 s stabil innerhalb ±1 °C (Abschnitt 18.10). Werte wurden in `Configuration.h` übernommen und neu gebaut, aber noch **nicht geflasht** (im RAM waren sie per `M303 U1` nur temporär aktiv). Bauteillüfter-Test (`M106 S255`/`M107`) vom Nutzer bestätigt (an/aus); Bett-Heiztest bis 40 °C ohne Fehler und mit geringem Überschwingen (ca. 40,9 °C Maximum) erfolgreich (Abschnitt 18.9). Vorabtests ohne EEPROM-Schreiben: `M48` (10 Messungen) ergab eine Standardabweichung von 0,00185 mm (Spannweite 0,005 mm); `G30 X165 Y165` ergab `Z:-0.006` (Abschnitt 18.12). Am 01.01.2027 wurde der Fix-/PID-Build per SD geflasht, das Bett auf 80 °C geheizt und ein 4×4-Bilinear-Mesh per `G29` bei 80 °C erstellt (Spanne ca. 0,51 mm, überwiegend hinten tiefer), wobei `G29` das Mesh und die neuen PID-Werte (`17.01/1.06/68.38`) automatisch im EEPROM gespeichert hat (Abschnitt 18.13). Am 01.01.2027 wurde zudem ein 5×5-Mesh mit `PROBING_MARGIN 35` gebaut und geflasht; bei 80 °C ergab `G29` eine Spanne von ca. 0,70 mm (hinten links am tiefsten, −0,467 mm) und speicherte das Mesh (Abschnitt 18.15). Extruder-Steps per Kalt-Extrusion kalibriert: 5 × 100 mm ergaben im Mittel 98,718 mm → `188.42` Steps/mm, Kontrollfahrt 99,63 mm; per `M500` gespeichert und als `DEFAULT_AXIS_STEPS_PER_UNIT` in die Firmware übernommen (Neubau, Abschnitt 18.16). Noch offen: TFT-/SDIO-Fixes am Gerät verifizieren, erster Probedruck, Firmware mit E-Step-Default flashen. Kein `M502`/Upload.

---

# 1. Arbeitsauftrag und wichtigste Sicherheitsregeln

Der Console-Agent soll dieses Dokument vollständig lesen und als Projektkontext verwenden.

Die Aufgabe ist nicht, möglichst schnell eine Firmware zu erzeugen, sondern eine **nachweislich passende, sichere und wiederherstellbare Marlin-Konfiguration** für die tatsächlich vorhandene Hardware zu erstellen.

## Verbindliche Regeln

1. **Niemals flashen**, bevor die Konfiguration, der Build, das Update-Verfahren und der Recovery-Pfad ausreichend geprüft wurden.
2. Keinen Bootloader ersetzen oder verändern, sofern dies nicht nachweislich unvermeidbar und ausdrücklich genehmigt wurde.
3. Das Update-Verfahren ist die SD-Karte mit `update.cbd` im Wurzelverzeichnis unter dem originalen Chitu-Bootloader. Dieses Verfahren hat am 31.12.2026 auf genau diesem Gerät erfolgreich funktioniert.
4. Keine Firmware-Upload-Targets ausführen, insbesondere kein `pio run -t upload`.
5. Keine unbekannten Hersteller-G-Code-Befehle ausführen.
6. Keine EEPROM-Reset- oder Schreibbefehle wie `M502` oder `M500` ausführen.
7. Keine Update-Befehle wie `M997` oder `M997.1` ausführen.
8. Keine destruktiven Git-Befehle verwenden:
   - kein `git clean`,
   - kein `git reset --hard`,
   - kein `git checkout --`,
   - keine ungefragten Löschoperationen.
9. Alle bestehenden Nutzerdateien, Backups und untracked Konfigurationsverzeichnisse erhalten.
10. Vor jeder Änderung den aktuellen Git-Status und den betroffenen Dateistand prüfen.
11. Vor jeder Änderung an wichtigen Dateien ein Backup anlegen oder sicherstellen, dass ein aktuelles Backup vorhanden ist.
12. Änderungen in kleinen, nachvollziehbaren Schritten durchführen und jeweils mit `git diff` prüfen.
13. Bei widersprüchlichen Informationen nicht raten, sondern die Abweichung dokumentieren und gezielt untersuchen.
14. Nicht davon ausgehen, dass der Drucker ein X5SA Pro ist. Es handelt sich mechanisch um einen **Standard-X5SA**.
15. Die Pro-Konfiguration darf als technische Referenz für die V6-Elektronik dienen, aber nicht ungeprüft vollständig übernommen werden.
16. Der Nutzer möchte keine Fotos im Chat senden. Diagnose daher über Terminalausgaben, Dokumentation und gezielte textbasierte Fragen.
17. Der Nutzer arbeitet mit **Fish Shell**. Befehle müssen Fish-kompatibel sein.
18. Kommunikation mit dem Nutzer auf Deutsch.

**Wichtigster Grundsatz:** Ein erfolgreicher Firmware-Build ist keine Freigabe zum Flashen. Jeder neue Flash (z. B. der TFT-Fix) erfolgt nur nach ausdrücklicher Freigabe durch den Nutzer. Der bereits durchgeführte SD-Flash am 31.12.2026 erfolgte auf ausdrückliche Veranlassung des Nutzers (Einschalten mit vorbereiteter SD-Karte); es wurde kein `pio upload` oder Bootloader-Eingriff durchgeführt.

---

# 2. Hardware und Drucker

## Drucker

- Hersteller: Tronxy
- Modell: Tronxy X5SA
- Ausführung: Standard-X5SA, kein X5SA Pro
- Druckbett: 330 × 330 mm
- Versorgungsspannung: 24 V
- Kinematik: CoreXY (zu verifizieren anhand der Konfiguration)
- Extruder: ein Extruder
- SD-Kartensteckplatz vorhanden
- USB-Verbindung über CH340-USB-Seriell-Wandler
- Original-Tronxy-Touchscreen
- Original-induktiver Z-Probe-Sensor

## Mainboard

- Aufdruck/Identifikation: `CXY-V6-191017`
- Board-Familie: Chitu3D V6
- MCU: `STM32F103ZET6`
- Architektur: ARM Cortex-M3
- Flash: 512 KB
- Marlin-Boarddefinition: `BOARD_CHITU3D_V6`
- Board-ID in Marlin: 5036

## Z-Probe

Der Nutzer hat ausdrücklich bestätigt:

> Das Kabel des induktiven Sensors steckt am Mainboard-Anschluss, der mit `LEVEL` beschriftet ist.

Es handelt sich also nicht um eine bloße Vermutung über den Anschlussnamen.

Das ist ein wichtiger Hinweis für die Pin-Konfiguration. Die genaue elektrische Signalzuordnung muss trotzdem anhand der Boarddefinition und der Pinheader geprüft werden.

Der Nutzer möchte keine Fotos des Boards oder der Verkabelung im Chat senden. Keine weiteren Fotoanfragen stellen.

## Display

- Original-Tronxy-Touchscreen
- Soll möglichst weiterverwendet werden.
- Unterstützung durch Marlin 2.1.3 auf dem Chitu-V6-Board ist noch nicht nachgewiesen.
- Nicht einfach eine TFT-Definition aus einer anderen Tronxy-Platine übernehmen.

---

# 3. Repository und Entwicklungsumgebung

Alle Dateipfade in dieser Dokumentation sind relativ zum Repository-Hauptverzeichnis.

## Repository

Offizielles Repository:

`https://github.com/MarlinFirmware/Marlin.git`

Branch:

`release-2.1.3`

Bisherige Ausgabe von:

```fish
git describe --tags --always --dirty
```

war:

```text
2.1.3
```

## Lokale Umgebung

Bekannte Angaben aus der bisherigen Arbeit:

| Komponente | Stand |
|---|---|
| Betriebssystem | CachyOS (Arch-basiert) |
| Shell | Fish (`/bin/fish`) |
| Git | 2.98.0 |
| Python | 3.14.10 |
| PlatformIO Core | 6.2.0 |
| PlatformIO-Befehl | `pio` |
| Alternativer PlatformIO-Pfad | `~/.platformio/penv/bin/pio` |
| USB-Port | `/dev/ttyUSB0` |
| USB-Gerät | CH340 |
| USB VID:PID | `1a86:7523` |
| Serielle Baudrate | 115200 |

Python nicht vorsorglich downgraden. Erst reagieren, wenn ein konkreter Build- oder Dependency-Fehler dies notwendig macht.

## Relevante Verzeichnisse und Dateien

| Pfad | Bedeutung |
|---|---|
| `platformio.ini` | PlatformIO-Projektkonfiguration |
| `ini/stm32f1.ini` | STM32F1-Umgebungen, darunter `chitu_f103` |
| `ini/stm32f1-maple.ini` | alternative Maple-Umgebung |
| `ini/stm32-common.ini` | gemeinsame STM32-Konfiguration |
| `Marlin/Configuration.h` | aktive Marlin-Konfiguration |
| `Marlin/Configuration_adv.h` | aktive erweiterte Konfiguration |
| `config/X5SA/` | Standard-X5SA-Konfigurationsvorlage |
| `config/X5SA Pro/` | X5SA-Pro-Konfigurationsvorlage |
| `Marlin/src/core/boards.h` | Board-IDs |
| `Marlin/src/pins/pins.h` | Auswahl der Board-Pinheader |
| `Marlin/src/pins/stm32f1/pins_CHITU3D_V6.h` | Chitu-V6-Pinheader |
| `Marlin/src/pins/stm32f1/pins_CHITU3D_common.h` | gemeinsame Chitu-Pins |

---

# 4. Git-Zustand und vorhandene Backups

Vor den letzten Änderungen wurde folgender Git-Status gemeldet:

```text
## release-2.1.3...origin/release-2.1.3
?? "config/X5SA Pro/"
?? config/X5SA/
```

Die beiden Konfigurationsverzeichnisse sind untracked und müssen erhalten bleiben.

## Angelegte Backups

Der Nutzer hat erfolgreich folgende Befehle ausgeführt:

```fish
cp -a Marlin/Configuration.h Marlin/Configuration.h.backup-before-x5sa
cp -a Marlin/Configuration_adv.h Marlin/Configuration_adv.h.backup-before-x5sa
```

Die Existenz wurde anschließend mit `ls -l` bestätigt.

Backups:

- `Marlin/Configuration.h.backup-before-x5sa`
- `Marlin/Configuration_adv.h.backup-before-x5sa`

Die ursprünglichen Dateien waren zu diesem Zeitpunkt ungefähr 153 KB und 218 KB groß.

Zusätzlich wurde eine Sicherung der ursprünglichen PlatformIO-Datei erstellt:

- `platformio.ini.before-tronxy-config`

Diese Dateien nicht überschreiben oder löschen.

Weitere lokale Backups (nicht im Git, über `.git/info/exclude` ausgeblendet):

- `backups/TRONXY_X5SA_ORIGINAL_FIRMWARE_512K_2026-12-31.bin` (524.288 Bytes, SHA256 `892cf32535437df4256e5422f1308bbc395366685ab6ad9786aedc4a3c2a6106`) plus `.sha256`.
- `backups/sd_card_2026-12-31/` – vollständige Sicherung der alten SD-Karte (`/dev/sde1`, 7,4 GB) vor der Formatierung (ca. 140 MB, 15 Dateien, inklusive alter `update.cbd` mit 274.444 Bytes, SHA256 `c799f5b79ef5c2358b1d9ec58f4f7ee30ad9ee4535db266886899c59fa5d5143`). Dazu `backups/sd_card_2026-12-31.sha256` (alle Prüfsummen OK) und `backups/sd_card_2026-12-31.info.txt`.

## Stand der aktiven Konfiguration (31.12.2026)

Die Standard-X5SA-Vorlage wurde kontrolliert in die aktiven Dateien übernommen:

- `Marlin/Configuration.h` und `Marlin/Configuration_adv.h` basieren auf `config/X5SA/`.
- Die Backups `Marlin/Configuration.h.backup-before-x5sa`, `Marlin/Configuration_adv.h.backup-before-x5sa` und `platformio.ini.before-tronxy-config` sind unverändert erhalten.
- Zusätzlich wurden die in Abschnitt 16 dokumentierten Hardwareanpassungen vorgenommen (Chitu V6, `TMC2209_STANDALONE` für TMC2226-SA, Steps, Probe-Offset/Pins, PID, `Z_MAX_POS 380`).
- `platformio.ini`: `default_envs = chitu_f103`, `monitor_speed = 115200`.
- Git-Status (Stand abends 31.12.2026): Arbeitsbaum sauber auf Branch `tronxy-x5sa-v6`.
  - Commit `5791b6d13f` – `🔧 Add Tronxy X5SA V6 configuration and notes` (Basis-Konfiguration, 14 Dateien), auf `origin/tronxy-x5sa-v6` gepusht.
  - Commit `bc77fba7f9` – `🐛 Clear stale TFT controls when switching keypad and slider modes (#29138)` (Cherry-Pick von Upstream `06661a2389`).
  - Commit `4a20d485f0` – `🐛 Fix STM32F1 SDIO init at 36MHz (hsd.Init unset) (#29140)` (Cherry-Pick von `dcf9974a7b`).
  - Commit `d8318a5c65` – `🐛 Fix SDIO block transfers with a misaligned buffer (#29003)` (Cherry-Pick von `b4fdd5f76e`).
  - Commit `e09a35de9c` – `🐛 Correct STM32 stepper timer periods (#29178)` (Cherry-Pick von `57e0a809e8`).
  - Alle vier Commits sind lokal vorhanden, **noch nicht gepusht** (`origin/tronxy-x5sa-v6` liegt 4 Commits zurück).
  - Zwei weitere UI-Fixes (`55198348cf` Menü-Rundung negativer Werte, `bc3f41e746` Menü-Redraw nach Klick) wurden geprüft, aber wegen Konflikten mit dem 2.1.3-Stand nicht übernommen.
  - `config/X5SA/` und `config/X5SA Pro/` bleiben als untracked Referenzvorlagen erhalten. Backups (`backups/`, `*.backup-*`, `platformio.ini.before-tronxy-config`) bleiben lokal; `backups/` ist über `.git/info/exclude` ausgeschlossen und nicht im öffentlichen Repo.
- Build `pio run -e chitu_f103` erfolgreich (siehe Abschnitt 8 und 16). Kein Upload-Target, kein Bootloader-Eingriff.
- SD-Flash am 31.12.2026 auf ausdrückliche Veranlassung des Nutzers erfolgreich durchgeführt (siehe Abschnitt 16.3/16.4). Aktuell läuft die Firmware mit SHA256 `9223319e...474e83`; der neue Fix-Build `5061a459...d042223` ist noch nicht geflasht.

Die aktiven Dateien nicht blind erneut aus der Vorlage kopieren, da sonst die dokumentierten Hardwareanpassungen verloren gehen.

## Erste Bestandsaufnahme

Der Agent soll zunächst nur lesend arbeiten:

```fish
pwd
git status --short --branch
git describe --tags --always --dirty
git diff -- platformio.ini Marlin/Configuration.h Marlin/Configuration_adv.h
```

Zusätzlich:

```fish
ls -l Marlin/Configuration.h Marlin/Configuration_adv.h
ls -l Marlin/Configuration.h.backup-before-x5sa
ls -l Marlin/Configuration_adv.h.backup-before-x5sa
ls -l platformio.ini.before-tronxy-config
```

---

# 5. Original-Firmware

Der Drucker wurde über USB seriell angesprochen.

Die Kommunikation funktionierte zuverlässig mit 115200 Baud.

## USB-Gerät

`lsusb` zeigte:

```text
1a86:7523 QinHeng Electronics CH340 serial converter
```

Serieller Port:

```text
/dev/ttyUSB0
```

By-ID-Symlink:

```text
/dev/serial/by-id/usb-1a86_USB2.0-Serial-if00-port0
```

Der CH340 identifiziert allein nicht den Drucker, sondern nur den USB-Seriell-Wandler.

`picocom` wurde installiert. PlatformIO-Monitor ist ebenfalls vorhanden.

## Original-Firmware: M115

Die Original-Firmware meldete:

```text
FIRMWARE_NAME:Marlin bugfix-2.0.x (Feb 10 2021 18:22:13)
SOURCE_CODE_URL:https://github.com/MarlinFirmware/Marlin
PROTOCOL_VERSION:1.0
MACHINE_TYPE:Tronxy X5SA V6 330 TMC
EXTRUDER_COUNT:1
UUID:cede2a2f-41a2-4748-9b12-c55c62f367ff
```

Wichtige Fähigkeiten:

```text
Cap:EEPROM:1
Cap:SDCARD:1
Cap:Z_PROBE:1
Cap:AUTOLEVEL:1
Cap:LEVELING_DATA:1
Cap:THERMAL_PROTECTION:1
Cap:BINARY_FILE_TRANSFER:0
Cap:RUNOUT:1
```

Das ist ein wichtiger Nachweis dafür, dass die Original-Firmware SD-Karte, Z-Probe, Auto-Leveling, Leveling-Daten, Thermal Protection und Runout-Funktion meldet.

Die Firmware identifiziert das Gerät als `Tronxy X5SA V6 330 TMC`.

Das ist ein Hinweis auf die Elektronik-/Firmwarevariante, bedeutet aber nicht, dass die Maschine mechanisch ein X5SA Pro ist.

## Original-Firmware: M503

Die folgende Ausgabe wurde vom Nutzer vollständig übermittelt:

```gcode
G21 ; Units in mm
M149 C ; Units in Celsius
M200 S0 D1.75
M92 X160.00 Y160.00 Z800.00 E186.00
M203 X300.00 Y300.00 Z5.00 E25.00
M201 X1500.00 Y1500.00 Z100.00 E5000.00
M204 P1500.00 R1500.00 T1500.00
M205 B20000.00 S0.00 T0.00 J0.01
M206 X0.00 Y0.00 Z0.00
M420 S0 Z10.00
G29 W I0 J0 Z0.11500
G29 W I1 J0 Z0.18875
G29 W I2 J0 Z0.10375
G29 W I3 J0 Z-0.02500
G29 W I0 J1 Z0.11125
G29 W I1 J1 Z-0.02500
G29 W I2 J1 Z-0.04250
G29 W I3 J1 Z0.01000
G29 W I0 J2 Z0.04625
G29 W I1 J2 Z0.02750
G29 W I2 J2 Z0.00000
G29 W I3 J2 Z0.02000
G29 W I0 J3 Z-0.25000
G29 W I1 J3 Z-0.13000
G29 W I2 J3 Z-0.14875
G29 W I3 J3 Z-0.21375
M145 S0 H180 B50 F0
M145 S1 H240 B90 F0
M301 P17.48 I1.07 D71.14
M851 X-35.00 Y0.00 Z-0.90
M603 L0.00 U100.00
M412 S1
```

## Interpretation und wichtige Referenzwerte

| Parameter | Originalwert |
|---|---:|
| X Steps/mm | 160 |
| Y Steps/mm | 160 |
| Z Steps/mm | 800 |
| E Steps/mm | 186 |
| X Max Feedrate | 300 mm/s |
| Y Max Feedrate | 300 mm/s |
| Z Max Feedrate | 5 mm/s |
| E Max Feedrate | 25 mm/s |
| X Acceleration | 1500 mm/s² |
| Y Acceleration | 1500 mm/s² |
| Z Acceleration | 100 mm/s² |
| E Acceleration | 5000 mm/s² |
| Printing Acceleration | 1500 mm/s² |
| Retract Acceleration | 1500 mm/s² |
| Travel Acceleration | 1500 mm/s² |
| Probe X Offset | -35 mm |
| Probe Y Offset | 0 mm |
| Probe Z Offset | -0.90 mm |
| Hotend PID P | 17.48 |
| Hotend PID I | 1.07 |
| Hotend PID D | 71.14 |
| Filamentdurchmesser | 1.75 mm |
| Filament Runout | aktiviert |
| Leveling Fade Height | 10 mm |
| Mesh-Größe | 4 × 4 |

Weitere Hinweise:

- `M420 S0 Z10.00`: Bed Leveling war beim Auslesen deaktiviert; Fade-Höhe 10 mm.
- Die `G29 W`-Einträge zeigen gespeicherte 4×4-Mesh-Daten.
- `M145` enthält zwei Temperatur-Presets:
  - S0: Hotend 180 °C, Bett 50 °C
  - S1: Hotend 240 °C, Bett 90 °C
- `M412 S1`: Filament-Runout aktiviert.
- `M603 L0.00 U100.00`: Filamentwechsel-Längenwerte.
- `M200 S0 D1.75`: volumetrische Extrusion deaktiviert, Filamentdurchmesser 1,75 mm.
- `M205` enthält weitere Bewegungsparameter; deren Bedeutung und Marlin-2.1.3-Semantik vor Übernahme prüfen.

Diese Werte sind Referenzwerte aus dem funktionierenden Originalsystem. Sie sind nicht automatisch alle unverändert in Marlin 2.1.3 zu übernehmen.

Insbesondere Bewegungsgrenzen, Beschleunigung, Extruder-Kalibrierung und PID-Werte müssen mit der aktiven Konfiguration abgeglichen werden.

Die alten EEPROM-Daten nicht ungeprüft als kompatibel betrachten.

---

# 6. Konfigurationsvorlagen

Es existieren zwei untracked Vorlagenverzeichnisse:

```text
config/X5SA/
config/X5SA Pro/
```

Wichtige Dateien:

```text
config/X5SA/Configuration.h
config/X5SA/Configuration_adv.h
config/X5SA/README.md
config/X5SA/chitu-board.jpg

config/X5SA Pro/Configuration.h
config/X5SA Pro/Configuration_adv.h
config/X5SA Pro/README.md
```

## Unterschiede der beiden Vorlagen

| Einstellung | Standard-X5SA | X5SA Pro |
|---|---|---|
| MOTHERBOARD | `BOARD_CHITU3D_V5` | `BOARD_CHITU3D_V6` |
| SERIAL_PORT | 1 | 1 |
| BAUDRATE | 250000 | 115200 |
| SERIAL_PORT_2 | 3 | 3 |
| Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN | aktiviert | aktiviert |
| USE_PROBE_FOR_Z_HOMING | auskommentiert | aktiviert |
| Z_MIN_PROBE_PIN | nicht explizit gesetzt | PG9 |
| Z_STOP_PIN | nicht explizit gesetzt | PG9 |
| FIX_MOUNTED_PROBE | aktiviert | aktiviert |

## Festgelegte Strategie

Die richtige Ausgangsbasis ist:

- Mechanik: Standard-X5SA-Konfiguration.
- Elektronik: Chitu-V6-Mainboard.
- Pro-Konfiguration: nur als Referenz für V6-Elektronik und Board-Pins.

Nicht die gesamte Pro-Konfiguration verwenden.

Die Standard-X5SA-Konfiguration soll mit `BOARD_CHITU3D_V6` kombiniert werden. Alle mechanischen Parameter müssen trotzdem anhand der tatsächlichen Maschine und der Original-Firmware überprüft werden.

Die offiziellen Konfigurationsbeispiele und die Tronxy-Dokumentation müssen kritisch verglichen werden. Frühere Recherchen ergaben, dass offizielle Marlin-Beispiele historisch den Standard-X5SA mit V5 und das Pro-Modell mit V6 verknüpfen, während Tronxy-Unterlagen CXY-V6-191017 auch für X5SA-Varianten nennen sollen.

Daraus darf nicht abgeleitet werden, dass alle Pro-Einstellungen auf den Standard-X5SA passen.

---

# 7. Mainboard und Pin-Definitionen

## Board-ID

In:

`Marlin/src/core/boards.h`

steht:

```cpp
#define BOARD_CHITU3D_V6 5036 // Chitu3D TronXY X5SA V6 Board (STM32F103ZE)
```

In:

`Marlin/src/pins/pins.h`

wird für `MB(CHITU3D_V6)` eingebunden:

```cpp
#include "stm32f1/pins_CHITU3D_V6.h"
```

Die zugehörige PlatformIO-Umgebung ist `chitu_f103`.

## V6-Pinheader

Datei:

`Marlin/src/pins/stm32f1/pins_CHITU3D_V6.h`

Bereits untersuchte Auszüge:

```cpp
#define BOARD_INFO_NAME "Chitu3D V6"

#define Z2_ENABLE_PIN PF3
#define Z2_STEP_PIN PF5
#define Z2_DIR_PIN PF1

// Some Chitu v6 boards use PA14 and some use PG9.
// The CXY-V6-191017 in early Tronxy X5SA Pro printers apparently use PG9.
#ifndef Z_STOP_PIN
  #define Z_STOP_PIN PA14
#endif

#ifndef FIL_RUNOUT2_PIN
  #define FIL_RUNOUT2_PIN PF13
#endif

#ifndef Z_MIN_PROBE_PIN
  #define Z_MIN_PROBE_PIN PG9
#endif

#include "pins_CHITU3D_common.h"
```

Wichtiger Kommentar des Board-Headers:

- Manche Chitu-V6-Boards verwenden `PA14`, andere `PG9` für Z-Stop.
- Bei frühen Tronxy-X5SA-Pro-Geräten mit CXY-V6-191017 wurde offenbar `PG9` verwendet.
- Ein Signal am Ribbon-Pin 21 ist über Widerstände (10 kΩ Pull-up und 20 kΩ) mit `PG9` verbunden.
- Der Header enthält Hinweise auf `PG10` für X-Stop und `PA15` für Filament 1.

Diese Angaben sind Hinweise, keine abschließende elektrische Verifikation der konkreten Standard-X5SA-Verdrahtung.

## Gemeinsamer Pinheader

Datei:

`Marlin/src/pins/stm32f1/pins_CHITU3D_common.h`

Die Nutzerabfrage ergab:

```text
55:#ifndef Z_STOP_PIN
56:  #define Z_STOP_PIN                        PG9
```

**Wichtige technische Feinheit:**

Im V6-spezifischen Header steht bereits vor dem Include des gemeinsamen Headers eine bedingte Definition von `Z_STOP_PIN` auf `PA14`.

Wenn diese Definition aktiv wird, ist `Z_STOP_PIN` bereits definiert, bevor `pins_CHITU3D_common.h` eingebunden wird. Der gemeinsame Header kann sie dann wegen seines eigenen `#ifndef Z_STOP_PIN` nicht mehr auf `PG9` setzen.

Daher darf man aus der isolierten Zeile im gemeinsamen Header nicht schließen, dass die effektive Standarddefinition des V6-Boards automatisch PG9 ist.

Der Agent muss die vollständige Include-Reihenfolge und eventuelle Vorabdefinitionen untersuchen. Die tatsächliche Präprozessor-Definition ist entscheidend.

## Probe-Konfiguration

Standard-X5SA:

```cpp
#define Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN
//#define USE_PROBE_FOR_Z_HOMING
//#define Z_MIN_PROBE_PIN -1
#define FIX_MOUNTED_PROBE
```

X5SA Pro:

```cpp
#define Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN
#define USE_PROBE_FOR_Z_HOMING
#define Z_MIN_PROBE_PIN PG9
#define Z_STOP_PIN PG9
#define FIX_MOUNTED_PROBE
```

Der Nutzer hat bestätigt, dass der Sensor am `LEVEL`-Anschluss steckt.

### Noch nicht abschließend geklärt

- Ist der `LEVEL`-Signalpin in dieser konkreten Boardrevision tatsächlich `PG9`?
- Wie wird `Z_STOP_PIN` effektiv definiert?
- Muss die Probe den Z-Min-Endstop ersetzen oder wird ein separater Probe-Pin verwendet?
- Wie müssen `Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN`, `USE_PROBE_FOR_Z_HOMING`, `Z_MIN_PROBE_PIN` und `Z_STOP_PIN` in Marlin 2.1.3 kombiniert werden?
- Welche Polarität und welcher Pull-up sind erforderlich?

Der Agent soll die Marlin-2.1.3-Quellcode-Logik und die Board-Pinheader untersuchen, bevor er die Einstellungen festlegt.

**Vorläufige Hypothese:** PG9 ist ein plausibler Probe-Signalpin für den LEVEL-Anschluss. Das ist noch keine abschließende Freigabe.

Keine Homing- oder Probe-Bewegungstests ausführen, bevor die Pinzuordnung und das elektrische Verhalten ausreichend geprüft wurden.

---

# 8. PlatformIO-Konfiguration

## Aktive Build-Umgebung

Die passende Umgebung ist zunächst:

`chitu_f103`

Nicht ohne konkreten Grund auf `chitu_f103_maple` wechseln.

## Änderungen an platformio.ini

Ursprünglich stand dort:

```ini
default_envs = mega2560
```

Das wurde geändert zu:

```ini
default_envs = chitu_f103
```

Zusätzlich wurde die Monitor-Geschwindigkeit von 250000 auf 115200 geändert.

Eine Sicherung wurde angelegt:

`platformio.ini.before-tronxy-config`

Der aktuelle Stand muss geprüft werden.

## STM32F1-Umgebung

In `ini/stm32f1.ini` steht:

```ini
[env:chitu_f103]
extends              = stm32_variant
board                = genericSTM32F103ZE
board_build.crypt_chitu = update.cbd
board_build.variant  = MARLIN_F103Zx
board_build.offset   = 0x8800
board_build.offset_address = 0x08008800
build_flags          = ${stm32_variant.build_flags} -DSTM32F1xx -DSTM32_FLASH_SIZE=512
build_unflags        = ${stm32_variant.build_unflags}
extra_scripts        = ${stm32_variant.extra_scripts}
                       buildroot/share/PlatformIO/scripts/chitu_crypt.py
```

## Alternative Maple-Umgebung

In `ini/stm32f1-maple.ini` existiert ebenfalls eine Umgebung namens `chitu_f103_maple`.

Diese nutzt ein anderes Board-/HAL-Setup.

Nicht wechseln, solange kein konkreter technischer Grund vorliegt.

## Gemeinsame STM32-Definitionen

In `ini/stm32-common.ini`:

- `platform = ststm32@17.1.0`
- `framework-arduinoststm32@~4.20600.231001`
- `toolchain-gccarmnoneeabi@1.120301.0`
- STM32-spezifische Build-Flags
- Arduino STM32 Framework

## Bisherige PlatformIO-Aktionen

- `pio --version` zeigte PlatformIO Core 6.2.0.
- `pio init --ide vscode` wurde erfolgreich ausgeführt.
- Dabei wurde `ststm32@17.1.0` installiert.
- `pio device list` erkannte `/dev/ttyUSB0`.

Ein Aufruf:

```fish
pio run -t compiledb
```

brach mit folgender Meldung ab:

```text
Processing chitu_f103 (board: genericSTM32F103ZE; platform: ststm32@17.1.0; framework: arduino)
Error: Build environment 'chitu_f103' is incompatible with BOARD_RAMPS_14_EFB.
Set default_envs ... mega2560 or mega1280
```

Ursache war die aktive Konfiguration mit:

```cpp
#define MOTHERBOARD BOARD_RAMPS_14_EFB
```

Das war ein Konfigurationsfehler, kein Hinweis auf einen Hardwaredefekt oder einen kaputten STM32-Build.

Es wurde kein erfolgreicher Firmware-Build abgeschlossen.

Es wurde nichts hochgeladen.

## Erfolgreicher Build (31.12.2026)

Nach der Konfigurationsumstellung:

- `pio project config` lief erfolgreich durch.
- `pio run -e chitu_f103` (reiner Build, kein Upload) war erfolgreich.
- Erster Build: 17,31 s; RAM 52.916 / 65.536 Bytes (80,7 %); Flash 262.292 / 489.472 Bytes (53,6 %).
- Nach Änderung `Z_MAX_POS 400 -> 380`: Build erfolgreich in 16,02 s.
- Nach Übernahme des TMC-Timings (150 ns) und `JUNCTION_DEVIATION_MM 0.01`: letzter Build erfolgreich in 16,35 s; RAM 52.916 / 65.536 Bytes (80,7 %); Flash 262.332 / 489.472 Bytes (53,6 %); Block Count 131.
- Einzige auffällige Warnung: `REINIT_NOISY_LCD is probably not required with your LCD controller model.`
- ELF-Einstiegspunkt `0x08009a01`; `.isr_vector`/`.text` liegen ab `0x08008800` (Bootloader-Offset `0x8800`).
- `firmware.bin` wird von `chitu_crypt.py` nach dem Verschlüsseln gelöscht. Vorhanden sind:
  - `.pio/build/chitu_f103/firmware.elf`
  - `.pio/build/chitu_f103/update.cbd` (268.300 Bytes, SHA256 `9223319e2d846f91ad9eb5bbcb85de09e0a66157a002d3cfc0580a1727454e83`, Stand 31.12.2026 13:09) – **diese Firmware wurde per SD erfolgreich geflasht**.
- Nach Übernahme der Upstream-Fixes `06661a2389`, `dcf9974a7b`, `b4fdd5f76e` und `57e0a809e8` (Cherry-Picks `bc77fba7f9`, `4a20d485f0`, `d8318a5c65`, `e09a35de9c`) erneut gebaut:
  - `pio run -e chitu_f103` erfolgreich (31.12.2026 14:22), RAM 52.916 / 65.536 Bytes (80,7 %), Flash 262.380 / 489.472 Bytes (53,6 %).
  - Neues `.pio/build/chitu_f103/update.cbd` (268.300 Bytes, SHA256 `5061a459f529bc3cf1c1fd4bd90ff6c2daa8da2cad2cb5a27a8653ac8d042223`) – **noch nicht geflasht**.
- Es wurde **kein Upload-Target ausgeführt** (`pio run -t upload` o. ä.); der Flash erfolgte ausschließlich durch den Nutzer per SD-Karte mit dem Original-Bootloader.

## Build-Schritte

Nach Prüfung der aktiven Konfiguration:

```fish
pio project config
```

Danach:

```fish
pio run -e chitu_f103
```

Das ist ein Build ohne Upload.

Keine Upload-Targets ausführen.

Ein erfolgreicher Build bestätigt noch nicht, dass die erzeugte Firmware mit dem vorhandenen Bootloader oder der SD-Update-Routine kompatibel ist.

---

# 9. Serielle Verbindung

Der Originaldrucker wurde mit 115200 Baud erfolgreich angesprochen.

Port:

```text
/dev/ttyUSB0
```

By-ID:

```text
/dev/serial/by-id/usb-1a86_USB2.0-Serial-if00-port0
```

`picocom` ist installiert.

Der Nutzer ist nicht in der Gruppe `uucp`; bisher wurde der serielle Monitor mit `sudo` verwendet.

Beim Öffnen des seriellen Ports kann DTR einen Reset auslösen. Daher nur verbinden, wenn der Drucker im Leerlauf ist.

Bereits erfolgreich verwendete harmlose Leseabfragen:

- `M115`
- `M503`
- `M105`
- `M119`
- `M114`

Serieller Zugriff nach Neustart/Reconnect: Der Nutzer ist nicht in Gruppe `uucp`, daher jeweils `sudo chmod a+rw /dev/ttyUSB0` (oder Zugriff mit `sudo`). Beim Öffnen des Ports kann die erste Zeile verloren gehen bzw. `echo:Unknown command: ""` erscheinen; erneutes Senden z. B. von `M115` funktioniert zuverlässig.

### Prüfwerte nach dem Flash (Marlin 2.1.3, 31.12.2026, nur lesend)

- `M115`: `FIRMWARE_NAME:Marlin 2.1.3 (Dec 31 2026 13:09:35)`, `MACHINE_TYPE:Tronxy X5SA`, `KINEMATICS:COREXYCartesian`; Features u. a. `EEPROM`, `SDCARD`, `Z_PROBE`, `AUTOLEVEL`, `RUNOUT`, `THERMAL_PROTECTION`.
- `M503`: Steps `X160 Y160 Z800 E186`; Max Feedrate `X300 Y300 Z5 E25`; Max Accel `X1500 Y1500 Z100 E5000`; `M204 P1500 R1500 T1500`; Junction Deviation `J0.01`; Probe-Offset `X-35 Y0 Z-0.90`; PID `17.48/1.07/71.14`; `M412 S1`; `M420 S0`.
- `M105`: `T:20.55 /0.00 B:21.51 /0.00 @:0 B@:0` – plausible Raumtemperatur, Heizungen aus.
- `M119`: `x_min: open`, `y_min: open`, `z_min: open`, `filament: TRIGGERED` – `TRIGGERED` bedeutet bei Runout **Filament vorhanden**; im Stillstand später bestätigt (Abschnitt 17).
- `M114`: `X:0.00 Y:0.00 Z:0.00 E:0.00`.
- Seit dem Flash: **keine Bewegungen, kein Homing/Probing, kein Heizen, keine EEPROM-Schreibbefehle** am Gerät ausgeführt.

Nicht verwenden:

- `M502`
- `M500`
- `M997`
- `M997.1`
- unbekannte Tronxy-Update-Kommandos
- unbekannte Reset- oder Bootloader-Kommandos

Ein früherer Aufruf von `pio device monitor` im Projektverzeichnis verursachte einen Fehler, weil PlatformIO das damalige Default-Environment `mega2560` und eine `atmelavr`-Plattform auflösen wollte.

Der Workaround war:

```fish
cd /tmp
sudo ~/.platformio/penv/bin/pio device monitor --port /dev/ttyUSB0 --baud 115200
```

Nach der Änderung von `default_envs` kann sich das Verhalten geändert haben.

---

# 10. Offene technische Untersuchungen

## 10.1 Mechanik und Kinematik

- CoreXY-Konfiguration prüfen.
- Tatsächliche X/Y-Motorzuordnung und Drehrichtung prüfen.
- Bettgröße 330 × 330 mm verifizieren.
- Z-Höhe: per Nutzerwunsch auf `Z_MAX_POS 380` gesetzt; mechanische Maximalhöhe und sichere Z-Homing-Höhe am Gerät verifizieren (Vorlage: 400).
- Steps/mm mit Originalwerten abgleichen:
  - X: 160
  - Y: 160
  - Z: 800
  - E: 186
- Bewegungsgrenzen mit Originalwerten vergleichen.
- Extruder- und Retract-Konfiguration prüfen.
- Nicht aus dem Namen X5SA Pro auf die Mechanik schließen.

## 10.2 Endstops und Z-Probe

- Effektive Definition von `Z_STOP_PIN` ermitteln.
- Effektive Definition von `Z_MIN_PROBE_PIN` ermitteln.
- LEVEL-Anschluss anhand der Boarddokumentation zuordnen.
- Probe-Homing-Logik in Marlin 2.1.3 verstehen.
- Endstop-Pins X/Y/Z überprüfen.
- Probe-Offset aus Original-Firmware dokumentieren:
  - X = -35
  - Y = 0
  - Z = -0.90

## 10.3 Thermistoren und Heizer

- Hotend-Thermistortyp ermitteln.
- Bett-Thermistortyp ermitteln.
- Heizer-Pinbelegung überprüfen.
- Lüfter-Pinbelegung überprüfen.
- Thermal Protection aktivieren.
- Temperaturgrenzen prüfen.
- PID-Werte aus Original-Firmware als Referenz sichern:
  - P 17.48
  - I 1.07
  - D 71.14

Keine Heiztests vor Prüfung der Thermistorzuordnung und plausibler Messwerte.

## 10.4 Display

- Original-Tronxy-Touchscreen identifizieren.
- Anschlussart und verwendetes Protokoll ermitteln.
- Prüfen, ob Marlin 2.1.3 den Touchscreen auf dem Chitu-V6-Board unterstützt.
- Prüfen, welche seriellen Ports tatsächlich verwendet werden.
- `SERIAL_PORT_2 = 3` nicht ohne Prüfung übernehmen.

`TFT_TRONXY_X5SA` wurde in allgemeinen LCD-Logik- und Sanity-Code-Stellen gefunden, außerdem in:

`Marlin/src/pins/stm32f4/pins_TRONXY_CXY_446_V10.h`

Dieser Header gehört zu einer anderen STM32F4-Platine und ist nicht der Chitu-V6-STM32F1-Header.

Daher nicht annehmen, dass die Definition automatisch für das V6-Board passt.

Wenn das Originaldisplay nicht unterstützt wird, vor einer Änderung mit dem Nutzer sprechen.

**Stand 31.12.2026 (nach Flash):** Die aktive X5SA-Konfiguration aktiviert `TFT_TRONXY_X5SA`, `TFT_COLOR_UI` und `TOUCH_SCREEN`; die Chitu-Pinheader definieren die FSMC-/Touch-Pins unter `HAS_FSMC_TFT`. Nach dem SD-Flash funktionieren Display, Touch, Menüs und Kalibrierung laut Nutzer.

**Gefundener Darstellungsfehler (TFT_COLOR_UI):** Beim Einstellen der Lüftergeschwindigkeit bleibt ein Artefakt des Nummernpad-Overlays sichtbar, bis ein anderer Button geklickt wird. Ursache ist ein bekannter Upstream-Bug in Marlin 2.1.3: `switchKeypad()` leert beim Umschalten zwischen Slider- und Keypad-Ansicht die alten Touch-/Zeichenbereiche nicht vollständig. Upstream-Fix `06661a2389` (`🐛 Clear stale TFT controls when switching keypad and slider modes (#29138)`) wurde als Cherry-Pick `bc77fba7f9` auf `tronxy-x5sa-v6` übernommen. Zusammen mit den SDIO-/Timer-Fixes gebaut (SHA256 `5061a459...d042223`), **noch nicht geflasht und nicht gepusht**. Der Fehler ist rein kosmetisch.

## 10.5 SD-Karte

Die Original-Firmware meldet:

`Cap:SDCARD:1`

Prüfen, ob die Marlin-2.1.3-Konfiguration die SD-Karte auf dem Chitu-V6-Board korrekt unterstützt.

## 10.6 EEPROM

Die Original-Firmware meldet:

`Cap:EEPROM:1`

Prüfen, welche EEPROM-Emulation in der neuen STM32-Konfiguration verwendet wird.

Alte EEPROM-Daten nicht ungeprüft übernehmen.

## 10.7 Runout-Sensor

Die Original-Firmware meldet:

`Cap:RUNOUT:1`

Zusätzlich:

```gcode
M412 S1
```

Der Runout-Sensor war in der Original-Firmware aktiviert.

Prüfen, ob Sensor und Pin in der neuen Konfiguration korrekt definiert sind.

## 10.8 Update- und Bootloader-Verfahren

> Hinweis: Dieser Abschnitt hält den ursprünglichen Recherchestand fest. Aktueller Stand (SD-Update-Konfiguration, Backup, offene Punkte) steht in Abschnitt 11 und 16.

Noch nicht geklärt:

- Welcher Bootloader aktuell auf dem Board installiert ist.
- Ob die SD-Karte als Firmware-Update-Medium verwendet werden kann.
- Ob die Tronxy-Update-Routine eine Datei `update.cbd` erwartet.
- Ob ein spezieller Dateiname oder Ordner erforderlich ist.
- Ob die Firmware verschlüsselt oder verpackt werden muss.
- Ob `chitu_crypt.py` und `board_build.crypt_chitu` das erwartete Format erzeugen.
- Ob der vorhandene Bootloader erhalten bleibt.
- Ob das Update bestimmte Flash-Bereiche überschreibt.
- Ob ein SWD-/ST-Link-Recovery möglich ist.
- Ob Readout Protection aktiviert ist.

**Besonders wichtig:**

Die PlatformIO-Einstellung:

```ini
board_build.crypt_chitu = update.cbd
```

und der Offset:

```ini
board_build.offset = 0x8800
board_build.offset_address = 0x08008800
```

sind zunächst nur Build- und Packaging-Einstellungen.

Sie beweisen nicht, dass das erzeugte Artefakt ohne Weiteres über die SD-Karte installiert werden kann.

Vor dem Flashen muss das Update-Verfahren für genau dieses Board und die vorhandene Bootloader-Version nachvollziehbar sein.

Keine Readout-Unprotect-Operation durchführen.

## Stand 31.12.2026: Update-Verfahren und USB

Recherche in den vorhandenen Projektunterlagen (`config/X5SA/README.md`, `config/X5SA Pro/README.md`, `buildroot/share/PlatformIO/scripts/chitu_crypt.py`, `ini/stm32f1.ini`):

- **SD-Karten-Update ist das vorgesehene Verfahren für Chitu-Boards:** `update.cbd` in das Wurzelverzeichnis der SD-Karte kopieren, Drucker ausschalten, SD-Karte einsetzen, einschalten. Laut README ertönen Beeps, danach startet Marlin. Das Chitu-Bootloader-Verfahren erwartet genau dieses von `chitu_crypt.py` erzeugte verschlüsselte `update.cbd`.
- **Voraussetzung laut README:** Das SD-Update funktioniert mit dem originalen Chitu-Bootloader. Wurde das Board früher bereits "old way" (manuell bei `0x08000000`) geflasht, muss zuerst das Chitu-Backup zurückgespielt werden. Auf diesem Drucker wurde noch nie manuell geflasht; der SD-Flash am 31.12.2026 lief erfolgreich mit dem originalen Chitu-Bootloader durch und Marlin 2.1.3 startet.
- **USB-Kabel ist kein einfacher Flash-Weg:** Der USB-Anschluss ist über einen CH340 USB-Seriell-Wandler angebunden (`1a86:7523`). Die PlatformIO-Umgebung `chitu_f103` definiert keinen Upload über diesen seriellen Port; die generische Board-Definition `genericSTM32F103ZE` hat als Default-Upload-Protokoll `stlink`. Ein `pio run -t upload` würde daher nicht den CH340-Seriellweg verwenden und ist nicht als Update-Verfahren vorgesehen.
- **Manuelles Flashen (laut README, als obsolet markiert):** Gehäuse öffnen, "boot"-Jumper entfernen, "V source"-Jumper von 5V auf USB umstecken, mit STM32CubeProgrammer/FLASHER-STM32 `firmware.bin` bei `0x08000000` flashen. Das überschreibt den Bootloader und ist invasiver. Außerdem wird `firmware.bin` vom aktuellen Build-Skript nach Erzeugung von `update.cbd` gelöscht.
- **Backup erstellt (31.12.2026):** Vollständiges 512-KB-Backup ab `0x08000000` über den STM32-System-Bootloader per CH340/USB-Seriell gelesen (`BOOT`-Jumper entfernt, V-Source auf USB, 24 V getrennt). Datei: `backups/TRONXY_X5SA_ORIGINAL_FIRMWARE_512K_2026-12-31.bin`, exakt 524288 Bytes, SHA256 `892cf32535437df4256e5422f1308bbc395366685ab6ad9786aedc4a3c2a6106` (Prüfsummendatei `.sha256` vorhanden). Inhalt enthält die Original-Firmware `Tronxy X5SA V6 330 TMC` / `Marlin bugfix-2.0.x (Feb 10 2021 18:22:13)`. Der vollständige Lesevorgang war möglich, ohne die Readout-Protection zu verändern; die genauen RDP-Option-Bytes wurden nicht separat ausgelesen.
- **Weiterhin nicht verifiziert:** tatsächliche Chitu-Bootloader-Version auf diesem CXY-V6-191017, ob das SD-Update mit diesem `update.cbd` sicher durchläuft, SWD-/ST-Link-Zugang sowie ein Schreib-/Restore-Test über den System-Bootloader (nur Lesen wurde getestet).
- **Konsequenz:** Der SD-Karten-Weg ist derzeit der wahrscheinlich einfachere und weniger invasive Weg. Backup und UART-System-Bootloader-Zugang sind vorhanden; vor dem Flashen sind noch die offenen Hardware-Annahmen und die ausdrückliche Freigabe nötig. Ein Flash erfolgt weiterhin nur nach ausdrücklicher Freigabe.

---

# 11. Projektplan

## Phase 0 – Ist-Zustand sichern

Bereits erledigt:

- [x] Druckermodell identifiziert.
- [x] Board-Identifikation CXY-V6-191017 gesammelt.
- [x] MCU STM32F103ZET6 festgestellt.
- [x] Original-Firmware über USB seriell angesprochen.
- [x] `M115` ausgelesen.
- [x] `M503` ausgelesen.
- [x] Ursprüngliche `Marlin/Configuration.h` gesichert.
- [x] Ursprüngliche `Marlin/Configuration_adv.h` gesichert.
- [x] Ursprüngliche `platformio.ini` gesichert.
- [x] USB-Port identifiziert.
- [x] LEVEL-Anschluss des Probe-Sensors durch Nutzer bestätigt.
- [x] M503-Ausgabe dauerhaft in diesem Dokument (Abschnitt 5) abgelegt.
- [x] Aktuellen Git-Status und Stand der aktiven Konfigurationsdateien geprüft.

Noch offen:

- [x] Original-Firmware-Datei beschaffen: 512-KB-Backup ab `0x08000000` per STM32-System-Bootloader/CH340 erstellt (`backups/TRONXY_X5SA_ORIGINAL_FIRMWARE_512K_2026-12-31.bin`, 524288 Bytes, SHA256 `892cf32535437df4256e5422f1308bbc395366685ab6ad9786aedc4a3c2a6106`).
- [ ] Recovery-Möglichkeiten am Gerät verifizieren: Lesen über UART-System-Bootloader funktioniert; Schreib-/Restore-Weg, RDP-Option-Bytes und ST-Link/SWD noch nicht getestet.

## Phase 1 – Aktive Konfiguration

- [x] Geprüft, ob die Standard-X5SA-Vorlage kopiert wurde; Vorlage kontrolliert in die aktiven Dateien übernommen.
- [x] `MOTHERBOARD` auf `BOARD_CHITU3D_V6` gesetzt.
- [x] Mechanische Parameter des Standard-X5SA geprüft und gesetzt: CoreXY, 330 × 330 mm, Steps `{160,160,800,186}`, Max Feedrate/Accel aus M503, `Z_MAX_POS 380` (Nutzerwunsch), Bilinear-ABL 4×4, Probe-Offset `{-35,0,-0.90}`.
- [x] V6-Pinbelegung geprüft; Probe-Pins/Homing konfiguriert (`Z_MIN_PROBE_PIN PG9`, `Z_STOP_PIN PG9`, `Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN`, `FIX_MOUNTED_PROBE`, `Z_SAFE_HOMING`). Hardwaretest ausstehend.
- [x] CoreXY-Einstellungen geprüft/aktiviert.
- [ ] Thermistoren und Heizerausgänge elektrisch verifiziert (Konfiguration: `TEMP_SENSOR_0 1`, `TEMP_SENSOR_BED 1`, Thermal Protection aktiv; Hardwaretest ausstehend).
- [ ] Display auf Hardware verifiziert (Konfiguration: `TFT_TRONXY_X5SA`, `TFT_COLOR_UI`, `TOUCH_SCREEN`; Build erfolgreich, Hardwaretest ausstehend).
- [ ] SD-Karte und EEPROM auf Hardware verifiziert (in Konfiguration aktiviert, `EEPROM_AUTO_INIT`; Test ausstehend).
- [x] Runout-Sensor auf Hardware verifiziert (in Konfiguration aktiviert, `FIL_RUNOUT_STATE HIGH`; Pin laut Chitu-Header PA15; mit/ohne Filament per `M119` bestätigt, Abschnitt 17).
- [x] Originalwerte aus M503 mit der neuen Konfiguration verglichen; `JUNCTION_DEVIATION_MM` auf `0.01` (Original `M205 J0.01`) gesetzt und TMC-Timing auf 150 ns (Empfehlung Chitu V6) übernommen.

## Phase 2 – Build ohne Upload

- [x] `pio project config` ausgeführt.
- [x] `pio run -e chitu_f103` ausgeführt.
- [x] Compilerfehler und Warnungen untersucht (nur `REINIT_NOISY_LCD`-Hinweis).
- [x] Build-Artefakte identifiziert (`update.cbd`, `firmware.elf`).
- [x] Größe und Format des Firmware-Artefakts geprüft.
- [x] Build-Ausgabe dokumentiert (Abschnitt 8 und 16).
- [x] Sichergestellt, dass kein Upload stattgefunden hat.

## Phase 3 – Update und Recovery

- [x] Bootloader recherchiert (README: SD-Update mit `update.cbd`, manuelles Flashen obsolet).
- [x] SD-Update-Verfahren für CXY-V6-191017 am Gerät verifiziert: SD-Karte mit `update.cbd` im Wurzelverzeichnis, Drucker aus/ein -> Flash erfolgreich, Marlin 2.1.3 startet.
- [x] Bedeutung von `update.cbd` nachvollzogen (`chitu_crypt.py`).
- [x] Verschlüsselung/Packaging nachvollzogen (`chitu_crypt.py`, 0x800-Byte-Blöcke, CRC).
- [x] Flash-Offset und Bootloader-Bereich geprüft (App ab `0x08008800`, Bootloader-Bereich `0x08000000`–`0x080087FF`).
- [x] Backup der Original-Firmware erstellt und per SHA256 geprüft; UART-System-Bootloader-Lesezugriff dokumentiert. Schreib-/Restore-Test bleibt offen.
- [x] SD-Karte vor Update vollständig lokal gesichert (`backups/sd_card_2026-12-31/`), FAT32 formatiert, nur neue `update.cbd` kopiert und Prüfsumme verifiziert.
- [x] Nutzer über Risiken und Ablauf informiert; ausdrückliche Veranlassung/Freigabe für den SD-Flash durch Einschalten mit eingelegter Karte.

## Phase 4 – Flashen und Inbetriebnahme

Firmware-Flash am 31.12.2026 erfolgt (kein `pio upload`, originaler Bootloader erhalten). Inbetriebnahme läuft schrittweise:

- [ ] Drucker mechanisch sichern.
- [x] Update nach verifiziertem Verfahren durchführen (SD-Karte, `update.cbd`, SHA256 `9223319e...474e83`).
- [x] Bootvorgang prüfen (Marlin 2.1.3 startet; Display/Touch/Menüs/Kalibrierung funktionieren).
- [x] Serielle Kommunikation prüfen (`M115`, `M503`, `M105`, `M119`, `M114`).
- [x] Sensorwerte bei Raumtemperatur prüfen (`M105`: T 20,55 °C / B 21,51 °C, Heizung aus).
- [x] Endstops einzeln per Hand auslösen und mit `M119` prüfen: X-Min und Y-Min jeweils `open` -> `TRIGGERED` -> `open` (Abschnitt 17).
- [x] Probe-Signal im Stillstand prüfen: Metall am Sensor `z_min: TRIGGERED`, entfernt `z_min: open` (Abschnitt 17).
- [x] Runout-Sensor prüfen: ohne Filament `filament: open`, mit Filament `filament: TRIGGERED` (Abschnitt 17).
- [x] Motoren mit kurzen, langsamen Bewegungen testen (Abschnitt 18.2).
- [x] CoreXY-Richtungen prüfen (+X rechts, -X links, +Y hinten, -Y vorne, +Z Bett runter, -Z Bett hoch; Abschnitt 18.2).
- [x] Probe am Bett und Z-Homing (`G28 Z`) erfolgreich testen (Abschnitte 18.4/18.5).
- [x] Hotend-Heiztest bis 60 °C mit Auto-Lüfter (an/aus bei ca. 50 °C) durchgeführt (Abschnitt 18.7).
- [x] Bett-Heiztest bis 40 °C erfolgreich, Maximum ca. 40,9 °C, vom Nutzer als spürbar warm bestätigt (Abschnitt 18.9).
- [x] Bauteillüfter (`M106 S255`/`M107`) am Gerät bestätigt: ging an und wieder aus (Abschnitt 18.8).
- [x] Hotend-PID-Tuning (`M303 E0 S230 C5 U1`) bei 230 °C durchgeführt: `Kp 17.01 / Ki 1.06 / Kd 68.38`; Test-Aufheizfahrt auf 230 °C max. 230,56 °C, stabil innerhalb ±1 °C (Abschnitt 18.10); Werte in `Configuration.h` übernommen, Flash steht noch aus. Kein `M500`/EEPROM-Schreiben.
- [x] Display prüfen (funktioniert; kosmetischer Keypad-Artefakt-Bug identifiziert, Fix-Sammlung gebaut, noch nicht geflasht).
- [x] SD-Karte prüfen: `M21` (`SD card ok`) und `M20` (leere Dateiliste) erfolgreich (Abschnitt 18.1); Datei-Lesen noch nicht getestet, da Karte leer.
- [ ] ABL und Mesh testen.
- [ ] Kalibrierung und EEPROM-Schreiben erst nach stabiler Funktion.
- [ ] Fix-Sammlung (`bc77fba7f9`, `4a20d485f0`, `d8318a5c65`, `e09a35de9c`) nach Freigabe per SD flashen.

---

# 12. Befehle für die erste Console-Agent-Sitzung

Der Agent soll zunächst nur lesen.

## 12.1 Status

```fish
pwd
git status --short --branch
git describe --tags --always --dirty
git diff -- platformio.ini Marlin/Configuration.h Marlin/Configuration_adv.h
```

## 12.2 Backups und Konfiguration

```fish
ls -l Marlin/Configuration.h
ls -l Marlin/Configuration_adv.h
ls -l Marlin/Configuration.h.backup-before-x5sa
ls -l Marlin/Configuration_adv.h.backup-before-x5sa
ls -l platformio.ini.before-tronxy-config
```

## 12.3 Board-Auswahl

```fish
grep -n 'MOTHERBOARD' Marlin/Configuration.h
grep -n 'MOTHERBOARD' config/X5SA/Configuration.h
grep -n 'MOTHERBOARD' "config/X5SA Pro/Configuration.h"
```

## 12.4 PlatformIO-Einstellungen

```fish
grep -n -E 'default_envs|monitor_speed' platformio.ini
pio --version
```

## 12.5 V6-Pinheader

```fish
sed -n '1,240p' Marlin/src/pins/stm32f1/pins_CHITU3D_V6.h
sed -n '1,260p' Marlin/src/pins/stm32f1/pins_CHITU3D_common.h
```

Dabei besonders auf Include-Reihenfolge und bedingte Definitionen achten.

## 12.6 Probe-Konfiguration

```fish
grep -n -E 'Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN|USE_PROBE_FOR_Z_HOMING|Z_MIN_PROBE_PIN|Z_STOP_PIN|FIX_MOUNTED_PROBE' Marlin/Configuration.h
```

## 12.7 Display und serielle Ports

```fish
grep -n -E 'SERIAL_PORT|BAUDRATE|SERIAL_PORT_2|LCD|TFT|CR10|REPRAP|ULTIPANEL|BEEPER|NEOPIXEL' Marlin/Configuration.h Marlin/Configuration_adv.h
```

## 12.8 CoreXY und Mechanik

```fish
grep -n -E 'COREXY|X_BED_SIZE|Y_BED_SIZE|Z_MAX_POS|DEFAULT_AXIS_STEPS_PER_UNIT|DEFAULT_MAX_FEEDRATE|DEFAULT_MAX_ACCELERATION|DEFAULT_ACCELERATION|DEFAULT_RETRACT_ACCELERATION' Marlin/Configuration.h
```

## 12.9 PlatformIO-Konfiguration

```fish
pio project config
```

Ein tatsächlicher Build erst nach Prüfung der Konfiguration:

```fish
pio run -e chitu_f103
```

Das ist ein Build ohne Upload.

---

# 13. Konkrete Anweisungen für den Console-Agenten

Die erste Aufgabe ist eine **rein lesende Bestandsaufnahme**.

Der Agent soll folgende Fragen beantworten:

1. Wurde die Standard-X5SA-Vorlage bereits in die aktiven Marlin-Dateien kopiert?
2. Welches `MOTHERBOARD` ist aktuell aktiv?
3. Ist `default_envs` in `platformio.ini` auf `chitu_f103` eingestellt?
4. Welche Änderungen sind im Git-Status sichtbar?
5. Welche untracked Dateien existieren?
6. Sind alle Backups vorhanden?
7. Wie unterscheiden sich die aktiven Konfigurationen von den Standard-X5SA-Vorlagen?
8. Welche effektiven Werte ergeben sich für `Z_STOP_PIN` und `Z_MIN_PROBE_PIN` aus der tatsächlichen Include-Reihenfolge?
9. Welche technischen Fragen verhindern derzeit einen sicheren Build?
10. Welche Fragen verhindern später ein sicheres Flashen?

Danach soll der Agent einen kurzen, priorisierten Vorschlag für die nächsten Schritte machen.

Erst nach Bestätigung sollen Änderungen vorgenommen werden.

Änderungen sollen klein sein und mit `git diff` kontrolliert werden.

---

# 14. Nicht erlaubte Aktionen ohne ausdrückliche Zustimmung

- Firmware flashen.
- Firmware hochladen.
- `pio run -t upload`.
- Bootloader überschreiben.
- Bootloader löschen.
- Flash-Speicher manipulieren.
- Readout Protection verändern.
- `M997` oder `M997.1` ausführen.
- `M500` oder `M502` ausführen.
- Unbekannte G-Code-Kommandos senden.
- Probe-Homing oder Z-Homing ausführen, bevor die Pinbelegung geprüft ist.
- Heiztests durchführen, bevor Thermistoren und Ausgänge geprüft sind.
- Motorbewegungen ohne vorherige Prüfung der Konfiguration ausführen.
- `git clean`, `git reset --hard`, `git checkout --` oder ähnliche destruktive Operationen ausführen.
- Backups oder untracked Konfigurationsverzeichnisse löschen.
- Die komplette Pro-Konfiguration ungeprüft übernehmen.

---

# 15. Aktueller Kurzstatus

| Bereich | Status |
|---|---|
| Drucker | Standard-Tronxy-X5SA |
| Mainboard | CXY-V6-191017 |
| MCU | STM32F103ZET6 |
| Versorgung | 24 V |
| Bett | 330 × 330 mm |
| Original-Firmware | Funktioniert |
| Original-M115 | Ausgelesen |
| Original-M503 | Ausgelesen |
| USB-Seriell | Funktioniert |
| Baudrate | 115200 |
| LEVEL-Anschluss | Vom Nutzer bestätigt |
| Standard-X5SA-Vorlage | Vorhanden |
| X5SA-Pro-Vorlage | Vorhanden |
| Aktive Konfiguration | Standard-X5SA-Basis + Chitu V6 + `TMC2209_STANDALONE` + Anpassungen (Abschnitt 16) |
| PlatformIO-Umgebung | `chitu_f103` |
| Build | Erfolgreich (`pio run -e chitu_f103`), `update.cbd` erzeugt |
| Geflashte Firmware | Marlin 2.1.3 (Build 31.12.2026 13:09:35), SHA256 `9223319e2d846f91ad9eb5bbcb85de09e0a66157a002d3cfc0580a1727454e83` – per SD erfolgreich geflasht |
| Neuer lokaler Build | Fix-Sammlung (`bc77fba7f9`, `4a20d485f0`, `d8318a5c65`, `e09a35de9c`), SHA256 `5061a459f529bc3cf1c1fd4bd90ff6c2daa8da2cad2cb5a27a8653ac8d042223`, noch **nicht geflasht** |
| Display | Funktioniert (Bild, Touch, Menüs, Kalibrierung); kosmetischer Keypad-Artefakt-Bug im `TFT_COLOR_UI`, Upstream-Fix lokal übernommen und gebaut, Flash ausstehend |
| Serielle Abfragen nach Flash | `M115`, `M503`, `M105`, `M119`, `M114` plausibel; Raumtemperatur 20,55/21,51 °C; X/Y-Min, Z-Probe (PG9) und Runout im Stillstand als funktionierend bestätigt (Abschnitt 17) |
| Probe-Pin/Homing | PG9 konfiguriert, Hardwaretest ausstehend |
| SD-Update-Verfahren | Am Gerät erfolgreich verifiziert (Original-Bootloader erhalten, nur `update.cbd` auf SD) |
| Bootloader/Recovery | Original-Firmware-Backup (`backups/TRONXY_X5SA_ORIGINAL_FIRMWARE_512K_2026-12-31.bin`, SHA256 `892cf325...2a6106`) und SD-Backup (`backups/sd_card_2026-12-31/`) erstellt und geprüft; UART-System-Bootloader-Lesen getestet, Schreiben/Restore und SWD/ST-Link noch nicht getestet |
| Firmware geflasht | Ja (SD-Flash am 31.12.2026 auf Veranlassung des Nutzers) |

## Wichtigste nächste Aktionen

1. **Weitere Fehler suchen/prüfen:** TFT-Verhalten beobachten (Keypad-Artefakt durch Fix `bc77fba7f9` adressiert, noch nicht geflasht); SDIO- und Stepper-Timer-Fixes sind für unser Board relevant und im neuen Build enthalten. Vor jeder Code-/Konfigänderung Nutzer informieren, bauen und nur mit Freigabe per SD flashen.
2. **Hardware-Inbetriebnahme ohne Bewegung/Heizen:** X/Y-Endstops, Probe (PG9) und Runout-Sensor sind im Stillstand verifiziert (Abschnitt 17); als Nächstes SD-Kartenzugriff auf Marlin-Seite testen.
3. **Erst danach vorsichtig testen:** kurze langsame Bewegungen, Achsrichtungen/CoreXY, Extruder-Steps 186, Z-Homing/ABL erst nach bestätigter Probe, Heizen erst nach bestätigten Thermistoren.
4. **Offene Betriebs-/Recovery-Punkte:** mechanische Z-Höhe 380 und sichere Homing-Höhe prüfen, Schreib-/Restore-Weg über System-Bootloader testen, Fix-Sammlung nach Freigabe flashen und Commits nach `origin` pushen.

**Kein neuer Flash ohne ausdrückliche Freigabe. Der laufende Betrieb ist nur lesend/schrittweise freigegeben.**

---

# 16. Aktueller Projektstand (31.12.2026)

## 16.1 Konfiguration

Aktiv sind `Marlin/Configuration.h` und `Marlin/Configuration_adv.h` auf Basis von `config/X5SA/`. Gegenüber der Vorlage wurden gezielt angepasst:

| Einstellung | Aktiver Wert | Quelle/Begründung |
|---|---|---|
| `MOTHERBOARD` | `BOARD_CHITU3D_V6` | CXY-V6-191017 |
| `SERIAL_PORT` | 1 | X5SA-Vorlage |
| `SERIAL_PORT_2` | 3 | X5SA-Vorlage; Hardwaretest ausstehend |
| `BAUDRATE` | 115200 | Original-Firmware/CH340 |
| `X/Y/Z/E0_DRIVER_TYPE` | `TMC2209_STANDALONE` | bestätigte TMC2226-SA; Marlin behandelt TMC2226 wie TMC2209 |
| `MINIMUM_STEPPER_*_DIR_DELAY` / `PULSE_NS` | 150 / 150 / 150 | Empfehlung `config/X5SA Pro/README.md` für TMC auf Chitu V6; konservativ |
| `DEFAULT_AXIS_STEPS_PER_UNIT` | `{ 160, 160, 800, 186 }` | Original-M503 |
| `DEFAULT_MAX_FEEDRATE` | `{ 300, 300, 5, 25 }` | Original-M503/Vorlage |
| `DEFAULT_MAX_ACCELERATION` | `{ 1500, 1500, 100, 5000 }` | Original-M503/Vorlage |
| `DEFAULT_ACCELERATION` / `RETRACT` / `TRAVEL` | 1500 / 1500 / 1500 | Original-M503/Vorlage |
| `NOZZLE_TO_PROBE_OFFSET` | `{ -35, 0, -0.90 }` | Original-M503 |
| `Z_MIN_PROBE_PIN` | `PG9` | LEVEL-Anschluss/Ribbon-Pin 21 |
| `Z_STOP_PIN` | `PG9` | überschreibt V6-Default `PA14` |
| `Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN` | aktiviert | Probe ersetzt Z_MIN; aktiviert automatisch `USE_PROBE_FOR_Z_HOMING` |
| `FIX_MOUNTED_PROBE` | aktiviert | induktiver Sensor |
| `Z_SAFE_HOMING` | aktiviert | Probing in Bettmitte |
| `DEFAULT_KP` / `KI` / `KD` | 17.48 / 1.07 / 71.14 | Original-M503 |
| `TEMP_SENSOR_0` / `TEMP_SENSOR_BED` | 1 / 1 | X5SA-Vorlage; Raumtemperaturwerte nach Flash plausibel (M105), Heiztest ausstehend |
| `X_BED_SIZE` / `Y_BED_SIZE` | 330 / 330 | Standard-X5SA |
| `Z_MAX_POS` | 380 | Nutzerwunsch vom 31.12.2026 (Vorlage: 400) |
| `COREXY` | aktiviert | Standard-X5SA |
| `JUNCTION_DEVIATION_MM` | 0.01 | Original-M503 `M205 ... J0.01` (Vorlage: 0.013) |
| `AUTO_BED_LEVELING_BILINEAR` | aktiviert, 4×4 | Standard-X5SA/Original-Mesh |
| `INVERT_X_DIR` / `Y` / `Z` / `E0` | true / true / false / false | X5SA-Vorlage; Richtungen noch nicht am Gerät verifiziert |
| `TFT_TRONXY_X5SA` / `TFT_COLOR_UI` / `TOUCH_SCREEN` | aktiviert | X5SA-Vorlage; Hardwaretest ausstehend |
| `EEPROM_SETTINGS` / `EEPROM_AUTO_INIT` | aktiviert | X5SA-Vorlage; alte EEPROM-Daten ggf. inkompatibel |
| `FILAMENT_RUNOUT_SENSOR` | aktiviert | Original-Firmware `M412 S1`; Pin laut Chitu-Header PA15, Hardwaretest ausstehend |

Weitere aus der Vorlage aktive Punkte: `USE_CONTROLLER_FAN`, `E0_AUTO_FAN_PIN FAN2_PIN`, `BABYSTEPPING`, `BABYSTEP_ZPROBE_OFFSET`, `ADVANCED_PAUSE_FEATURE`, `LONG_FILENAME_HOST_SUPPORT`.

Geklärte Punkte (31.12.2026):

- **TMC-Timing:** `MINIMUM_STEPPER_POST_DIR_DELAY 150`, `MINIMUM_STEPPER_PRE_DIR_DELAY 150`, `MINIMUM_STEPPER_PULSE_NS 150` gesetzt (Empfehlung `config/X5SA Pro/README.md` für TMC auf Chitu V6; konservativer als die Marlin-Defaults 100 ns).
- **Junction Deviation:** auf `0.01` gesetzt, passend zu Original-M503 `M205 ... J0.01`.
- **Probe/Homing:** `Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN` aktiviert laut Marlin-Kommentar automatisch `USE_PROBE_FOR_Z_HOMING`. Mit `Z_STOP_PIN PG9` und `Z_MIN_PROBE_PIN PG9` wird der `LEVEL`-Eingang (PG9) sowohl für Z-Homing als auch für das Probing verwendet. Vor dem ersten `G28`/`G29`: Signal im Stillstand über `M119` prüfen (Metall unter Sensor / Sensor auslösen, ohne Bewegung).
- **Thermistoren:** Die Chitu-Pinheader/Kommentare nennen 4,7-kΩ-Pull-up an PA1 (Hotend) und PA0 (Bett); Marlin-Tabelle 1 (100k NTC, 4,7k Pull-up) ist damit plausibel. Nach dem Flash zuerst Raumtemperaturwerte über `M105` prüfen, bevor geheizt wird.
- **Endstops/Runout:** X/Y/Z-Min-Hit-State `LOW`, Probe `LOW`, Runout `HIGH` (Chitu-Board hat Pull-ups); nach dem Flash über `M119` bzw. Sensorstatus prüfen, bevor Homing oder Extrusion erfolgen.
- **EEPROM:** `EEPROM_SETTINGS` und `EEPROM_AUTO_INIT` aktiv; alte Chitu-EEPROM-Daten können inkompatibel sein und werden bei Bedarf automatisch neu initialisiert. Keine manuellen `M500`/`M502`-Befehle nötig.

Noch zu prüfen/entscheiden:

- `Z_MAX_POS 380` ist ein Nutzerwunsch; mechanische Maximalhöhe und sichere Z-Homing-Höhe am Gerät prüfen.
- Extruder-Steps 186 stammen aus Original-M503; nicht mit Pro-Vorlage (764) überschreiben. Später kalibrieren.
- Display/Touch, X/Y-Endstops, Probe (PG9) und Runout-Sensor funktionieren nach dem Flash und wurden im Stillstand verifiziert (Abschnitt 17); SD-Kartenzugriff auf Marlin-Seite muss noch geprüft werden.
- **Weitere gefundene Marlin-2.1.3-Bugs (behoben, noch nicht geflasht):**
  - TFT-Darstellungsfehler (Nummernpad-Overlay beim Lüfterwert): Upstream-Fix `06661a2389` als Cherry-Pick `bc77fba7f9`.
  - SDIO-Init auf STM32F1 (`ONBOARD_SDIO`): Upstream-Fix `dcf9974a7b` als Cherry-Pick `4a20d485f0`; verhindert uninitialisierte `hsd.Init`/36-MHz-Init.
  - SDIO-Blocktransfers mit nicht ausgerichtetem Puffer: Upstream-Fix `b4fdd5f76e` als Cherry-Pick `d8318a5c65`.
  - STM32-Stepper-Timerperioden/Rundung: Upstream-Fix `57e0a809e8` als Cherry-Pick `e09a35de9c`.
  - Geprüft, aber wegen Konflikten mit 2.1.3 nicht übernommen: `55198348cf` (Menü-Rundung negativer Werte), `bc3f41e746` (Menü-Redraw nach Klick).
- Post-Flash-Prüfwerte: siehe Abschnitt 9.

## 16.2 Build

**Build 1 (Basis-Konfiguration, geflasht):**

- `pio run -e chitu_f103` am 31.12.2026, erfolgreich (16,35 s).
- RAM: 52.916 / 65.536 Bytes (80,7 %)
- Flash: 262.332 / 489.472 Bytes (53,6 %)
- Warnung: `REINIT_NOISY_LCD is probably not required with your LCD controller model.`
- Artefakt: `.pio/build/chitu_f103/update.cbd`, 268.300 Bytes, SHA256 `9223319e2d846f91ad9eb5bbcb85de09e0a66157a002d3cfc0580a1727454e83`.
- Außerdem vorhanden: `.pio/build/chitu_f103/firmware.elf` (ELF ab `0x08008800`, Entry `0x08009a01`). `firmware.bin` wird nach der Verschlüsselung gelöscht.
- **Diese Firmware wurde per SD geflasht und läuft auf dem Drucker** (`M115`: `Marlin 2.1.3 (Dec 31 2026 13:09:35)`).

**Build 2 (Fix-Sammlung `bc77fba7f9`, `4a20d485f0`, `d8318a5c65`, `e09a35de9c`, noch nicht geflasht):**

- `pio run -e chitu_f103` am 31.12.2026 14:22, erfolgreich (7,78 s).
- RAM: 52.916 / 65.536 Bytes (80,7 %); Flash: 262.380 / 489.472 Bytes (53,6 %).
- Warnung unverändert: `REINIT_NOISY_LCD is probably not required with your LCD controller model.`
- Artefakt: `.pio/build/chitu_f103/update.cbd`, 268.300 Bytes, SHA256 `5061a459f529bc3cf1c1fd4bd90ff6c2daa8da2cad2cb5a27a8653ac8d042223`.
- Kein Upload-Target ausgeführt; Flash nur nach ausdrücklicher Freigabe per SD.

## 16.3 Update-/Recovery-Stand

- **Verifizierter Weg:** SD-Karte mit `update.cbd` im Wurzelverzeichnis (laut `config/X5SA/README.md` und `config/X5SA Pro/README.md`): Drucker aus, SD einsetzen, einschalten -> Beeps -> Marlin startet. Funktioniert mit dem originalen Chitu-Bootloader; am 31.12.2026 auf diesem Gerät erfolgreich durchgeführt.
- **USB-Kabel:** Der USB-Anschluss ist ein CH340-Seriellwandler (`1a86:7523`, `/dev/ttyUSB0`), nicht der native STM32-Programmierport. `pio run -t upload` ist für `chitu_f103` nicht auf diesen seriellen Weg konfiguriert (Default-Protokoll der generischen Board-Definition: `stlink`). USB ist nach dem Flashen für serielle Kommunikation/Monitor geeignet, aber nicht als einfacher Flash-Weg.
- **Manuelles Flashen (laut README, obsolet):** Gehäuse öffnen, Boot- und V-Source-Jumper umstecken, `firmware.bin` mit STM32CubeProgrammer/FLASHER-STM32 bei `0x08000000` schreiben. Überschreibt den Bootloader; aktueller Build erzeugt kein `firmware.bin` (wird nach `update.cbd` gelöscht).
- **Backup (erledigt):** Vollständiges 512-KB-Backup ab `0x08000000` über den STM32-System-Bootloader per CH340/USB-Seriell gelesen (`BOOT`-Jumper entfernt, V-Source auf USB, 24 V getrennt). Datei: `backups/TRONXY_X5SA_ORIGINAL_FIRMWARE_512K_2026-12-31.bin`, exakt 524288 Bytes, SHA256 `892cf32535437df4256e5422f1308bbc395366685ab6ad9786aedc4a3c2a6106`; Prüfsummendatei `.sha256` vorhanden. Inhalt: Original-Firmware `Tronxy X5SA V6 330 TMC` / `Marlin bugfix-2.0.x (Feb 10 2021 18:22:13)`. Der vollständige Lesevorgang war ohne Änderung der Readout-Protection möglich; die RDP-Option-Bytes wurden nicht separat ausgelesen. Ein Schreib-/Restore-Test über den System-Bootloader steht noch aus.
- **SD-Update erfolgreich (31.12.2026):** Die SD-Karte wurde vorher vollständig nach `backups/sd_card_2026-12-31/` gesichert, auf FAT32 (Label `TRONXY_X5SA`, UUID `3471-E17C`) formatiert und ausschließlich mit dem neuen `update.cbd` (SHA256 `9223319e...474e83`) im Wurzelverzeichnis beschrieben. Der Nutzer hat die Karte eingelegt und den Drucker eingeschaltet; der Flash lief erfolgreich durch, Marlin 2.1.3 startet, der originale Chitu-Bootloader bleibt erhalten. `M115` bestätigt Marlin 2.1.3 / Tronxy X5SA / COREXYCartesian. Die alte `update.cbd` und alle alten SD-Dateien liegen nur noch im lokalen Backup.
- **Offen:** genaue Chitu-Bootloader-Version, SWD-/ST-Link-Zugang und Schreib-/Restore-Test über den System-Bootloader (nur Lesen wurde getestet). Jeder weitere Flash (z. B. Fix-Sammlung) nur nach ausdrücklicher Freigabe.

## 16.4 SD-Karten-Update: durchgeführt (31.12.2026)

1. **Backup/Recovery erledigt:** 512-KB-Backup der Original-Firmware erstellt und verifiziert (siehe 16.3); Jumper in Normalstellung gebracht (`BOOT` gesteckt, `V source` auf 5V, USB nur für seriellen Betrieb).
2. **SD-Karte gesichert und vorbereitet:** `/dev/sde1` (7,4 GB) vollständig nach `backups/sd_card_2026-12-31/` gesichert (ca. 140 MB, 15 Dateien inkl. alter `update.cbd` 274.444 Bytes, SHA256 `c799f5b79ef5c2358b1d9ec58f4f7ee30ad9ee4535db266886899c59fa5d5143`); Prüfsummen in `backups/sd_card_2026-12-31.sha256` alle OK, Infos in `backups/sd_card_2026-12-31.info.txt`. Karte auf FAT32 formatiert (Label `TRONXY_X5SA`, UUID `3471-E17C`), ausschließlich neue `update.cbd` (SHA256 `9223319e...474e83`) ins Wurzelverzeichnis kopiert, Prüfsumme verifiziert, sauber ausgehängt.
3. **Flash durchgeführt:** Der Nutzer hat die Karte eingelegt und den Drucker eingeschaltet (ausdrücklich veranlasst); Flash lief erfolgreich durch, Marlin 2.1.3 startet, Original-Bootloader bleibt erhalten. Kein `pio upload`/Bootloader-Eingriff, keine alte SD-Datei zurückkopiert.
4. **Nach dem Boot:** USB-Seriell (115200, `/dev/ttyUSB0`) verbunden; nur lesende Abfragen (`M115`, `M503`, `M105`, `M119`, `M114`) ausgeführt, siehe Abschnitt 9. Keine EEPROM-Schreibbefehle (`M500`/`M502`), kein `M997`.
5. **Bei weiteren Updates (z. B. Fix-Sammlung):** gleiche Prozedur: neue `update.cbd` ins Wurzelverzeichnis, Drucker aus, Karte einlegen, einschalten; vorhandene `update.cbd` vorher ersetzen/entfernen; während des Updates nicht ausschalten. Nur nach ausdrücklicher Freigabe.

## 16.5 Abgelaufene Schritte (Chronik 31.12.2026)

1. Bestandsaufnahme: Hardware, Board CXY-V6-191017, MCU STM32F103ZET6, Original-Firmware per USB-Seriell gelesen (`M115`, `M503`), LEVEL-Anschluss der Probe vom Nutzer bestätigt.
2. Konfiguration erstellt: Standard-X5SA-Vorlage auf `BOARD_CHITU3D_V6` mit `TMC2209_STANDALONE`, Originalwerten aus `M503`, TMC-Timing 150 ns, Probe PG9 mit `Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN`, `FIX_MOUNTED_PROBE`, `Z_SAFE_HOMING`, `Z_MAX_POS 380`, Bilinear-ABL 4×4; `platformio.ini` auf `default_envs = chitu_f103` und `monitor_speed = 115200`.
3. Build ohne Upload: `pio project config` und `pio run -e chitu_f103` erfolgreich; `update.cbd` erzeugt und geprüft.
4. Backup/Recovery vorbereitet: Original-Firmware-512-KB-Backup über STM32-System-Bootloader/CH340 gelesen und per SHA256 geprüft; Readout-Protection nicht verändert.
5. Git/Fork: `origin` = `https://github.com/GrigoriOH/Marlin.git`, `upstream` = `https://github.com/MarlinFirmware/Marlin.git` (Push deaktiviert); Branch `tronxy-x5sa-v6` von `release-2.1.3`; Konfiguration, Doku und Backups per `.git/info/exclude` sauber getrennt; Commit `5791b6d13f` gepusht; `backups/` nicht im öffentlichen Repo.
6. SD-Karte gesichert, FAT32 formatiert, nur neue `update.cbd` kopiert und Checksumme verifiziert.
7. SD-Flash vom Nutzer ausgelöst: erfolgreich; Marlin 2.1.3 startet, Display/Touch/Menüs/Kalibrierung funktionieren.
8. Post-Flash-Prüfung per USB: `M115`, `M503`, `M105`, `M119`, `M114` nur lesend; Werte plausibel. Anschließend Sensorprüfung im Stillstand (Abschnitt 17): X-Min, Y-Min, Z-Probe (PG9) und Runout-Sensor jeweils mit Zustandsänderung und Rückkehr in den Ausgangszustand bestätigt.
9. Weitere Fehlersuche (UI): Nummernpad-Overlay-Artefakt im `TFT_COLOR_UI` als Upstream-Bug in Marlin 2.1.3 identifiziert; Fix `06661a2389` als Cherry-Pick `bc77fba7f9` lokal übernommen; zwei weitere UI-Fixes (`55198348cf`, `bc3f41e746`) wegen 2.1.3-Konflikten nicht übernommen.
10. Weitere Fehlersuche (SDIO/Stepper): drei relevante Upstream-Fixes als Cherry-Picks übernommen: `4a20d485f0` (STM32F1-SDIO-Init), `d8318a5c65` (SDIO-Blocktransfer mit unausgerichtetem Puffer), `e09a35de9c` (STM32-Stepper-Timerperioden). Build `pio run -e chitu_f103` erfolgreich (14:22), Flash 262.380 Bytes, neues `update.cbd` SHA256 `5061a459...d042223`; noch nicht geflasht/gepusht.
11. Diese Handoff-Dokumentation auf den aktuellen Stand gebracht.

## 16.6 Offene TODOs (priorisiert)

**Sofort, ohne Bewegung/Heizen (nur lesend / Handauslösung):**

- [x] X-Min- und Y-Min-Endstops per Hand auslösen und mit `M119` prüfen: jeweils `open` -> `TRIGGERED` -> `open` (Abschnitt 17).
- [x] Z-Probe (`LEVEL`/PG9) im Stillstand testen: Metall am Sensor `z_min: TRIGGERED`, entfernt `z_min: open` (Abschnitt 17).
- [x] Runout-Sensor mit und ohne Filament prüfen: ohne Filament `filament: open`, mit Filament `filament: TRIGGERED` (Abschnitt 17).
- [x] SD-Kartenzugriff auf Marlin-Seite testen: `M21` (`SD card ok`) und `M20` (leere Dateiliste) erfolgreich (Abschnitt 18.1); Datei-Lesen noch nicht getestet, da Karte leer.
- [ ] Genaue Chitu-Bootloader-Version und SWD-/ST-Link-Zugang klären; Schreib-/Restore-Weg über System-Bootloader testen (nur mit Freigabe).

**Danach vorsichtig mit Bewegung (jeweils einzeln freigeben):**

- [x] Kurze, langsame Bewegungen X/Y/Z (5–10 mm bei niedrigem Feedrate) geprüft (Abschnitt 18.2).
- [x] CoreXY-Achsrichtung und Motorzuordnung geprüft (+/-X, +/-Y, +/-Z bestätigt; Abschnitt 18.2); `INVERT_*_DIR` unverändert.
- [ ] Extruder-Steps 186 und Retract-Verhalten prüfen; nicht mit Pro-Wert 764 überschreiben.
- [ ] Mechanische Z-Höhe und sichere Homing-Höhe für `Z_MAX_POS 380` prüfen.
- [x] X/Y-Homing und Z-Homing mit bestätigter Probe (`G28 X Y`, `G28 Z`) erfolgreich (Abschnitte 18.3/18.5); ABL/Mesh (`G29`) und Bettleveling noch offen.
- [x] Hotend-Heiztest bis 60 °C mit plausiblen Thermistorwerten und Thermal Protection ohne Fehler (Abschnitt 18.7); **starkes Überschwingen** → PID-Tuning (`M303`) als TODO aufgenommen.
- [x] Bett-Heiztest bis 40 °C mit plausiblen Thermistorwerten und Thermal Protection ohne Fehler erfolgreich (Maximum ca. 40,9 °C, Abschnitt 18.9); Relais über OctoPrint freigeschaltet.
- [x] Hotend-Auto-Lüfter geprüft: oberhalb 50 °C an, darunter aus (vom Nutzer bestätigt, Abschnitt 18.7).
- [ ] Bauteillüfter (`M106 S255`/`M107`) am Gerät bestätigen (Test ausgeführt, Beobachtung ausstehend).
- [ ] EEPROM-Schreiben/Kalibrierung erst nach stabiler Funktion; keine `M500`/`M502` ohne Freigabe.
- [x] PID-Tuning (`M303 E0 S230 C5 U1`) bei 230 °C durchgeführt (Abschnitt 18.10); Werte in `Configuration.h` übernommen und Fix-Build neu erstellt, Flash noch offen.

**Firmware/Repo:**

- [ ] Fix-Sammlung (`bc77fba7f9`, `4a20d485f0`, `d8318a5c65`, `e09a35de9c`) nach ausdrücklicher Freigabe per SD flashen (Artefakt SHA256 `5061a459...d042223`) und danach Keypad/Slider-Verhalten, SD-Kartenzugriff und Bewegungsrichtung/-geschwindigkeit am Gerät verifizieren.
- [ ] Commits `bc77fba7f9`, `4a20d485f0`, `d8318a5c65`, `e09a35de9c` und Doku-Commit nach `origin/tronxy-x5sa-v6` pushen.
- [ ] Weitere Auffälligkeiten/Firmware-Fehler sammeln und gezielt beheben; Änderungen klein halten, jeweils bauen und `git diff` prüfen.

**Stand 31.12.2026 abends: Marlin 2.1.3 ist per SD erfolgreich geflasht und läuft. Seit dem Flash wurden keine Bewegungen, kein Homing/Probing, kein Heizen und keine EEPROM-Schreibbefehle ausgeführt. Die Fix-Sammlung (`bc77fba7f9`, `4a20d485f0`, `d8318a5c65`, `e09a35de9c`) ist lokal gebaut, aber weder geflasht noch gepusht.**

---

# 17. Sensorprüfung am Gerät (31.12.2026)

Nur lesende Abfragen per USB-Seriell (`/dev/ttyUSB0`, 115200 Baud), keine Bewegungen/Heizungen. Gemeinsame schrittweise Prüfung mit dem Nutzer; Ausgangslage laut Nutzer: kein Endstop ausgelöst, Bett wird vom induktiven Sensor aktuell nicht erkannt, Filament ist in der Zuführung und der Sensor soll „Filament vorhanden“ melden.

## 17.1 Ausgangszustand (vor Sensorauslösung)

`M119`:

```text
Reporting endstop status
x_min: open
y_min: open
z_min: open
filament: TRIGGERED
ok
```

`M105`:

```text
T:20.67 /0.00 B:21.59 /0.00 @:0 B@:0
```

Bewertung:

- `x_min: open`, `y_min: open`: X-/Y-Min-Endstops aktuell nicht ausgelöst – plausibel.
- `z_min: open`: Da `Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN` aktiv ist, wird hier der gemeinsame PG9-Eingang (LEVEL/Probe bzw. Z-Min) angezeigt. Nicht ausgelöst = kein Bett/Signal erkannt – plausibel.
- `filament: TRIGGERED`: In Marlin bedeutet `TRIGGERED` bei der Runout-Abfrage **Filament vorhanden** (`print_es_state(!FILAMENT_IS_OUT())`). Kein Filament würde `open` anzeigen. Passt zur Beschreibung des Nutzers.

## 17.2 Prüfprotokoll (wird schrittweise ergänzt)

| Sensor | Pin/Logik | Aktion | Erwartet | Beobachtet | Status |
|---|---|---|---|---|---|
| X-Min-Endstop | X_MIN, Hit-State LOW | Druckkopf per Hand ganz nach links gefahren, danach wieder etwas nach rechts | `open` -> `TRIGGERED` -> `open` | links: `x_min: TRIGGERED`; zurück: `x_min: open`; Y/Z/Runout unverändert | **OK** |
| Y-Min-Endstop | Y_MIN, Hit-State LOW | Druckkopf per Hand bis Y-Min-Endstop gefahren, danach wieder etwas weg | `open` -> `TRIGGERED` -> `open` | am Endstop: `y_min: TRIGGERED`; zurück: `y_min: open`; X/Z/Runout unverändert | **OK** |
| Z-Min/Probe (PG9, LEVEL) | Z_MIN/Z_PROBE, Hit-State LOW | Metall berührungslos vor induktiven Sensor gehalten, danach entfernt | `open` -> `TRIGGERED` bei Metall -> `open` | mit Metall: `z_min: TRIGGERED`; entfernt: `z_min: open`; X/Y/Runout unverändert | **OK** |
| Runout-Sensor | FIL_RUNOUT, `FIL_RUNOUT_STATE HIGH` | Filament aus Sensor gezogen, danach wieder eingeführt | mit Filament `TRIGGERED`, ohne Filament `open` | ohne Filament: `filament: open`; wieder eingelegt: `filament: TRIGGERED`; X/Y/Z unverändert | **OK** |

**Ergebnis Abschnitt 17:** Alle vier geprüften Sensoren (X-Min, Y-Min, Z-Probe/Z-Min auf PG9, Runout) reagieren im Stillstand korrekt und kehren nach Entfernen der Auslösung in den Ausgangszustand zurück. Es wurden keine Bewegungen, kein Homing/Probing, kein Heizen und keine EEPROM-Schreibbefehle ausgeführt.

---

# 18. SD-Karten- und Bewegungstests am Gerät (31.12.2026)

Schrittweise Inbetriebnahme nach ausdrücklicher Freigabe des Nutzers, zunächst nur langsame Einzelbewegungen ohne Homing/Probing/Heizen. Stepper waren über `M17` aktiviert, Software-Endstops aktiv, `NO_MOTION_BEFORE_HOMING` nicht gesetzt. Ausgangsposition laut `M114`: `X0 Y0 Z0 E0`.

## 18.1 SD-Kartenzugriff (nur lesend)

- `M21`: `echo:SD card ok` – SD-Karte wird von Marlin erkannt und gemountet.
- `M20`: `Begin file list` / `End file list` – keine Dateien auf der Karte (Karte ist leer, nur die geflashte `update.cbd` war vorher darauf und wurde vom Bootloader verarbeitet).

## 18.2 Bewegungstests

| Test | Befehl | Gemeldete Position (`M114`) | Beobachtung am Gerät | Bewertung |
|---|---|---|---|---|
| X+ | `G91` / `G1 X5 F300` / `G90` | `X:5.00 Y:0.00 Z:0.00` | zu schnell gesehen; wiederholt | – |
| X+ | `G91` / `G1 X10 F120` / `G90` | `X:15.00 Y:0.00 Z:0.00` | Druckkopf fuhr nach rechts, ruhig | **OK** (+X = rechts) |
| Y+ | `G91` / `G1 Y10 F120` / `G90` | `X:15.00 Y:10.00 Z:0.00` | noch nicht eindeutig beobachtet; wiederholt | – |
| Y+ | `G91` / `G1 Y10 F120` / `G90` | `X:15.00 Y:20.00 Z:0.00` | Druckkopf fuhr langsam nach hinten (vom Bediener weg) | **OK** (+Y = hinten) |
| Z+ | `G91` / `G1 Z5 F60` / `G90` | `X:15.00 Y:20.00 Z:5.00` | wiederholt (Beobachtung beim ersten Mal unklar) | – |
| Z+ | `G91` / `G1 Z5 F60` / `G90` | `X:15.00 Y:20.00 Z:10.00` | Druckbett fuhr langsam nach unten | **OK** (+Z = Düse relativ zum Bett nach oben; bei X5SA bewegt sich das Bett in Z nach unten) |
| Z- | `G91` / `G1 Z-5 F60` / `G90` | `X:15.00 Y:20.00 Z:5.00` | Druckbett fuhr langsam nach oben, gleichmäßig | **OK** |
| X- | `G91` / `G1 X-5 F120` / `G90` | `X:10.00 Y:20.00 Z:5.00` | Druckkopf fuhr nach links | **OK** (-X = links) |
| Y- | `G91` / `G1 Y-5 F120` / `G90` | `X:10.00 Y:15.00 Z:5.00` | Druckkopf fuhr nach vorne (Richtung Bediener) | **OK** (-Y = vorne) |

`M119` nach allen Bewegungen: `x_min: open`, `y_min: open`, `z_min: open`, `filament: TRIGGERED` – unverändert.

## 18.3 X/Y-Homing (`G28 X Y`, ohne Z)

- Befehl: `G28 X Y` bei `X10 Y15 Z5` (Z nicht gehomed, Endstops im Stillstand geprüft).
- Marlin hebt vor seitlicher Homing-Bewegung sicherheitshalber Z auf `Z_CLEARANCE_FOR_HOMING` an: Bei `Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN`/`HOMING_Z_WITH_PROBE` und `NOZZLE_TO_PROBE_OFFSET Z = -0.90` wird daraus `10 - (-0.90) = 10.90 mm` (Bett fährt entsprechend um 5,90 mm nach unten). Das ist erwartetes Marlin-Verhalten, kein Fehler.
- `M114` nach Homing: `X:0.00 Y:0.00 Z:10.90 E:0.00 Count A:0 B:0 Z:8720`.
- `M119` nach Homing: `x_min: TRIGGERED`, `y_min: TRIGGERED`, `z_min: open`, `filament: TRIGGERED`. Die X-/Y-Min-Endstops sind ausgelöst, weil die Achsen nach dem Homing am Endstop stehen (kein `HOMING_BACKOFF_POST_MM` konfiguriert); das ist normal.
- Beobachtung des Nutzers: Kopf ist sauber in die XY-Nullposition gefahren; Bettbewegung währenddessen nicht genau beobachtet (Z-Koordinate änderte sich entsprechend der Clearance-Berechnung von 5,00 auf 10,90 mm).
- Nach `G91` / `G1 X5 Y5 F300` / `G90` (Position `X:5.00 Y:5.00 Z:10.90`): `x_min: open`, `y_min: open` – Endstops lösen sich wie erwartet. | **OK** (X/Y-Homing)** |

## 18.4 Probe-Test am Bett (manuell, langsam)

- Ausgangspunkt nach X/Y-Homing: `X165 Y165 Z10.90` (Bettmitte).
- Schrittweises Absenken (Bett nach oben) mit `G91` / `G1 Z-1 F60` bis `Z0.90`: `z_min` blieb `open`.
- Zwischenmessung bei `X165 Y0 Z0.90`: Abstand Düse–Bett laut Nutzer ca. 6 mm; dort liegt die Probe mit Offset `X-35, Y0` jedoch vor der Bettkante (Y=0), daher kein Probe-Signal. Zurück auf `Z0.90` angehoben und nach `X165 Y165` gefahren.
- Dort mit `M211 S0` (Software-Endstops temporär aus) und `G91` / `G1 Z-0.5 F60` in 0,5-mm-Schritten nach unten:
  - `Z0.40` bis `Z-4.60`: `z_min: open`
  - `Z-5.10`: `z_min: TRIGGERED` – **Probe erkennt das Bett**.
- Danach `G90`, `M211 S1` (Software-Endstops wieder aktiv) und `G1 Z0.9 F300` zurück auf sichere Höhe: `X:165.00 Y:165.00 Z:0.90`, `z_min: open`.
- Erkenntnis: Die induktive Probe funktioniert am Bett (nicht nur mit Metalltest), löst aber erst bei sehr geringem Abstand aus; die Bettkante bei `Y=0` wird wegen des Probe-Offsets nicht erfasst. Für Z-Homing ist `Z_SAFE_HOMING` auf `X_CENTER/Y_CENTER` (165/165) aktiv – dort ist die Probe über dem Bett.

## 18.5 Z-Homing (`G28 Z`) mit Probe

- Befehl: `G28 Z` ab `X165 Y165 Z0.90` (Probe am Bett im vorherigen Test bestätigt).
- Ablauf: Marlin hebt auf `Z10.90` an, fährt mit der Probe zum Safe-Homing-Punkt und tastet Z mit Probe (inkl. 2-mm-Bump und langsamem Nachtasten) ab.
- `M114` nach Homing: `X:200.00 Y:165.00 Z:10.00 E:0.00`. `X=200` ist korrekt: Bei `NOZZLE_TO_PROBE_OFFSET X=-35` wird die Düse auf `X_CENTER - (-35) = 200` positioniert, damit die Probe auf `X165 Y165` (Bettmitte) steht.
- `M119` nach Homing: `x_min: open`, `y_min: open`, `z_min: open`, `filament: TRIGGERED` (Probe nach dem Anheben auf `Z10` wieder frei).
- `M105`: `T:20.67 /0.00 B:21.72 /0.00 @:0 B@:0` – Raumtemperatur plausibel.
- Hinweis zur Ausgabe: Die `Count A/B`-Werte in der `G28`-Abschlussmeldung sind physikalische CoreXY-Motorzählungen (A=X+Y, B=X-Y), die `M114`-Counts sind logische Schrittwerte; beide sind konsistent.
- **Ergebnis: Z-Homing mit Probe erfolgreich, X/Y/Z sind gehomed.**

## 18.6 Lüfter- und Heizsituation (wichtig für weitere Tests)

- Board-Verdrahtung Chitu V6: `FAN0_PIN = PG13` (Bauteillüfter F_1, per `M106`/`M107` steuerbar), `FAN2_PIN = PG14` (Extruder-/Hotend-Lüfter F_2), `CONTROLLER_FAN_PIN = PD6` (Board-Lüfter), `E0_AUTO_FAN_PIN = FAN2_PIN`.
- Der Hotend-Lüfter ist als **Auto-Fan** konfiguriert (`EXTRUDER_AUTO_FAN_TEMPERATURE 50`): Er schaltet automatisch ab ca. 50 °C Hotend-Temperatur ein und ist bei Raumtemperatur aus. Er ist nicht direkt per `M106` ansteuerbar (`FAN_COUNT = 1`, nur FAN0/Bauteillüfter).
- `DIRECT_PIN_CONTROL` (`M42`) ist deaktiviert; ein direkter Pintest des Hotend-Lüfters ist mit der aktuellen Firmware nicht möglich, ohne neu zu bauen/flashen.
- **Heizungs-Hardware laut Nutzer:** Ein Raspberry Pi mit OctoPrint steuert zwei Relais, die vor den MOSFETs der Heizungen liegen. Die Heizungen werden erst mit Strom versorgt, wenn OctoPrint die Relais freischaltet. Ohne Freischaltung würde Marlin beim Heizen keinen Temperaturanstieg sehen und in den Thermal-Protection-Fehlermodus gehen. Heiztests daher nur mit freigegebenen Relais und Beobachtung durchführen.

## 18.7 Hotend-Heiztest und Auto-Lüfter (Relais freigeschaltet)

- Relais vom Nutzer über OctoPrint freigeschaltet; danach Hotend-Test mit `M104 S60` (Raumtemperatur ca. 20,8 °C, Bett ca. 21,7 °C).
- Temperaturverlauf: 20,8 °C → nach 7,5 s 24,4 °C → 16,5 s 41,6 °C → 19,5 s 49,6 °C (`@:54`) → 22,5 s 57,4 °C (`@:0`) → 25,5 s 63,7 °C → Maximum ca. 71,8 °C nach `M104 S0`.
- **Deutliches Überschwingen** auf ca. 71,8 °C bei Ziel 60 °C (PID `17.48/1.07/71.14` aus Original-M503). Keine Thermal-Protection-Fehlermeldung; Heizung ging bei `@:0` aus und Temperatur fiel danach ab.
- Abkühlung: Bis ca. 49,4 °C relativ schnell (ca. 1 °C pro 3,5 s), unterhalb von ca. 49–50 °C deutlich langsamer (ca. 0,09 °C/s) – konsistent mit dem Auto-Lüfter, der bei ca. 50 °C abschaltet.
- **Vom Nutzer bestätigt:** Hotend-Lüfter läuft oberhalb 50 °C und ist darunter aus.
- **Erledigt:** PID-Tuning bei 230 °C durchgeführt (Abschnitt 18.10); `M500`/EEPROM-Speichern wurde nicht ausgeführt.

## 18.8 Bauteillüfter-Test

- `M106 S255` für 5 Sekunden, danach `M107`.
- Vom Nutzer bestätigt: Bauteillüfter ging an und wieder aus – **OK**.

## 18.9 Bett-Heiztest (Relais freigeschaltet)

- Ausgangszustand: `T:33.51 /0.00` (Hotend kühlte noch vom vorherigen Test ab), `B:21.89 /0.00`.
- Befehl: `M140 S40`.
- Temperaturverlauf Bett: 21,9 °C → 22,2 °C (6,8 s, `B@:127`) → 25,0 °C (17,0 s) → 30,6 °C (37,4 s) → 36,2 °C (57,8 s) → 39,5 °C (71,4 s) → 40,3 °C (74,8 s). Danach `M140 S0`.
- Maximum nach dem Abschalten: ca. 40,9 °C; kein Thermal-Protection-Fehler. Das Überschwingen ist beim Bett gering (ca. 0,9 °C über Ziel).
- Hotend blieb währenddessen aus (`T` fiel von 33,5 °C auf ca. 31,2 °C).
- **Ergebnis: Bett-Heizung und Bett-Thermistor funktionieren, Thermal Protection ohne Fehler.**

## 18.10 Hotend-PID-Autotune (PET-G-Arbeitspunkt 230 °C)

- Relais über OctoPrint freigeschaltet; Befehl: `M303 E0 S230 C5 U1`.
- 5 Zyklen, Dauer ca. 286 s, maximale Temperatur ca. **236,2 °C**, keine Thermal-Protection-Fehler.
- Autotune-Zwischenergebnisse:
  - Zyklus 3: `Ku 27.50 Tu 33.44` → `Kp 16.50 Ki 0.99 Kd 68.96`
  - Zyklus 4: `Ku 30.21 Tu 31.68` → `Kp 18.13 Ki 1.14 Kd 71.78`
  - Zyklus 5: `Ku 28.35 Tu 32.16` → `Kp 17.01 Ki 1.06 Kd 68.38`
- **Ergebnis:** `#define DEFAULT_KP 17.01`, `#define DEFAULT_KI 1.06`, `#define DEFAULT_KD 68.38`.
- `U1` hat die Werte nur **im RAM** übernommen (`updatePID()`), **kein** EEPROM-Schreiben (`M500` wurde nicht ausgeführt). Nach Neustart gelten die im aktuell geflashten Build kompilierten Werte (17.48/1.07/71.14); die neuen Werte sind in `Configuration.h` eingetragen, aber noch nicht geflasht.
- Vergleich: Die Autotune-Werte liegen sehr nahe an den Originalwerten (17.48/1.07/71.14). Das starke Überschwingen im 60-°C-Test ist daher vermutlich eher dem niedrigen Temperaturbereich geschuldet.

### 18.10.1 Verifikation der neuen PID-Werte bei 230 °C

- Abkühlen bis ca. 99,6 °C, dann `M104 S230` mit den per `U1` im RAM aktiven Werten (`M503`: `M301 P17.01 I1.06 D68.38`).
- Aufheizdauer von ca. 99,6 °C auf 229 °C: ca. 85 s.
- **Maximum: 230,56 °C** (Überschwingen nur ca. **+0,56 °C**), danach 20 s stabil innerhalb ±1 °C um 230 °C (Werte ca. 229,0–230,5 °C, Heizleistung `@:45`–`@:84`).
- Danach `M104 S0`; keine Fehler/Thermal-Protection-Meldungen.
- **Ergebnis: Neuer PID-Satz 17.01 / 1.06 / 68.38 regelt bei 230 °C sehr gut.** Werte wurden in `Configuration.h` als Defaults eingetragen; Firmware-Neubau und Flash stehen noch aus. Kein `M500`/EEPROM-Schreiben.
- Neubau mit Fix-Sammlung + neuen PID-Defaults erfolgreich: RAM 52.916/65.536 B, Flash 262.380/489.472 B; `.pio/build/chitu_f103/update.cbd` 268.300 Bytes, SHA256 `ff5a56b3fd8dce70087c5b40e8a235955befff75a0fa3da00c54c535444b17e3`. **Noch nicht geflasht und nicht gepusht.**

## 18.11 Bed-Leveling: Analyse, PET-G-Temperatur und optimiertes Makro (noch nicht ausgeführt)

- **Wichtig – EEPROM:** In Marlin 2.1.3 ruft `G29` am Ende automatisch `settings.save()` auf (`Marlin/src/gcode/bedlevel/abl/G29.cpp`, Zeile 1057). Ein erfolgreiches `G29` schreibt damit **auch ohne `M500`** das Mesh und alle aktuellen RAM-Einstellungen (inkl. der per `M303 U1` aktiven PID-Werte) ins EEPROM. `G30` und `M48` schreiben nicht ins EEPROM. `G29` in der aktuellen Firmware daher nur nach ausdrücklicher Freigabe für den EEPROM-Schreibvorgang ausführen.
- **Aktiv:** `AUTO_BED_LEVELING_BILINEAR`, `GRID_MAX_POINTS_X/Y = 4` (16 Punkte), `PROBING_MARGIN = 50`, `NOZZLE_TO_PROBE_OFFSET = {-35, 0, -0.90}`, `ENABLE_LEVELING_FADE_HEIGHT` mit 10 mm, `RESTORE_LEVELING_AFTER_G28`.
- **Aktueller Probebereich:** Probe-X/Y jeweils 50–280 mm (230 × 230 mm), Rasterabstand ca. 76,7 mm; 50 mm Rand bleiben unvermessener Bereich. Höhere Auflösung (z. B. 5×5) und kleinerer Rand (z. B. 25–30 mm) wären sinnvolle Config-Verbesserungen für einen späteren Build/Flash, vorher mechanische Kollisionsfreiheit prüfen.
- **Methoden:** 3-Punkt/Linear nur Ebene; Bilinear ist für den rechteckigen X5SA-Bettdruck die passende Standardmethode; UBL bietet mehr (10×10, Mesh-Speicherplätze, Editieren), ist aber komplexer und für den Einstieg nicht nötig; MESH_BED_LEVELING ist manuell ohne Probe.
- **PET-G-Betttemperatur:** üblich 75–80 °C; für die erste Schicht/Mesh-Kalibrierung **80 °C** empfohlen (danach ggf. 75–80 °C je nach Hersteller/Filament). Nach `M190 S80` zusätzlich 3–5 min Wärmesoak, dann bei heißem Bett `G28` und `G29`; Hotend beim Probing aus lassen.
- **Makro-Verbesserungen:** Bett zuerst heizen/soaken, dann `G28`; `M420 S0` ist vor `G29` unnötig (`G29` deaktiviert Leveling selbst); `G29 T` ist im Bilinear-Modus wirkungslos (Mesh-Report kommt ohnehin); `M500` ist in 2.1.3 redundant, weil `G29` selbst speichert; `M140 S0` nur in einem reinen Kalibrier-Makro, nicht im Druckstart.

## 18.12 M48-Wiederholbarkeit und G30-Einzelprobe (ohne EEPROM-Schreiben)

- Der Drucker war vor diesen Tests neu gestartet: `M114` `X0 Y0 Z0`, `M503` `M301 P17.48 I1.07 D71.14` und `M420 S0 Z10.00` → die per `M303 U1` nur im RAM gesetzten PID-Werte waren erwartungsgemäß weg; kein EEPROM-Schreiben erfolgt.
- Achsen neu gehomed: `G28 X Y`, danach `G28 Z` → `M114` `X:200.00 Y:165.00 Z:10.00`, `M119` `x_min/y_min/z_min: open`, `filament: TRIGGERED`.
- **`M48 P10 V1`** (10 Messungen am Bettzentrum, Probe kalt, Bett kalt):
  - `Mean: -0.007500`, `Min: -0.010`, `Max: -0.005`, `Range: 0.005`, `Standard Deviation: 0.001854`.
  - Endposition `X:200.00 Y:165.00 Z:5.90`.
  - **Ergebnis: sehr gute Probe-Wiederholbarkeit** (Standardabweichung ca. 1,85 µm, Spannweite 5 µm).
- **`G30 X165 Y165`** (Einzelprobe am Bettzentrum):
  - Ausgabe: `Bed X:165.00 Y:165.00 Z:-0.006`; Endposition `X:165.00 Y:165.00 Z:0.89` (Probe noch ausgelöst, `z_min: TRIGGERED`).
  - Danach mit `G1 Z10 F300` sicher auf `Z:10.00` angehoben; `M119` `z_min: open`, `x_min/y_min: open`.
- **`M48` und `G30` schreiben nicht ins EEPROM** (im Gegensatz zu `G29`, das automatisch `settings.save()` aufruft). Es wurden keine EEPROM-Schreibbefehle ausgeführt; das Mesh ist weiterhin ungültig (`M420 V` → `Invalid mesh`, Leveling OFF).

## 18.13 Flash des Fix-/PID-Builds, Bett 80 °C und G29-Mesh

- **Flash:** `.pio/build/chitu_f103/update.cbd` neu gebaut aus dem aktuellen Quellstand (Arbeitsbaum clean, Commit `179c14d36f` + Doku-Commits): RAM 52.916/65.536 B, Flash 262.380/489.472 B, Datei 268.300 Bytes, SHA256 `2290dc79f42b88009048653148fe7564b167a0f77bb262a824c68aec4c141102`. Auf die FAT32-SD-Karte kopiert (SHA auf Karte verifiziert), Karte sauber ausgehängt und vom Nutzer per Einschalten geflasht. `M115` danach: `Marlin 2.1.3 (Jan  1 2027 08:53:55)`, Board/Kinematik unverändert.
- **EEPROM-Überraschung:** `M503 S0` direkt nach dem Flash zeigte weiterhin `M301 P17.48 I1.07 D71.14`. Die neuen Config-Defaults `17.01/1.06/68.38` werden also von gültigen EEPROM-Settings (gleiche EEPROM-Version V91, beim ersten Start automatisch gespeichert) überschrieben. Kein Fehler im Build.
- **RAM-Korrektur:** `M301 P17.01 I1.06 D68.38` gesendet (nur RAM, kein EEPROM); `M503 S0` bestätigte `M301 P17.01 I1.06 D68.38`, `M851 X-35.00 Y0.00 Z-0.90`, `M420 S0 Z10.00`.
- **Bett-Aufheiztest auf 80 °C (PET-G):** Relais über OctoPrint freigeschaltet. Start `T:18.69 B:19.61`. `M104 S0`, `M140 S80`, Heizung mit `B@:127` durchgehend. Verlauf: 22,93 °C (21 s) → 35,05 °C (64 s) → 47,75 °C (121 s) → 60,75 °C (192 s) → 71,08 °C (263 s) → 76,35 °C (305 s); dann `M190 S80`, das bei `B:78.20` (innerhalb Hysterese) nach 13,8 s abschloss. Anschließend `G4 S180` Wärmesoak: danach `B:80.23 /80.00`, Hotend `T:25.50 /0.00`. Während G28/G29 lag das Bett stabil bei ca. 79,8–80,3 °C, kein Thermal-Protection-Fehler, Hotend blieb aus.
- **G28 bei heißem Bett:** Erfolgreich in 24,5 s; Endposition `X:200.00 Y:165.00 Z:10.00`, `M119` `x_min/y_min/z_min: open`, `filament: TRIGGERED`.
- **`G29 V1` (Bilinear 4×4, 16 Punkte, Dauer ca. 82 s):** Endposition `X:165.00 Y:165.00 Z:6.02`. Mesh-Ausgabe:
  ```
  Bilinear Leveling Grid:
  0      1      2      3
  0 +0.112 +0.202 +0.101 -0.043
  1 +0.115 -0.020 -0.040 -0.002
  2 +0.009 -0.002 -0.021 -0.017
  3 -0.310 -0.190 -0.220 -0.306
  ```
  `echo:Settings Stored (659 bytes; crc 59456)` → `G29` hat Mesh und aktuelle RAM-Settings (inkl. neuer PID-Werte) automatisch im EEPROM gespeichert.
- **Verifikation:** `M503 S0` zeigt `M420 S1 Z10.00 ; Leveling ON` und `M301 P17.01 I1.06 D68.38`; `M420 V` zeigt das Mesh, `Bed Leveling ON`, `Fade Height 10.00`. `M119` nach G29: alle Endstops open, Filament TRIGGERED.
- **Bewertung des Messbereichs:** 4×4 mit `PROBING_MARGIN 50` vermisst nur Probe-X/Y = 50–280 mm (Düse X = 85–315 mm). Die Werte liegen zwischen **−0,310 mm** (X50/Y280) und **+0,202 mm** (X126,67/Y50), Spanne ca. **0,512 mm**; die hintere Reihe (Y280) liegt durchgehend ca. 0,2–0,3 mm tiefer als die übrigen Punkte. Bilinear kann das im Messbereich ausgleichen; die äußeren 50 mm bleiben unvermessener Rand. Ein 5×5-Mesh mit kleinerem Rand (z. B. Margin 35; Probe-X max. 295 mm wegen Düse max. 330 und Offset X−35) wäre die nächste Verbesserung für einen neuen Build, vorher Kollisionsfreiheit an den Rändern prüfen.
- **Abschluss:** `M140 S0` (Bett kühlt ab), `G1 Z10 F300`; Endzustand `X:165.00 Y:165.00 Z:10.00`, `M119` alle Endstops open, `filament: TRIGGERED`, Hotend aus. **Hinweis:** Nach G29 ist das Bett-Mesh für 80 °C gültig; nach einem Neustart sollte per `M503`/`M420 V` bestätigt werden, dass EEPROM-PID und Mesh geladen werden.

## 18.14 Verifikation nach Neustart

- Nach Power-Cycle und erneutem Verbinden mit `/dev/ttyUSB0`: `M115` Build `Jan 1 2027 08:53:55` unverändert.
- **PID dauerhaft gespeichert:** `M503 S0` zeigt `M301 P17.01 I1.06 D68.38` und `M92 X160 Y160 Z800 E186`; `M851 X-35.00 Y0.00 Z-0.90`.
- **Mesh dauerhaft gespeichert:** `M420 V` gibt das vollständige 4×4-Grid (identisch zu Abschnitt 18.13) aus.
- **Leveling nach Neustart OFF:** `M503`/`M420 V` zeigen `M420 S0` / `Bed Leveling OFF`, das Mesh ist aber gültig. Ursache im Code: `settings.cpp` speichert `planner_leveling_active` nur für UBL; für Bilinear wird `false` geschrieben (`TERN(AUTO_BED_LEVELING_UBL, planner.leveling_active, false)`), und `RESTORE_LEVELING_AFTER_G28` stellt nur den Zustand *vor* dem Homing wieder her (nach Neustart also OFF). **Konsequenz für Skripte:** Nach `G28` ausdrücklich `M420 S1` (z. B. `M420 S1 Z10`) senden bzw. `G28 L1` verwenden, um das Leveling zu aktivieren. Das Druckstart-Makro enthält `M420 S1 Z10` bereits.
- Zustand: `X0 Y0 Z0` (nicht gehomed), `M119` alle Endstops open, `filament: TRIGGERED`, Bett kühlte noch bei ca. 62,7 °C, Heizungen aus.

## 18.15 5×5-Mesh mit Margin 35 mm

- **Config:** `PROBING_MARGIN 50 → 35`, `GRID_MAX_POINTS_X/Y 4 → 5` (Commit `1d594041e2`). Messbereich Probe-X/Y = **35–295 mm**, Rasterabstand 65 mm, 25 Punkte; Düse X = 70–330 mm (Offset X−35), Y = 35–295 mm. Kein Punkt war unerreichbar, der rechte Randpunkt mit Düse X=330 mm funktionierte.
- **Build/Flash:** RAM 52.948/65.536 B, Flash 262.396/489.472 B, `update.cbd` 266.252 Bytes, SHA256 `1f47edc4ecf4c042eca03f9f895bd67141d532c41fa4825fa2d8b9bd76bb3e0c`; per SD geflasht, `M115` Build `Jan 1 2027 09:37:01`. Nach dem Flash war das EEPROM erwartungsgemäß ungültig (`M420 V` → `Invalid mesh`, Leveling OFF), PID stand durch die neuen Defaults aber sofort auf `17.01/1.06/68.38`.
- **Aufheizen 80 °C:** Start `T:26.69 B:36.07` (Bett noch vom vorherigen Test warm); `M140 S80` bis 76,2 °C in 238 s, `M190 S80` bei 78,3 °C, `G4 S180` Wärmesoak → `B:80.15 /80.00`, Hotend aus (`T:29.50`). Während G28/G29 stabil bei ca. 79,7–80,3 °C, kein Thermal-Protection-Fehler.
- **G28:** 24,5 s, `X:200.00 Y:165.00 Z:10.00`, Endstops open.
- **`G29 V1` (5×5, 25 Punkte):** 121,6 s Probing, 123,6 s `Settings Stored (695 bytes; crc 61490)`; Endposition `X:165.00 Y:165.00 Z:6.06`. Grid (Spalten/Zeilen X/Y = 35, 100, 165, 230, 295 mm):
  ```
  Bilinear Leveling Grid:
  0      1      2      3      4
  0 +0.069 +0.186 +0.230 +0.081 -0.082
  1 +0.089 +0.075 +0.007 -0.064 +0.004
  2 +0.106 +0.035 -0.001 -0.004 +0.119
  3 -0.111 -0.080 -0.022 -0.026 +0.005
  4 -0.467 -0.246 -0.226 -0.335 -0.395
  ```
- **Bewertung:** Max **+0,230 mm** (X165/Y35), Min **−0,467 mm** (X35/Y295), Spanne ca. **0,697 mm**. Die hintere Reihe (Y=295) liegt durchgehend ca. 0,23–0,47 mm tiefer, am stärksten in der linken hinteren Ecke; die vordere rechte Ecke (X295/Y35) ist mit −0,082 mm ebenfalls leicht tiefer. Das 5×5-Mesh erfasst den Randbereich nun deutlich besser als das 4×4-Mesh (dort Y280 max. −0,310). Bilinear gleicht das im Messbereich aus; bei Problemen mit der ersten Schicht lohnt ein mechanischer Blick auf Bettauflage/Klammern/Verzug hinten links.
- **Verifikation:** `M420 V` zeigt das 5×5-Grid, `Bed Leveling ON`, `Fade Height 10.00`; `M503 S0` `M420 S1 Z10.00`, `M301 P17.01 I1.06 D68.38`, `M851 X-35 Y0 Z-0.90`; `M119` alle Endstops open, `filament: TRIGGERED`.
- **Abschluss:** `M140 S0`, `G1 Z10 F300`; Endzustand `X:165.00 Y:165.00 Z:10.00`, Bett kühlt bei 80,54 °C ab, Hotend aus. Nach Neustart bleibt das 5×5-Mesh im EEPROM gespeichert; Leveling muss nach `G28` wieder per `M420 S1` aktiviert werden (Abschnitt 18.14).

## 18.16 E-Steps-Kalibrierung (Kalt-Extrusion, Bowden am Extruder entfernt)

- **Aufbau:** Bowdenzüge am Extruder abgenommen, Filament eingefädelt; Kalt-Extrusion per `M302 P1` vorübergehend erlaubt (nur RAM), danach jeweils `M302 P0` und `M82` wiederhergestellt. Kein Heating, kein EEPROM-Schreiben während der Messreihe.
- **Methode:** 5 × 100 mm Soll bei `F60` (1 mm/s) mit `M83`/`G92 E0`/`G1 E100 F60`; `M400` bestätigte jeweils 100,08–100,09 s Laufzeit und `M114` `E:100.00`. Zwischen den Runden Markierung an derselben Referenz.
- **Messwerte (Soll 100 mm):** 99,29 / 99,00 / 98,55 / 98,42 / 98,33 mm → **Mittel 98,718 mm**, Standardabweichung ca. 0,41 mm, Spanne 0,96 mm (leicht abfallende Tendenz, vermutlich Reibung/Filamentzug).
- **Korrektur:** `186 × 100 / 98,718 = 188,42 Steps/mm` (`M92 E188.42`). Kontrollfahrt mit `M92 E188.42`: **99,63 mm** bei Soll 100 mm (−0,37 %, im Rahmen der Streuung) → Wert beibehalten.
- **Dauerhaft gespeichert:** `M500` ausgeführt (Freigabe lag vor): `Settings Stored (695 bytes; crc 4147)`; `M503 S0` danach `M92 X160.00 Y160.00 Z800.00 E188.42`, `M420 S1 Z10.00`, `M301 P17.01 I1.06 D68.38`.
- **Firmware-Default:** `DEFAULT_AXIS_STEPS_PER_UNIT { 160, 160, 800, 188.42 }` in `Configuration.h` eingetragen (Kommentar mit Kalibrierdatum). Neubau erfolgreich: RAM 52.948/65.536 B, Flash 262.396/489.472 B, `update.cbd` 266.252 Bytes, SHA256 `0eaa6fbebb10cc12907f4bed0ac36b011ba7dbb271838fdcb6a49893a484b079`. **Noch nicht geflasht.**
- **Start-G-Code-Script:** lokal in `backups/start_gcode_petg.gcode` abgelegt (Bett 80 °C + 3 min Soak, `G28`, `M420 S1 Z10`, Hotend 230 °C; kein `G29`/`M500`).

### 18.16.1 Flash und Verifikation nach Neustart

- Der Build mit den neuen E-Step-Defaults wurde per SD geflasht (`M115`: `Jan 1 2027 10:41:32`, `update.cbd` SHA256 `0eaa6fbe…b079`).
- Nach Neustart `M503 S0`/`M420 V`/`M119`/`M302` geprüft: `M92 X160.00 Y160.00 Z800.00 E188.42` (aus dem per `M500` gespeicherten EEPROM), `M301 P17.01 I1.06 D68.38`, `M851 X-35.00 Y0.00 Z-0.90`, `M203 X300/Y300/Z5/E25`, `M201 X1500/Y1500/Z100/E5000`, `M204 P1500/R1500/T1500`, `M205 J0.01`, 5×5-Mesh mit allen 25 `G29 W`-Werten identisch vorhanden; `M420 S0`/`Bed Leveling OFF` nach Neustart erwartungsgemäß (Bilinear speichert den aktiven Zustand nicht, `M420 S1` nach `G28` nötig), `Fade Height 10.00`. `M302`: Cold extrudes disabled (min temp 170 °C). Temperaturen ca. 20,8 °C / 21,5 °C, Heizungen aus, Position `X0 Y0 Z0` (nicht gehomed), Endstops open, Filament TRIGGERED.

## 18.17 Z-Offset-Kalibrierung mit Einzelschicht-Proben (PET-G)

- **Ausgangspunkt:** Factory-/Originalwert `M851 Z-0.90` (noch unkalibriert). Bei `M420 S0`, `G28`, Düse auf X165/Y165 und logischem Z=0,50 mm war deutlich Luft unter der Düse (Papier ging locker durch).
- **Papier-Kontaktmessung (alter Offset -0,90):** Z=0,10 / 0,00 / -0,10 → Papier noch frei; Z=-0,15 → Papier hakt ganz leicht. Rechnerisch ergab das zusammen mit der Papierdicke einen neuen Offset von etwa **-1,13 mm**.
- **Versuch mit `M851 Z-1.13` + `G28` + Z=0,10:** Vom Nutzer als zu tief / Düse auf dem Bett wahrgenommen; anschließend manuell am Display auf `M851 Z-1.00` korrigiert (dabei `Babystep Z80` = +0,10 mm im RAM). Das war noch kein belastbarer Endwert.
- **Erstschicht-Test 20×20 mm** (`backups/first_layer_test_20mm_petg.gcode`): PET-G 230 °C / Bett 80 °C, 0,2 mm Lage, 2 Umrandungen + 100 % Füllung, `M420 S1 Z10`; 73 s, keine Fehler. Kein quantitatives Messergebnis dokumentiert.
- **Sweep 1 (5×1 cm, 5 Zonen):** Streifen X=140–190, Y=190–200, Basis `M851 Z-0.85`, Z-Sollwerte 0,200/0,150/0,100/0,050/0,000 (entspricht Offset -0,85/-0,90/-0,95/-1,00/-1,05). Ergebnis des Nutzers: Erst ab Zone 3 (Offset -0,95) überhaupt etwas messbar, und das nicht gut; die Zonen davor hafteten nicht bzw. waren nur lose Fäden.
- **Sweep 2 (6× 2×2 cm):** Y=215–235, X=90–235 (je 20×20 mm, 5 mm Abstand), Basis `M851 Z-1.00`, Z-Sollwerte 0,250/0,200/0,150/0,100/0,050/0,000 → äquivalente Offsets **-0,95 / -1,00 / -1,05 / -1,10 / -1,15 / -1,20 mm**. Zusätzlich Priming-Linie bei X=75, Y=180–240 auf Z=0,100 (entspricht etwa Offset -1,10). Dauer ca. 390 s, keine Fehler, `Babystep Z0` während und nach dem Druck unverändert.
- **Messung mit Mikrometerschraube (Nutzer):**

  | Probe | Offset | Dicke | Optik / Haftung |
  |---|---|---|---|
  | 1 | -0,95 | ca. 0,35 mm | zerfällt in Fäden, nicht intakt |
  | 2 | -1,00 | ca. 0,25 mm | besser, aber zu dick |
  | 3 | -1,05 | ca. 0,23 mm | noch etwas besser, leicht zu dick |
  | 4 | -1,10 | ca. 0,20 mm | **nahezu perfektes Finish** |
  | 5 | -1,15 | ca. 0,17 mm | kleine Fehlstelle (evtl. Filament), etwas dünn |
  | 6 | -1,20 | ca. 0,15 mm | wie Probe 5, zu dünn |

- **Bewertung:** Für eine 0,20-mm-Schicht ist eine Dicke von ca. 0,18–0,22 mm mit geschlossener, leicht gequetschter Fläche ideal. **Probe 4 bei `M851 Z-1.10`** liefert mit ca. 0,20 mm und nahezu perfektem Finish das beste Ergebnis; -1,05 ist zu hoch, -1,15 bereits zu dünn.
- **Aktueller Stand (RAM):** `M851 Z-1.10` wurde nach der Messreihe gesetzt (`M851 X-35.00 Y0.00 Z-1.10`, `M290 R` → `Probe Offset Z-1.10`, `Babystep Z0`). Es wurde **noch kein `G28` danach** ausgeführt; der neue Wert wird erst beim nächsten Homing wirksam. **Kein `M500`/EEPROM-Schreiben** für den Z-Offset; im EEPROM steht weiterhin `M851 Z-0.90`. `Configuration.h` steht noch auf `NOZZLE_TO_PROBE_OFFSET { -35, 0, -0.90 }`.
- **Offen:** Firmware-Flash mit dem neuen Build (separate Freigabe nötig). Testdruck des 10-mm-Würfels mit `M420 S1 Z10` und neuem Offset steht noch aus.

### 18.17.1 EEPROM-Speicherung und Firmware-Build mit Z-Offset -1.10 (noch nicht geflasht)

- **M500 ausgeführt (Freigabe lag vor):** `echo:Settings Stored (695 bytes; crc 35084)` (vorher crc 4147). Anschließend `M851 X-35.00 Y0.00 Z-1.10`, `M290 R` → `Probe Offset Z-1.10` / `Babystep Z0`; `M503 S0` bestätigte `M92 X160.00 Y160.00 Z800.00 E188.42`, `M301 P17.01 I1.06 D68.38`, `M851 X-35.00 Y0.00 Z-1.10`. Keine Achsbewegung und kein Flash.
- **Firmware-Default:** `NOZZLE_TO_PROBE_OFFSET { -35, 0, -1.10 }` in `Marlin/Configuration.h` eingetragen (X/Y weiterhin aus Original-M503, Z am 01.01.2027 kalibriert).
- **Build ohne Upload:** `/home/grigori/.platformio/penv/bin/pio run -e chitu_f103` erfolgreich in 14,72 s; RAM 52.948 / 65.536 B (80,8 %), Flash 262.396 / 489.472 B (53,6 %), Block Count 130. Einzige Warnung wie zuvor: `REINIT_NOISY_LCD is probably not required with your LCD controller model.`
- **Artefakt:** `.pio/build/chitu_f103/update.cbd`, 266.252 Bytes, Stand 01.01.2027 12:45:37, SHA256 `dab09d4e0ee465b72594598b10cd344bdadb419783c21825f66fb92034abe2b0`. **Weder auf die SD-Karte kopiert noch geflasht; kein Upload-Target ausgeführt.**
- **Hinweis:** Das EEPROM behält nach dem Flash (gleiche EEPROM-Version) den gespeicherten Wert `M851 Z-1.10`; der neue Config-Default greift erst bei ungültigem EEPROM oder nach Reset. Vor dem nächsten Druck nach dem Flash `M503 S0` prüfen.

## 18.18 Testwürfel-Druck, Thermal Runaway durch PSU-Control-Idle-Timeout und OctoPrint-API

- **SD-Update mit Z-Offset-Default:** Der Nutzer hat `.pio/build/chitu_f103/update.cbd` (SHA256 `dab09d4e…b0`) per SD geflasht. `M115` bestätigte `Marlin 2.1.3 (Jan 1 2027 12:45:34)`, `M851 X-35.00 Y0.00 Z-1.10`, `M290 R` → Probe Offset Z-1.10 / Babystep Z0.
- **5×5-Bed-Leveling bei 80 °C (neuer Durchlauf):** Relais über OctoPrint freigeschaltet, Bett von 26 °C auf 80 °C in ca. 325 s, 30 s Soak, dann `G28` und `G29` (25/25 Punkte, keine Fehler). Mesh:

  | J\I | 0 (Y35) | 1 (Y100) | 2 (Y165) | 3 (Y230) | 4 (Y295) |
  |---|---|---|---|---|---|
  | 0 | +0,009 | +0,162 | +0,207 | +0,032 | −0,150 |
  | 1 | +0,006 | +0,020 | −0,046 | −0,113 | −0,039 |
  | 2 | +0,044 | +0,000 | −0,056 | −0,051 | +0,064 |
  | 3 | −0,203 | −0,099 | −0,059 | −0,079 | −0,044 |
  | 4 | −0,536 | −0,283 | −0,256 | −0,376 | −0,460 |

  Spannweite ca. 0,744 mm; hintere Kante (Y295) wieder deutlich tiefer, vordere rechte Ecke am höchsten. `G29` speicherte automatisch (`Settings Stored (695 bytes; crc 64805)`), kein manuelles `M500`. Danach `M420 V`, `M851`, `M290 R`, `M503 S0` geprüft; `M851 Z-1.10` und 5×5-Mesh erhalten.
- **Testwürfel-Druck 1 (direktes USB-Streaming am PC):** Während des 3-minütigen Soaks brach die CH340-Verbindung um 13:24:07 ab (Kernel: USB disconnect, Reenumeration als `ttyUSB1`, 24 s später erneut als `ttyUSB0`). Drucker lief weiter (Hotend 229,9 °C, Bett 79,3 °C, Position X165 Y165 Z6,27), `G28`/Druck nicht erreicht. Heizungen und Motoren per Seriell abgeschaltet.
- **Testwürfel-Druck 2 (direktes USB-Streaming, robuster Streamer):** Heizen auf 230/80 °C, 3 min Soak, `G28`, `M420 S1 Z10` erfolgreich; Druck begann bei ca. 324 s. Bei Zeile 652/1539 (ca. 40 %, ~5 min Druckzeit) meldete Marlin `THERMAL RUNAWAY: Bed` und `Error:Printer halted. kill() called!`; M105 danach `T:198.30 /0.00 B:75.71 /0.00`, Position `X10 Y320 Z20`. Kurz danach (13:36:59) verschwand der CH340 vom PC-USB, keine Reenumeration.
- **Ursache geklärt:** Die Heizrelais werden über das OctoPrint-Plugin **PSU Control** geschaltet (`switchingMethod GPIO`, `GPIODevice /dev/gpiochip0`, `onoffGPIOPin 21`, `autoOn false`, `powerOffWhenIdle true`, `idleTimeout 30` Minuten, `turnOffWhenError true`, `turnOnWhenApiUploadPrint false`). Weil der Druck direkt per Seriell am PC gestreamt wurde, sah OctoPrint keinen Druckjob und keine G-Code-Aktivität; nach Ablauf des 30-Minuten-Idle-Timers schaltete PSU Control die Stromversorgung ab. Dadurch fiel die Bettbeheizung aus, Marlin löste nach >20 s unter Zieltemperatur die Bett-Thermal-Protection aus und ging in `kill()`. Das gleichzeitige USB-Verschwinden passt zum Abschalten der Board-Versorgung.
- **Konsequenz:** Ab jetzt läuft die Kommunikation mit dem Drucker **nur noch über OctoPrint** (`http://tronxy.local`, OctoPrint 2.0.3). Kein direktes USB-Streaming vom PC mehr. Druckjobs werden über die OctoPrint-API hochgeladen und gestartet, damit OctoPrint den Jobstatus (`printing`) kennt und PSU Control den Idle-Timer zurücksetzt bzw. nicht abschaltet.
- **OctoPrint-Zugang:** Eigener, nicht-admin Benutzer `opencode` angelegt; Application Key über das gebündelte Application-Keys-Plugin erzeugt (`OpenCode Marlin Agent`) und lokal unter `~/.config/opencode-octoprint/api_key` (Mode 0600, nicht im Git) gespeichert. Kein globaler API-Key verwendet. Verifiziert: `GET /api/version` → OctoPrint 2.0.3; `GET /api/connection` → `/dev/ttyUSB0`, 115200 Baud, `Operational`; `GET /api/printer` → Bett 23,49 °C, Hotend 21,81 °C, Ziele 0; `GET /api/job` → `Operational`, kein Job; `GET /api/plugin/psucontrol` → `isPSUOn: false`. Upload-Ordner `/api/files/local` leer, ca. 11,4 GB frei.
- **Rechte:** Der Application Key hat die Rechte des Benutzers `opencode` (Operators, kein Admin). Lesen von PSU-Status funktioniert; Schalten der PSU über die API erfordert die Plugin-Berechtigung `PLUGIN_PSUCONTROL_CONTROL` (standardmäßig Admin). Daher PSU zunächst manuell über die OctoPrint-Oberfläche einschalten oder die Berechtigung ausdrücklich für `opencode` freigeben.
- **Offen:** Drucker nach dem `kill()` bzw. der PSU-Abschaltung sauber neu starten, PSU über OctoPrint einschalten, Zustand über die API prüfen, Testwürfel-G-Code über OctoPrint hochladen und drucken. Partialdruck vom Bett entfernen. Handoff/Config-Änderungen weiterhin nur mit Freigabe flashen.

### 18.18.1 Erfolgreicher 10-mm-Testwürfel-Druck über die OctoPrint-API

- **Rechte:** Der Nutzer hat dem Benutzer `opencode` die PSU-Control-Berechtigung erteilt. `POST /api/plugin/psucontrol` mit `{"command":"turnPSUOn"}` → `204`, danach `GET /api/plugin/psucontrol` → `isPSUOn: true`.
- **Upload:** `backups/print_test_cube_10mm_petg.gcode` per `POST /api/files/local` (multipart, `select=true`, `print=false`) hochgeladen → `201`, Datei `test_cube_10mm_petg.gcode` (44.168 Bytes) im lokalen OctoPrint-Speicher, `user: opencode`.
- **Start:** `POST /api/job` mit `{"command":"start"}` → `204`; Status danach `Printing`, Ziele Hotend 230 °C / Bett 80 °C, `isPSUOn: true`.
- **Verlauf (API-Monitor, alle 30 s):** Hotend erreichte 229,7 °C nach ca. 123 s; Bett erreichte 80 °C nach ca. 338 s; anschließend Soak/G28/M420 S1 Z10; Druckfortschritt 4,3 % bei ca. 523 s, 47,5 % bei ca. 646 s, 87,9 % bei ca. 769 s; Ende bei ca. 806 s (ca. 13,4 min Gesamtzeit). Während des gesamten Drucks blieb `isPSUOn: true`, keine Fehler, kein Thermal Runaway, Temperaturen stabil bei ca. 230 °C / 80 °C.
- **Endzustand:** `GET /api/job` → `state: Operational`, `completion: 100.0`, `printTime: 806`, `printTimeLeft: 0`; `GET /api/printer` → `Operational`, keine Fehler-Flags, Ziele 0 (Abkühlung: Hotend 227,3 °C, Bett 79,1 °C); `isPSUOn: true` (PSU Control schaltet nach 30 min Idle bzw. unter 50 °C Hotend automatisch ab).
- **Ergebnis:** Der Testwürfel wurde erstmals vollständig und ohne Fehler über OctoPrint gedruckt. Das direkte USB-Streaming am PC ist damit endgültig abgelöst. Offen: optische/maßliche Prüfung des Würfels durch den Nutzer, danach ggf. Anpassung von Fluss/Z-Offset/Retraction; TFT-Keypad- und SDIO-Fixes weiterhin nicht separat verifiziert.

## 18.19 Ökosystem: OctoPrint-CLI und OrcaSlicer-Status

- **OctoPrint-Hilfsskript:** `tools/octoprint_ctl.py` (nur Python-Standardbibliothek, kein API-Key im Repo) liest URL aus `OCTOPRINT_URL` (Default `http://tronxy.local`) und Key aus `OCTOPRINT_API_KEY` oder `~/.config/opencode-octoprint/api_key`. Unterbefehle: `status [--json]`, `psu on|off|status`, `files [--json]`, `upload DATEI [--select] [--print]`, `job start|pause|resume|cancel`, `connection connect|disconnect [--port --baud]`, `command [--allow-eeprom] GCODE...`, `monitor [--interval --timeout]`. Blockiert `M500`, `M502`, `M997*` ohne ausdrückliches `--allow-eeprom`.
- **Getestet:** `status` (OctoPrint 2.0.3, PSU OFF, Connection Offline nach Idle-Auto-Off), `psu status`, `files` (Testwürfel-G-Code vorhanden), `command M500` wird lokal abgelehnt. Nach dem automatischen PSU-Abschalten durch PSU Control ist der Drucker offline (`/api/printer` → HTTP 409, `/api/connection` → `Offline after error: Too many consecutive timeouts`); `status` behandelt das jetzt ohne Abbruch. Beim nächsten Druck zuerst `psu on`, dann ggf. `connection connect` (PSU Control hat `connectOnPowerOn: false`) und anschließend `status` prüfen.
- **OrcaSlicer:** Flatpak OrcaSlicer 2.5.5 läuft; MCP-Plugin 0.2.6 ist verbunden, aber es ist der Stock-Plugin-Backend (Capabilities: status, config, objects, preset_select/read, project_read, slice_read). Aktive Presets: `Default Printer`, `Default Setting`, `Default Filament`; keine Tronxy-/User-Presets vorhanden, User-Ordner (`user/default/{machine,process,filament}`) leer, keine Druckerverbindung konfiguriert. Das Plugin kann keine Modelle laden, nicht slicen und keine Presets speichern; dafür wäre der OrcaSlicer-MCP-Build nötig. `result.json` im Repo-Wurzelverzeichnis ist ein transientes Plugin-Ausgabefile und lokal in `.git/info/exclude` ausgenommen.
- **Nächste Ökosystem-Aufgaben:** (1) OrcaSlicer-Druckerprofil Tronxy X5SA (330×330×380, CoreXY, Marlin, 0,4-mm-Düse, Bett 80 °C, Start-/End-G-Code mit `G28` und `M420 S1 Z10`) sowie PET-G-/Print-Preset anlegen/importieren; (2) OctoPrint-Druckerprofil von `_default` auf Tronxy X5SA umstellen (benötigt ggf. Admin-/Settings-Schreibrechte); (3) optional G-Code-Antworten aus dem OctoPrint-Terminal per SockJS/WebSocket auslesen, damit `M115`/`M503`/`M851` auch über die API sichtbar werden; (4) ggf. einen eigenen OctoPrint-MCP-Wrapper bereitstellen.

## 18.20 Ökosystem: OctoPrint-Terminal-Capture und Profil-/Rechte-Status

- **CLI erweitert:** `tools/octoprint_ctl.py` hat jetzt `profile` (Druckerprofile anzeigen), `connection connect --profile <id>` und `command --capture [--capture-timeout N]`. Die Capture-Funktion nutzt `POST /api/login {"passive":true}` für die Session und eine minimale WebSocket-Verbindung zu `/sockjs/websocket` (Auth + Subscribe auf `state.logs`/`messages`); gesendet wird weiterhin per `POST /api/printer/command`. Antwortzeilen erscheinen als `>>> Befehl` / `<<< Antwort`.
- **Erfolgreich getestet (nur lesende Befehle, kein Bewegen/Heizen):** `M115` über OctoPrint → `Marlin 2.1.3 (Jan 1 2027 12:45:34)`, `MACHINE_TYPE:Tronxy X5SA`, `KINEMATICS:COREXYCartesian`; `M851` → `M851 X-35.00 Y0.00 Z-1.10`; `M290 R` → `Probe Offset Z-1.10` / `Babystep Z0`; `M420` → `Bed Leveling ON`, `Fade Height 10.00`. Zu diesem Zeitpunkt `PSU Control isPSUOn: false`, aber serielle Verbindung `Operational` (`/dev/ttyUSB0` @ 115200); Temperaturen kühlten bei ca. 31,5 °C / 39,5 °C ab.
- **OctoPrint-Rechte des Application Keys:** `POST /api/login` (passiv) meldet Benutzer `opencode`, Gruppe `["users"]`, explizite Berechtigung `["PLUGIN_PSUCONTROL_CONTROL"]`; Rollen umfassen u. a. `settings_read`, `connection`, `control`, `print`, `files_*`, aber **nicht** `SETTINGS`/Admin. `POST /api/printerprofiles` → **403 Forbidden**; Änderungen an Druckerprofil und PSU-Control-Einstellungen sind mit diesem Key derzeit nicht möglich.
- **Aktuelles OctoPrint-Druckerprofil:** nur `_default` („Default“, Generic RepRap Printer, 200×200×200 mm, Origin lowerleft, heatedBed true, current+default). Zielprofil `tronxy_x5sa`: Name „Tronxy X5SA“, Modell „Tronxy X5SA (Chitu V6 / Marlin 2.1.3)“, 330×330×380 mm, Origin lowerleft, heatedBed true, heatedChamber false, Achsen x/y 6000 mm/min, z 200 mm/min, e 300 mm/min, Extruder 1, Düse 0,4 mm, Offset (0,0).
- **PSU-Control-Istwerte (OctoPrint 2.0.3):** `autoOn false`, `powerOffWhenIdle true`, `idleTimeout 30` min, `turnOffWhenError true`, `turnOnWhenApiUploadPrint false`, `connectOnPowerOn false`, `disconnectOnPowerOff false`, `switchingMethod GPIO`, `onoffGPIOPin 21`, `GPIODevice /dev/gpiochip0`, `sensingMethod INTERNAL`, `idleTimeoutWaitTemp 50`, `idleIgnoreCommands M105`. Sinnvolle Anpassung für den API-Betrieb: `connectOnPowerOn true` und `disconnectOnPowerOff true` (sauberer Verbindungsauf-/-abbau beim PSU-Schalten); `autoOn false`, `powerOffWhenIdle true`, `idleTimeout 30`, `turnOffWhenError true` beibehalten.
- **Offen:** Entweder dem Benutzer `opencode` vorübergehend `SETTINGS`/Admin-Rechte geben, damit Profil und PSU-Einstellungen per API gesetzt werden können, oder die Änderungen in der OctoPrint-UI vornehmen (Druckerprofil anlegen, PSU Control `connectOnPowerOn`/`disconnectOnPowerOff` aktivieren, Profil als aktuell/default setzen). Danach mit `tools/octoprint_ctl.py profile` prüfen und die Verbindung mit `connection connect --profile tronxy_x5sa` aufbauen.

### 18.20.1 OctoPrint-Konfiguration abgeschlossen (Admin-Rechte erteilt)

- **Rechte:** Der Nutzer hat `opencode` in die Gruppe `admins` aufgenommen (Gruppen danach `["users", "admins"]`). Damit funktionieren Profil- und Settings-Änderungen per API.
- **Druckerprofil angelegt:** `POST /api/printerprofiles` mit `id: tronxy_x5sa`, Name `Tronxy X5SA`, Modell `Tronxy X5SA (Chitu V6 / Marlin 2.1.3)`, 330×330×380 mm, Origin lowerleft, heatedBed true, heatedChamber false, Achsen X/Y 6000, Z 200, E 300 mm/min, Düse 0,4 mm, 1 Extruder, Offset (0,0), `basedOn _default`. Anschließend `PATCH /api/printerprofiles/tronxy_x5sa` mit `default: true`; danach ist `_default` nicht mehr default, `tronxy_x5sa` ist `current` und `default`.
- **Verbindung umgestellt:** `connection disconnect`, dann `connection connect --profile tronxy_x5sa` → `/dev/ttyUSB0` @ 115200, `printerProfile: tronxy_x5sa`, Status `Operational`; `printerProfilePreference` in `/api/connection` ist `tronxy_x5sa`.
- **PSU Control angepasst:** Per `POST /api/settings` partiell `plugins.psucontrol.connectOnPowerOn: true` und `disconnectOnPowerOff: true` gesetzt; alle anderen PSU-Control-Werte unverändert (`autoOn false`, `powerOffWhenIdle true`, `idleTimeout 30`, `turnOffWhenError true`, `turnOnWhenApiUploadPrint false`, GPIO-Pin 21). Vorherige Plugin-Einstellungen lokal gesichert unter `/tmp/opencode/psucontrol_backup.json` (temporär).
- **Zusatz:** OctoPrint-Temperaturprofil `PET-G` (Extruder 230 °C, Bett 80 °C, Chamber 0) zu den vorhandenen ABS/PLA-Profilen hinzugefügt.
- **PSU-/Verbindungszyklus verifiziert (ohne Heizen/Bewegen):** `psu on` → `isPSUOn true`, Verbindung `Operational`; `psu off` → sauberes `Offline` ohne Fehler/Timeouts; erneutes `psu on` → automatischer Reconnect (`connectOnPowerOn`) und `Operational`; `psu off` → wieder sauber `Offline`. Temperaturen beim Test ca. 28,8 °C / 35,8 °C, Ziele 0. Aktueller Endzustand: **PSU OFF**, Verbindung `Offline`, keine Fehler.
- **Damit ist der OctoPrint-Teil abgeschlossen.** Als Nächstes kann der Slicer (OrcaSlicer) folgen; das Filament trocknet weiterhin über Nacht.

## 18.21 OrcaSlicer-Benutzerprofile für den Tronxy X5SA

- **Angelegte Profile (Version 2.5.5, im Repo unter `profiles/orcaslicer/` sowie installiert unter `~/.var/app/com.orcaslicer.OrcaSlicer/config/OrcaSlicer/user/default/{machine,filament,process}/`):**
  - **Drucker `Tronxy X5SA 0.4 nozzle`** (Root-Preset, basierend auf den Werten von `MyMarlin 0.4 nozzle`/`fdm_machine_common`, ohne `inherits`): **Bowden-Extruder** (`extruder_type Bowden`, `printer_extruder_variant` Bowden Standard/High Flow/Extra High Flow), `printable_area` 330×330 mm, `printable_height` 380 mm, Origin lowerleft; Düse 0,4 mm; Achslimits aus Marlin: Speed X/Y 300, Z 5, E 25 mm/s; Acceleration X/Y 1500, Z 100, E 5000, Extruding/Retracting/Travel 1500 mm/s²; Junction Deviation 0.01; Retraction 4 mm bei 25 mm/s (Retract/Unretract), Retract bei Layerwechsel, kein Z-Hop/Wipe. Start-G-Code mit dynamischen Temperaturen, 3 min Bett-Soak, `G28`, `M420 S1 Z10`, `M109`; End-G-Code mit Retract, Z-Lift, Heizungen/Lüfter/Motoren aus. `default_filament_profile` und `default_print_profile` auf die eigenen Presets gesetzt.
  - **Filament `Tronxy PET-G`** (erbt von `Generic PETG @System`): Düsentemperatur 230 °C (Initial und Folge), Bett 80 °C; kompatibel mit `Tronxy X5SA 0.4 nozzle`.
  - **Prozess `0.20mm Standard @Tronxy X5SA`** (erbt von `0.20mm Standard @MyMarlin`): 0,20 mm Schicht, 0,4/0,45-mm-Linien, 3 Wände, 3 Boden-/4 Deckschichten, 15 % Crosshatch-Infill, 3 Skirt-Runden mit 5 mm Abstand, kein Prime Tower; konservative Geschwindigkeiten (Initial 30, Initial-Infill 40, Außenwand 40, Innenwand 50, Solid/Infill/Gap 50, Deckschicht 35, Travel 150 mm/s); Beschleunigungen geerbt (Default/Travel 1000, Initial 500 mm/s²) und damit innerhalb der Firmware-Grenzen.
- **Installation/Neustart:** Bestehende User-Preset-Ordner waren leer; Backup unter `/tmp/opencode/orca_user_backup_20270101_1627.tar.gz`. OrcaSlicer wurde per `flatpak kill`/`flatpak run` neu gestartet. Log bestätigt: alle drei User-Presets wurden um 16:27:59 fehlerfrei geladen (`commit_user_preset load config successful ... Tronxy PET-G / Tronxy X5SA 0.4 nozzle / 0.20mm Standard @Tronxy X5SA`).
- **MCP-Prüfung (nach Klick auf Prepare):** Presets per MCP ausgewählt: Drucker `Tronxy X5SA 0.4 nozzle`, Prozess `0.20mm Standard @Tronxy X5SA` (wurde durch `default_print_profile` automatisch mitgewählt), Filament `Tronxy PET-G`. `get_config` bestätigte u. a. `printable_area 0x0,330x0,330x330,0x330`, `printable_height 380`, `nozzle_diameter 0.4`, Max-Speeds 300/300/5/25, Accel X/Y 1500, Z 100, E 5000, Extruding/Retracting/Travel 1500, JD 0.01, Retraction 4 mm @ 25 mm/s, Düse 230 °C / Bett 80 °C, Layer 0.2 mm, 3 Wände, 15 % Infill, 3 Skirt-Runden à 5 mm, Geschwindigkeiten 30/40/50/35/150 mm/s, Default-Accel 1000 / Initial 500. `check_profile_physics`: bis auf einen Retraction-Hinweis (Profil war irrtümlich als Direct Drive geerbt) alle Prüfungen bestanden.
- **Korrektur Bowden:** Zuerst per Overrides auf `MyMarlin 0.4 nozzle` versucht; OrcaSlicer ignoriert beim Erben jedoch Änderungen an `printer_extruder_id`/`printer_extruder_variant` (`update_diff_values_to_child_config` überspringt diese Keys), daher blieb das Profil intern Direct Drive. Deshalb wurde das Druckerprofil als **Root-Preset** ohne `inherits` neu aufgebaut (alle Maschinenwerte aus `fdm_machine_common` + `MyMarlin 0.4 nozzle` + eigene Overrides, 63 Keys). Danach erneut Neustart von OrcaSlicer. Verifiziert per MCP: `extruder_type Bowden`, `printer_extruder_variant` = `Bowden Standard`, `extruder_variant_list` = `Bowden Standard,Bowden High Flow,Bowden Extra High Flow`; alle drei Presets ausgewählt und `compatible: true`.
- **Stand:** OrcaSlicer läuft mit ausgewählten Presets `Tronxy X5SA 0.4 nozzle` / `0.20mm Standard @Tronxy X5SA` / `Tronxy PET-G`. `check_profile_physics` meldet alle Prüfungen als bestanden (inkl. Flow, Temperatur, Layer, Lüftung, Start-/End-G-Code) und nur einen generischen Retraction-Hinweis („retraction 4mm (DD sane 0.2-2, bowden 2-7)“), obwohl das Profil Bowden ist; 4 mm liegt im korrekten Bowden-Bereich.
- **Offen:** Testwürfel mit getrocknetem Filament in OrcaSlicer slicen und das erzeugte G-Code-Ergebnis prüfen (OrcaSlicer-MCP-Plugin ist Stock-Backend und kann nicht selbst slicen; der Nutzer slicet im Fenster, wir lesen Slice-Status/G-Code) und anschließend über OctoPrint/PSU Control drucken. Keine OctoPrint-Zugangsdaten (API-Key) in den Slicer-Profilen gespeichert; Drucker-Verbindung in OrcaSlicer ggf. separat einrichten.
