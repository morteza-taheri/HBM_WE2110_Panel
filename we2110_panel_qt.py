"""WE2110 Panel - Qt edition.

A serial tool for the HBM WE2110 weighing indicator that covers the same
ground as the original 2002 "WE2110_Panel" software:

  * Select        - COM port, baud, parity, data bits, 32 address fields, BusScan
  * Measurement   - live weight, MAX / MIN / MAX-MIN, ZERO / NET / TARE
  * Parameters    - general parameters, internal clock, maintenance date
  * Serial setup  - bus termination, COF, printer settings, header strings
  * Adjustment    - weighing mode, indication ranges, calibration (LDW / LWT)
  * I/O Control   - four limit switches (LIV) and four remote inputs (RBT)
  * Linearisation - five linearisation points (LIC)
  * Commands      - file viewer, command console, I/O test
  * Backup        - read all parameters, save / restore *.json, *.txt, *.par
  * Diagnostics   - raw monitor, port list, loopback

The command set follows HBM document 1-WE2110/DOC.

Important: the command interface only answers when SER 1 is set to NET.
In AUTO.LO the unit streams the weight but ignores every command.
"""

import csv
import datetime as dt
import json
import os
import queue
import re
import sys
import threading
import time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QFont, QIcon, QKeySequence, QTextDocument
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QCheckBox, QComboBox, QDialog, QFileDialog, QFrame,
    QGridLayout, QGroupBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMainWindow, QMessageBox, QPlainTextEdit, QProgressBar, QPushButton,
    QScrollArea, QSpinBox, QTabWidget, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)

import we2110_core as core
import we2110_forms as forms
import we2110_theme as theme
import we2110_i18n as i18n

# Translate standard dialogs at the presentation boundary. Protocol strings,
# parameter values and command payloads are never passed through this layer.
_QMessageBox = QMessageBox
_QFileDialog = QFileDialog

class _LocalizedMessageBox:
    Yes = _QMessageBox.Yes
    No = _QMessageBox.No
    Ok = _QMessageBox.Ok
    Cancel = _QMessageBox.Cancel

    @staticmethod
    def _args(parent, title, text):
        language = getattr(parent, "language", "fa")
        return i18n.translate(title, language), i18n.translate(text, language)

    @staticmethod
    def information(parent, title, text, *args, **kwargs):
        title, text = _LocalizedMessageBox._args(parent, title, text)
        return _QMessageBox.information(parent, title, text, *args, **kwargs)

    @staticmethod
    def warning(parent, title, text, *args, **kwargs):
        title, text = _LocalizedMessageBox._args(parent, title, text)
        return _QMessageBox.warning(parent, title, text, *args, **kwargs)

    @staticmethod
    def critical(parent, title, text, *args, **kwargs):
        title, text = _LocalizedMessageBox._args(parent, title, text)
        return _QMessageBox.critical(parent, title, text, *args, **kwargs)

    @staticmethod
    def question(parent, title, text, *args, **kwargs):
        title, text = _LocalizedMessageBox._args(parent, title, text)
        return _QMessageBox.question(parent, title, text, *args, **kwargs)

    @staticmethod
    def about(parent, title, text):
        title, text = _LocalizedMessageBox._args(parent, title, text)
        return _QMessageBox.about(parent, title, text)

QMessageBox = _LocalizedMessageBox

class _LocalizedFileDialog:
    @staticmethod
    def _call(method, parent, args, kwargs):
        language = getattr(parent, "language", "fa")
        values = list(args)
        if values:
            values[0] = i18n.translate(values[0], language)
        if len(values) > 2:
            values[2] = i18n.translate(values[2], language)
        return method(parent, *values, **kwargs)

    @staticmethod
    def getOpenFileName(parent, *args, **kwargs):
        return _LocalizedFileDialog._call(_QFileDialog.getOpenFileName, parent, args, kwargs)

    @staticmethod
    def getSaveFileName(parent, *args, **kwargs):
        return _LocalizedFileDialog._call(_QFileDialog.getSaveFileName, parent, args, kwargs)

QFileDialog = _LocalizedFileDialog

APP_NAME = "WE2110 Panel"
APP_VER = "3.2.0"
APP_AUTHOR = "مرتضی طاهری"

THEME_CHOICES = [("خودکار (ویندوز)", "auto"), ("روشن", "light"), ("تاریک", "dark")]
LANGUAGE_CHOICES = [("فارسی", "fa"), ("English", "en")]
BAUD_RATES = ["1200", "2400", "4800", "9600", "19200", "38400", "57600", "115200"]
PARITIES = [("none", "N"), ("even", "E"), ("odd", "O")]
DATABITS = ["8", "7"]

CMD_HELP = """خلاصهٔ دستورهای WE2110 (HBM 1-WE2110/DOC)

دستور: سه حرف بزرگ، پرسش: چهار حرف با علامت ? در پایان
پارامترها با کاما جدا می‌شوند، رشته‌ها در "..." قرار می‌گیرند
پایان دستور: ; یا LF یا CRLF      پاسخ همیشه با CRLF تمام می‌شود

  0 = انجام شد          ? = رد شد / شناخته نشد
  1 = در حرکت           2 = خارج از رنج
  3 = خطای سیستم        4 = دستگاه آماده نیست

اولین دستور همیشه باید Sxx (انتخاب واحد) باشد.

--- کالیبراسیون ---
LDW  کالیبراسیون صفر (Zero Dead Load)     CWT  تعیین وزنه کالیبراسیون
LWT  کالیبراسیون اسپن                     LIC  لینریزاسیون (LICn,مقدار)
MDD  انتقال کالیبراسیون                   IAD  ساختار رنج: IADn,بار,اعشار,دقت,x10
WMD  حالت توزین (1..4) و حالت قانونی      ICR  نرخ اندازه‌گیری
ENU  واحد (0=بدون 1=g 2=kg 3=lb 4=t)

--- پارامترهای کار ---
ASF  فیلتر: ASFفیلتر,آنتی‌جیتر        AFT  رشتهٔ خروجی خودکار
COF  فرمت پاسخ MSV?                   CLK  ساعت و تاریخ
DPF / DPS  رمز کامل / رمز ایمن        LBT  قفل کلیدها (LBTn,0|1|2)
LIV  ست‌پوینت: LIVn,active,source,dir,target,preflight,hyst,logic,lock,alarm
MTD  تشخیص حرکت                       PFT  فرمت تیکت مشتری
PRS  تنظیمات Serial 2 / پرینتر        PST  خطوط هدر پرینت (PSTn,"متن")
QAF  تاریخ سرویس                      RBT  توابع ورودی ریموت
ZST  تنظیمات صفر: ZST1..4

--- ارتباط ---
ADR  آدرس 00..31      BDR  baud,parity,databits,stopbits,termination
IDN  شناسهٔ دستگاه     Sxx  انتخاب واحد

--- دستورهای عمومی ---
CDL  صفر کردن (ZERO)  TAR  تار کردن      TAS  انتخاب Gross/Net
TAV  تار عددی         POR  خروجی‌های دیجیتال
PRT  چاپ اجباری       RES  ریست          STP  توقف ارسال پیوسته
TDD  شمارندهٔ تجاری

--- پرسش‌ها ---
ADR? AFT? ASF? BDR? CLK? COF? CWT? DPF? DPS? ENU? ESR? IAD?n ICR? IDN?
LBT?n LDW? LIC?n LIV?n LWT? MDD?1 MSV? MTD? PFT? POR? PRS? PRT? PST?n
QAF? RBT?n TAS? TAV? TDD? VAL? WMD? ZST?

نکته: هر نوشتن پارامتر تجاری، شمارندهٔ تجاری (TDD) را یک واحد بالا می‌برد.
با رسیدن به 60000 دستگاه قفل می‌شود و باید به کارخانه برگردد.
"""


def base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def data_dir():
    d = os.path.join(base_dir(), "WE2110-Panel-Data")
    for sub in ("", "backups", "logs"):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    return d


def icon_path():
    """The original WE2110 application icon.

    Taken from HBM/WE2110/We2110.ico and re-packed as assets/we2110.ico with
    the additional sizes Windows asks for. When frozen, PyInstaller unpacks the
    icon into the temporary bundle directory (_MEIPASS).
    """
    names = ("we2110.ico",)
    roots = []
    if getattr(sys, "frozen", False):
        roots.append(getattr(sys, "_MEIPASS", ""))
        roots.append(os.path.dirname(sys.executable))
    else:
        here = os.path.dirname(os.path.abspath(__file__))
        roots.append(os.path.join(here, "assets"))
        roots.append(here)
    for root in roots:
        if not root:
            continue
        for name in names:
            path = os.path.join(root, name)
            if os.path.exists(path):
                return path
    return None


def app_icon():
    path = icon_path()
    return QIcon(path) if path else QIcon()


# ------------------------------------------------------------------ plumbing
class _Job(threading.Thread):
    """Runs one blocking function off the GUI thread."""

    def __init__(self, fn):
        super().__init__(daemon=True)
        self.fn = fn
        self.result = None
        self.error = None

    def run(self):
        try:
            self.result = self.fn()
        except Exception as exc:                      # noqa: BLE001
            self.error = exc


class _HistoryEdit(QLineEdit):
    """Command line with Up/Down history, like the original software."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.history = []
        self.pos = 0

    def remember(self, text):
        if text and (not self.history or self.history[-1] != text):
            self.history.append(text)
        self.pos = len(self.history)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Up and self.history:
            self.pos = max(0, self.pos - 1)
            self.setText(self.history[self.pos])
            return
        if event.key() == Qt.Key_Down and self.history:
            self.pos = min(len(self.history), self.pos + 1)
            self.setText("" if self.pos >= len(self.history) else self.history[self.pos])
            return
        super().keyPressEvent(event)


def _page():
    w = QWidget()
    w.setObjectName("page")
    lay = QVBoxLayout(w)
    lay.setContentsMargins(12, 12, 12, 12)
    lay.setSpacing(10)
    return w, lay


def _scroll(inner):
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    sa.setFrameShape(QFrame.NoFrame)
    sa.setWidget(inner)
    return sa


def _lab(text, name=None):
    l = QLabel(text)
    if name:
        l.setObjectName(name)
    return l


def _btn(text, slot, primary=False, danger=False):
    b = QPushButton(text)
    if primary:
        b.setObjectName("primary")
    if danger:
        b.setObjectName("danger")
    b.clicked.connect(slot)
    return b


# -------------------------------------------------------------------- window
class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("%s  %s" % (APP_NAME, APP_VER))
        self.setWindowIcon(app_icon())
        QApplication.setWindowIcon(app_icon())
        self.resize(1060, 780)

        self.language = "fa"
        self.dev = None
        self._pending_error = None
        self.poller = None
        self._cof_format = None
        self._cof_ready = False
        self.weight = None
        self.wmin = None
        self.wmax = None
        self.frames = 0
        self.frames_seen = 0
        self._last_valid_frame_at = 0.0
        self._poller_retry_after = 0.0
        self.status_text = ""
        self._por_read_pending = False
        self._zs_io_available = None
        self.rows = {}
        self.addr_buttons = {}
        self.scan_result = {}
        self.jobs = []
        self.cfg = {}
        self.cancel_flag = False
        self.frame_q = queue.Queue()
        self.items = None
        self.IDX_COMMANDS = 7

        self._build_menu()
        self._build_ui()
        self._load_settings()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(60)

        self.por_timer = QTimer(self)
        self.por_timer.setInterval(1000)
        self.por_timer.timeout.connect(self.read_por)

        self.theme_timer = QTimer(self)
        self.theme_timer.timeout.connect(self._watch_system_theme)
        self.theme_timer.start(2500)
        self._last_sys_dark = theme.windows_is_dark()

        self.refresh_ports()
        self.say("آماده. پورت را انتخاب کنید و «اتصال» را بزنید.")

    # ------------------------------------------------------------- menu
    def _build_menu(self):
        bar = self.menuBar()

        m_file = bar.addMenu("فایل")
        a = QAction("خواندن پارامترها از دستگاه و ذخیره در فایل ‎*.par‎", self)
        a.triggered.connect(self.menu_save_par)
        m_file.addAction(a)
        a = QAction("نوشتن پارامترها از فایل ‎*.par‎ روی دستگاه", self)
        a.triggered.connect(self.menu_load_par)
        m_file.addAction(a)
        m_file.addSeparator()
        a = QAction("خروج", self)
        a.setShortcut(QKeySequence("F10"))
        a.triggered.connect(self.close)
        m_file.addAction(a)

        m_print = bar.addMenu("چاپ")
        a = QAction("چاپ همهٔ پارامترها", self)
        a.triggered.connect(self.print_all)
        m_print.addAction(a)
        a = QAction("تنظیم چاپگر", self)
        a.triggered.connect(self.setup_printer)
        m_print.addAction(a)

        m_help = bar.addMenu("راهنما")
        a = QAction("مقدمه و دستورها", self)
        a.setShortcut(QKeySequence("F1"))
        a.triggered.connect(self.show_help)
        m_help.addAction(a)
        a = QAction("درباره", self)
        a.triggered.connect(self.show_about)
        m_help.addAction(a)

    # --------------------------------------------------------------- ui
    def _build_ui(self):
        root = QWidget()
        root.setObjectName("page")
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        outer.addWidget(self._build_header())

        self.tabs = QTabWidget()
        self.tabs.addTab(self.tab_select(), "  انتخاب  ")
        self.tabs.addTab(self.tab_measure(), "  اندازه‌گیری  ")
        self.tabs.addTab(self.tab_params(), "  پارامترها  ")
        self.tabs.addTab(self.tab_serial(), "  تنظیمات سریال  ")
        self.tabs.addTab(self.tab_adjust(), "  کالیبراسیون  ")
        self.tabs.addTab(self.tab_io(), "  کنترل I/O  ")
        self.tabs.addTab(self.tab_lin(), "  لینریزاسیون  ")
        self.tabs.addTab(self.tab_commands(), "  دستورات  ")
        self.tabs.addTab(self.tab_backup(), "  پشتیبان‌گیری  ")
        self.tabs.addTab(self.tab_diag(), "  عیب‌یابی  ")
        outer.addWidget(self.tabs, 1)

        self.setCentralWidget(root)
        self.statusBar().showMessage("آماده")
        self.prog = QProgressBar()
        self.prog.setFixedWidth(180)
        self.prog.setVisible(False)
        self.statusBar().addPermanentWidget(self.prog)

    def _build_header(self):
        head = QFrame()
        head.setObjectName("header")
        head.setFixedHeight(62)
        lay = QHBoxLayout(head)
        lay.setContentsMargins(14, 8, 14, 8)
        lay.setSpacing(8)

        title = _lab("%s" % APP_NAME, "apptitle")
        lay.addWidget(title)
        lay.addSpacing(10)

        lay.addWidget(_lab("پورت:", "dark"))
        self.cb_port = QComboBox()
        self.cb_port.setMinimumWidth(270)
        lay.addWidget(self.cb_port)

        lay.addWidget(_lab("Baud:", "dark"))
        self.cb_baud = QComboBox()
        self.cb_baud.addItems(BAUD_RATES)
        self.cb_baud.setCurrentText("9600")
        self.cb_baud.setFixedWidth(96)
        lay.addWidget(self.cb_baud)

        lay.addWidget(_lab("ADR:", "dark"))
        self.sp_addr = QSpinBox()
        self.sp_addr.setRange(0, 31)
        self.sp_addr.setFixedWidth(64)
        lay.addWidget(self.sp_addr)

        self.btn_conn = _btn("اتصال", self.toggle_connect, primary=True)
        self.btn_conn.setFixedWidth(96)
        lay.addWidget(self.btn_conn)

        self.btn_save_device = _btn("ذخیره TDD1", self.save_device_settings)
        self.btn_save_device.setFixedWidth(112)
        self.btn_save_device.setEnabled(False)
        lay.addWidget(self.btn_save_device)

        lay.addStretch(1)

        self.lbl_head_weight = _lab("---", "blockval")
        self.lbl_head_weight.setAlignment(Qt.AlignCenter)
        self.lbl_head_weight.setMinimumWidth(150)
        lay.addWidget(self.lbl_head_weight)
        self.lbl_head_unit = _lab("", "dark")
        lay.addWidget(self.lbl_head_unit)

        lay.addSpacing(10)
        lay.addWidget(_lab("تم:", "dark"))
        self.cb_theme = QComboBox()
        for label, _mode in THEME_CHOICES:
            self.cb_theme.addItem(label)
        self.cb_theme.setFixedWidth(130)
        self.cb_theme.currentIndexChanged.connect(self.on_theme_changed)
        lay.addWidget(self.cb_theme)

        lay.addWidget(_lab("زبان:", "dark"))
        self.cb_language = QComboBox()
        for label, _code in LANGUAGE_CHOICES:
            self.cb_language.addItem(label)
        self.cb_language.setFixedWidth(105)
        self.cb_language.currentIndexChanged.connect(self.on_language_changed)
        lay.addWidget(self.cb_language)
        return head

    # ------------------------------------------------------------ tab: select
    def tab_select(self):
        page, lay = _page()

        top = QHBoxLayout()
        top.setSpacing(14)

        box = QGroupBox("ارتباط (Communication)")
        g = QGridLayout(box)
        g.addWidget(_lab("COM"), 0, 0)
        self.sel_port = QComboBox()
        self.sel_port.setMinimumWidth(190)
        g.addWidget(self.sel_port, 0, 1)
        self.btn_scan_ports = _btn("تازه‌سازی", self.refresh_ports)
        g.addWidget(self.btn_scan_ports, 0, 2)

        g.addWidget(_lab("Baud"), 1, 0)
        self.sel_baud = QComboBox()
        self.sel_baud.addItems(BAUD_RATES)
        self.sel_baud.setCurrentText("9600")
        g.addWidget(self.sel_baud, 1, 1)

        g.addWidget(_lab("Parity"), 2, 0)
        self.sel_parity = QComboBox()
        for label, _c in PARITIES:
            self.sel_parity.addItem(label)
        g.addWidget(self.sel_parity, 2, 1)

        g.addWidget(_lab("Data bits"), 3, 0)
        self.sel_bits = QComboBox()
        self.sel_bits.addItems(DATABITS)
        g.addWidget(self.sel_bits, 3, 1)

        g.addWidget(_lab("Stop bits"), 4, 0)
        self.sel_stopbits = QComboBox()
        self.sel_stopbits.addItems(["1", "2"])
        self.sel_stopbits.setCurrentText("1")
        g.addWidget(self.sel_stopbits, 4, 1)
        g.setColumnStretch(1, 1)

        self.btn_apply_link = _btn("اتصال با این تنظیمات", self.connect_with_select)
        g.addWidget(self.btn_apply_link, 5, 0, 1, 3)

        g.addWidget(_lab("Full password (6 digits)"), 6, 0)
        self.in_full_password = QLineEdit()
        self.in_full_password.setEchoMode(QLineEdit.Password)
        self.in_full_password.setMaxLength(6)
        self.in_full_password.setPlaceholderText("••••••")
        g.addWidget(self.in_full_password, 6, 1)
        self.btn_unlock_full = _btn("بازکردن دسترسی کامل", self.unlock_full_access)
        g.addWidget(self.btn_unlock_full, 6, 2)
        g.addWidget(_lab("رمز فقط برای بازکردن دسترسی به دستگاه ارسال می‌شود و ذخیره یا در گزارش ثبت نمی‌شود.", "hint"), 7, 0, 1, 3)
        g.setRowStretch(8, 1)
        top.addWidget(box)

        bus = QGroupBox("Bus Overview")
        bg = QGridLayout(bus)
        bg.setSpacing(4)
        for n in range(32):
            col, row = divmod(n, 8)
            b = QPushButton("ADR %d   ---" % n)
            b.setMinimumHeight(30)
            b.clicked.connect(lambda _=False, a=n: self.pick_address(a))
            bg.addWidget(b, row, col)
            self.addr_buttons[n] = b
        bus.setMinimumWidth(520)
        top.addWidget(bus, 1)
        lay.addLayout(top)

        bottom = QHBoxLayout()
        self.btn_busscan = _btn("BusScan", self.bus_scan, primary=True)
        self.btn_busscan.setFixedWidth(150)
        bottom.addWidget(self.btn_busscan)
        bottom.addSpacing(18)

        chg = QGroupBox("Change ADR")
        cg = QHBoxLayout(chg)
        self.sp_new_addr = QSpinBox()
        self.sp_new_addr.setRange(0, 31)
        self.sp_new_addr.setValue(31)
        self.sp_new_addr.setFixedWidth(80)
        cg.addWidget(self.sp_new_addr)
        cg.addWidget(_btn("New ADR", self.change_address))
        bottom.addWidget(chg)
        bottom.addStretch(1)

        self.lbl_active = _lab("Active WE2110: ---", "big")
        bottom.addWidget(self.lbl_active)
        lay.addLayout(bottom)

        self.lbl_scan_info = _lab("", "hint")
        self.lbl_scan_info.setWordWrap(True)
        lay.addWidget(self.lbl_scan_info)
        lay.addStretch(1)
        return page

    # --------------------------------------------------------- tab: measure
    def tab_measure(self):
        page, lay = _page()

        info = QHBoxLayout()
        info.setSpacing(18)
        self.lbl_m_adr = _lab("ADR: ---")
        self.lbl_m_idn = _lab("IDN: ---")
        self.lbl_m_status = _lab("Status: ---")
        for w in (self.lbl_m_adr, self.lbl_m_idn, self.lbl_m_status):
            info.addWidget(w)
        info.addStretch(1)
        lay.addLayout(info)

        mid = QHBoxLayout()
        mid.setSpacing(16)

        mm = QGroupBox("MAX / MIN")
        mg = QGridLayout(mm)
        mg.addWidget(_lab("MAX"), 0, 0)
        self.lbl_max = _lab("---", "big")
        mg.addWidget(self.lbl_max, 0, 1)
        mg.addWidget(_lab("MIN"), 1, 0)
        self.lbl_min = _lab("---", "big")
        mg.addWidget(self.lbl_min, 1, 1)
        mg.addWidget(_lab("MAX-MIN"), 2, 0)
        self.lbl_span = _lab("---", "big")
        mg.addWidget(self.lbl_span, 2, 1)
        mm.setFixedWidth(240)
        mid.addWidget(mm)

        disp = QGroupBox("وزن")
        dg = QVBoxLayout(disp)
        self.lbl_weight = _lab("---", "blockval")
        self.lbl_weight.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.lbl_weight.setMinimumHeight(86)
        f = QFont("Consolas", 34)
        f.setBold(True)
        self.lbl_weight.setFont(f)
        dg.addWidget(self.lbl_weight)
        self.lbl_w_status = _lab("---", "hint")
        self.lbl_w_status.setAlignment(Qt.AlignRight)
        dg.addWidget(self.lbl_w_status)
        mid.addWidget(disp, 1)
        lay.addLayout(mid)

        # block diagram
        dia = QFrame()
        dia.setObjectName("card")
        dl = QHBoxLayout(dia)
        dl.setContentsMargins(14, 12, 14, 12)
        dl.setSpacing(6)
        dl.addWidget(_lab("Input", "block"))
        dl.addWidget(_lab("→", "arrow"))
        dl.addWidget(_lab("ADC", "block"))
        self.cb_filter = QComboBox()
        self.cb_filter.setEditable(True)
        self.cb_filter.setFixedWidth(78)
        for v in ("1", "2", "3", "4", "5", "8", "10", "15", "20", "30", "50"):
            self.cb_filter.addItem(v)
        self.cb_filter.activated.connect(self.set_filter)
        dl.addWidget(self.cb_filter)
        dl.addWidget(_lab("→", "arrow"))
        dl.addWidget(_lab("Gross / Net", "block"))
        dl.addWidget(_lab("→", "arrow"))
        self.lbl_disp_block = _lab("---", "blockval")
        dl.addWidget(self.lbl_disp_block)
        dl.addWidget(_lab("→", "arrow"))
        out = QVBoxLayout()
        self.chk_out = []
        for n in range(1, 5):
            c = QCheckBox("Output %d" % n)
            c.setEnabled(False)
            out.addWidget(c)
            self.chk_out.append(c)
        dl.addLayout(out)
        lay.addWidget(dia)

        bar = QHBoxLayout()
        bar.addWidget(_btn("CLR_MIN_MAX", self.clear_min_max))
        bar.addWidget(_btn("ZERO", self.do_zero))
        bar.addWidget(_btn("NET", self.do_net))
        bar.addWidget(_btn("TARE", self.do_tare))
        bar.addWidget(_btn("خواندن دوباره", lambda: self.read_measure_meta()))
        lay.addLayout(bar)
        lay.addStretch(1)
        return page

    # ---------------------------------------------------------- tab: params
    def tab_params(self):
        page, lay = _page()

        gen = QGroupBox("پارامترهای عمومی (General Parameters)")
        g = QGridLayout(gen)
        g.setHorizontalSpacing(26)
        g.setVerticalSpacing(12)

        self._row("TAS", None, forms.F_TAS, vertical=True)
        self._row("ENU", None, forms.F_ENU, vertical=True)
        self._row("TAV", None, forms.F_TAV, vertical=True)
        self._row("MTD", None, forms.F_MTD, vertical=True)
        self._row("ASF", None, forms.F_ASF, vertical=True)
        self._row("ZST", None, forms.F_ZST, vertical=True)

        g.addWidget(self.rows["TAS"], 0, 0)
        g.addWidget(self.rows["ENU"], 0, 1)
        g.addWidget(self.rows["TAV"], 0, 2)
        g.addWidget(self.rows["MTD"], 1, 0)
        g.addWidget(self.rows["ASF"], 1, 1)
        g.addWidget(self.rows["ZST"], 2, 0, 1, 3)
        for c in range(3):
            g.setColumnStretch(c, 1)

        locks = QGroupBox("قفل کلیدهای دستگاه (LBT)")
        lg = QGridLayout(locks)
        lg.setHorizontalSpacing(26)
        for n, title in enumerate(("Lock Zero Button", "Lock Tare Button",
                                   "Lock Gross/Net Button", "Lock Print Button"),
                                  start=1):
            self._row("LBT%d" % n, title, forms.F_LBT, key="LBT", index=n)
            lg.addWidget(self.rows["LBT%d" % n], (n - 1) // 2, (n - 1) % 2)
        lg.setColumnStretch(0, 1)
        lg.setColumnStretch(1, 1)
        g.addWidget(locks, 3, 0, 1, 3)
        lay.addWidget(gen)

        clk = QGroupBox("ساعت داخلی WE2110")
        cg = QHBoxLayout(clk)
        cg.addWidget(_lab("Time (hh.mm.ss)"))
        self.ed_time = QLineEdit()
        self.ed_time.setFixedWidth(130)
        cg.addWidget(self.ed_time)
        cg.addWidget(_lab("Date (dd.mm.yy)"))
        self.ed_date = QLineEdit()
        self.ed_date.setFixedWidth(130)
        cg.addWidget(self.ed_date)
        cg.addWidget(_btn("Set WE Internal Clock", self.set_clock))
        cg.addStretch(1)
        lay.addWidget(clk)

        qaf = QGroupBox("تاریخ سرویس بعدی (QAF)")
        qg = QHBoxLayout(qaf)
        self._row("QAF", None, forms.F_QAF, vertical=True)
        qg.addWidget(self.rows["QAF"])
        qg.addSpacing(20)
        qg.addWidget(_btn("Set Maint. Date", self.set_maint_date))
        qg.addStretch(1)
        lay.addWidget(qaf)

        bar = QHBoxLayout()
        bar.addWidget(_btn("Read all Parameter Settings", self.read_parameters,
                           primary=True))
        bar.addWidget(_btn("نوشتن پارامترهای این صفحه", self.write_parameters))
        bar.addStretch(1)
        self.lbl_param_raw = _lab("", "rawtext")
        bar.addWidget(self.lbl_param_raw)
        lay.addLayout(bar)
        lay.addStretch(1)
        return page

    # ---------------------------------------------------------- tab: serial
    def tab_serial(self):
        page, lay = _page()

        com = QGroupBox("ارتباط سریال")
        cg = QHBoxLayout(com)
        cg.addWidget(_lab("Bus Termination"))
        self.cb_term = QComboBox()
        self.cb_term.addItem("OFF  [0]", "0")
        self.cb_term.addItem("ON  [1]", "1")
        self.cb_term.setEditable(True)
        self.cb_term.setFixedWidth(130)
        cg.addWidget(self.cb_term)
        cg.addSpacing(16)
        cg.addWidget(_lab("Output format (COF)"))
        self.rows["COF"] = forms.SliceRow(None, forms.F_COF, key="COF")
        cg.addWidget(self.rows["COF"])
        self.lbl_cof_hint = _lab("", "hint")
        cg.addWidget(self.lbl_cof_hint, 1)
        lay.addWidget(com)
        lay.addWidget(_lab(
            "حالت RS-232/RS-485 و DTR از منوی خود دستگاه (SERIAL > BITS) تنظیم می‌شود؛ "
            "این صفحه فقط BDR و قالب/تنظیمات پورت را می‌خواند و حالت فیزیکی رابط را تغییر نمی‌دهد.",
            "hint"))

        prn = QGroupBox("تنظیمات چاپگر — Serial 2 (PRS)")
        pg = QVBoxLayout(prn)
        self._row("PRS", None, forms.F_PRS, vertical=True)
        pg.addWidget(self.rows["PRS"])
        lay.addWidget(prn)

        hdr = QGroupBox("خطوط هدر پرینت (PST 1..6)")
        hg = QGridLayout(hdr)
        for n in range(1, 7):
            self._row("PST%d" % n, "%d:" % n, forms.F_PST,
                      key="PST", index=n, quoted=True)
            r, c = (n - 1) % 3, (n - 1) // 3
            hg.addWidget(self.rows["PST%d" % n], r, c)
        lay.addWidget(hdr)

        pft = QGroupBox("Customized Printout (PFT)")
        fg = QVBoxLayout(pft)
        self._row("PFT", None, forms.F_PFT, quoted=True)
        fg.addWidget(self.rows["PFT"])
        lay.addWidget(pft)

        aft = QGroupBox("Auto Output String (AFT)")
        ag = QVBoxLayout(aft)
        self._row("AFT", None, forms.F_AFT, quoted=True)
        ag.addWidget(self.rows["AFT"])
        lay.addWidget(aft)

        bar = QHBoxLayout()
        bar.addWidget(_btn("Read Settings", self.read_serial, primary=True))
        bar.addWidget(_btn("Write Settings", self.write_serial))
        bar.addStretch(1)
        lay.addLayout(bar)
        lay.addStretch(1)
        return page

    # -------------------------------------------------------- tab: adjust
    def tab_adjust(self):
        page, lay = _page()

        lft = QGroupBox("Legal for Trade")
        lg = QHBoxLayout(lft)
        lg.addWidget(_lab("Calibration Counter (TDD):"))
        self.lbl_tdd = _lab("---", "big")
        lg.addWidget(self.lbl_tdd)
        lg.addStretch(1)
        lg.addWidget(_btn("Read Settings", self.read_adjust, primary=True))
        lg.addWidget(_btn("Write Settings", self.write_adjust))
        lay.addWidget(lft)

        mode = QGroupBox("۱. حالت توزین (WMD) و نرخ اندازه‌گیری (ICR)")
        mg = QHBoxLayout(mode)
        self._row("WMD", None, forms.F_WMD, vertical=True)
        mg.addWidget(self.rows["WMD"])
        mg.addSpacing(20)
        self._row("ICR", None, forms.F_ICR, vertical=True)
        mg.addWidget(self.rows["ICR"])
        mg.addStretch(1)
        lay.addWidget(mode)

        for n in (1, 2):
            box = QGroupBox("Indication Range %d (IAD%d)" % (n, n))
            g = QVBoxLayout(box)
            self._row("IAD%d" % n, None, forms.F_IAD, key="IAD", index=n,
                      vertical=True)
            g.addWidget(self.rows["IAD%d" % n])
            lay.addWidget(box)

        cal = QGroupBox("۲. کالیبراسیون")
        cg = QHBoxLayout(cal)
        self._row("CWT", None, forms.F_CWT, vertical=True)
        cg.addWidget(self.rows["CWT"])
        cg.addSpacing(16)
        cg.addWidget(_btn("Zero (LDW)", self.do_ldw, primary=True))
        cg.addWidget(_btn("Span (LWT)", self.do_lwt, danger=True))
        cg.addSpacing(16)
        v = QVBoxLayout()
        self.lbl_ldw = _lab("LDW: ---")
        self.lbl_lwt = _lab("LWT: ---")
        v.addWidget(self.lbl_ldw)
        v.addWidget(self.lbl_lwt)
        cg.addLayout(v)
        cg.addStretch(1)
        lay.addWidget(cal)

        self.lbl_cal_hint = _lab(
            "کالیبراسیون: ۱) حالت توزین و رنج را تنظیم و Write Settings کنید  "
            "۲) وزنهٔ کالیبراسیون را وارد کنید  ۳) با پن خالی Zero (LDW)   "
            "۴) وزنه را بگذارید و Span (LWT) را بزنید.", "hint")
        self.lbl_cal_hint.setWordWrap(True)
        lay.addWidget(self.lbl_cal_hint)
        lay.addStretch(1)
        return page

    # ------------------------------------------------------------ tab: io
    def tab_io(self):
        page, lay = _page()
        inner, il = _page()

        for n in range(1, 5):
            box = QGroupBox("Output %d — Limit switch (LIV%d)" % (n, n))
            g = QVBoxLayout(box)
            self._row("LIV%d" % n, None, forms.F_LIV, key="LIV", index=n,
                      vertical=True)
            g.addWidget(self.rows["LIV%d" % n])
            il.addWidget(box)

        inp = QGroupBox("ورودی‌های ریموت (RBT 1..4)")
        ig = QGridLayout(inp)
        for n in range(1, 5):
            self._row("RBT%d" % n, "Input %d" % n, forms.F_RBT,
                      key="RBT", index=n, vertical=True)
            w = self.rows["RBT%d" % n]
            for ed in w.editors:
                ed.setToolTip(forms.RBT_HELP)
            ig.addWidget(w, (n - 1) // 2, (n - 1) % 2)
        il.addWidget(inp)

        bar = QHBoxLayout()
        bar.addWidget(_btn("Read Settings", self.read_io, primary=True))
        bar.addWidget(_btn("Write Settings", self.write_io))
        bar.addStretch(1)
        il.addLayout(bar)
        il.addStretch(1)

        lay.addWidget(_scroll(inner), 1)
        return page

    # ----------------------------------------------------------- tab: lin
    def tab_lin(self):
        page, lay = _page()

        top = QHBoxLayout()
        top.addWidget(_lab("Actual MSV:", "big"))
        self.lbl_lin_msv = _lab("---", "blockval")
        self.lbl_lin_msv.setMinimumWidth(200)
        top.addWidget(self.lbl_lin_msv)
        top.addStretch(1)
        top.addWidget(_btn("خواندن نقاط", self.read_lin, primary=True))
        lay.addLayout(top)

        box = QGroupBox("Linearisation (LIC 1..5)")
        g = QGridLayout(box)
        g.addWidget(_lab("Value to be set"), 0, 0)
        g.addWidget(_lab("Set new LIC value"), 0, 1)
        g.addWidget(_lab("LIC position"), 0, 2)

        self.lic_edit = {}
        self.lic_write_btn = {}
        self.lic_chk = {}
        self.lic_raw = {}
        for n in range(1, 6):
            ed = QLineEdit()
            ed.setFixedWidth(140)
            g.addWidget(ed, n, 0)
            self.lic_edit[n] = ed

            b = _btn("Write LIC%d" % n, lambda _=False, k=n: self.write_lic(k))
            b.setFixedWidth(140)
            g.addWidget(b, n, 1)
            self.lic_write_btn[n] = b

            h = QHBoxLayout()
            c = QCheckBox("LIC%d on" % n)
            c.clicked.connect(lambda checked, k=n: self.toggle_lic(k, checked))
            h.addWidget(c)
            raw = _lab("", "rawtext")
            h.addWidget(raw)
            h.addStretch(1)
            g.addLayout(h, n, 2)
            self.lic_chk[n] = c
            self.lic_raw[n] = raw
        g.setColumnStretch(2, 1)
        lay.addWidget(box)

        hint = _lab("برای تعیین نقطه: وزنهٔ مرجع را روی ترازو بگذارید، مقدار واقعی را "
                    "وارد کنید و Write LICn را بزنید. برای حذف نقطه، تیک LICn on را "
                    "بردارید. لینریزاسیون در حالت کالیبراسیون mV/V ممکن نیست.", "hint")
        hint.setWordWrap(True)
        lay.addWidget(hint)
        lay.addStretch(1)
        return page

    # -------------------------------------------------------- tab: commands
    def tab_commands(self):
        page, lay = _page()
        inner = QTabWidget()

        # ---- display / file viewer
        view = QWidget()
        vl = QVBoxLayout(view)
        vl.setContentsMargins(8, 8, 8, 8)
        bar = QHBoxLayout()
        bar.addWidget(_btn("Open…", self.open_text_file))
        bar.addWidget(_btn("Print", self.print_viewer))
        bar.addWidget(_btn("راهنمای دستورها", self._set_command_help))
        bar.addStretch(1)
        self.lbl_viewer_path = _lab("", "hint")
        bar.addWidget(self.lbl_viewer_path)
        vl.addLayout(bar)
        self.viewer = QPlainTextEdit()
        self.viewer.setReadOnly(True)
        self.viewer.setFont(QFont("Consolas", 10))
        vl.addWidget(self.viewer, 1)
        inner.addTab(view, "  نمایشگر / فایل  ")

        # ---- command console
        cons = QWidget()
        cl = QVBoxLayout(cons)
        cl.setContentsMargins(8, 8, 8, 8)
        bar = QHBoxLayout()
        bar.addWidget(_btn("Init COM", self.init_com, primary=True))
        bar.addWidget(_btn("پاک کردن", lambda: self.console.clear()))
        self.chk_help = QCheckBox("نمایش راهنما")
        self.chk_help.clicked.connect(self.on_help_toggle)
        bar.addWidget(self.chk_help)
        bar.addStretch(1)
        self.lbl_cons_hint = _lab("", "hint")
        bar.addWidget(self.lbl_cons_hint)
        cl.addLayout(bar)

        self.console = QPlainTextEdit()
        self.console.setReadOnly(True)
        self.console.setFont(QFont("Consolas", 10))
        cl.addWidget(self.console, 1)

        line = QHBoxLayout()
        line.addWidget(_lab(">>"))
        self.cmd_in = _HistoryEdit()
        self.cmd_in.setFont(QFont("Consolas", 10))
        self.cmd_in.setPlaceholderText("دستور را وارد کنید و Enter بزنید، مثلاً  MSV?")
        self.cmd_in.returnPressed.connect(self.send_command)
        line.addWidget(self.cmd_in, 1)
        line.addWidget(_btn("ارسال", self.send_command, primary=True))
        cl.addLayout(line)
        inner.addTab(cons, "  کنسول  ")

        # ---- io test
        iot = QWidget()
        il = QVBoxLayout(iot)
        il.setContentsMargins(8, 8, 8, 8)
        self.io_chk_out = {}
        self.io_chk_in = {}
        self.io_btn = {}
        for n in range(1, 5):
            box = QGroupBox("Test Input / Output %d" % n)
            h = QHBoxLayout(box)
            h.addWidget(_lab("Input %d" % n))
            ci = QCheckBox()
            ci.setEnabled(False)
            h.addWidget(ci)
            self.io_chk_in[n] = ci
            h.addSpacing(30)
            h.addWidget(_lab("Output %d" % n))
            co = QCheckBox()
            co.setEnabled(False)
            co.clicked.connect(lambda _=False: self.send_por())
            h.addWidget(co)
            self.io_chk_out[n] = co
            h.addSpacing(30)
            b = _btn("Enable Output %d Test" % n,
                     lambda _=False, k=n: self.toggle_out_test(k))
            b.setFixedWidth(190)
            b.setEnabled(False)
            h.addWidget(b)
            self.io_btn[n] = b
            h.addStretch(1)
            il.addWidget(box)
        il.addWidget(_lab("وضعیت ورودی‌ها هر ثانیه با دستور POR? خوانده می‌شود. "
                          "این قابلیت به کارت اختیاری WE2110/ZS نیاز دارد. "
                          "ورودی‌ها و خروجی‌ها به مدار خارجی ۱۲ تا ۲۸ ولت DC نیاز دارند؛ "
                          "حداکثر جریان هر خروجی ۰٫۳ آمپر است. "
                          "تیک‌زدن خروجی می‌تواند رله یا عملگر واقعی را فعال کند؛ "
                          "قبل از تست بار را ایمن کنید. "
                          "پایه‌های DB15 را با کانکتور سریال DB9 اشتباه نگیرید.", "hint"))
        il.addStretch(1)
        inner.addTab(iot, "  تست I/O  ")

        lay.addWidget(inner, 1)
        return page

    # --------------------------------------------------------- tab: backup
    def tab_backup(self):
        page, lay = _page()

        bar = QHBoxLayout()
        bar.addWidget(_btn("خواندن همهٔ پارامترها", self.read_all_params, primary=True))
        bar.addWidget(_btn("ذخیره JSON", self.save_json))
        bar.addWidget(_btn("ذخیره TXT", self.save_txt))
        bar.addWidget(_btn("ذخیره PAR", self.menu_save_par))
        bar.addWidget(_btn("بازکردن فایل", self.load_backup))
        bar.addSpacing(18)
        self.btn_restore = _btn("نوشتن روی دستگاه", self.restore_all, danger=True)
        bar.addWidget(self.btn_restore)
        bar.addStretch(1)
        lay.addLayout(bar)

        self.tbl = QTableWidget(0, 5)
        self.tbl.setHorizontalHeaderLabels(
            ["کلید", "پرسش", "مقدار", "نوع", "توضیح"])
        self.tbl.verticalHeader().setVisible(False)
        self.tbl.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tbl.setEditTriggers(QAbstractItemView.NoEditTriggers)
        hh = self.tbl.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.Stretch)
        hh.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        hh.setSectionResizeMode(4, QHeaderView.Stretch)
        lay.addWidget(self.tbl, 1)

        self.lbl_backup = _lab("", "hint")
        lay.addWidget(self.lbl_backup)
        return page

    # ----------------------------------------------------------- tab: diag
    def tab_diag(self):
        page, lay = _page()

        bar = QHBoxLayout()
        bar.addWidget(_btn("فهرست پورت‌ها", self.list_ports))
        bar.addWidget(_btn("تست حلقه (loopback)", self.loopback))
        bar.addWidget(_btn("پاک کردن", lambda: self.raw_view.clear()))
        self.chk_raw = QCheckBox("نمایش داده خام")
        bar.addWidget(self.chk_raw)
        bar.addStretch(1)
        lay.addLayout(bar)

        self.raw_view = QPlainTextEdit()
        self.raw_view.setReadOnly(True)
        self.raw_view.setFont(QFont("Consolas", 9))
        lay.addWidget(self.raw_view, 1)

        hint = _lab("اگر دستگاه به هیچ دستوری پاسخ نمی‌دهد، مطمئن شوید SER 1 روی NET "
                    "است. در AUTO.LO دستگاه وزن را می‌فرستد ولی دستورها را نادیده "
                    "می‌گیرد. اولین دستور همیشه باید Sxx باشد.", "hint")
        hint.setWordWrap(True)
        lay.addWidget(hint)
        return page

    # -------------------------------------------------------------- helpers
    def _row(self, name, title, fields, key=None, index=None, quoted=False,
             vertical=False):
        row = forms.SliceRow(title, fields, key=key or name, index=index,
                             quoted=quoted, vertical=vertical)
        self.rows[name] = row
        return row

    def say(self, text):
        self.statusBar().showMessage(i18n.translate(text, self.language), 8000)

    def log_line(self, direction, text):
        stamp = dt.datetime.now().strftime("%H:%M:%S")
        self.console.appendPlainText("%s %s %s" % (stamp, direction, text))

    def need_dev(self):
        if not self.dev:
            QMessageBox.information(
                self, "اتصال", "اول به دستگاه متصل شوید (دکمهٔ «اتصال» در بالای پنجره).")
            return False
        return True

    def run_bg(self, fn, done):
        job = _Job(fn)
        self.jobs.append((job, done))
        job.start()

    def _busy(self, on):
        """Indeterminate progress bar. Never call this from a worker thread."""
        self.prog.setVisible(on)
        self.prog.setRange(0, 0)

    def _tick(self):
        # Process a snapshot. Callbacks may enqueue follow-up jobs; keep those
        # newly scheduled jobs instead of overwriting them with the old list.
        pending, self.jobs = self.jobs, []
        for job, done in pending:
            if job.is_alive():
                self.jobs.append((job, done))
                continue
            try:
                done(job.result, job.error)
            except Exception as exc:                  # noqa: BLE001
                self.log_line("!!", "callback: %s" % exc)

        # weight frames
        got = False
        while True:
            try:
                payload = self.frame_q.get_nowait()
            except Exception:
                break
            self._apply_frame(payload)
            got = True

        # poller values
        if self.poller is not None:
            p = self.poller
            while True:
                try:
                    kind, value = p.values.get_nowait()
                except Exception:
                    break
                if kind == "__error__":
                    self.say(value)
                    self._poller_retry_after = time.monotonic() + 1.5
                    self._stop_poller()
                    break
                self._apply_msv(value)
                got = True

        # A few startup frames do not prove that streaming is still active.
        # Prefer fresh stream frames, but fall back to MSV? when they go stale.
        now = time.monotonic()
        stream_fresh = (self._last_valid_frame_at > 0.0 and
                        now - self._last_valid_frame_at < 1.0)
        if self.poller is not None and stream_fresh:
            self._stop_poller()
        elif (self.dev and self.poller is None and self._cof_ready and
              core.is_ascii_cof(self._cof_format) and
              now >= self._poller_retry_after):
            self._maybe_start_poller()

        if got:
            self._refresh_weight_labels()

        if self._pending_error:
            error = self._pending_error
            self._pending_error = None
            self.log_line("!!", "serial reader: %s" % error)
            if self.dev and not self.dev.is_open:
                self.disconnect_device()
            self.say("خطای ارتباط سریال: %s" % error)

    # ---------------------------------------------------------------- ports
    def _port_text(self, dev, desc):
        """Port caption in the selected language; descriptions come untranslated."""
        desc = i18n.translate(desc, self.language) if desc else desc
        return dev if not desc else "%s  ·  %s" % (dev, desc)

    def _retranslate_port_items(self):
        """Re-label existing port entries without touching the status label."""
        for combo in (self.cb_port, self.sel_port):
            for i in range(combo.count()):
                dev = combo.itemData(i)
                desc = combo.itemData(i, Qt.UserRole + 1) or ""
                combo.setItemText(i, self._port_text(dev, desc))

    def refresh_ports(self):
        ports = core.available_ports()
        current = self.cb_port.currentData()
        if current is None:
            current = getattr(self, "cfg", {}).get("port")
        self.cb_port.clear()
        self.sel_port.clear()
        for dev, desc in ports:
            text = self._port_text(dev, desc)
            for combo in (self.cb_port, self.sel_port):
                combo.addItem(text, dev)
                combo.setItemData(combo.count() - 1, desc, Qt.UserRole + 1)
        if current:
            for i in range(self.cb_port.count()):
                if self.cb_port.itemData(i) == current:
                    self.cb_port.setCurrentIndex(i)
                    self.sel_port.setCurrentIndex(i)
                    break
        i18n.set_text(self.lbl_scan_info,
                      "پورت‌های موجود: %s" % (", ".join(d for d, _ in ports) or "هیچ"),
                      self.language)

    def list_ports(self):
        lines = ["%-8s %s" % (d, desc) for d, desc in core.available_ports()]
        self.raw_view.appendPlainText(i18n.translate("پورت‌ها:\n", self.language) + ("\n".join(lines) or i18n.translate("هیچ", self.language)))

    # -------------------------------------------------------------- connect
    def connect_with_select(self):
        idx = self.sel_port.currentIndex()
        if idx >= 0:
            self.cb_port.setCurrentIndex(idx)
        self.cb_baud.setCurrentText(self.sel_baud.currentText())
        if not self.dev:
            self.toggle_connect()

    def toggle_connect(self):
        if self.dev:
            self.disconnect_device()
            return
        port = self.cb_port.currentData()
        if not port:
            QMessageBox.warning(self, "پورت", "هیچ پورتی انتخاب نشده است.")
            return
        baud = int(self.cb_baud.currentText())
        parity_code = dict(PARITIES).get(self.sel_parity.currentText(), "N")
        data_bits = int(self.sel_bits.currentText())
        stop_bits = int(self.sel_stopbits.currentText())
        self.say("در حال باز کردن %s ..." % port)
        self._cof_ready = False
        self._cof_format = None
        self._last_valid_frame_at = 0.0
        self._poller_retry_after = 0.0
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.dev = core.Device(port, baud, on_frame=self._on_frame,
                                   on_error=self._on_error, parity=parity_code,
                                   bytesize=data_bits, stopbits=stop_bits)
        except Exception as exc:                      # noqa: BLE001
            QApplication.restoreOverrideCursor()
            self.dev = None
            QMessageBox.critical(self, "خطای پورت", str(exc))
            return

        addr = self.sp_addr.value()
        ok = False
        try:
            ok = self.dev.select(addr)
        except core.LinkError:
            ok = False
        QApplication.restoreOverrideCursor()

        i18n.set_text(self.btn_conn, "قطع", self.language)
        self.btn_save_device.setEnabled(bool(ok))
        if ok:
            self._zs_io_available = None
            self.por_timer.start()
            self.read_por()
            if self.dev.is_simulated:
                self.say("به شبیه‌ساز WE2110 متصل شد — سخت‌افزار واقعی استفاده نمی‌شود.")
                self.lbl_active.setText("SIMULATOR · ADR %d" % addr)
                i18n.set_text(self.lbl_scan_info,
                              "حالت آزمایشی: پاسخ‌ها و وزن به‌صورت مجازی تولید می‌شوند.",
                              self.language)
            else:
                self.say("متصل شد — آدرس %d پاسخ داد." % addr)
            self.read_measure_meta()
            QTimer.singleShot(1400, self._maybe_start_poller)
        else:
            self.say("پورت باز شد ولی آدرس %d پاسخ نداد. BusScan را امتحان کنید." % addr)
            QMessageBox.information(
                self, "بدون پاسخ",
                "پورت باز شد ولی دستگاه به آدرس %d پاسخ نداد.\n\n"
                "۱) مطمئن شوید SER 1 روی NET است (در AUTO.LO دستورها نادیده "
                "گرفته می‌شوند).\n"
                "۲) BusScan را بزنید تا آدرس درست پیدا شود.\n"
                "۳) Baud و Parity را بررسی کنید." % addr)

    def _output_test_active(self):
        return any(box.isEnabled() for box in self.io_chk_out.values())

    def _disable_output_test_controls(self):
        for n in range(1, 5):
            self.io_chk_out[n].setChecked(False)
            self.io_chk_out[n].setEnabled(False)
            self.io_btn[n].setText("Enable Output %d Test" % n)

    def _clear_test_outputs(self):
        if not self._output_test_active():
            return True
        if not self.dev or not self.dev.is_open:
            return False
        try:
            code, msg = self.dev.execute("POR0,0,0,0", timeout=1.2)
        except Exception as exc:                       # noqa: BLE001
            self.log_line("!!", "POR safe-off: %s" % exc)
            return False
        if code != "0":
            self.log_line("!!", "POR safe-off rejected: %s" % msg)
            return False
        self._disable_output_test_controls()
        self.say("خروجی‌های تست قبل از قطع ارتباط به حالت OFF بازگردانده شدند.")
        return True

    def disconnect_device(self):
        if self.dev and self._output_test_active():
            if not self._clear_test_outputs():
                QMessageBox.warning(
                    self, "وضعیت خروجی‌ها نامشخص",
                    "ارسال فرمان خاموش‌کردن خروجی‌های تست تأیید نشد. "
                    "تا زمانی که ارتباط برقرار است، اتصال قطع نشد. "
                    "وضعیت فیزیکی بارها را نیز بررسی کنید.")
                if self.dev.is_open:
                    return
                self._disable_output_test_controls()
        self._stop_poller()
        self._cof_ready = False
        self._cof_format = None
        if self.dev:
            try:
                self.dev.close()
            except Exception:                          # noqa: BLE001
                pass
        was_simulated = bool(self.dev and self.dev.is_simulated)
        self.dev = None
        i18n.set_text(self.btn_conn, "اتصال", self.language)
        self.btn_save_device.setEnabled(False)
        self.por_timer.stop()
        self._zs_io_available = None
        self._por_read_pending = False
        for button in self.io_btn.values():
            button.setEnabled(False)
        self.say("اتصال شبیه‌ساز قطع شد." if was_simulated else "قطع شد.")

    def _on_error(self, text):
        self._pending_error = text

    def _on_frame(self, payload):
        """Called from the reader thread - never touch the GUI here."""
        if not hasattr(self, "frame_q"):
            return
        self.frame_q.put(payload)

    def _apply_frame(self, payload):
        self.frames += 1
        if not self._cof_ready or not core.is_ascii_cof(self._cof_format):
            return
        info = core.parse_frame(payload)
        # Only a successfully parsed numeric weight proves that the device is
        # actually streaming usable weight data. Unparsed/status frames must
        # not suppress the NET-mode MSV? poller.
        if info["weight"] is not None:
            self.weight = info["weight"]
            self.frames_seen += 1
            self._last_valid_frame_at = time.monotonic()
        self.status_text = info["status"]

    def _apply_msv(self, text):
        value = core.parse_msv_weight(text)
        if value is None:
            raw = str(text).strip()
            if raw and raw != getattr(self, "_last_bad_msv", None):
                self._last_bad_msv = raw
                self.log_line("??", "پاسخ MSV? قابل‌تجزیه نیست: %s" % raw)
            return
        self._last_bad_msv = None
        self.weight = value
        self.frames += 1
        self.frames_seen += 1

    def _refresh_weight_labels(self):
        if self.weight is None:
            return
        txt = "%+.3f" % self.weight
        self.lbl_weight.setText(txt)
        self.lbl_disp_block.setText(txt)
        self.lbl_head_weight.setText(txt)
        self.lbl_lin_msv.setText(txt)
        if self.wmin is None or self.weight < self.wmin:
            self.wmin = self.weight
        if self.wmax is None or self.weight > self.wmax:
            self.wmax = self.weight
        self.lbl_min.setText("%+.3f" % self.wmin)
        self.lbl_max.setText("%+.3f" % self.wmax)
        self.lbl_span.setText("%+.3f" % (self.wmax - self.wmin))
        i18n.set_text(self.lbl_w_status, "حرکت" if self.status_text else "پایدار", self.language)

    def _maybe_start_poller(self):
        if not self.dev:
            return
        if not self._cof_ready:
            self._stop_poller()
            return
        if not core.is_ascii_cof(self._cof_format):
            self._stop_poller()
            if self._cof_format is None:
                message = "COF? پاسخ معتبر نداد؛ نمایش زنده وزن شروع نشد."
            else:
                message = "قالب COF%d باینری است؛ نمایش زنده وزن در این نسخه غیرفعال است. یک قالب ASCII انتخاب کنید." % self._cof_format
            self.lbl_w_status.setText(i18n.translate(message, self.language))
            self.say(message)
            return
        if self.poller:
            return
        now = time.monotonic()
        if (self._last_valid_frame_at > 0.0 and
                now - self._last_valid_frame_at < 1.0):
            self.say("جریان پیوستهٔ وزن دریافت می‌شود.")
            return
        if now < self._poller_retry_after:
            return
        if self._cof_format == 9:
            self.say("COF9 برای حالت گذرگاه توصیه نمی‌شود؛ COF10 یا COF11 مناسب‌تر است.")
        self.say("حالت NET: وزن با پرسش MSV? خوانده می‌شود.")
        self.poller = core.Poller(self.dev, self.sp_addr.value(), interval=0.22)
        self.poller.start()

    def _stop_poller(self):
        if self.poller:
            try:
                self.poller.stop()
            except Exception:                          # noqa: BLE001
                pass
            self.poller = None

    # ------------------------------------------------------------ address
    def pick_address(self, addr):
        self.sp_addr.setValue(addr)
        if not self.need_dev():
            return
        self._stop_poller()
        self._cof_ready = False
        self._cof_format = None
        ok = False
        try:
            ok = self.dev.select(addr)
        except core.LinkError:
            ok = False
        if ok:
            self.dev.address = addr
            self.lbl_active.setText("Active WE2110: ADR %d" % addr)
            self.say("آدرس %d انتخاب شد." % addr)
            self.read_measure_meta()
            self.read_parameters()
            self.btn_save_device.setEnabled(True)
            self._maybe_start_poller()
        else:
            self.say("آدرس %d پاسخ نداد." % addr)

    def change_address(self):
        if not self.need_dev():
            return
        new = self.sp_new_addr.value()
        old = self.dev.address
        if new in self.scan_result and new != old:
            QMessageBox.warning(self, "تضاد آدرس",
                                "آدرس %d قبلاً روی گذرگاه دیده شده است." % new)
            return
        self._stop_poller()
        code, msg = self.dev.execute("ADR%d" % new)
        self.log_line(">>", "ADR%d" % new)
        self.say("تغییر آدرس به %d: %s" % (new, msg))
        if code == "0":
            self.sp_addr.setValue(new)
            self.dev.address = new
            if self.dev.select(new):
                actual = self.dev.query_quiet("ADR?")
                if str(actual).strip() == str(new):
                    self.lbl_active.setText("Active WE2110: ADR %d" % new)
                    self.say("آدرس تغییر کرد؛ برای ماندگاری TDD1 را اجرا کنید.")
                    self.btn_save_device.setEnabled(True)
                    self._maybe_start_poller()
                else:
                    self.say("فرمان تغییر آدرس پذیرفته شد، اما تأیید ADR? در آدرس جدید ناموفق بود؛ اتصال را بررسی کنید.")
                    QMessageBox.warning(self, "تأیید آدرس", "دستگاه فرمان را پذیرفت اما پاسخ آدرس جدید تأیید نشد. قبل از ارسال فرمان‌های دیگر اتصال را بررسی کنید.")
            else:
                self.say("فرمان تغییر آدرس پذیرفته شد، اما انتخاب مجدد دستگاه در آدرس جدید ناموفق بود.")
                QMessageBox.warning(self, "تأیید آدرس", "دستگاه در آدرس جدید پاسخ نداد. آدرس و اتصال را بررسی کنید.")
        else:
            if self.dev.select(old):
                self.dev.address = old
                self._maybe_start_poller()

    def bus_scan(self):
        if not self.need_dev():
            return
        # Stop the existing NET poller so it cannot query a stale address.
        self._stop_poller()
        self.btn_busscan.setEnabled(False)

        def work():
            found = self.dev.scan(range(32), timeout=0.25)
            if not found:
                return found, None, False
            first = sorted(found)[0]
            # scan() ends on the last address probed; explicitly reselect the
            # chosen first device before any subsequent query or polling.
            selected = self.dev.select(first, timeout=0.6)
            return found, first, selected

        def done(result, error):
            self.btn_busscan.setEnabled(True)
            if error:
                self.say("BusScan: %s" % error)
                return
            found, first, selected = result
            self.scan_result = found or {}
            for n, button in self.addr_buttons.items():
                present = n in self.scan_result
                button.setText("ADR %d   %s" % (n, "●" if present else "---"))
            if self.scan_result:
                i18n.set_text(self.lbl_scan_info,
                    "آدرس‌های یافت‌شده: %s" % ", ".join(
                        "%d (%s)" % (addr, value)
                        for addr, value in sorted(self.scan_result.items())),
                    self.language)
                if selected:
                    self.lbl_active.setText("Active WE2110: ADR %d" % first)
                    self.sp_addr.setValue(first)
                    self.dev.address = first
                    self.btn_save_device.setEnabled(True)
                    self.read_measure_meta()
                    self._maybe_start_poller()
                else:
                    self.lbl_active.setText("WE2110 found; reselect failed")
                    QMessageBox.warning(
                        self, "BusScan",
                        "دستگاه پیدا شد، اما انتخاب مجدد آدرس %d ناموفق بود. "
                        "قبل از ارسال فرمان، ارتباط را بررسی کنید." % first)
            else:
                i18n.set_text(self.lbl_scan_info, "هیچ دستگاهی پاسخ نداد.", self.language)
            self.say("BusScan تمام شد.")

        self.run_bg(work, done)

    def read_measure_meta(self):
        if not self.dev:
            return

        def work():
            dev = self.dev
            return (dev.query_quiet("ADR?"), dev.query_quiet("IDN?"),
                    dev.query_quiet("ENU?"), dev.query_quiet("TAS?"),
                    dev.query_quiet("ASF?"), dev.query_quiet("COF?"))

        def done(result, error):
            if error or not result:
                self._cof_ready = False
                self._cof_format = None
                self._stop_poller()
                self.lbl_w_status.setText(i18n.translate(
                    "COF? پاسخ معتبر نداد؛ نمایش زنده وزن شروع نشد.", self.language))
                return
            adr, idn, enu, tas, asf, cof = result
            self._cof_format = core.parse_cof_format(cof)
            self._cof_ready = self._cof_format is not None
            if not self._cof_ready:
                self._stop_poller()
                self.lbl_w_status.setText(i18n.translate(
                    "COF? پاسخ معتبر نداد؛ نمایش زنده وزن شروع نشد.", self.language))
            self.lbl_m_adr.setText("ADR: %s" % (adr or "---"))
            self.lbl_m_idn.setText("IDN: %s" % (idn or "---"))
            self.lbl_m_status.setText("Status: %s" % ("NET" if str(tas).strip() == "1" else "GROSS"))
            units = {"0": "", "1": "g", "2": "kg", "3": "lb", "4": "t"}
            self.lbl_head_unit.setText(units.get(str(enu).strip(), ""))
            parts = forms.split_arg(asf) or []
            if parts:
                self.cb_filter.setCurrentText(parts[0])
            self._maybe_start_poller()

        self.run_bg(work, done)

    def clear_min_max(self):
        self.wmin = self.weight
        self.wmax = self.weight
        self.say("MIN/MAX صفر شد.")

    def set_filter(self, _index=None):
        """Filter setting from the ADC box on the measurement diagram (ASF1)."""
        value = self.cb_filter.currentText().strip()
        if not value or not self.need_dev():
            return

        def work():
            asf = self.dev.query_quiet("ASF?")
            parts = forms.split_arg(asf) or []
            jitter = parts[1] if len(parts) > 1 else "0"
            return self.dev.execute("ASF%s,%s" % (value, jitter))

        def done(result, error):
            if error:
                self.say("ASF: %s" % error)
                return
            self.say("فیلتر = %s : %s" % (value, result[1]))

        self.run_bg(work, done)

    def do_zero(self):
        if not self.need_dev():
            return
        code, msg = self.dev.execute("CDL")
        self.log_line(">>", "CDL")
        self.say("ZERO (CDL): %s" % msg)

    def do_tare(self):
        if not self.need_dev():
            return
        code, msg = self.dev.execute("TAR")
        self.log_line(">>", "TAR")
        self.say("TARE (TAR): %s" % msg)

    def do_net(self):
        if not self.need_dev():
            return
        cur = self.dev.query_quiet("TAS?")
        new = "0" if str(cur).strip() == "1" else "1"
        code, msg = self.dev.execute("TAS%s" % new)
        self.log_line(">>", "TAS%s" % new)
        self.say("Gross/Net → %s: %s" % ("NET" if new == "1" else "GROSS", msg))

    # --------------------------------------------------------- form reading
    def read_rows(self, names, timeout=0.7):
        rows = [self.rows[n] for n in names if n in self.rows]
        if not rows or not self.dev:
            return
        specs = [(r.key, r.index) for r in rows]

        # Pause live MSV? polling while a parameter batch is being read. This
        # keeps the command/response channel deterministic on slow adapters
        # and prevents continuous polling from delaying configuration queries.
        self._stop_poller()

        def work():
            return core.read_group(self.dev, specs, timeout=timeout)

        def done(result, error):
            if error:
                self.say("خطا در خواندن: %s" % error)
                self._maybe_start_poller()
                return
            for r in rows:
                raw = (result or {}).get((r.key, r.index))
                # IAD?i and LIV?i replies include the range/channel index.
                if raw is not None and r.key in ("IAD", "LIV") and r.index is not None:
                    parts = str(raw).split(",")
                    if parts and parts[0].strip() == str(r.index):
                        raw = ",".join(parts[1:])
                elif raw is not None and r.key == "PRS":
                    raw = core.normalize_prs_query(raw)
                elif r.key == "COF":
                    self._cof_format = core.parse_cof_format(raw)
                    self._cof_ready = self._cof_format is not None
                    if self._cof_ready:
                        raw = str(self._cof_format)
                    else:
                        self._stop_poller()
                        self.lbl_w_status.setText(i18n.translate(
                            "COF? پاسخ معتبر نداد؛ نمایش زنده وزن شروع نشد.", self.language))
                r.set_raw(raw)
            self._maybe_start_poller()
            self.say("خوانده شد: %d پارامتر." % len(rows))

        self.run_bg(work, done)

    def _trade_budget(self, count):
        budget = core.trade_preflight(self.dev, count)
        if not budget["ok"]:
            QMessageBox.warning(self, "محدودیت TDD", budget["reason"])
            return None
        return budget

    def write_rows(self, names, label="نوشتن"):
        rows = [self.rows[n] for n in names if n in self.rows]
        if not rows or not self.need_dev():
            return
        if any(r.key == "COF" for r in rows):
            self._stop_poller()
        cmds = []
        for r in rows:
            try:
                r.argument().encode("latin-1")
            except UnicodeEncodeError:
                QMessageBox.warning(
                    self, "مقدار نامعتبر",
                    "متن فرمان شامل نویسه‌ای خارج از Latin-1 است؛ ارسال برای جلوگیری از جایگزینی داده لغو شد.")
                return
            cmd = r.command()
            if cmd is None and r.key == "PRS" and r.argument():
                QMessageBox.warning(
                    self, "تنظیم چاپگر نامعتبر",
                    "PRS4 باید بین ۰ تا ۲۰ و PRS5 بین ۰ تا ۱۰ باشد؛ مقدار نامعتبر ارسال نشد.")
                return
            if cmd:
                if len(cmd) > 4096 or any(ord(ch) < 32 or ch == ";" for ch in cmd):
                    QMessageBox.warning(
                        self, "مقدار نامعتبر",
                        "یکی از مقادیر شامل جداکننده یا نویسهٔ کنترلی است؛ نوشتن لغو شد.")
                    return
                cmds.append((r.query, cmd))
        if not cmds:
            self.say("هیچ مقداری برای نوشتن وجود ندارد.")
            return

        trade = [c for _l, c in cmds if core.command_is_trade(c)]
        budget = self._trade_budget(len(trade)) if trade else None
        if trade and budget is None:
            return
        if trade:
            ok = QMessageBox.question(
                self, "تأیید عملیات تجاری",
                "این عملیات %d نوشتن تجاری دارد و شمارنده TDD را افزایش می‌دهد.\n"
                "TDD فعلی: %d  →  برآورد پس از عملیات: %d\n"
                "فرمان‌ها: %s\n\nادامه بدهم؟" %
                (len(trade), budget["before"], budget["projected"], ", ".join(trade)),
                QMessageBox.Yes | QMessageBox.No)
            if ok != QMessageBox.Yes:
                return

        tare_cmds = [cmd for _label, cmd in cmds
                     if "".join(ch for ch in cmd[:3] if ch.isalpha()) == "TAV"]
        if tare_cmds:
            answer = QMessageBox.question(
                self, "تغییر مقدار تار",
                "TAV مقدار تار جاری دستگاه را تغییر می‌دهد و مستقیماً بر وزن خالص اثر دارد. "
                "این مقدار را فقط با اطلاع از وضعیت واقعی باسکول تنظیم کنید.\n\n"
                "فرمان: %s\n\nادامه بدهم؟" % ", ".join(tare_cmds),
                QMessageBox.Yes | QMessageBox.No)
            if answer != QMessageBox.Yes:
                return

        self._busy(True)

        def work():
            if trade:
                budget_now = core.trade_preflight(self.dev, len(trade))
                if not budget_now["ok"]:
                    raise core.LinkError(budget_now["reason"])
            out = []
            for lbl, cmd in cmds:
                code, msg = self.dev.execute(cmd)
                out.append((lbl, cmd, code, msg))
            return out

        def done(result, error):
            self._busy(False)
            if error:
                self.say("%s: %s" % (label, error))
                if any(r.key == "COF" for r in rows):
                    self.read_measure_meta()
                return
            bad = [r for r in (result or []) if r[2] != "0"]
            for lbl, cmd, code, msg in (result or []):
                self.log_line(">>", "%s   →  %s (%s)" % (cmd, code, msg))
            if bad:
                self.say("%s: %d از %d دستور پذیرفته نشد." %
                         (label, len(bad), len(result)))
                QMessageBox.warning(
                    self, label,
                    "این دستورها پذیرفته نشدند:\n\n" +
                    "\n".join("%s  →  %s" % (c, m) for _l, c, _code, m in bad[:12]))
                if any(r.key == "COF" for r in rows):
                    self.read_measure_meta()
            else:
                self.say("%s: هر %d دستور در RAM دستگاه پذیرفته شد؛ برای ماندگاری، دکمه «ذخیره TDD1» را بزنید." % (label, len(result)))
                if any(r.key == "COF" for r in rows):
                    self._stop_poller()
                    self._cof_ready = False
                    self._cof_format = None
                    self.read_measure_meta()

        self.run_bg(work, done)

    # ------------------------------------------------------------- params
    GEN_ROWS = ["TAS", "ENU", "TAV", "MTD", "ASF", "ZST",
                "LBT1", "LBT2", "LBT3", "LBT4"]

    def read_parameters(self):
        if not self.dev:
            return
        self.read_rows(self.GEN_ROWS + ["QAF"])
        self.read_clock()

    def write_parameters(self):
        self.write_rows(self.GEN_ROWS, "پارامترهای عمومی")

    def write_general(self):
        self.write_rows(self.GEN_ROWS, "پارامترهای عمومی")

    def read_clock(self):
        if not self.dev:
            return

        def work():
            return self.dev.query_quiet("CLK?")

        def done(result, error):
            if error or result is None:
                return
            # CLK? answers with six numbers: hh,mm,ss,dd,mm,yy
            parts = [p.strip() for p in str(result).split(",")]
            if len(parts) >= 3:
                self.ed_time.setText(".".join(parts[:3]))
            if len(parts) >= 6:
                self.ed_date.setText(".".join(parts[3:6]))

        self.run_bg(work, done)

    def set_clock(self):
        if not self.need_dev():
            return
        t = [p for p in re.split(r"[.:]", self.ed_time.text().strip()) if p]
        d = [p for p in re.split(r"[.:]", self.ed_date.text().strip()) if p]
        if len(t) < 3 or len(d) < 3:
            QMessageBox.information(
                self, "ساعت",
                "زمان را به شکل hh.mm.ss و تاریخ را به شکل dd.mm.yy وارد کنید.")
            return
        cmd = "CLK" + ",".join(t[:3] + d[:3])
        code, msg = self.dev.execute(cmd)
        self.log_line(">>", cmd)
        self.say("تنظیم ساعت: %s؛ برای ماندگاری TDD1 را اجرا کنید." % msg)

    def set_maint_date(self):
        if not self.need_dev():
            return
        row = self.rows.get("QAF")
        cmd = row.command() if row else None
        if not cmd:
            QMessageBox.information(self, "QAF", "تاریخ سرویس را کامل وارد کنید.")
            return
        code, msg = self.dev.execute(cmd)
        self.log_line(">>", cmd)
        self.say("تاریخ سرویس: %s؛ برای ماندگاری TDD1 را اجرا کنید." % msg)

    # ------------------------------------------------------------- serial
    SERIAL_ROWS = ["COF", "PRS", "PST1", "PST2", "PST3", "PST4", "PST5",
                   "PST6", "PFT", "AFT"]

    def read_serial(self):
        self.read_rows(self.SERIAL_ROWS)
        if not self.dev:
            return

        def work():
            return self.dev.query_quiet("BDR?")

        def done(result, error):
            if error or result is None or not self.dev:
                return
            config = core.parse_bdr(result)
            if config:
                mismatches = core.bdr_mismatches(
                    config, self.dev.baud, self.dev.parity,
                    self.dev.bytesize, self.dev.stopbits)
                if mismatches:
                    self.say("تنظیمات ارتباط دستگاه و PC یکسان نیست: " + "؛ ".join(mismatches))
                    QMessageBox.warning(
                        self, "عدم تطابق BDR",
                        "تنظیمات سریال WE2110 با پورت PC یکسان نیست. "
                        "پیش از نوشتن پارامترها، تنظیمات اتصال را اصلاح و دوباره متصل شوید.\n\n" +
                        "\n".join(mismatches))
                else:
                    self.say("تنظیمات BDR دستگاه با پورت PC مطابقت دارد.")
                term = config["termination"]
                for i in range(self.cb_term.count()):
                    if self.cb_term.itemData(i) == term:
                        self.cb_term.setCurrentText(self.cb_term.itemText(i))
                        break
                else:
                    self.cb_term.setCurrentText(term)
            self.lbl_cof_hint.setText("BDR = %s" % result)

        self.run_bg(work, done)

    def write_serial(self):
        if not self.need_dev():
            return
        term = forms.code_of(self.cb_term)
        if term not in ("0", "1"):
            QMessageBox.warning(self, "Bus Termination",
                                "مقدار پایان‌دهی گذرگاه باید OFF یا ON باشد.")
            return
        rows = [self.rows[n] for n in self.SERIAL_ROWS if n in self.rows]
        commands = [(row.query, row.command()) for row in rows if row.command()]
        if any(len(cmd) > 4096 or any(ord(ch) < 32 or ch == ";" for ch in cmd)
               for _label, cmd in commands):
            QMessageBox.warning(
                self, "مقدار نامعتبر",
                "یکی از مقادیر شامل جداکننده یا نویسهٔ کنترلی است؛ نوشتن لغو شد.")
            return
        self._busy(True)

        def work():
            bdr = self.dev.query_quiet("BDR?")
            config = core.parse_bdr(bdr) if bdr is not None else None
            if config is None:
                raise core.LinkError("خواندن یا تفسیر BDR? ناموفق بود؛ هیچ تنظیمی نوشته نشد.")
            mismatches = core.bdr_mismatches(
                config, self.dev.baud, self.dev.parity,
                self.dev.bytesize, self.dev.stopbits)
            if mismatches:
                raise core.LinkError(
                    "تنظیمات PC با BDR دستگاه تطبیق ندارد؛ ابتدا اتصال را اصلاح کنید: " +
                    "؛ ".join(mismatches))
            results = core.write_group(self.dev, commands, timeout=1.2)
            parts = forms.split_arg(bdr) or []
            parts[4] = term
            return results, self.dev.execute("BDR" + ",".join(parts))

        def done(result, error):
            self._busy(False)
            if error:
                self.say("تنظیمات سریال: %s" % error)
                return
            results, term_result = result
            failures = [r for r in results if r[2] != "0"]
            if term_result[0] != "0":
                failures.append(("BDR", "BDR", term_result[0], term_result[1]))
            for label, cmd, code, msg in results:
                self.log_line(">>", "%s → %s (%s)" % (cmd, code, msg))
            self.log_line(">>", "BDR termination=%s → %s" % (term, term_result[0]))
            if failures:
                self.say("تنظیمات سریال: %d دستور ناموفق." % len(failures))
            else:
                self.say("تنظیمات سریال در RAM پذیرفته شد؛ برای ماندگاری، دکمه «ذخیره TDD1» را بزنید.")

        self.run_bg(work, done)

    # ------------------------------------------------------------- adjust
    def read_adjust(self):
        self.read_rows(["WMD", "ICR", "IAD1", "IAD2", "CWT"])
        if not self.dev:
            return

        def work():
            dev = self.dev
            return (dev.query_quiet("TDD?"), dev.query_quiet("LDW?"),
                    dev.query_quiet("LWT?"))

        def done(result, error):
            if error or not result:
                return
            tdd, ldw, lwt = result
            self.lbl_tdd.setText(str(tdd or "---"))
            self.lbl_ldw.setText("LDW: %s" % (ldw or "---"))
            self.lbl_lwt.setText("LWT: %s" % (lwt or "---"))

        self.run_bg(work, done)

    def write_adjust(self):
        self.write_rows(["WMD", "ICR", "IAD1", "IAD2", "CWT"],
                        "تنظیمات رنج و حالت توزین و وزنهٔ کالیبراسیون")

    def do_ldw(self):
        if not self.need_dev():
            return
        budget = self._trade_budget(1)
        if budget is None:
            return
        ok = QMessageBox.question(
            self, "Zero (LDW)",
            "کالیبراسیون صفر انجام شود؟ پن باید خالی و ترازو پایدار باشد.\n"
            "این عمل شمارندهٔ تجاری را بالا می‌برد.",
            QMessageBox.Yes | QMessageBox.No)
        if ok != QMessageBox.Yes:
            return
        budget_now = core.trade_preflight(self.dev, 1)
        if not budget_now["ok"]:
            QMessageBox.warning(self, "محدودیت TDD", budget_now["reason"])
            return
        code, msg = self.dev.execute("LDW", timeout=3.0)
        self.log_line(">>", "LDW")
        self.say("Zero (LDW): %s؛ برای ماندگاری TDD1 را اجرا کنید." % msg)

    def do_lwt(self):
        if not self.need_dev():
            return
        budget = self._trade_budget(1)
        if budget is None:
            return
        ok = QMessageBox.question(
            self, "Span (LWT)",
            "کالیبراسیون اسپن انجام شود؟ وزنهٔ کالیبراسیون باید روی ترازو باشد.\n"
            "این عمل شمارندهٔ تجاری را بالا می‌برد.",
            QMessageBox.Yes | QMessageBox.No)
        if ok != QMessageBox.Yes:
            return
        budget_now = core.trade_preflight(self.dev, 1)
        if not budget_now["ok"]:
            QMessageBox.warning(self, "محدودیت TDD", budget_now["reason"])
            return
        code, msg = self.dev.execute("LWT", timeout=5.0)
        self.log_line(">>", "LWT")
        self.say("Span (LWT): %s؛ برای ماندگاری TDD1 را اجرا کنید." % msg)

    # ----------------------------------------------------------------- io
    def read_io(self):
        self.read_rows(["LIV1", "LIV2", "LIV3", "LIV4",
                        "RBT1", "RBT2", "RBT3", "RBT4"])
        if self.dev:
            self.por_timer.start()
            self.read_por()

    def write_io(self):
        self.write_rows(["LIV1", "LIV2", "LIV3", "LIV4",
                         "RBT1", "RBT2", "RBT3", "RBT4"], "تنظیمات I/O")

    def read_por(self):
        if not self.dev or self._por_read_pending:
            return
        dev = self.dev
        self._por_read_pending = True

        def work():
            return dev.query_quiet("POR?")

        def done(result, error):
            self._por_read_pending = False
            if self.dev is not dev:
                return
            if error or result is None:
                self._zs_io_available = False
                for n, button in self.io_btn.items():
                    button.setEnabled(self.io_chk_out[n].isEnabled())
                if self.por_timer.isActive():
                    self.por_timer.stop()
                self.say("POR? پاسخ معتبر نداد؛ وضعیت I/O در دسترس نیست و تست خروجی جدید غیرفعال شد.")
                return
            parsed = core.parse_por(result)
            if parsed is None:
                self._zs_io_available = False
                for n, button in self.io_btn.items():
                    button.setEnabled(self.io_chk_out[n].isEnabled())
                if self.por_timer.isActive():
                    self.por_timer.stop()
                self.say("ساختار پاسخ POR? معتبر نیست؛ تست خروجی جدید غیرفعال شد.")
                return
            self._zs_io_available = True
            for n, button in self.io_btn.items():
                button.setEnabled(True)
                self.io_chk_out[n].setChecked(parsed["outputs"][n - 1] == "1")
                self.io_chk_in[n].setChecked(parsed["inputs"][n - 1] == "1")

        self.run_bg(work, done)

    def toggle_out_test(self, n):
        on = not self.io_chk_out[n].isEnabled()
        if on:
            if self._zs_io_available is not True:
                QMessageBox.warning(
                    self, "کارت I/O در دسترس نیست",
                    "ابتدا باید POR? پاسخ معتبر بدهد. وجود کارت WE2110/ZS و سیم‌کشی آن را نیز بررسی کنید.")
                return
            answer = QMessageBox.question(
                self, "تست خروجی فیزیکی",
                "با فعال‌کردن این حالت، تیک‌زدن خروجی فرمان واقعی به کارت ZS می‌فرستد "
                "و ممکن است رله یا تجهیز متصل را فعال کند. "
                "تأیید می‌کنید کارت WE2110/ZS نصب است و سیم‌کشی DB15 مطابق نقشه HBM انجام شده؟\n"
                "آیا بار خارجی را ایمن کرده‌اید؟",
                QMessageBox.Yes | QMessageBox.No)
            if answer != QMessageBox.Yes:
                return
        self.io_chk_out[n].setEnabled(on)
        self.io_btn[n].setText(("Disable" if on else "Enable") +
                               " Output %d Test" % n)
        if not on:
            self.io_chk_out[n].setChecked(False)
            self.send_por()

    def send_por(self):
        if not self.dev:
            return
        mask = ",".join("1" if self.io_chk_out[n].isChecked() else "0"
                        for n in range(1, 5))
        cmd = "POR" + mask
        if self._zs_io_available is not True and mask != "0,0,0,0":
            QMessageBox.warning(
                self, "کارت I/O در دسترس نیست",
                "تا دریافت پاسخ معتبر POR? فقط فرمان خاموش‌کردن همه خروجی‌ها مجاز است.")
            return

        def work():
            return self.dev.execute(cmd)

        def done(result, error):
            if error:
                self.say("POR: %s" % error)
                return
            code, msg = result
            self.log_line(">>", "%s   →  %s" % (cmd, code))
            self.say("POR: %s" % msg)
            if code != "0":
                QMessageBox.warning(
                    self, "خطای خروجی",
                    "فرمان خروجی پذیرفته نشد؛ وضعیت واقعی خروجی‌ها را از روی سخت‌افزار بررسی کنید.")

        self.run_bg(work, done)

    # ----------------------------------------------------------------- lin
    def read_lin(self):
        if not self.dev:
            return
        specs = [("LIC", n) for n in range(1, 6)]

        def work():
            return core.read_group(self.dev, specs, timeout=0.7)

        def done(result, error):
            if error:
                self.say("خواندن LIC: %s" % error)
                return
            result = result or {}
            for n in range(1, 6):
                raw = result.get(("LIC", n))
                parts = forms.split_arg(raw) if raw is not None else []
                value = parts[0] if parts else ""
                active = (parts[1] not in ("", "0") if len(parts) > 1
                          else value not in ("", "0"))
                self.lic_raw[n].setText("(%s)" % (value or "0"))
                self.lic_chk[n].setChecked(active)
                self.lic_edit[n].setEnabled(not active)
                self.lic_write_btn[n].setEnabled(not active)
                if active:
                    self.lic_edit[n].setText(value)
                else:
                    self.lic_edit[n].clear()
            self.say("نقاط لینریزاسیون خوانده شد.")

        self.run_bg(work, done)

    def write_lic(self, n):
        if not self.need_dev():
            return
        value = self.lic_edit[n].text().strip()
        if not re.fullmatch(r"[+-]?\d+(?:[.,]\d+)?", value):
            QMessageBox.information(self, "LIC", "مقدار نقطهٔ %d باید عددی باشد." % n)
            return
        budget = self._trade_budget(1)
        if budget is None:
            return
        ok = QMessageBox.question(
            self, "نوشتن نقطهٔ لینریزاسیون",
            "نوشتن LIC%d شمارندهٔ تجاری TDD را یک واحد افزایش می‌دهد.\n"
            "آیا ادامه می‌دهید؟" % n,
            QMessageBox.Yes | QMessageBox.No)
        if ok != QMessageBox.Yes:
            return
        cmd = "LIC%d,%s,1" % (n, value)
        budget_now = core.trade_preflight(self.dev, 1)
        if not budget_now["ok"]:
            QMessageBox.warning(self, "محدودیت TDD", budget_now["reason"])
            return
        code, msg = self.dev.execute(cmd, timeout=2.0)
        self.log_line(">>", cmd)
        self.say("LIC%d: %s" % (n, msg))
        if code == "0":
            self.lic_chk[n].setChecked(True)
            self.lic_edit[n].setEnabled(False)
            self.lic_write_btn[n].setEnabled(False)
            self.lic_raw[n].setText("(%s)" % value)

    def toggle_lic(self, n, checked):
        if not self.dev:
            self.lic_chk[n].setChecked(not checked)
            return
        if checked:
            value = self.lic_edit[n].text().strip()
            if not re.fullmatch(r"[+-]?\d+(?:[.,]\d+)?", value):
                QMessageBox.information(self, "LIC", "ابتدا مقدار عددی نقطهٔ %d را وارد کنید." % n)
                self.lic_chk[n].setChecked(False)
                return
            budget = self._trade_budget(1)
            if budget is None:
                self.lic_chk[n].setChecked(False)
                return
            ok = QMessageBox.question(
                self, "فعال‌سازی نقطهٔ لینریزاسیون",
                "فعال‌سازی LIC%d شمارندهٔ تجاری TDD را یک واحد افزایش می‌دهد. ادامه می‌دهید؟" % n,
                QMessageBox.Yes | QMessageBox.No)
            if ok != QMessageBox.Yes:
                self.lic_chk[n].setChecked(False)
                return
            cmd = "LIC%d,%s,1" % (n, value)
            budget_now = core.trade_preflight(self.dev, 1)
            if not budget_now["ok"]:
                QMessageBox.warning(self, "محدودیت TDD", budget_now["reason"])
                self.lic_chk[n].setChecked(False)
                return
            code, msg = self.dev.execute(cmd, timeout=2.0)
            self.log_line(">>", cmd)
            self.say("فعال‌سازی LIC%d: %s؛ برای ماندگاری TDD1 را اجرا کنید." % (n, msg))
            if code == "0":
                self.lic_edit[n].setEnabled(False)
                self.lic_write_btn[n].setEnabled(False)
                self.lic_raw[n].setText("(%s)" % value)
            else:
                self.lic_chk[n].setChecked(False)
            return
        ok = QMessageBox.question(
            self, "حذف نقطهٔ لینریزاسیون",
            "نقطهٔ LIC%d حذف شود؟ این عمل شمارندهٔ تجاری TDD را یک واحد افزایش می‌دهد." % n,
            QMessageBox.Yes | QMessageBox.No)
        if ok != QMessageBox.Yes:
            self.lic_chk[n].setChecked(True)
            return
        budget = self._trade_budget(1)
        if budget is None:
            self.lic_chk[n].setChecked(True)
            return
        cmd = "LIC%d,0,0" % n
        budget_now = core.trade_preflight(self.dev, 1)
        if not budget_now["ok"]:
            QMessageBox.warning(self, "محدودیت TDD", budget_now["reason"])
            self.lic_chk[n].setChecked(True)
            return
        code, msg = self.dev.execute(cmd, timeout=2.0)
        self.log_line(">>", cmd)
        self.say("حذف LIC%d: %s" % (n, msg))
        if code == "0":
            self.lic_edit[n].setEnabled(True)
            self.lic_write_btn[n].setEnabled(True)
            self.lic_edit[n].clear()
            self.lic_raw[n].setText("(0)")
        else:
            self.lic_chk[n].setChecked(True)

    # ------------------------------------------------------------ commands
    def unlock_full_access(self):
        if not self.need_dev():
            return
        dev = self.dev
        password = self.in_full_password.text().strip()
        if not re.fullmatch(r"\d{6}", password):
            QMessageBox.warning(self, "رمز دسترسی", "رمز Full باید دقیقاً ۶ رقم باشد.")
            return

        def work():
            status = dev.query_quiet("DPF?")
            if status is None:
                raise core.LinkError("خواندن وضعیت DPF? ناموفق بود")
            if str(status).strip() == "0":
                return "already-open"
            code, message = dev.execute("DPF" + password, timeout=1.5)
            if code != "0":
                raise core.LinkError("رمز پذیرفته نشد: %s" % message)
            return "unlocked"

        def done(result, error):
            self.in_full_password.clear()
            if error:
                QMessageBox.warning(self, "دسترسی کامل", str(error))
                self.say("بازکردن دسترسی کامل ناموفق بود.")
            elif result == "already-open":
                self.say("دستگاه قفل Full ندارد یا دسترسی آن از قبل باز است.")
            else:
                self.say("دسترسی کامل دستگاه باز شد؛ رمز در برنامه ذخیره نشده است.")

        self.run_bg(work, done)

    def save_device_settings(self):
        if not self.need_dev():
            return
        dev = self.dev
        if self._output_test_active():
            QMessageBox.warning(
                self, "ذخیره دستگاه",
                "ابتدا حالت تست خروجی‌ها را غیرفعال کنید. TDD1 ممکن است وضعیت خروجی‌های فیزیکی را نیز ذخیره کند.")
            return
        answer = QMessageBox.question(
            self, "ذخیره دائمی تنظیمات",
            "فرمان TDD1 تمام تنظیمات جاری RAM دستگاه، از جمله مقدار تار جاری، را در حافظه غیرفرار ذخیره می‌کند. "
            "وضعیت خروجی‌های فیزیکی نیز ممکن است ذخیره شود؛ پیش از ذخیره، همه خروجی‌ها را OFF کنید. "
            "طبق راهنمای فرمان P54، TDD1 شمارنده تجاری را افزایش نمی‌دهد؛ "
            "فرمان خطرناک TDD0 برای بازنشانی کارخانه‌ای ارسال نخواهد شد.\n\n"
            "آیا تنظیمات فعلی دستگاه ذخیره شوند؟",
            QMessageBox.Yes | QMessageBox.No)
        if answer != QMessageBox.Yes:
            return

        def work():
            status = dev.query_quiet("POR?", timeout=0.8)
            # TDD1 may persist physical output states. Never save when the
            # optional I/O card is absent, POR? times out, or the reply is
            # malformed: an unknown output state is not equivalent to OFF.
            if status is None:
                raise core.LinkError(
                    "POR? پاسخ معتبر نداد؛ وضعیت خروجی‌ها نامشخص است و برای جلوگیری از ذخیره ناخواسته TDD1 اجرا نشد.")
            parsed = core.parse_por(status)
            if parsed is None:
                raise core.LinkError(
                    "پاسخ POR? باید دقیقاً شامل چهار خروجی و چهار ورودی معتبر باشد؛ TDD1 اجرا نشد.")
            if any(bit == "1" for bit in parsed["outputs"]):
                raise core.LinkError(
                    "حداقل یک خروجی فیزیکی روشن است. ابتدا همه خروجی‌ها را خاموش و سپس TDD1 را اجرا کنید.")
            code, message = dev.execute("TDD1", timeout=1.5)
            if code != "0":
                raise core.LinkError("TDD1 ناموفق بود: %s" % message)
            return message

        def done(result, error):
            if error:
                QMessageBox.warning(
                    self, "ذخیره دستگاه",
                    "%s\n\nتنظیمات ممکن است فقط در RAM باقی مانده باشند. "
                    "وضعیت دستگاه را بررسی کنید." % error)
                self.say("ذخیره دائمی تنظیمات تأیید نشد.")
            else:
                self.say("تنظیمات جاری با TDD1 در حافظه غیرفرار ذخیره شد؛ در صورت فعال بودن رمز Full ممکن است دستگاه دوباره قفل شده باشد.")

        self.run_bg(work, done)

    def init_com(self):
        if not self.dev:
            self.toggle_connect()
            return
        addr = self.sp_addr.value()
        self._stop_poller()

        def work():
            return self.dev.select(addr)

        def done(result, error):
            if error:
                self.say("Init COM: %s" % error)
                return
            self.say("Init COM: %s" % ("آماده" if result else "بدون پاسخ"))
            if result:
                self.dev.address = addr
                self.btn_save_device.setEnabled(True)
                self.read_measure_meta()
                self._maybe_start_poller()

        self.run_bg(work, done)

    def send_command(self):
        text = self.cmd_in.text().strip()
        if not text:
            return
        if not self.need_dev():
            return
        parsed = core.validate_manual_command(text)
        if not parsed["ok"]:
            QMessageBox.warning(self, "دستور نامعتبر/محافظت‌شده", parsed["reason"])
            return
        command = parsed["command"]
        if command.upper().startswith("MSV?") and not core.is_ascii_cof(self._cof_format):
            QMessageBox.warning(
                self, "قالب COF پشتیبانی‌نشده",
                "پاسخ MSV? در قالب فعلی باینری یا نامشخص است؛ برای جلوگیری از تجزیه اشتباه، پرس‌وجوی وزن متوقف شد. ابتدا یک قالب ASCII انتخاب کنید.")
            return
        trade = parsed["trade"]
        budget = self._trade_budget(1) if trade else None
        if trade and budget is None:
            return
        if trade:
            ok = QMessageBox.question(
                self, "تأیید دستور تجاری",
                "این دستور شمارنده TDD را افزایش می‌دهد.\n"
                "TDD فعلی: %d  →  برآورد پس از دستور: %d\n\n"
                "دستور: %s\n\nادامه بدهم؟" %
                (budget["before"], budget["projected"], command),
                QMessageBox.Yes | QMessageBox.No)
            if ok != QMessageBox.Yes:
                return
        self.cmd_in.remember(command)
        self.cmd_in.clear()
        self.console.appendPlainText(">> " + command)

        def work():
            if trade:
                budget_now = core.trade_preflight(self.dev, 1)
                if not budget_now["ok"]:
                    raise core.LinkError(budget_now["reason"])
            # Device.command appends the single protocol terminator itself.
            return self.dev.command(command, timeout=2.0)

        def done(result, error):
            if error:
                self.console.appendPlainText("   !! %s" % error)
                return
            if result is None:
                self.console.appendPlainText("   (بدون پاسخ)")
            else:
                self.console.appendPlainText("   %s" % result)

        self.run_bg(work, done)

    def _set_command_help(self):
        self.viewer.setProperty("_i18n_command_help", True)
        self.viewer.setPlainText(i18n.command_help(self.language, CMD_HELP))

    def on_help_toggle(self, checked):
        if checked:
            self._set_command_help()
            self.tabs.setCurrentIndex(self.IDX_COMMANDS)
        elif self.viewer.property("_i18n_command_help"):
            self.viewer.clear()
            self.viewer.setProperty("_i18n_command_help", False)

    def open_text_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "باز کردن فایل", data_dir(),
            "متن (*.txt *.dat *.log *.par);;همهٔ فایل‌ها (*.*)")
        if not path:
            return
        self.viewer.setProperty("_i18n_command_help", False)
        try:
            with open(path, "r", encoding="latin-1", errors="replace") as fh:
                self.viewer.setPlainText(fh.read())
        except OSError as exc:
            QMessageBox.critical(self, "خطا", str(exc))
            return
        self.lbl_viewer_path.setText(os.path.basename(path))

    def print_viewer(self):
        self.print_document(self.viewer.toPlainText(), "WE2110 Panel")

    def _get_printer(self):
        if getattr(self, "printer", None) is None:
            from PySide6.QtPrintSupport import QPrinter
            self.printer = QPrinter()
        return self.printer

    def setup_printer(self):
        try:
            from PySide6.QtPrintSupport import QPageSetupDialog
            printer = self._get_printer()
        except Exception:                              # noqa: BLE001
            QMessageBox.information(self, "چاپ", "پشتیبانی چاپ در این نسخه نیست.")
            return
        dlg = QPageSetupDialog(printer, self)
        dlg.setWindowTitle(i18n.translate("تنظیم چاپگر", self.language))
        dlg.exec()

    def print_document(self, text, title):
        try:
            from PySide6.QtPrintSupport import QPrintDialog
            printer = self._get_printer()
        except Exception:                              # noqa: BLE001
            QMessageBox.information(self, "چاپ", "پشتیبانی چاپ در این نسخه نیست.")
            return
        doc = QTextDocument()
        doc.setDefaultFont(QFont("Consolas", 10))
        doc.setPlainText(text)
        dlg = QPrintDialog(printer, self)
        dlg.setWindowTitle(i18n.translate(title, self.language))
        if dlg.exec():
            doc.print_(printer)

    # -------------------------------------------------------------- backup
    def read_all_params(self):
        if not self.need_dev():
            return
        self._busy(True)

        def work():
            return core.read_all(self.dev, timeout=0.7)

        def done(result, error):
            self._busy(False)
            if error:
                QMessageBox.critical(self, "خواندن", str(error))
                return
            self.items = result
            self._fill_table(result)
            ok = sum(1 for it in result if it["value"] is not None)
            restorable = sum(1 for it in result
                             if it["value"] is not None and core.build_command(it))
            i18n.set_text(
                self.lbl_backup,
                "%d پارامتر بررسی شد؛ %d پاسخ واقعی، %d مورد قابل بازیابی." %
                (len(result), ok, restorable), self.language)
            if not ok:
                QMessageBox.warning(
                    self, "پشتیبان‌گیری",
                    "هیچ پاسخی از پارامترهای دستگاه دریافت نشد. "
                    "فایل پشتیبان نسازید؛ حالت SER1، آدرس و تنظیمات ارتباطی را بررسی کنید.")
            elif not restorable:
                QMessageBox.warning(
                    self, "پشتیبان‌گیری",
                    "پاسخ دریافت شد، اما هیچ مقدار قابل بازیابی وجود ندارد. "
                    "گزارش ارتباط و نوع فایل پشتیبان باید بررسی شود.")
            else:
                self.say("خواندن پایان یافت: %d پاسخ، %d مقدار قابل بازیابی." %
                         (ok, restorable))

        self.run_bg(work, done)

    def _fill_table(self, items):
        self.tbl.setRowCount(len(items))
        for r, it in enumerate(items):
            cells = [it["key"], it["query"],
                     "" if it["value"] is None else str(it["value"]),
                     "قابل نوشتن" if it["writable"] else "فقط خواندن",
                     it["desc"]]
            if it.get("trade"):
                cells[3] = "تجاری"
            for c, text in enumerate(cells):
                self.tbl.setItem(r, c, QTableWidgetItem(text))
        i18n.apply_to_window(self, self.language)

    def _stamp(self):
        return dt.datetime.now().strftime("%Y%m%d_%H%M%S")

    def _backup_snapshot_ready(self, items):
        if not isinstance(items, list) or not items:
            QMessageBox.information(self, "پشتیبان", "ابتدا همه پارامترها را از دستگاه بخوانید.")
            return False
        idn = next((item.get("value") for item in items
                    if isinstance(item, dict) and str(item.get("key", "")).upper() == "IDN"), None)
        if idn in (None, ""):
            QMessageBox.warning(
                self, "پشتیبان",
                "شناسه IDN از دستگاه دریافت نشده است؛ فایل قابل بازیابی امن نخواهد بود.")
            return False
        if not any(isinstance(item, dict) and core.build_command(item) for item in items):
            QMessageBox.warning(
                self, "پشتیبان",
                "هیچ پارامتر قابل بازیابی در داده‌ها وجود ندارد؛ فایل پشتیبان ساخته نشد.")
            return False
        return True

    def save_json(self):
        items = getattr(self, "items", None)
        if not self._backup_snapshot_ready(items):
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "ذخیرهٔ پشتیبان", os.path.join(
                data_dir(), "backups", "we2110_%s.json" % self._stamp()),
            "JSON (*.json)")
        if not path:
            return
        payload = {
            "app": APP_NAME, "version": APP_VER,
            "created": dt.datetime.now().isoformat(timespec="seconds"),
            "port": self.cb_port.currentData(), "address": self.sp_addr.value(),
            "idn": next((i["value"] for i in items if i["key"] == "IDN"), None),
            "parameters": items,
        }
        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, ensure_ascii=False, indent=1)
        except OSError as exc:
            QMessageBox.critical(self, "خطا در ذخیره پشتیبان", str(exc))
            return
        self.say("ذخیره شد: %s" % path)

    def save_txt(self):
        items = getattr(self, "items", None)
        if not self._backup_snapshot_ready(items):
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "ذخیرهٔ پشتیبان", os.path.join(
                data_dir(), "backups", "we2110_%s.txt" % self._stamp()),
            "متن (*.txt)")
        if not path:
            return
        header = ("WE2110 Panel backup\n%s\n%s\n" %
                  (dt.datetime.now().strftime("%H:%M:%S  %d.%m.%y"),
                   self.cb_port.currentData() or ""))
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(core.to_par_text(items, header))
        except OSError as exc:
            QMessageBox.critical(self, "خطا در ذخیره پشتیبان", str(exc))
            return
        self.say("ذخیره شد: %s" % path)

    def load_backup(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "باز کردن پشتیبان", os.path.join(data_dir(), "backups"),
            "پشتیبان (*.json *.txt *.par);;همهٔ فایل‌ها (*.*)")
        if not path:
            return
        try:
            if path.lower().endswith(".json"):
                with open(path, "r", encoding="utf-8") as fh:
                    payload = json.load(fh)
                if not isinstance(payload, dict):
                    raise ValueError("ساختار فایل JSON پشتیبان معتبر نیست.")
                items = payload.get("parameters") or []
                if not isinstance(items, list):
                    raise ValueError("فهرست پارامترهای JSON معتبر نیست.")
                if any(not isinstance(it, dict) or not isinstance(it.get("key"), str)
                       for it in items):
                    raise ValueError("هر رکورد پارامتر JSON باید یک شیء دارای کلید متنی باشد.")
                metadata_idn = payload.get("idn")
                parameter_idn = next(
                    (it.get("value") for it in items
                     if isinstance(it, dict) and str(it.get("key", "")).upper() == "IDN"),
                    None,
                )
                if metadata_idn and parameter_idn and str(metadata_idn).strip() != str(parameter_idn).strip():
                    raise ValueError("شناسه IDN در سربرگ و فهرست پارامترها یکسان نیست.")
                if metadata_idn and not parameter_idn:
                    items = [{
                        "key": "IDN", "query": "IDN?", "setter": None,
                        "index": None, "value": str(metadata_idn),
                        "writable": False, "trade": False,
                        "desc": "شناسه دستگاه از سربرگ فایل پشتیبان",
                    }] + items
            elif path.lower().endswith(".par"):
                items = self._items_from_par(path)
            else:
                items = self._items_from_txt(path)
        except Exception as exc:                       # noqa: BLE001
            QMessageBox.critical(self, "خطا", str(exc))
            return
        if not items:
            QMessageBox.information(self, "پشتیبان", "فایل خالی یا ناشناخته است.")
            return
        self.items = items
        self._fill_table(items)
        i18n.set_text(self.lbl_backup, "%s — %d پارامتر" %
                      (os.path.basename(path), len(items)), self.language)
        self.say("باز شد: %s" % path)

    def _items_from_txt(self, path):
        items = []
        current_key = None
        values = {}
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                s = line.rstrip("\r\n")
                m = re.match(r"^\[([A-Z]{3}\d?)\]$", s.strip())
                if m:
                    current_key = m.group(1)
                    if current_key in values:
                        raise ValueError("پارامتر تکراری در فایل TXT: %s" % current_key)
                    values[current_key] = []
                    continue
                if current_key is not None:
                    values[current_key].append(s)
        for key, lines in values.items():
            value = "\n".join(lines)
            if key not in {"PST1", "PST2", "PST3", "PST4", "PST5", "PST6", "PFT", "AFT", "MDD1"}:
                value = value.strip()
            if not value:
                continue
            m = re.match(r"^([A-Z]{3})(\d)$", key)
            base = m.group(1) if m else key
            index = int(m.group(2)) if m else None
            setter = next((p[2] for p in core.PARAMS if p[0] == base), base)
            items.append({
                "key": key, "query": "%s?%s" % (base, "" if index is None else index),
                "setter": setter, "index": index, "value": value,
                "writable": base not in core.READ_ONLY,
                "trade": core.trade_metadata_for_key(base), "desc": "",
            })
        return items

    # ---- original *.par support -----------------------------------------
    PAR_MAP = [
        ("ADR", "ADR"), ("BDR", "BDR"), ("COF", "COF"), ("TAS", "TAS"),
        ("ENU", "ENU"), ("TAV", "TAV"), ("MTD", "MTD"), ("CWT", "CWT"),
        ("ICR", "ICR"), ("DPF", "DPF"), ("DPS", "DPS"), ("AFT", "AFT"),
        ("PFT", "PFT"),
    ]

    def parse_par(self, path):
        """Read the legacy HBM *.par layout, accepting UTF-8 or ANSI/Latin-1."""
        out = {}
        key = None
        with open(path, "rb") as fh:
            raw = fh.read()
        if raw.startswith(b"\xef\xbb\xbf"):
            text = raw.decode("utf-8-sig")
        else:
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                # Legacy HBM PAR files are ANSI/Latin-1; retain every byte.
                text = raw.decode("latin-1")
        for line in text.splitlines():
            s = line
            if s.startswith("[") and s.endswith("]"):
                key = s[1:-1]
                if key.lower() == "end":
                    break
                out.setdefault(key, "")
                continue
            if key is None or not s.strip():
                continue
            # Printer/custom format strings are positional: preserve their
            # leading/trailing spaces and line breaks exactly.
            if key.startswith("PST") or key in ("PFT", "AFT", "MDD"):
                out[key] = out[key] + "\n" + s if out[key] else s
            else:
                out[key] = (out[key] + " " + s.strip()).strip() if out[key] else s.strip()
        return out

    def par_to_commands(self, par):
        """Turn a parsed *.par into the list of set commands to send."""
        cmds = []
        for src, cmd in self.PAR_MAP:
            if src in par and par[src].strip():
                value = par[src] if src in ("PFT", "AFT") else par[src].strip()
                if src in ("PFT", "AFT", "IDN"):
                    if not (value.startswith('"') and value.endswith('"')):
                        value = '"%s"' % value
                cmds.append((src, cmd + value))

        if "ASF1" in par or "ASF2" in par:
            cmds.append(("ASF", "ASF%s,%s" % (par.get("ASF1", "0").strip(),
                                              par.get("ASF2", "0").strip())))
        if all(("ZST%d" % n) in par for n in range(1, 5)):
            cmds.append(("ZST", "ZST" + ",".join(
                par["ZST%d" % n].strip() for n in range(1, 5))))
        if all(("PRS%d" % n) in par for n in (1, 2, 4, 5, 6)):
            # PRS? returns 1,2,4,5,6; PRS3 is omitted by the query.
            # Keep its position empty unless an imported PAR explicitly has it.
            prs_values = [par["PRS1"].strip(), par["PRS2"].strip(),
                          par.get("PRS3", "").strip(), par["PRS4"].strip(),
                          par["PRS5"].strip(), par["PRS6"].strip()]
            cmds.append(("PRS", "PRS," + ",".join(prs_values)))
        if "WMD1" in par or "WMD2" in par:
            cmds.append(("WMD", "WMD%s,%s" % (par.get("WMD1", "1").strip(),
                                              par.get("WMD2", "0").strip())))
        if "MDD" in par and par["MDD"].strip():
            value = par["MDD"].strip()
            cmds.append(("MDD1", "MDD1,%s" % value))
        for n in range(1, 5):
            if ("LBT%d" % n) in par:
                cmds.append(("LBT%d" % n, "LBT%d,%s" % (n, par["LBT%d" % n].strip())))
            if ("RBT%d" % n) in par:
                cmds.append(("RBT%d" % n, "RBT%d,%s" % (n, par["RBT%d" % n].strip())))
            prefix = "LIV%d_" % n
            if all((prefix + f) in par for f in
                   ("active", "Input", "Dir", "Target", "Preflight",
                    "Hysteresis", "Level", "Lock", "Alarm")):
                vals = [par[prefix + f].strip() for f in
                        ("active", "Input", "Dir", "Target", "Preflight",
                         "Hysteresis", "Level", "Lock", "Alarm")]
                cmds.append(("LIV%d" % n, "LIV%d,%s" % (n, ",".join(vals))))
        for n in range(1, 7):
            if ("PST%d" % n) in par and par["PST%d" % n].strip():
                text = par["PST%d" % n]
                if not (text.startswith('"') and text.endswith('"')):
                    text = '"%s"' % text
                cmds.append(("PST%d" % n, "PST%d,%s" % (n, text)))
        for n in range(1, 6):
            if ("LIC%d" % n) in par:
                value = par["LIC%d" % n].strip()
                active = par.get("LIC%d_Active" % n)
                if active is not None:
                    value += "," + active.strip()
                cmds.append(("LIC%d" % n, "LIC%d,%s" % (n, value)))
        for n in (1, 2):
            keys = ["IAD%d_%s" % (n, f) for f in ("Load", "Point", "Ziffs", "Res")]
            if all(k in par for k in keys):
                values = [par[k].strip() for k in keys]
                cmds.append(("IAD%d" % n, "IAD%d,%s" % (n, ",".join(values))))
        if all(("QAF%d" % n) in par for n in range(1, 5)):
            cmds.append(("QAF", "QAF" + ",".join(
                par["QAF%d" % n].strip() for n in range(1, 5))))
        return cmds

    def _items_from_par(self, path):
        par = self.parse_par(path)
        items = []
        # IDN is metadata, never a setter. Preserve it for compatibility checks.
        if par.get("IDN", "").strip():
            items.append({
                "key": "IDN", "query": "IDN?", "setter": None, "index": None,
                "value": par["IDN"].strip(), "writable": False, "trade": False,
                "desc": "شناسه دستگاه از فایل ‎.par‎",
            })
        for label, cmd in self.par_to_commands(par):
            base = "".join(ch for ch in label if ch.isalpha())
            value = cmd[len(label):].lstrip(",")
            m = re.match(r"^([A-Z]{3})(\d)$", label)
            items.append({
                "key": label, "query": "%s?%s" % (base, m.group(2) if m else ""),
                "setter": base, "index": int(m.group(2)) if m else None,
                "value": value, "writable": base not in core.READ_ONLY,
                "trade": core.trade_metadata_for_key(base),
                "desc": "از فایل ‎.par‎",
            })
        return items

    def menu_save_par(self):
        if not self.dev:
            QMessageBox.information(self, "پارامتر", "اول به دستگاه متصل شوید.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "ذخیرهٔ فایل ‎.par‎",
            os.path.join(data_dir(), "backups", "we2110_%s.par" % self._stamp()),
            "پارامتر (*.par)")
        if not path:
            return

        def work():
            dev = self.dev
            par = {}
            for key in ("IDN", "ADR", "BDR", "COF", "TAS", "ENU", "TAV",
                        "MTD", "CWT", "ICR", "DPF", "DPS", "AFT", "PFT"):
                value = dev.query_quiet("%s?" % key)
                if value is not None:
                    par[key] = value
            asf = dev.query_quiet("ASF?")
            if asf:
                parts = forms.split_arg(asf) or []
                for n, v in enumerate(parts[:2], start=1):
                    par["ASF%d" % n] = v
            for key, count in (("ZST", 4), ("WMD", 2), ("QAF", 4)):
                value = dev.query_quiet("%s?" % key)
                if value:
                    parts = forms.split_arg(value) or []
                    for n, v in enumerate(parts[:count], start=1):
                        par["%s%d" % (key, n)] = v
            prs = dev.query_quiet("PRS?")
            if prs:
                par.update(core.prs_query_to_par_fields(prs))
            for n in range(1, 5):
                for key in ("LBT", "RBT"):
                    value = dev.query_quiet("%s?%d" % (key, n))
                    if value is not None:
                        parts = forms.split_arg(value) or []
                        par["%s%d" % (key, n)] = parts[0] if parts else value
            for n in range(1, 7):
                value = dev.query_quiet("PST?%d" % n)
                if value is not None:
                    text = str(value).strip()
                    if text.startswith('"') and text.endswith('"'):
                        text = text[1:-1]
                    par["PST%d" % n] = text
            for n in range(1, 5):
                value = dev.query_quiet("LIV?%d" % n)
                if value:
                    parts = forms.split_arg(value, n) or []
                    for name, v in zip(("active", "Input", "Dir", "Target",
                                        "Preflight", "Hysteresis", "Level",
                                        "Lock", "Alarm"), parts):
                        par["LIV%d_%s" % (n, name)] = v
            for n in range(1, 6):
                value = dev.query_quiet("LIC?%d" % n)
                if value is not None:
                    parts = forms.split_arg(value) or []
                    par["LIC%d" % n] = parts[0] if parts else "0"
                    if len(parts) > 1:
                        par["LIC%d_Active" % n] = parts[1]
            for n in (1, 2):
                value = dev.query_quiet("IAD?%d" % n)
                if value:
                    parts = forms.split_arg(value, n) or []
                    for name, v in zip(("Load", "Point", "Ziffs", "Res"), parts[:4]):
                        par["IAD%d_%s" % (n, name)] = v
            mdd = dev.query_quiet("MDD?1")
            if mdd is not None:
                parts = forms.split_arg(mdd) or [mdd]
                par["MDD"] = ",".join(parts)
            tdd = dev.query_quiet("TDD?")
            if tdd is not None:
                par["CAL_Count"] = tdd
            if not par.get("IDN"):
                raise ValueError("شناسه IDN از دستگاه دریافت نشد؛ فایل PAR قابل بازیابی امن نیست.")
            if len(par) <= 1:
                raise ValueError("هیچ پارامتر واقعی برای پشتیبان‌گیری دریافت نشد.")
            return par

        def done(result, error):
            if error:
                QMessageBox.critical(self, "خطا", str(error))
                return
            lines = ["Parameterfile WE2110_PANEL",
                     "%s   %s" % (dt.datetime.now().strftime("%H:%M:%S"),
                                  dt.datetime.now().strftime("%d.%m.%y")), ""]
            for key, value in result.items():
                lines.append("[%s]" % key)
                lines.append(str(value))
            lines.append("[end]")
            try:
                with open(path, "w", encoding="latin-1") as fh:
                    fh.write("\n".join(lines) + "\n")
            except OSError as exc:
                QMessageBox.critical(self, "خطا", str(exc))
                return
            self.say("ذخیره شد: %s" % path)

        self.run_bg(work, done)

    def menu_load_par(self):
        if not self.need_dev():
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "باز کردن فایل ‎.par‎", os.path.join(data_dir(), "backups"),
            "پارامتر (*.par);;همهٔ فایل‌ها (*.*)")
        if not path:
            return
        try:
            items = self._items_from_par(path)
        except Exception as exc:                       # noqa: BLE001
            QMessageBox.critical(self, "خطا", str(exc))
            return
        if not items:
            QMessageBox.information(self, "پارامتر", "هیچ پارامتری در فایل نبود.")
            return
        self.items = items
        self._fill_table(items)
        i18n.set_text(self.lbl_backup, "%s — %d پارامتر" %
                      (os.path.basename(path), len(items)), self.language)
        self.say("فایل PAR بارگذاری شد؛ بررسی ایمنی و پیش‌نمایش مشترک آغاز می‌شود.")
        self.restore_all()

    def restore_all(self):
        items = getattr(self, "items", None)
        if not items:
            QMessageBox.information(self, "بازگردانی",
                                    "اول یک پشتیبان بخوانید یا باز کنید.")
            return
        if not self.need_dev():
            return
        self._busy(True)

        def work():
            return core.plan_restore(self.dev, items)

        def done(plan, error):
            self._busy(False)
            if error:
                QMessageBox.critical(self, "بازگردانی", str(error))
                return
            if plan.get("fatal"):
                QMessageBox.warning(
                    self, "بازگردانی ایمن",
                    "\n".join(plan.get("errors", [])) +
                    "\n\nهیچ فرمانی روی دستگاه نوشته نشد.")
                return

            writes = plan.get("writes", [])
            unchanged = plan.get("unchanged", [])
            blocked = plan.get("blocked", [])
            if not writes:
                details = [
                    "%d پارامتر از قبل با بکاپ یکسان است؛ هیچ نوشتنی لازم نیست."
                    % len(unchanged)
                    if unchanged else
                    "هیچ پارامتر امن و قابل نوشتنی در این فایل پیدا نشد؛ هیچ فرمانی ارسال نشد."
                ]
                if blocked:
                    details.append("موارد کنارگذاشته‌شده:")
                    details.extend("%s: %s" % (x["key"], x["reason"])
                                   for x in blocked[:12])
                QMessageBox.information(self, "بازگردانی", "\n".join(details))
                return

            trade_count = plan.get("trade_writes", 0)
            tdd_text = ""
            if trade_count:
                tdd_text = "\nTDD فعلی: %d  →  برآورد پس از Restore: %d" % (
                    plan["tdd_before"], plan["estimated_tdd"])
            preview = "\n".join(
                "%s = %s" % (it["key"], str(it.get("value", ""))[:160])
                for it in writes)
            skipped_text = ""
            if blocked:
                skipped_text = "\n\nمواردی که عمداً نوشته نمی‌شوند:"
                skipped_text += "\n" + "\n".join(
                    "%s: %s" % (x["key"], x["reason"]) for x in blocked)
            prompt = (
                "%d پارامتر تغییرکرده در فهرست زیر نوشته خواهد شد.\n"
                "%d پارامتر بدون تغییر رد می‌شود.\n"
                "%d پارامتر مشمول شمارنده تجاری است (اثر واقعی TDD باید روی دستگاه تأیید شود).%s\n\n"
                "فهرست کامل فرمان‌های برنامه‌ریزی‌شده:\n%s%s\n\n"
                "آیا با نوشتن تمام %d پارامتر فهرست‌شده موافق هستید؟"
                % (len(writes), len(unchanged), trade_count, tdd_text,
                   preview, skipped_text, len(writes))
            )
            ok = QMessageBox.question(
                self, "پیش‌نمایش Restore", prompt,
                QMessageBox.Yes | QMessageBox.No)
            if ok != QMessageBox.Yes:
                return

            self._busy(True)

            def write_work():
                return core.write_params(self.dev, writes, timeout=1.4)

            def write_done(result, write_error):
                self._busy(False)
                if write_error:
                    QMessageBox.critical(self, "بازگردانی", str(write_error))
                    return
                result = result or []
                bad = [r for r in result if r["code"] != "0"]
                good = len(result) - len(bad)
                report = [
                    "موفق: %d" % good,
                    "ناموفق: %d" % len(bad),
                    "بدون تغییر و ردشده: %d" % len(unchanged),
                    "موارد محافظت‌شده/غیرقابل‌خواندن: %d" % len(blocked),
                ]
                if bad:
                    report.append("\nخطاها:")
                    report.extend("%s → %s" % (r["key"], r["message"])
                                  for r in bad[:12])
                if blocked:
                    report.append("\nموارد اجرا‌نشده:")
                    report.extend("%s: %s" % (x["key"], x["reason"])
                                  for x in blocked[:12])
                if trade_count:
                    report.append("\nTDD قبل از عملیات: %s" % plan["tdd_before"])
                    after = self.dev.query_quiet("TDD?", timeout=0.8)
                    report.append("TDD پس از عملیات: %s" %
                                  (after if after is not None else "قابل خواندن نبود"))
                if not bad and good:
                    report.append("\nمقادیر در RAM پذیرفته شدند؛ برای ذخیره دائمی دکمه TDD1 را بزنید.")
                QMessageBox.information(
                    self, "گزارش بازگردانی", "\n".join(report))

            self.run_bg(write_work, write_done)

        self.run_bg(work, done)

    def print_all(self):
        items = getattr(self, "items", None)
        if not items:
            self.read_all_params()
            QMessageBox.information(self, "چاپ",
                                    "پارامترها خوانده شد؛ دوباره «چاپ همهٔ پارامترها» "
                                    "را بزنید.")
            return
        rows = "\n".join("%-8s %-10s %s" % (it["key"], it["query"],
                                            "" if it["value"] is None else it["value"])
                         for it in items)
        header = ("%s %s\n%s\n\n" % (APP_NAME, APP_VER,
                                     dt.datetime.now().strftime("%Y-%m-%d %H:%M")))
        self.print_document(header + rows, "WE2110 - همهٔ پارامترها")

    # ------------------------------------------------------------ dialogs
    def show_help(self):
        self._set_command_help()
        self.tabs.setCurrentIndex(self.IDX_COMMANDS)
        self.say("راهنمای دستورها در تب «نمایشگر / فایل» نمایش داده شد.")

    def show_about(self):
        title = "About WE2110 Panel" if self.language == "en" else "دربارهٔ نرم‌افزار"
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.setWindowIcon(self.windowIcon())
        dialog.setMinimumWidth(560)
        layout = QVBoxLayout(dialog)
        content = QLabel(i18n.about_html(self.language, APP_AUTHOR, APP_VER), dialog)
        content.setTextFormat(Qt.RichText)
        content.setWordWrap(True)
        content.setOpenExternalLinks(True)
        content.setTextInteractionFlags(Qt.TextBrowserInteraction)
        layout.addWidget(content)
        close_button = QPushButton("Close" if self.language == "en" else "بستن", dialog)
        close_button.setDefault(True)
        close_button.clicked.connect(dialog.accept)
        layout.addWidget(close_button)
        dialog.exec()

    def loopback(self):
        if not self.dev:
            QMessageBox.information(self, "راهنمای Loopback",
                                    "ابتدا پورت آداپتور سریال را باز کنید.")
            return
        QMessageBox.information(
            self, "راهنمای تست دستی Loopback",
            "این گزینه فقط راهنماست و تست خودکار انجام نمی‌دهد.\n\n"
            "۱) کابل را حتماً از WE2110 جدا کنید.\n"
            "۲) فقط در سمت آداپتور/کامپیوتر، پایه‌های TXD و RXD را مطابق نقشه همان آداپتور به هم وصل کنید.\n"
            "۳) هرگز پایه‌های ۲ و ۳ را در حالی که کابل به WE2110 متصل است اتصال کوتاه نکنید.\n"
            "۴) این برنامه پاسخ Loopback را به‌صورت خودکار تشخیص نمی‌دهد؛ برای تست واقعی از ابزار ترمینال سریال استفاده کنید.")

    # -------------------------------------------------------------- theme
    def _load_settings(self):
        path = os.path.join(data_dir(), "settings.json")
        try:
            with open(path, "r", encoding="utf-8") as fh:
                self.cfg = json.load(fh)
        except Exception:                              # noqa: BLE001
            self.cfg = {}
        mode = self.cfg.get("theme", "auto")
        for i, (_label, m) in enumerate(THEME_CHOICES):
            if m == mode:
                self.cb_theme.setCurrentIndex(i)
                break
        self.sp_addr.setValue(int(self.cfg.get("address", 1)))
        baud = str(self.cfg.get("baud", "9600"))
        self.cb_baud.setCurrentText(baud)
        self.sel_baud.setCurrentText(baud)
        self.sel_parity.setCurrentText(str(self.cfg.get("parity", "none")))
        self.sel_bits.setCurrentText(str(self.cfg.get("data_bits", "8")))
        self.sel_stopbits.setCurrentText(str(self.cfg.get("stop_bits", "1")))
        self.language = str(self.cfg.get("language", "fa"))
        if self.language not in {"fa", "en"}:
            self.language = "fa"
        self.cb_language.setCurrentIndex(1 if self.language == "en" else 0)
        self.apply_theme(mode)
        self.apply_language(self.language)

    def _save_settings(self):
        self.cfg.update({
            "theme": THEME_CHOICES[self.cb_theme.currentIndex()][1],
            "language": self.language,
            "port": self.cb_port.currentData(),
            "baud": self.cb_baud.currentText(),
            "parity": self.sel_parity.currentText(),
            "data_bits": self.sel_bits.currentText(),
            "stop_bits": self.sel_stopbits.currentText(),
            "address": self.sp_addr.value(),
        })
        try:
            with open(os.path.join(data_dir(), "settings.json"), "w",
                      encoding="utf-8") as fh:
                json.dump(self.cfg, fh, ensure_ascii=False, indent=1)
        except OSError:
            pass

    def apply_theme(self, mode):
        effective, colours = theme.apply(QApplication.instance(), mode)
        self.cfg["theme"] = mode
        self._refresh_icons(colours)

    def _refresh_icons(self, colours):
        for n, b in self.addr_buttons.items():
            found = n in self.scan_result
            b.setText("ADR %d   %s" % (n, "●" if found else "---"))

    def apply_language(self, language):
        self.language = language if language in {"fa", "en"} else "fa"
        i18n.apply_to_window(self, self.language)
        # Port descriptions come from the enumerator, so the entries have to be
        # re-labelled; the status line above them must not be overwritten.
        if getattr(self, "cb_port", None) is not None:
            self._retranslate_port_items()
        self.say("Ready" if self.language == "en" else "آماده")

    def on_language_changed(self, index):
        self.apply_language(LANGUAGE_CHOICES[index][1])
        if getattr(self, "viewer", None) is not None and self.viewer.property("_i18n_command_help"):
            self._set_command_help()
        self._save_settings()

    def on_theme_changed(self, index):
        mode = THEME_CHOICES[index][1]
        self.apply_theme(mode)
        self._save_settings()
        self.say("تم: %s" % THEME_CHOICES[index][0])

    def _watch_system_theme(self):
        mode = THEME_CHOICES[self.cb_theme.currentIndex()][1]
        if mode != "auto":
            return
        dark = theme.windows_is_dark()
        if dark != self._last_sys_dark:
            self._last_sys_dark = dark
            self.apply_theme("auto")

    # ------------------------------------------------------------- closing
    def closeEvent(self, event):
        if self.dev and self._output_test_active():
            if not self._clear_test_outputs():
                if self.dev.is_open:
                    answer = QMessageBox.question(
                        self, "خروج با وضعیت خروجی نامشخص",
                        "خاموش‌شدن خروجی‌های تست از طریق دستگاه تأیید نشد. "
                        "ممکن است بار خارجی همچنان فعال باشد. "
                        "آیا با وجود این خطر برنامه بسته شود؟",
                        QMessageBox.Yes | QMessageBox.No)
                    if answer != QMessageBox.Yes:
                        event.ignore()
                        return
                else:
                    QMessageBox.warning(
                        self, "هشدار خروجی",
                        "ارتباط قطع است و خاموش‌بودن خروجی‌های تست قابل تأیید نیست. "
                        "پیش از نزدیک‌شدن به بار، وضعیت فیزیکی آن را بررسی کنید.")
                    self._disable_output_test_controls()
        self._save_settings()
        self._stop_poller()
        if self.dev:
            try:
                self.dev.close()
            except Exception:                          # noqa: BLE001
                pass
        event.accept()


def _set_windows_app_user_model_id():
    """Give Windows a stable taskbar identity so it uses the bundled icon."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "ParsMaghareh.WE2110Panel")
    except Exception:                              # noqa: BLE001
        pass


# Keep native HICON handles alive for the lifetime of the process. Qt's
# QIcon is still the cross-platform source of truth; this Win32 bridge makes
# the top-level HWND report explicit large/small icons to the Windows shell.
def _apply_windows_native_window_icons(window):
    if sys.platform != "win32":
        return
    path = icon_path()
    if not path:
        return
    try:
        import ctypes
        user32 = ctypes.windll.user32
        user32.LoadImageW.restype = ctypes.c_void_p
        user32.LoadImageW.argtypes = [
            ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint,
            ctypes.c_int, ctypes.c_int, ctypes.c_uint,
        ]
        user32.SendMessageW.restype = ctypes.c_ssize_t
        user32.SendMessageW.argtypes = [
            ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t,
        ]
        hwnd = ctypes.c_void_p(int(window.winId()))
        image_icon = 1
        load_from_file = 0x0010
        load_default_size = 0x0040
        wm_seticon = 0x0080
        icon_small = 0
        icon_big = 1
        cx_smicon, cy_smicon = user32.GetSystemMetrics(49), user32.GetSystemMetrics(50)
        cx_icon, cy_icon = user32.GetSystemMetrics(11), user32.GetSystemMetrics(12)
        flags = load_from_file | load_default_size
        small = user32.LoadImageW(None, path, image_icon, cx_smicon, cy_smicon, flags)
        large = user32.LoadImageW(None, path, image_icon, cx_icon, cy_icon, flags)
        handles = [int(h) for h in (small, large) if h]
        if small:
            user32.SendMessageW(hwnd, wm_seticon, icon_small, int(small))
        if large:
            user32.SendMessageW(hwnd, wm_seticon, icon_big, int(large))
        # Do not destroy these handles while Explorer may still query the HWND.
        window._windows_taskbar_icon_handles = handles
    except Exception:  # noqa: BLE001 - retain Qt's normal icon fallback
        return


def main():
    _set_windows_app_user_model_id()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VER)
    app.setWindowIcon(app_icon())
    win = Main()
    win.setWindowIcon(app_icon())
    win.show()
    # Apply after show()/native HWND creation: Windows can otherwise keep the
    # generic icon that was assigned before the window handle existed.
    _apply_windows_native_window_icons(win)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
