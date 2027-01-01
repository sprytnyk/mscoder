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

> [!IMPORTANT]
> **Перед редагуванням збережіть копію оригінальної прошивки.** Запис
> пошкодженого файлу може вивести DME з ладу.
>
> У поле **Оригінальний VIN** введіть VIN, записаний у DME. MSCoder замінює
> всі точні збіги у файлі, навіть за межами записів VIN.
>
> - `WBADT43452G112233` має типовий для BMW формат.
> - `W0000000000000000` я знайшов у даних калібрування в усіх 12 повних образах
>   MS43, які перевірив. Заміна цих байтів може пошкодити копію прошивки.
> - `00000000000000000` збігається з порожніми ділянками файлу. MSCoder
>   не приймає це значення в жодному з полів.
>
> Якщо хоча б один VIN має нетиповий формат, MSCoder покаже, скільки разів
> у файлі трапляється оригінальний VIN. Якщо сумніваєтеся, виберіть **Ні**.
> Вибір **Так** дозволяє замінити всі збіги лише цього разу.
>
> Користуйтеся MSCoder на власний ризик. Я не відповідаю за пошкодження.

Якщо ставите вживаний DME на BMW E36, E39 або E46, у MSCoder можна змінити VIN
у прошивці MS41, MS42 чи MS43. Для MS42 і MS43 можна також скопіювати ISN
між блоками одного типу.

![Демо MSCoder. Заміна VIN, перетворення VIN у hex, копіювання ISN із вимкненням імобілайзера та виправлення контрольних сум](assets/mscoder/tabs.gif)

## Можливості

- **Заміна у файлі** (<kbd>Alt</kbd>+<kbd>1</kbd>) замінює VIN і зберігає
  копію прошивки.
- **Конвертер** (<kbd>Alt</kbd>+<kbd>2</kbd>) перетворює VIN із тексту
  в hex і навпаки.
- **Копіювання ISN** (<kbd>Alt</kbd>+<kbd>3</kbd>) копіює ISN
  (Immobilizer Sequence Number) між файлами MS42 або MS43 одного типу.
  У підтримуваних версіях прошивки можна також вимкнути імобілайзер або
  відновити його роботу.
- **Контрольні суми** (<kbd>Alt</kbd>+<kbd>4</kbd>) перевіряє й виправляє
  контрольні суми в підтримуваних версіях прошивок MS42 і MS43.
- **Про програму** (<kbd>Alt</kbd>+<kbd>5</kbd>) показує версію програми й
  відомості про автора. Коли ви відкриваєте вкладку, MSCoder перевіряє, чи є
  нова версія на GitHub, і показує посилання на неї. Результат зберігається
  до закриття програми. Якщо перевірка не вдалася, відкрийте вкладку ще раз.

Угорі праворуч можна вибрати тему **Системна**, **Світла** або **Темна**.
За замовчуванням MSCoder використовує системну тему й запам’ятовує ваш вибір
між запусками.

Щоб вийти з програми, натисніть <kbd>Ctrl</kbd>+<kbd>Q</kbd>.
У macOS також працює <kbd>Cmd</kbd>+<kbd>Q</kbd>.

## Встановлення

Завантажте MSCoder для своєї операційної системи зі сторінки [Releases](https://github.com/sprytnyk/mscoder/releases).

У Linux розпакуйте `mscoder-linux-x64.tar.gz` і запустіть `./mscoder`.

У Windows розпакуйте `mscoder-windows-x64.exe.zip` і запустіть `mscoder.exe`. Файл без
цифрового підпису, тому SmartScreen може попросити підтвердити перший запуск.
Натисніть **More info**, а потім **Run anyway**.

У macOS виберіть `macos-arm64` для Apple Silicon або `macos-x64` для Intel. Перетягніть
`MSCoder.app` у каталог Applications. Програма не має нотаризації Apple, тож macOS заблокує
перший запуск. Спробуйте відкрити програму, потім у System Settings перейдіть до Privacy &
Security і натисніть **Open Anyway**. Або виконайте
`xattr -dr com.apple.quarantine /Applications/MSCoder.app`.

Щоб запустити MSCoder з вихідного коду, скористайтеся [uv](https://docs.astral.sh/uv/).
Він використовує Python 3.14, як зазначено у файлі `.python-version`.

```bash
uv sync
uv run python -m mscoder
```

Запускайте тести командою `make test`. Щоб Git запускав Ruff і тести перед кожним комітом,
один раз виконайте `uvx pre-commit install`.

У [ARCHITECTURE.md](ARCHITECTURE.md) описано, де шукати код кожної вкладки
і як перевіряти зміни без файлу прошивки. Посібник англійською.

## Сумісність

### Вимкнення імобілайзера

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

Патч для вимкнення імобілайзера змінює байти, які входять у розрахунок контрольних
сум. Записи VIN та ISN розташовані за межами цих ділянок. Перший VIN починається за адресою
`0x3C4A` у MS42 та `0x3C40` у MS43.

**Для MS42 0110C7 виправте контрольні суми в MS4X Flasher після застосування патча.**

Якщо у вас є прошивка 0110C7, [напишіть мені](mailto:krlsv@pm.me). Хочу перевірити,
чи може MSCoder виправляти її контрольні суми.

### Вимоги до файлів

Виберіть повний образ прошивки на 256 КіБ для MS41 або на 512 КіБ для MS42 і MS43.
Якщо той самий VIN трапляється в кількох записах, MSCoder оновить їх усі.
Інші VIN залишаться без змін.

На вкладці "Копіювання ISN" виберіть тип DME для обох файлів. Якщо хоча б один
файл призначений для іншого типу DME, MSCoder зупинить копіювання. Якщо програма
не розпізнає тип DME, вона попросить його підтвердити. Якщо сумніваєтеся,
виберіть **Ні**.

Коли ви копіюєте ISN, MSCoder знову читає вхідний файл і показує ISN,
який записав у новий файл.

## Запис прошивки

### Заміна VIN у MS41

У MS41, який можна перепрошити, заводський VIN лежить у захищеній ділянці прошивки.
Випаяйте мікросхему флешпам’яті. Запишіть на неї програматором повну прошивку з новим VIN,
потім припаяйте мікросхему назад на плату.

Я сам записав прошивку на мікросхему й перевірив, що вона працює. Заміна VIN у MS41
не потребує виправлення контрольних сум.

У Diolum є [інструкція із запису прошивки MS41 з фото](https://diolum.fr/reprogrammer-ms41-par-flash).
Вона французькою, але її можна перекласти в браузері.

Програма [MS41 ECU Tool](https://diolum.fr/ms41-ecu-tool-diolum) від Diolum читає
й записує прошивки MS41, читає коди несправностей і записує поточні параметри
двигуна. Сам я її не пробував.

### Запис змін VIN та ISN у MS42 і MS43

Запишіть прошивку зі зміненими VIN та ISN у boot mode. Після запису синхронізуйте
VIN та ISN з EWS через INPA.
[Інструкція з підключення MS4X](https://www.ms4x.net/index.php?title=How_to_connect)

![Оновлений VIN](assets/examples/updated-vin.jpg)

### Синхронізація VIN та ISN у MS43

Під’єднайте кабель OBD2, поверніть ключ запалювання в друге положення й відкрийте INPA.

![INPA](assets/ews/1.webp)

Натисніть <kbd>Shift</kbd>+<kbd>F7</kbd> і виберіть "Engine > MS 43.0 for M54".

![MS43](assets/ews/2.webp)

Відкриється головне меню.

![Головне меню](assets/ews/3.webp)

Натисніть <kbd>Shift</kbd>+<kbd>F6</kbd>.

![EWS](assets/ews/4.webp)

Натисніть <kbd>F2</kbd>, а потім **OK**.

![Скидання](assets/ews/5.webp)

Натисніть <kbd>F1</kbd>, а потім **OK**.

![Синхронізація](assets/ews/6.webp)

### Запис прошивки з вимкненим імобілайзером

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

Дякую авторам цих проєктів. Без них MSCoder не було б.

- [pyms41](https://github.com/OpenMS41/pyms41)
- [Список патчів спільноти MS4X для MS42](https://www.ms4x.net/index.php?title=TunerPro_MS42_Community_Patchlist)
- [Список патчів спільноти MS4X для MS43](https://www.ms4x.net/index.php?title=TunerPro_MS43_Community_Patchlist)

Ідею для MSCoder я взяв з [E46 Temperature Gauge Hex Generator v1.0](https://www.e46fanatics.com/threads/diy-changing-temperature-gauge-buffer-range-with-pa-soft-1-4.1013600/).

## Ліцензія

MSCoder поширюється за [ліцензією MIT](LICENSE).

Для значка програми `assets/icon.svg` я використав "Bmw" від Garuda Technology із
[SVG Repo](https://www.svgrepo.com/svg/452172/bmw). На значок поширюється окрема
[ліцензія MIT](assets/ICON-LICENSE.txt). BMW і логотип BMW є торговельними
марками BMW AG. BMW не розробляла й не схвалювала MSCoder.

Стрілки розкривних списків і галочку в `assets/icons` я взяв із набору
[Phosphor Icons](https://github.com/phosphor-icons/core) за [ліцензією MIT](assets/icons/LICENSE.txt).
