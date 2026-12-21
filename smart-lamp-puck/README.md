# Smart Lamp Puck v5b

Three-part Ø59 × 17 mm lamp puck in the Bambu LED Lamp Kit 001 form factor.

## Parts

- `models/bottom.stl` — bottom with ESP32-C3 SuperMini cavity and cable exits.
- `models/platform.stl` — snap-in platform with an 11.5 mm annular groove for 10 mm WS2812B strip, LEDs facing up.
- `models/diffuser-cover.stl` — snap-on 1.0 mm diffuser cover.

## Electronics

- WS2812B 5 V strip, 8 LEDs in a ring.
- ESP32-C3 SuperMini, LED data on GPIO4.
- TTP223 touch sensor, OUT on GPIO5.
- ESPHome configuration in `esphome/`. Wi-Fi credentials are read from ESPHome `secrets.yaml` and are not included.

## Print settings used

White PETG, 240 °C nozzle, 80 °C bed, 0.20 mm layers. Sliced plate: 50 layers, about 24.7 g, about 1 h 03 min.

Status: v5b print started on 2026-12-21; final fit not yet confirmed.
