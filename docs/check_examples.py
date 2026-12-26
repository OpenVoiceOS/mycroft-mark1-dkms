"""Compare the tables, lists and numbers of the documents with the source files.

The script reads each source file as text. It runs no code of the drivers.
Run: python3 docs/check_examples.py (exit 1 on a difference).
"""
import cmath
import csv
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []
compared = {}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def same(page, what, doc, code):
    compared[page] = compared.get(page, 0) + 1
    if doc != code:
        errors.append(f"{page}: {what}: document {doc!r}, source {code!r}")


def has(page, what, text, needle):
    same(page, what, needle in text, True)


def table(page, text, first_header):
    """The rows of the first table whose first header cell is first_header."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith(f"| {first_header} |"):
            rows = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    return rows
                rows.append([c.strip() for c in row.strip("|").split("|")])
            return rows
    errors.append(f"{page}: no table with the header {first_header!r}")
    return []


def ticks(cell):
    return re.findall(r"`([^`]+)`", cell)


def number(pattern, text):
    return int(re.search(pattern, text).group(1), 0)


drv = read("driver/mark1-faceplate.c")
snd = read("driver/mark1-audio.c")
overlay = read("driver/mark1-faceplate-overlay.dts")
install = read("driver/install.sh")
uninstall = read("driver/uninstall.sh")
rootsh = read("mark1-root.sh")
alsa = read("alsa/mark1-audio.conf")
pages = sorted(p.name for p in (ROOT / "docs").glob("*.md"))

patterns = re.findall(r'\[PAT_\w+\] = \{ "([a-z-]+)"', drv)
anims = re.findall(r'"(\w+)"', re.search(r"mouth_anim_names\[\] = \{(.*?)\};", drv, re.S).group(1))
periods = {n.lower(): int(v) for n, v in re.findall(r"\[ANIM_(\w+)\] = (\d+)", drv)}
icons = re.findall(r'\{ "(\w+)", \{ 0x', read("driver/mouth-icons.h"))
access = {n: {"RW": "read, write", "RO": "read", "WO": "write"}[m]
          for m, n in re.findall(r"static DEVICE_ATTR_(RW|RO|WO)\((\w+)\);", drv)}
listed = re.findall(r"&dev_attr_(\w+)\.attr,", drv)
stages = re.findall(r'\{ "([\w-]+)", 0x([0-9a-f]{6}), (\d+) \}', drv)
keys = re.findall(r'\{ "([\w.]+)", (KEY_\w+) \}', drv)
params = dict(re.findall(r"^static [\w *]+?(\w+)(?: = [^;]+)?;\nmodule_param\((\1)", drv, re.M))
fw = {n: (int(line), int(ms)) for n, line, ms in
      re.findall(r"fw_(\w+) = \{[^}]*?,\s*(\d+), (\d+)\s*\};", drv, re.S)}
text_prefix = number(r"#define TEXT_PREFIX\s+(\d+)", drv)
echo_extra = number(r"#define ECHO_EXTRA\s+(\d+)", drv)
set_one = number(r"#define SET_ONE_MS\s+(\d+)", drv)
cmd_max = number(r"#define CMD_MAX\s+(\d+)", drv)
baud = number(r"#define DEFAULT_BAUD\s+(\d+)", drv)
quiet_baud = number(r"#define QUIET_BAUD\s+(\d+)", drv)
render_ms = number(r"#define MOUTH_RENDER_MS\s+(\d+)", drv)
split = number(r"#define ICON_SPLIT\s+(\d+)", drv)
mouth_w = number(r"#define MOUTH_W\s+(\d+)", drv)

# every page: each value that a documented shell line writes to an attribute is valid
values = {"pattern": patterns, "mouth_anim": anims, "mouth_icon": icons}
for name, text in [("README.md", read("README.md"))] + [(p, read(f"docs/{p}")) for p in pages]:
    for block in re.findall(r"```bash\n(.*?)```", text, re.S):
        for value, attr in re.findall(r'^\s*echo "?([^"\n>]+?)"? > (\w+)$', block, re.M):
            same(name, f"`echo {value} > {attr}` names a writable attribute", attr in access, True)
            if attr in values:
                same(name, f"{value} is a value of {attr}", value in values[attr], True)
        for attr in re.findall(r"^\s*cat (\w+)$", block, re.M):
            same(name, f"`cat {attr}` names an attribute", attr in access, True)

# README.md
readme = read("README.md")
shown = re.search(r"```text\n(.*?)\n```", readme, re.S).group(1)
same("README.md", "output of `cat patterns`", shown.split(), patterns)
for page in pages:
    if page != "index.md":
        has("README.md", f"links docs/{page}", readme, f"](docs/{page})")
package = re.search(r'PACKAGE_NAME="([\w-]+)"', read("driver/dkms.conf")).group(1)
has("README.md", "DKMS package name", readme, f"`{package}`")

# docs/index.md
index = read("docs/index.md")
rows = [re.match(r"\[([\w.-]+)\]", r[0]).group(1) for r in table("index.md", index, "Page")]
same("index.md", "page table", sorted(rows), [p for p in pages if p != "index.md"])
icon_len = 11 + 2 + 2 * mouth_w
line1, line2 = split + 2, len("mouth.icon=$") + icon_len - split + 1
echo_bytes = line1 + line2 + 2 * echo_extra
has("index.md", "bytes of echo for one mouth picture", index, f"{echo_bytes} bytes")
has("index.md", "link rate", index, f"{baud} baud")

# docs/install.md
inst = read("docs/install.md")
same("install.md", "root steps", sorted(ticks(r[0])[0] for r in table("install.md", inst, "Step")),
     sorted(re.findall(r"^\t(\w+)\)", rootsh, re.M)))
for path in ["/etc/asound.conf", "/etc/asound.conf.mark1-orig", "/etc/modprobe.d/mark1-faceplate.conf",
             "/usr/local/sbin/mark1-faceplate", "/usr/local/sbin/mark1-audio",
             "/etc/udev/rules.d/91-mark1-audio.rules",
             "/etc/systemd/system/mark1-stage@ready.service.d"]:
    has("install.md", f"documents {path}", inst, path)
    has("install.md", f"uninstall.sh deletes or restores {path}", uninstall, path)
has("install.md", "install.sh runs uninstall.sh --keep-config", install, "sh ./uninstall.sh --keep-config")
has("install.md", "install.sh needs miniuart-bt", install, "grep -qx 'dtoverlay=miniuart-bt'")

# docs/patterns.md
pat = read("docs/patterns.md")
documented = {}
for block in pat.split("| Attribute | Access |")[1:]:
    for line in block.splitlines()[2:]:
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line.strip("|").split("|")]
        documented[ticks(cells[0])[0]] = cells[1].replace(", pollable", "")
same("patterns.md", "attributes and their access", documented, {n: access[n] for n in listed})
row = next(r for r in table("patterns.md", pat, "Attribute") if r[0] == "`patterns`")
same("patterns.md", "pattern names", ticks(row[2])[0].split(), patterns)
defaults = {}
for name in params:
    value = re.search(rf"^static [\w *]+?{name}(?: = ([^;]+))?;$", drv, re.M).group(1) or "0"
    defaults[name] = {"true": "1", "false": "0"}.get(value, value.strip('"'))
same("patterns.md", "module parameters and defaults",
     {ticks(r[0])[0]: r[1] for r in table("patterns.md", pat, "Parameter")}, defaults)
same("patterns.md", "firmware lines and keys",
     [(ticks(r[0])[0], ticks(r[1])[0]) for r in table("patterns.md", pat, "Firmware line")], keys)
counters = re.findall(r"(\w+) %u", re.search(r'"(commands %u.*?)",', drv, re.S).group(1).replace("\\n", " "))
same("patterns.md", "stats counters",
     [t for r in table("patterns.md", pat, "Counter") for t in ticks(r[0])], counters)
low, high = number(r"#define PERIOD_MIN_MS\s+(\d+)", drv), number(r"#define PERIOD_MAX_MS\s+(\d+)", drv)
has("patterns.md", "pattern period range", pat, f"{low} to {high}")
low = number(r"#define MOUTH_PERIOD_MIN_MS\s+(\d+)", drv)
high = number(r"#define MOUTH_PERIOD_MAX_MS\s+(\d+)", drv)
has("patterns.md", "mouth period range", pat, f"{low} to {high}")
has("patterns.md", "icon string limit", pat, f"at most {cmd_max - 1} characters")
spin_max = number(r"!n \|\| n > (\d+)", drv)
has("patterns.md", "spin time limit", pat, f"1 to {spin_max}")
has("patterns.md", "text limits", pat,
    f"It is {fw['stock'][0] - text_prefix} characters on the stock firmware and on thalovant 1.4.3, "
    f"and {fw['thalovant_15'][0] - text_prefix} on thalovant 1.5 and later.")
rule = read("driver/99-mark1-faceplate.rules")
for name, mode in access.items():
    if "write" in mode:
        same("patterns.md", f"the udev rule covers {name}", len(re.findall(rf'%S%p/{name}(?=[\s"])', rule)), 2)

# docs/animations.md
ani = read("docs/animations.md")
names = ticks(re.search(r"shows a 32x8 icon from the table: (.*)", ani).group(1))[0].split()
same("animations.md", "icon names", names, icons)
frames = table("animations.md", ani, "Name")
same("animations.md", "animation names", sorted(n for r in frames for n in ticks(r[0])), sorted(anims[1:]))
measured = {ticks(r[0])[0]: r[1:] for r in table("animations.md", ani, "Animation")}
data = list(csv.DictReader(read("docs/img/mouth-rate.csv").splitlines()))
same("animations.md", "rows of the frame-rate table", sorted(measured), sorted(r["anim"] for r in data))
for r in data:
    same("animations.md", f"frame rates of {r['anim']}", measured.get(r["anim"]),
         [str(periods[r["anim"]]), r["fast_fps"], r["fast_distinct"], r["def_fps"], r["def_eye_fps"],
          str(max(int(r["fast_bad"]), int(r["def_bad"])))])
rules = re.search(r"rules\[\] = \{ ([\d, ]+) \}", drv).group(1)
has("animations.md", "boot mouth rules", ani, "rule from " + " and ".join(rules.rsplit(", ", 1)))
stock_ms = math.ceil(echo_bytes * 10 * 1000 / baud)
has("animations.md", "two lines", ani, f"two lines of {line1} and {line2} bytes")
has("animations.md", "stock frame time", ani, f"{echo_bytes} bytes. On the {baud} baud link that is {stock_ms} ms")
has("animations.md", "stock frame period", ani, f"each {stock_ms + render_ms} ms")
quiet_ms = math.ceil((icon_len + 1) * 10 * 1000 / quiet_baud)
has("animations.md", "quiet frame time", ani, f"one line of {icon_len + 1} bytes: {quiet_ms} ms")

# docs/faces.md
faces = read("docs/faces.md")
rows = {ticks(r[0])[1]: r[1] for r in table("faces.md", faces, "When") if r[0].startswith("`stage`")}
same("faces.md", "stage names", list(rows), [s[0] for s in stages])
for name, color, value in stages[:-1]:
    has("faces.md", f"progress and colour of {name}", rows.get(name, ""), f"{value} %, {color}")
has("faces.md", "ready colour", rows.get("ready", ""), stages[-1][1])
hold = number(r"#define STAGE_HOLD_MS\s+(\d+)", drv)
has("faces.md", "stage hold", faces, f"at least {hold / 1000:g} s")
targets = re.search(r"^for t in (.*); do$", install, re.M).group(1).split()
for target in targets:
    has("faces.md", f"target {target} wants its unit", faces, f"`{target}`")
fade = [int(v) for v in re.search(r"fade\[\] = \{ ([\d, ]+) \}", drv).group(1).split(",")]
has("faces.md", "goodbye fade", faces, f"brightness {fade[0]} to {fade[-1]} in {len(fade)} steps")

# docs/protocol.md
proto = read("docs/protocol.md")
for command, size, cost, rate in table("protocol.md", proto.split("## Link budget")[1], "Command"):
    command = ticks(command)[0]
    work = set_one if command.startswith("eyes.set") else fw["stock"][1]
    wire = (len(command) + echo_extra + 1) * 10 / baud * 1000
    same("protocol.md", f"cost of {command}", [size, cost, rate],
         [str(len(command)), f"{int(wire + 0.5)} ms + {work} ms", f"{int(1000 / (wire + work))} each second"])
has("protocol.md", "line rate", proto, f"{baud} baud")

# docs/firmware.md
firm = read("docs/firmware.md")
feat = {r[0]: r[1:3] for r in table("firmware.md", firm, "Feature")}
same("firmware.md", "longest line", feat.get("Longest line"),
     [f"{fw['stock'][0]} characters", f"{fw['thalovant_15'][0]} characters"])
same("firmware.md", "time for all eye pixels", feat.get("Time that the driver allows to change all eye pixels"),
     [f"{fw['stock'][1]} ms", f"{fw['thalovant_15'][1]} ms"])
has("firmware.md", "quiet baud", firm, str(quiet_baud))
version_wait = number(r"#define VERSION_WAIT_MS\s+(\d+)", drv)
keepalive = number(r"#define KEEPALIVE_MS\s+(\d+)", drv)
fade_max = number(r"#define FADE_MAX_MS\s+(\d+)", drv)
has("firmware.md", "version wait", firm, f"{version_wait / 1000:g} s")
has("firmware.md", "ping period", firm, f"every {keepalive // 1000} s")
has("firmware.md", "longest fade", firm, f"at most {fade_max} ms")

# docs/pins.md
pins = read("docs/pins.md")
for needle in ('compatible = "mycroft,mark1-faceplate"', f"current-speed = <{baud}>"):
    has("pins.md", f"documents {needle}", pins, needle)
    has("pins.md", f"the overlay holds {needle}", overlay, needle)
has("pins.md", "reset GPIO", overlay, "reset-gpios = <&gpio 22 1>")
for line in ("dtparam=audio=off", "dtoverlay=miniuart-bt", "dtoverlay=mark1-faceplate"):
    has("pins.md", f"documents {line}", pins, line)
    has("pins.md", f"install.sh handles {line}", install, line)

# docs/audio.md
audio = read("docs/audio.md")
controls = re.findall(r'"([\w ]+ (?:Volume|Switch))"', re.search(
    r"mk1a_controls\[\] = \{(.*?)\n\};", snd, re.S).group(1))
rows = {ticks(r[0])[0]: r[1:] for r in table("audio.md", audio, "ALSA control")}
same("audio.md", "control names", list(rows), controls)
out_vol = number(r"#define OUT_VOL\s+(\d+)", snd)
tlv_min = int(re.search(r"out_tlv, (-?\d+), 100", snd).group(1))
has("audio.md", "output volume", audio, f"{out_vol} of 127 ({(tlv_min + 100 * out_vol) // 100} dB)")
same("audio.md", "Master default", rows.get("Master Playback Volume", ["", ""])[1], str(out_vol))
gain_min = int(re.search(r"gain_tlv, (-?\d+), 100", snd).group(1)) // 100
coeffs = read("driver/mark1-dsp-coeffs.h")
steps = len(re.findall(r"\d+", re.search(r"mk1_dsp_gain\[\] = \{(.*?)\}", coeffs, re.S).group(1)))
has("audio.md", "capture range", rows.get("Capture Volume", [""])[0], f"{gain_min}..+{gain_min + steps - 1} dB")
filters_on = re.search(r"atomic_set\(&a->filters, (.*?)\);", snd).group(1)
same("audio.md", "Hum Filter default", rows.get("Hum Filter Switch", ["", ""])[1],
     "on" if "MK1_HUM" in filters_on else "off")
same("audio.md", "Voice Band default", rows.get("Voice Band Switch", ["", ""])[1],
     "on" if "MK1_VOICE" in filters_on else "off")
rates = [int(v) for v in re.search(r"mk1_dsp_rates\[\] = \{ ([\d, ]+) \}", coeffs).group(1).split(",")]
has("audio.md", "sample rates", audio, ", ".join(str(r // 1000) for r in rates[:-1]) + f" and {rates[-1] // 1000} kHz")
q30 = 1 << 30
block = coeffs.split("/* 48000 Hz */")[1].split("},\n\t{")[0]
stages48 = [[int(v) / q30 for v in m.split(",")] for m in re.findall(r"\{ (-?\d+(?:, -?\d+){4}) \}", block)][:4]
response = table("audio.md", audio, "Filter")
freqs = [50, 120, 300, 1000, 4000, 8000]
for row, used in zip(response, ((0, 1), (2, 3), (0, 1, 2, 3))):
    for freq, cell in zip(freqs, row[1:]):
        z = cmath.exp(-2j * math.pi * freq / 48000)
        gain = 1.0
        for i in used:
            b0, b1, b2, a1, a2 = stages48[i]
            gain *= abs((b0 + b1 * z + b2 * z * z) / (1 + a1 * z + a2 * z * z))
        want = round(20 * math.log10(gain), 1) + 0.0
        same("audio.md", f"{row[0]} at {freq} Hz", float(cell.split()[0]), want)
for key in re.findall(r"ipc_key (0x[0-9a-f]+)", alsa):
    has("audio.md", f"IPC key {key}", audio, key)
for name, unit in (("period_size", "periods of {} frames"), ("buffer_size", "buffer of {} frames")):
    has("audio.md", name, audio, unit.format(number(rf"{name} (\d+)", alsa)))

# docs/mark1-utils.md
utils = read("docs/mark1-utils.md")
for attr in ("mouth_icon", "mouth_anim"):
    has("mark1-utils.md", f"names {attr}", utils, f"`{attr}`")
    same("mark1-utils.md", f"{attr} is an attribute", attr in access, True)
has("mark1-utils.md", "icon string limit", utils, f"at most {cmd_max - 1} characters")

for page, count in compared.items():
    print(f"{page}: {count} comparisons")
for error in errors:
    print("DIFFERENT", error)
print(f"{sum(compared.values())} comparisons, {len(errors)} differences")
sys.exit(1 if errors else 0)
