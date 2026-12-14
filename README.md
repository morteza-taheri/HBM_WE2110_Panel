# WE2110 Panel

نرم‌افزار پیکربندی، پشتیبان‌گیری و بازگردانی برای نشانگر وزن‌کشی **HBM WE2110**

A configuration, backup and restore tool for the **HBM WE2110** weighing indicator.

**نویسنده / Author:** مرتضی طاهری — Morteza Taheri
**مخزن کد منبع / Source repository:** https://github.com/morteza-taheri/HBM_WE2110_Panel
**نسخه / Version:** 3.2.0

---

## فهرست / Contents

- [فارسی](#فارسی)
  - [چرا این برنامه](#چرا-این-برنامه)
  - [تصاویر](#تصاویر)
  - [امکانات](#امکانات)
  - [نصب و اجرا](#نصب-و-اجرا)
  - [اولین اتصال — مهم](#اولین-اتصال--مهم)
  - [پشتیبان‌گیری و بازگردانی](#پشتیبانگیری-و-بازگردانی)
  - [سازگاری با فایل ‎.par‎ نرم‌افزار اصلی](#سازگاری-با-فایل-par-نرمافزار-اصلی)
  - [هشدارها](#هشدارها)
- [English](#english)

---

## فارسی

### چرا این برنامه

نرم‌افزار اصلی HBM با نام `WE2110_Panel` در سال ۲۰۰۲ با Delphi 5 ساخته شده و
اجرای آن روی ویندوزهای امروزی دشوار است. این برنامه همان کار را با
**Python + Qt** انجام می‌دهد و به شکل یک فایل اجرایی مستقل (`WE2110-Panel.exe`)
بدون نیاز به .NET یا نصب پایتون عرضه می‌شود.

هدف اصلی: **خواندن همهٔ پارامترهای یک دستگاه و نوشتن آن‌ها روی یک دستگاه دیگر**،
تا پیکربندی یک ترازو بدون تنظیم دستی روی ترازوهای بعدی تکرار شود.

### تصاویر

| انتخاب دستگاه | اندازه‌گیری |
|---|---|
| ![Select](docs/screenshots/01-select.png) | ![Measurement](docs/screenshots/02-measurement.png) |

| پارامترها (تم تاریک) | پارامترها (تم روشن) |
|---|---|
| ![Parameters](docs/screenshots/03-parameters.png) | ![Parameters light](docs/screenshots/03b-parameters-light.png) |

| تنظیمات سریال | کالیبراسیون |
|---|---|
| ![Serial](docs/screenshots/04-serial.png) | ![Adjustment](docs/screenshots/05-adjustment.png) |

| کنترل I/O | لینریزاسیون |
|---|---|
| ![I/O](docs/screenshots/06-io-control.png) | ![Linearisation](docs/screenshots/07-linearisation.png) |

| دستورات | پشتیبان‌گیری |
|---|---|
| ![Commands](docs/screenshots/08-commands.png) | ![Backup](docs/screenshots/09-backup.png) |

### امکانات

| تب | امکانات |
|---|---|
| **انتخاب** | انتخاب پورت COM / Baud / Parity / Data bits / Stop bits (1 or 2) / Stop bits (۱ یا ۲)، جدول ۳۲ آدرس (`ADR 0…31`)، **BusScan**، تغییر آدرس دستگاه (`ADR`) |
| **اندازه‌گیری** | نمایش وزن زنده، `ADR` / `IDN` / وضعیت، `MAX` / `MIN` / `MAX-MIN`، نمودار بلوکی ورودی→ADC→Gross/Net→نمایش→خروجی ۱ تا ۴، دکمه‌های `CLR_MIN_MAX`، `ZERO` (دستور `CDL`)، `NET` (دستور `TAS`)، `TARE` (دستور `TAR`) |
| **پارامترها** | `TAS`, `ENU`, `TAV`, `MTD`, `ASF` (فیلتر و آنتی‌جیتر), `ZST` (۴ پارامتر صفر)، قفل چهار کلید (`LBT`)، ساعت داخلی (`CLK`)، تاریخ سرویس (`QAF`) |
| **تنظیمات سریال** | مقاومت ترمینیشن (`BDR`)، فرمت خروجی (`COF`)، تنظیمات چاپگر (`PRS`)، شش خط هدر چاپ (`PST`)، فرمت تیکت (`PFT`)، رشتهٔ خروجی خودکار (`AFT`) |
| **کالیبراسیون** | شمارندهٔ تجاری (`TDD`)، حالت توزین و حالت قانونی (`WMD`)، نرخ اندازه‌گیری (`ICR`)، رنج ۱ و ۲ (`IAD`)، وزنهٔ کالیبراسیون (`CWT`)، `Zero (LDW)`، `Span (LWT)`، نمایش `LDW`/`LWT` بر حسب mV/V |
| **کنترل I/O** | چهار ست‌پوینت با ۹ پارامتر (`LIV 1…4`): Active, Source, Direction, Target, Preflight, Hysteresis, Logic, Lock, Alarm — و چهار ورودی ریموت (`RBT 1…4`) |
| **لینریزاسیون** | پنج نقطهٔ `LIC 1…5` با دکمهٔ نوشتن و تیک فعال/غیرفعال کردن نقطه |
| **دستورات** | نمایشگر فایل، کنسول دستور با تاریخچه (کلیدهای بالا/پایین)، `Init COM`، راهنمای دستورها، تست I/O |
| **پشتیبان‌گیری** | خواندن همهٔ پارامترها، ذخیره/بازکردن `JSON` و `TXT`، ذخیره و بازگردانی `PAR`، نوشتن روی دستگاه |
| **عیب‌یابی** | فهرست پورت‌ها، نمایش داده خام، راهنمای تست دستی Loopback (بدون آزمون خودکار) |

همچنین:

- **تشخیص خودکار تم تاریک/روشن ویندوز** به‌همراه انتخاب دستی (خودکار / روشن / تاریک)
- **رابط دوزبانه فارسی / English** با ذخیره انتخاب زبان، تغییر جهت RTL/LTR و راهنمای فرمان انگلیسی
- منوی **فایل** با خواندن/نوشتن فایل `*.par` و منوی **چاپ** برای چاپ همهٔ پارامترها
- بدون نیاز به .NET — یک فایل EXE مستقل
- **آیکون اصلی HBM** (`assets/we2110.ico`) که از `HBM/WE2110/We2110.ico` گرفته شده و برای اندازه‌های مختلف ویندوز بازبسته شده است

### فایل‌های موجود در مخزن

| مسیر | توضیح |
|---|---|
| `we2110_*.py` | سورس برنامه (پروتکل، فرم‌ها، تم و رابط کاربری) |
| `we2110_simulator.py` | شبیه‌ساز پروتکل WE2110 برای آزمون بدون سخت‌افزار |
| `tests/` | تست‌های خودکار پروتکل و شبیه‌ساز |
| `WE2110-Panel.spec` | تنظیمات ساخت فایل اجرایی (شامل آیکون) |
| `assets/we2110.ico` | آیکون اصلی نرم افزار HBM |
| `THIRD_PARTY_NOTICES.md` | توضیح حقوقی / Notice for third-party HBM reference materials |
| `HBM/WE2110/` | نرم افزار اصلی ۲۰۰۲، فایلهای راهنما و فایل `WE2110.par` (مرجع) |
| `HBM/Screenshots/` | ۱۳ تصویر از نرم افزار اصلی (مرجع) |
| `HBM/commands.txt` | خلاصه دستورهای HBM |
| `docs/manual/WE2110-User-Manual.pdf` | دفترچه راهنمای اصلی دستگاه HBM WE2110 |
| `docs/PROTOCOL.md` | نتایج بررسی پروتکل روی دستگاه واقعی |
| `docs/WIRING_AUDIT.md` | نقشه تغذیه، سریال، لودسل، کارت ZS و چک‌لیست راه‌اندازی |
| `docs/REVERSE_ENGINEERING_AUDIT.md` | تطبیق صفحات، فایل PAR، رفتارها و محدودیت‌های نرم‌افزار اصلی HBM |
| `docs/screenshots/` | تصاویر برنامهٔ حاضر |

> فایل‌های داخل `HBM/` متعلق به HBM هستند و صرفاً به عنوان مرجع ساخت و سازگاری نگهداری می‌شوند.

### نصب و اجرا

#### اجرای فایل آماده

فایل `WE2110-Panel-3.2.0-Windows-x64.exe` را از
[صفحهٔ انتشار نسخه‌ها](https://github.com/morteza-taheri/HBM_WE2110_Panel/releases/latest)
دانلود و اجرا کنید. هیچ پیش‌نیازی ندارد.

#### اجرا از سورس

```bash
pip install -r requirements.txt
python we2110_panel_qt.py
```

#### ساخت فایل اجرایی

```bash
pip install pyinstaller
python -m PyInstaller --noconfirm --clean WE2110-Panel.spec
```

خروجی در `dist/WE2110-Panel.exe` ساخته می‌شود (حدود ۳۹ مگابایت، تک‌فایل).

### شبیه‌ساز داخلی WE2110 (بدون سخت‌افزار)

در فهرست پورت سریال، گزینهٔ **شبیه‌ساز داخلی HBM WE2110** را انتخاب کنید و اتصال را بزنید. این گزینه یک پورت مجازی درون‌برنامه‌ای است و به COM واقعی یا کابل Loopback نیاز ندارد.

شبیه‌ساز از همان رابط بایت‌محور سریال و مجموعه فرمان‌های برنامه استفاده می‌کند؛ پاسخ‌های `ADR?`, `IDN?`, پارامترهای عمومی و اندیس‌دار، فرمان‌های تنظیم، شمارندهٔ تجاری و `MSV?` را شبیه‌سازی می‌کند. وزن در محدوده‌ای نزدیک به 48.7 kg با نوسان کوچک تولید می‌شود تا نمایش زنده و MIN/MAX قابل آزمایش باشد. حالت پیش‌فرض شبیه‌ساز `NET` است؛ بنابراین وزن از طریق Poller و فرمان `MSV?` خوانده می‌شود.

**توجه:** این شبیه‌ساز ابزار توسعه و آزمون نرم‌افزار است، نه مدل کالیبره‌شدهٔ سخت‌افزار. رفتارهای الکتریکی، زمان‌بندی واقعی UART/RS-232/RS-485، نویز، خطاهای سخت‌افزاری و تمام جزئیات مستندنشدهٔ Firmware را بازتولید نمی‌کند. قبل از استفاده عملی، آزمون نهایی با نشانگر واقعی ضروری است.

### اولین اتصال — مهم

> **رابط دستورها فقط وقتی پاسخ می‌دهد که `SER 1` روی `NET` باشد.**
> در حالت `AUTO.LO` دستگاه وزن را پیوسته می‌فرستد ولی **همهٔ دستورها را نادیده می‌گیرد**.

اگر دستگاه به هیچ دستوری جواب نداد، این موارد را بررسی کنید:

1. `SER 1` را روی `NET` بگذارید (منوی SETUP دستگاه) و تا دیده‌شدن `SAVING` خارج شوید.
2. کابل باید به **Serial 1** وصل باشد. در RS-232 اتصال TX/RX باید ضربدری باشد:
   PC/Adapter pin 3 (TxD) → WE2110 pin 2 (RxD)،
   PC/Adapter pin 2 (RxD) → WE2110 pin 3 (TxD)،
   و GND pin 5 → pin 5. کابل مستقیم pin-to-pin مناسب نیست.
   Serial 2 پین دریافت ندارد و فقط برای چاپگر / نمایشگر راه‌دور است.
   جزئیات RS-422/485 و تصویر رسمی پایه‌ها در [راهنمای سیم‌کشی پروتکل](docs/PROTOCOL.md) آمده است.
3. Baud و Parity را با تنظیمات دستگاه یکی کنید (پیش‌فرض کارخانه: `9600`, `n81`).
4. دکمهٔ **BusScan** را بزنید تا آدرس درست پیدا شود.
5. اولین دستوری که فرستاده می‌شود همیشه `Sxx` (انتخاب واحد) است؛ برنامه این کار را خودکار انجام می‌دهد.

### پشتیبان‌گیری و بازگردانی

**از دستگاه به فایل:**

1. به دستگاه متصل شوید.
2. تب **پشتیبان‌گیری** → **خواندن همهٔ پارامترها**.
3. **ذخیره JSON** (کامل، شامل نوع و توضیح هر پارامتر) یا **ذخیره TXT**.

**از فایل به دستگاه جدید:**

1. به دستگاه جدید متصل شوید.
2. **بازکردن فایل** → فایل `*.json` یا `*.txt` یا `*.par` را انتخاب کنید.
3. **نوشتن روی دستگاه** را بزنید و نتیجهٔ هر پارامتر را ببینید.

یا از مسیر **فایل ← نوشتن پارامترها از فایل par. روی دستگاه** استفاده کنید.

### سازگاری با فایل ‎.par‎ نرم‌افزار اصلی

برنامه فایل `*.par` نرم‌افزار ۲۰۰۲ را می‌خواند و به دستورهای واقعی دستگاه تبدیل می‌کند:

```
[ASF1] 9  [ASF2] 0        →  ASF9,0
[ZST1..4]                 →  ZST0,0,3,0
[PRS1..6]                 →  PRS1,1,1,0,0,1
[LIV1_active ... Alarm]   →  LIV1,0,1,1,0,0,0,1,0,0
[IAD1_Load/Point/Ziffs/Res] →  IAD1,60000,3,5,0,0
[PST1] "  WEIGHT  "       →  PST1,"            WEIGHT            "
```

فیلد `[IDN]` عمداً نوشته نمی‌شود (شناسهٔ دستگاه، فقط خواندنی است).

### هشدارها

- نوشتن پارامترهای تجاری (`IAD`, `CWT`, `LIC`, `ZST`, `WMD`, `ENU`, `MDD`) **شمارندهٔ تجاری `TDD` را بالا می‌برد**.
  با رسیدن به `60000` دستگاه قفل می‌شود و باید به کارخانه برگردد.
  برنامه پیش از هر نوشتن تجاری تأیید می‌گیرد.
- فرمان `TDD1` فقط پس از دریافت پاسخ معتبر `POR?` (چهار خروجی و چهار ورودی) و اطمینان از خاموش بودن هر چهار خروجی اجرا می‌شود؛ وضعیت نامعلوم باعث لغو ذخیره است.
- متن فیلدهای ارسالی به دستگاه باید در Latin-1 قابل نمایش باشد؛ نویسه‌های خارج از آن، از جمله متن فارسی، پیش از ارسال رد می‌شوند تا داده به `?` تبدیل نشود.
- کالیبراسیون (`LDW` / `LWT`) با تأیید جداگانه انجام می‌شود.
- پیش از کالیبراسیون، پن ترازو باید خالی و پایدار باشد.

---

## English

### What this is

HBM shipped the original `WE2110_Panel` configuration software in 2002 (Delphi 5).
It is awkward to run on current Windows versions. This project reimplements the
same functionality with **Python + Qt** and ships as a single self-contained
Windows executable — no .NET, no Python installation required.

Download `WE2110-Panel-3.2.0-Windows-x64.exe` from the
[releases page](https://github.com/morteza-taheri/HBM_WE2110_Panel/releases/latest).

The main purpose is **backing up every parameter of one indicator and restoring
it onto another**, so a scale configuration only has to be built once.

### Features

Ten pages mirroring the original software:

| Tab | What it does |
|---|---|
| **Select** | COM port, baud, parity, data bits, 32 address fields, **BusScan**, change address (`ADR`) |
| **Measurement** | Live weight, `ADR` / `IDN` / status, `MAX` / `MIN` / `MAX-MIN`, block diagram, `CLR_MIN_MAX`, `ZERO` (`CDL`), `NET` (`TAS`), `TARE` (`TAR`) |
| **Parameters** | `TAS`, `ENU`, `TAV`, `MTD`, `ASF`, `ZST`, four button locks (`LBT`), internal clock (`CLK`), maintenance date (`QAF`) |
| **Serial setup** | Bus termination (`BDR`), output format (`COF`), printer settings (`PRS`), six header lines (`PST`), ticket format (`PFT`), auto output string (`AFT`) |
| **Adjustment** | Trade counter (`TDD`), weighing mode (`WMD`), measuring rate (`ICR`), ranges 1 and 2 (`IAD`), calibration weight (`CWT`), `Zero (LDW)`, `Span (LWT)` |
| **I/O Control** | Four setpoints with nine parameters each (`LIV 1…4`) and four remote inputs (`RBT 1…4`) |
| **Linearisation** | Five `LIC 1…5` points with write and enable/disable |
| **Commands** | File viewer, command console with history, `Init COM`, command reference, I/O test |
| **Backup** | Read all parameters, save/load `JSON` and `TXT`, save and restore `PAR`, write back to the unit |
| **Diagnostics** | Port list, raw monitor, manual loopback wiring guide (not an automated test) |

Plus automatic Windows dark/light theme detection with a manual override, a
`File` menu that reads and writes the original `*.par` format, and a `Print` menu.
The executable uses the original HBM icon (`assets/we2110.ico`, derived from
`HBM/WE2110/We2110.ico`).
The UI supports Persian and English, remembers the selected language, and switches
between RTL and LTR layout. The English command reference and About dialog are
localized separately from the device protocol; command tokens and parameter values
remain unchanged. See `docs/REVERSE_ENGINEERING_AUDIT.md` for HBM compatibility findings.

### What is in this repository

| Path | Contents |
|---|---|
| `we2110_*.py` | Application source (protocol, forms, theme and UI) |
| `we2110_simulator.py` | Protocol-level WE2110 simulator for hardware-free testing |
| `tests/` | Automated simulator and protocol tests |
| `WE2110-Panel.spec` | PyInstaller build configuration, including the icon |
| `assets/we2110.ico` | Original HBM application icon |
| `HBM/WE2110/` | Original 2002 software, help texts and `WE2110.par` (reference) |
| `HBM/Screenshots/` | 13 screenshots of the original software (reference) |
| `HBM/commands.txt` | HBM command summary |
| `docs/manual/WE2110-User-Manual.pdf` | Original HBM WE2110 user manual (PDF) |
| `docs/PROTOCOL.md` | Protocol findings measured on a real indicator |
| `docs/WIRING_AUDIT.md` | HBM power, serial, load-cell, ZS-card wiring and commissioning checklist |
| `docs/REVERSE_ENGINEERING_AUDIT.md` | Original HBM page mapping, PAR compatibility and known behavior differences |
| `docs/screenshots/` | Screenshots of this application |

> The files under `HBM/` belong to HBM and are kept only as a compatibility and
> interoperability reference.

### Quick start

```bash
pip install -r requirements.txt
python we2110_panel_qt.py
```

Build the standalone executable:

```bash
pip install pyinstaller
python -m PyInstaller --noconfirm --clean WE2110-Panel.spec
```

### Built-in WE2110 simulator (no hardware required)

Select **شبیه‌ساز داخلی HBM WE2110** in the serial-port list and connect. It is an in-process virtual serial endpoint; no physical COM port or loopback cable is required.

The simulator uses the same byte-stream serial interface and command path as the real device. It emulates `ADR?`, `IDN?`, common and indexed parameters, setting commands, the trade counter, and `MSV?`. Live weight varies slightly around 48.7 kg so the live display and MIN/MAX functions can be exercised. Its default operating mode is `NET`, with weight delivered through the normal `MSV?` poller.

**Limitations:** this is a software test fixture, not a calibrated hardware model. It does not reproduce UART/RS-232/RS-485 electrical behaviour, real timing, line noise, hardware faults, or every undocumented firmware detail. Final validation against a physical indicator is still required.

### The one thing that will trip you up

> **The command interface only answers when `SER 1` is set to `NET`.**
> In `AUTO.LO` the unit streams weight continuously but ignores every command.

See [docs/PROTOCOL.md](docs/PROTOCOL.md) for the full protocol notes, including
the `AUTO.LO` vs `NET` discovery and the reply formats of every indexed parameter.

### Safety

Writing trade-relevant parameters increments the trade counter (`TDD`). At
`60000` the indicator locks up and has to go back to the factory. The application
asks for confirmation before any trade-relevant write.

The dedicated TDD1 save is fail-closed: it requires a valid POR? reply with
four output and four input flags, and all four physical outputs must be OFF.
A missing, malformed or timed-out POR? response blocks the save.

Device text fields use strict Latin-1 encoding. Characters outside that set,
including Persian text, are rejected before transmission rather than silently
replaced with question marks; broader character-set support needs real-device verification.

### License

MIT — see [LICENSE](LICENSE).


**Persistence:** after changing parameters, use the dedicated **Save TDD1**
button to commit settings to non-volatile memory. TDD1 does not reset the trade
counter. The application never sends TDD0. If Full access is password-locked,
use the masked six-digit DPF field to unlock; the password is not saved.


### Hardware and wiring reference

See [docs/WIRING_AUDIT.md](docs/WIRING_AUDIT.md) for the HBM-verified DB9/DB15
pin maps, supply variants, option-card precautions and physical commissioning
checklist.
