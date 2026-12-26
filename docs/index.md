# mycroft-mark1-dkms documents
<!-- agent-hint
covers: the reading order of the documents, the link rate of the mouth and the first commands
source: driver/mark1-faceplate.c, driver/mark1-audio.c
generated: no
verify: python3 docs/check_examples.py
see: install.md
-->

These drivers give Linux control of the face and the sound card of the Mycroft Mark 1. The [README](../README.md#install) has the install steps.

On the stock firmware the link carries about 7 full mouth pictures each second. The serial line runs at 9600 baud, and the echo of one picture is 112 bytes. [animations.md](animations.md) has the measured rate of each animation.

## Quickstart

```bash
cd /sys/bus/serial/drivers/mark1-faceplate/serial0-0
echo rainbow > pattern
echo game_of_life > mouth_anim
cat stats
```

## Pages in reading order

| Page | What you get there |
| :--- | :--- |
| [install.md](install.md) | Install, check and remove the drivers, and each root step |
| [patterns.md](patterns.md) | Each sysfs attribute, input event and module parameter |
| [animations.md](animations.md) | The mouth framebuffer, icons, animations, their frame rates and the boot mouth |
| [faces.md](faces.md) | The boot and shutdown faces that the driver shows |
| [protocol.md](protocol.md) | The serial protocol of the stock firmware and the cost of each command |
| [firmware.md](firmware.md) | The firmware families and what the driver uses from each |
| [pins.md](pins.md) | The UART pins and the device tree overlay |
| [audio.md](audio.md) | The WM8731 codec driver, its five controls and its capture filters |
| [mark1-utils.md](mark1-utils.md) | Python scripts with `ovos-mark1-utils`, and how they compare with the sysfs attributes |
