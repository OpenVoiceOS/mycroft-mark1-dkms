# Mouth animations
<!-- agent-hint
covers: the mouth framebuffer, the icons, the animations, their frame rates and the boot mouth
source: driver/mouth-anims.h, driver/mouth-icons.h, driver/mark1-faceplate.c (mouth_anim_default_ms, mk1_mouth_frame_ms, mk1_boot_mouth), docs/img/mouth-rate.csv
generated: no
verify: python3 docs/check_examples.py
see: faces.md
-->

The driver draws the mouth itself: a 32x8 framebuffer, named icons and 15 animations. This page tells how to use them and how fast each animation runs on the stock firmware.

## Example

```
cd /sys/bus/serial/drivers/mark1-faceplate/serial0-0
echo heart > mouth_icon
echo hscroll > mouth_anim
echo none > mouth_anim
```

## Framebuffer

The driver keeps a 32x8 picture of the mouth. `mouth_frame` reads and writes it as 64 hex digits: 32 columns from the left, one byte each. Bit 0 is the top row, and 1 is lit.

```
echo 0102040810204080804020100804020101020408102040808040201008040201 > mouth_frame
```

The driver sends a picture only when it differs from the picture on the mouth. It sends one `mouth.icon` command of 77 characters. The stock firmware takes at most 63 characters on a line, so the driver splits the command in two lines joined with `$`, as mycroft-core `mouth.py` does. The thalovant firmware 1.5 or later takes the command on one line.

## Icons

`echo heart > mouth_icon` shows a 32x8 icon from the table: `music plus heart hollow_heart skull dead_fish info arrow_left warning cross space_invader1 space_invader2 space_invader3 space_invader4 boat sunny partly_cloudy cloudy light_rain rain storm snow wind`.

`mouth_icon` also takes a firmware icon string of at most 95 characters. See [patterns.md](patterns.md).

## Animations

`mouth_anims` lists the names. Write a name to `mouth_anim` to start an animation, and `none` to stop it. A write to `mouth`, `mouth_text`, `mouth_viseme`, `mouth_lips` or `mouth_icon` also stops it. A write to `mouth_frame` does not stop it: the animation continues from the written picture.

| Name | Frame |
| :--- | :--- |
| `hscroll`, `vscroll` | moves the shown picture one column right, or one row down, with wrap; on an empty mouth it scrolls `space_invader1` |
| `leftright`, `updown`, `collision_box` | moves the shown picture and turns at the edges; on an empty mouth it moves a 3x3 block |
| `square_wave` | a square wave that moves right |
| `stray_dot` | one dot that bounces off the edges |
| `falling_dots` | up to 10 dots that fall from the top |
| `particle_box` | 5 dots that bounce off the edges (the dots do not hit each other) |
| `particle_shooter` | a shooter at the left edge fires dots to the right |
| `game_of_life` | Conway's game of life; random cells again when the board dies, stops or blinks for 5 frames |
| `langtons_ant` | Langton's ant on a torus from a random start |
| `langtons_oscillator`, `langtons_trail` | two ants in the centre; `langtons_trail` has one reversed ant |
| `elementary_automaton` | the Wolfram rule in `mouth_anim_rule` (0 to 255); each row enters at the bottom. The rule is 90 at probe, and the boot mouth `random` replaces it with a rule from the list in [Boot mouth](#boot-mouth) |

`mouth_anim_period_ms` sets the time between frames: 0 selects the default of the animation in the table below, and 40 to 5000 sets the same period for all. The driver uses the longer of this period and the time the link needs for one frame.

## Frame rates

On the stock firmware one frame is two lines of 33 and 59 bytes. The echo of each line is 10 bytes longer, so the echoes of one frame are 112 bytes. On the 9600 baud link that is 117 ms. The driver adds an estimate of 10 ms for the redraw, and allows a frame each 127 ms. The eye patterns use the same link, so a mouth animation slows the eye patterns.

![At the 40 ms period the mouth runs at about 7 frames each second; at the default periods with the eyes on breathe it runs at 3.4 to 4.7, and game_of_life at 0.12.](img/mouth-rate.png)

`img/plot_mouth_rate.py` makes this figure from `img/mouth-rate.csv`. `tools/measure-mouth.sh` writes that file from the `stats` counters. The measurements are from a Mark 1 with firmware 1.4.2. "Frames/s" counts only frames that changed the picture.

The script also reads `mouth_frame` 20 times, 0.2 s apart, at the 40 ms period. It counts the different pictures, so 20 is the maximum.

The `game_of_life` row was measured with a restart of the board after 20 still frames. The driver restarts it after 5.

| Animation | Default period (ms) | Frames/s, 40 ms | Different pictures in 20 samples, 40 ms | Frames/s, default | Eye frames/s, default | Bad echoes |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `hscroll` | 150 | 7.09 | 20 | 4.73 | 4.36 | 0 |
| `vscroll` | 250 | 7.09 | 8 | 3.86 | 5.72 | 0 |
| `leftright` | 150 | 7.09 | 17 | 4.73 | 4.36 | 0 |
| `updown` | 250 | 7.09 | 6 | 3.86 | 5.72 | 0 |
| `collision_box` | 150 | 7.09 | 20 | 4.73 | 4.36 | 0 |
| `square_wave` | 150 | 7.09 | 8 | 4.73 | 4.36 | 0 |
| `stray_dot` | 150 | 7.09 | 19 | 4.60 | 4.60 | 0 |
| `falling_dots` | 200 | 7.59 | 20 | 4.60 | 4.48 | 0 |
| `particle_box` | 150 | 7.09 | 20 | 4.60 | 4.48 | 0 |
| `particle_shooter` | 150 | 7.09 | 20 | 4.73 | 4.36 | 0 |
| `game_of_life` | 400 | 6.84 | 12 | 0.12 | 9.46 | 0 |
| `langtons_ant` | 150 | 7.09 | 20 | 4.60 | 4.48 | 0 |
| `langtons_oscillator` | 150 | 7.09 | 20 | 4.73 | 4.36 | 0 |
| `langtons_trail` | 150 | 7.09 | 20 | 4.73 | 4.36 | 0 |
| `elementary_automaton` | 300 | 7.09 | 20 | 3.36 | 6.72 | 0 |

The thalovant firmware at 19200 baud with quiet answers takes the frame as one line of 78 bytes: 41 ms on the link and 10 ms for the redraw.

## Boot mouth

With `boot_animation=1` (the default) the driver starts a mouth animation at probe. It runs until a write stops it, as [Animations](#animations) tells, or until the stage `ready` resets the mouth. [faces.md](faces.md) gives the condition for that stage. The parameter `boot_mouth` selects the animation:

- `random` (default): `game_of_life`, `elementary_automaton` with a rule from 30, 45, 73, 90, 105, 110, 150 and 182, or `langtons_ant`.
- `think`: the firmware `mouth.think`.
- a name from `mouth_anims`.

A name that is not in `mouth_anims` selects `game_of_life`. For an animation, the kernel log has the line `boot mouth <name>, rule <rule>, boot_seed=<seed>`. Add `mark1_faceplate.boot_seed=<seed>` to `cmdline.txt` to show that animation again. A write of `reset` to `mouth` stops the animation.

## Eye functions of ovos-mark1-utils

These are the nearest driver commands for the eye functions of `ovos-mark1-utils`:

| ovos-mark1-utils | Driver |
| :--- | :--- |
| `hue_spin` | `rainbow` |
| `saturation_spin` | `gradient` with `pattern_color2` = `ffffff` |
| `luminance_spin` | `gradient` with `pattern_color2` = `000000` |
| `blink_once` of one eye | `echo "blink l" > eyes` or `"blink r"` |

---
[← Prev](patterns.md) · [Home](index.md) · [Next →](faces.md)
