# AGENTS.md

Linux drivers for the Mycroft Mark 1: the faceplate (an Arduino on the PL011 UART of the Raspberry Pi) and the WM8731 sound card. DKMS package `mark1-faceplate`. The drivers set up the hardware in the kernel and draw the boot and shutdown faces.

## Map

| Path | Contents |
| :--- | :--- |
| `driver/mark1-faceplate.c` | the faceplate serdev driver (MIT OR GPL-2.0-only) |
| `driver/mark1-audio.c` | the codec and card driver: fixed routing, capture gain and filters (MIT OR GPL-2.0-only) |
| `driver/mark1-dsp.h`, `driver/mark1-dsp-coeffs.h` | the fixed-point filters and their coefficients |
| `driver/mouth-icons.h`, `driver/mouth-anims.h` | ports from ovos-mark1-utils (Apache-2.0) |
| `driver/mark1-faceplate-overlay.dts` | the device tree overlay |
| `driver/install.sh`, `driver/uninstall.sh`, `mark1-root.sh` | install, removal and the root steps |
| `driver/99-mark1-faceplate.rules` | group `gpio` write access to the attributes |
| `alsa/mark1-audio.conf` | the shared default PCM of the card |
| `systemd/` | the two boot stage units |
| `tools/gen_dsp.py` | writes the coefficients |
| `tools/check-audio.sh`, `tools/check-filters.sh` | record on the device and print levels |
| `tools/ab-stock-audio.sh`, `tools/ab-our-audio.sh` | switch between the stock codec driver and `mark1-audio` |
| `tools/measure-mouth.sh`, `tools/check_mouth_table.py` | measure the mouth frame rates and check their table |
| `docs/` | start at `docs/index.md` |

## Build and test

`.github/workflows/build.yml` runs these steps on each pull request to `dev`, on arm64 Debian 13:

```bash
KDIR=$(ls -d /usr/src/linux-headers-*-arm64 | sort -V | tail -1)
make -C "$KDIR" M=$PWD/driver W=1 modules
for f in driver/*-overlay.dts; do dtc -@ -q -I dts -O dtb -o /dev/null "$f"; done
for f in $(git ls-files '*.sh'); do sh -n "$f"; done
cc -O2 -o test_dsp tests/test_dsp.c -lm && ./test_dsp
```

- A compiler warning fails the build.
- On a Mark 1, build with `make -C driver`. Load a build with `sudo sh mark1-root.sh reload`.
- Check the documents: `python3 docs/check_examples.py`.
- `.github/workflows/conventional-label.yaml` labels a pull request from its conventional title.

## Rules

- The drivers and units depend on the OS only. Do not make a boot step wait for OVOS. Add no other boot unit.
- The attribute names and meanings are an API for ovos-PHAL-plugin-mk1. Do not change them without a change in the plugin.
- Do not edit `driver/mark1-dsp-coeffs.h`. Run `python3 tools/gen_dsp.py > driver/mark1-dsp-coeffs.h`.
- Keep ported code in `driver/mouth-icons.h` and `driver/mouth-anims.h`.
- On the device, do not drive GPIO22 with `gpioset`: it holds the Arduino in reset. Use the `reset` attribute, or `pinctrl set 22 ip pu`.
- A table in `docs/` that mirrors the code has a comparison in `docs/check_examples.py`.
