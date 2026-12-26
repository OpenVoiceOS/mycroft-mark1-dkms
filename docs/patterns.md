# Attributes
<!-- agent-hint
covers: each sysfs attribute, input event and module parameter of the faceplate driver
source: driver/mark1-faceplate.c (mk1_attrs, mk1_keys, module_param, eyes_store, mk1_line, mk1_keepalive); MycroftAI/enclosure-mark1 at 8f4dd29 (src/enclosure.ino loop, MycroftEyes::timedSpin)
generated: no
verify: python3 docs/check_examples.py
see: animations.md
-->

This page lists the sysfs interface of the faceplate driver: the eyes, the mouth, the events and the module parameters.

## Example

```bash
cd /sys/bus/serial/drivers/mark1-faceplate/serial0-0
echo 00c0c0 > pattern_color
echo spin > pattern
echo "look u" > eyes
echo hello > mouth_text
```

The directory is `/sys/bus/serial/drivers/mark1-faceplate/serialN-0`. N depends on the order in which the kernel finds the UARTs. The boot stage units and the examples use `serial0-0`. The udev rule gives the group `gpio` write access to the attributes.

## Eyes

`pattern`, `patterns`, `frame`, `stage` and the other `pattern_*` attributes have the names that `leds-sj201` uses.

| Attribute | Access | Values |
| :--- | :--- | :--- |
| `pattern` | read, write | a name from `patterns` |
| `patterns` | read | `off solid pulse spin rainbow breathe heartbeat strobe comet bounce chase dual-spin wipe candle twinkle rainbow-spin gradient alternate level progress` |
| `pattern_color` | read, write | `RRGGBB`, `#RRGGBB` or `0xRRGGBB` |
| `pattern_color2` | read, write | the second colour of `gradient`, `alternate`, `level`, `progress` and `twinkle` |
| `pattern_brightness` | read, write | 0 to 255; scales the colours |
| `pattern_period_ms` | read, write | 300 to 20000; the driver moves a value outside this range to the nearest limit |
| `pattern_value` | read, write | 0 to 100, for `level` and `progress` |
| `pixel` | read, write | write `<index> <RRGGBB>`, index 0 to 23. A read gives the 24 pixels |
| `eyes` | read, write | a firmware eye command, see below. A read gives the last command that the driver sent through this attribute |

A write to `pixel` sets the pattern to `off`. The other pixels keep their colour when the driver rendered them. When the firmware drew the eyes, the driver first turns all the eyes off. This is the case after a write to `eyes`, after a `raw` line that starts with `eyes.`, and after a pattern that the firmware draws, for example `solid` on the thalovant firmware 1.6 or later.

The driver renders one ring of 12 pixels, and both eyes show it: pixel i and pixel i + 12 get the same colour. Pixels 0 to 11 are the firmware side `r`, and pixels 12 to 23 are the side `l`.

The driver renders a moving pattern each 100 ms. It renders `off`, `solid` and `level` one time for each write. When all pixels have the same colour, it sends one `eyes.color` command. If not, it sends `eyes.set` for each changed pixel, as many as the link carries in 100 ms. For a moving pattern, the next frame sends the rest. `level` has no next frame, so one write can leave the ring incomplete: about 3 pixels change for each write on the stock firmware. Write `level` to `pattern` again until `frame` shows the full ring. See [protocol.md](protocol.md). With the thalovant firmware, the firmware draws some patterns itself, see [firmware.md](firmware.md).

The stock firmware applies its own brightness on top, 30 of 255 at start.

`eyes` takes these commands. Each one draws in `pattern_color`.

| Command | Effect | Pattern after it |
| :--- | :--- | :--- |
| `blink`, `narrow`, `widen` with side `l`, `r` or `b` | a firmware animation | `solid` |
| `look`, `unlook` with side `l`, `r`, `u`, `d` or `c` | a firmware animation | `solid` |
| `fill N`, N 0 to 23 | pixels 0 to N lit, the others dark; 23 opens the eyes | `off` |
| `volume N`, N 0 to 11 | pixels 0 to N of each eye lit, the others dark. If the firmware eyes are open, as after `blink`, `widen`, `unlook` or `fill 23`, the firmware lights all pixels again after 3 s. If not, as after a pattern that the driver renders, the ring stays | `off` |
| `spin`, `spin MS` | `spin` spins without end only while the mouth is reset, as after a write of `reset` to `mouth`. When the firmware draws anything else on the mouth, it ends this spin and opens the eyes. With `spin MS`, the eyes spin for MS ms and then go dark. The driver takes 1 to 600000. The firmware keeps the time in 16 bits. Use 32767 or less | `off` |

For `blink`, `narrow` and `widen`, the side is `b` when you do not give it. Give `look` and `unlook` a side. Without one the driver sends `b`, and the stock firmware has no direction for `b` in these two commands.

## Mouth

| Attribute | Access | Values |
| :--- | :--- | :--- |
| `mouth` | read, write | `reset talk think listen smile faketalk`; a read gives `text` while text shows |
| `mouth_text` | read, write | printable ASCII; see the limits below |
| `mouth_icon` | read, write | an icon name, or a firmware icon string of at most 95 characters. A read gives the last value that the driver showed |
| `mouth_viseme` | read, write | 0 to 6, a mouth shape for lip sync. A read gives the last viseme that the driver sent |
| `mouth_frame` | read, write | the 32x8 framebuffer as 64 hex digits |
| `mouth_anim` | read, write | a name from `mouth_anims`, or `none` |
| `mouth_anims` | read | the animation names |
| `mouth_anim_period_ms` | read, write | 0 (the default of each animation), or 40 to 5000; the driver moves a value outside this range to the nearest limit |
| `mouth_anim_rule` | read, write | 0 to 255, the rule of `elementary_automaton` |

The limit of `mouth_text` is the line limit of the firmware minus the 11 characters of `mouth.text=`. It is 52 characters on the stock firmware and on thalovant 1.4.3, and 84 on thalovant 1.5 and later.

A firmware icon string is `[x=N,][y=N,][cP=0|1,][cT=N,]WHdata`. `W` and `H` are one letter each, `A` plus the width and the height. The height is 8 at most. The driver draws the string into the framebuffer and sends the full mouth. `cP=0` draws over the shown picture.

`mouth_viseme` sends `mouth.viseme`. The firmware draws no viseme while it shows text or an icon, so the driver sends `mouth.reset` first in that case. A write to `mouth` other than `smile` also clears the framebuffer.

Firmware 1.4.2 has no `mouth.smile` command. For `smile` the driver draws a 16x8 smile icon.

[animations.md](animations.md) tells more about the framebuffer, the icons and the animations.

With the thalovant firmware 1.6 or later, two more attributes exist:

| Attribute | Access | Values |
| :--- | :--- | :--- |
| `mouth_lips` | read, write | `<width>,<height>`: 2 to 32 LEDs wide, 0 (closed) to 6 rows open. The firmware draws no lips while it shows text, an icon or a frame of an animation: write `reset` to `mouth` first |
| `mouth_speed` | read, write | 40 to 400 ms for scrolling text to move one LED |

## Status and events

| Attribute | Access | Values |
| :--- | :--- | :--- |
| `event` | read, pollable | the last line from the firmware that is not a command echo or an `ok` answer, for example `unit.shutdown` |
| `asleep` | read | `1` after the firmware sent `face.asleep` (see `watch_s`), `0` again after the next command that the driver sends |
| `mic_muted` | read | `1` or `0`. It starts at `0` and changes at each `mic.mute.toggle` line |
| `frame` | read | the 24 pixels that the driver last sent to the eyes, as `RRGGBB` values in one line |
| `firmware` | read | the firmware family and version, for example `mycroft 1.4.2` |
| `capabilities` | read | the features of the firmware, the line limit and the baud rate |
| `stats` | read, write | link counters; a write sets them to 0 |
| `raw` | read, write | a write sends one protocol line, for example `eyes.spin`: printable ASCII up to the line limit of the firmware. A read gives the last line that the driver sent through this attribute |
| `stage` | read, write | a write names a boot stage: `local-fs`, `sysinit`, `basic`, `network-online`, `multi-user` or `ready`. A read gives the last stage that the driver took. See [faces.md](faces.md) |
| `reset` | write | pulses the Arduino RESET line for 100 ms, waits for the firmware banner and detects the firmware again |

When the firmware animates the eyes, `frame` has a second line, `firmware <what>`. The colours in the first line are then the last ones that the driver knew.

A `raw` line that starts with `eyes.` sets the pattern to `off`. A `raw` line that starts with `mouth.` stops the mouth animation.

`stats` holds one `name value` pair on each line:

| Counter | Meaning |
| :--- | :--- |
| `commands` | commands sent |
| `echoes` | echo lines received |
| `bad_echoes` | echoes that differ from the command, and commands without an echo |
| `echo_lag_avg_ms`, `echo_lag_max_ms` | time from the write of a command to its echo |
| `eye_frames` | eye frames that sent at least one command |
| `mouth_frames` | mouth pictures sent |

## Input events and uevents

The input device `Mycroft Mark 1 faceplate` sends a key press and a key release for each firmware line with a key in this table. A knob turn gives one `KEY_VOLUMEUP` or `KEY_VOLUMEDOWN` tap for each encoder step. On the stock firmware a hold of 2 s opens the firmware menu.

| Firmware line | Key | Cause |
| :--- | :--- | :--- |
| `mycroft.stop` | `KEY_VOICECOMMAND` | knob click, sent after the release |
| `volume.up` | `KEY_VOLUMEUP` | knob turn clockwise |
| `volume.down` | `KEY_VOLUMEDOWN` | knob turn counter-clockwise |
| `mic.mute.toggle` | `KEY_MICMUTE` | thalovant firmware: knob hold for 3 s |
| `unit.shutdown` | `KEY_POWER` | menu item |
| `unit.reboot` | `KEY_RESTART` | menu item |
| `unit.setwifi` | `KEY_WPS_BUTTON` | menu item |

`systemd-logind` can act on `KEY_POWER` and `KEY_RESTART`, as its `HandlePowerKey=` and `HandleRebootKey=` settings say.

For each line from the firmware that is not a command echo or an `ok` answer, the driver also sends a `change` uevent for the serial device with the property `MARK1_EVENT=<line>`. This includes the lines with no key, for example `unit.enable-ssh`. The answer of the firmware to `system.version` is such a line too. Watch the events with `udevadm monitor --udev --property`.

A udev rule can act on an event. These rules start and stop `ssh.service` from the menu of the faceplate:

```
# /etc/udev/rules.d/98-mark1-events.rules
SUBSYSTEM=="serial", DRIVER=="mark1-faceplate", ENV{MARK1_EVENT}=="unit.enable-ssh", RUN+="/usr/bin/systemctl --no-block start ssh.service"
SUBSYSTEM=="serial", DRIVER=="mark1-faceplate", ENV{MARK1_EVENT}=="unit.disable-ssh", RUN+="/usr/bin/systemctl --no-block stop ssh.service"
```

Run `udevadm control --reload` after you add the rules.

## Firmware checks

The driver checks that the firmware answers. On the thalovant quiet line it sends `system.ping` every 10 s. On the stock line it sends `system.version` after 30 s without a line from the firmware. After two missed checks it resets the firmware, if `reset_on_hang` is set, and detects it again.

## Module parameters

| Parameter | Default | Use |
| :--- | :--- | :--- |
| `boot_animation` | 1 | at probe, eyes `breathe` and a mouth animation |
| `boot_color` | 0x0040ff | the first `pattern_color` |
| `boot_mouth` | random | with `boot_animation`: `random`, `think` or a name from `mouth_anims` |
| `boot_seed` | 0 | the seed of the boot mouth; 0 picks one at random |
| `reset_on_hang` | 1 | pulse the Arduino RESET (GPIO22) when the firmware does not answer |
| `watch_s` | 0 | thalovant 1.6 or later: the face sleeps after this many seconds without a command; 0 never. The `system.ping` that the driver sends every 10 s is a command. So with a value above 10, the face sleeps only after the driver stops sending, for example after a Pi crash or a shutdown |

---
[← Prev](install.md) · [Home](index.md) · [Next →](animations.md)
