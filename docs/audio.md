# Audio
<!-- agent-hint
covers: the codec driver mark1-audio, its fixed register values, its five controls, the capture filters and ovos-i2csound
source: driver/mark1-audio.c, driver/mark1-dsp.h, driver/mark1-dsp-coeffs.h, tests/test_dsp.c, driver/mark1-faceplate-overlay.dts, alsa/mark1-audio.conf, tools/check-audio.sh
generated: no
verify: python3 docs/check_examples.py
see: pins.md
-->

The module `mark1-audio` drives the WM8731 codec of the Mark 1. The kernel sets up the codec at probe. No userspace step sets the mixer.

## Example

```bash
amixer scontrols
amixer sset 'Voice Band' on
```

The first command lists the simple controls `Master`, `Capture`, `Hum Filter` and `Voice Band`. The second command turns on the voice band filter.

## Hardware

The WM8731 is on I2S, with control on I2C1 at address 0x1a. A 12.288 MHz crystal clocks the codec. The codec makes the bit clock and the frame clock. The overlay `mark1-faceplate` declares the codec and the card node `mycroft,mark1-sound`. The module `mark1-audio` drives both. The card name is `snd_rpi_proto`, so the ALSA card ID is `sndrpiproto`, as with `dtoverlay=proto-codec`. The card driver name is `mark1-audio`.

The overlay also removes the HDMI sound card, and `install.sh` changes `dtparam=audio=on` to `dtparam=audio=off`. The Pi then has no other sound card, so the codec is card 0 and the ALSA default, with no `/etc/asound.conf`.

## Shared default device

alsa-lib loads `/usr/share/alsa/cards/<card driver name>.conf` for each card. `install.sh` installs `alsa/mark1-audio.conf` there. The file makes the default PCM of the card shareable with no sound server:

- Playback: `plug` to `dmix`. Capture: `plug` to `dsnoop`.
- Both at 48 kHz, S32_LE, 2 channels, periods of 1024 frames, a buffer of 4096 frames.
- The IPC keys are 0x4d4b3150 and 0x4d4b3143, for group `audio` with mode 0660. So programs of different users in group `audio` share the card.

A `pcm.!default` in `~/.asoundrc` or `/etc/asound.conf`, for example the one of PipeWire, takes precedence over this file.

## Fixed values

At probe the driver resets the codec and writes these values. The output volume is the value that `ovos-i2csound` sets.

| Function | Value |
| :--- | :--- |
| Output volume | 107 of 127 (-14 dB), zero-cross on |
| Input | mic; line in muted and powered down |
| Output mixer | DAC on; line bypass and mic sidetone off |
| ADC high-pass filter | on |
| DAC de-emphasis | on: the 32 kHz setting at 8 and 32 kHz, the 48 kHz setting at 48 and 96 kHz |
| Sample rates | 8, 32, 48 and 96 kHz; the ALSA `plug` device converts other rates |

At shutdown the driver mutes the DAC and powers the codec down, so the speaker does not pop.

## Controls

| ALSA control | Range | Default |
| :--- | :--- | :--- |
| `Master Playback Volume` | 0..127, 1 dB steps | 107 |
| `Capture Volume` | -48..+30 dB, 1 dB steps, digital | 0 dB |
| `Capture Switch` | mic on or muted | on |
| `Hum Filter Switch` | 4th-order high-pass at 200 Hz | on |
| `Voice Band Switch` | 2nd-order band-pass, 150 Hz to 7 kHz | off |

The driver has no other control. The mic boost of the codec stays at 0 dB.

The raw value of `Capture Volume` is the gain in dB + 12, from -36 to 42. `amixer` also shows the dB value.

## Capture processing

The codec has no capture gain except a 20 dB mic boost. The driver applies the capture gain and the filters to the samples, in fixed point:

- The I2S DMA writes the samples to the ALSA buffer. When ALSA asks for the stream position, the driver gets the position from the DMA component, then processes in place the frames that the DMA finished since the last request. ALSA reports a frame to readers only after this step, so `read` and `mmap` readers get processed samples only.
- Each filter is a set of biquads with Q30 coefficients, a 64-bit accumulator and error feedback. Each channel has its own filter state. `prepare`, also after an overrun, resets the state. A filter that comes on starts from rest.
- The gain comes after the filters. The output saturates at full scale.
- The formats are S16_LE, S24_LE and S32_LE.

`tools/gen_dsp.py` writes the coefficients to `driver/mark1-dsp-coeffs.h`. `tests/test_dsp.c` compares the response of the fixed-point code with a double-precision reference:

| Filter | 50 Hz | 120 Hz | 300 Hz | 1 kHz | 4 kHz | 8 kHz |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Hum | -48.2 dB | -17.8 dB | -0.2 dB | 0 dB | 0 dB | 0 dB |
| Voice band | -19.1 dB | -5.4 dB | -0.3 dB | 0 dB | -0.4 dB | -4.6 dB |
| Both | -67.3 dB | -23.2 dB | -0.4 dB | 0 dB | -0.4 dB | -4.6 dB |

The values are the reference response at 48 kHz. The test requires the fixed-point response to be within 0.1 dB of the reference at 8, 32, 48 and 96 kHz. For a reference below -60 dB, the test accepts a fixed-point response below -55 dB. Build and run the test: `cc -O2 -o test_dsp tests/test_dsp.c -lm && ./test_dsp`.

## Check

Run the two check scripts as a normal user in the group `audio`. Stop all programs that use the codec first, for example a HiveMind satellite.

- `sh tools/check-filters.sh` records 3 s for each filter setting, with no playback.
- `sh tools/check-audio.sh` plays a tone, then records 3 s with the mic on and 3 s with the mic muted. It prints the RMS of each recording and of the 50 Hz band.

To find where a 50 Hz hum comes in, run `amixer sset 'Hum Filter' off` before `check-audio.sh`, because the filter removes most of the hum. If the hum stays when the mic is muted, it comes in after the mic input: the codec ground or the supply. If the hum goes away, it comes in through the mic or its cable. Then run `amixer sset 'Hum Filter' on`.

## Stock codec driver

`dtoverlay=mark1-faceplate,audio=off` leaves out the codec, its card and the HDMI change. Add `dtoverlay=proto-codec` to use the stock `snd-soc-rpi-proto` driver with the faceplate driver. `tools/ab-stock-audio.sh` makes this change and sets the mixer values of `ovos-installer`, for an A/B test. `tools/ab-our-audio.sh` undoes it. Run `tools/ab-our-audio.sh` before you run `install.sh` or `reload` again. If not, `config.txt` gets a second `dtoverlay=mark1-faceplate` line.

## ovos-i2csound

The script of [ovos-i2csound](https://github.com/OpenVoiceOS/ovos-i2csound) on its `dev` branch finds the loaded module `mark1_audio` or the registered faceplate driver. It then loads no overlay, sets no mixer control and writes nothing to the faceplate. The `main` branch does not have this check: do not use it on a Mark 1 with these drivers.

---
[← Prev](pins.md) · [Home](index.md) · [Next →](mark1-utils.md)
