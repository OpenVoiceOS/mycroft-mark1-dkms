# Install
<!-- agent-hint
covers: how to install, check and remove the drivers on a Mark 1
source: driver/install.sh, driver/uninstall.sh, mark1-root.sh, driver/dkms.conf
generated: no
verify: python3 docs/check_examples.py
see: patterns.md
-->

This page tells you how to put the drivers, the overlay and the udev rule on a Mark 1.

## Example

Run these commands on the Mark 1, in the directory of the repository:

```bash
sudo sh mark1-root.sh deps
sudo sh mark1-root.sh install
sudo reboot
```

After the reboot, ask the driver for the firmware:

```bash
cat /sys/bus/serial/drivers/mark1-faceplate/serial0-0/firmware
```

The command prints the firmware family and version, for example `mycroft 1.4.2`.

## Requirements

- Raspberry Pi OS with `config.txt` and `cmdline.txt` in `/boot/firmware`.
- The headers of the running kernel. `mark1-root.sh deps` installs them with `dkms`, `device-tree-compiler` and `alsa-utils`.
- The line `dtoverlay=miniuart-bt` in `config.txt`. `install.sh` stops when this line is absent.
- The line `enable_uart=1` in `config.txt`, and no `console=serial0,115200` in `cmdline.txt`. See [pins.md](pins.md).

The CI builds the modules against the arm64 kernel headers of Debian 13.

## Procedure

1. Get the source on the Mark 1: `git clone https://github.com/OpenVoiceOS/mycroft-mark1-dkms`.
2. Set the boot lines of [pins.md](pins.md).
3. In the directory of the repository, run `sudo sh mark1-root.sh deps`.
4. Run `sudo sh mark1-root.sh install`.
5. Reboot.
6. Make sure that the driver is bound: the directory `/sys/bus/serial/drivers/mark1-faceplate/serial0-0` exists.

`install.sh` puts these items on the system:

- The DKMS modules `mark1-faceplate` and `mark1-audio`, as the DKMS package `mark1-faceplate`.
- The overlay `mark1-faceplate.dtbo`, and the line `dtoverlay=mark1-faceplate` in `config.txt`.
- The unit `mark1-stage@.service` and its target wants, for the boot stages of [faces.md](faces.md).
- The unit `mark1-stage-ready.service`, enabled. It tells the driver that the boot is complete.
- The udev rule `99-mark1-faceplate.rules`. It gives the group `gpio` write access to the attributes.
- The file `/usr/share/alsa/cards/mark1-audio.conf`, for the shared default device of [audio.md](audio.md).

`install.sh` also changes `dtparam=audio=on` to `dtparam=audio=off` and removes `dtoverlay=proto-codec`.

DKMS builds the modules again for a new kernel. It needs the headers of that kernel, and `deps` installs the headers of the running kernel only.

## Files that the scripts delete

`install.sh` runs `uninstall.sh --keep-config` before it installs, so you can run it again on an installed system. Each run of `install.sh` or `uninstall.sh` deletes these files when they exist:

- `/etc/asound.conf`, when it contains `sndrpiproto`. The script then restores `/etc/asound.conf.mark1-orig` if that file exists.
- `/etc/modprobe.d/mark1-faceplate.conf`.
- `/usr/local/sbin/mark1-faceplate` and `/usr/local/sbin/mark1-audio`.
- `/etc/udev/rules.d/91-mark1-audio.rules`.
- The units `mark1-faceplate-*.service`.
- The drop-in directory `/etc/systemd/system/mark1-stage@ready.service.d`.

## A Mark 1 that ovos-installer set up

The Mark 1 setup of `ovos-installer` uses the serial port `/dev/ttyAMA0` and the stock codec driver. This driver owns the serial port, so the two setups do not work together.

- Disable the user unit of the installer: `systemctl --user disable mark1.service`. The unit writes to `/dev/ttyAMA0` and sets mixer controls on the card `sndrpiproto`. Its `ConditionPathExists=/dev/ttyAMA0` stops it while this overlay is active, so it has no use with this driver.
- Do not run the Mark 1 setup of the installer on a system with this driver. It adds `dtoverlay=proto-codec` to `config.txt`, and it stops because `/dev/ttyAMA0` does not exist.

## Root steps

`mark1-root.sh` holds the root steps. Run it as root from the repository.

| Step | Effect |
| :--- | :--- |
| `deps` | installs `dkms`, `device-tree-compiler`, `alsa-utils` and the headers of the running kernel |
| `load` | builds the modules in `driver/`, applies the overlay at runtime and loads the modules, without an install |
| `unload` | unloads the modules and removes the runtime overlay |
| `install` | builds the overlay, then runs `driver/install.sh` |
| `reload` | runs `install.sh`, then unloads and loads `mark1_faceplate`, so its new build runs without a reboot. `mark1-audio` stays loaded, so its new build starts at the next reboot |
| `journal` | keeps the journal on disk, so that `journalctl -b -1` shows the last shutdown |
| `uninstall` | runs `driver/uninstall.sh` |

`load` gives the group `gpio` write access to the `pattern*`, `eyes` and `mouth*` attributes. A runtime overlay on a UART that is in use can fail. If `load` fails, use `install` and reboot.

## Remove

1. Run `sudo sh mark1-root.sh uninstall`.
2. For the stock codec driver, add `dtoverlay=proto-codec` to `config.txt`.
3. Reboot.

`uninstall.sh` removes the line `dtoverlay=mark1-faceplate`. It does not set `dtparam=audio=on` again.

---
[Home](index.md) · [Next →](patterns.md)
