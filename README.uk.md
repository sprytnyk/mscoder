<p align="center">
  <img src="assets/icon.svg" width="76" height="76" alt="">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/wordmark-dark.svg">
    <img src="assets/wordmark.svg" height="76" alt="MSCoder">
  </picture>
</p>

<h1 align="center">Редагуйте VIN і копіюйте ISN у файлах BMW DME</h1>

<p align="center">
  <a href="https://github.com/sprytnyk/mscoder/releases/latest"><img src="https://img.shields.io/github/v/release/sprytnyk/mscoder?label=release&amp;color=007ec6" alt="Останній випуск"></a>
  <a href="#встановлення"><img src="https://img.shields.io/badge/platforms-Linux_%7C_macOS_%7C_Windows-6a737d" alt="Платформи: Linux, macOS, Windows"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-6a737d" alt="Ліцензія MIT"></a>
  <img src="https://img.shields.io/badge/AI-assisted-8250df" alt="Створено за допомогою ШІ">
  <img src="https://img.shields.io/badge/made_in-Ukraine-ffd700.svg?labelColor=0057b7" alt="Створено в Україні">
  <br>
  <a href="https://github.com/sprytnyk/mscoder/actions/workflows/coverage.yml"><img src="https://img.shields.io/github/actions/workflow/status/sprytnyk/mscoder/coverage.yml?branch=main&amp;label=tests" alt="Стан тестів"></a>
  <a href="https://github.com/sprytnyk/mscoder/actions/workflows/build.yml"><img src="https://img.shields.io/github/actions/workflow/status/sprytnyk/mscoder/build.yml?label=builds" alt="Стан збірки"></a>
  <a href="https://codecov.io/gh/sprytnyk/mscoder"><img src="https://codecov.io/gh/sprytnyk/mscoder/branch/main/graph/badge.svg" alt="Покриття коду тестами в Linux"></a>
</p>

<p align="center">
  <a href="README.md">English version</a>
</p>

MSCoder редагує VIN у файлах прошивок BMW DME MS41, MS42 і MS43. Для MS42 і MS43
можна також скопіювати ISN між файлами прошивок блоків одного типу. Програма
стане в пригоді, якщо ставите вживаний блок DME на E46, E39 або E36.

![Демо MSCoder. Заміна VIN, перетворення VIN у hex, копіювання ISN із вимкненням імобілайзера та виправлення контрольних сум](assets/mscoder/tabs.gif)

> **⚠️ Увага.** Зміни в прошивці можуть вивести DME з ладу. **Перед кожною зміною зберігайте копію оригінальної прошивки.** Користуйтеся програмою на власний ризик. Я не відповідаю за пошкодження.

Є дві мови інтерфейсу, 🇬🇧 англійська та 🇺🇦 українська.\
Програма працює в Linux, macOS і Windows.

MSCoder переводить VIN із тексту в hex і навпаки. У деяких версіях прошивок MS42
і MS43 він також може вимкнути імобілайзер патчем і виправити контрольні суми.

## Можливості

- **Заміна у файлі** (`Alt+1`) замінює VIN у бінарних файлах DME MS41, MS42 і MS43.
- **Конвертер** (`Alt+2`) переводить VIN із тексту в байти у форматі hex і навпаки.
- **Копіювання ISN** (`Alt+3`) копіює ISN (Immobilizer Sequence Number) між файлами одного
  типу DME. Підтримує MS42 і MS43. На цій вкладці також можна вимкнути імобілайзер.
- **Контрольні суми** (`Alt+4`) перевіряє й виправляє контрольні суми в підтримуваних файлах.
- **Про програму** (`Alt+5`) показує інформацію про програму та її автора.

## Встановлення

Завантажте готову збірку для своєї системи зі сторінки [Releases](https://github.com/sprytnyk/mscoder/releases).

У Linux розпакуйте `mscoder-linux-x64.tar.gz` і запустіть `./mscoder`.

У Windows розпакуйте `mscoder-windows-x64.exe.zip` і запустіть `mscoder.exe`. Файл без
цифрового підпису, тому SmartScreen може попросити підтвердити перший запуск.
Натисніть **More info**, а потім **Run anyway**.

У macOS виберіть `macos-arm64` для Apple Silicon або `macos-x64` для Intel. Перетягніть
`MSCoder.app` у папку Applications. Програма не має нотаризації Apple, тож macOS заблокує
перший запуск. Спробуйте відкрити програму, потім у System Settings перейдіть до Privacy &
Security і натисніть **Open Anyway**. Або виконайте
`xattr -dr com.apple.quarantine /Applications/MSCoder.app`.

Для запуску з вихідного коду використовуйте [uv](https://docs.astral.sh/uv/). Він бере версію
Python 3.14 із файлу `.python-version`.

```bash
uv sync
uv run python -m mscoder
```

Запускайте тести командою `make test`. Щоб Git запускав Ruff і тести перед кожним комітом,
один раз виконайте `uvx pre-commit install`.

## Сумісність

### Підтримувані операції

- VIN можна редагувати в бінарних файлах DME MS41, MS42 і MS43.
- ISN можна копіювати з вимкненням імобілайзера в бінарних файлах DME MS42 і MS43.

### Підтримувані версії прошивок

MSCoder може вимкнути імобілайзер у прошивках MS42 версій 0110C6 і 0110C7 та MS43
версії 430069.

MSCoder змінює ті самі байти, що й патчі зі списків спільноти MS4X версій 1.7.1 для MS42
і 2.9.2 для MS43. Обидва патчі містять виправлення для кодів несправностей (DTC). MSCoder
може завершити частково застосований патч, наприклад якщо залишилося виправити DTC.
Якщо за адресою патча інші байти, MSCoder пропускає вимкнення імобілайзера.

У прошивці MS43X імобілайзера немає, тому MSCoder ховає пункт його вимкнення на вкладці
"Копіювання ISN". Я перевірив заміну VIN на MS43X001. Вона працює так само, як на 430069.
[Модифікована прошивка MS43X](https://www.ms4x.net/index.php?title=MS43X_Custom_Firmware)

### Контрольні суми

Виберіть файл на вкладці "Контрольні суми". MSCoder перевірить його й покаже початкові
та виправлені значення. Якщо вони різняться, можна зберегти виправлену копію з датою й часом
у назві. Якщо всі суми правильні, MSCoder не створює копію.

Коли MSCoder зберігає прошивку MS42 0110C6, MS43 430069 або MS43X001, він виправляє
контрольні суми завантажувача, програми й калібрування. Я звірив суми всіх трьох версій
із MS4X Flasher. Усі збіглися.

Патч для вимкнення імобілайзера змінює байти в ділянках, для яких рахують контрольні суми.
VIN та ISN лежать за межами цих ділянок. VIN починається за адресою
`0x3C4A` у MS42 та `0x3C40` у MS43.

**Для MS42 0110C7 виправте контрольні суми в MS4X Flasher після застосування патча.**

Якщо у вас є прошивка 0110C7, [напишіть мені](mailto:krlsv@pm.me). Хочу перевірити,
чи може MSCoder виправляти її контрольні суми.

### Вимоги до файлів

Використовуйте повний образ прошивки на 512 КіБ для MS42 або MS43 і на 256 КіБ для MS41.
На вкладці "Копіювання ISN" виберіть тип DME для обох файлів. MSCoder заблокує копіювання,
якщо розпізнає прошивку для іншого типу DME.

### Запис прошивки

#### Оновлення VIN у MS41

У MS41, який можна перепрошити, заводський VIN лежить у захищеній ділянці прошивки.
Випаяйте мікросхему флешпам’яті. Запишіть на неї програматором повну прошивку з новим VIN,
потім припаяйте мікросхему назад на плату.

Я сам записав прошивку на мікросхему й перевірив, що вона працює. Заміна VIN у MS41
не потребує виправлення контрольних сум.

У Diolum є інструкція з фото. Вона французькою, але її можна перекласти в браузері.
[Інструкція із запису прошивки MS41](https://diolum.fr/reprogrammer-ms41-par-flash)

Програма Diolum читає й записує прошивки MS41, читає коди несправностей і записує поточні
параметри двигуна. Сам я її не пробував.
[MS41 ECU Tool](https://diolum.fr/ms41-ecu-tool-diolum)

#### Запис змін VIN та ISN у MS42 і MS43

Запишіть прошивку зі зміненими VIN та ISN у режимі boot mode. Після запису синхронізуйте
VIN та ISN з EWS через INPA.
[Інструкція з підключення MS4X](https://www.ms4x.net/index.php?title=How_to_connect)

![Оновлений VIN](assets/examples/updated-vin.jpg)

#### Синхронізація VIN та ISN у MS43

Під’єднайте кабель OBD2, поверніть ключ запалювання в друге положення й відкрийте INPA.
![INPA](assets/ews/1.webp)

Натисніть Shift + F7 і виберіть "Engine > MS 43.0 for M54".
![MS43](assets/ews/2.webp)

Відкриється головне меню.
![Головне меню](assets/ews/3.webp)

Натисніть Shift + F6.
![EWS](assets/ews/4.webp)

Натисніть F2, а потім **Ok**.
![Скидання](assets/ews/5.webp)

Натисніть F1, а потім **Ok**.
![Синхронізація](assets/ews/6.webp)

#### Запис прошивки з вимкненим імобілайзером

Патч змінює програму й калібрування. У MS4X Flasher виберіть **Full Write**. Для самого
патча boot mode не обов’язковий. Використовуйте цей режим, якщо у файлі також змінено VIN
або ISN. З вимкненим імобілайзером двигун може запуститися, навіть якщо VIN або ISN
не збігається з даними в EWS. [MS4X Flasher](https://www.ms4x.net/index.php?title=MS4x_Flasher)

### Перевірені конфігурації

Я перевірив ці комбінації змін на BMW E46 з двигуном M54B30 і блоком MS43 із прошивкою 430069.

- VIN + ISN
- VIN + ISN + вимкнення імобілайзера
- ISN + вимкнення імобілайзера

## Джерела

Без цих проєктів MSCoder не було б.

- [pyms41](https://github.com/OpenMS41/pyms41)
- [Список патчів спільноти MS4X для MS42](https://www.ms4x.net/index.php?title=TunerPro_MS42_Community_Patchlist)
- [Список патчів спільноти MS4X для MS43](https://www.ms4x.net/index.php?title=TunerPro_MS43_Community_Patchlist)

Ідею для MSCoder я взяв з [E46 Temperature Gauge Hex Generator v1.0](https://www.e46fanatics.com/threads/diy-changing-temperature-gauge-buffer-range-with-pa-soft-1-4.1013600/).

## Ліцензія

MSCoder поширюється за ліцензією MIT. Докладніше у файлі [LICENSE](LICENSE).

Для значка програми `assets/icon.svg` я використав "Bmw" від Garuda Technology із
[SVG Repo](https://www.svgrepo.com/svg/452172/bmw). Текст окремої ліцензії MIT є у файлі
[assets/ICON-LICENSE.txt](assets/ICON-LICENSE.txt). BMW і логотип BMW є торговельними
марками BMW AG. BMW не розробляла й не схвалювала MSCoder.

Стрілки списків і галочка в `assets/icons` із набору [Phosphor Icons](https://github.com/phosphor-icons/core).
Текст ліцензії MIT є у файлі [assets/icons/LICENSE.txt](assets/icons/LICENSE.txt).
