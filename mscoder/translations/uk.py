"""Ukrainian translations."""

# Common translations
COMMON = {
    "window_title": "MSCoder",
    "language": "Мова:",
    "tab_converter": "Конвертер",
    "tab_replacer": "Заміна у файлі",
    "tab_isn_copier": "Копіювання ISN",
    "tab_checksum": "Контрольні суми",
    "tab_about": "Про програму",
}

# Converter tab
CONVERTER = {
    "title": "VIN Конвертер",
    "description": "Конвертувати VIN рядки у hex формат і навпаки для блоків BMW DME.",
    "vin_string": "VIN рядок:",
    "hex_bytes": "HEX байти:",
    "btn_to_hex": "РЯДОК → HEX",
    "btn_to_str": "HEX → РЯДОК",
    "error_vin_length": "Помилка: VIN повинен бути довжиною 17 символів",
    "error_hex_length": "Помилка: Hex повинен бути 26 hex цифр (13 байтів)",
    "error_hex_format": "Помилка: Невірний hex формат",
    "error_hex_not_vin": "Помилка: Ці байти не є закодованим VIN",
    "warning_decoded": "Попередження: Декодований VIN має {0} символів (очікується 17)",
    "ok": "OK",
    "supported": "Підтримується: MS41, MS42, MS43",
}

# File Replacer tab
REPLACER = {
    "title": "Заміна VIN у бінарних файлах",
    "description": "Знайти та замінити VIN HEX у бінарному файлі. Змінений файл буде збережено з UTC datetime суфіксом.",
    "original_vin": "Оригінальний VIN (рядок):",
    "replace_vin": "VIN для заміни (рядок):",
    "binary_file": "Бінарний файл (512kb для MS42/MS43, 256kb для MS41):",
    "btn_select": "Вибрати файл",
    "btn_process": "Оновити VIN",
    "select_file_title": "Виберіть бінарний файл",
    "all_files": "Всі файли (*.*)",
    "file_selected": "Файл вибрано",
    "error_required": "Помилка: Всі поля обов'язкові",
    "error_original_length": "Помилка: Оригінальний VIN повинен бути довжиною 17 символів",
    "error_replace_length": "Помилка: VIN для заміни повинен бути довжиною 17 символів",
    "no_matches": "Співпадінь не знайдено у файлі",
    "success": "Успішно: {0} рядків замінено. Збережено у: {1}",
    "supported": "Підтримується: MS41, MS42, MS43",
}

# ISN Copier tab
ISN_COPIER = {
    "title": "Копіювання ISN",
    "description": "Копіюйте ISN між повними образами прошивок MS42 або MS43 розміром 512 КіБ.",
    "source_file": "Вхідний файл (зчитати ISN з):",
    "target_file": "Кінцевий файл (записати ISN в):",
    "value_label": "Значення ISN з вхідного файлу:",
    "btn_select": "Вибрати файл",
    "btn_process": "Копіювати ISN в файл",
    "select_source_title": "Виберіть вхідний файл прошивки",
    "select_target_title": "Виберіть кінцевий файл прошивки",
    "all_files": "Всі файли (*.*)",
    "source_selected": "Вхідний файл вибрано та значення ISN зчитано",
    "target_selected": "Кінцевий файл вибрано",
    "error_required": "Помилка: Потрібні обидва файли (вхідний та кінцевий)",
    "error_image_size": "Цей файл має розмір {0} Б. Виберіть повний образ MS42 або MS43 на 512 КіБ.",
    "error_source_dme": "Вхідний файл призначений для {0}. Ви вибрали {1}.",
    "error_target_dme": "Кінцевий файл призначений для {0}. Ви вибрали {1}.",
    "success": "Успішно: значення ISN {0} скопійовано в кінцевий файл. Збережено у: {1}",
    "immobiliser_bypass": "Вимкнення імобілайзера",
    "immobiliser_revert": "Відновити імобілайзер",
    "immobiliser_finish": "Завершити частково зроблене вимкнення імобілайзера",
    "warning_unknown_patch_bytes": "Попередження: У цьому файлі незвичні байти за адресою {addresses}, де має бути вимкнення імобілайзера. Можливо, там уже інший патч, тому MSCoder не пропонує вимкнення для цього файлу. ISN можна скопіювати й так.",
    "error_bypass_unsupported": "Помилка: Цей кінцевий файл не підходить для зміни іммобілайзера. Не той розмір, версія ПЗ або стан патчу. MSCoder нічого не зберіг. Виберіть файл ще раз, щоб перевірити його.",
}

CHECKSUM_TAB = {
    "title": "Виправлення контрольних сум",
    "description": "Перевірте та виправте контрольні суми повних файлів на 512 КіБ: MS42 0110C6, MS43 430069 та MS43X001.",
    "file": "Файл прошивки:",
    "select": "Вибрати файл",
    "select_title": "Виберіть файл прошивки",
    "all_files": "Всі файли (*.*)",
    "correct": "Виправити контрольні суми",
    "report": "Контрольні суми для {0}",
    "original": "Початкове значення:",
    "calculated": "Виправлене значення:",
    "boot": "CRC16 завантажувача",
    "program_low": "Контрольна сума монітора програми, частина 1",
    "program_high": "Контрольна сума монітора програми, частина 2",
    "program_crc": "CRC16 програми",
    "calibration_low": "Контрольна сума монітора калібрування, частина 1",
    "calibration_high": "Контрольна сума монітора калібрування, частина 2",
    "calibration_crc": "CRC16 калібрування",
    "unsupported": "Помилка: Ця версія прошивки не підтримується. Нічого не збережено.",
    "error": "Помилка: {0}. Нічого не збережено.",
    "changes": "Деякі контрольні суми потрібно виправити. Перевірте значення перед збереженням.",
    "valid": "OK: Усі контрольні суми правильні. Зберігати нічого не потрібно.",
    "changed": "Помилка: Файл змінився після перевірки. Виберіть його знову.",
    "saved": "Успішно: Виправлений файл збережено у: {0}",
}

# Checksum messages, shared by the tabs that save DME files
CHECKSUMS = {
    "corrected": "Контрольні суми завантажувача, програми та калібрування правильні.",
    "input_program_mismatch": "У вхідному файлі була неправильна контрольна сума програми. MSCoder перерахував її за даними програми у збереженому файлі.",
    "manual": "MSCoder не може виправити контрольні суми цієї версії прошивки. Виправте їх у MS4X Flasher перед записом, інакше двигун не запуститься.",
    "error": "Помилка: MSCoder не зміг виправити контрольні суми ({0}) й нічого не зберіг. Перевірте, чи файл містить повний образ на 512 КіБ.",
}

# About tab
ABOUT = {
    "title": "MSCoder",
    "author": 'Автор: <a href="https://sprytnyk.dev">https://sprytnyk.dev</a><br>GitHub: <a href="https://github.com/sprytnyk/mscoder">https://github.com/sprytnyk/mscoder</a>',
    "version": "Версія: {version}",
    "guide": (
        '<a href="https://github.com/sprytnyk/mscoder/blob/main/README.uk.md">'
        "Докладніше в посібнику користувача</a>"
    ),
}
