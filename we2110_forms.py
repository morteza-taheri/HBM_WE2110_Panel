"""Slice editors for the WE2110 parameter forms.

Every WE2110 parameter is a comma separated argument list.  The 2002 reference
software splits those lists into one field per value, and the field names it
writes into its *.par file are the authoritative description of the slices:

    [ASF1] [ASF2]                     -> ASF?   = 2 values
    [ZST1] .. [ZST4]                  -> ZST?   = 4 values
    [PRS1] .. [PRS6]                  -> PRS?   = 6 values
    [WMD1] [WMD2]                     -> WMD?   = 2 values
    [IAD1_Load] [IAD1_Point]
    [IAD1_Ziffs] [IAD1_Res]           -> IAD?n  = 4 values after the index
    [LIV1_active] [LIV1_Input] [LIV1_Dir]
    [LIV1_Target] [LIV1_Preflight]
    [LIV1_Hysteresis] [LIV1_Level]
    [LIV1_Lock] [LIV1_Alarm]          -> LIV?n  = 9 values after the index
    [QAF1] .. [QAF4]                  -> QAF?   = 4 values

A row here does not try to be clever.  It shows every slice the unit really
returned and sends the same slices back, so a round trip is loss free even for
a software status we have never seen.  Where the manual names an option it is
offered in the dropdown together with the raw code that goes on the wire; an
unknown code from the unit is kept verbatim instead of being silently replaced.
"""

from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import (
    QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
    QPlainTextEdit, QVBoxLayout,
)

ON_OFF = [("OFF", "0"), ("ON", "1")]


def fmt_opt(label, code):
    """Dropdown text: the human name first, the wire code always visible."""
    return "%s  [%s]" % (label, code) if label else str(code)


def split_arg(raw, index=None):
    """'1,60000,3,5,0,0' with index=1 -> ['60000', '3', '5', '0', '0'].

    The index is only stripped when the answer really is a list.  Some units
    reply with a single value that happens to equal the index (LBT?1 -> '1'),
    and stripping that would throw the value away.
    """
    if raw is None:
        return None
    text = str(raw).strip()
    if not text:
        return []
    parts = [p.strip() for p in text.split(",")]
    if index is not None and len(parts) > 1 and parts[0].strip('"') == str(index):
        parts = parts[1:]
    return parts


def code_of(widget):
    """The value that must go on the wire for one editor."""
    if isinstance(widget, QPlainTextEdit):
        return widget.toPlainText().strip()
    if isinstance(widget, QComboBox):
        text = widget.currentText().strip()
        for i in range(widget.count()):
            if widget.itemText(i) == text:
                return str(widget.itemData(i))
        if "  [" in text:                       # user edited a known entry
            return text.rsplit("  [", 1)[1].rstrip("]").strip()
        return text
    return widget.text().strip()


class SliceRow(QFrame):
    """One parameter line: a title plus one editor per comma separated value.

    `fields` is a list of (label, kind, options, width):
        kind 'e' -> free text
        kind 'c' -> editable dropdown, options is [(label, code), ...]
        kind 't' -> multi line text
    """

    def __init__(self, title, fields, key=None, index=None, quoted=False,
                 vertical=False, parent=None):
        super().__init__(parent)
        self.key = key
        self.index = index
        self.quoted = quoted
        self.fields = fields
        self.editors = []

        self.setObjectName("sliceRow")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(4)

        if title:
            head = QLabel(title)
            head.setObjectName("rowtitle")
            outer.addWidget(head)

        if vertical:
            grid = QGridLayout()
            grid.setContentsMargins(0, 0, 0, 0)
            grid.setHorizontalSpacing(6)
            grid.setVerticalSpacing(3)
        else:
            grid = QGridLayout()
            grid.setContentsMargins(0, 0, 0, 0)
            grid.setHorizontalSpacing(6)
            grid.setVerticalSpacing(3)

        for n, (label, kind, options, width) in enumerate(fields):
            if kind == "t":
                w = QPlainTextEdit()
                w.setFixedHeight(78)
            elif kind == "c":
                w = QComboBox()
                w.setEditable(True)
                for lbl, code in (options or []):
                    w.addItem(fmt_opt(lbl, code), str(code))
                if width:
                    w.setFixedWidth(width)
            else:
                w = QLineEdit()
                if width:
                    w.setFixedWidth(width)
            if isinstance(w, QLineEdit) and self.key in {"PFT", "AFT"}:
                # HBM specifies AFT up to 50 characters and PFT up to 250.
                w.setMaxLength(250 if self.key == "PFT" else 50)
            if self.key == "COF" and n == 0 and isinstance(w, QComboBox):
                w.setToolTip("قالب‌های باینری ۰، ۲، ۴، ۶ و ۸ برای نمایش زنده وزن در این نسخه پشتیبانی نمی‌شوند؛ برای نمایش وزن از یکی از قالب‌های ASCII استفاده کنید.")
            if self.key == "PRS":
                if n == 2 and isinstance(w, QComboBox):
                    w.setToolTip("قالب خودکار A تا D یا قالب سفارشی؛ مقدار خالی در پاسخ PRS? حفظ مقدار فعلی را ممکن می‌کند.")
                elif n == 3 and isinstance(w, QLineEdit):
                    w.setValidator(QIntValidator(0, 20, w))
                    w.setToolTip("تعداد ستون خالی: از ۰ تا ۲۰")
                elif n == 4 and isinstance(w, QLineEdit):
                    w.setValidator(QIntValidator(0, 10, w))
                    w.setToolTip("تعداد ردیف خالی: از ۰ تا ۱۰")
            self.editors.append(w)

            cap = QLabel(label)
            cap.setObjectName("fieldcap")
            if vertical:
                cap.setAlignment(cap.alignment() | 0x0001)   # AlignHCenter
                grid.addWidget(cap, 0, n)
                grid.addWidget(w, 1, n)
            else:
                grid.addWidget(cap, n, 0)
                grid.addWidget(w, n, 1)

        if vertical:
            grid.setRowStretch(2, 1)
            grid.setColumnStretch(len(self.editors), 1)
        else:
            grid.setColumnStretch(2, 1)
        outer.addLayout(grid)

    # ------------------------------------------------------------- binding
    @property
    def query(self):
        if self.index is None:
            return "%s?" % self.key
        return "%s?%d" % (self.key, self.index)

    @property
    def setter(self):
        if self.index is None:
            return self.key
        return "%s%d" % (self.key, self.index)

    def clear(self):
        for w in self.editors:
            if isinstance(w, QPlainTextEdit):
                w.setPlainText("")
            elif isinstance(w, QComboBox):
                w.setCurrentText("")
            else:
                w.clear()

    def set_raw(self, raw):
        """Fill the editors from a complete answer such as '1,60000,3,5,0,0'."""
        if raw is None:
            self.clear()
            return
        text = str(raw).strip()
        if len(self.fields) == 1:
            parts = [text]
        else:
            parts = split_arg(text, self.index) or []

        if self.quoted and len(parts) == 1:
            v = parts[0]
            if len(v) >= 2 and v.startswith('"') and v.endswith('"'):
                v = v[1:-1]
            parts = [v]

        for n, w in enumerate(self.editors):
            value = parts[n] if n < len(parts) else ""
            if isinstance(w, QPlainTextEdit):
                w.setPlainText(value)
            elif isinstance(w, QComboBox):
                hit_index = -1
                for i in range(w.count()):
                    if str(w.itemData(i)) == value:
                        hit_index = i
                        break
                if hit_index >= 0:
                    # Select by index, not display text. setCurrentText() can
                    # leave a non-editable combo on its previous item on some
                    # Qt builds even when the supplied text matches.
                    w.setCurrentIndex(hit_index)
                elif value == "":
                    # A blank protocol field is meaningful (notably PRS3,
                    # which the device omits from PRS? replies). A non-editable
                    # combo cannot display it via setCurrentText(""); clear the
                    # selection explicitly so it cannot masquerade as option 0.
                    w.setCurrentIndex(-1)
                else:
                    w.setCurrentText(value)
            else:
                w.setText(value)

    def argument(self):
        """The comma separated argument list to send, or '' when empty."""
        if self.quoted and len(self.fields) == 1:
            # Printer headers and custom formats are positional: the leading
            # and trailing spaces are part of the layout, so they must not be
            # trimmed the way a normal value is.
            w = self.editors[0]
            if isinstance(w, QPlainTextEdit):
                v = w.toPlainText()
            elif isinstance(w, QComboBox):
                v = code_of(w)
            else:
                v = w.text()
            if not v.strip():
                return ""
            if not (v.startswith('"') and v.endswith('"')):
                v = '"%s"' % v
            return v

        vals = [code_of(w) for w in self.editors]
        while vals and vals[-1] == "":
            vals.pop()
        return ",".join(vals)

    def command(self):
        """Full set command, or None when the row holds no value or invalid input."""
        for w in self.editors:
            if (isinstance(w, QLineEdit) and w.validator() and w.text().strip()
                    and not w.hasAcceptableInput()):
                return None
        arg = self.argument()
        if arg == "":
            return None
        if self.key == "PRS":
            return "PRS," + arg
        if self.index is None:
            return "%s%s" % (self.key, arg)
        return "%s%d,%s" % (self.key, self.index, arg)

    def set_editable(self, on):
        for w in self.editors:
            w.setEnabled(on)


# ---------------------------------------------------------------- field specs
# Each entry: (label, kind, options, width)
F_TAS = [("Gross / Net", "c", [("Gross", "0"), ("Net", "1")], 150)]
F_ENU = [("Engineering Unit", "c",
          [("none", "0"), ("g", "1"), ("kg", "2"), ("lb", "3"), ("t", "4")], 160)]
F_TAV = [("Tare Value", "e", None, 150)]
F_MTD = [("Motion Detection", "c",
          [("OFF", "0"), ("slow", "1"), ("medium", "2"), ("fast", "3")], 160)]
F_ASF = [("Filter Setting", "e", None, 90),
         ("Anti Jitter", "c", [("none", "0"), ("fine", "1"), ("coarse", "2")], 160)]
F_ZST = [("Zero on start up", "c", ON_OFF, 150),
         ("Zero tracking", "c", ON_OFF, 150),
         ("Zero setting range", "c",
          [("100 %", "0"), ("20 %", "1"), ("2 %", "2"), ("-1 %", "3"), ("+3 %", "4")], 150),
         ("Zero dead band", "e", None, 130)]
F_LBT = [("قفل", "c", [("active", "0"), ("lock", "1"), ("instant", "2")], 140)]
F_WMD = [("Weighing Mode", "c",
          [("one range", "1"), ("dual range", "2"), ("dual interval", "3"),
           ("mV/V calibration", "4")], 180),
         ("Trade", "c", [("industrial", "0"), ("legal for trade", "1")], 180)]
F_ICR = [("Measuring Rate", "e", None, 110)]
F_IAD = [("Nominal load", "e", None, 120),
         ("Decimal point", "e", None, 100),
         ("Resolution d", "e", None, 100),
         ("x10", "c", [("OFF", "0"), ("ON", "1")], 120)]
F_CWT = [("Calibration Weight", "e", None, 150)]
F_COF = [("قالب خروجی COF", "c", [
    ("۰ - باینری ۴ بایت، MSB اول", "0"),
    ("۱ - ASCII، فقط وزن", "1"),
    ("۲ - باینری ۲ بایت، MSB اول", "2"),
    ("۳ - ASCII، فقط وزن (پیش‌فرض)", "3"),
    ("۴ - باینری ۴ بایت، LSB اول", "4"),
    ("۵ - ASCII، وزن و آدرس", "5"),
    ("۶ - باینری ۲ بایت، LSB اول", "6"),
    ("۷ - ASCII، وزن و آدرس", "7"),
    ("۸ - باینری ۴ بایت همراه وضعیت (P54x+)", "8"),
    ("۹ - ASCII، وزن، آدرس و وضعیت (نامناسب گذرگاه)", "9"),
    ("۱۰ - ASCII، وزن، آدرس و وضعیت", "10"),
    ("۱۱ - ASCII، وضعیت توسعه‌یافته", "11"),
], 270)]
F_PRS = [("SER 2", "c", [("OFF", "0"), ("AUTO.LO", "1"), ("PRINT", "2"),
                         ("SINGLE", "3")], 150),
         ("نوع چاپ", "c", [("Single line", "0"), ("Double line", "1"), ("Ticket", "2"),
                                   ("Auto Single", "3"), ("Auto Double", "4"), ("Auto Ticket", "5"),
                                   ("Total", "6"), ("Auto Total", "7")], 150),
         ("قالب ارسال خودکار (PRS3)", "c", [
             ("قالب خودکار A", "1"), ("قالب خودکار B", "2"),
             ("قالب خودکار C", "3"), ("قالب خودکار D", "4"),
             ("قالب سفارشی", "5")], 170),
         ("تعداد ستون خالی (PRS4)", "e", None, 100),
         ("تعداد ردیف خالی (PRS5)", "e", None, 100),
         ("منبع چاپ (PRS6)", "c", [("DISPLAY", "0"), ("GROSS", "1"), ("NET", "2"),
                                 ("TOTAL", "3")], 140)]
F_PST = [("متن", "e", None, 0)]
F_PFT = [("Customized Printout (max 250 characters)", "e", None, 0)]
F_AFT = [("Auto Output String", "e", None, 0)]
F_RBT = [("Function", "e", None, 160)]
F_LIC = [("مقدار", "e", None, 130)]
F_QAF = [("On/Off", "c", ON_OFF, 110),
         ("Day", "e", None, 70),
         ("Month", "e", None, 70),
         ("Year", "e", None, 80)]

# One limit switch / output channel, in the order the unit reports them.
F_LIV = [("Active", "c", [("off", "0"), ("A", "1"), ("M", "2"), ("0", "3"),
                          ("E", "4"), ("N", "5")], 110),
         ("Source", "c", [("GROSS", "1"), ("NET", "0")], 120),
         ("Direction", "c", [("over", "1"), ("under", "0")], 120),
         ("Target", "e", None, 120),
         ("Preflight", "e", None, 110),
         ("Hysteresis", "e", None, 110),
         ("Logic", "c", [("High", "1"), ("Low", "0")], 110),
         ("Lock", "c", [("free", "0"), ("lock", "1")], 110),
         ("Alarm", "c", [("none", "0"), ("S tone", "1"), ("d double", "2"),
                         ("c continuous", "3"), ("f flash", "4")], 130)]

# Remote input functions (RBT).  The unit answers with the character of the
# assigned function, so the field stays free text and the tooltip lists them.
RBT_HELP = (
    "توابع ورودی ریموت (RBT):\n"
    "  –  بدون تابع\n"
    "  0  کلید ZERO        P  کلید PRINT\n"
    "  t  کلید TARE        b  خالی کردن نمایش\n"
    "  G  کلید GROSS       L  قفل دستگاه\n"
    "  S  نمایش مجموع      C  پاک کردن مجموع\n"
    "  u  لغو آخرین جمع    1  ارسال تکی به Serial 1\n"
    "  2  ارسال تکی به Serial 2\n"
    "  H  نگه‌داشتن نمایش   E  ذخیره قله\n"
    "  F  نمایش وزن زنده"
)
