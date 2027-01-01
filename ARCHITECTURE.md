# Working on MSCoder

The [main window](mscoder/__main__.py) creates the five tabs and shares one
[FileRepository](mscoder/repository.py) between the three services that read
firmware files. It passes each service to its tab. The tab connects its buttons
to a [controller](mscoder/controllers.py), which reads the form fields, calls
the service and shows the results. The services work without Qt.

Each service tells the repository which image sizes it accepts. The VIN
replacer accepts 256 and 512 KiB. The copier and checksum corrector require
512 KiB. The repository checks the open file's size before reading, reads at
most one extra byte and rejects a different byte count.

The tabs report read errors as soon as you select a file. Controllers pass
the message and its kind to the status label so changing a translation
doesn't change the colour.

## Where to make a change

| Change | Start here |
| --- | --- |
| [File Replacer](mscoder/tabs/replacer.py) | [VinService.replace](mscoder/services/vin.py) checks both VINs, counts exact matches across the full image and asks for confirmation if either VIN looks unusual. |
| [Converter](mscoder/tabs/converter.py) | [vin.py](mscoder/services/vin.py) handles text and hex input. The [VIN codec](mscoder/utils/vin_codec.py) packs 17 characters into 13 bytes and decodes them. Both VIN tabs use it. |
| [ISN Copier](mscoder/tabs/copier.py) | [CopierService](mscoder/services/copier.py) checks the source and target. [dme.py](mscoder/utils/dme.py) defines the ISN addresses, firmware versions and immobiliser patches for each DME. |
| [Checksum Corrector](mscoder/tabs/checksum.py) | [ChecksumService](mscoder/services/checksum.py) builds the preview and checks the file again before saving. [checksums.py](mscoder/utils/checksums.py) defines the layouts and calculates each sum. |
| [About](mscoder/tabs/about.py) | Selecting the tab starts a [GitHub release check](mscoder/releases.py). [updates.py](mscoder/services/updates.py) compares the release tag with the [app version](mscoder/__init__.py). The tab keeps successful results and retries failures on the next visit. |
| Theme | [ThemeSelector](mscoder/theme.py) applies the palette and stylesheet. Only System follows OS theme changes. [settings_path](mscoder/paths.py) puts `sprytnyk.dev/MSCoder/settings.ini` under the user’s config directory on Linux, Application Support on macOS, or roaming AppData on Windows. |
| Shared controls and messages | [widgets.py](mscoder/widgets.py) defines the file buttons, status line and confirmation dialog. [theme.py](mscoder/theme.py) sets their appearance. Keep the [English](mscoder/translations/en.py) and [Ukrainian](mscoder/translations/uk.py) messages in sync. |

## How MSCoder saves a copy

When you click **Copy ISN to Target**, the copier reads both files again. It
uses the current source ISN, even if the file changed after selection. It writes
the ISN into a copy of the target in memory and checks the patch sites before
applying or undoing a bypass.

The copier and VIN replacer both call [save_edit](mscoder/services/__init__.py).
If MSCoder knows the checksum layout, it corrects and verifies the checksums
before saving. A failed check stops the save. For other versions, MSCoder
leaves the checksums alone. For example, MSCoder can change the bypass on
MS42 0110C7, but the user must correct the checksums in MS4X Flasher.

The Checksum Corrector keeps the original and corrected bytes in memory.
Before saving, it rereads the file. If any byte changed since the preview,
the user must select the file again.

All three services use [paths.py](mscoder/paths.py) to create a timestamped
copy beside the original. If that name already exists, MSCoder adds a number.

## Test a change

Run `make test` from the project root. Use the [window fixture](tests/conftest.py)
for tests that need the tabs wired together. [MemoryRepository](tests/test_services.py)
lets you supply input bytes and inspect saved copies without writing files.
[helpers.py](tests/helpers.py) builds test images with checksum tables.

For firmware changes, check which bytes changed in the [VIN](tests/test_replacer.py),
[ISN](tests/test_copier.py) and [checksum](tests/test_checksums.py) tests.
The [workflow tests](tests/test_workflows.py) cover changes to the ISN source
after selection. The [checksum tab tests](tests/test_checksum_tab.py) cover
changes after preview and two saves within the same second.
