"""English translations."""

# Common translations
COMMON = {
    "window_title": "MSCoder",
    "language": "Language:",
    "tab_converter": "Converter",
    "tab_replacer": "File Replacer",
    "tab_isn_copier": "ISN Copier",
    "tab_checksum": "Checksum Corrector",
    "tab_about": "About",
}

# Converter tab
CONVERTER = {
    "title": "VIN Converter",
    "description": "Convert VIN strings to hex format and vice versa for BMW DMEs.",
    "vin_string": "VIN string:",
    "hex_bytes": "HEX bytes:",
    "btn_to_hex": "STR → HEX",
    "btn_to_str": "HEX → STR",
    "error_vin_length": "Error: VIN must be 17 characters long",
    "error_hex_length": "Error: Hex must be 26 hex digits (13 bytes)",
    "error_hex_format": "Error: Invalid hex format",
    "error_hex_not_vin": "Error: These bytes aren't an encoded VIN",
    "warning_decoded": "Warning: Decoded VIN is {0} chars (expected 17)",
    "ok": "OK",
    "supported": "Supported: MS41, MS42, MS43",
}

# File Replacer tab
REPLACER = {
    "title": "VIN Replacer for Binary Files",
    "description": "Find and replace VIN hex patterns in binary files. The modified file will be saved with a UTC datetime suffix.",
    "original_vin": "Original VIN (string):",
    "replace_vin": "Replacement VIN (string):",
    "binary_file": "Binary file (512kb for MS42/MS43, 256kb for MS41):",
    "btn_select": "Select File",
    "btn_process": "Update VIN",
    "select_file_title": "Select Binary File",
    "all_files": "All Files (*.*)",
    "file_selected": "File selected",
    "error_required": "Error: All fields are required",
    "error_original_length": "Error: Original VIN must be 17 characters long",
    "error_replace_length": "Error: Replacement VIN must be 17 characters long",
    "no_matches": "No matches found in file",
    "success": "Success: {0} occurrence(s) replaced. Saved to: {1}",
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
    "error_source_dme": "The source file is for {0}. You selected {1}.",
    "error_target_dme": "The target file is for {0}. You selected {1}.",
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
    "guide": (
        '<a href="https://github.com/sprytnyk/mscoder/blob/main/README.md">'
        "See the user guide for in-depth details</a>"
    ),
}
