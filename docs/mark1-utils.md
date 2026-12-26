# Python scripts with ovos-mark1-utils
<!-- agent-hint
covers: what ovos-mark1-utils offers, how its messages reach the faceplate, and how this path differs from the sysfs attributes
source: OpenVoiceOS/ovos-mark1-utils ovos_mark1/ (release 0.0.1), OpenVoiceOS/ovos-PHAL-plugin-mk1 ovos_PHAL_plugin_mk1/__init__.py and driver.py (0.4.1a2), driver/mark1-faceplate.c
generated: no
verify: python3 docs/check_examples.py
see: patterns.md
-->

[ovos-mark1-utils](https://github.com/OpenVoiceOS/ovos-mark1-utils) is a Python library that draws on the Mark 1 face from a script. Its release on PyPI, 0.0.1, sends messages on the OVOS messagebus and does not touch the hardware. This page tells you how the messages reach the faceplate, and how this path compares with the sysfs attributes of the driver.

## Install the plugin

The script needs a running messagebus and PHAL with [ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1). Version 0.4.0a1 or later of the plugin reads the input keys of this driver. These versions are prereleases, so the install line allows them:

```bash
uv pip install --prerelease=allow ovos-PHAL-plugin-mk1
```

The user that runs PHAL must be in the groups `gpio` and `input`.

## What the library offers

| Class or module | Use |
| :--- | :--- |
| `Mark1EnclosureAPI` | A subclass of `EnclosureAPI` from `ovos-bus-client`. It adds no method. |
| `FaceplateGrid`, `BlackScreen` | An 8x32 pixel grid. `encode()` makes the image string of the firmware. `display()` sends it to the mouth. `print()` draws it in the terminal. |
| `FacePlateAnimation` | A grid with an `animate()` method for each frame. `run()` calls it in a loop. |
| `ovos_mark1.faceplate.animations`, `ovos_mark1.faceplate.cellular_automaton` | Ready animations, for example `ParticleBox` and `Rule110`. |
| `ovos_mark1.faceplate.icons` | Ready icon grids. |
| `Eyes`, `Eye`, `LeftEye`, `RightEye`, `EyePixel` | The 24 eye pixels with colours, spins, blinks, fills and looks. |

The package depends on `ovos-bus-client`. The module `ovos_mark1.eyes` also imports `lingua_franca`, which the package does not install. The prereleases of `ovos-bus-client` mark `EnclosureAPI` as deprecated, and a script then gets a `DeprecationWarning`.

## Example

Run this script on the Mark 1 while OVOS runs:

```python
from ovos_bus_client.util import get_mycroft_bus
from ovos_mark1.faceplate.icons import MusicIcon

MusicIcon(bus=get_mycroft_bus()).display(clear="True")
```

Pass `clear="True"` to `display()`. The default value is a boolean, and the plugin fails on a boolean ([plugin issue 70](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1/issues/70)).

The library has open issues that you can meet: `change_color` fails for a colour name ([issue 21](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/21)), and `LeftEye` and `RightEye` colour one eye and blink the other ([issue 23](https://github.com/OpenVoiceOS/ovos-mark1-utils/issues/23)).

## How a message reaches the hardware

1. The script calls the library, which emits a bus message.
2. `ovos-PHAL-plugin-mk1` receives the message in the PHAL service.
3. The plugin writes the attributes of this driver, for example `mouth_icon`.

| Call | Bus message | Data |
| :--- | :--- | :--- |
| `FaceplateGrid.display()` | `enclosure.mouth.display` | `img_code`, `xOffset`, `yOffset`, `clearPrev` |
| `EyePixel.change_color()` | `enclosure.eyes.setpixel` | `idx`, `r`, `g`, `b` |
| `EyePixel.sync_color()` | `enclosure.eyes.rgb.get`, answered by `enclosure.eyes.rgb` | `pixels` |
| `Eyes` on, off, blink, look and spin | `enclosure.eyes.*` | See the plugin |

The default setting `"backend": "auto"` of the plugin selects the driver when a directory `/sys/bus/serial/drivers/mark1-faceplate/serial*-0` exists.

## The driver and a serial-port program

The driver owns the UART. With the overlay `mark1-faceplate`, the kernel does not make `/dev/ttyAMA0`.

- A script that opens `/dev/ttyAMA0` finds no serial port.
- The plugin with `"backend": "serial"` cannot open the port, and it does not load.
- While the driver holds GPIO22, `avrdude` cannot flash the Arduino. See [pins.md](pins.md).

## Cost compared with the sysfs attributes

| Item | ovos-mark1-utils | Sysfs attributes |
| :--- | :--- | :--- |
| Needs OVOS | Yes: the messagebus and PHAL with the plugin must run | No |
| Before OVOS starts | No face from the script | The driver draws the boot faces. See [faces.md](faces.md) |
| At shutdown | Nothing from the script | The driver draws the goodbye face |
| Hops | Script, bus, plugin, driver | Script, driver |
| Delay | The plugin waits 0.1 s before each `mouth.icon` write, and the eye helpers wait 0.05 s for each pixel | One write call |
| Software | Python, the library and the plugin | A shell |
| Animations | The script sends each frame as a new image over the bus | The driver runs `mouth_anim` itself. See [animations.md](animations.md) |

The plugin does not split a long `mouth.icon` command for the driver. The driver takes an icon string of at most 95 characters, which holds a full 32x8 picture.

## When to use it

- You want to draw your own grid or animation that the driver does not have.
- The script runs on another machine. The messagebus works over the network, and sysfs does not.
- Your skill or tool already uses the enclosure API of OVOS.

For a fixed pattern, a boot face or a shell script, write to the sysfs attributes. The driver has nearest matches for some eye functions of the library. See [animations.md](animations.md).

---
[← Prev](audio.md) · [Home](index.md)
