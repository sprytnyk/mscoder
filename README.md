# MSCoder

![AI Generated](https://img.shields.io/badge/AI-generated-orange)

Edit VIN and ISN in BMW MS41/MS42/MS43 DME files. Handy for swapping a used DME into your E46, E39 or E36.

![MSCoder replacing a VIN, converting a VIN to hex, and copying an ISN with the IMMO bypass](assets/mscoder/tabs.gif)

> **⚠️ DISCLAIMER:** Modifying firmware carries risks, including the potential to brick your DME. **Always create a backup of your original firmware before making any modifications.** Use this tool at your own risk. I am not responsible for any damage.

Supported languages: 🇬🇧 English, 🇺🇦 Українська\
Supported platforms: Linux, macOS, Windows

It can convert a VIN to hex bytes and back, replace the VIN in a DME file, copy the ISN from one DME file to another, and apply an IMMO bypass patch.

## Features

- **VIN Replacer** (`Alt+1`): Replace VIN in MS41, MS42, and MS43 binary DME files
- **VIN Converter** (`Alt+2`): Convert between VIN string and hex bytes
- **ISN Copier** (`Alt+3`): Copy ISN (Immobilizer Sequence Number) between MS42 and MS43 firmware files, with optional IMMO bypass functionality
- **About** (`Alt+4`): Application information and credits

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

### Supported ECU Versions

IMMO bypass is supported for:
- **MS42** versions 0110C6 and 0110C7
- **MS43** version 430069

The bypass writes the same bytes as the "Immobilizer Bypass" patches in the MS4x community patchlists, MS42 v1.7.1 and MS43 v2.9.2. For MS43 that includes the DTC fix. If a file has only part of the bypass, for example the MS43 bypass without the DTC fix, MSCoder offers to finish it. If a file has other bytes where the bypass goes, MSCoder won't offer the bypass, so it can't write over another patch.

### File Requirements

**Only 512KB (MS42, MS43) or 256KB (MS41) firmware binary files should be used.**

### Flashing Requirements

**VIN + ISN flashing:**
- For MS42 and MS43: **Requires boot mode activation** (see [How to Connect](https://www.ms4x.net/index.php?title=How_to_connect))
- Does **NOT** require checksum correction in MS4X Flasher
- After flashing, VIN + ISN must be synced with EWS using INPA

![Updated VIN](assets/examples/updated-vin.jpg)

#### Example of sync for MS43:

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

**IMMO bypass flashing:**
- Can be flashed **without boot mode** by [MS4X Flasher](https://www.ms4x.net/index.php?title=MS4x_Flasher)
- Allows the car to start without matching VIN + EWS ISN
- **⚠️ CRITICAL: Requires checksum correction in MS4X Flasher after using this feature. Car will not start without proper checksum correction!**

![Checksum Correction](assets/examples/checksum-correction.png)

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
- [MS4X Community Patchlist](https://www.ms4x.net/index.php?title=TunerPro_MS43_Community_Patchlist)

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
