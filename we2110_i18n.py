"""Runtime UI localization for WE2110 Panel (Persian / English)."""
from __future__ import annotations

import re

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
    "توابع ورودی ریموت (RBT):\n"
    "  –  بدون تابع\n"
    "  0  کلید ZERO        P  کلید PRINT\n"
    "  t  کلید TARE        b  خالی کردن نمایش\n"
    "  G  کلید GROSS       L  قفل دستگاه\n"
    "  S  نمایش مجموع      C  پاک کردن مجموع\n"
    "  u  لغو آخرین جمع    1  ارسال تکی به Serial 1\n"
    "  2  ارسال تکی به Serial 2\n"
    "  H  نگه‌داشتن نمایش   E  ذخیره قله\n"
    "  F  نمایش وزن زنده":
      "Remote input functions (RBT):\n"
      "  –  no function\n"
      "  0  ZERO key          P  PRINT key\n"
      "  t  TARE key          b  clear display\n"
      "  G  GROSS key         L  lock device\n"
      "  S  show total        C  clear total\n"
      "  u  undo last total   1  single send to Serial 1\n"
      "  2  single send to Serial 2\n"
      "  H  hold display      E  save peak value\n"
      "  F  show live weight",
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
    "این عملیات %d نوشتن تجاری دارد و شمارنده TDD را افزایش می‌دهد.\n": "This operation includes %d trade-relevant writes and will increment the TDD counter.\n",
    "TDD فعلی: %d  →  برآورد پس از عملیات: %d\n": "Current TDD: %d  →  projected TDD after operation: %d\n",
    "فرمان‌ها: %s\n\nادامه بدهم؟": "Commands: %s\n\nContinue?",
    "تغییر مقدار تار": "Change tare value", "این مقدار را فقط با اطلاع از وضعیت واقعی باسکول تنظیم کنید.\n\n": "Change this value only when you understand the actual scale state.\n\n",
    "فرمان: %s\n\nادامه بدهم؟": "Command: %s\n\nContinue?",
    "%s: %d از %d دستور پذیرفته نشد.": "%s: %d of %d commands were rejected.",
    "این دستورها پذیرفته نشدند:\n\n": "These commands were rejected:\n\n",
    "%s: هر %d دستور در RAM دستگاه پذیرفته شد؛ برای ماندگاری، دکمه «ذخیره TDD1» را بزنید.": "%s: all %d commands were accepted into device RAM; press Save TDD1 to persist them.",
    "زمان را به شکل hh.mm.ss و تاریخ را به شکل dd.mm.yy وارد کنید.": "Enter time as hh.mm.ss and date as dd.mm.yy.",
    "تنظیم ساعت: %s؛ برای ماندگاری TDD1 را اجرا کنید.": "Clock set: %s; run TDD1 to persist the setting.",
    "تاریخ سرویس را کامل وارد کنید.": "Enter the complete maintenance date.",
    "تاریخ سرویس: %s؛ برای ماندگاری TDD1 را اجرا کنید.": "Maintenance date set: %s; run TDD1 to persist the setting.",
    "تنظیمات سریال WE2110 با پورت PC یکسان نیست. ": "WE2110 serial settings do not match the PC port. ",
    "پیش از نوشتن پارامترها، تنظیمات اتصال را اصلاح و دوباره متصل شوید.\n\n": "Correct the connection settings and reconnect before writing parameters.\n\n",
    "تنظیمات BDR دستگاه با پورت PC مطابقت دارد.": "Device BDR settings match the PC port.",
    "مقدار پایان‌دهی گذرگاه باید OFF یا ON باشد.": "Bus termination must be OFF or ON.",
    "خواندن یا تفسیر BDR? ناموفق بود؛ هیچ تنظیمی نوشته نشد.": "Could not read or interpret BDR?; no settings were written.",
    "تنظیمات سریال: %s": "Serial settings: %s",
    "تنظیمات سریال: %d دستور ناموفق.": "Serial settings: %d commands failed.",
    "تنظیمات سریال در RAM پذیرفته شد؛ برای ماندگاری، دکمه «ذخیره TDD1» را بزنید.": "Serial settings were accepted into RAM; press Save TDD1 to persist them.",
    "کالیبراسیون صفر انجام شود؟ پن باید خالی و ترازو پایدار باشد.\n": "Perform zero calibration? The pan must be empty and the scale stable.\n",
    "این عمل شمارندهٔ تجاری را بالا می‌برد.": "This action increments the trade counter.",
    "کالیبراسیون اسپن انجام شود؟ وزنهٔ کالیبراسیون باید روی ترازو باشد.\n": "Perform span calibration? The calibration weight must be on the scale.\n",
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
    "فهرست کامل فرمان‌های برنامه‌ریزی‌شده:\n%s%s\n\n": "Full list of planned commands:\n%s%s\n\n",
    "آیا با نوشتن تمام %d پارامتر فهرست‌شده موافق هستید؟": "Do you want to write all %d listed parameters?",
    "مواردی که عمداً نوشته نمی‌شوند:": "Items intentionally not written:",
    "TDD پس از عملیات: %s": "TDD after operation: %s",
    "مقادیر در RAM پذیرفته شدند؛ برای ذخیره دائمی دکمه TDD1 را بزنید.": "Values were accepted into RAM; press TDD1 to save them permanently.",
    "پارامترها خوانده شد؛ دوباره «چاپ همهٔ پارامترها» را بزنید.": "Parameters have been read; select Print All Parameters again.",
    "ابتدا پورت آداپتور سریال را باز کنید.": "Open the serial adapter port first.",
    "این گزینه فقط راهنماست و تست خودکار انجام نمی‌دهد.\n\n": "This is a guide only; it does not run an automatic test.\n\n",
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
    "پورت‌ها:\n": "Ports:\n", "هیچ": "None",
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
    "آماده. پورت را انتخاب کنید و «اتصال» را بزنید.": "Ready. Select a port and click Connect.",
    "خواندن پارامترها از دستگاه و ذخیره در فایل ‎*.par‎": "Read parameters from the device and save them to a *.par file.",
    "نوشتن پارامترها از فایل ‎*.par‎ روی دستگاه": "Write parameters from a *.par file to the device.",
    "چاپ همهٔ پارامترها": "Print all parameters",
    "حالت RS-232/RS-485 و DTR از منوی خود دستگاه (SERIAL > BITS) تنظیم می‌شود؛ ": "RS-232/RS-485 and DTR modes are configured from the indicator menu (SERIAL > BITS); ",
    "این صفحه فقط BDR و قالب/تنظیمات پورت را می‌خواند و حالت فیزیکی رابط را تغییر نمی‌دهد.": "this page only reads BDR and port framing/settings; it does not change the physical interface mode.",
    "۱. حالت توزین (WMD) و نرخ اندازه‌گیری (ICR)": "1. Weighing mode (WMD) and measurement rate (ICR)",
    "۲. کالیبراسیون": "2. Calibration",
    "کالیبراسیون: ۱) حالت توزین و رنج را تنظیم و Write Settings کنید  ": "Calibration: 1) Set the weighing mode and range, then select Write Settings.  ",
    "۲) وزنهٔ کالیبراسیون را وارد کنید  ۳) با پن خالی Zero (LDW)   ": "2) Enter the calibration weight.  3) With the scale unloaded, run Zero (LDW).   ",
    "۴) وزنه را بگذارید و Span (LWT) را بزنید.": "4) Place the calibration weight on the scale and select Span (LWT).",
    "برای تعیین نقطه: وزنهٔ مرجع را روی ترازو بگذارید، مقدار واقعی را ": "To set a point: place a reference weight on the scale, then enter the known true value, ",
    "وارد کنید و Write LICn را بزنید. برای حذف نقطه، تیک LICn on را ": "and select Write LICn. To delete a point, clear the LICn on checkbox. ",
    "بردارید. لینریزاسیون در حالت کالیبراسیون mV/V ممکن نیست.": "Linearisation is not available in mV/V calibration mode.",
    "دستور را وارد کنید و Enter بزنید، مثلاً  MSV?": "Enter a command and press Enter, for example MSV?.",
    "وضعیت ورودی‌ها هر ثانیه با دستور POR? خوانده می‌شود. ": "Input states are read every second using POR?. ",
    "این قابلیت به کارت اختیاری WE2110/ZS نیاز دارد. ": "This feature requires the optional WE2110/ZS card. ",
    "ورودی‌ها و خروجی‌ها به مدار خارجی ۱۲ تا ۲۸ ولت DC نیاز دارند؛ ": "Inputs and outputs require an external 12–28 V DC circuit; ",
    "حداکثر جریان هر خروجی ۰٫۳ آمپر است. ": "maximum current per output is 0.3 A. ",
    "تیک‌زدن خروجی می‌تواند رله یا عملگر واقعی را فعال کند؛ ": "Checking an output may activate a real relay or actuator; ",
    "قبل از تست بار را ایمن کنید. ": "make the load safe before testing. ",
    "پایه‌های DB15 را با کانکتور سریال DB9 اشتباه نگیرید.": "Do not confuse the DB15 connector with the DB9 serial connector.",
    "اگر دستگاه به هیچ دستوری پاسخ نمی‌دهد، مطمئن شوید SER 1 روی NET ": "If the device does not respond to commands, make sure SER 1 is set to NET. ",
    "است. در AUTO.LO دستگاه وزن را می‌فرستد ولی دستورها را نادیده ": "In AUTO.LO the device transmits weight but ignores commands. ",
    "می‌گیرد. اولین دستور همیشه باید Sxx باشد.": "The first command must always be Sxx.",
    "پورت": "Port",
    "پورت باز شد ولی دستگاه به آدرس %d پاسخ نداد.\n\n": "The port opened, but the device did not respond at address %d.\n\n",
    "۱) مطمئن شوید SER 1 روی NET است (در AUTO.LO دستورها نادیده ": "1) Make sure SER 1 is set to NET (in AUTO.LO commands are ignored ",
    "گرفته می‌شوند).\n": "by the device).\n",
    "۲) BusScan را بزنید تا آدرس درست پیدا شود.\n": "2) Run BusScan to find the correct address.\n",
    "۳) Baud و Parity را بررسی کنید.": "3) Check baud rate and parity.",
    "تأیید آدرس": "Confirm address",
    "این عملیات %d نوشتن تجاری دارد و شمارنده TDD را افزایش می‌دهد.\n": "This operation contains %d trade-relevant writes and increments the TDD counter.\n",
    "TDD فعلی: %d  →  برآورد پس از عملیات: %d\n": "Current TDD: %d  →  projected value after operation: %d\n",
    "فرمان‌ها: %s\n\nادامه بدهم؟": "Commands: %s\n\nContinue?",
    "TAV مقدار تار جاری دستگاه را تغییر می‌دهد و مستقیماً بر وزن خالص اثر دارد. ": "TAV changes the device's current tare value and directly affects net weight. ",
    "این مقدار را فقط با اطلاع از وضعیت واقعی باسکول تنظیم کنید.\n\n": "Change this value only when you understand the actual scale state.\n\n",
    "فرمان: %s\n\nادامه بدهم؟": "Command: %s\n\nContinue?",
    "این دستورها پذیرفته نشدند:\n\n": "These commands were rejected:\n\n",
    "پارامترهای عمومی": "General parameters",
    "ساعت": "Clock",
    "تنظیمات ارتباط دستگاه و PC یکسان نیست: ": "Device and PC communication settings do not match: ",
    "؛ ": "; ",
    "عدم تطابق BDR": "BDR mismatch",
    "تنظیمات PC با BDR دستگاه تطبیق ندارد؛ ابتدا اتصال را اصلاح کنید: ": "PC settings do not match the device BDR; correct the connection settings first: ",
    "تنظیمات رنج و حالت توزین و وزنهٔ کالیبراسیون": "Range, weighing mode and calibration-weight settings",
    "کالیبراسیون صفر انجام شود؟ پن باید خالی و ترازو پایدار باشد.\n": "Perform zero calibration? The pan must be empty and the scale stable.\n",
    "Zero (LDW): %s؛ برای ماندگاری TDD1 را اجرا کنید.": "Zero (LDW): %s; run TDD1 to persist the setting.",
    "کالیبراسیون اسپن انجام شود؟ وزنهٔ کالیبراسیون باید روی ترازو باشد.\n": "Perform span calibration? The calibration weight must be on the scale.\n",
    "Span (LWT): %s؛ برای ماندگاری TDD1 را اجرا کنید.": "Span (LWT): %s; run TDD1 to persist the setting.",
    "تأیید می‌کنید کارت WE2110/ZS نصب است و سیم‌کشی DB15 مطابق نقشه HBM انجام شده؟\n": "Confirm that the WE2110/ZS card is installed and the DB15 wiring follows the HBM drawing.\n",
    "تا دریافت پاسخ معتبر POR? فقط فرمان خاموش‌کردن همه خروجی‌ها مجاز است.": "Until a valid POR? response is received, only the all-outputs-OFF command is allowed.",
    "خواندن LIC: %s": "Read LIC: %s",
    "مقدار نقطهٔ %d باید عددی باشد.": "Point %d must be numeric.",
    "نوشتن نقطهٔ لینریزاسیون": "Write linearisation point",
    "نوشتن LIC%d شمارندهٔ تجاری TDD را یک واحد افزایش می‌دهد.\n": "Writing LIC%d increments the TDD trade counter by one.\n",
    "آیا ادامه می‌دهید؟": "Continue?",
    "ابتدا مقدار عددی نقطهٔ %d را وارد کنید.": "Enter a numeric value for point %d first.",
    "فعال‌سازی LIC%d شمارندهٔ تجاری TDD را یک واحد افزایش می‌دهد. ادامه می‌دهید؟": "Enabling LIC%d increments the TDD trade counter by one. Continue?",
    "فعال‌سازی LIC%d: %s؛ برای ماندگاری TDD1 را اجرا کنید.": "Enable LIC%d: %s; run TDD1 to persist the setting.",
    "نقطهٔ LIC%d حذف شود؟ این عمل شمارندهٔ تجاری TDD را یک واحد افزایش می‌دهد.": "Delete LIC%d? This action increments the TDD trade counter by one.",
    "حذف LIC%d: %s": "Delete LIC%d: %s",
    "فرمان TDD1 تمام تنظیمات جاری RAM دستگاه، از جمله مقدار تار جاری، را در حافظه غیرفرار ذخیره می‌کند. ": "TDD1 saves all current device RAM settings, including the current tare value, to non-volatile memory. ",
    "وضعیت خروجی‌های فیزیکی نیز ممکن است ذخیره شود؛ پیش از ذخیره، همه خروجی‌ها را OFF کنید. ": "Physical output states may also be saved; turn all outputs OFF before saving. ",
    "طبق راهنمای فرمان P54، TDD1 شمارنده تجاری را افزایش نمی‌دهد؛ ": "According to the P54 command reference, TDD1 does not increment the trade counter; ",
    "فرمان خطرناک TDD0 برای بازنشانی کارخانه‌ای ارسال نخواهد شد.\n\n": "the dangerous TDD0 factory-reset command will not be sent.\n\n",
    "آیا تنظیمات فعلی دستگاه ذخیره شوند؟": "Save the device's current settings?",
    "%s\n\nتنظیمات ممکن است فقط در RAM باقی مانده باشند. ": "%s\n\nSettings may have remained only in RAM. ",
    "وضعیت دستگاه را بررسی کنید.": "Verify the device state.",
    "ذخیره دائمی تنظیمات تأیید نشد.": "Permanent settings save was not confirmed.",
    "این دستور شمارنده TDD را افزایش می‌دهد.\n": "This command increments the TDD counter.\n",
    "TDD فعلی: %d  →  برآورد پس از دستور: %d\n\n": "Current TDD: %d  →  projected value after command: %d\n\n",
    "   (بدون پاسخ)": "   (No response)",
    "%d پارامتر بررسی شد؛ %d پاسخ واقعی، %d مورد قابل بازیابی.": "%d parameters checked; %d actual replies; restorable values: %d.",
    "هیچ پاسخی از پارامترهای دستگاه دریافت نشد. ": "No replies were received from the device parameters. ",
    "فایل پشتیبان نسازید؛ حالت SER1، آدرس و تنظیمات ارتباطی را بررسی کنید.": "Do not create a backup; check SER1 mode, address and communication settings.",
    "پاسخ دریافت شد، اما هیچ مقدار قابل بازیابی وجود ندارد. ": "A reply was received, but no recoverable values were found. ",
    "گزارش ارتباط و نوع فایل پشتیبان باید بررسی شود.": "Check the communication log and backup file type.",
    "خواندن پایان یافت: %d پاسخ، %d مقدار قابل بازیابی.": "Read finished: %d replies, %d recoverable values.",
    "ابتدا همه پارامترها را از دستگاه بخوانید.": "Read all parameters from the device first.",
    "شناسه IDN از دستگاه دریافت نشده است؛ فایل قابل بازیابی امن نخواهد بود.": "The device IDN was not received; the file cannot be safely restored.",
    "هیچ پارامتر قابل بازیابی در داده‌ها وجود ندارد؛ فایل پشتیبان ساخته نشد.": "No recoverable parameters are present; the backup file was not created.",
    "ذخیرهٔ پشتیبان": "Save backup",
    "خطا در ذخیره پشتیبان": "Backup save error",
    "ذخیره شد: %s": "Saved: %s",
    "متن (*.txt)": "Text (*.txt)",
    "باز کردن پشتیبان": "Open backup",
    "پشتیبان (*.json *.txt *.par);;همهٔ فایل‌ها (*.*)": "Backup (*.json *.txt *.par);;All files (*.*)",
    "%s — %d پارامتر": "%s — %d parameters",
    "باز شد: %s": "Opened: %s",
    "از فایل ‎.par‎": "From .par file",
    "اول به دستگاه متصل شوید.": "Connect to the device first.",
    "ذخیرهٔ فایل ‎.par‎": "Save .par file",
    "پارامتر (*.par)": "Parameter file (*.par)",
    "شناسه IDN از دستگاه دریافت نشد؛ فایل PAR قابل بازیابی امن نیست.": "Device IDN was not received; the PAR file cannot be safely restored.",
    "هیچ پارامتر واقعی برای پشتیبان‌گیری دریافت نشد.": "No real device parameters were received for backup.",
    "باز کردن فایل ‎.par‎": "Open .par file",
    "پارامتر (*.par);;همهٔ فایل‌ها (*.*)": "Parameter (*.par);;All files (*.*)",
    "فایل PAR بارگذاری شد؛ بررسی ایمنی و پیش‌نمایش مشترک آغاز می‌شود.": "PAR file loaded; starting safety checks and shared preview.",
    "\n\nهیچ فرمانی روی دستگاه نوشته نشد.": "\n\nNo commands were written to the device.",
    "%d پارامتر از قبل با بکاپ یکسان است؛ هیچ نوشتنی لازم نیست.": "%d parameters already match the backup; no writes are needed.",
    "\nTDD فعلی: %d  →  برآورد پس از Restore: %d": "\nCurrent TDD: %d  →  projected value after restore: %d",
    "\n\nمواردی که عمداً نوشته نمی‌شوند:": "\n\nItems intentionally not written:",
    "%d پارامتر تغییرکرده در فهرست زیر نوشته خواهد شد.\n": "The following %d changed parameters will be written.\n",
    "%d پارامتر بدون تغییر رد می‌شود.\n": "%d unchanged parameters will be skipped.\n",
    "%d پارامتر مشمول شمارنده تجاری است (اثر واقعی TDD باید روی دستگاه تأیید شود).%s\n\n": "%d parameters are trade-counter guarded (the actual TDD effect must be verified on the device).%s\n\n",
    "فهرست کامل فرمان‌های برنامه‌ریزی‌شده:\n%s%s\n\n": "Full list of planned commands:\n%s%s\n\n",
    "بدون تغییر و ردشده: %d": "Unchanged and skipped: %d",
    "موارد محافظت‌شده/غیرقابل‌خواندن: %d": "Protected / unreadable items: %d",
    "\nخطاها:": "\nErrors:",
    "\nموارد اجرا‌نشده:": "\nNot executed:",
    "\nTDD قبل از عملیات: %s": "\nTDD before operation: %s",
    "\nمقادیر در RAM پذیرفته شدند؛ برای ذخیره دائمی دکمه TDD1 را بزنید.": "\nValues were accepted into RAM; press TDD1 to save them permanently.",
    "پارامترها خوانده شد؛ دوباره «چاپ همهٔ پارامترها» ": "Parameters were read; select Print All Parameters again ",
    "را بزنید.": "to continue.",
    "WE2110 - همهٔ پارامترها": "WE2110 - All parameters",
    "راهنمای دستورها در تب «نمایشگر / فایل» نمایش داده شد.": "The command reference is displayed in the Viewer / File tab.",
    "ابتدا پورت آداپتور سریال را باز کنید.": "Open the serial adapter port first.",
    "این گزینه فقط راهنماست و تست خودکار انجام نمی‌دهد.\n\n": "This option is a guide only; it does not run an automatic test.\n\n",
    "۱) کابل را حتماً از WE2110 جدا کنید.\n": "1) Disconnect the cable from the WE2110.\n",
    "۲) فقط در سمت آداپتور/کامپیوتر، پایه‌های TXD و RXD را مطابق نقشه همان آداپتور به هم وصل کنید.\n": "2) On the adapter/PC side only, connect TXD and RXD according to the adapter's pinout.\n",
    "۳) هرگز پایه‌های ۲ و ۳ را در حالی که کابل به WE2110 متصل است اتصال کوتاه نکنید.\n": "3) Never short pins 2 and 3 while the cable is connected to the WE2110.\n",
    "۴) این برنامه پاسخ Loopback را به‌صورت خودکار تشخیص نمی‌دهد؛ برای تست واقعی از ابزار ترمینال سریال استفاده کنید.": "4) This application does not detect loopback replies automatically; use a serial terminal for a real test.",
    "تم: %s": "Theme: %s",
    "خاموش‌شدن خروجی‌های تست از طریق دستگاه تأیید نشد. ": "The device did not confirm that test outputs were switched OFF. ",
    "ممکن است بار خارجی همچنان فعال باشد. ": "The external load may still be active. ",
    "آیا با وجود این خطر برنامه بسته شود؟": "Close the application despite this risk?",
    "ارتباط قطع است و خاموش‌بودن خروجی‌های تست قابل تأیید نیست. ": "The connection is lost and test outputs cannot be confirmed OFF. ",
    "پیش از نزدیک‌شدن به بار، وضعیت فیزیکی آن را بررسی کنید.": "Verify the physical load state before approaching it.",
    "تنظیم چاپگر": "Setup Printer",
    "پیش از نوشتن پارامترها، تنظیمات اتصال را اصلاح و دوباره متصل شوید.\n\n": "Correct the connection settings and reconnect before writing parameters.\n\n",
    "POR? پاسخ معتبر نداد؛ وضعیت خروجی‌ها نامشخص است و برای جلوگیری از ذخیره ناخواسته TDD1 اجرا نشد.": "POR? did not return a valid response; output state is unknown, so TDD1 was blocked.",
    "پاسخ POR? باید دقیقاً شامل چهار خروجی و چهار ورودی معتبر باشد؛ TDD1 اجرا نشد.": "POR? must contain exactly four valid output and four valid input flags; TDD1 was blocked.",
    "دستور: %s\n\nادامه بدهم؟": "Command: %s\n\nContinue?",
    "دربارهٔ نرم‌افزار": "About the software",
    "شناسه دستگاه (مدل، شماره سریال، نرم‌افزار)": "Device identity (model, serial number, firmware)",
    "مرتضی طاهری": "Morteza Taheri",
    "متن فرمان شامل نویسه‌ای خارج از Latin-1 است؛ ارسال برای جلوگیری از جایگزینی داده لغو شد.": "Command text contains characters outside Latin-1; sending was cancelled to prevent data substitution.",
    "مقدار شامل نویسه‌ای خارج از Latin-1 است و برای جلوگیری از تغییر داده ارسال نمی‌شود": "The value contains characters outside Latin-1 and will not be sent to avoid data corruption.",
    "تعداد ستون خالی (PRS4)": "Offset Columns (PRS4)",
    "تعداد ردیف خالی (PRS5)": "Offset Rows (PRS5)",
    "منبع چاپ (PRS6)": "Print source (PRS6)",
    "تنظیم چاپگر نامعتبر": "Invalid printer settings",
    "PRS4 باید بین ۰ تا ۲۰ و PRS5 بین ۰ تا ۱۰ باشد؛ مقدار نامعتبر ارسال نشد.": "PRS4 must be 0–20 and PRS5 must be 0–10; invalid values were not sent.",
    "تعداد ستون خالی: از ۰ تا ۲۰": "Blank columns: 0 to 20",
    "تعداد ردیف خالی: از ۰ تا ۱۰": "Blank rows: 0 to 10",
    "دستور PRS باید با ویرگول پس از نام فرمان نوشته شود؛ نمونه: PRS,2,3,,2,3": "The PRS setter requires a comma after the command name; for example: PRS,2,3,,2,3",
    "قالب خروجی COF": "COF output format",
    "۰ - باینری ۴ بایت، MSB اول": "0 – Binary, 4 bytes, MSB first",
    "۱ - ASCII، فقط وزن": "1 – ASCII, weight only",
    "۲ - باینری ۲ بایت، MSB اول": "2 – Binary, 2 bytes, MSB first",
    "۳ - ASCII، فقط وزن (پیش‌فرض)": "3 – ASCII, weight only (default)",
    "۴ - باینری ۴ بایت، LSB اول": "4 – Binary, 4 bytes, LSB first",
    "۵ - ASCII، وزن و آدرس": "5 – ASCII, weight and address",
    "۶ - باینری ۲ بایت، LSB اول": "6 – Binary, 2 bytes, LSB first",
    "۷ - ASCII، وزن و آدرس": "7 – ASCII, weight and address",
    "۸ - باینری ۴ بایت همراه وضعیت (P54x+)": "8 – Binary, 4 bytes with status (P54x+)",
    "۹ - ASCII، وزن، آدرس و وضعیت (نامناسب گذرگاه)": "9 – ASCII, weight, address and status (not for bus mode)",
    "۱۰ - ASCII، وزن، آدرس و وضعیت": "10 – ASCII, weight, address and status",
    "۱۱ - ASCII، وضعیت توسعه‌یافته": "11 – ASCII, extended status",
    "قالب‌های باینری ۰، ۲، ۴، ۶ و ۸ برای نمایش زنده وزن در این نسخه پشتیبانی نمی‌شوند؛ برای نمایش وزن از یکی از قالب‌های ASCII استفاده کنید.": "Binary formats 0, 2, 4, 6 and 8 are not supported for live weight display in this version. Select an ASCII format to display weight.",
    "COF? پاسخ معتبر نداد؛ نمایش زنده وزن شروع نشد.": "COF? did not return a valid format; live weight polling was not started.",
    "قالب COF%d باینری است؛ نمایش زنده وزن در این نسخه غیرفعال است. یک قالب ASCII انتخاب کنید.": "COF%d is binary; live weight display is disabled in this version. Select an ASCII format.",
    "COF9 برای حالت گذرگاه توصیه نمی‌شود؛ COF10 یا COF11 مناسب‌تر است.": "COF9 is not recommended in bus mode; COF10 or COF11 is preferable.",
    "قالب COF پشتیبانی‌نشده": "Unsupported COF format",
    "پاسخ MSV? در قالب فعلی باینری یا نامشخص است؛ برای جلوگیری از تجزیه اشتباه، پرس‌وجوی وزن متوقف شد. ابتدا یک قالب ASCII انتخاب کنید.": "The current COF response is binary or unknown. The MSV? weight query was blocked to prevent incorrect parsing; select an ASCII format first.",
    "قالب ارسال خودکار (PRS3)": "Auto transmit format (PRS3)",
    "قالب خودکار A": "Automatic format A",
    "قالب خودکار B": "Automatic format B",
    "قالب خودکار C": "Automatic format C",
    "قالب خودکار D": "Automatic format D",
    "قالب سفارشی": "Customer format",
    "قالب خودکار A تا D یا قالب سفارشی؛ مقدار خالی در پاسخ PRS? حفظ مقدار فعلی را ممکن می‌کند.": "Automatic format A–D or Customer format. A blank PRS? value leaves the current setting unchanged.",
    "پورت باز شد ولی دستگاه به آدرس %d پاسخ نداد.\n\n"
    "۱) مطمئن شوید SER 1 روی NET است (در AUTO.LO دستورها نادیده گرفته می‌شوند).\n"
    "۲) BusScan را بزنید تا آدرس درست پیدا شود.\n"
    "۳) Baud و Parity را بررسی کنید.":
      "The port opened, but the device at address %d did not respond.\n\n"
      "1) Make sure SER 1 is set to NET (in AUTO.LO every command is ignored).\n"
      "2) Run BusScan to find the correct address.\n"
      "3) Check baud rate and parity.",
    "دستگاه پیدا شد، اما انتخاب مجدد آدرس %d ناموفق بود. قبل از ارسال فرمان، ارتباط را بررسی کنید.": "The device was found, but reselecting address %d failed. Check the connection before sending commands.",
    "این عملیات %d نوشتن تجاری دارد و شمارنده TDD را افزایش می‌دهد.\n"
    "TDD فعلی: %d  →  برآورد پس از عملیات: %d\n"
    "فرمان‌ها: %s\n\nادامه بدهم؟":
      "This operation includes %d trade-relevant writes and will increment the TDD counter.\n"
      "Current TDD: %d  →  projected TDD after operation: %d\n"
      "Commands: %s\n\nContinue?",
    "TAV مقدار تار جاری دستگاه را تغییر می‌دهد و مستقیماً بر وزن خالص اثر دارد. این مقدار را فقط با اطلاع از وضعیت واقعی باسکول تنظیم کنید.\n\n"
    "فرمان: %s\n\nادامه بدهم؟":
      "TAV changes the current tare value on the device and directly affects the net weight. "
      "Change this value only when you understand the actual scale state.\n\n"
      "Command: %s\n\nContinue?",
    "نوشتن LIC%d شمارندهٔ تجاری TDD را یک واحد افزایش می‌دهد.\nآیا ادامه می‌دهید؟": "Writing LIC%d increments the trade counter TDD by one.\nContinue?",
    "%s\n\nتنظیمات ممکن است فقط در RAM باقی مانده باشند. وضعیت دستگاه را بررسی کنید.": "%s\n\nSettings may exist only in RAM. Check the device state.",
    "این دستور شمارنده TDD را افزایش می‌دهد.\n"
    "TDD فعلی: %d  →  برآورد پس از دستور: %d\n\n"
    "دستور: %s\n\nادامه بدهم؟":
      "This command increments the TDD counter.\n"
      "Current TDD: %d  →  projected TDD after the command: %d\n\n"
      "Command: %s\n\nContinue?",
    "%d پارامتر تغییرکرده در فهرست زیر نوشته خواهد شد.\n"
    "%d پارامتر بدون تغییر رد می‌شود.\n"
    "%d پارامتر مشمول شمارنده تجاری است (اثر واقعی TDD باید روی دستگاه تأیید شود).%s\n\n"
    "فهرست کامل فرمان‌های برنامه‌ریزی‌شده:\n%s%s\n\n"
    "آیا با نوشتن تمام %d پارامتر فهرست‌شده موافق هستید؟":
      "%d changed parameters will be written from the list below.\n"
      "%d unchanged parameters will be skipped.\n"
      "%d parameters are trade-relevant (the real TDD impact must be verified on the device).%s\n\n"
      "Full list of planned commands:\n%s%s\n\n"
      "Do you agree to write all %d listed parameters?",
}
def translate(text, language="fa"):
    value = str(text)
    if language != "en":
        return value
    if value in _TRANSLATIONS:
        return _TRANSLATIONS[value]

    # Preserve dynamic values in messages whose source text contains %s / %d.
    # This lets formatted counts, addresses and filenames be translated too.
    for source in sorted((key for key in _TRANSLATIONS if "%" in key),
                         key=len, reverse=True):
        parts = re.split(r"(%[sd])", source)
        pattern = ""
        for part in parts:
            if part == "%s":
                pattern += "(.*?)"
            elif part == "%d":
                pattern += "(-?\\d+)"
            else:
                pattern += re.escape(part)
        match = re.fullmatch(pattern, value, flags=re.DOTALL)
        if match:
            translated = _TRANSLATIONS[source]
            for placeholder, captured in zip(
                    [part for part in parts if part in ("%s", "%d")],
                    match.groups()):
                translated = translated.replace(placeholder, captured, 1)
            return translated

    # Translate exact embedded labels in compound headings and hints.
    for source in sorted(_TRANSLATIONS, key=len, reverse=True):
        if source and "%" not in source and source in value:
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
                    # Column 2 contains raw device values (including user-defined
                    # print strings); never translate or alter that data.
                    if col == 2:
                        continue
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


def about_html(language="en", author="", version=""):
    repo = "https://github.com/morteza-taheri/HBM_WE2110_Panel"
    links_en = (
        "<p><b>Project links</b><br>"
        "<a href='%s'>GitHub source repository</a><br>"
        "<a href='%s/blob/main/README.md'>README and user guide</a><br>"
        "<a href='%s/blob/main/docs/PROTOCOL.md'>WE2110 protocol notes</a><br>"
        "<a href='%s/blob/main/docs/manual/WE2110-User-Manual.pdf'>HBM WE2110 manual (PDF)</a><br>"
        "<a href='%s/blob/main/LICENSE'>MIT license</a><br>"
        "<a href='%s/issues'>Bug reports and feature requests</a></p>"
    ) % (repo, repo, repo, repo, repo, repo)
    links_fa = (
        "<p><b>پیوندهای پروژه</b><br>"
        "<a href='%s'>مخزن کد در GitHub</a><br>"
        "<a href='%s/blob/main/README.md'>راهنمای برنامه و روش استفاده</a><br>"
        "<a href='%s/blob/main/docs/PROTOCOL.md'>مستندات پروتکل WE2110</a><br>"
        "<a href='%s/blob/main/docs/manual/WE2110-User-Manual.pdf'>دفترچه راهنمای HBM WE2110 (PDF)</a><br>"
        "<a href='%s/blob/main/LICENSE'>مجوز MIT</a><br>"
        "<a href='%s/issues'>گزارش اشکال و پیشنهاد قابلیت</a></p>"
    ) % (repo, repo, repo, repo, repo, repo)
    if language == "en":
        return (
            "<h2>WE2110 Panel %s</h2>"
            "<p><b>HBM WE2110 weighing indicator configuration and service tool</b></p>"
            "<p>Connects to the indicator over Serial 1; displays live weight; reads, "
            "edits and writes parameters; provides calibration and I/O controls; "
            "and supports JSON, TXT and original PAR backup/restore.</p>"
            "<hr><p><b>Developer:</b> %s<br>"
            "<b>Technology:</b> Python 3 · PySide6 / Qt · pySerial<br>"
            "<b>Version:</b> %s</p>"
            "<p><b>Important interface note:</b> Set <code>SER 1</code> to "
            "<code>NET</code> for command/query operation. In <code>AUTO.LO</code> "
            "or <code>AUTO.HI</code>, the indicator streams weight and ignores commands. "
            "The application uses live stream frames when present and polls "
            "<code>MSV?</code> when the stream becomes inactive.</p>"
            "<p><b>Safety:</b> Trade-relevant writes may increment <code>TDD</code>. "
            "Back up settings before making changes. This software is not intended "
            "for equipment certified for legal-for-trade use.</p>"
            "%s"
            "<p><b>License:</b> MIT. HBM reference materials are retained only "
            "for compatibility study.</p>"
        ) % (version, author, version, links_en)
    return (
        "<h2>WE2110 Panel %s</h2>"
        "<p><b>نرم‌افزار مدیریت، پیکربندی و سرویس نشانگر وزن HBM WE2110</b></p>"
        "<p>ارتباط از طریق Serial 1، نمایش وزن زنده، خواندن و ویرایش پارامترها، "
        "کالیبراسیون، کنترل ورودی/خروجی و پشتیبان‌گیری و بازگردانی فایل‌های "
        "JSON، TXT و PAR.</p>"
        "<hr><p><b>توسعه‌دهنده:</b> %s<br>"
        "<b>فناوری:</b> Python 3 · PySide6 / Qt · pySerial<br>"
        "<b>نسخه:</b> %s</p>"
        "<p><b>نکتهٔ مهم ارتباط:</b> برای اجرای فرمان‌ها و پرس‌وجوها، "
        "<code>SER 1</code> باید روی <code>NET</code> باشد. در حالت‌های "
        "<code>AUTO.LO</code> و <code>AUTO.HI</code> دستگاه وزن را پیوسته می‌فرستد "
        "اما به فرمان‌ها پاسخ نمی‌دهد. برنامه در صورت وجود، از فریم‌های پیوسته "
        "استفاده می‌کند و با متوقف‌شدن جریان، فرمان <code>MSV?</code> را می‌پرسد.</p>"
        "<p><b>ایمنی:</b> نوشتن پارامترهای تجاری ممکن است شمارندهٔ <code>TDD</code> "
        "را افزایش دهد. پیش از تغییرات از تنظیمات پشتیبان بگیرید. این نرم‌افزار "
        "برای تجهیزات دارای تأییدیهٔ قانونی توزین در نظر گرفته نشده است.</p>"
        "%s"
        "<p>فایل‌ها و مستندات HBM صرفاً برای بررسی سازگاری و مهندسی معکوس نگهداری می‌شوند.</p>"
    ) % (version, author, version, links_fa)
