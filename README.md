# daisy-apps

Ready-to-flash audio firmware for [Electrosmith Daisy](https://www.electro-smith.com/daisy) hardware: effects, instruments, loopers, SD-card players and a hardware diagnostic.

Each firmware is one program for one board. Flash one, and the board becomes that device until you flash another.

## Supported boards

| Board | Name in files | Controls |
|---|---|---|
| Daisy Patch (Eurorack) | `patch` | 4 knobs with CV, encoder, OLED screen, 2 gate in, MIDI in, 2 CV out, gate out |
| patch.init() (Eurorack) | `patch_init` | 4 knobs + 4 CV in, 2 gate in, button, toggle, 1 LED, 2 CV out, gate out |
| Daisy Pod (desktop) | `pod` | 2 knobs, encoder, 2 buttons, 2 RGB LEDs, MIDI in |

The Daisy Patch is the main target. It is the only board with a screen, so every parameter is visible there.

## Available firmware

"Tested" means confirmed on that board. Everything else compiles for all three boards but has not run on a device yet.

### Effects

| Firmware | What it does | Tested |
|---|---|---|
| `passthrough` | Audio in to audio out, with a level meter. Use it to check your wiring. | patch |
| `delay` | Stereo delay synced to the tempo. | patch |
| `qdelay` | Delay with clean, diffused and ducking modes. GPLv3. | patch |
| `reverb` | Three reverbs in one: plate, hall and Greyhole. | patch |
| `gigaverb` | Large, long-tail reverb. | patch |
| `chorus` | Stereo chorus. | patch |
| `filter` | Two independent filters, one per channel. | patch |
| `glitch` | Lo-fi, circuit-bent noise with 12 algorithms. GPLv3. | patch |

### Instruments

These play from a MIDI keyboard, a trigger into gate 1, or a V/Oct CV.

| Firmware | What it does | Tested |
|---|---|---|
| `voice` | Synth voice into a filter. Makes sound with no input. | patch |
| `reso` | Resonator and plucked string (Mutable Instruments Rings). | no |
| `mosc` | 24-model oscillator (Mutable Instruments Plaits). | no |
| `edrums` | Four-voice Euclidean drum machine. Saves kits to flash. | patch |

### Loopers and granular

| Firmware | What it does | Tested |
|---|---|---|
| `granular` | Spotykach granular looper. Known issue: silent on the Patch. | no |
| `graincloud` | Variant of `granular` with a different grain engine. | no |

### SD card players and recorders

These need a FAT32 SD card with audio on it. See [SD cards](#sd-cards).

| Firmware | What it does | Tested |
|---|---|---|
| `radio` | Switches between "stations" of audio files, like Radio Music. | no |
| `tape` | Two tape decks that play and record to the card. | no |
| `shuttle` | Tape with varispeed and reverse; four tracks in memory. | no |
| `softcut` | Two-deck overdub looper. | no |
| `pstretch` | Extreme time-stretch (PaulStretch). | no |
| `bard` | Long-form audio player (audiobooks, talks) that remembers its place. | no |

### Live coding

These run a patch written in an audio language, loaded from the SD card. Eight slots per card; hold the encoder and turn knob 1 to switch.

| Firmware | What it does | Tested |
|---|---|---|
| `csound` | Runs [Csound](https://csound.com) `.csd` patches. | pod |
| `chuck` | Runs [ChucK](https://chuck.stanford.edu) `.ck` programs. | pod |

Example patches are in [`examples/csound/`](examples/csound/) and [`examples/chuck/`](examples/chuck/).

### Tools

| Firmware | What it does | Tested |
|---|---|---|
| `diag` | Hardware test. Shows knobs, gates, MIDI, SD card, audio levels and memory on screen. Flash this first if something does not work. | patch |

## Download

Get firmware from the [Releases page](https://github.com/shakfu/daisy-apps/releases). Files are named:

```
daisy-<firmware>-<board>-<version>.bin      e.g. daisy-reverb-patch-0.2.0.bin
```

Download the single `.bin` you want, or `daisy-apps-<version>-<board>.zip` for every firmware for one board.

## Flash

1. **Install a Daisy bootloader once.** Every firmware here needs one. If your board already runs other bootloader-based apps, skip this step.
2. **Enter bootloader mode.** Hold BOOT, tap RESET, release BOOT.
3. **Flash** with the [Daisy Web Programmer](https://flash.daisy.audio/) in Chrome or Edge: choose the `.bin` on the "File Upload" tab and click FLASH.

Each release's notes give the full steps, including the `dfu-util` command line. To install the bootloader you currently need a source checkout and `make program-boot` (see [`app/README.md`](app/README.md)).

## Controls

On the Daisy Patch, the four knobs control the current page of parameters. Turn the encoder to change page. Click it for actions such as record and play. The full panel map is in [`app/README.md`](app/README.md#panel-daisy-patch).

Knobs use "pickup": after a page change, a knob does nothing until you turn it past the parameter's current value. This stops values from jumping.

## SD cards

Use a FAT32 card and insert it before power-on. Each firmware reads its own folder at the card root:

| Firmware | Folder |
|---|---|
| `csound` / `chuck` | `csound/0.csd` .. `7.csd` / `chuck/0.ck` .. `7.ck` |
| `radio` | `radio/<bank>/` |
| `tape` | `tapes/` |
| `shuttle`, `softcut`, `pstretch` | `shuttle/`, `softcut/`, `pstretch/` |
| `bard` | `bard/<shelf>/` |

The WAV format matters, and a wrong file is skipped without any error:

- `tape`, `shuttle`, `softcut`: mono 32-bit float, 48 kHz.
- `radio`, `pstretch`, `bard`: mono 16-bit PCM.

Details are in [`examples/README.md`](examples/README.md). From a source checkout, `make sd-card SD=/Volumes/<card>` fills a card with test content, and `make sd-verify SD_OUT=/Volumes/<card>` checks your own files.

## Licensing

MIT, except `qdelay` and `glitch`. Those include GPLv3 code, so their binaries are distributed under GPLv3. See [`src/engine/qdelay/NOTICE.md`](src/engine/qdelay/NOTICE.md) and [`src/engine/glitch/NOTICE.md`](src/engine/glitch/NOTICE.md).

## Building from source

```
scripts/fetch_libs.sh                  # once: libDaisy + DaisySP
cd app && make ENGINE=reverb BOARD=patch
```

You need the `arm-none-eabi` GCC toolchain ([Daisy setup guide](https://daisy.audio/tutorials/cpp-dev-env/)). Repo layout, the Csound/ChucK builds, tests, CI and releases are in [`docs/dev/building.md`](docs/dev/building.md). Changes are in [`CHANGELOG.md`](CHANGELOG.md).
