# mycroft-mark1-dkms
<!-- agent-hint
covers: what the drivers do, how to install them, the first commands and where each topic is documented
source: driver/mark1-faceplate.c, driver/mark1-audio.c, driver/install.sh, mark1-root.sh
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This repository holds Linux drivers for the hardware of the Mycroft Mark 1. A serdev driver runs the faceplate, and a codec driver runs the sound card. DKMS builds both as the package `mark1-faceplate`.

The faceplate is an Arduino on the PL011 UART of the Raspberry Pi. It drives the eyes (two rings of 12 NeoPixels), the mouth (an 8x32 LED matrix) and a knob that turns and clicks.

The drivers give:

- Eye patterns in sysfs, with the pattern names of `leds-sj201` from [mycroft-sj201-dkms](https://github.com/OpenVoiceOS/mycroft-sj201-dkms).
- Mouth control: firmware modes, text, icons, visemes, a 32x8 framebuffer and animations.
- An input device with standard keys for the knob and three menu items.
- A uevent for each event line from the firmware.
- A boot face, boot stage faces and a goodbye face at shutdown.
- The WM8731 codec as an ALSA card with the controls `Master`, `Capture`, `Hum Filter` and `Voice Band`.

The drivers set up the hardware in the kernel. In userspace, the install adds two systemd units for the boot stage, a udev rule for the group `gpio` and an ALSA configuration file.

## Install

The install needs Raspberry Pi OS, with `config.txt` in `/boot/firmware`.

1. Get the source on the Mark 1:

   ```bash
   git clone https://github.com/OpenVoiceOS/mycroft-mark1-dkms
   cd mycroft-mark1-dkms
   ```

2. Add `enable_uart=1` and `dtoverlay=miniuart-bt` to `/boot/firmware/config.txt`.
3. Remove `console=serial0,115200` from `/boot/firmware/cmdline.txt`.
4. Install the build packages and the drivers, then reboot:

   ```bash
   sudo sh mark1-root.sh deps
   sudo sh mark1-root.sh install
   sudo reboot
   ```

Read [docs/install.md](docs/install.md) before you install on a Mark 1 that `ovos-installer` set up.

## Quickstart

Run these commands as a user in the group `gpio`.

```bash
cd /sys/bus/serial/drivers/mark1-faceplate/serial0-0
cat patterns
```

The command prints the eye patterns:

```text
off solid pulse spin rainbow breathe heartbeat strobe comet bounce chase dual-spin wipe candle twinkle rainbow-spin gradient alternate level progress
```

Set a pattern and a mouth icon:

```bash
echo rainbow > pattern
echo heart > mouth_icon
```

## Documentation

[docs/index.md](docs/index.md) gives the reading order.

| Page | What you get there |
| :--- | :--- |
| [Install](docs/install.md) | Install, check and remove the drivers, and each root step |
| [Attributes](docs/patterns.md) | Each sysfs attribute, input event and module parameter |
| [Mouth animations](docs/animations.md) | The framebuffer, icons, animations and their frame rates |
| [Boot and shutdown faces](docs/faces.md) | What the face shows from probe to power-off |
| [Serial protocol](docs/protocol.md) | The commands of the stock firmware and their cost on the link |
| [Firmware](docs/firmware.md) | The firmware versions and what the driver uses from each |
| [Pins and overlay](docs/pins.md) | The Pi pins and the boot settings |
| [Audio](docs/audio.md) | The codec driver, its controls and its capture filters |
| [ovos-mark1-utils](docs/mark1-utils.md) | Python scripts over the OVOS messagebus, and their limits |
| [OVOS technical manual: Mycroft Mark 1](https://openvoiceos.github.io/beta-technical-manual/mark1/) | How OVOS skills and tools control the faceplate |

## Credits

The icons and animations are ports from [OpenVoiceOS/ovos-mark1-utils](https://github.com/OpenVoiceOS/ovos-mark1-utils). The serial protocol comes from the firmware [MycroftAI/enclosure-mark1](https://github.com/MycroftAI/enclosure-mark1) (Copyright 2017, Mycroft AI, Inc.) and from [thalovant/thalovant-devices](https://github.com/thalovant/thalovant-devices). [NOTICE](NOTICE) credits the sources.

## License

The kernel drivers are MIT OR GPL-2.0-only. The scripts and documents are MIT. The icons and animations from `ovos-mark1-utils` are Apache-2.0. `LICENSES/` holds the texts.
