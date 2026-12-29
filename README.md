<p align="center">
  <img src="assets/icon.svg" width="76" height="76" alt="">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/wordmark-dark.svg">
    <img src="assets/wordmark.svg" height="76" alt="MSCoder">
  </picture>
</p>

<h1 align="center">Edit VINs and copy ISNs in BMW DME files</h1>

<p align="center">
  <a href="https://github.com/sprytnyk/mscoder/releases/latest"><img src="https://img.shields.io/github/v/release/sprytnyk/mscoder?label=release&amp;color=007ec6" alt="Latest release"></a>
  <a href="#installation"><img src="https://img.shields.io/badge/platforms-Linux_%7C_macOS_%7C_Windows-6a737d" alt="Platforms: Linux, macOS, Windows"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-6a737d" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/AI-assisted-8250df" alt="AI-assisted">
  <img src="https://img.shields.io/badge/made_in-Ukraine-ffd700.svg?labelColor=0057b7" alt="Made in Ukraine">
  <br>
  <a href="https://github.com/sprytnyk/mscoder/actions/workflows/coverage.yml"><img src="https://img.shields.io/github/actions/workflow/status/sprytnyk/mscoder/coverage.yml?branch=main&amp;label=tests" alt="Test status"></a>
  <a href="https://github.com/sprytnyk/mscoder/actions/workflows/build.yml"><img src="https://img.shields.io/github/actions/workflow/status/sprytnyk/mscoder/build.yml?label=builds" alt="Build status"></a>
  <a href="https://codecov.io/gh/sprytnyk/mscoder"><img src="https://codecov.io/gh/sprytnyk/mscoder/branch/main/graph/badge.svg" alt="Linux test coverage"></a>
</p>

<p align="center">
  <a href="README.uk.md">Українська версія</a>
</p>

Edit the VIN in BMW MS41, MS42 and MS43 DME files. On MS42 and MS43, you can also
copy the ISN between files of the same DME type. Handy for swapping a used DME
into your E46, E39 or E36.

![MSCoder replacing a VIN, converting a VIN to hex, and copying an ISN with the IMMO bypass](assets/mscoder/tabs.gif)

> **⚠️ DISCLAIMER:** Modifying firmware carries risks, including the potential to brick your DME. **Always create a backup of your original firmware before making any modifications.** Use this tool at your own risk. I am not responsible for any damage.

Supported languages: 🇬🇧 English, 🇺🇦 Українська\
Supported platforms: Linux, macOS, Windows

MSCoder can convert a VIN to hex bytes and back. On supported MS42 and MS43
firmware versions, it can also apply an IMMO bypass patch and correct checksums.

## Features

- **VIN Replacer** (`Alt+1`): Replace VIN in MS41, MS42, and MS43 binary DME files
- **VIN Converter** (`Alt+2`): Convert between VIN string and hex bytes
- **ISN Copier** (`Alt+3`) copies the ISN (Immobilizer Sequence Number) between files
  of the same DME type, MS42 or MS43. It can also apply the IMMO bypass.
- **Checksum Corrector** (`Alt+4`): Check and correct checksums in supported files
- **About** (`Alt+5`): Application information and credits

## Installation

Download pre-built binaries for different distributions from the [Releases](https://github.com/sprytnyk/mscoder/releases) page.

On Linux, unpack `mscoder-linux-x64.tar.gz` and run `./mscoder`.

On Windows, unpack `mscoder-windows-x64.exe.zip` and run `mscoder.exe`. It isn't
code-signed, so SmartScreen may ask you to confirm the first start. Click More info, then
Run anyway.

On macOS, pick `macos-arm64` for Apple Silicon or `macos-x64` for Intel, and drag
`MSCoder.app` into Applications. The app isn't notarized, so macOS blocks it the first
time. Try to open it, then go to System Settings, open Privacy & Security and click Open
Anyway. Or run `xattr -dr com.apple.quarantine /Applications/MSCoder.app`.

Or run from source with [uv](https://docs.astral.sh/uv/). It picks Python 3.14 from
`.python-version`:

```bash
uv sync
uv run python -m mscoder
```

Run the tests with `make test`. To run ruff and the tests before each commit, install the
hooks once with `uvx pre-commit install`.

## Compatibility

### Supported Operations

- **VIN Editing**: MS41, MS42, MS43 DME binary files
- **ISN Copying with IMMO Bypass**: MS42, MS43 DME binary files

### Supported ECU versions

MSCoder can apply the IMMO bypass to MS42 versions 0110C6 and 0110C7, and to MS43
version 430069.

MSCoder uses the same bypass bytes as the MS4X community patchlists for MS42 v1.7.1
and MS43 v2.9.2. Both include the DTC fix. MSCoder can finish a partial bypass, such
as one that still needs the DTC fix. If it finds unexpected bytes at a patch address,
it skips the bypass.

MS43X firmware has no immobiliser, so the ISN Copier hides the bypass option.
I tested VIN editing on MS43X001, and it works the same way as on 430069 ([MS43X custom firmware](https://www.ms4x.net/index.php?title=MS43X_Custom_Firmware)).

### Checksums

The Checksum Corrector checks a file when you select it and shows the original and
corrected values. If any checksums differ, you can save a corrected timestamped copy.
If they are already correct, it does not save another file.

MSCoder fixes the boot, program and calibration checksums when it saves MS42 0110C6,
MS43 430069 or MS43X001 firmware. I checked all three versions against MS4X Flasher.
Every checksum matched.

The IMMO bypass changes bytes that the checksums cover. The VIN and ISN sit outside
those ranges. The VIN starts at `0x3C4A` on MS42 and `0x3C40` on MS43.

**For MS42 0110C7, fix the checksums in MS4X Flasher after applying the bypass.**

If you have 0110C7 firmware, [email me](mailto:krlsv@pm.me). I'd like to see if
MSCoder can fix its checksums.

### File requirements

Use a full 512 KiB image for MS42 or MS43 and a full 256 KiB image for MS41.
In the ISN Copier, select the DME type that matches both files. MSCoder blocks the
copy if it recognizes a file from the other DME type.

### Flashing requirements

#### Updating the VIN on MS41

On a flashable MS41, the factory VIN is in a protected part of the firmware.
Desolder the flash chip and use a programmer to write the full firmware file
with the new VIN. Then solder the chip back onto the board.

I flashed the firmware to the chip myself and confirmed it worked. Changing the
VIN on MS41 does not require correcting the checksums.

Diolum's guide shows the process in photos. It's in French, and your browser
can translate it. [MS41 flash guide](https://diolum.fr/reprogrammer-ms41-par-flash)

Diolum's tool can read and flash MS41 firmware, read fault codes, and log live
engine data[MS41 ECU Tool](https://diolum.fr/ms41-ecu-tool-diolum) (I haven't tested it myself).

#### Flashing VIN and ISN changes on MS42 and MS43

Use boot mode to flash VIN and ISN changes on MS42 and MS43. After flashing, use
INPA to sync the VIN and ISN with EWS. [MS4X connection guide](https://www.ms4x.net/index.php?title=How_to_connect)

![Updated VIN](assets/examples/updated-vin.jpg)

#### Syncing the VIN and ISN on MS43

Connect OBD2 cable, turn ignition to the 2nd position, and open INPA:
![INPA](assets/ews/1.webp)

Press Shift + F7, then choose "Engine > MS 43.0 for M54"
![MS43](assets/ews/2.webp)

You'll see the main menu:
![Tab](assets/ews/3.webp)

Press Shift + F6:
![EWS](assets/ews/4.webp)

Press F2, then click Ok:
![Reset](assets/ews/5.webp)

Press F1, then click Ok:
![Sync](assets/ews/6.webp)

#### Flashing the IMMO bypass

The bypass changes the program and calibration. Use **Full Write** in MS4X Flasher.
Boot mode is optional for the bypass alone. Use it if the file also has VIN or ISN
changes. With the bypass, the car can start with a VIN or ISN that doesn't match
the EWS. [MS4X Flasher](https://www.ms4x.net/index.php?title=MS4x_Flasher)

### Tested Configurations

This tool has been tested and proven to work on real hardware:
- **Platform**: BMW E46 with MS43 430069 on M54B30 engine
- **Tested combinations**:
  - VIN + ISN
  - VIN + ISN + bypass
  - ISN + bypass


## References

This project wouldn't exist without:

- [pyms41](https://github.com/OpenMS41/pyms41).
- [MS4X Community Patchlist for MS42](https://www.ms4x.net/index.php?title=TunerPro_MS42_Community_Patchlist)
- [MS4X Community Patchlist for MS43](https://www.ms4x.net/index.php?title=TunerPro_MS43_Community_Patchlist)

And it was inspired by [E46 Temperature Gauge Hex Generator v1.0](https://www.e46fanatics.com/threads/diy-changing-temperature-gauge-buffer-range-with-pa-soft-1-4.1013600/)

## License

MIT License - see [LICENSE](LICENSE) file for details.

The app icon, `assets/icon.svg`, is "Bmw" by Garuda Technology from
[SVG Repo](https://www.svgrepo.com/svg/452172/bmw), under its own MIT License; see
[assets/ICON-LICENSE.txt](assets/ICON-LICENSE.txt). BMW and the BMW logo are trademarks of
BMW AG. MSCoder isn't made or endorsed by BMW.

The dropdown arrows and the check mark in `assets/icons` are from
[Phosphor Icons](https://github.com/phosphor-icons/core), under the MIT License; see
[assets/icons/LICENSE.txt](assets/icons/LICENSE.txt).
