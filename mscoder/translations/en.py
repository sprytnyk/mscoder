"""English translations."""

# Common translations
COMMON = {
    "window_title": "MSCoder",
    "error_vin_characters": "Use only letters A–Z and digits 0–9 in the VIN.",
    "error_file": "File error: {0}",
    "tab_converter": "Converter",
    "tab_replacer": "File Replacer",
    "tab_isn_copier": "ISN Copier",
    "tab_checksum": "Checksum Corrector",
    "tab_about": "About",
    "theme": "Theme",
    "theme_system": "System",
    "theme_light": "Light",
    "theme_dark": "Dark",
}

# Converter tab
CONVERTER = {
    "title": "VIN Converter",
    "description": "Convert VIN strings to hex format and vice versa for BMW DMEs.",
    "vin_string": "VIN string:",
    "hex_bytes": "HEX bytes:",
    "btn_to_hex": "VIN to HEX",
    "btn_to_str": "HEX to VIN",
    "error_vin_characters": COMMON["error_vin_characters"],
    "error_vin_length": "Error: VIN must be 17 characters long",
    "error_hex_length": "Error: Hex must be 26 hex digits (13 bytes)",
    "error_hex_format": "Error: Invalid hex format",
    "error_hex_not_vin": "Error: These bytes aren't an encoded VIN",
    "ok": "OK",
    "supported": "Supported: MS41, MS42, MS43",
}

# File Replacer tab
REPLACER = {
    "title": "Replace a VIN in a firmware file",
    "description": "MSCoder replaces every exact match of the original VIN and saves a copy with a timestamp in the filename.",
    "original_vin": "Original VIN:",
    "replace_vin": "Replacement VIN:",
    "binary_file": "Full firmware image (256 KiB for MS41, 512 KiB for MS42 or MS43):",
    "btn_select": "Select File",
    "btn_process": "Update VIN",
    "select_file_title": "Select Binary File",
    "all_files": "All Files (*.*)",
    "file_selected": "File selected",
    "error_required": "Error: Enter both VINs and select a firmware file.",
    "error_vin_characters": COMMON["error_vin_characters"],
    "error_file": COMMON["error_file"],
    "error_original_length": "Error: The original VIN must contain exactly 17 characters.",
    "error_replace_length": "Error: The replacement VIN must contain exactly 17 characters.",
    "error_image_size": "Error: This file is {0} bytes. Select a full image of 256 KiB for MS41 or 512 KiB for MS42 or MS43.",
    "error_blank_vin": "A VIN of 17 zeros matches empty space in the firmware. Check both fields. Nothing was saved.",
    "confirm_vin_original": "The original VIN looks unusual for a BMW. A value like W0000000000000000 can match calibration data. Replacing those bytes can corrupt the firmware copy.\n\nOriginal VIN matches: {0}\nReplace all matches anyway?",
    "confirm_vin_replacement": "The replacement VIN looks unusual for a BMW. If you search for it later, you may also find unrelated firmware data.\n\nOriginal VIN matches: {0}\nReplace all matches with this VIN?",
    "confirm_vin_both": "Both VINs look unusual for a BMW. Either can match unrelated data. Replacing those bytes can corrupt the firmware copy.\n\nOriginal VIN matches: {0}\nReplace all matches anyway?",
    "cancelled": "VIN replacement cancelled. Nothing was saved.",
    "no_matches": "MSCoder couldn't find the original VIN in this file. Nothing was saved.",
    "success": "Successfully saved {1}. VIN replacements: {0}.",
    "supported": "Supported: MS41, MS42, MS43",
}

# ISN Copier tab
ISN_COPIER = {
    "title": "ISN Copier",
    "description": "Copy the ISN between full 512 KiB MS42 or MS43 firmware images.",
    "source_file": "Source file (read ISN from):",
    "target_file": "Target file (write ISN to):",
    "value_label": "ISN value from source:",
    "btn_select": "Select File",
    "btn_process": "Copy ISN to Target",
    "select_source_title": "Select Source Firmware File",
    "select_target_title": "Select Target Firmware File",
    "all_files": "All Files (*.*)",
    "source_selected": "Source file selected and ISN value read",
    "target_selected": "Target file selected",
    "error_required": "Error: Both source and target files are required",
    "error_image_size": "This file is {0} bytes. Choose a full 512 KiB image for MS42 or MS43.",
    "error_read_source": "Could not read the source file: {0}",
    "error_read_target": "Could not read the target file.",
    "error_file": COMMON["error_file"],
    "error_source_dme": "The source file is for {0}. You selected {1}.",
    "error_target_dme": "The target file is for {0}. You selected {1}.",
    "unknown_source": "Warning: MSCoder couldn't identify the source DME. Check the source file and DME type before copying.",
    "unknown_target": "Warning: MSCoder couldn't identify the target DME. Check the target file and DME type before copying.",
    "confirm_source": "MSCoder couldn't identify the source DME. If you choose the wrong type, MSCoder will read the ISN from the wrong address.\n\nIs the source file for {0}?",
    "confirm_target": "MSCoder couldn't identify the target DME. Choosing the wrong type can corrupt the firmware copy.\n\nIs the target file for {0}?",
    "success": "Success: ISN value {0} copied to target file. Saved to: {1}",
    "immobiliser_bypass": "Immobiliser bypass",
    "immobiliser_revert": "Revert immobiliser bypass",
    "immobiliser_finish": "Finish the half-done immobiliser bypass",
    "warning_unknown_patch_bytes": "Warning: This file has unexpected bytes at {addresses}, where the immobiliser bypass goes. Another patch may use that space, so MSCoder won't offer the bypass for this file. You can still copy the ISN.",
    "error_bypass_unsupported": "Error: This target file doesn't fit the immobiliser change. Its size, software version or patch state is wrong. MSCoder saved nothing. Choose the file again to check it.",
}

CHECKSUM_TAB = {
    "title": "Checksum Corrector",
    "description": "Check and correct checksums in full 512 KiB MS42 0110C6, MS43 430069 and MS43X001 files.",
    "file": "Firmware file:",
    "select": "Select File",
    "select_title": "Select Firmware File",
    "all_files": "All Files (*.*)",
    "correct": "Correct Checksums",
    "report": "Checksums for {0}",
    "original": "Original",
    "calculated": "Corrected",
    "boot": "Bootloader CRC16 Checksum",
    "program_low": "Program Monitor Checksum Part 1",
    "program_high": "Program Monitor Checksum Part 2",
    "program_crc": "Program CRC16 Checksum",
    "calibration_low": "Calibration Monitor Checksum Part 1",
    "calibration_high": "Calibration Monitor Checksum Part 2",
    "calibration_crc": "Calibration CRC16 Checksum",
    "unsupported": "Error: This firmware version is not supported. Nothing was saved.",
    "error": "Error: {0}. Nothing was saved.",
    "changes": "Some checksums need correction. Review the values before saving.",
    "valid": "OK: All checksums are correct. Nothing needs saving.",
    "changed": "Error: The file changed since it was checked. Select it again.",
    "saved": "Success: Corrected file saved to: {0}",
}

# Checksum messages, shared by the tabs that save DME files
CHECKSUMS = {
    "corrected": "Boot, program and calibration checksums are valid.",
    "input_program_mismatch": "The program checksum in the input file was wrong. MSCoder recalculated it from the program in the saved file.",
    "manual": "MSCoder can't correct the checksums for this version. Fix them in MS4X Flasher before flashing, or the engine won't start.",
    "error": "Error: MSCoder couldn't correct the checksums ({0}) and saved nothing. Check that the file is a full 512 KiB image.",
}

# About tab
ABOUT = {
    "title": "MSCoder",
    "author": 'Author: <a href="https://sprytnyk.dev">https://sprytnyk.dev</a><br>GitHub: <a href="https://github.com/sprytnyk/mscoder">https://github.com/sprytnyk/mscoder</a>',
    "version": "Version: {version}",
    "update_checking": "Checking for updates…",
    "update_none": "MSCoder is up to date",
    "update_newer": '<a href="{url}">MSCoder {version} is available on GitHub</a>',
    "update_failed": "Couldn't check for updates",
    "guide": (
        '<a href="https://github.com/sprytnyk/mscoder/blob/main/README.md">'
        "See the user guide for in-depth details</a>"
    ),
}
