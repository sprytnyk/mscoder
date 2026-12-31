from pathlib import Path
from typing import TYPE_CHECKING

from .services import SavedEdit
from .services.checksum import ChecksumService, Preview, SourceChanged
from .services.copier import Change, CopierService, TargetReadError, UnsupportedChange
from .services.vin import (
    BlankVin,
    InvalidHexFormat,
    InvalidHexLength,
    InvalidVinImageSize,
    InvalidVinLength,
    UnconfirmedVin,
    VinService,
    decode_hex,
    encode_hex,
)
from .utils.checksums import ChecksumError, ChecksumStatus, ImageSizeError
from .utils.dme import Dme, WrongDme

if TYPE_CHECKING:
    from .tabs import ChecksumTab, IsnCopierTab, VinConverterTab, VinReplacerTab


def edit_message(
    tab: VinReplacerTab | IsnCopierTab,
    output: SavedEdit,
    value: int | str,
    *,
    manual: bool = False,
) -> str:
    message = tab.t["success"].format(value, output.path.name)
    if output.checksums is not ChecksumStatus.UNSUPPORTED:
        note = tab.checksum_text[output.checksums]
    elif manual:
        note = tab.checksum_text["manual"]
    else:
        return message
    return f"{message} {note}"


class ConverterController:
    def __init__(self, view: VinConverterTab):
        self.view = view

    def to_hex(self) -> None:
        tab = self.view
        try:
            text = encode_hex(tab.vin_input.text())
        except InvalidVinLength:
            tab.status.setText(tab.t["error_vin_length"])
        except ValueError as error:
            tab.status.setText(f"Error: {error}")
        else:
            tab.hex_input.setText(text)
            tab.status.setText(tab.t["ok"])

    def to_vin(self) -> None:
        tab = self.view
        try:
            vin = decode_hex(tab.hex_input.text())
        except InvalidHexLength:
            tab.status.setText(tab.t["error_hex_length"])
        except InvalidHexFormat:
            tab.status.setText(tab.t["error_hex_format"])
        except ValueError:
            tab.status.setText(tab.t["error_hex_not_vin"])
        else:
            tab.vin_input.setText(vin)
            tab.status.setText(tab.t["ok"])


class ReplacerController:
    def __init__(self, view: VinReplacerTab, service: VinService):
        self.view = view
        self.service = service

    def replace(self) -> None:
        tab = self.view
        old = tab.original_vin_input.text().strip()
        new = tab.replace_vin_input.text().strip()
        path = tab.file_path_input.text().strip()
        if not old or not new or not path:
            tab.status.setText(tab.t["error_required"])
            return

        try:
            result = self.service.replace(Path(path), old, new, confirm=tab.confirm_vin)
        except InvalidVinLength as error:
            tab.status.setText(tab.t[f"error_{error.field}_length"])
        except InvalidVinImageSize as error:
            tab.status.setText(tab.t["error_image_size"].format(error.size))
        except BlankVin:
            tab.status.setText(tab.t["error_blank_vin"])
        except UnconfirmedVin:
            tab.status.setText(tab.t["cancelled"])
        except ChecksumError as error:
            tab.status.setText(tab.checksum_text["error"].format(error))
        except (ValueError, OSError) as error:
            tab.status.setText(f"Error: {error}")
        else:
            if result is None:
                tab.status.setText(tab.t["no_matches"])
            else:
                tab.status.setText(edit_message(tab, result.output, result.occurrences))


class ChecksumController:
    def __init__(self, view: ChecksumTab, service: ChecksumService):
        self.view = view
        self.service = service
        self.preview: Preview | None = None
        self.message: tuple[str, tuple[str, ...]] | None = None

    def _status(self, key: str, *args: str) -> None:
        self.message = key, args
        self.view.status.setText(self.view.t[key].format(*args))

    def refresh(self) -> None:
        if self.preview is not None:
            self.view.show_report(self.preview)
        if self.message:
            key, args = self.message
            self._status(key, *args)

    def select(self, path: str) -> None:
        tab = self.view
        tab.file_path_input.setText(path)
        tab.report.clear()
        tab.btn_process.setEnabled(False)
        self.preview = None
        try:
            self.preview = self.service.preview(Path(path))
        except (OSError, ChecksumError) as error:
            self._status("error", str(error))
            return
        if self.preview is None:
            self._status("unsupported")
            return
        tab.show_report(self.preview)
        changed = self.preview.changed
        tab.btn_process.setEnabled(changed)
        self._status("changes" if changed else "valid")

    def save(self) -> None:
        if self.preview is None:
            return
        try:
            output = self.service.save(self.preview)
        except SourceChanged:
            self._status("changed")
        except OSError as error:
            self._status("error", str(error))
            return
        else:
            self._status("saved", output.name)
        self.view.btn_process.setEnabled(False)


class CopierController:
    def __init__(self, view: IsnCopierTab, service: CopierService):
        self.view = view
        self.service = service

    @property
    def dme(self) -> Dme:
        return Dme(self.view.dme_selector.currentText())

    def _image_error(self, error: ImageSizeError | WrongDme) -> str:
        if isinstance(error, ImageSizeError):
            return self.view.t["error_image_size"].format(error.size)
        if error.detected is None:
            return self.view.t[f"unknown_{error.role}"]
        return self.view.t[f"error_{error.role}_dme"].format(
            error.detected, error.selected
        )

    def _read_source(self, path: str) -> bool:
        tab = self.view
        try:
            value = self.service.source_isn(Path(path), self.dme)
        except (ImageSizeError, WrongDme) as error:
            tab.status.setText(self._image_error(error))
        except OSError as error:
            tab.status.setText(f"Error reading file: {error}")
        else:
            tab.isn_value_display.setText(value.hex().upper())
            tab.status.setText(tab.t["source_selected"])
            return True
        tab.isn_value_display.clear()
        return False

    def _inspect_target(self, path: str) -> str | None:
        tab = self.view
        tab.reset_options()
        try:
            state, unknown = self.service.inspect_target(Path(path), self.dme)
        except TargetReadError:
            return None
        except (ImageSizeError, WrongDme) as error:
            return self._image_error(error)
        if unknown:
            addresses = ", ".join(f"0x{address:05X}" for address in unknown)
            return tab.t["warning_unknown_patch_bytes"].format(addresses=addresses)
        tab.show_options(state)
        return None

    def select_source(self, path: str) -> None:
        self.view.source_file_input.setText(path)
        self._read_source(path)

    def select_target(self, path: str) -> None:
        tab = self.view
        tab.target_file_input.setText(path)
        warning = self._inspect_target(path)
        if warning:
            tab.status.setText(warning)
            return
        source = tab.source_file_input.text().strip()
        if source and not self._read_source(source):
            return
        tab.status.setText(tab.t["target_selected"])

    def change_dme(self) -> None:
        tab = self.view
        source = tab.source_file_input.text().strip()
        target = tab.target_file_input.text().strip()
        if source:
            self._read_source(source)
        if target:
            warning = self._inspect_target(target)
            if warning:
                tab.status.setText(warning)

    def _selected_change(self) -> Change:
        if self.view.immobiliser_bypass_checkbox.isChecked():
            return Change.APPLY
        if self.view.immobiliser_revert_checkbox.isChecked():
            return Change.REVERT
        return Change.KEEP

    def copy(self) -> None:
        tab = self.view
        source = tab.source_file_input.text().strip()
        target = tab.target_file_input.text().strip()
        if not source or not target:
            tab.status.setText(tab.t["error_required"])
            return

        change = self._selected_change()
        tab.isn_value_display.clear()
        try:
            result = self.service.copy(
                Path(source), Path(target), self.dme, change, confirm=tab.confirm_family
            )
        except (ImageSizeError, WrongDme) as error:
            tab.status.setText(self._image_error(error))
        except UnsupportedChange:
            tab.status.setText(tab.t["error_bypass_unsupported"])
        except ChecksumError as error:
            tab.status.setText(tab.checksum_text["error"].format(error))
        except TargetReadError:
            tab.status.setText("Error reading target file")
        except OSError as error:
            tab.status.setText(f"File error: {error}")
        else:
            value = result.value.hex().upper()
            tab.isn_value_display.setText(value)
            message = edit_message(
                tab, result.output, value, manual=change is not Change.KEEP
            )
            tab.status.setText(message)
            tab.immobiliser_bypass_checkbox.setChecked(False)
            tab.immobiliser_revert_checkbox.setChecked(False)
