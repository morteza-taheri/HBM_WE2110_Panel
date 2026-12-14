# WE2110 Panel v3.2.0

**Improved Weight Monitoring & Windows Integration**

نرم‌افزار پیکربندی، پشتیبان‌گیری و بازگردانی برای **HBM WE2110**

A configuration, backup and restore tool for the **HBM WE2110** weighing indicator.

**Author / نویسنده:** مرتضی طاهری — Morteza Taheri
**Release date / تاریخ انتشار:** 2026-12-14
**License / مجوز:** MIT

---

## Download / دانلود

| File | Size | SHA-256 |
|---|---|---|
| `WE2110-Panel-3.2.0-Windows-x64.exe` | 39,507,214 bytes (37.7 MiB) | `dc36945a1e8ada7c1d91d4a093944181d5b8d5376d3b4daf087e2fcd27d34ebd` |

Windows x64, single self-contained file. No .NET, no Python installation, no
runtime prerequisites.

---

## فارسی

### این نسخه چه چیزی را عوض می‌کند

نسخهٔ ۳.۲.۰ روی دو موضوع تمرکز دارد: **پایداری دریافت وزن زنده** و **یکپارچگی
درست برنامه با ویندوز** (آیکون پنجره و Taskbar، پنجرهٔ About و اطلاعات نسخه).

### دریافت وزن

- **ترجیح جریان پیوسته و بازگشت خودکار به Polling.** اگر دستگاه فریم‌های وزن
  پیوسته می‌فرستد، همان جریان استفاده می‌شود. وقتی جریان قطع یا قدیمی شود
  (بیش از یک ثانیه فریم معتبر نرسد)، برنامه خودکار به پرس‌وجوی `MSV?` برمی‌گردد.
- **تشخیص توقف دریافت داده.** مبنای تصمیم‌گیری، زمان آخرین فریم معتبر است، نه
  شمارش فریم‌های ابتدایی. پیش‌تر چند فریم اول باعث می‌شد برنامه تصور کند جریان
  دائمی است و پس از قطع شدن جریان، نمایش وزن متوقف می‌ماند.
- **جلوگیری از توقف ناخواسته پس از چند فریم اولیه.** همین تغییر، رفتار
  «چند فریم و بعد سکوت» را برطرف می‌کند.
- **فاصلهٔ تلاش مجدد کنترل‌شده.** پس از خطای خواندن، ۱٫۵ ثانیه صبر می‌شود تا
  حلقهٔ پیوستهٔ خطا و تلاش ایجاد نشود.
- **Polling فقط با قالب ASCII.** تا زمانی که قالب `COF` تأیید نشده یا باینری
  است، پرس‌وجوی وزن آغاز نمی‌شود؛ بنابراین فریم باینری به‌عنوان وزن نمایش داده
  نمی‌شود.

### پارامترها و تنظیمات دستگاه

- برنامه در هنگام اتصال **هیچ پارامتری را خودکار تغییر نمی‌دهد**. تنها
  فرمان‌های ارسالی در زمان اتصال، انتخاب آدرس (`Sxx`) و خواندن‌ها هستند
  (`POR?`، `IDN?`، `MSV?`).
- نوشتن فقط با دکمه‌های صریح کاربر و با تأییدهای ایمنی انجام می‌شود.

### رابط کاربری و پنجرهٔ About

- پنجرهٔ About بازنویسی شد: پنجرهٔ مستقل با اندازهٔ خوانا، متن قابل انتخاب و
  **پیوندهای قابل کلیک** به مخزن GitHub، README، مستندات پروتکل، دفترچهٔ راهنمای
  HBM (PDF)، مجوز MIT و بخش گزارش اشکال.
- اطلاعات About در هر دو زبان فارسی و انگلیسی و با همان شمارهٔ نسخهٔ برنامه
  نمایش داده می‌شود.

### آیکون ویندوز و Taskbar

- آیکون اصلی HBM در پنجره، در Taskbar و در فایل اجرایی یکسان شد.
- آیکون‌های **کوچک و بزرگ به‌صورت مستقیم** به پنجرهٔ بومی ویندوز داده می‌شوند
  (`WM_SETICON` با `LoadImageW` و اندازه‌های سیستم)، چون ویندوز می‌توانست آیکون
  عمومی را که پیش از ساخته‌شدن HWND تنظیم شده بود نگه دارد.
- اشاره‌گرهای آیکون برای معماری ۶۴ بیتی امن شده‌اند و تا پایان عمر برنامه آزاد
  نمی‌شوند.
- بسته‌بندی آیکون در نسخهٔ مستقل PyInstaller اصلاح شد: هر هفت اندازهٔ
  ۱۶/۲۴/۳۲/۴۸/۶۴/۱۲۸/۲۵۶ در فایل اجرایی جاسازی می‌شود.

### وضعیت پشتیبانی زبان‌ها

پشتیبانی انگلیسی با پیمایش واقعی هر ده صفحه بررسی شد:

- **هر ده صفحه** (انتخاب، اندازه‌گیری، پارامترها، تنظیمات سریال، کالیبراسیون،
  کنترل I/O، لینریزاسیون، دستورات، پشتیبان‌گیری، عیب‌یابی) در حالت انگلیسی
  **هیچ متن فارسی باقی‌مانده‌ای ندارند** — این مورد اکنون با یک آزمون خودکار
  بررسی می‌شود.
- متن راهنمای توابع ورودی ریموت (`RBT`) که پیش‌تر نیمه‌ترجمه بود، کامل شد.
- توضیح پورت شبیه‌ساز در فهرست پورت‌ها با تغییر زبان به‌روز می‌شود.
- گفت‌وگوهای ایمنی ترکیبی (تأیید نوشتن تجاری، محدودیت `TDD`، هشدار `TAV`،
  خطای عدم پاسخ دستگاه، پیش‌نمایش بازگردانی) کامل ترجمه شدند و مقادیر عددی و
  متن فرمان‌ها در ترجمه حفظ می‌شوند.
- **محدودیت باقی‌مانده:** نام پارامترها، کدهای پروتکل و مقادیر خام دستگاه عمداً
  ترجمه نمی‌شوند. مستندات فنی (`docs/PROTOCOL.md`، گزارش‌های ممیزی) انگلیسی
  هستند و README دوزبانه است.

### آزمون‌ها

| آزمون | نتیجه |
|---|---|
| آزمون‌های واحد و شبیه‌ساز (`unittest`) | ۷۷ آزمون — موفق |
| آزمون GUI (offscreen، شامل پیمایش زبان) | موفق |
| پوشش انگلیسی هر ۱۰ صفحه | بدون متن فارسی |
| آیکون در اندازه‌های ۱۶/۲۴/۳۲/۴۸/۲۵۶ | قابل رندر |
| منابع آیکون فایل اجرایی | ۷ تصویر + گروه آیکون |
| اطلاعات نسخهٔ فایل اجرایی | `3.2.0.0` |
| سازگاری شمارهٔ نسخه (برنامه/EXE/README/مستندات) | یکسان |

---

## English

### What changed

Version 3.2.0 focuses on two things: **reliable live-weight acquisition** and
**correct Windows integration** (window and taskbar icon, About dialog, version
metadata).

### Weight monitoring

- **Stream first, polling as fallback.** When the indicator sends continuous
  weight frames, those frames are used. If the stream stops or goes stale (no
  valid frame for more than one second), the application automatically falls
  back to polling `MSV?`.
- **Stall detection.** The decision is based on the timestamp of the last valid
  frame, not on a count of early frames. Previously a few startup frames made
  the application assume the stream was permanent, so the weight display froze
  once the stream stopped.
- **No silent stop after the first frames.** The same change removes the
  "a few frames then silence" behaviour.
- **Bounded retry.** After a read error the poller waits 1.5 s before retrying,
  so a persistent fault cannot turn into a tight error loop.
- **Polling only on an ASCII format.** Weight polling does not start until the
  `COF` format is validated and known to be ASCII, so binary frames are never
  displayed as weight.

### Device settings

- Connecting **never changes a parameter automatically**. The only commands sent
  on connect are the address select (`Sxx`) and reads (`POR?`, `IDN?`, `MSV?`).
- Writes happen only through explicit user actions with the existing safety
  confirmations.

### UI and About dialog

- The About dialog was rebuilt as a proper window with a readable width,
  selectable text and **working links** to the GitHub repository, README,
  protocol notes, the HBM user manual (PDF), the MIT license and the issue
  tracker.
- About content is provided in both Persian and English with the same version
  number as the application.

### Windows icon and taskbar

- The original HBM icon is now identical in the window, in the taskbar and
  inside the executable.
- **Small and large icons are applied directly to the native window**
  (`WM_SETICON` with `LoadImageW` at the system metrics sizes), because Windows
  could keep the generic icon assigned before the HWND existed.
- Icon handles are pointer-safe on 64-bit Windows and are kept alive for the
  lifetime of the process.
- PyInstaller packaging was corrected: all seven sizes
  (16/24/32/48/64/128/256) are embedded in the executable.

### Language support status

English support was verified by walking every page of the running application:

- **All ten pages** (Select, Measurement, Parameters, Serial Setup, Adjustment,
  I/O Control, Linearisation, Commands, Backup, Diagnostics) contain **no
  remaining Persian text** in English mode. A regression test now enforces this.
- The remote-input (`RBT`) function tooltip, previously half-translated, is
  complete.
- The simulator port description in the port list now follows the selected
  language.
- Compound safety dialogs (trade-write confirmation, `TDD` limit, `TAV` warning,
  device-not-responding error, restore preview) are fully translated while
  numeric values and command text are preserved.
- **Remaining limitation:** parameter names, protocol codes and raw device
  values are intentionally not translated. Technical documents
  (`docs/PROTOCOL.md`, the audit reports) are English-only and the README is
  bilingual.

### Tests performed

| Test | Result |
|---|---|
| Unit and simulator suite (`unittest`) | 77 tests — passed |
| GUI smoke test (offscreen, includes language walk) | passed |
| English coverage of all 10 pages | no Persian text |
| Icon rendering at 16/24/32/48/256 | renders |
| Executable icon resources | 7 images + icon group |
| Executable version resource | `3.2.0.0` |
| Version consistency (app/EXE/README/docs) | consistent |

---

## Important / مهم

> The command interface only answers when **`SER 1 = NET`**.
> In `AUTO.LO` the indicator streams weight but ignores every command.

> رابط دستورها فقط وقتی پاسخ می‌دهد که `SER 1` روی `NET` باشد.
> در حالت `AUTO.LO` دستگاه وزن را می‌فرستد ولی دستورها را نادیده می‌گیرد.

Writing trade-relevant parameters increments the trade counter (`TDD`); at
`60000` the unit locks and must return to the factory. The application asks for
confirmation before such writes.

### Not signed / بدون امضای دیجیتال

This executable is **not code-signed**. Windows SmartScreen may warn about an
unknown publisher. Verify the SHA-256 above after downloading.

این فایل اجرایی **امضای دیجیتال ندارد** و ویندوز ممکن است هشدار ناشر ناشناخته
نمایش دهد. پس از دانلود، مقدار SHA-256 بالا را بررسی کنید.

## Docs / مستندات

- [README](https://github.com/morteza-taheri/HBM_WE2110_Panel#readme)
- [Protocol notes](https://github.com/morteza-taheri/HBM_WE2110_Panel/blob/main/docs/PROTOCOL.md)
- [WE2110 user manual (PDF)](https://github.com/morteza-taheri/HBM_WE2110_Panel/blob/main/docs/manual/WE2110-User-Manual.pdf)
- [Technical audit report](https://github.com/morteza-taheri/HBM_WE2110_Panel/blob/main/docs/AUDIT_REPORT.md)

**License:** MIT — see [LICENSE](https://github.com/morteza-taheri/HBM_WE2110_Panel/blob/main/LICENSE).
