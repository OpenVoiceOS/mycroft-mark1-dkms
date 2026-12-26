# Pins and overlay
<!-- agent-hint
covers: which pins and overlay lines the faceplate needs
source: driver/mark1-faceplate-overlay.dts, driver/install.sh
generated: no
verify: python3 docs/check_examples.py
see: audio.md
-->

This page lists the Pi pins of the faceplate link and the boot settings that give the PL011 UART to the driver.

| Signal | Pi pin | Use |
| :--- | :--- | :--- |
| GPIO14 TXD | 8 | Pi to Arduino RX |
| GPIO15 RXD | 10 | Arduino TX to Pi |
| GPIO22 | 15 | Arduino RESET, active low; an input with pull-up except during a reset pulse |

The PL011 (`uart0`) must own GPIO14 and GPIO15. Set these lines in `/boot/firmware/config.txt`:

```
dtparam=audio=off
enable_uart=1
dtoverlay=miniuart-bt
dtoverlay=mark1-faceplate
```

Add `enable_uart=1` and `dtoverlay=miniuart-bt` before you install. `install.sh` stops when `dtoverlay=miniuart-bt` is absent. `miniuart-bt` moves Bluetooth to the mini UART.

`install.sh` changes `dtparam=audio=on` to `dtparam=audio=off`, removes `dtoverlay=proto-codec` and adds `dtoverlay=mark1-faceplate`.

Remove `console=serial0,115200` from `/boot/firmware/cmdline.txt`.

## Overlay

The overlay `driver/mark1-faceplate-overlay.dts` adds a child node to `&uart0` with `compatible = "mycroft,mark1-faceplate"`, `current-speed = <9600>` and an active-low `reset-gpios` on GPIO22. It also sets a pull-up on GPIO22. The overlay also declares the sound card of [audio.md](audio.md). While the driver is bound it holds GPIO22, so avrdude cannot flash the Arduino; unbind or unload the driver first. The overlay gives the UART to the driver, so the kernel does not make `/dev/ttyAMA0`. An unbind does not bring the port back. To get the port back, remove the overlay and reboot.

---
[← Prev](firmware.md) · [Home](index.md) · [Next →](audio.md)
