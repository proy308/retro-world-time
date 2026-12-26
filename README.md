# Retro World Time

A Casio G-Shock style world time watch face for the Garmin Forerunner 265 (416x416 round
AMOLED). Black background, pale LCD digits in DSEG7 Classic Bold, the font
family that replicates Casio's segmented LCD digits.

![Preview](docs/preview.png)

[![Buy Me A Coffee](https://img.buymeacoffee.com/button-api/?text=Buy%20me%20a%20coffee&emoji=&slug=proy.me&button_colour=FFDD00&font_colour=000000&font_family=Cookie&outline_colour=000000&coffee_colour=ffffff)](https://www.buymeacoffee.com/proy.me)

## What it shows

- Date, top left (e.g. FRI 25 DEC)
- Battery as four blocks, top right (each block is 25 percent)
- Big segmented time, 12-hour, no AM/PM
- Four world time zones with printed labels (default DXB, DEL, SIN, MEL;
  Melbourne handles Australian daylight saving automatically)
- Temperature with a small °C and a weather condition icon
- Step count (dot thousands separator, a DSEG design constraint)

The low-power (always-on) face is the same time and date, dimmed, with a
small per-minute shift for AMOLED burn-in protection.

## Zones

Zone labels and UTC offsets are app properties (see
`resources/settings/`), editable in the Connect IQ app for store installs.
For sideloaded builds the settings page may not appear; change the defaults
in `resources/settings/properties.xml` and rebuild. Zone 4 offset `-999`
means automatic Melbourne DST.

## Build

Requires the Connect IQ SDK (developed against SDK 9.3.1) and a developer
key:

```
openssl genrsa -out developer_key.pem 4096
openssl pkcs8 -topk8 -inform PEM -outform DER -in developer_key.pem \
  -out developer_key.der -nocrypt
export PATH="<sdk>/bin:$PATH"
./build.sh fr265
```

Copy `bin/AthleteOS-fr265.prg` to `GARMIN/APPS` on the watch over USB.

## Fonts

Text fonts are generated from Noto Sans by `tools/make_casio_fonts.py`.
Digit fonts are generated from DSEG7 Classic Bold by
`tools/make_dseg_fonts.py`. DSEG is by Keshikan and licensed under the
SIL Open Font License 1.1 (see `tools/fonts-src/DSEG-LICENSE.txt`).
Note: DSEG's decimal point has zero advance in the TTF; the generator gives
it a real advance because Garmin rejects zero-advance glyphs.

## Licence

Code is MIT (see LICENSE). The DSEG font remains under the SIL Open Font
License 1.1. Not affiliated with Casio or Garmin.
