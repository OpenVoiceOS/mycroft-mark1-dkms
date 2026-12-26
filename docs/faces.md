# Boot and shutdown faces
<!-- agent-hint
covers: what the face shows from probe to power-off, the boot stage units and how to delay the ready face
source: systemd/mark1-stage@.service, systemd/mark1-stage-ready.service, driver/mark1-faceplate.c (mk1_stages, mk1_stage_frame, stage_store, mk1_boot_mouth, mk1_probe, mk1_shutdown)
generated: no
verify: python3 docs/check_examples.py
see: protocol.md
-->

The driver draws each face from probe to power-off. A systemd unit only tells the driver which boot stage the system reached.

| When | Eyes | Mouth |
| :--- | :--- | :--- |
| driver probe | `breathe` in `boot_color` (0040ff) | a mouth animation (`boot_mouth=random`) |
| `stage` `local-fs` | `progress` 20 %, 0040ff on 000010, 1500 ms | not changed |
| `stage` `sysinit` | `progress` 40 %, 0040ff | not changed |
| `stage` `basic` | `progress` 55 %, 0040ff | not changed |
| `stage` `network-online` | `progress` 75 %, 00c0c0 | not changed |
| `stage` `multi-user` | `progress` 90 %, 00c0c0 | not changed |
| `stage` `ready` | `solid` 706569 | `reset`, which stops the boot animation |
| userspace writes a pattern or a mouth | as written | as written |
| kernel shutdown, reboot or power-off | `solid` ffa000, brightness 255 to 20 in 10 steps of 0.2 s, then `off` | text `bye`, then `mouth.reset` |

The attribute `stage` takes `local-fs`, `sysinit`, `basic`, `network-online`, `multi-user` or `ready`. The driver queues the stages. Each stage stays on screen for at least 1.5 s, and the face only moves forward: a write of an earlier stage has no effect.

A stage changes the face only while the eye pattern is `breathe` or `progress`. When a program sets another pattern, the stages do not change the face. The driver checks the eye pattern only: `ready` resets the mouth while the pattern is `breathe` or `progress`.

With `boot_animation=0` the driver draws nothing at probe, and the stages do not draw. The eyes keep what the firmware shows. After power-on the firmware spins them. After a normal reboot they stay dark, because the shutdown hook blanks them.

## Units

The template unit `mark1-stage@.service` writes its instance name to `/sys/bus/serial/devices/serial0-0/stage` after the target of the same name. `install.sh` makes each of these targets want its instance: `sysinit`, `local-fs`, `basic`, `network-online` and `multi-user`. `mark1-stage-ready.service` writes `ready` after `multi-user.target`. A unit does nothing when the attribute does not exist.

The driver and these units need only the OS. A program such as [ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1) can change the face after boot, but the boot faces do not need it.

## Shutdown

The Arduino stays powered after the Pi stops, so the shutdown hook of the driver ends with a dark face. A module unload or an unbind makes the face dark with no goodbye.

## Boot mouth

For an animation, the kernel log has the line `boot mouth <name>, rule <rule>, boot_seed=<seed>`. Add `mark1_faceplate.boot_seed=<seed>` to `cmdline.txt` to show that animation again. [animations.md](animations.md) lists the boot mouth choices.

## Delay the ready face

A systemd drop-in `mark1-stage-ready.service.d/*.conf` can delay `ready`, for example until a voice assistant is up. Without a drop-in, the unit writes `ready` after `multi-user.target`.

```ini
# /etc/systemd/system/mark1-stage-ready.service.d/wait.conf
[Service]
ExecStartPre=/usr/local/bin/wait-for-assistant
```

`wait-for-assistant` is a program that you write. `install.sh` keeps the drop-in, and `uninstall.sh` removes it.

---
[← Prev](animations.md) · [Home](index.md) · [Next →](protocol.md)
