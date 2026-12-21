# Smart Lamp Puck v5b

![Smart Lamp Puck v5b](preview.svg)

A three-part Ø59 × 17 mm smart lamp puck in the Bambu LED Lamp Kit 001 form factor, designed for ready-made lampshades.

Умная лампа-шайба Ø59 × 17 мм из трёх частей: лента светит вверх через рассеиватель, плата спрятана в нижнем корпусе, всё защёлкивается без клея.

## Design

- **Bottom** — ESP32-C3 SuperMini cavity, USB-C access and two cable exits.
- **Platform** — snap-in platform with an 11.5 mm annular groove for 10 mm WS2812B strip, LEDs facing up.
- **Diffuser cover** — snap-on 1.0 mm white PETG diffuser with an air gap above the LEDs.
- Snap latches have 45° lead-in chamfers and 0.15 mm interference.

## Files

| File | Description |
|---|---|
| `models/bottom.stl` | Bottom housing |
| `models/platform.stl` | LED platform |
| `models/diffuser-cover.stl` | Diffuser cover |
| `make_puck_v5b_latches.py` | Parametric generator script |
| `checks.json` | Geometry and assembly checks |
| `wiring.md` | Wiring notes |
| `esphome/lampa-shayba-ws2812b-touch.yaml` | ESPHome configuration |

## Electronics

- WS2812B 5 V strip, 8 LEDs in a ring, data on **GPIO4**.
- ESP32-C3 SuperMini.
- TTP223 touch sensor, OUT on **GPIO5**.
- One touch button: short press on/off, double press changes effect, long press changes brightness.
- Effects include sunrise and sunset. Wi-Fi credentials are read from ESPHome `secrets.yaml` and are not included.

## Print settings used

White PETG, 240 °C nozzle, 80 °C bed, 0.20 mm layers. Full plate: 50 layers, about 24.7 g, about 1 h 03 min.

## Status

v5b print started on 2026-12-21. Final snap fit and light quality are not yet confirmed.
