"""Record the README demo at assets/mscoder/tabs.gif.

Run `make gif`. It requires ffmpeg.

The script opens MSCoder offscreen in dark mode. It fills in VINs, selects test
firmware and clicks the tab buttons. It saves a frame after each step and shows
the files under /home/me/Documents.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication, QFileDialog, QLineEdit, QPushButton

from mscoder import theme
from mscoder.__main__ import MSCoder
from mscoder.utils.vin_codec import vin_to_bytes
from mscoder.widgets import StatusLabel
from tests.helpers import ISN, firmware

GIF = Path(__file__).resolve().parent.parent / "assets" / "mscoder" / "tabs.gif"
OLD_VIN = "WBADT43452G112233"
NEW_VIN = "WBAGN63452D123456"
SHOWN_DIRECTORY = "/home/me/Documents"


def make_files(directory: Path) -> dict[str, Path]:
    """Create the MS43 files used in the demo."""
    replacer = bytearray(firmware("MS43"))
    encoded_vin = vin_to_bytes(OLD_VIN)
    vin_offset = 0x3C40
    replacer[vin_offset : vin_offset + len(encoded_vin)] = encoded_vin
    checksum = bytearray(firmware("MS43"))
    checksum[0x3C24] ^= 0xFF
    checksum[0x10000] ^= 0xFF
    checksum[0x712C6] ^= 0xFF
    files = {
        "replacer": (directory / "MS43_430069_512KB.bin", bytes(replacer)),
        "source": (
            directory / "MS43_source_430056_512KB.bin",
            firmware("MS43", isn=ISN, version="430056"),
        ),
        "target": (directory / "MS43_430069_E46_M54B30.bin", firmware("MS43")),
        "checksum": (directory / "MS43_430069_checksums.bin", checksum),
    }
    for path, data in files.values():
        path.write_bytes(data)
    return {name: path for name, (path, _) in files.items()}


def record(app: QApplication, directory: Path) -> list[tuple[Path, float]]:
    """Save each step as a PNG and return the paths and display times."""
    files = make_files(directory)
    window = MSCoder()
    window.theme_selector.setCurrentIndex(window.theme_selector.findData("dark"))
    window.show()
    frames: list[tuple[Path, float]] = []
    selected: dict[QLineEdit, Path] = {}

    def snap(seconds: float) -> None:
        path = directory / f"{len(frames):04d}.png"
        for field, file in selected.items():
            field.setText(f"{SHOWN_DIRECTORY}/{file.name}")
        try:
            app.processEvents()
            window.grab().save(str(path))
        finally:
            for field, file in selected.items():
                field.setText(str(file))
        frames.append((path, seconds))

    def press(button: QPushButton) -> None:
        button.setDown(True)
        snap(0.25)
        button.setDown(False)

    def type_into(field: QLineEdit, text: str) -> None:
        field.setFocus()
        for end in range(2, len(text) + 2, 2):
            field.setText(text[:end])
            snap(0.06)

    def pick(button: QPushButton, field: QLineEdit, path: Path) -> None:
        press(button)
        QFileDialog.getOpenFileName = lambda *args, **kwargs: (str(path), "")
        button.click()
        selected[field] = path

    def run(button: QPushButton, status: StatusLabel) -> None:
        press(button)
        button.click()
        if status.property("kind") != "success":
            raise RuntimeError(f"{button.text()} didn't succeed: {status.text()}")

    real_dialog = QFileDialog.getOpenFileName
    try:
        # 1. VIN Replacer
        tab = window.replacer_tab
        window.tabs.setCurrentWidget(tab)
        tab.original_vin_input.setFocus()
        snap(0.8)
        type_into(tab.original_vin_input, OLD_VIN)
        snap(0.3)
        type_into(tab.replace_vin_input, NEW_VIN)
        snap(0.4)
        window.setFocus()
        pick(tab.btn_select_file, tab.file_path_input, files["replacer"])
        snap(0.9)
        run(tab.btn_process, tab.status)
        snap(2.4)

        # 2. VIN Converter
        tab = window.converter_tab
        window.tabs.setCurrentWidget(tab)
        tab.vin_input.setFocus()
        snap(0.8)
        type_into(tab.vin_input, NEW_VIN)
        snap(0.4)
        window.setFocus()
        run(tab.btn_to_hex, tab.status)
        snap(2.4)

        # 3. ISN Copier, with the immobiliser bypass
        tab = window.isn_copier_tab
        window.tabs.setCurrentWidget(tab)
        window.setFocus()
        snap(1.0)
        pick(tab.btn_select_source, tab.source_file_input, files["source"])
        snap(1.1)
        pick(tab.btn_select_target, tab.target_file_input, files["target"])
        if tab.isn_value_display.text() != ISN.hex().upper():
            raise RuntimeError(f"ISN preview failed: {tab.status.text()}")
        snap(1.1)
        tab.immobiliser_bypass_checkbox.setChecked(True)
        snap(0.8)
        run(tab.btn_process, tab.status)
        snap(2.4)

        # 4. Checksum Corrector
        tab = window.checksum_tab
        window.tabs.setCurrentWidget(tab)
        window.setFocus()
        snap(1.0)
        pick(tab.btn_select_file, tab.file_path_input, files["checksum"])
        if not tab.btn_process.isEnabled():
            raise RuntimeError(f"Checksum preview failed: {tab.status.text()}")
        snap(3.5)
        run(tab.btn_process, tab.status)
        snap(3.0)
    finally:
        QFileDialog.getOpenFileName = real_dialog
        window.close()
        window.deleteLater()
        QCoreApplication.sendPostedEvents(window, QEvent.Type.DeferredDelete)
    return frames


def write_gif(frames: list[tuple[Path, float]], gif: Path) -> None:
    """Use ffmpeg to make a GIF with one colour palette for all frames."""
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg isn't installed")
    lines = [f"file '{path}'\nduration {seconds}" for path, seconds in frames]
    # ffmpeg skips the last duration unless the last file is listed again
    lines.append(f"file '{frames[-1][0]}'")
    playlist = frames[0][0].parent / "frames.txt"
    playlist.write_text("\n".join(lines) + "\n", encoding="utf-8")
    palette = (
        "split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];"
        "[b][p]paletteuse=dither=none:diff_mode=rectangle"
    )
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0"]
        + ["-i", str(playlist), "-vf", palette, "-loop", "0", str(gif)],
        check=True,
    )


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("MSCoder")
    theme.install(app)
    with tempfile.TemporaryDirectory() as directory:
        output = Path(directory) / GIF.name
        write_gif(record(app, Path(directory)), output)
        shutil.copyfile(output, GIF)
    print(f"wrote {GIF}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
