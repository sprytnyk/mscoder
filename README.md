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

> [!IMPORTANT]
> **Back up the original firmware before you edit it.** Flashing a damaged
> file can leave your DME unusable.
>
> Enter the VIN stored in the DME under **Original VIN**. MSCoder replaces
> every exact match in the file, even outside the VIN records.
>
> - `WBADT43452G112233` follows the usual BMW VIN format.
> - `W0000000000000000` matched calibration data in all 12 full MS43 images I
>   tested. Replacing those bytes can corrupt the firmware copy.
> - `00000000000000000` matches empty space. MSCoder rejects it in both fields.
>
> If either VIN looks unusual, MSCoder shows the number of matches for the
> original VIN. Choose **No** if you're unsure. **Yes** replaces all matches
> this time only.
>
> Use MSCoder at your own risk. I take no responsibility for damage.

Use MSCoder to change the VIN in a BMW MS41, MS42 or MS43 when fitting a used
DME to your E36, E39 or E46. On MS42 and MS43, you can also copy the ISN
between two DMEs of the same type.

![MSCoder replacing a VIN, converting a VIN to hex, and copying an ISN with the IMMO bypass](assets/mscoder/tabs.gif)

## Features

- **File Replacer** (<kbd>Alt</kbd>+<kbd>1</kbd>) replaces the VIN and saves a
  copy of the firmware.
- **Converter** (<kbd>Alt</kbd>+<kbd>2</kbd>) converts a VIN to hex and back.
- **ISN Copier** (<kbd>Alt</kbd>+<kbd>3</kbd>) copies the ISN
  (Immobilizer Sequence Number) between MS42 or MS43 files of the same type.
  On supported versions, it can also apply or undo the IMMO bypass.
- **Checksum Corrector** (<kbd>Alt</kbd>+<kbd>4</kbd>) checks and corrects
  checksums on supported MS42 and MS43 firmware.
- **About** (<kbd>Alt</kbd>+<kbd>5</kbd>) shows the app version and credits.
  Opening it checks GitHub for a newer release and links to it if available.
  MSCoder remembers the result until you quit. If the check fails, reopen
  **About** to try again.

Choose **System**, **Light**, or **Dark** at the top right. MSCoder follows
your system theme by default and remembers your choice between launches.

Press <kbd>Ctrl</kbd>+<kbd>Q</kbd> to quit.
On macOS, <kbd>Cmd</kbd>+<kbd>Q</kbd> also works.

## Installation

Download MSCoder for your operating system from [Releases](https://github.com/sprytnyk/mscoder/releases).

On Linux, unpack `mscoder-linux-x64.tar.gz` and run `./mscoder`.

On Windows, unpack `mscoder-windows-x64.exe.zip` and run `mscoder.exe`. The file
is unsigned, so SmartScreen may ask for confirmation the first time you run it.
Click **More info**, then **Run anyway**.

On macOS, pick `macos-arm64` for Apple Silicon or `macos-x64` for Intel, and drag
`MSCoder.app` into Applications. The app isn't notarized, so macOS blocks it the first
time. Try to open it, then go to System Settings, open Privacy & Security and click
**Open Anyway**. Or run `xattr -dr com.apple.quarantine /Applications/MSCoder.app`.

To run MSCoder from source, use [uv](https://docs.astral.sh/uv/). It uses
Python 3.14 as specified in `.python-version`.

```bash
uv sync
uv run python -m mscoder
```

Run the tests with `make test`. To run Ruff and the tests before each commit, install the
hooks once with `uvx pre-commit install`.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the code behind each tab and how
to test changes without a firmware file.

## Compatibility

### IMMO bypass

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

The checksums cover the bytes that the IMMO bypass changes. The VIN and ISN
records fall outside those ranges. The first VIN starts at `0x3C4A` on MS42
and `0x3C40` on MS43.

**For MS42 0110C7, fix the checksums in MS4X Flasher after applying the bypass.**

If you have 0110C7 firmware, [email me](mailto:krlsv@pm.me). I'd like to see if
MSCoder can fix its checksums.

### File requirements

Use a full firmware image, 256 KiB for MS41 or 512 KiB for MS42 and MS43.
If several records contain the same VIN, MSCoder updates them all. Other VINs
stay unchanged.

In the ISN Copier, select the DME type for both files. MSCoder stops if either
file belongs to a different DME type. If it can't tell, it asks you to confirm
the type. Choose **No** if you're unsure.

When you copy the ISN, MSCoder reads the source file again and shows the ISN
it saved in the new file.

## Flashing requirements

### Updating the VIN on MS41

On a flashable MS41, the factory VIN is in a protected part of the firmware.
Desolder the flash chip and use a programmer to write the full firmware file
with the new VIN. Then solder the chip back onto the board.

I flashed the firmware to the chip myself and confirmed it worked. Changing the
VIN on MS41 does not require correcting the checksums.

[Diolum's MS41 guide](https://diolum.fr/reprogrammer-ms41-par-flash) shows the
process in photos. It's in French, and your browser can translate it.

Diolum's [MS41 ECU Tool](https://diolum.fr/ms41-ecu-tool-diolum) can read and
flash MS41 firmware, read fault codes and log live engine data. I haven't tested it myself.

### Flashing VIN and ISN changes on MS42 and MS43

Use boot mode to flash VIN and ISN changes on MS42 and MS43. After flashing, use
INPA to sync the VIN and ISN with EWS. [MS4X connection guide](https://www.ms4x.net/index.php?title=How_to_connect)

![Updated VIN](assets/examples/updated-vin.jpg)

### Syncing the VIN and ISN on MS43

Connect the OBD2 cable, turn the ignition key to position 2 and open INPA.

![INPA](assets/ews/1.webp)

Press <kbd>Shift</kbd>+<kbd>F7</kbd>, then choose "Engine > MS 43.0 for M54".

![MS43](assets/ews/2.webp)

You'll see the main menu.

![Main menu](assets/ews/3.webp)

Press <kbd>Shift</kbd>+<kbd>F6</kbd>.

![EWS](assets/ews/4.webp)

Press <kbd>F2</kbd>, then click **OK**.

![Reset](assets/ews/5.webp)

Press <kbd>F1</kbd>, then click **OK**.

![Sync](assets/ews/6.webp)

### Flashing the IMMO bypass

The bypass changes the program and calibration. Use **Full Write** in MS4X Flasher.
Boot mode is optional for the bypass alone. Use it if the file also has VIN or ISN
changes. With the bypass, the car can start with a VIN or ISN that doesn't match
the EWS. [MS4X Flasher](https://www.ms4x.net/index.php?title=MS4x_Flasher)

### Tested configurations

I tested MSCoder on a BMW E46 with an M54B30 engine and an MS43 running
firmware 430069. These combinations worked.

- VIN + ISN
- VIN + ISN + IMMO bypass
- ISN + IMMO bypass

## References

Thanks to the authors of these projects for making MSCoder possible.

- [pyms41](https://github.com/OpenMS41/pyms41)
- [MS4X Community Patchlist for MS42](https://www.ms4x.net/index.php?title=TunerPro_MS42_Community_Patchlist)
- [MS4X Community Patchlist for MS43](https://www.ms4x.net/index.php?title=TunerPro_MS43_Community_Patchlist)

I got the idea for MSCoder from [E46 Temperature Gauge Hex Generator v1.0](https://www.e46fanatics.com/threads/diy-changing-temperature-gauge-buffer-range-with-pa-soft-1-4.1013600/).

## License

MSCoder is available under the [MIT License](LICENSE).

The app icon, `assets/icon.svg`, is "Bmw" by Garuda Technology from
[SVG Repo](https://www.svgrepo.com/svg/452172/bmw). It has its own
[MIT License](assets/ICON-LICENSE.txt). BMW and the BMW logo are trademarks of
BMW AG. MSCoder isn't made or endorsed by BMW.

The dropdown arrows and the check mark in `assets/icons` are from
[Phosphor Icons](https://github.com/phosphor-icons/core), available under the
[MIT License](assets/icons/LICENSE.txt).
