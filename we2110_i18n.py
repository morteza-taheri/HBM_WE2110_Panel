"""Runtime UI localization for WE2110 Panel (Persian / English)."""
from __future__ import annotations

_TRANSLATIONS = {
    "خودکار (ویندوز)": "Auto (Windows)", "فارسی": "Persian", "روشن": "Light", "تاریک": "Dark",
    "فایل": "File", "خروج": "Exit", "چاپ": "Print", "راهنما": "Help",
    "مقدمه و دستورها": "Introduction and commands", "درباره": "About",
    "  انتخاب  ": "  Select  ", "  اندازه‌گیری  ": "  Measurement  ",
    "  پارامترها  ": "  Parameters  ", "  تنظیمات سریال  ": "  Serial Setup  ",
    "  کالیبراسیون  ": "  Adjustment  ", "  کنترل I/O  ": "  I/O Control  ",
    "  لینریزاسیون  ": "  Linearisation  ", "  دستورات  ": "  Commands  ",
    "  پشتیبان‌گیری  ": "  Backup  ", "  عیب‌یابی  ": "  Diagnostics  ",
    "آماده": "Ready", "پورت:": "Port:", "اتصال": "Connect", "قطع": "Disconnect",
    "ذخیره TDD1": "Save TDD1", "تم:": "Theme:", "زبان:": "Language:",
    "ارتباط (Communication)": "Communication", "تازه‌سازی": "Refresh",
    "اتصال با این تنظیمات": "Connect with these settings",
    "بازکردن دسترسی کامل": "Unlock Full Access",
    "رمز فقط برای بازکردن دسترسی به دستگاه ارسال می‌شود و ذخیره یا در گزارش ثبت نمی‌شود.":
      "The password is sent only to unlock the device. It is never saved or logged.",
    "وزن": "Weight", "خواندن دوباره": "Refresh", "پارامترهای عمومی (General Parameters)": "General Parameters",
    "قفل کلیدهای دستگاه (LBT)": "Device button locks (LBT)", "ساعت داخلی WE2110": "WE2110 internal clock",
    "تاریخ سرویس بعدی (QAF)": "Next maintenance date (QAF)",
    "نوشتن پارامترهای این صفحه": "Write page parameters", "ارتباط سریال": "Serial communication",
    "تنظیمات چاپگر — Serial 2 (PRS)": "Printer settings — Serial 2 (PRS)",
    "خطوط هدر پرینت (PST 1..6)": "Print header lines (PST 1..6)",
    "ورودی‌های ریموت (RBT 1..4)": "Remote inputs (RBT 1..4)",
    "خواندن نقاط": "Read points", "راهنمای دستورها": "Command reference",
    "  نمایشگر / فایل  ": "  Viewer / File  ", "پاک کردن": "Clear",
    "نمایش راهنما": "Show help", "ارسال": "Send", "  کنسول  ": "  Console  ",
    "  تست I/O  ": "  I/O Test  ", "خواندن همهٔ پارامترها": "Read all parameters",
    "ذخیره JSON": "Save JSON", "ذخیره TXT": "Save TXT", "ذخیره PAR": "Save PAR",
    "بازکردن فایل": "Open file", "نوشتن روی دستگاه": "Write to device",
    "کلید": "Key", "پرسش": "Query", "مقدار": "Value", "نوع": "Type", "توضیح": "Description",
    "فهرست پورت‌ها": "List ports", "تست حلقه (loopback)": "Loopback guide",
    "نمایش داده خام": "Show raw data",
    "اول به دستگاه متصل شوید (دکمهٔ «اتصال» در بالای پنجره).":
      "Connect to the device first (use the Connect button at the top).",
    "هیچ پورتی انتخاب نشده است.": "No port selected.",
    "به شبیه‌ساز WE2110 متصل شد — سخت‌افزار واقعی استفاده نمی‌شود.":
      "Connected to the WE2110 simulator — no physical hardware is in use.",
    "حالت آزمایشی: پاسخ‌ها و وزن به‌صورت مجازی تولید می‌شوند.":
      "Simulation mode: replies and weight readings are generated virtually.",
    "متصل شد — آدرس %d پاسخ داد.": "Connected — address %d responded.",
    "پورت باز شد ولی آدرس %d پاسخ نداد. BusScan را امتحان کنید.":
      "Port opened, but address %d did not respond. Try BusScan.",
    "بدون پاسخ": "No response", "حرکت": "Motion", "پایدار": "Stable",
    "جریان پیوستهٔ وزن دریافت می‌شود.": "Continuous weight stream is being received.",
    "حالت NET: وزن با پرسش MSV? خوانده می‌شود.": "NET mode: weight is read by polling MSV?.",
    "آدرس %d انتخاب شد.": "Address %d selected.",
    "آدرس %d پاسخ نداد.": "Address %d did not respond.",
    "تضاد آدرس": "Address conflict", "BusScan تمام شد.": "BusScan completed.",
    "MIN/MAX صفر شد.": "MIN/MAX cleared.", "خطا": "Error", "خواندن": "Read",
    "پشتیبان‌گیری": "Backup", "قابل نوشتن": "Writable", "فقط خواندن": "Read-only",
    "تجاری": "Trade-relevant", "پشتیبان": "Backup", "پارامتر": "Parameter",
    "بازگردانی": "Restore", "بازگردانی ایمن": "Safe restore",
    "پیش‌نمایش Restore": "Restore preview", "موفق: %d": "Succeeded: %d",
    "ناموفق: %d": "Failed: %d", "قابل خواندن نبود": "Could not be read",
    "گزارش بازگردانی": "Restore report", "راهنمای Loopback": "Loopback guide",
    "راهنمای تست دستی Loopback": "Manual loopback test guide",
    "خروج با وضعیت خروجی نامشخص": "Exit with unknown output state",
    "هشدار خروجی": "Output warning", "دسترسی کامل": "Full access",
    "رمز دسترسی": "Access password", "ذخیره دستگاه": "Save device",
    "ذخیره دائمی تنظیمات": "Save settings permanently",
    "تأیید عملیات تجاری": "Confirm trade-relevant operation",
    "تأیید دستور تجاری": "Confirm trade-relevant command",
    "تغییر مقدار تار": "Change tare value", "تنظیم ساعت": "Set clock",
    "تنظیمات I/O": "I/O settings", "تست خروجی فیزیکی": "Physical output test",
    "کارت I/O در دسترس نیست": "I/O card unavailable", "خطای خروجی": "Output error",
    "نقاط لینریزاسیون خوانده شد.": "Linearisation points read.",
    "فعال‌سازی نقطهٔ لینریزاسیون": "Enable linearisation point",
    "حذف نقطهٔ لینریزاسیون": "Delete linearisation point",
    "شناسهٔ دستگاه (مدل، شماره سریال، نرم‌افزار)": "Device identity (model, serial number, firmware)",
    "آدرس شبکه 00 تا 31": "Network address 00 to 31",
    "نرخ باد / پریتی / بیت داده / بیت استاپ / ترمینیشن": "Baud / parity / data bits / stop bits / termination",
    "فرمت خروجی وزن (MSV)": "Weight output format (MSV)",
    "تنظیمات فیلتر": "Filter settings", "فرمت خودکار سفارشی": "Custom automatic output format",
    "حالت Gross / Net": "Gross / Net mode", "واحد وزن": "Weight unit",
    "مقدار تار": "Tare value", "حالت توزین (Single / Dual / ...)": "Weighing mode (Single / Dual / ...)",
    "تنظیمات تشخیص حرکت": "Motion detection settings", "نرخ اندازه‌گیری": "Measurement rate",
    "وزنه کالیبراسیون": "Calibration weight", "تنظیمات صفر": "Zero settings",
    "تنظیمات Serial 2 / پرینتر": "Serial 2 / printer settings",
    "فرمت تیکت مشتری": "Customer ticket format", "تاریخ سرویس / QA": "Maintenance / QA date",
    "ساعت و تاریخ داخلی دستگاه": "Device internal time and date",
    "پسورد Full (000000 = بدون قفل)": "Full password (000000 = unlocked)",
    "پسورد Safe": "Safe password", "ساختار رنج (Max / e / اعشار / x10)": "Range structure (Max / e / decimal / x10)",
    "نقاط لینریزاسیون": "Linearisation points", "تنظیمات ست‌پوینت (Limit switch)": "Setpoint (limit switch) settings",
    "قفل کلیدها": "Button locks", "خطوط هدر پرینت": "Printer header lines",
    "توابع ورودی ریموت": "Remote input functions", "شمارنده تجاری (Trade counter)": "Trade counter",
    "وضعیت خطا": "Error status", "قرائت جاری در mV/V": "Current reading in mV/V",
    "وضعیت کالیبراسیون صفر": "Zero calibration status", "وضعیت کالیبراسیون اسپن": "Span calibration status",
    "وضعیت خروجی‌ها و ورودی‌ها": "Output and input status", "قرائت وزن": "Weight reading",
    "پارامتر ۵": "Parameter 5", "پارامتر ۶": "Parameter 6", "قفل": "Lock", "متن": "Text",
    "مقدار": "Value", "نوع چاپ": "Print type",
    "خطای ارتباط سریال: %s": "Serial communication error: %s",
    "پورت‌های موجود: %s": "Available ports: %s", "هیچ پورتی انتخاب نشده است.": "No port selected.",
    "در حال باز کردن %s ...": "Opening %s ...", "خطای پورت": "Port error",
    "قطع شد.": "Disconnected.", "پاسخ MSV? قابل‌تجزیه نیست: %s": "Could not parse MSV? reply: %s",
    "خطا در خواندن: %s": "Read error: %s", "خوانده شد: %d پارامتر.": "Read %d parameters.",
    "محدودیت TDD": "TDD limit", "نوشتن": "Write", "مقدار نامعتبر": "Invalid value",
    "یکی از مقادیر شامل جداکننده یا نویسهٔ کنترلی است؛ نوشتن لغو شد.": "A value contains a delimiter or control character; writing was cancelled.",
    "هیچ مقداری برای نوشتن وجود ندارد.": "There are no values to write.",
    "این عملیات %d نوشتن تجاری دارد و شمارنده TDD را افزایش می‌دهد.\\n": "This operation includes %d trade-relevant writes and will increment the TDD counter.\\n",
    "TDD فعلی: %d  →  برآورد پس از عملیات: %d\\n": "Current TDD: %d  →  projected TDD after operation: %d\\n",
    "فرمان‌ها: %s\\n\\nادامه بدهم؟": "Commands: %s\\n\\nContinue?",
    "تغییر مقدار تار": "Change tare value", "این مقدار را فقط با اطلاع از وضعیت واقعی باسکول تنظیم کنید.\\n\\n": "Change this value only when you understand the actual scale state.\\n\\n",
    "فرمان: %s\\n\\nادامه بدهم؟": "Command: %s\\n\\nContinue?",
    "%s: %d از %d دستور پذیرفته نشد.": "%s: %d of %d commands were rejected.",
    "این دستورها پذیرفته نشدند:\\n\\n": "These commands were rejected:\\n\\n",
    "%s: هر %d دستور در RAM دستگاه پذیرفته شد؛ برای ماندگاری، دکمه «ذخیره TDD1» را بزنید.": "%s: all %d commands were accepted into device RAM; press Save TDD1 to persist them.",
    "زمان را به شکل hh.mm.ss و تاریخ را به شکل dd.mm.yy وارد کنید.": "Enter time as hh.mm.ss and date as dd.mm.yy.",
    "تنظیم ساعت: %s؛ برای ماندگاری TDD1 را اجرا کنید.": "Clock set: %s; run TDD1 to persist the setting.",
    "تاریخ سرویس را کامل وارد کنید.": "Enter the complete maintenance date.",
    "تاریخ سرویس: %s؛ برای ماندگاری TDD1 را اجرا کنید.": "Maintenance date set: %s; run TDD1 to persist the setting.",
    "تنظیمات سریال WE2110 با پورت PC یکسان نیست. ": "WE2110 serial settings do not match the PC port. ",
    "پیش از نوشتن پارامترها، تنظیمات اتصال را اصلاح و دوباره متصل شوید.\\n\\n": "Correct the connection settings and reconnect before writing parameters.\\n\\n",
    "تنظیمات BDR دستگاه با پورت PC مطابقت دارد.": "Device BDR settings match the PC port.",
    "مقدار پایان‌دهی گذرگاه باید OFF یا ON باشد.": "Bus termination must be OFF or ON.",
    "خواندن یا تفسیر BDR? ناموفق بود؛ هیچ تنظیمی نوشته نشد.": "Could not read or interpret BDR?; no settings were written.",
    "تنظیمات سریال: %s": "Serial settings: %s",
    "تنظیمات سریال: %d دستور ناموفق.": "Serial settings: %d commands failed.",
    "تنظیمات سریال در RAM پذیرفته شد؛ برای ماندگاری، دکمه «ذخیره TDD1» را بزنید.": "Serial settings were accepted into RAM; press Save TDD1 to persist them.",
    "کالیبراسیون صفر انجام شود؟ پن باید خالی و ترازو پایدار باشد.\\n": "Perform zero calibration? The pan must be empty and the scale stable.\\n",
    "این عمل شمارندهٔ تجاری را بالا می‌برد.": "This action increments the trade counter.",
    "کالیبراسیون اسپن انجام شود؟ وزنهٔ کالیبراسیون باید روی ترازو باشد.\\n": "Perform span calibration? The calibration weight must be on the scale.\\n",
    "POR? پاسخ معتبر نداد؛ وضعیت I/O در دسترس نیست و تست خروجی جدید غیرفعال شد.": "POR? returned no valid response; I/O status is unavailable and new output tests are disabled.",
    "ساختار پاسخ POR? معتبر نیست؛ تست خروجی جدید غیرفعال شد.": "POR? response is invalid; new output tests are disabled.",
    "ابتدا باید POR? پاسخ معتبر بدهد. وجود کارت WE2110/ZS و سیم‌کشی آن را نیز بررسی کنید.": "POR? must return a valid response first. Also verify the WE2110/ZS option card and its wiring.",
    "با فعال‌کردن این حالت، تیک‌زدن خروجی فرمان واقعی به کارت ZS می‌فرستد ": "When this mode is enabled, checking an output sends a real command to the ZS card ",
    "و ممکن است رله یا تجهیز متصل را فعال کند. ": "and may activate a connected relay or device. ",
    "آیا بار خارجی را ایمن کرده‌اید؟": "Have you made the external load safe?",
    "فرمان خروجی پذیرفته نشد؛ وضعیت واقعی خروجی‌ها را از روی سخت‌افزار بررسی کنید.": "The output command was rejected; verify the actual output state on the hardware.",
    "رمز Full باید دقیقاً ۶ رقم باشد.": "The Full password must contain exactly six digits.",
    "خواندن وضعیت DPF? ناموفق بود": "Could not read DPF? status",
    "رمز پذیرفته نشد: %s": "Password rejected: %s",
    "بازکردن دسترسی کامل ناموفق بود.": "Could not unlock Full access.",
    "دستگاه قفل Full ندارد یا دسترسی آن از قبل باز است.": "The device has no Full lock, or access is already unlocked.",
    "دسترسی کامل دستگاه باز شد؛ رمز در برنامه ذخیره نشده است.": "Full access unlocked; the password was not stored by the application.",
    "ابتدا حالت تست خروجی‌ها را غیرفعال کنید. TDD1 ممکن است وضعیت خروجی‌های فیزیکی را نیز ذخیره کند.": "Disable output test mode first. TDD1 may also save the physical output states.",
    "وضعیت خروجی‌ها قابل تفسیر نیست؛ برای جلوگیری از ذخیره حالت نامعلوم، TDD1 اجرا نشد.": "Output state could not be interpreted; TDD1 was not sent to avoid saving an unknown state.",
    "حداقل یک خروجی فیزیکی روشن است. ابتدا همه خروجی‌ها را خاموش و سپس TDD1 را اجرا کنید.": "At least one physical output is ON. Turn all outputs OFF before sending TDD1.",
    "TDD1 ناموفق بود: %s": "TDD1 failed: %s",
    "تنظیمات جاری با TDD1 در حافظه غیرفرار ذخیره شد؛ در صورت فعال بودن رمز Full ممکن است دستگاه دوباره قفل شده باشد.": "Current settings were saved to non-volatile memory with TDD1; the device may have re-locked Full access.",
    "دستور نامعتبر/محافظت‌شده": "Invalid or protected command",
    "باز کردن فایل": "Open file", "متن (*.txt *.dat *.log *.par);;همهٔ فایل‌ها (*.*)": "Text (*.txt *.dat *.log *.par);;All files (*.*)",
    "پشتیبانی چاپ در این نسخه نیست.": "Printing is not supported in this version.",
    "فایل خالی یا ناشناخته است.": "File is empty or unrecognized.",
    "شناسه دستگاه از سربرگ فایل پشتیبان": "Device identity from backup header",
    "فایل پشتیبان": "Backup file", "ساختار فایل JSON پشتیبان معتبر نیست.": "Backup JSON structure is invalid.",
    "فهرست پارامترهای JSON معتبر نیست.": "JSON parameter list is invalid.",
    "هر رکورد پارامتر JSON باید یک شیء دارای کلید متنی باشد.": "Each JSON parameter record must be an object with a text key.",
    "شناسه IDN در سربرگ و فهرست پارامترها یکسان نیست.": "The IDN in the header does not match the parameter list.",
    "پارامتر تکراری در فایل TXT: %s": "Duplicate parameter in TXT file: %s",
    "شناسه دستگاه از فایل ‎.par‎": "Device identity from .par file",
    "هیچ پارامتری در فایل نبود.": "No parameters were found in the file.",
    "اول یک پشتیبان بخوانید یا باز کنید.": "Read or open a backup first.",
    "هیچ پارامتر امن و قابل نوشتنی در این فایل پیدا نشد؛ هیچ فرمانی ارسال نشد.": "No safe, writable parameters were found in this file; no commands were sent.",
    "موارد کنارگذاشته‌شده:": "Skipped items:",
    "فهرست کامل فرمان‌های برنامه‌ریزی‌شده:\\n%s%s\\n\\n": "Full list of planned commands:\\n%s%s\\n\\n",
    "آیا با نوشتن تمام %d پارامتر فهرست‌شده موافق هستید؟": "Do you want to write all %d listed parameters?",
    "مواردی که عمداً نوشته نمی‌شوند:": "Items intentionally not written:",
    "TDD پس از عملیات: %s": "TDD after operation: %s",
    "مقادیر در RAM پذیرفته شدند؛ برای ذخیره دائمی دکمه TDD1 را بزنید.": "Values were accepted into RAM; press TDD1 to save them permanently.",
    "پارامترها خوانده شد؛ دوباره «چاپ همهٔ پارامترها» را بزنید.": "Parameters have been read; select Print All Parameters again.",
    "ابتدا پورت آداپتور سریال را باز کنید.": "Open the serial adapter port first.",
    "این گزینه فقط راهنماست و تست خودکار انجام نمی‌دهد.\\n\\n": "This is a guide only; it does not run an automatic test.\\n\\n",
    "فارسی": "Persian",
    "انجام شد": "Completed", "دستور شناخته نشد / اجرا نشد": "Command not recognized / not executed",
    "ترازو در حرکت است": "Scale is in motion", "خارج از رنج": "Out of range",
    "خطای سیستم": "System error", "دستگاه آماده نیست": "Device is not ready",
    "شبیه‌ساز داخلی HBM WE2110": "Built-in HBM WE2110 simulator",
    "بدون پاسخ به %s": "No response to %s", "%s رد شد (?)": "%s was rejected (?)",
    "بدون پاسخ (تایم‌اوت)": "No response (timeout)",
    "دستگاه به آدرس %d پاسخ نداد": "The device did not respond at address %d",
    "کالیبراسیون / انتقال کالیبراسیون": "Calibration / calibration transfer",
    "BDR? نامعتبر یا ناقص است": "BDR? is invalid or incomplete",
    "baud دستگاه %s / PC %s": "Device baud %s / PC %s",
    "parity دستگاه %s / PC %s": "Device parity %s / PC %s",
    "data bits دستگاه %s / PC %s": "Device data bits %s / PC %s",
    "stop bits دستگاه %s / PC %s": "Device stop bits %s / PC %s",
    "تعداد نوشتن تجاری معتبر نیست.": "Invalid number of trade-relevant writes.",
    "وضعیت قفل Full از DPF? قابل تأیید نیست؛ هیچ فرمان تجاری ارسال نشد.": "Full-lock state could not be verified using DPF?; no trade-relevant command was sent.",
    "دسترسی Full دستگاه قفل است؛ ابتدا رمز شش‌رقمی DPF را در صفحه اتصال وارد کنید.": "Full access is locked; enter the six-digit DPF password on the connection page first.",
    "خواندن TDD ناموفق بود؛ برای جلوگیری از قفل دستگاه، نوشتن لغو شد.": "Could not read TDD; writing was cancelled to avoid locking the indicator.",
    "این عملیات شمارنده TDD را به %d می‌رساند یا از آن عبور می‌دهد؛ دستگاه ممکن است قفل شود.": "This operation would bring TDD to %d or beyond; the indicator may lock.",
    "دستور خالی است.": "The command is empty.",
    "در هر بار فقط یک دستور مجاز است؛ جداکننده و نویسه کنترلی پذیرفته نمی‌شود.": "Only one command is allowed at a time; separators and control characters are not accepted.",
    "ساختار دستور معتبر نیست.": "Invalid command syntax.",
    "این فرمان نوشتن از کنسول عمومی مجاز نیست؛ از روند اختصاصی و محافظت‌شده استفاده کنید.": "This write command is not allowed in the general console; use its dedicated protected workflow.",
    "نوشتن این فرمان در برنامه پیاده‌سازی و ممیزی نشده است؛ فقط Query آن مجاز است.": "This write command has not been implemented and audited; only its query is allowed.",
    "آدرس‌های یافت‌شده: %s": "Found addresses: %s",
    "هیچ دستگاهی پاسخ نداد.": "No device responded.",
    "پورت‌های موجود: %s": "Available ports: %s",
    "پورت‌ها:\\n": "Ports:\\n", "هیچ": "None",
    "خروجی‌های تست قبل از قطع ارتباط به حالت OFF بازگردانده شدند.": "Test outputs were returned to OFF before disconnecting.",
    "وضعیت خروجی‌ها نامشخص": "Output state unknown",
    "ارسال فرمان خاموش‌کردن خروجی‌های تست تأیید نشد. ": "The test-output OFF command was not confirmed. ",
    "تا زمانی که ارتباط برقرار است، اتصال قطع نشد. ": "The connection was not closed while the link remains available. ",
    "وضعیت فیزیکی بارها را نیز بررسی کنید.": "Also verify the physical state of the loads.",
    "اتصال شبیه‌ساز قطع شد.": "Simulator disconnected.",
    "آدرس %d قبلاً روی گذرگاه دیده شده است.": "Address %d has already been seen on the bus.",
    "تغییر آدرس به %d: %s": "Changing address to %d: %s",
    "آدرس تغییر کرد؛ برای ماندگاری TDD1 را اجرا کنید.": "Address changed; run TDD1 to make it persistent.",
    "فرمان تغییر آدرس پذیرفته شد، اما تأیید ADR? در آدرس جدید ناموفق بود؛ اتصال را بررسی کنید.": "The address-change command was accepted, but ADR? verification at the new address failed; check the connection.",
    "دستگاه فرمان را پذیرفت اما پاسخ آدرس جدید تأیید نشد. قبل از ارسال فرمان‌های دیگر اتصال را بررسی کنید.": "The device accepted the command, but the new address was not verified. Check the connection before sending more commands.",
    "فرمان تغییر آدرس پذیرفته شد، اما انتخاب مجدد دستگاه در آدرس جدید ناموفق بود.": "The address-change command was accepted, but selecting the device at the new address failed.",
    "دستگاه در آدرس جدید پاسخ نداد. آدرس و اتصال را بررسی کنید.": "The device did not respond at the new address. Check the address and connection.",
    "دستگاه پیدا شد، اما انتخاب مجدد آدرس %d ناموفق بود. ": "The device was found, but reselecting address %d failed. ",
    "قبل از ارسال فرمان، ارتباط را بررسی کنید.": "Check the connection before sending commands.",
    "فیلتر = %s : %s": "Filter = %s : %s",
    "اتصال": "Connect", "قطع": "Disconnect",
}
def translate(text, language="fa"):
    value = str(text)
    if language != "en":
        return value
    if value in _TRANSLATIONS:
        return _TRANSLATIONS[value]
    # Translate exact embedded labels in compound headings and hints.
    for source in sorted(_TRANSLATIONS, key=len, reverse=True):
        if source and source in value:
            value = value.replace(source, _TRANSLATIONS[source])
    return value

def set_text(widget, source_text, language="fa"):
    """Set a widget caption while retaining its untranslated source for future switches."""
    widget.setProperty("_i18n_source", str(source_text))
    widget.setText(translate(source_text, language))


def apply_to_window(window, language="fa"):
    """Translate visible widget captions without touching parameter values."""
    from PySide6.QtWidgets import (QAbstractButton, QComboBox, QGroupBox, QLabel,
        QLineEdit, QPlainTextEdit, QTabWidget, QTableWidget, QWidget)
    from PySide6.QtCore import Qt
    rtl = language != "en"
    window.setLayoutDirection(Qt.RightToLeft if rtl else Qt.LeftToRight)
    for widget in window.findChildren(QWidget):
        if isinstance(widget, (QLabel, QAbstractButton)):
            if widget.property("_i18n_source") is None:
                widget.setProperty("_i18n_source", widget.text())
            widget.setText(translate(widget.property("_i18n_source"), language))
        if isinstance(widget, QGroupBox):
            if widget.property("_i18n_source") is None:
                widget.setProperty("_i18n_source", widget.title())
            widget.setTitle(translate(widget.property("_i18n_source"), language))
        tooltip = widget.property("_i18n_tooltip")
        if tooltip is None:
            tooltip = widget.toolTip()
            widget.setProperty("_i18n_tooltip", tooltip)
        if tooltip:
            widget.setToolTip(translate(tooltip, language))
        if isinstance(widget, QComboBox):
            for i in range(widget.count()):
                source = widget.itemData(i, Qt.UserRole + 20)
                if source is None:
                    source = widget.itemText(i)
                    widget.setItemData(i, source, Qt.UserRole + 20)
                widget.setItemText(i, translate(source, language))
            if widget.isEditable() and widget.lineEdit():
                source = widget.lineEdit().property("_i18n_placeholder")
                if source is None:
                    source = widget.lineEdit().placeholderText()
                    widget.lineEdit().setProperty("_i18n_placeholder", source)
                widget.lineEdit().setPlaceholderText(translate(source, language))
        if isinstance(widget, (QLineEdit, QPlainTextEdit)):
            source = widget.property("_i18n_placeholder")
            if source is None:
                source = widget.placeholderText()
                widget.setProperty("_i18n_placeholder", source)
            widget.setPlaceholderText(translate(source, language))
        if isinstance(widget, QTabWidget):
            for i in range(widget.count()):
                source = widget.tabBar().tabText(i)
                key = "_i18n_tab_%d" % i
                original = widget.property(key)
                if original is None:
                    original = source
                    widget.setProperty(key, original)
                widget.setTabText(i, translate(original, language))
        if isinstance(widget, QTableWidget):
            for col in range(widget.columnCount()):
                item = widget.horizontalHeaderItem(col)
                if item:
                    key = "_i18n_header_%d" % col
                    original = widget.property(key)
                    if original is None:
                        original = item.text()
                        widget.setProperty(key, original)
                    item.setText(translate(original, language))
            for row in range(widget.rowCount()):
                for col in range(widget.columnCount()):
                    item = widget.item(row, col)
                    if item:
                        original = item.data(Qt.UserRole + 21)
                        if original is None:
                            original = item.text()
                            item.setData(Qt.UserRole + 21, original)
                        item.setText(translate(original, language))
    def translate_menu(menu):
        for action in menu.actions():
            if action.property("_i18n_source") is None:
                action.setProperty("_i18n_source", action.text())
            action.setText(translate(action.property("_i18n_source"), language))
            if action.menu():
                translate_menu(action.menu())
    translate_menu(window.menuBar())
    window.setLayoutDirection(Qt.LeftToRight if not rtl else Qt.RightToLeft)


def command_help(language="fa", persian_text=""):
    """Return the command reference in the selected UI language."""
    if language != "en":
        return persian_text
    return """HBM WE2110 — Command Reference

Protocol
--------
Commands use three uppercase ASCII letters followed by optional parameters.
Queries use a question mark, for example IDN? or IAD?1.
Separate parameters with commas; quote string values with double quotes.
Terminate commands with ';'. Replies are terminated by CRLF.
The first command after opening a connection must always be Sxx (unit select).

Serial interface
----------------
SER 1 must be set to NET for the command interface.
In AUTO.LO / AUTO.HI the indicator streams weight but ignores commands.
In NET mode the application reads weight by polling MSV?.

Reply codes
-----------
0  Command accepted / completed
?  Command not understood or rejected
1  Scale is in motion
2  Value is outside the permitted range
3  System error
4  Device not ready (for example, printer not ready)
Other replies contain the requested data.

Common commands
---------------
CDL       Zero the scale (ZERO)
TAR       Apply the current weight as tare
TAS0/1    Select Gross / Net
TAVvalue  Set numeric tare
STP       Stop continuous weight transmission
RES       Reset the indicator
PORabcd   Set digital outputs 1..4 (0=OFF, 1=ON)

Parameter queries and setters
-----------------------------
ADR? / ADRn       Device address (0..31)
BDR?              Serial interface settings
IDN?              Device identity and firmware
ASF? / ASFx,y     Filter and anti-jitter settings
ENU? / ENUn       Engineering unit
TAS? / TASn       Gross / Net mode
TAV? / TAVvalue   Tare value
MTD? / MTDn       Motion detection
ZST?              Zero settings
CLK?              Internal clock
QAF?              Maintenance date
PRS?              Serial 2 / printer settings
PST?n             Printer header line n (1..6)
PFT? / PFT...     Custom print format (up to 250 characters)
AFT? / AFT...     Automatic output format (up to 50 characters)
LIV?n             Setpoint / limit-switch settings (1..4)
RBT?n             Remote input function (1..4)
LBT?n             Front-panel button lock status
IAD?n             Indication range settings (1..2)
LIC?n             Linearisation point (1..5)
WMD? / WMDx,y     Weighing mode and legal-for-trade mode
ICR? / ICRn       Measurement rate
CWT? / CWTvalue   Calibration weight
LDW / LWT         Zero / span calibration
TDD?              Trade counter
TDD1              Save current settings to non-volatile memory
TDD0              Factory-reset command — blocked by this application

Safety notes
------------
Trade-relevant writes increment TDD. The indicator locks when the counter
reaches 60000. The application performs a preflight check before guarded writes.
Use the dedicated Save TDD1 control to save settings permanently. The app
refuses to issue TDD1 unless POR? confirms that all four physical outputs are OFF.
Never test physical outputs while connected loads are unsafe.

This software is not intended for equipment certified for legal-for-trade use.
Always verify wiring, configuration and calibration on the actual installation.
"""


def about_html(language="fa", author="", version=""):
    if language == "en":
        return (
            "<h2>WE2110 Panel %s</h2>"
            "<p><b>HBM WE2110 weighing indicator configuration tool</b></p>"
            "<p>Serial communication, live weight monitoring, parameter read/write, "
            "calibration, I/O control, and JSON/TXT/PAR backup and restore.</p>"
            "<hr><p><b>Developer:</b> %s<br>"
            "<b>Technology:</b> Python 3 · PySide6 / Qt · pySerial<br>"
            "<b>Version:</b> %s</p>"
            "<p><b>Features</b><br>"
            "• Real indicator communication over a serial port<br>"
            "• Built-in WE2110 simulator for hardware-free testing<br>"
            "• Live weight, BusScan and address management<br>"
            "• Parameter configuration, calibration and I/O control<br>"
            "• JSON, TXT and PAR backup / restore</p>"
            "<p><b>Protocol reference:</b> HBM document <code>1-WE2110/DOC</code>. "
            "The command interface requires <code>SER 1</code> set to <code>NET</code>; "
            "<code>AUTO.LO/AUTO.HI</code> streams weight but ignores commands.</p>"
            "<p><b>Safety:</b> Trade-relevant writes may increment <code>TDD</code>. "
            "Back up settings before changes. This software is not intended for "
            "equipment certified for legal-for-trade use.</p>"
            "<p><b>Source and audit reports:</b><br>"
            "<a href='https://github.com/morteza-taheri/HBM_WE2110_Panel'>"
            "github.com/morteza-taheri/HBM_WE2110_Panel</a></p>"
            "<p><b>License:</b> MIT. HBM reference materials are retained only "
            "for compatibility study.</p>"
        ) % (version, author, version)
    return (
        "<h2>WE2110 Panel %s</h2>"
        "<p><b>نرم‌افزار مدیریت و پیکربندی نشانگر وزن HBM WE2110</b></p>"
        "<p>ابزاری برای ارتباط سریال با نشانگر، مشاهدهٔ وزن زنده، خواندن و ویرایش "
        "پارامترها، کالیبراسیون، کنترل ورودی/خروجی و پشتیبان‌گیری.</p>"
        "<p><b>توسعه‌دهنده:</b> %s<br><b>نسخه:</b> %s</p>"
        "<p><b>هشدار:</b> نوشتن پارامترهای تجاری می‌تواند شمارندهٔ TDD را افزایش دهد. "
        "این نرم‌افزار برای تجهیزات دارای تأییدیهٔ قانونی توزین در نظر گرفته نشده است.</p>"
    ) % (version, author, version)
