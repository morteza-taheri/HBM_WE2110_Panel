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

def apply_to_window(window, language="fa"):
    """Translate visible widget captions without touching parameter values."""
    from PySide6.QtWidgets import (QAbstractButton, QComboBox, QGroupBox, QLabel,
        QLineEdit, QPlainTextEdit, QTabWidget, QTableWidget, QWidget)
    from PySide6.QtCore import Qt
    rtl = language != "en"
    window.setLayoutDirection(Qt.RightToLeft if rtl else Qt.LeftToRight)
    for widget in window.findChildren(QWidget):
        if isinstance(widget, (QLabel, QAbstractButton, QGroupBox)):
            if widget.property("_i18n_source") is None:
                widget.setProperty("_i18n_source", widget.text())
            widget.setText(translate(widget.property("_i18n_source"), language))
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
    def translate_menu(menu):
        for action in menu.actions():
            if action.property("_i18n_source") is None:
                action.setProperty("_i18n_source", action.text())
            action.setText(translate(action.property("_i18n_source"), language))
            if action.menu():
                translate_menu(action.menu())
    translate_menu(window.menuBar())
    window.setLayoutDirection(Qt.LeftToRight if not rtl else Qt.RightToLeft)
